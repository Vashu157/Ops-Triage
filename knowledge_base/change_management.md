# Acme Corp — Change Management Policy
**Document ID:** change_management | **Category:** Ops | **Last Updated:** 2025-03-01

## Purpose
To ensure that changes to production systems are planned, reviewed, and executed safely, minimizing risk to service availability and data integrity.

## Change Types

| Type | Definition | Approval Required | Advance Notice |
|---|---|---|---|
| Standard | Routine, pre-approved changes (deployments, config updates) | Team Lead | 48 hours |
| Normal | Non-routine changes with defined scope and rollback plan | Manager + Tech Lead | 5 business days |
| Emergency | Urgent fix for P1/P2 incident | On-Call Lead (post-hoc within 24h) | None |
| Major | Significant architectural changes, migrations, new integrations | Change Advisory Board (CAB) | 2 weeks |

## Change Request Submission
1. Submit a Change Request (CR) at `it.acmecorp.com/change-requests`.
2. Required fields:
   - **Title**: Brief description of the change.
   - **Type**: Standard / Normal / Emergency / Major.
   - **Impact**: What systems and users are affected.
   - **Rollback Plan**: How to revert if the change fails.
   - **Requested Window**: Preferred date/time for execution.
   - **Testing Evidence**: What was tested in staging.

## Change Advisory Board (CAB)
- CAB meets every **Tuesday at 14:00 EST**.
- Membership: VP Engineering, VP Infrastructure, CISO, CTO (for Major changes).
- CAB reviews all Major change requests and scheduled Normal changes.

## Maintenance Windows
- **Standard**: Any time with 48-hour notice.
- **Normal/Major**: Preferred Sundays 02:00–04:00 UTC (low traffic).
- **Emergency**: Any time; notify `#incidents` Slack channel immediately.

## Emergency Change Process
1. On-call lead authorizes the change verbally / via Slack.
2. Execute the change with at least one other engineer present.
3. Document everything in real-time in the incident thread.
4. Submit a Change Request ticket within **24 hours** of the change.
5. Conduct a post-incident review if change caused additional disruption.

## Rollback Criteria
A rollback must be initiated if:
- Error rate increases by >5% post-change.
- P95 latency increases by >200ms post-change.
- Any data corruption is detected.
- Customer-reported issues spike immediately after deployment.

## Communication
- Status updates for Major/Emergency changes go to `status.acmecorp.com`.
- Enterprise customers are notified directly via CSM for planned changes affecting them.
- Post-change summary posted in `#deployments` Slack channel.
