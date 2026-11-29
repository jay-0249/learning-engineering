---
doc_id: sso-saml
title: Single sign-on with SAML
area: security
audience: public
updated: 2026-06-18
---
# Single sign-on with SAML

SAML single sign-on (SSO) lets your team sign in to Larkspur with your identity provider instead of a Larkspur password. SSO is available on the **Enterprise** plan.

## Supported identity providers

Okta, Microsoft Entra ID (formerly Azure AD), Google Workspace, OneLogin and any SAML 2.0 provider that supports SP-initiated sign-in.

## Set up SSO

1. In Larkspur, open **Settings → Security → Single sign-on** and copy the two values shown:
   - **ACS URL**: `https://auth.larkspur.io/saml/<workspace-id>/acs`
   - **Entity ID**: `https://auth.larkspur.io/saml/<workspace-id>`
2. In your identity provider, create a SAML app with those values. Set the NameID format to *EmailAddress*.
3. Upload your provider's metadata XML to Larkspur, or paste the sign-in URL and X.509 certificate.
4. Select **Test connection**. Only after a successful test can you turn on **Require SSO**.

## Require SSO

When **Require SSO** is on, password sign-in is disabled for everyone except the workspace owner, who keeps a password as a break-glass account. Employees who only use the kiosk PIN are not affected.

## Certificates

Identity-provider certificates usually expire after one to three years. Larkspur emails workspace admins 30 days before the uploaded certificate expires. If it expires, SSO sign-ins fail until a new certificate is uploaded.
