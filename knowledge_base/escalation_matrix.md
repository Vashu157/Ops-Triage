# Acme Corp — Escalation Matrix
**Document ID:** escalation_matrix | **Category:** General | **Last Updated:** 2025-05-01

## Purpose
This document is the single source of truth for who to contact and how, depending on issue type and severity.

## Escalation by Issue Type

### Billing Issues
| Situation | First Contact | Escalation (if no response in 1 day) |
|---|---|---|
| Invoice question | billing@acmecorp.com | Manager review via billing portal |
| Duplicate charge | billing@acmecorp.com | Ticket auto-escalates after 24h |
| Refund request | Billing portal | billing-disputes@acmecorp.com |
| Contract/pricing dispute | sales@acmecorp.com | Director of Finance |
| Enterprise billing | Your CSM | enterprise-support@acmecorp.com |

### Technical Issues
| Severity | First Contact | Escalation Path |
|---|---|---|
| P1 — Critical outage | PagerDuty on-call | VP Engineering → CTO |
| P2 — High | support@acmecorp.com (urgent flag) | Senior Support Eng → Eng On-Call |
| P3 — Medium | support@acmecorp.com | Support queue → Senior Eng |
| P4 — Low | support@acmecorp.com | Standard queue |

### Ops / Internal Requests
| Request Type | Submit To | Approver |
|---|---|---|
| System access | `it.acmecorp.com/access` | Manager (+ VP for prod) |
| New vendor | `procurement.acmecorp.com` | Manager + Finance |
| PTO request | `hr.acmecorp.com` | Direct manager |
| Change window | `it.acmecorp.com/change-requests` | Tech lead + manager |
| Security concern | security@acmecorp.com | CISO |
| Offboarding | `hr.acmecorp.com/offboarding` | HR + IT |

## Response SLAs by Escalation Level

| Level | Target Response | Target Resolution |
|---|---|---|
| Support queue | 1 business day | 3 business days |
| Senior engineer | 4 hours | 1 business day |
| On-call engineer | 1 hour | 4 hours |
| VP Engineering | 30 minutes | 2 hours |
| CTO | 15 minutes (P1 only) | 1 hour |

## When to Use the Emergency Line
The Enterprise Support Hotline (+1-888-ACME-ENT) should be used for:
- Active P1 incidents affecting production.
- Data loss or suspected security breach.
- Compliance emergencies (e.g., audit deadline, data request from authorities).

Do **not** use the emergency line for billing questions, general feature inquiries, or non-urgent technical issues.

## Key Slack Channels (Internal)
| Channel | Purpose |
|---|---|
| `#incidents` | Active incident coordination |
| `#deployments` | Deployment announcements |
| `#support-escalations` | Support → Engineering escalations |
| `#billing-ops` | Billing team coordination |
| `#it-access-requests` | IT access requests and approvals |
