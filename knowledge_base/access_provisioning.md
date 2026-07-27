# Acme Corp — Access Provisioning Policy
**Document ID:** access_provisioning | **Category:** Ops | **Last Updated:** 2025-03-10

## Overview
This document covers how to request, approve, and revoke access to internal systems and production environments.

## Access Request Process
1. Submit a request via the IT portal: `it.acmecorp.com/access`.
2. Specify: system name, access level needed, business justification, and duration (permanent or temporary).
3. Your direct manager receives an approval request.
4. For production database or admin access, **VP-level approval** is also required.
5. IT provisions access within **1 business day** of full approval.

## Access Levels

| Level | Examples | Approver |
|---|---|---|
| Standard | Internal tools, Slack, Jira, Confluence | Manager |
| Elevated | Staging environment, analytics dashboards | Manager + IT Lead |
| Privileged | Production DB, cloud console, secrets vault | Manager + VP + CISO |
| Emergency | Immediate prod access for incident response | On-call lead (post-hoc approval within 24h) |

## Principle of Least Privilege
- All access is granted at the **minimum level required** for the role.
- Access reviews are conducted every **90 days** — unused access is automatically revoked.
- Temporary access expires automatically after the specified duration.

## Production Database Access
- Access to the production database requires a **formal access request** with written justification.
- Approved sessions are logged, recorded, and reviewed by the security team.
- Direct write access to production databases is **never granted to support staff**.
- Read-only access for audit purposes requires VP Engineering + CISO approval.

## System Inventory
Key systems requiring provisioned access:
- **GitHub** (repos) — standard/elevated
- **AWS Console** — elevated/privileged
- **Production DB** (PostgreSQL) — privileged
- **Stripe Dashboard** — elevated
- **PagerDuty** — elevated
- **Vault** (secrets) — privileged
- **Datadog** — standard/elevated
- **HubSpot** — standard

## Emergency Access (Break Glass)
- For P1 incidents requiring immediate privileged access:
  1. Notify on-call lead via PagerDuty.
  2. Request temporary credentials from `it-emergency@acmecorp.com`.
  3. All emergency sessions are logged with full audit trail.
  4. Post-incident: submit formal access retrospective within 24 hours.

## Offboarding
- See `offboarding_procedure.md` for the full offboarding checklist.
- Access is revoked **on the last day of employment** (or immediately upon involuntary termination).
- IT automatically disables all SSO-linked accounts within 1 hour of offboarding notification.
