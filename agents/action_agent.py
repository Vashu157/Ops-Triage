"""
action_agent.py — Action Agent for Ops Triage Copilot.

Role:
  - Takes the classified category, confidence, and RAG summary context.
  - Calls MCP tools (via mcp-server ticketing_db) to create a ticket.
  - Generates an actionable resolution note or ticket draft.
"""

import sys
import os
from typing import Any, Optional

# Ensure mcp-server directory is accessible
sys.path.insert(0, str(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/mcp-server"))

from ticketing_db import create_ticket as mcp_create_ticket


def determine_priority(raw_input: str, category: str) -> str:
    """Infer priority based on keywords in input."""
    t = raw_input.lower()
    if any(k in t for k in ["outage", "critical", "503", "down", "breach", "locked out", "sso broken"]):
        return "critical"
    if any(k in t for k in ["urgent", "double charge", "refund", "failed", "error", "webhook", "high"]):
        return "high"
    if any(k in t for k in ["how to", "question", "info", "pto", "low"]):
        return "low"
    return "medium"


def run_action_agent(
    raw_input: str,
    category: str,
    rag_summary: Optional[str] = None,
    sources: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    Execute the action agent.

    Creates a ticket via MCP ticketing tools with appropriate category, priority,
    tags, and initial work log note from RAG context.
    """
    priority = determine_priority(raw_input, category)
    assignee = f"{category}-team" if category in {"billing", "technical", "ops"} else "triage-queue"

    # Title: first 75 chars of raw_input
    title = raw_input[:75].rstrip() + ("..." if len(raw_input) > 75 else "")

    # Build description including RAG context reference
    description = raw_input
    if rag_summary and "No relevant" not in rag_summary:
        description += f"\n\n--- RAG Knowledge Context ---\n{rag_summary}"

    tags = f"{category},auto-triaged"
    if sources:
        tags += "," + ",".join([s.replace(".md", "") for s in sources[:3]])

    # Call MCP tool
    ticket = mcp_create_ticket(
        title=title,
        description=description,
        category=category,
        priority=priority,
        assignee=assignee,
        tags=tags,
    )

    action_text = (
        f"Created {priority.upper()} priority ticket #{ticket['id']} assigned to {assignee}. "
        f"Grounded with {len(sources or [])} KB source(s)."
    )

    return {
        "action_taken": action_text,
        "ticket_id": ticket["id"],
        "ticket": ticket,
        "tool_calls": [
            {
                "tool": "create_ticket",
                "args": {
                    "title": title,
                    "category": category,
                    "priority": priority,
                    "assignee": assignee,
                },
                "result": f"Ticket #{ticket['id']} created",
            }
        ],
    }


def action_node(state: dict) -> dict:
    """LangGraph action node function."""
    raw_input = state.get("raw_input", "")
    category = state.get("category", "unknown")
    rag_summary = state.get("rag_summary")
    sources = state.get("doc_sources", [])

    res = run_action_agent(
        raw_input=raw_input,
        category=category,
        rag_summary=rag_summary,
        sources=sources,
    )

    audit = state.get("audit_trail", [])
    audit.append({
        "agent": "action",
        "action": res["action_taken"],
        "ticket_id": res["ticket_id"],
        "tool_calls": res["tool_calls"],
    })

    return {
        **state,
        "action_taken": res["action_taken"],
        "ticket_id": res["ticket_id"],
        "tool_calls": res["tool_calls"],
        "audit_trail": audit,
    }
