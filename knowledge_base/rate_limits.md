# Acme Corp — Rate Limits Guide
**Document ID:** rate_limits | **Category:** Technical | **Last Updated:** 2025-06-20

## How Rate Limiting Works
Acme Corp uses a **sliding window** rate limiter with a 1-minute window. Each API key has an independent limit. Requests that exceed the limit receive a `429 Too Many Requests` response.

## Limits by Plan

| Plan | Sustained (req/min) | Burst (10s window) | Daily Cap |
|---|---|---|---|
| Starter | 100 | 150 | 50,000 |
| Pro | 500 | 700 | 250,000 |
| Business | 2,000 | 3,000 | 1,000,000 |
| Enterprise | Negotiated | Negotiated | Negotiated |

## Rate Limit Response Headers
```
HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 500
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1720000060
Retry-After: 23
```

## Best Practices to Avoid Rate Limiting

### Implement Exponential Backoff
```python
import time, random

def api_call_with_retry(fn, max_retries=5):
    for attempt in range(max_retries):
        response = fn()
        if response.status_code != 429:
            return response
        wait = (2 ** attempt) + random.uniform(0, 1)
        time.sleep(wait)
    raise Exception("Max retries exceeded")
```

### Use Bulk Endpoints
Instead of calling `/users/{id}` in a loop, use `/users/batch` to fetch multiple records in one request.

### Cache Responses
Cache frequently accessed data (e.g., user profiles, plan details) locally. Implement ETags or `If-None-Match` headers for efficient cache validation.

### Distribute Across API Keys
For high-volume integrations, create multiple API keys and distribute load across them (within plan limits).

## Checking Your Current Usage
```
GET /v2/account/usage
```
Returns:
```json
{
  "current_minute": 42,
  "current_day": 14827,
  "limit_per_minute": 500,
  "limit_per_day": 250000,
  "reset_at_utc": "2025-07-01T00:00:00Z"
}
```

## Rate Limit Errors — Diagnosing Unexpected 429s
If you're hitting rate limits below your plan's stated limit:
1. Check if **multiple API keys** from your org are counted separately — they are, so the limit per key, not org.
2. Verify you're not in a **burst scenario** — the burst limit is lower than the sustained limit.
3. If your account shows usage well below the limit and you're still getting 429s, this may be a bug. Open a P2 ticket.

## Requesting a Rate Limit Increase
- Email: api-limits@acmecorp.com
- Include: Account ID, current plan, current usage, expected usage.
- Custom limits are available on Enterprise plans.
