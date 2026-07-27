# Acme Corp — Employee Offboarding Procedure
**Document ID:** offboarding_procedure | **Category:** Ops | **Last Updated:** 2025-02-20

## Trigger Events
This procedure applies to:
- Voluntary resignation
- Involuntary termination
- Contract end (contractors/vendors)
- Internal transfer to a different role (partial offboarding — access review only)

## Initiating the Offboarding
1. Manager submits offboarding notice in the HR portal: `hr.acmecorp.com/offboarding`.
2. **Voluntary resignation**: Submit at least 2 weeks in advance of the last day.
3. **Involuntary termination**: IT must be notified **simultaneously** with the employee — access revocation is immediate.
4. HR coordinates with IT, Finance, Legal, and the employee's team.

## IT Checklist (IT Lead Responsibility)
Revoke all of the following **on the last day** (or immediately for involuntary):
- [ ] SSO account disabled (auto-disables all connected apps)
- [ ] Email account disabled (auto-forwarding set if needed)
- [ ] GitHub access revoked
- [ ] AWS/cloud console access revoked
- [ ] VPN credentials revoked
- [ ] Physical access badge deactivated
- [ ] API keys owned by the employee revoked
- [ ] Shared account passwords rotated (if the employee had access)
- [ ] Laptop remote-wiped if not returned on last day

## Finance Checklist
- [ ] Final paycheck processed (includes PTO payout per `pto_policy.md`)
- [ ] Expense reports settled
- [ ] Corporate card cancelled
- [ ] Benefits terminated (COBRA notification sent within 14 days)

## HR Checklist
- [ ] Exit interview scheduled (voluntary only)
- [ ] Non-disclosure reminder sent
- [ ] Non-compete reminder sent (if applicable per contract)
- [ ] Reference policy communicated (Acme Corp only confirms dates of employment and role)

## Asset Return
- All company equipment must be returned on the last day.
- Laptop, monitor, keyboard, access card, and any other issued hardware.
- Shipping label provided for remote employees.
- Equipment not returned within 5 days triggers an invoice to the employee's personal email.

## Knowledge Transfer
- Employee should document ongoing work in Confluence for at least 1 week before last day.
- Manager is responsible for ensuring critical knowledge is captured.
- For technical roles: code walkthroughs, runbook updates, and handoff meetings.

## Data Retention
- Employee email and files are retained for **90 days** after the last day.
- After 90 days, data is permanently deleted unless a legal hold is in place.
- Manager can request access to the former employee's files during the 90-day window.
