"""
ingest.py — RAG ingestion pipeline for the Ops Triage Copilot knowledge base.

What this does:
  1. Loads all .md files from knowledge_base/
  2. Chunks them with a RecursiveCharacterTextSplitter
  3. Embeds chunks with sentence-transformers/all-MiniLM-L6-v2 (free, local)
  4. Stores vectors + metadata in ChromaDB (persisted to disk)

Usage:
    python -m rag.ingest                 # ingest / update the index
    python -m rag.ingest --reset         # wipe the collection and re-ingest
"""

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Any

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).parent.parent
KB_DIR = Path(os.getenv("KNOWLEDGE_BASE_DIR", str(PROJECT_ROOT / "knowledge_base")))
CHROMA_DIR = Path(os.getenv("CHROMA_PERSIST_DIR", str(PROJECT_ROOT / "chroma_db")))
COLLECTION_NAME = "ops_triage_kb"

CHUNK_SIZE = 512        # characters
CHUNK_OVERLAP = 64      # characters
EMBED_MODEL = "all-MiniLM-L6-v2"   # fast, free, 384-dim


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping chunks at natural boundaries (paragraphs > sentences > words).
    This is a lightweight version of RecursiveCharacterTextSplitter.
    """
    separators = ["\n\n", "\n", ". ", " ", ""]
    chunks: list[str] = []

    def _split(text: str, sep_index: int) -> None:
        if len(text) <= chunk_size:
            if text.strip():
                chunks.append(text.strip())
            return
        sep = separators[sep_index] if sep_index < len(separators) - 1 else ""
        parts = text.split(sep) if sep else list(text)
        current = ""
        for part in parts:
            candidate = current + (sep if current else "") + part
            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current.strip():
                    chunks.append(current.strip())
                # overlap: re-use tail of current chunk
                tail = current[-overlap:] if overlap else ""
                current = tail + (sep if tail else "") + part if tail else part
        if current.strip():
            chunks.append(current.strip())

    _split(text, 0)
    return chunks


def _extract_metadata(doc_path: Path, text: str) -> dict[str, Any]:
    """Extract category and document ID from the markdown frontmatter-style header."""
    doc_id = doc_path.stem  # filename without .md
    category = "general"
    # Look for a line like: **Category:** Billing
    m = re.search(r"\*\*Category:\*\*\s*([^\n|]+)", text, re.IGNORECASE)
    if m:
        category = m.group(1).strip().lower()
    return {"doc_id": doc_id, "source": doc_path.name, "category": category}


def load_documents(kb_dir: Path) -> list[dict[str, Any]]:
    """Load all .md files from the knowledge base directory."""
    docs = []
    md_files = sorted(kb_dir.glob("*.md"))
    if not md_files:
        print(f"[!] No .md files found in {kb_dir}")
        return docs
    for path in md_files:
        text = path.read_text(encoding="utf-8")
        meta = _extract_metadata(path, text)
        docs.append({"path": path, "text": text, "meta": meta})
    return docs


from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from sentence_transformers import SentenceTransformer


class LocalSentenceTransformerEF(EmbeddingFunction):
    """Embedding function that uses local cached weights to avoid network timeouts."""

    def __init__(self, model_name: str = EMBED_MODEL):
        try:
            self.model = SentenceTransformer(model_name, local_files_only=True)
        except Exception:
            self.model = SentenceTransformer(model_name)

    def name(self) -> str:
        return "sentence_transformer"

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = self.model.encode(list(input), convert_to_numpy=True)
        return embeddings.tolist()


def ingest(reset: bool = False) -> None:
    """Run the full ingestion pipeline."""
    print(f"[*] Knowledge base: {KB_DIR}")
    print(f"[*] ChromaDB path:  {CHROMA_DIR}")

    # 1. Load docs
    documents = load_documents(KB_DIR)
    if not documents:
        print("[FAIL] No documents loaded. Exiting.")
        sys.exit(1)
    print(f"[OK] Loaded {len(documents)} documents")

    # 2. Init ChromaDB (ChromaDB 0.5 compatible)
    import chromadb.config
    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=chromadb.Settings(anonymized_telemetry=False),
    )
    ef = LocalSentenceTransformerEF(model_name=EMBED_MODEL)

    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
            print(f"[OK] Deleted collection '{COLLECTION_NAME}'")
        except Exception:
            pass

    # Note: hnsw:space is now set via CollectionConfiguration in ChromaDB 0.5
    # Passing it in metadata still works but must be done on CREATE only, not get.
    try:
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
        )
        print(f"[OK] Opened existing collection '{COLLECTION_NAME}'")
    except Exception:
        collection = client.create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
            metadata={"hnsw:space": "cosine"},
        )
        print(f"[OK] Created new collection '{COLLECTION_NAME}'")
    existing_count = collection.count()
    print(f"[*] Collection '{COLLECTION_NAME}' has {existing_count} existing chunks")

    # 3. Chunk + embed
    all_ids: list[str] = []
    all_texts: list[str] = []
    all_metas: list[dict] = []

    for doc in documents:
        chunks = _chunk_text(doc["text"])
        doc_id = doc["meta"]["doc_id"]

        # Skip doc if already indexed (and not resetting)
        if not reset and existing_count > 0:
            existing = collection.get(where={"doc_id": doc_id})
            if existing["ids"]:
                print(f"   [skip] {doc['path'].name} already indexed ({len(existing['ids'])} chunks)")
                continue

        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}__chunk_{i:03d}"
            meta = {**doc["meta"], "chunk_index": i, "chunk_count": len(chunks)}
            all_ids.append(chunk_id)
            all_texts.append(chunk)
            all_metas.append(meta)

        print(f"   [+] {doc['path'].name} -> {len(chunks)} chunks")

    if not all_ids:
        print("[OK] No new documents to index.")
        return

    # 4. Upsert into ChromaDB in batches (avoids memory issues with large KBs)
    batch_size = 64
    total = len(all_ids)
    for start in range(0, total, batch_size):
        end = min(start + batch_size, total)
        collection.upsert(
            ids=all_ids[start:end],
            documents=all_texts[start:end],
            metadatas=all_metas[start:end],
        )
    print(f"[DONE] Indexed {total} chunks from {len(documents)} documents.")
    print(f"       Total chunks in collection: {collection.count()}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest knowledge base into ChromaDB.")
    parser.add_argument("--reset", action="store_true", help="Wipe collection before ingesting")
    args = parser.parse_args()
    ingest(reset=args.reset)
