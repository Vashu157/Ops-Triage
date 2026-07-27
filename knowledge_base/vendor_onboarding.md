# Acme Corp — Vendor Onboarding Procedure
**Document ID:** vendor_onboarding | **Category:** Ops | **Last Updated:** 2025-04-01

## Overview
This document outlines the process for onboarding new external vendors who will have access to Acme Corp systems, data, or personnel.

## Step 1 — Vendor Request
- Submit a vendor onboarding request at `procurement.acmecorp.com/new-vendor`.
- Required information: vendor name, services provided, estimated annual spend, data access level (none / limited / full), and business owner.
- Business owner is the Acme Corp employee responsible for the vendor relationship.

## Step 2 — Legal Review
- **NDA**: All vendors must sign Acme Corp's standard NDA before any confidential information is shared. NDA templates are in `legal.acmecorp.com/templates`.
- **Master Service Agreement (MSA)**: Required for any vendor engagement exceeding $10,000/year or 90 days duration.
- **Data Processing Agreement (DPA)**: Required if the vendor processes any customer PII or financial data.
- Legal review SLA: 3–5 business days for standard agreements, 10–15 days for custom terms.

## Step 3 — Security Review
All vendors with system access undergo a security review:
- **Questionnaire**: Vendor completes Acme Corp's security questionnaire (based on SIG Lite).
- **SOC 2 Report**: Vendors must provide a current (within 12 months) SOC 2 Type II report.
- **Penetration Test**: Required for vendors with access to production systems.
- Security review is performed by the InfoSec team and takes 5–10 business days.

## Step 4 — Procurement Approval
- Purchases < $5,000: Manager approval only.
- Purchases $5,000–$25,000: Manager + Finance Director.
- Purchases > $25,000: Manager + Finance Director + CFO.
- All approvals are processed via the procurement portal.

## Step 5 — System Access Provisioning
- Follow the standard access provisioning process in `access_provisioning.md`.
- Vendor access is created under a dedicated service account (not a personal account).
- Access is time-limited (auto-expires on the contract end date).

## Step 6 — Vendor Registration
- Once onboarded, the vendor is added to the Vendor Registry in the procurement portal.
- Business owner must confirm vendor status annually.

## Timelines
- Fast track (no data access, <$5,000): 3–5 business days.
- Standard (limited data access): 2–3 weeks.
- Full track (PII access, custom MSA): 4–6 weeks.

## Key Contacts
- Procurement: procurement@acmecorp.com
- Legal: legal@acmecorp.com
- InfoSec: security@acmecorp.com
