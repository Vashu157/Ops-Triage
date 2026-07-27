# Acme Corp — Webhook Setup and Troubleshooting
**Document ID:** webhook_setup | **Category:** Technical | **Last Updated:** 2025-06-10

## Overview
Webhooks allow your application to receive real-time event notifications from Acme Corp instead of polling the API.

## Configuring Webhooks
1. Go to Settings → Webhooks → Add Endpoint.
2. Enter your HTTPS endpoint URL (HTTP not supported in production).
3. Select the events you want to receive.
4. Save — a signing secret will be generated automatically.

## Supported Events
| Event | Triggered When |
|---|---|
| `user.created` | A new user is added to the account |
| `user.deleted` | A user is removed |
| `order.created` | A new order is placed |
| `order.completed` | An order reaches completed status |
| `order.cancelled` | An order is cancelled |
| `invoice.paid` | A payment is successfully processed |
| `invoice.failed` | A payment attempt fails |
| `subscription.upgraded` | Plan is upgraded |
| `subscription.cancelled` | Account cancels subscription |
| `alert.triggered` | A monitoring alert fires |

## Payload Format
```json
{
  "id": "evt_01J5K3M8N2P4Q6R7S9T0U1V2W3",
  "type": "order.completed",
  "created": 1720000000,
  "data": {
    "object": { ... }
  }
}
```

## Verifying Webhook Signatures
All webhook deliveries include an `X-Acme-Signature` header. **Always verify this signature** to ensure the payload came from Acme Corp.

```python
import hmac, hashlib

def verify_signature(payload: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(
        secret.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
```

## Retry Policy
- Webhooks are retried **5 times** with exponential backoff (1s, 5s, 25s, 125s, 625s).
- Delivery is considered failed if your endpoint does not return a **2xx status** within **10 seconds**.
- After 5 failed attempts, the event is marked as undelivered and no further retries occur.
- You can manually replay failed events from the Webhooks dashboard.

## Troubleshooting: Webhooks Not Firing
1. **Check endpoint health**: Is your server returning 200?
2. **Verify SSL**: Must be a valid (non-self-signed) TLS certificate.
3. **Check signing secret**: Has it been rotated? Update in your application.
4. **Check firewall rules**: Acme Corp webhook IPs must be whitelisted (see docs.acmecorp.com/webhooks/ips).
5. **Check event selection**: Confirm the event type is enabled in webhook settings.
6. **Inspect delivery logs**: Settings → Webhooks → [your endpoint] → Delivery Attempts.

## Troubleshooting: Duplicate Events
- Webhooks can occasionally be delivered more than once (at-least-once guarantee).
- Use the `id` field (e.g., `evt_01J5K3...`) to deduplicate on your side.
- Store processed event IDs in a database and skip if already processed.

## Testing Webhooks Locally
Use ngrok or Cloudflare Tunnel to expose a local port:
```bash
ngrok http 3000
# Use the https:// forwarding URL as your webhook endpoint
```

Alternatively, use the "Send Test Event" button in the Webhooks dashboard.
