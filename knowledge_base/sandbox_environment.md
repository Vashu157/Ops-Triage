# Acme Corp — Sandbox Environment Guide
**Document ID:** sandbox_environment | **Category:** Technical | **Last Updated:** 2025-05-01

## Overview
The Acme Corp sandbox is an isolated testing environment that mirrors production functionality without affecting real customer data or triggering real events (emails, payments, webhooks).

## Sandbox Access
- **Base URL**: `https://sandbox.acmecorp.com/v2`
- **Dashboard**: `https://sandbox-app.acmecorp.com`
- Sandbox accounts are separate from production — create a dedicated sandbox account at sandbox-app.acmecorp.com/signup.
- Sandbox API keys are prefixed with `sk_sandbox_`.

## What the Sandbox Supports
| Feature | Sandbox | Notes |
|---|---|---|
| Full API | Yes | Same endpoints as production |
| Webhooks | Yes | Delivered to configured endpoints |
| Emails | No | Emails are suppressed (logged in dashboard only) |
| Payments | Yes (test mode) | Use Stripe test card numbers |
| SSO | Yes | Configure with your test IdP |
| Rate limits | Yes | Same limits as your production plan |
| Data isolation | Yes | No overlap with production data |

## Sandbox Limitations
- Data is purged every **30 days** automatically.
- Sandbox does not reflect production data — you must seed test data manually.
- Sandbox SLA is **best-effort** — not covered by production SLAs.
- Not available on Starter plan (Pro and above).

## Test Payment Cards (Stripe Test Mode)
| Card Number | Behavior |
|---|---|
| 4242 4242 4242 4242 | Successful payment |
| 4000 0000 0000 0002 | Declined (generic decline) |
| 4000 0000 0000 9995 | Declined (insufficient funds) |
| 4000 0025 0000 3155 | Requires 3D Secure authentication |

Use any future expiry date, any 3-digit CVV, any 5-digit ZIP code.

## Seeding Test Data
Use the Sandbox Data Seeder API:
```
POST /v2/sandbox/seed
Body: { "preset": "standard" }  // or "enterprise", "minimal"
```
This creates a realistic set of test users, orders, and events.

## Resetting the Sandbox
To clear all data and start fresh:
```
POST /v2/sandbox/reset
```
Warning: This is irreversible. All sandbox data will be permanently deleted.

## Common Use Cases
- Testing webhook integrations before going to production.
- Validating API integrations end-to-end.
- Demonstrating features to internal stakeholders.
- Load testing (notify support first for tests >10k req/min).

## Sandbox vs. Staging
- **Sandbox**: Customer-facing test environment. Publicly accessible.
- **Staging** (`staging-api.acmecorp.com`): Internal Acme Corp environment. Not accessible to customers. Used for QA before production deployments.
