# Acme Corp — Technical Escalation Runbook
**Document ID:** tech_escalation_runbook | **Category:** Technical | **Last Updated:** 2025-05-15

## Purpose
This runbook defines the escalation path for technical issues. Follow these steps in order before escalating to engineering.

## Severity Levels

| Level | Definition | Response Target | Escalation Target |
|---|---|---|---|
| P1 — Critical | Complete service outage / data loss / security breach | 15 minutes | Engineering On-Call + VP Engineering |
| P2 — High | Core feature broken, significant user impact | 1 hour | Engineering On-Call |
| P3 — Medium | Feature degraded, workaround available | 4 hours | Senior Support Engineer |
| P4 — Low | Minor issue, cosmetic bug, documentation | 1 business day | Support Queue |

## Step 1 — Initial Triage (Support Agent)
1. Reproduce the issue in a staging environment if possible.
2. Check the status page at `status.acmecorp.com` for ongoing incidents.
3. Check the internal Slack channel `#incidents` for any active investigation.
4. Gather from the customer:
   - Account ID and affected user email(s)
   - Exact error message and HTTP status code (if API issue)
   - First occurrence timestamp and timezone
   - Steps to reproduce
   - Whether the issue is intermittent or consistent

## Step 2 — P3/P4 Resolution Attempt
- Check the knowledge base for known issues matching the symptoms.
- If it's a configuration issue, guide the customer through the fix.
- If it's a known bug with a workaround, document and share it.
- Log all actions in the ticket notes field.

## Step 3 — P1/P2 Escalation
1. Create a ticket with priority="critical" or priority="high".
2. Page engineering on-call via PagerDuty: `acmecorp.pagerduty.com`.
3. Post in `#incidents` Slack channel: `@oncall P1 — [brief description] — Ticket #<ID>`.
4. Stay on the thread as the customer-facing point of contact.
5. Update the customer every 30 minutes with status until resolved.

## Step 4 — Post-Incident
- Once resolved, update ticket status to "resolved" with root cause and resolution.
- For P1/P2: Trigger a Post-Incident Review (PIR) within 48 hours.
- For Enterprise customers: Send a formal incident report within 5 business days.

## Common Technical Issues and First Steps

### API 503 / Service Unavailable
- Check `status.acmecorp.com` immediately.
- If no active incident: escalate to P1 immediately.
- Provide customer their ticket ID and ETA update.

### Authentication / SSO failures
- Verify the customer's IdP config (Okta/Google/Azure) hasn't changed recently.
- Check if it affects all users or specific ones (indicates user-level vs. org-level issue).
- See `sso_setup.md` for configuration verification steps.

### Webhook delivery failures
- Check webhook endpoint reachability (is it returning 200?).
- Verify the signing secret hasn't been rotated.
- Check `webhook_setup.md` for retry and debug steps.

### Rate limit errors (429)
- Confirm the customer's plan and its limit (see `rate_limits.md`).
- If below their plan limit, escalate to P2 — may be a rate limiter bug.

## On-Call Contacts
- Engineering On-Call: PagerDuty rotation — `acmecorp.pagerduty.com`
- VP Engineering: Sarah Chen (sarah.chen@acmecorp.com)
- CTO (P1 only): James Park (james.park@acmecorp.com)
