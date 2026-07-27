# Acme Corp — API Overview and Authentication
**Document ID:** api_overview | **Category:** Technical | **Last Updated:** 2025-06-20

## Base URL
```
Production:  https://api.acmecorp.com/v2
Sandbox:     https://sandbox.acmecorp.com/v2
```

## Authentication
All API requests must include a valid API key in the `Authorization` header:
```
Authorization: Bearer <your_api_key>
```

### Generating API Keys
1. Log into the dashboard at `app.acmecorp.com`.
2. Navigate to Settings → API Keys → Generate New Key.
3. Choose the key scope: `read`, `write`, or `admin`.
4. Store the key securely — it's shown only once.

### Key Rotation
- Rotate keys every 90 days as a security best practice.
- Old keys remain active for 24 hours after rotation to allow graceful transition.
- Emergency revocation is instant via Settings → API Keys → Revoke.

## Rate Limits

| Plan | Rate Limit | Burst | Daily Cap |
|---|---|---|---|
| Starter | 100 req/min | 150 req/min (10s) | 50,000 |
| Pro | 500 req/min | 700 req/min (10s) | 250,000 |
| Business | 2,000 req/min | 3,000 req/min (10s) | 1,000,000 |
| Enterprise | Custom | Custom | Custom |

Rate limit headers are returned on every response:
```
X-RateLimit-Limit: 500
X-RateLimit-Remaining: 487
X-RateLimit-Reset: 1720000060
```

## HTTP Status Codes
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Resource created |
| 400 | Bad request — check request body |
| 401 | Unauthorized — invalid or missing API key |
| 403 | Forbidden — insufficient scope |
| 404 | Resource not found |
| 429 | Rate limit exceeded |
| 500 | Internal server error — contact support |
| 503 | Service unavailable — check status.acmecorp.com |

## Pagination
All list endpoints support cursor-based pagination:
```
GET /v2/users?limit=50&cursor=<next_cursor>
```
Response includes:
```json
{
  "data": [...],
  "meta": {
    "total": 1204,
    "next_cursor": "cur_abc123",
    "has_more": true
  }
}
```

## Versioning
- Current stable version: `v2`
- Legacy version `v1` is deprecated and will be removed **December 31, 2025**.
- All customers still on v1 should migrate before that date.
- Breaking changes require a minimum 90-day notice period.

## SDKs
- Python: `pip install acmecorp-sdk`
- JavaScript/Node: `npm install @acmecorp/sdk`
- Ruby: `gem install acmecorp`
- Go: `go get github.com/acmecorp/go-sdk`

## Support
- API status: `status.acmecorp.com`
- API docs: `docs.acmecorp.com/api`
- Developer forum: `community.acmecorp.com`
