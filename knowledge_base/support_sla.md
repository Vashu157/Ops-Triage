# Acme Corp — Support SLA and Escalation Matrix
**Document ID:** support_sla | **Category:** General | **Last Updated:** 2025-06-01

## SLA by Plan

| Plan | Response Time | Resolution Target | Uptime SLA | Credit for SLA Breach |
|---|---|---|---|---|
| Starter | 3 business days | Best effort | None | None |
| Pro | 1 business day | 3 business days | 99.5% | 10% credit |
| Business | 4 hours (email), 1 hour (phone) | 1 business day | 99.9% | 25% credit |
| Enterprise | 15 minutes (critical), 1 hour (high) | Per contract | 99.99% | Per contract |

## SLA Credit Calculation
- **Pro 99.5% SLA**: If monthly uptime falls below 99.5%, customer receives a 10% credit on that month's invoice.
- **Business 99.9% SLA**: If monthly uptime falls below 99.9%, customer receives a 25% credit.
- Credits are applied automatically and visible in the billing portal within 5 business days of the incident close.

## Uptime Definition
- "Uptime" means the percentage of time that the core API and dashboard are accessible and functioning correctly.
- Scheduled maintenance (notified 48 hours in advance) does not count against uptime.
- Maintenance windows: Sundays 02:00–04:00 UTC.

## Support Channels by Plan

| Channel | Starter | Pro | Business | Enterprise |
|---|---|---|---|---|
| Email | ✅ | ✅ | ✅ | ✅ |
| Live Chat | ❌ | ✅ (business hours) | ✅ (extended) | ✅ (24/7) |
| Phone | ❌ | ❌ | ✅ (critical only) | ✅ (24/7) |
| Dedicated Slack | ❌ | ❌ | ✅ | ✅ |
| Dedicated CSM | ❌ | ❌ | ❌ | ✅ |

## Escalation Matrix

| Severity | Who Handles | Max Idle Time Before Re-escalate |
|---|---|---|
| P1 — Critical | Engineering On-Call + VP Eng | 30 minutes |
| P2 — High | Senior Support Engineer + Eng On-Call | 2 hours |
| P3 — Medium | Support Engineer | 8 hours |
| P4 — Low | Support Queue | 24 hours |

## Response vs. Resolution
- **Response Time**: Time from ticket creation to first meaningful response from Acme Corp.
- **Resolution Time**: Time from ticket creation to issue being fully resolved. This is a target, not a guarantee, except for Enterprise SLAs with financial penalties.

## Out-of-Hours Support
- Starter/Pro: No out-of-hours support. Tickets are queued and addressed next business day.
- Business: P1/P2 tickets are auto-escalated to on-call after business hours.
- Enterprise: 24/7 coverage for all P1/P2 issues via dedicated support line.

## Contacting Support
- Portal: `app.acmecorp.com/support`
- Email: support@acmecorp.com
- Enterprise hotline: +1-888-ACME-ENT
