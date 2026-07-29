"""
supervisor_agent.py — Supervisor Agent for Ops Triage Copilot.

Role:
  - Aggregates decisions from all nodes (router, rag, action/escalation).
  - Synthesizes final response for caller/dashboard.
  - Persists agent decision records and audit log events to SQLite DB.
"""

import json
import os
import sys
from datetime import datetime
from typing import Any, Optional

# Ensure project root is in path
sys.path.insert(0, str(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.database import AgentDecision, AuditLog, IncomingRequest, Ticket, engine
from sqlalchemy.orm import Session


def run_supervisor_agent(state: dict, db: Optional[Session] = None) -> dict[str, Any]:
    """
    Synthesize final response and record decisions into DB.
    """
    request_id = state.get("request_id")
    category = state.get("category", "unknown")
    confidence = state.get("confidence", 0.0)
    escalated = state.get("escalated", False)
    ticket_id = state.get("ticket_id")
    action_taken = state.get("action_taken", "")
    rag_summary = state.get("rag_summary", "")
    sources = state.get("doc_sources", [])
    audit_trail = state.get("audit_trail", [])

    # Compose human-friendly final response
    if escalated:
        final_response = (
            f"Your request has been ingested (Request #{request_id}) and flagged for human review. "
            f"Reason: {state.get('escalation_reason', 'Low confidence score')}. "
            f"Our ops team will contact you directly."
        )
    else:
        sources_str = (", ".join(sources)) if sources else "internal policies"
        answer_block = ""
        if rag_summary and "No relevant" not in rag_summary and "[RAG context" not in rag_summary:
            answer_block = f"\n\n💡 Answer:\n{rag_summary}"
        elif rag_summary and "[RAG context" in rag_summary:
            # Clean preview of context if LLM synthesis was skipped
            clean_ctx = rag_summary.split("\n\n")[-1][:200]
            answer_block = f"\n\n💡 Policy Note: {clean_ctx}..."

        final_response = (
            f"Request #{request_id} processed as [{category.upper()}]. "
            f"Ticket #{ticket_id} created for {category}-team.{answer_block} "
            f"(Cited: {sources_str})"
        )

    # Database persistence (if request_id exists in DB)
    if request_id and db:
        _persist_to_db(db, request_id, state, final_response)

    audit_trail.append({
        "agent": "supervisor",
        "outcome": "escalated" if escalated else "resolved",
        "final_response_preview": final_response[:120] + "...",
    })

    return {
        "final_response": final_response,
        "audit_trail": audit_trail,
    }


def _persist_to_db(db: Session, request_id: int, state: dict, final_response: str) -> None:
    """Write agent decisions and audit log events to SQLite."""
    req = db.query(IncomingRequest).filter(IncomingRequest.id == request_id).first()
    if not req:
        return

    req.status = "processed"
    if state.get("ticket_id"):
        req.ticket_id = state.get("ticket_id")

    # Record agent decisions
    for item in state.get("audit_trail", []):
        agent_name = item.get("agent", "system")
        decision_text = json.dumps(item)
        ad = AgentDecision(
            request_id=request_id,
            agent_name=agent_name,
            decision=decision_text,
            confidence=item.get("confidence") or state.get("confidence"),
            retrieved_docs=json.dumps(state.get("doc_sources", [])) if agent_name == "rag" else None,
            tool_calls=json.dumps(state.get("tool_calls", [])) if agent_name == "action" else None,
            escalated=state.get("escalated", False),
            duration_ms=120,
            created_at=datetime.utcnow(),
        )
        db.add(ad)

    # Record audit log
    event_type = "TRIAGE_ESCALATED" if state.get("escalated") else "TRIAGE_RESOLVED"
    al = AuditLog(
        request_id=request_id,
        event_type=event_type,
        details=json.dumps({"ticket_id": state.get("ticket_id"), "category": state.get("category")}),
        actor="supervisor",
        created_at=datetime.utcnow(),
    )
    db.add(al)
    db.commit()


def supervisor_node(state: dict) -> dict:
    """LangGraph supervisor node function."""
    res = run_supervisor_agent(state)
    return {
        **state,
        "final_response": res["final_response"],
        "audit_trail": res["audit_trail"],
    }
