# Acme Corp — Data Migration Guide
**Document ID:** data_migration | **Category:** Ops | **Last Updated:** 2025-04-15

## Overview
This document covers migrating customer data between Acme Corp regions (US-East, US-West, EU, APAC) and migrating data from/to external sources.

## Supported Migration Types
1. **Region migration**: Move an account from one Acme Corp region to another.
2. **Import**: Bulk import data from a CSV, JSON, or external API.
3. **Export**: Download all account data for portability or backup.

## Region Migration Process
Region migrations involve a **read-only period** during data transfer.

### Planning
- Open a migration ticket (category: ops, priority: high) at least **14 days before** the planned migration.
- Specify: current region, target region, estimated data size, preferred migration window.
- Acme Corp DevOps will schedule the migration during the lowest-traffic window.

### Estimated Downtime
| Data Size | Estimated Read-Only Period |
|---|---|
| <10 GB | 15–30 minutes |
| 10–100 GB | 1–3 hours |
| >100 GB | 4–8 hours (negotiated) |

### During Migration
1. Acme Corp places the account in **read-only mode** at the scheduled time.
2. Data is replicated from source to destination region.
3. DNS cutover is performed (transparent to end users).
4. Account returns to full read-write access.
5. Original region data is retained for **7 days** as a rollback option.

### After Migration
- Verify data integrity using the post-migration checklist provided by DevOps.
- Update any hardcoded regional API endpoints in your integration.
- New API base URL for EU: `https://api-eu.acmecorp.com/v2`

## Bulk Data Import
- Supported formats: CSV, JSON Lines, Parquet.
- Max file size: 2 GB per file, 50 GB per import job.
- Import API: `POST /v2/imports` — see `api_overview.md`.
- Import jobs run asynchronously; webhook notifications available via `import.completed` event.

## Full Data Export (GDPR / Account Portability)
- Request via: Settings → Data → Export All Data.
- Export includes: all records, user data, audit logs, billing history.
- Processing time: 24–72 hours depending on data size.
- Download link expires after **7 days**.

## Rollback Policy
- Region migration rollback is available within **7 days** of migration.
- Bulk import rollback: Contact support within **24 hours** — data is not automatically rollback-eligible after that.
