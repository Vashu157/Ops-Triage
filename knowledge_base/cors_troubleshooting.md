# Acme Corp — CORS Troubleshooting Guide
**Document ID:** cors_troubleshooting | **Category:** Technical | **Last Updated:** 2025-05-10

## What is CORS?
Cross-Origin Resource Sharing (CORS) is a browser security mechanism that restricts web pages from making requests to a different domain than the one that served the page.

## How Acme Corp Handles CORS
Acme Corp's API supports CORS for whitelisted origins. You must whitelist your domain(s) in the dashboard before making browser-based API calls.

## Adding Your Domain to the Allowlist
1. Go to Settings → API → CORS Origins.
2. Click "Add Origin."
3. Enter your domain (e.g., `https://app.yourcompany.com`).
4. Save changes — takes effect within **2 minutes**.

**Important**: Include the protocol (`https://`). Wildcards (`*`) are not allowed in production for security reasons.

## Common CORS Errors

### "Access to fetch blocked by CORS policy"
**Cause**: Your domain is not in the allowlist.
**Fix**: Add your exact origin (including protocol and port) to Settings → API → CORS Origins.

### "No 'Access-Control-Allow-Origin' header present"
**Cause**: The request is reaching Acme Corp's server, but the origin isn't recognized.
**Fix**:
1. Verify the exact domain you're making requests from (check browser console → Network → Request Headers → `Origin`).
2. Make sure this exact value is in your allowlist.
3. Include port if non-standard (e.g., `http://localhost:3000` during development).

### "Method 'OPTIONS' is not allowed"
**Cause**: Preflight request is being blocked.
**Fix**: Ensure your server (reverse proxy, CDN) is not stripping CORS headers. Check Cloudflare, nginx, or ALB configurations.

### CORS error only in Chrome, not Firefox
**Cause**: Chrome is stricter about CORS. Check for mixed-content issues (HTTPS page calling HTTP endpoint).
**Fix**: Ensure all requests use HTTPS. Never call `http://api.acmecorp.com` from an HTTPS page.

## Localhost Development
For local development, whitelist `http://localhost:<port>` explicitly:
- `http://localhost:3000` for Create React App
- `http://localhost:5173` for Vite
- `http://localhost:4200` for Angular

Add all ports you use to the allowlist — each port is treated as a separate origin.

## Server-Side API Calls
CORS only applies to **browser-based requests**. Server-to-server API calls (e.g., from a Node.js backend, Python script) are not subject to CORS restrictions. If you're making API calls from a backend service, CORS errors should not occur.

## Still Getting CORS Errors After Whitelisting?
1. Hard refresh the dashboard and confirm your domain is saved.
2. Wait 2–3 minutes for propagation.
3. Open an incognito window and retry.
4. If still failing, capture the full request/response in browser DevTools → Network and include in a support ticket.
