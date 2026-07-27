"""
test_mcp_tools.py — Standalone test for all 7 MCP tool functions.

Tests the underlying ticketing_db functions directly (no MCP protocol needed).
Run this to confirm the DB layer works before wiring into LangGraph.

Usage:
    python mcp-server/test_mcp_tools.py
"""

import sys
import os

# Add mcp-server directory to path so ticketing_db can be imported directly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ticketing_db import (
    close_ticket,
    create_ticket,
    ensure_schema,
    get_stats,
    get_ticket,
    list_tickets,
    search_tickets,
    update_ticket,
)

# Use an isolated test DB so we don't pollute the real data
import ticketing_db as _db
_db.DB_PATH = ":memory:"

# Bootstrap schema on the in-memory DB
ensure_schema()


def separator(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def ok(label: str, condition: bool):
    icon = "[PASS]" if condition else "[FAIL]"
    print(f"  {icon} {label}")
    if not condition:
        raise AssertionError(f"Test failed: {label}")


# ---------------------------------------------------------------------------
# Test 1 — create_ticket
# ---------------------------------------------------------------------------
separator("Test 1: create_ticket")

t = create_ticket(
    title="Double charge on Pro plan July 2025",
    description="Customer ACC-2841 reports two identical charges of $99 on July 1st.",
    category="billing",
    priority="high",
    assignee="billing-team",
    tags="billing,duplicate-charge",
)
ok("Returns a dict", isinstance(t, dict))
ok("Has an id", "id" in t and isinstance(t["id"], int))
ok("Status is 'open'", t["status"] == "open")
ok("Category is billing", t["category"] == "billing")
ok("Priority is high", t["priority"] == "high")
print(f"  Created ticket_id={t['id']}")
ticket_id = t["id"]


# ---------------------------------------------------------------------------
# Test 2 — get_ticket
# ---------------------------------------------------------------------------
separator("Test 2: get_ticket")

fetched = get_ticket(ticket_id)
ok("Ticket found", fetched is not None)
ok("ID matches", fetched["id"] == ticket_id)
ok("Title matches", "Double charge" in fetched["title"])

missing = get_ticket(999999)
ok("Missing ticket returns None", missing is None)


# ---------------------------------------------------------------------------
# Test 3 — update_ticket (status change + note)
# ---------------------------------------------------------------------------
separator("Test 3: update_ticket")

updated = update_ticket(
    ticket_id=ticket_id,
    status="in_progress",
    notes="Confirmed duplicate transaction on payment gateway. Escalating to finance.",
)
ok("Status updated", updated["status"] == "in_progress")
ok("Note appended to description", "Confirmed duplicate" in updated["description"])

# Update priority
updated2 = update_ticket(ticket_id=ticket_id, priority="critical")
ok("Priority updated", updated2["priority"] == "critical")


# ---------------------------------------------------------------------------
# Test 4 — close_ticket
# ---------------------------------------------------------------------------
separator("Test 4: close_ticket")

closed = close_ticket(
    ticket_id=ticket_id,
    resolution="Duplicate charge of $99 reversed via Stripe refund API. Customer notified.",
)
ok("Status is 'closed'", closed["status"] == "closed")
ok("Resolution recorded", "Stripe refund" in closed["resolution"])


# ---------------------------------------------------------------------------
# Test 5 — list_tickets (create extras for filter tests)
# ---------------------------------------------------------------------------
separator("Test 5: list_tickets")

t2 = create_ticket("API returning 503 errors", "Enterprise client reports all API calls failing.", category="technical", priority="critical")
t3 = create_ticket("PTO policy question", "New hire asking about first-90-days PTO.", category="ops", priority="low")
t4 = create_ticket("CORS error on React app", "Getting CORS on /api/v2/users.", category="technical", priority="medium")

all_tickets = list_tickets()
ok("Returns a list", isinstance(all_tickets, list))
ok("Has 4 tickets total", len(all_tickets) == 4)

billing_only = list_tickets(category="billing")
ok("Billing filter returns 1", len(billing_only) == 1)

tech_tickets = list_tickets(category="technical")
ok("Technical filter returns 2", len(tech_tickets) == 2)

critical_tickets = list_tickets(priority="critical")
ok("Critical filter returns 2", len(critical_tickets) == 2)

closed_tickets = list_tickets(status="closed")
ok("Closed filter returns 1", len(closed_tickets) == 1)

limited = list_tickets(limit=2)
ok("Limit works", len(limited) == 2)


# ---------------------------------------------------------------------------
# Test 6 — search_tickets
# ---------------------------------------------------------------------------
separator("Test 6: search_tickets")

results = search_tickets("503")
ok("Search finds '503'", len(results) >= 1)
ok("Correct ticket found", any("503" in r["description"] or "503" in r["title"] for r in results))

results2 = search_tickets("CORS")
ok("Search finds 'CORS'", len(results2) >= 1)

results3 = search_tickets("zzzzzznomatch")
ok("Search returns empty for no match", len(results3) == 0)


# ---------------------------------------------------------------------------
# Test 7 — get_stats
# ---------------------------------------------------------------------------
separator("Test 7: get_ticket_stats")

stats = get_stats()
ok("Stats is a dict", isinstance(stats, dict))
ok("Total = 4", stats["total"] == 4)
ok("Closed = 1", stats["closed_count"] == 1)
ok("Billing = 1", stats["billing_count"] == 1)
ok("Technical = 2", stats["technical_count"] == 2)
ok("Ops = 1", stats["ops_count"] == 1)
ok("Critical = 2", stats["critical_count"] == 2)


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------
separator("Test 8: Error handling")

try:
    update_ticket(ticket_id=999999, status="open")
    ok("Should have raised ValueError", False)
except ValueError as e:
    ok("ValueError raised for missing ticket", "not found" in str(e).lower())

try:
    close_ticket(ticket_id=999999, resolution="nope")
    ok("Should have raised ValueError", False)
except ValueError as e:
    ok("ValueError raised for close missing ticket", "not found" in str(e).lower())


# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
print(f"\n{'='*60}")
print("  ALL TESTS PASSED")
print(f"{'='*60}\n")
