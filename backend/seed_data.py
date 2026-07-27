"""
seed_data.py — Generates 30 realistic mock incoming requests + tickets.

Usage:
    python -m backend.seed_data           # seed the default DB
    python -m backend.seed_data --reset   # drop all data first, then seed
"""

import argparse
import json
import random
import sys
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from backend.database import (
    AgentDecision,
    AuditLog,
    IncomingRequest,
    Ticket,
    create_tables,
    engine,
)

# ---------------------------------------------------------------------------
# Seed data definitions
# ---------------------------------------------------------------------------

MOCK_REQUESTS = [
    # ── BILLING (10) ──────────────────────────────────────────────────────
    {
        "raw_input": "I was charged twice for the Pro plan this month. My account is ACC-2841. Please refund the duplicate charge.",
        "source": "email",
        "category": "billing",
        "priority": "high",
    },
    {
        "raw_input": "My invoice shows $299 but our contract says $249. Who do I contact to get this corrected?",
        "source": "api",
        "category": "billing",
        "priority": "medium",
    },
    {
        "raw_input": "We cancelled our subscription on June 15th but got charged on July 1st. Please explain.",
        "source": "email",
        "category": "billing",
        "priority": "high",
    },
    {
        "raw_input": "How do I upgrade from the Starter plan to Business? Will I be prorated?",
        "source": "slack",
        "category": "billing",
        "priority": "low",
    },
    {
        "raw_input": "Our payment failed last week but the system shows the invoice as 'paid'. Very confused.",
        "source": "email",
        "category": "billing",
        "priority": "medium",
    },
    {
        "raw_input": "I need a copy of all invoices from Q1 2025 for our auditors. Can you export them?",
        "source": "manual",
        "category": "billing",
        "priority": "low",
    },
    {
        "raw_input": "We're a nonprofit — are there any discounts available on the Enterprise plan?",
        "source": "api",
        "category": "billing",
        "priority": "low",
    },
    {
        "raw_input": "My credit card expired and I updated it but the system still shows payment failed. Please check.",
        "source": "email",
        "category": "billing",
        "priority": "high",
    },
    {
        "raw_input": "Can I pay annually instead of monthly? What's the discount percentage?",
        "source": "slack",
        "category": "billing",
        "priority": "low",
    },
    {
        "raw_input": "We have 5 users but got charged for 10. The admin portal shows only 5 seats used.",
        "source": "email",
        "category": "billing",
        "priority": "high",
    },
    # ── TECHNICAL (10) ─────────────────────────────────────────────────────
    {
        "raw_input": "Our API integration started returning 503 errors at 14:00 UTC. All requests are failing. We're on Enterprise SLA.",
        "source": "api",
        "category": "technical",
        "priority": "critical",
    },
    {
        "raw_input": "Webhooks stopped firing after your deployment yesterday. Events are queuing but not being delivered.",
        "source": "email",
        "category": "technical",
        "priority": "high",
    },
    {
        "raw_input": "The dashboard loads fine but the Analytics page shows a blank screen in Chrome. Works on Firefox.",
        "source": "api",
        "category": "technical",
        "priority": "medium",
    },
    {
        "raw_input": "SSO login via Okta is broken since today morning. Users are locked out. This is affecting all 200 employees.",
        "source": "slack",
        "category": "technical",
        "priority": "critical",
    },
    {
        "raw_input": "How do I set up a webhook for the `order.completed` event? The docs link is broken.",
        "source": "manual",
        "category": "technical",
        "priority": "low",
    },
    {
        "raw_input": "Data export via the API is returning incomplete results — only the first 100 records instead of 4,500.",
        "source": "email",
        "category": "technical",
        "priority": "high",
    },
    {
        "raw_input": "Getting a CORS error when calling /api/v2/users from our React app. The domain is whitelisted in our settings.",
        "source": "api",
        "category": "technical",
        "priority": "medium",
    },
    {
        "raw_input": "Rate limiting kicking in at 50 req/min but our plan says 500 req/min. Something's wrong.",
        "source": "email",
        "category": "technical",
        "priority": "high",
    },
    {
        "raw_input": "Is there a sandbox environment for testing integrations without affecting production data?",
        "source": "slack",
        "category": "technical",
        "priority": "low",
    },
    {
        "raw_input": "The mobile app crashes on launch on iOS 17.5. Our users are reporting this en masse since your last update.",
        "source": "email",
        "category": "technical",
        "priority": "critical",
    },
    # ── OPS (7) ────────────────────────────────────────────────────────────
    {
        "raw_input": "I need to request access to the production database for the upcoming audit. Who approves this?",
        "source": "manual",
        "category": "ops",
        "priority": "medium",
    },
    {
        "raw_input": "New vendor onboarding: we need to set up NDAs and system access for DataSync Inc. starting August 1st.",
        "source": "email",
        "category": "ops",
        "priority": "medium",
    },
    {
        "raw_input": "Can you confirm the PTO policy for new employees in their first 90 days? HR sent conflicting info.",
        "source": "slack",
        "category": "ops",
        "priority": "low",
    },
    {
        "raw_input": "We need to migrate our data from the EU region to US-East. What's the process and estimated downtime?",
        "source": "api",
        "category": "ops",
        "priority": "high",
    },
    {
        "raw_input": "Requesting an emergency change window this Saturday 02:00–04:00 UTC for a hotfix deployment.",
        "source": "manual",
        "category": "ops",
        "priority": "high",
    },
    {
        "raw_input": "Our SOC 2 audit starts next week. I need the latest penetration test report and security questionnaire.",
        "source": "email",
        "category": "ops",
        "priority": "high",
    },
    {
        "raw_input": "Employee offboarding request for John Smith (john.smith@acme.com) — last day is July 31st. Please revoke all access.",
        "source": "manual",
        "category": "ops",
        "priority": "medium",
    },
    # ── UNKNOWN / ESCALATE (3) ─────────────────────────────────────────────
    {
        "raw_input": "asdkjh asdlkjhasd lkjhasd. nothing makes sense anymore please fix it",
        "source": "api",
        "category": "unknown",
        "priority": "low",
    },
    {
        "raw_input": "I need help but I can't tell you with what. It's very urgent though.",
        "source": "email",
        "category": "unknown",
        "priority": "medium",
    },
    {
        "raw_input": "This is the third time I'm writing about the same issue. Nobody is helping me.",
        "source": "email",
        "category": "unknown",
        "priority": "high",
    },
]

# Pre-baked agent decision traces for seeded requests (realistic demo data)
MOCK_TRACES = {
    "billing": {
        "router": {"decision": "billing", "confidence": 0.91, "reasoning": "Keywords: charged, invoice, refund, subscription"},
        "rag": {"docs_retrieved": 3, "sources": ["billing_policy.md", "refund_policy.md", "plan_tiers.md"]},
        "action": {"tool": "create_ticket", "result": "Ticket created"},
        "supervisor": {"outcome": "resolved", "response": "Billing ticket created. Team will respond within 24h."},
    },
    "technical": {
        "router": {"decision": "technical", "confidence": 0.87, "reasoning": "Keywords: API, error, 503, integration"},
        "rag": {"docs_retrieved": 4, "sources": ["tech_escalation_runbook.md", "api_rate_limits.md"]},
        "action": {"tool": "create_ticket", "result": "Critical ticket created"},
        "supervisor": {"outcome": "escalated", "response": "Critical technical issue escalated to engineering on-call."},
    },
    "ops": {
        "router": {"decision": "ops", "confidence": 0.83, "reasoning": "Keywords: access, onboarding, PTO, policy"},
        "rag": {"docs_retrieved": 2, "sources": ["access_provisioning.md", "vendor_onboarding.md"]},
        "action": {"tool": "create_ticket", "result": "Ops ticket created"},
        "supervisor": {"outcome": "resolved", "response": "Ops request logged and routed to the appropriate team."},
    },
    "unknown": {
        "router": {"decision": "unknown", "confidence": 0.31, "reasoning": "Insufficient signal to classify"},
        "escalation": {"reason": "Confidence below threshold (0.65). Human review required."},
        "supervisor": {"outcome": "escalated", "response": "Request escalated to human agent for review."},
    },
}


# ---------------------------------------------------------------------------
# Seeding logic
# ---------------------------------------------------------------------------

def seed(reset: bool = False):
    create_tables()
    with Session(engine) as db:
        if reset:
            print("[!] Resetting all data...")
            db.query(AuditLog).delete()
            db.query(AgentDecision).delete()
            db.query(IncomingRequest).delete()
            db.query(Ticket).delete()
            db.commit()
            print("[OK] All tables cleared")

        # Check if already seeded
        existing = db.query(IncomingRequest).count()
        if existing > 0 and not reset:
            print(f"[INFO] Database already has {existing} requests. Use --reset to re-seed.")
            return

        print(f"[*] Seeding {len(MOCK_REQUESTS)} mock requests...")

        for i, req_data in enumerate(MOCK_REQUESTS):
            category = req_data["category"]
            priority = req_data["priority"]

            # Spread created_at over the last 14 days for realistic timeline
            days_ago = random.randint(0, 13)
            hours_ago = random.randint(0, 23)
            created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)

            # 1. Incoming request
            status = "processed" if category != "unknown" else "processed"
            db_req = IncomingRequest(
                raw_input=req_data["raw_input"],
                source=req_data["source"],
                status=status,
                created_at=created_at,
                updated_at=created_at,
            )
            db.add(db_req)
            db.flush()  # get the ID

            # 2. Create a ticket for non-unknown requests
            ticket_id = None
            if category != "unknown":
                ticket_status = random.choice(["open", "in_progress", "resolved"])
                if priority == "critical":
                    ticket_status = "escalated"
                title = req_data["raw_input"][:80].rstrip() + ("..." if len(req_data["raw_input"]) > 80 else "")
                ticket = Ticket(
                    title=title,
                    description=req_data["raw_input"],
                    category=category,
                    priority=priority,
                    status=ticket_status,
                    resolution="Resolved by support team." if ticket_status == "resolved" else None,
                    assignee=f"{category}-team",
                    tags=f"{category},seeded",
                    created_at=created_at,
                    updated_at=created_at,
                )
                db.add(ticket)
                db.flush()
                ticket_id = ticket.id
                db_req.ticket_id = ticket_id

            # 3. Agent decisions (realistic trace)
            trace = MOCK_TRACES.get(category, MOCK_TRACES["unknown"])
            agent_order = ["router", "rag", "action", "supervisor"] if category != "unknown" else ["router", "escalation", "supervisor"]
            decision_time = created_at

            for agent_name in agent_order:
                t = trace.get(agent_name, {})
                if agent_name == "router":
                    decision_text = f"Classified as '{category}' with confidence {t.get('confidence', 0.5):.2f}. Reasoning: {t.get('reasoning', 'N/A')}"
                    confidence = t.get("confidence", 0.5)
                    escalated = False
                elif agent_name == "rag":
                    docs = t.get("sources", [])
                    decision_text = f"Retrieved {t.get('docs_retrieved', 0)} document(s): {', '.join(docs)}"
                    confidence = None
                    escalated = False
                elif agent_name == "action":
                    decision_text = f"Tool called: {t.get('tool', 'N/A')} — {t.get('result', 'N/A')}"
                    confidence = None
                    escalated = False
                elif agent_name == "escalation":
                    decision_text = t.get("reason", "Escalated")
                    confidence = 0.31
                    escalated = True
                else:  # supervisor
                    decision_text = t.get("response", "Completed")
                    confidence = None
                    escalated = category == "unknown"

                retrieved_docs_json = json.dumps(trace.get("rag", {}).get("sources", [])) if agent_name == "rag" else None
                tool_calls_json = json.dumps([{"tool": trace.get("action", {}).get("tool", ""), "result": trace.get("action", {}).get("result", "")}]) if agent_name == "action" else None

                decision_time = decision_time + timedelta(seconds=random.randint(1, 5))
                ad = AgentDecision(
                    request_id=db_req.id,
                    agent_name=agent_name,
                    decision=decision_text,
                    confidence=confidence,
                    retrieved_docs=retrieved_docs_json,
                    tool_calls=tool_calls_json,
                    escalated=escalated,
                    duration_ms=random.randint(150, 3000),
                    created_at=decision_time,
                )
                db.add(ad)

            # 4. Audit log entries
            events = [
                ("REQUEST_INGESTED", "system", {"source": req_data["source"]}),
                ("ROUTER_COMPLETED", "router", {"category": category, "confidence": trace.get("router", {}).get("confidence", 0.5)}),
            ]
            if category != "unknown":
                events += [
                    ("RAG_COMPLETED", "rag", {"docs_retrieved": trace.get("rag", {}).get("docs_retrieved", 0)}),
                    ("TICKET_CREATED", "action", {"ticket_id": ticket_id}),
                    ("TRIAGE_RESOLVED", "supervisor", {"outcome": "resolved"}),
                ]
            else:
                events += [
                    ("ESCALATION_TRIGGERED", "escalation", {"reason": "confidence_too_low"}),
                    ("TRIAGE_ESCALATED", "supervisor", {"outcome": "escalated"}),
                ]

            audit_time = created_at
            for evt_type, actor, details in events:
                audit_time = audit_time + timedelta(seconds=random.randint(1, 3))
                al = AuditLog(
                    request_id=db_req.id,
                    event_type=evt_type,
                    details=json.dumps(details),
                    actor=actor,
                    created_at=audit_time,
                )
                db.add(al)

        db.commit()
        print(f"[DONE] Seeded {len(MOCK_REQUESTS)} requests with tickets, agent decisions, and audit logs.")
        print("   Run: uvicorn backend.main:app --reload -> http://localhost:8000/docs")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the Ops Triage Copilot database with mock data.")
    parser.add_argument("--reset", action="store_true", help="Clear all data before seeding")
    args = parser.parse_args()
    seed(reset=args.reset)
