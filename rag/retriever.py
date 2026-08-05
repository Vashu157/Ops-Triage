"""
retriever.py — RAG retrieval module for the Ops Triage Copilot.

Queries the ChromaDB vector store and returns the top-k most relevant
document chunks along with their source citations.

Usage (standalone):
    python -m rag.retriever "I was charged twice this month"
"""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).parent.parent
CHROMA_DIR = Path(os.getenv("CHROMA_PERSIST_DIR", str(PROJECT_ROOT / "chroma_db")))
COLLECTION_NAME = "ops_triage_kb"
EMBED_MODEL = "all-MiniLM-L6-v2"
DEFAULT_TOP_K = int(os.getenv("RAG_TOP_K", "5"))


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class RetrievedChunk:
    """A single retrieved document chunk."""
    chunk_id: str
    text: str
    source: str         # filename (e.g., "billing_policy.md")
    doc_id: str         # document slug (e.g., "billing_policy")
    category: str       # billing | technical | ops | general
    score: float        # similarity score (0–1, higher = more relevant)
    chunk_index: int = 0
    chunk_count: int = 1


@dataclass
class RetrievalResult:
    """Result of a retrieval query."""
    query: str
    chunks: list[RetrievedChunk] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)      # unique source filenames
    context_text: str = ""                                 # pre-formatted context for LLM prompt

    def as_dict(self) -> dict:
        return {
            "query": self.query,
            "chunks_retrieved": len(self.chunks),
            "sources": self.sources,
            "context_text": self.context_text,
            "chunks": [
                {
                    "id": c.chunk_id,
                    "text": c.text,
                    "source": c.source,
                    "category": c.category,
                    "score": round(c.score, 4),
                }
                for c in self.chunks
            ],
        }


# ---------------------------------------------------------------------------
# Retriever class
# ---------------------------------------------------------------------------

from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from sentence_transformers import SentenceTransformer


class LocalSentenceTransformerEF(EmbeddingFunction):
    """Embedding function using local cached weights."""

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


class RAGRetriever:
    """
    Retrieves relevant chunks from the ChromaDB vector store.

    Thread-safe (ChromaDB PersistentClient is thread-safe for reads).
    The embedding model is loaded once and cached.
    """

    def __init__(self, top_k: int = DEFAULT_TOP_K):
        self.top_k = top_k
        self._client: Optional[chromadb.ClientAPI] = None
        self._collection = None
        self._ef = None

    def _ensure_loaded(self):
        if self._collection is not None:
            return
        self._ef = LocalSentenceTransformerEF(model_name=EMBED_MODEL)
        import chromadb.config
        self._client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=chromadb.Settings(anonymized_telemetry=False),
        )
        try:
            self._collection = self._client.get_collection(
                name=COLLECTION_NAME,
                embedding_function=self._ef,
            )
        except Exception as e:
            raise RuntimeError(
                f"ChromaDB collection '{COLLECTION_NAME}' not found. "
                f"Run `python -m rag.ingest` first. Error: {e}"
            )

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        category_filter: Optional[str] = None,
    ) -> RetrievalResult:
        """
        Retrieve the top-k most relevant chunks for a query.

        Args:
            query:           The search query string.
            top_k:           Number of chunks to retrieve (overrides default).
            category_filter: Optional filter to restrict results to a category.

        Returns:
            RetrievalResult with chunks, sources, and pre-formatted context text.
        """
        self._ensure_loaded()
        k = top_k or self.top_k

        # Build where clause for optional category filter
        where = {"category": category_filter} if category_filter else None

        results = self._collection.query(
            query_texts=[query],
            n_results=min(k, self._collection.count()),
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        chunks: list[RetrievedChunk] = []
        ids = results["ids"][0]
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, text, meta, dist in zip(ids, docs, metas, distances):
            # ChromaDB cosine distance: 0 = identical, 2 = opposite
            # Convert to similarity score 0–1
            score = max(0.0, 1.0 - dist / 2.0)
            chunks.append(RetrievedChunk(
                chunk_id=chunk_id,
                text=text,
                source=meta.get("source", "unknown"),
                doc_id=meta.get("doc_id", "unknown"),
                category=meta.get("category", "general"),
                score=score,
                chunk_index=meta.get("chunk_index", 0),
                chunk_count=meta.get("chunk_count", 1),
            ))

        # Unique sources (preserving order)
        seen: set[str] = set()
        sources: list[str] = []
        for c in chunks:
            if c.source not in seen:
                sources.append(c.source)
                seen.add(c.source)

        # Build context block for LLM prompt
        context_parts = []
        for i, c in enumerate(chunks, 1):
            context_parts.append(
                f"[Source {i}: {c.source} | score={c.score:.2f}]\n{c.text}"
            )
        context_text = "\n\n---\n\n".join(context_parts)

        return RetrievalResult(
            query=query,
            chunks=chunks,
            sources=sources,
            context_text=context_text,
        )

    @property
    def collection_size(self) -> int:
        self._ensure_loaded()
        return self._collection.count()


# ---------------------------------------------------------------------------
# Module-level singleton (used by agents)
# ---------------------------------------------------------------------------

_retriever: Optional[RAGRetriever] = None


def get_retriever() -> RAGRetriever:
    """Return a module-level cached retriever instance."""
    global _retriever
    if _retriever is None:
        _retriever = RAGRetriever()
    return _retriever


def retrieve(query: str, top_k: int = DEFAULT_TOP_K, category_filter: Optional[str] = None) -> RetrievalResult:
    """Convenience function — retrieves without instantiating the class explicitly."""
    return get_retriever().retrieve(query, top_k=top_k, category_filter=category_filter)


# ---------------------------------------------------------------------------
# CLI — quick test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "How do I get a refund?"
    print(f"\nQuery: {query}\n")
    r = retrieve(query)
    print(f"Retrieved {len(r.chunks)} chunks from {len(r.sources)} sources:")
    for i, c in enumerate(r.chunks, 1):
        print(f"\n  [{i}] {c.source} (score={c.score:.3f})")
        print(f"      {c.text[:200]}...")
    print(f"\nSources: {', '.join(r.sources)}")
