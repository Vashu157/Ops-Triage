# Acme Corp — Outage Response Procedure
**Document ID:** outage_procedure | **Category:** Technical | **Last Updated:** 2025-05-20

## Detecting an Outage
An outage is declared when any of the following occur:
- Error rate on core API endpoints exceeds **5%** for >2 minutes (Datadog alert).
- Dashboard is inaccessible for >1 minute.
- Customer-reported P1 issue confirmed by engineering.
- PagerDuty fires an "Availability" alert.

## Immediate Response (First 5 Minutes)

### Step 1 — Acknowledge
- Acknowledge the PagerDuty alert immediately.
- Post in `#incidents`: `@here Investigating potential outage. Gathering info.`

### Step 2 — Assess Scope
Determine:
- Which service(s) are affected? (API, dashboard, webhooks, background jobs)
- Which regions? (US-East, US-West, EU)
- Is it a full outage or partial degradation?
- What percentage of requests are failing?

### Step 3 — Declare Severity
- Full API outage → **P1**. Notify VP Engineering and CTO immediately.
- Partial degradation (>20% of requests failing) → **P2**.
- <20% degradation → **P3**, monitor closely.

## First 30 Minutes — Triage

### Common Runbooks
| Symptom | Likely Cause | First Check |
|---|---|---|
| All API 503s | Load balancer / upstream issue | Check AWS ALB health, target group |
| Database errors | DB overload or connection pool exhaustion | Check RDS metrics, connection count |
| Auth failures | Auth service down | Check auth service logs, Cognito/Okta status |
| Slow responses | Resource exhaustion | Check CPU/memory, check for runaway queries |
| Webhook failures | Queue backlog | Check SQS/Kafka queue depth |

### Investigation Tools
- **Datadog**: Metrics, APM traces — `datadog.acmecorp.com`
- **CloudWatch**: AWS infrastructure metrics
- **PagerDuty**: Alert history and escalation — `acmecorp.pagerduty.com`
- **Logs**: `logs.acmecorp.com` (Splunk)

## Customer Communication

### Status Page Updates
Update `status.acmecorp.com` within **10 minutes** of declaring a P1/P2:
1. Post "Investigating" status.
2. Update every 30 minutes with latest findings.
3. Post "Monitoring" when fix is deployed.
4. Post "Resolved" when fully confirmed.

### Enterprise Customer Notification
- CSM sends personal notification to Enterprise customers via email and Slack within 15 minutes.
- Template: `"We are aware of a service disruption affecting [X]. Our team is actively working on a resolution. We will update you every 30 minutes."`

## Resolution and Post-Incident

### Declaring Resolution
- Error rate returns to baseline (<0.1%) for >5 minutes.
- All systems confirmed operational across all regions.
- Status page updated to "Resolved."

### Post-Incident Review (PIR)
Required for all P1 incidents, optional for P2:
- PIR document due within **48 hours**.
- Template available in Confluence: `confluence.acmecorp.com/pir-template`.
- Includes: timeline, root cause, impact, remediation steps, action items.
- PIR reviewed in weekly engineering meeting.
