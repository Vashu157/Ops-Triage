# Acme Corp — Mobile App FAQ
**Document ID:** mobile_app_faq | **Category:** Technical | **Last Updated:** 2025-07-01

## Supported Platforms
- **iOS**: Requires iOS 16.0 or later.
- **Android**: Requires Android 10 (API 29) or later.
- Download: App Store (iOS) | Google Play Store (Android).

## Common Issues

### App crashes on launch (iOS)
**Affects**: Primarily iOS 17.5+ following the v3.2.1 update (July 2025).

**Cause**: A Swift concurrency issue introduced in v3.2.1 conflicts with iOS 17.5 memory management changes.

**Fix**:
1. Force close the app and relaunch — this resolves the issue for ~80% of users.
2. If crashing persists, delete and reinstall the app from the App Store.
3. If issue continues after reinstall, enable "Reduced Motion" in iOS Settings → Accessibility and retry.

**Status**: A fix (v3.2.2) is being submitted to Apple for review. ETA: 3–5 business days for App Store approval.

### App won't load data / stuck on spinner
1. Check your internet connection.
2. Check `status.acmecorp.com` for ongoing incidents.
3. Force close and reopen the app.
4. Log out and log back in.
5. Uninstall and reinstall.

### Push notifications not working
1. Go to iOS/Android Settings → Notifications → Acme Corp → Allow Notifications: On.
2. In the Acme Corp app: Settings → Notifications → Enable All.
3. If still not working, log out and back in (this re-registers the device token).
4. Ensure the device is not in Do Not Disturb mode.

### Login / SSO issues on mobile
- SSO on mobile requires your organization to whitelist the Acme Corp mobile app in your IdP.
- For Okta: Add the Acme Corp Mobile app from the Okta Integration Network.
- For Azure AD: Ensure mobile app redirect URIs are configured (acmecorp://auth/callback).

### "Your session has expired" on every open
- This occurs when "Remember Me" is not enabled.
- Enable: Settings → Security → Stay Signed In for 30 days.
- Enterprise admins can enforce session duration via Settings → Security → Session Policy.

## Feature Availability on Mobile vs. Web

| Feature | Web | Mobile |
|---|---|---|
| Full dashboard | Yes | Yes |
| Analytics | Yes | View-only |
| Settings | Yes | Limited |
| API key management | Yes | No |
| Data export | Yes | No |
| Webhook management | Yes | No |
| Notifications | Email | Push + Email |

## Reporting a Mobile Bug
Include in your support ticket:
- Device model (e.g., iPhone 15 Pro, Samsung Galaxy S24)
- OS version
- App version (visible in Settings → About)
- Steps to reproduce
- Screenshot or screen recording if possible
