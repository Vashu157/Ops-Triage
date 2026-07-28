"""
escalation_agent.py — Escalation Agent for Ops Triage Copilot.

Role:
  - Fires when router confidence < 0.65 or category is 'unknown'.
  - Flags request as escalated for human review.
  - Generates clear escalation summary and reason.
"""

from typing import Any


def run_escalation_agent(
    raw_input: str,
    category: str,
    confidence: float,
    router_reasoning: str,
) -> dict[str, Any]:
    """Execute escalation logic."""
    if category == "unknown":
        reason = f"Request category could not be confidently determined (confidence: {confidence:.2f}). Input text may be ambiguous or unclassifiable."
    else:
        reason = f"Classification confidence ({confidence:.2f}) is below safety threshold (0.65). Category suggested: '{category}'."

    escalation_msg = (
        f"ESCALATED TO HUMAN REVIEW: {reason} "
        "Request routed to senior human agent queue for manual verification."
    )

    return {
        "escalated": True,
        "escalation_reason": reason,
        "action_taken": escalation_msg,
    }


def escalation_node(state: dict) -> dict:
    """LangGraph escalation node function."""
    raw_input = state.get("raw_input", "")
    category = state.get("category", "unknown")
    confidence = state.get("confidence", 0.0)
    router_reasoning = state.get("router_reasoning", "")

    res = run_escalation_agent(
        raw_input=raw_input,
        category=category,
        confidence=confidence,
        router_reasoning=router_reasoning,
    )

    audit = state.get("audit_trail", [])
    audit.append({
        "agent": "escalation",
        "escalated": True,
        "reason": res["escalation_reason"],
    })

    return {
        **state,
        "escalated": True,
        "escalation_reason": res["escalation_reason"],
        "action_taken": res["action_taken"],
        "audit_trail": audit,
    }
