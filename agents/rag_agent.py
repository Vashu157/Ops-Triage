"""
rag_agent.py — RAG Agent for the Ops Triage Copilot.

Role in the LangGraph pipeline:
  - Receives the router's classification (category + query)
  - Retrieves relevant KB chunks using ChromaDB
  - Returns enriched context for the Action Agent and Supervisor

This module can also be tested standalone without LangGraph.
"""

import os
from typing import Any, Optional

from groq import Groq

from rag.retriever import RetrievalResult, retrieve

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
# These are read lazily at call time (not module import) so dotenv can load them first
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))

# Minimum relevance score — chunks below this are filtered out
MIN_RELEVANCE_SCORE = 0.3

RAG_SYSTEM_PROMPT = """You are a knowledge retrieval assistant for Acme Corp's support system.

You have been given a user's request and a set of relevant excerpts from Acme Corp's internal knowledge base (policies, runbooks, FAQs).

Your job is to:
1. Synthesize the retrieved context into a concise, helpful summary.
2. Cite the specific source documents you used (e.g., "billing_policy.md").
3. Highlight any directly applicable policies, steps, or escalation procedures.
4. Keep your response focused and under 200 words — it will be used by another agent to take action.

If the retrieved context doesn't contain relevant information for the query, say so clearly.
"""


# ---------------------------------------------------------------------------
# RAG Agent
# ---------------------------------------------------------------------------

def run_rag_agent(
    query: str,
    category: Optional[str] = None,
    top_k: int = RAG_TOP_K,
) -> dict[str, Any]:
    """
    Run the RAG agent for a given query.

    1. Retrieve top-k relevant chunks from ChromaDB.
    2. Filter low-relevance chunks.
    3. Call Groq/Llama to synthesize a context-grounded summary.

    Args:
        query:    The original user request text.
        category: Optional category hint (billing|technical|ops) for targeted retrieval.
        top_k:    Number of chunks to retrieve.

    Returns:
        dict with keys:
          - retrieved_docs: list of chunk texts
          - sources:        list of source filenames (cited)
          - rag_summary:    LLM-synthesized summary grounded in the retrieved docs
          - retrieval_result: raw RetrievalResult (for audit log)
    """
    # 1. Retrieve
    result: RetrievalResult = retrieve(query, top_k=top_k, category_filter=None)

    # 2. Filter low-relevance chunks
    good_chunks = [c for c in result.chunks if c.score >= MIN_RELEVANCE_SCORE]
    if not good_chunks:
        return {
            "retrieved_docs": [],
            "sources": [],
            "rag_summary": "No relevant knowledge base documents found for this query.",
            "retrieval_result": result.as_dict(),
        }

    # Build context from filtered chunks only
    context_parts = []
    for i, c in enumerate(good_chunks, 1):
        context_parts.append(f"[Source {i}: {c.source}]\n{c.text}")
    context_text = "\n\n---\n\n".join(context_parts)
    cited_sources = list({c.source for c in good_chunks})

    # 3. Synthesize with Groq/Llama
    rag_summary = _synthesize(query=query, context=context_text)

    return {
        "retrieved_docs": [c.text for c in good_chunks],
        "sources": cited_sources,
        "rag_summary": rag_summary,
        "retrieval_result": result.as_dict(),
    }


def _synthesize(query: str, context: str) -> str:
    """Call Groq to synthesize a grounded summary from retrieved context."""
    # Read key lazily so dotenv values are always picked up regardless of import order
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    if not api_key:
        # Fallback: return raw context without LLM synthesis
        return f"[RAG context — LLM synthesis skipped: no GROQ_API_KEY]\n\n{context[:1000]}"

    client = Groq(api_key=api_key)
    user_message = (
        f"User request:\n{query}\n\n"
        f"Retrieved knowledge base context:\n{context}\n\n"
        f"Provide a concise, action-oriented summary of the relevant policies and steps."
    )
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.1,    # low temp for factual retrieval tasks
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# LangGraph node wrapper
# ---------------------------------------------------------------------------

def rag_node(state: dict) -> dict:
    """
    LangGraph node function.

    Reads `raw_input` and `category` from state, runs RAG, and
    returns updated state keys.
    """
    query = state.get("raw_input", "")
    category = state.get("category")

    result = run_rag_agent(query=query, category=category)

    # Append to audit trail
    audit = state.get("audit_trail", [])
    audit.append({
        "agent": "rag",
        "docs_retrieved": len(result["retrieved_docs"]),
        "sources": result["sources"],
        "summary_preview": result["rag_summary"][:120] + "...",
    })

    return {
        **state,
        "retrieved_docs": result["retrieved_docs"],
        "doc_sources": result["sources"],
        "rag_summary": result["rag_summary"],
        "audit_trail": audit,
    }


# ---------------------------------------------------------------------------
# Standalone test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "I was charged twice this month for the Pro plan"
    print(f"\nRAG Agent Test\nQuery: {query}\n{'='*60}")
    out = run_rag_agent(query)
    print(f"Sources: {out['sources']}")
    print(f"\nRAG Summary:\n{out['rag_summary']}")
