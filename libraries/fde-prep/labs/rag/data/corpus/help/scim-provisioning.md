---
doc_id: scim-provisioning
title: Automatic user provisioning with SCIM
area: security
audience: public
updated: 2026-06-18
---
# Automatic user provisioning with SCIM

SCIM 2.0 keeps your Larkspur people list in sync with your identity provider: new hires are created, changes to name or department flow through, and leavers are deactivated automatically. SCIM requires the Enterprise plan and SAML SSO to be configured first.

## Connect your identity provider

1. Open **Settings → Security → Provisioning** and select **Generate SCIM token**.
2. Copy the base URL `https://api.larkspur.io/scim/v2` and the token into your identity provider's provisioning settings.
3. Map the `department` attribute if you want Larkspur departments assigned automatically.

The token is shown once. SCIM tokens expire after **365 days**; admins receive a reminder 14 days before expiry. Generating a new token immediately revokes the old one.

## What SCIM does not change

SCIM never deletes people, because timesheets must be kept for payroll and labour-law records. A user removed in your identity provider is **deactivated** in Larkspur and stops counting as an active user. Roles (Admin, Manager and so on) are not managed through SCIM; set them in Larkspur.
