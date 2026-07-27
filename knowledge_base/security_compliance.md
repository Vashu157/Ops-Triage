# Acme Corp — Security and Compliance Overview
**Document ID:** security_compliance | **Category:** Ops | **Last Updated:** 2025-06-15

## Certifications and Compliance
| Standard | Status | Scope |
|---|---|---|
| SOC 2 Type II | Certified (renewed annually) | Security, Availability, Confidentiality |
| ISO 27001 | Certified | Information Security Management |
| GDPR | Compliant | EU customer data processing |
| CCPA | Compliant | California consumer privacy |
| HIPAA | Available (Business Associate Agreement on Enterprise plan) | Health data |
| PCI DSS | Compliant (handled via Stripe) | Payment card data |

## Requesting Compliance Documents
- **SOC 2 Type II Report**: Available under NDA. Request via security@acmecorp.com.
- **ISO 27001 Certificate**: Publicly available at acmecorp.com/security.
- **Penetration Test Summary**: Available to Enterprise customers under NDA.
- **Security Questionnaire (CAIQ/SIG)**: Pre-filled versions available at acmecorp.com/security/questionnaires.
- **DPA (Data Processing Agreement)**: Downloadable from acmecorp.com/legal/dpa.

## Data Residency
- Default region: **US-East** (Virginia, AWS us-east-1).
- EU data residency: Available on Business and Enterprise plans. Data stored in AWS eu-west-1 (Ireland).
- APAC data residency: Available on Enterprise plans. Data stored in AWS ap-southeast-1 (Singapore).
- Data never leaves the contracted residency region.

## Encryption
- **In Transit**: TLS 1.2+ enforced on all endpoints. TLS 1.0/1.1 disabled.
- **At Rest**: AES-256 encryption for all stored data.
- **Database**: Column-level encryption for PII fields (email, name, payment data).
- **Backups**: Encrypted with customer-specific keys (Enterprise plan) or Acme Corp managed keys.

## Access Controls
- All internal access to customer data requires manager + CISO approval.
- Customer data access is logged and audited quarterly.
- Acme Corp employees undergo background checks before accessing production systems.
- Multi-factor authentication (MFA) is enforced for all internal systems.

## Incident Response
- Security incidents are classified and handled per `tech_escalation_runbook.md`.
- Data breach notification: Acme Corp will notify affected customers within **72 hours** of discovery (per GDPR requirement).
- Notification includes: nature of breach, data affected, steps taken, and remediation.

## Vulnerability Management
- External penetration tests conducted **annually** by a third-party firm.
- Internal vulnerability scans run weekly.
- Critical vulnerabilities patched within **24 hours** of discovery.
- High vulnerabilities patched within **7 days**.

## Bug Bounty
- Acme Corp operates a private bug bounty program via HackerOne.
- Invite-only; contact security@acmecorp.com to request an invitation.
- Bounty range: $100–$10,000 depending on severity.
