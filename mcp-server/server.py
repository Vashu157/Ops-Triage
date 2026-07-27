"""
server.py — Ops Triage Copilot MCP Ticketing Server

Exposes 7 tools to any MCP-compatible client (Claude Desktop, LangGraph agents):

  create_ticket   — Open a new support/ops ticket
  get_ticket      — Fetch a ticket by ID
  update_ticket   — Mutate status, priority, assignee, add notes
  close_ticket    — Mark resolved with a resolution summary
  list_tickets    — List with optional status/category/priority filters
  search_tickets  — Full-text search across title + description + tags
  get_ticket_stats — Dashboard-level aggregate counts by status/category

Transport: stdio (default — works with Claude Desktop and LangGraph)

Usage:
    python mcp-server/server.py

Claude Desktop config (~/.config/claude/claude_desktop_config.json):
    See mcp-server/claude_desktop_config.json in this repo.
"""

import logging
import os
import sys
from typing import Optional

# Ensure the mcp-server directory is on sys.path so ticketing_db can be imported
# regardless of how this script is invoked (python server.py or via mcp run)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server.fastmcp import FastMCP

import ticketing_db as _tdb
from ticketing_db import (
    close_ticket as db_close_ticket,
    create_ticket as db_create_ticket,
    ensure_schema,
    get_stats,
    get_ticket as db_get_ticket,
    list_tickets as db_list_tickets,
    search_tickets as db_search_tickets,
    update_ticket as db_update_ticket,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | mcp-ticketing | %(message)s",
    stream=sys.stderr,   # stdout is reserved for MCP protocol frames
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# FastMCP server instance
# ---------------------------------------------------------------------------
mcp = FastMCP(
    name="ops-triage-ticketing",
    instructions=(
        "You are connected to the Ops Triage ticketing system. "
        "Use these tools to manage support tickets: create new ones, "
        "update their status, close them with a resolution, search, and list. "
        "Always confirm the ticket ID after creating or updating a ticket."
    ),
)

# Ensure DB tables exist before any tool call
ensure_schema()
log.info("MCP Ticketing Server initialised. DB: %s", os.getenv("DATABASE_PATH", "ops_triage.db"))


# ===========================================================================
# Tool 1 — create_ticket
# ===========================================================================

@mcp.tool()
def create_ticket(
    title: str,
    description: str,
    category: str = "unknown",
    priority: str = "medium",
    assignee: Optional[str] = None,
    tags: Optional[str] = None,
) -> dict:
    """
    Create a new ticket in the ops triage system.

    Args:
        title:       Short summary of the issue (max ~80 chars)
        description: Full details of the request or problem
        category:    One of: billing | technical | ops | unknown
        priority:    One of: low | medium | high | critical
        assignee:    Team or person responsible (e.g. "billing-team")
        tags:        Comma-separated labels (e.g. "billing,refund,urgent")

    Returns:
        Full ticket record including the assigned ticket ID.
    """
    log.info("create_ticket | category=%s priority=%s title=%.60s", category, priority, title)
    ticket = db_create_ticket(
        title=title,
        description=description,
        category=category,
        priority=priority,
        assignee=assignee,
        tags=tags,
    )
    log.info("create_ticket | created ticket_id=%d", ticket["id"])
    return {
        "success": True,
        "ticket_id": ticket["id"],
        "ticket": ticket,
        "message": f"Ticket #{ticket['id']} created successfully with status 'open'.",
    }


# ===========================================================================
# Tool 2 — get_ticket
# ===========================================================================

@mcp.tool()
def get_ticket(ticket_id: int) -> dict:
    """
    Fetch the full details of a ticket by its ID.

    Args:
        ticket_id: The numeric ID of the ticket to retrieve.

    Returns:
        Full ticket record, or an error message if not found.
    """
    log.info("get_ticket | ticket_id=%d", ticket_id)
    ticket = db_get_ticket(ticket_id)
    if ticket is None:
        return {"success": False, "error": f"Ticket #{ticket_id} not found."}
    return {"success": True, "ticket": ticket}


# ===========================================================================
# Tool 3 — update_ticket
# ===========================================================================

@mcp.tool()
def update_ticket(
    ticket_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee: Optional[str] = None,
    notes: Optional[str] = None,
    tags: Optional[str] = None,
) -> dict:
    """
    Update one or more fields of an existing ticket.

    Only the fields you provide will be changed; others stay as-is.
    'notes' are appended to the description as a timestamped work log entry.

    Args:
        ticket_id: ID of the ticket to update.
        status:    New status: open | in_progress | escalated | resolved | closed
        priority:  New priority: low | medium | high | critical
        assignee:  New owner/team (e.g. "engineering-oncall")
        notes:     Text to append to the ticket description as a work log note.
        tags:      Replace existing tags (comma-separated string).

    Returns:
        Updated ticket record.
    """
    log.info(
        "update_ticket | ticket_id=%d status=%s priority=%s",
        ticket_id, status, priority,
    )
    try:
        ticket = db_update_ticket(
            ticket_id=ticket_id,
            status=status,
            priority=priority,
            assignee=assignee,
            notes=notes,
            tags=tags,
        )
        return {
            "success": True,
            "ticket_id": ticket_id,
            "ticket": ticket,
            "message": f"Ticket #{ticket_id} updated successfully.",
        }
    except ValueError as e:
        return {"success": False, "error": str(e)}


# ===========================================================================
# Tool 4 — close_ticket
# ===========================================================================

@mcp.tool()
def close_ticket(ticket_id: int, resolution: str) -> dict:
    """
    Close a ticket and record the resolution.

    Sets the ticket status to 'closed' and stores the resolution summary.
    Use this when the issue has been fully resolved.

    Args:
        ticket_id:  ID of the ticket to close.
        resolution: A clear, concise description of how the issue was resolved.

    Returns:
        Updated (closed) ticket record.
    """
    log.info("close_ticket | ticket_id=%d resolution=%.80s", ticket_id, resolution)
    try:
        ticket = db_close_ticket(ticket_id=ticket_id, resolution=resolution)
        return {
            "success": True,
            "ticket_id": ticket_id,
            "ticket": ticket,
            "message": f"Ticket #{ticket_id} has been closed.",
        }
    except ValueError as e:
        return {"success": False, "error": str(e)}


# ===========================================================================
# Tool 5 — list_tickets
# ===========================================================================

@mcp.tool()
def list_tickets(
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 20,
) -> dict:
    """
    List tickets with optional filters. Returns newest-first.

    Args:
        status:   Filter by status: open | in_progress | escalated | resolved | closed
        category: Filter by category: billing | technical | ops | unknown
        priority: Filter by priority: low | medium | high | critical
        limit:    Max number of results to return (default 20, max 100).

    Returns:
        List of matching ticket records and a total count.
    """
    log.info(
        "list_tickets | status=%s category=%s priority=%s limit=%d",
        status, category, priority, limit,
    )
    limit = min(limit, 100)
    tickets = db_list_tickets(
        status=status,
        category=category,
        priority=priority,
        limit=limit,
    )
    return {
        "success": True,
        "count": len(tickets),
        "tickets": tickets,
    }


# ===========================================================================
# Tool 6 — search_tickets
# ===========================================================================

@mcp.tool()
def search_tickets(query: str, limit: int = 10) -> dict:
    """
    Search for tickets using a keyword query.

    Searches across ticket title, description, and tags using a
    case-insensitive partial match. Useful when you know part of the
    issue but not the exact ticket ID.

    Args:
        query: Keyword or phrase to search for (e.g. "double charge", "SSO broken")
        limit: Max number of results (default 10).

    Returns:
        List of matching tickets ordered by recency.
    """
    log.info("search_tickets | query=%s limit=%d", query, limit)
    tickets = db_search_tickets(query_text=query, limit=limit)
    return {
        "success": True,
        "query": query,
        "count": len(tickets),
        "tickets": tickets,
    }


# ===========================================================================
# Tool 7 — get_ticket_stats
# ===========================================================================

@mcp.tool()
def get_ticket_stats() -> dict:
    """
    Return aggregate statistics across all tickets in the system.

    Provides counts broken down by status (open, in_progress, escalated,
    resolved, closed) and by category (billing, technical, ops, unknown).
    Useful for supervisor agent decisions and dashboard metrics.

    Returns:
        Dict of aggregate counts.
    """
    log.info("get_ticket_stats")
    stats = get_stats()
    return {"success": True, "stats": stats}


# ===========================================================================
# Entrypoint
# ===========================================================================

if __name__ == "__main__":
    log.info("Starting MCP Ticketing Server via stdio transport...")
    mcp.run(transport="stdio")
