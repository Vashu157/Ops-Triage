"""
graph.py — LangGraph State Machine for Ops Triage Copilot.

State Machine Topology:

             ┌──────────────┐
             │ router_node  │
             └──────┬───────┘
                    │
                    ▼
             ┌──────────────┐
             │   rag_node   │
             └──────┬───────┘
                    │
           [should_escalate?]
             /            \
     (if confidence      (if confident)
      < 0.65 or unknown)     │
           /                ▼
          ▼          ┌──────────────┐
  ┌─────────────────┐│ action_node  │
  │ escalation_node │└──────┬───────┘
  └────────┬────────┘       │
           │                │
           └────────┬───────┘
                    ▼
          ┌──────────────────┐
          │ supervisor_node  │
          └────────┬─────────┘
                   │
                   ▼
                [ END ]
"""

import sys
import os
from typing import Any, Optional

# Load .env early — must happen before any agent module reads env vars
from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

# Import nodes
from agents.router_agent import router_node
from agents.rag_agent import rag_node
from agents.action_agent import action_node
from agents.escalation_agent import escalation_node
from agents.supervisor_agent import run_supervisor_agent
from backend.models import TriageState

ESCALATION_THRESHOLD = float(os.getenv("ESCALATION_CONFIDENCE_THRESHOLD", "0.65"))


def supervisor_node(state: dict) -> dict:
    """LangGraph supervisor node — single point of DB persistence and audit append."""
    db = state.get("_db")
    res = run_supervisor_agent(state, db=db)
    final_response = res["final_response"]

    # Single audit trail entry for supervisor
    audit_trail = list(state.get("audit_trail", []))
    audit_trail.append({
        "agent": "supervisor",
        "outcome": "escalated" if state.get("escalated") else "resolved",
        "final_response_preview": final_response[:120] + "...",
    })

    out = {
        **state,
        "final_response": final_response,
        "audit_trail": audit_trail,
    }
    out.pop("_db", None)
    return out


def should_escalate(state: dict) -> str:
    """
    Conditional routing edge function.

    Returns "escalate" if:
      - confidence < 0.65
      - category is "unknown"
    Otherwise returns "action".
    """
    confidence = state.get("confidence", 0.0)
    category = state.get("category", "unknown")

    if category == "unknown" or confidence < ESCALATION_THRESHOLD:
        return "escalate"
    return "action"


def build_triage_graph() -> Any:
    """Construct and compile the LangGraph StateGraph."""
    workflow = StateGraph(TriageState)

    # 1. Add Agent Nodes
    workflow.add_node("router", router_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("action", action_node)
    workflow.add_node("escalation", escalation_node)
    workflow.add_node("supervisor", supervisor_node)

    # 2. Add Fixed Edges
    workflow.set_entry_point("router")
    workflow.add_edge("router", "rag")

    # 3. Add Conditional Edges
    workflow.add_conditional_edges(
        "rag",
        should_escalate,
        {
            "escalate": "escalation",
            "action": "action",
        },
    )

    # 4. Action & Escalation lead to Supervisor
    workflow.add_edge("action", "supervisor")
    workflow.add_edge("escalation", "supervisor")
    workflow.add_edge("supervisor", END)

    # 5. Compile
    return workflow.compile()


# Compiled singleton instance
triage_app = build_triage_graph()


def run_triage_flow(
    raw_input: str,
    request_id: Optional[int] = None,
    source: str = "api",
    db: Optional[Session] = None,
) -> dict:
    """
    Execute the full triage multi-agent pipeline for a single request.

    Args:
        raw_input:  Raw request text string
        request_id: Optional database request ID
        source:     Origin channel (api | slack | email | manual)
        db:         Optional SQLAlchemy Session for persistence

    Returns:
        Final TriageState dict
    """
    initial_state: TriageState = {
        "request_id": request_id or 0,
        "raw_input": raw_input,
        "source": source,
        "category": "unknown",
        "confidence": 0.0,
        "router_reasoning": "",
        "retrieved_docs": [],
        "doc_sources": [],
        "rag_summary": "",
        "action_taken": "",
        "tool_calls": [],
        "ticket_id": None,
        "escalated": False,
        "escalation_reason": "",
        "final_response": "",
        "audit_trail": [],
    }

    # Inject DB session so supervisor_node can persist in one pass
    if db and request_id:
        initial_state["_db"] = db

    # Run the LangGraph state machine (supervisor node handles DB persistence)
    final_state = triage_app.invoke(initial_state)
    final_state.pop("_db", None)

    return final_state


# ---------------------------------------------------------------------------
# CLI test runner
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_inputs = [
        "I was charged twice this month for the Pro plan. Please refund ACC-2841.",
        "Our API integration returned 503 error at 14:00 UTC. All calls are failing.",
        "I need to request PTO for next week. First 90 days employee here.",
        "asdkjhasd qwerty nonononono fix please",
    ]

    print("\n" + "=" * 70)
    print("  OPS TRIAGE COPILOT — LANGGRAPH MULTI-AGENT STATE MACHINE TEST")
    print("=" * 70)

    for i, inp in enumerate(test_inputs, 1):
        print(f"\n--- Test Case #{i} ---")
        print(f"Input: \"{inp}\"")
        res = run_triage_flow(inp, request_id=i)
        print(f"Category:     {res.get('category')} (confidence: {res.get('confidence'):.2f})")
        print(f"Escalated:    {res.get('escalated')}")
        print(f"Ticket ID:    {res.get('ticket_id')}")
        print(f"Doc Sources:  {res.get('doc_sources')}")
        print(f"Response:     {res.get('final_response')}")
        print(f"Agent Trace:  {[step['agent'] for step in res.get('audit_trail', [])]}")
