# Acme Corp — SSO Setup Guide (Okta, Google, Azure AD)
**Document ID:** sso_setup | **Category:** Technical | **Last Updated:** 2025-05-28

## Prerequisites
- SSO is available on **Business** and **Enterprise** plans only.
- You must be an account Admin to configure SSO.
- Your IdP (Identity Provider) admin access is required.

## Supported Identity Providers
- Okta
- Google Workspace
- Microsoft Azure Active Directory (Azure AD)
- Any SAML 2.0 compliant provider

## Okta Setup

### In Okta Admin Console:
1. Applications → Create App Integration → SAML 2.0.
2. App name: "Acme Corp".
3. Single Sign-On URL: `https://app.acmecorp.com/auth/saml/callback`
4. Audience URI (SP Entity ID): `https://app.acmecorp.com`
5. Name ID format: `EmailAddress`
6. Attribute statements: Add `email`, `firstName`, `lastName`.
7. Save and download the **IdP Metadata XML**.

### In Acme Corp Dashboard:
1. Settings → Security → SSO → Configure.
2. Upload the IdP Metadata XML.
3. Test the connection.
4. Enable SSO enforcement (optional — forces all users to use SSO).

## Google Workspace Setup

### In Google Admin Console:
1. Apps → Web and mobile apps → Add App → Add custom SAML app.
2. Download the IdP metadata.
3. Service provider details:
   - ACS URL: `https://app.acmecorp.com/auth/saml/callback`
   - Entity ID: `https://app.acmecorp.com`
4. Attribute mapping: `email`, `first_name`, `last_name`.

## Azure AD Setup

### In Azure Portal:
1. Azure Active Directory → Enterprise Applications → New Application → Create your own.
2. Single sign-on → SAML.
3. Basic SAML Configuration:
   - Identifier (Entity ID): `https://app.acmecorp.com`
   - Reply URL: `https://app.acmecorp.com/auth/saml/callback`
4. Download Federation Metadata XML.

## Troubleshooting SSO Issues

### "Users cannot log in after SSO was configured"
- Verify the ACS URL and Entity ID are exactly as specified above (no trailing slashes).
- Confirm the IdP metadata XML has not expired.
- Check if SSO enforcement is enabled before all users have been provisioned.

### "SSO works for some users but not all"
- Check that the affected users are assigned to the Acme Corp app in your IdP.
- Verify the email attribute mapping matches the user's Acme Corp email exactly.

### "Error: Invalid SAML response"
- Ensure your IdP is using SHA-256 signing (not SHA-1).
- Check that your server's clock is synchronized (SAML assertions are time-sensitive).
- Re-download and re-upload the IdP metadata XML.

### "SSO loop — redirects infinitely"
- Clear browser cookies and try in an incognito window.
- Disable SSO enforcement temporarily from Settings → Security → SSO.

## JIT Provisioning
- Just-in-Time (JIT) provisioning automatically creates Acme Corp accounts for new SSO users.
- Enabled by default for Business and Enterprise plans.
- To disable: Settings → Security → SSO → Disable JIT Provisioning.

## SCIM Provisioning (Enterprise Only)
- SCIM allows automatic user creation, updates, and deactivation from your IdP.
- SCIM endpoint: `https://app.acmecorp.com/scim/v2`
- Token: Generated under Settings → Security → SCIM.
