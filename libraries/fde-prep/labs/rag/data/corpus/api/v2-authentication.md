---
doc_id: api-v2-authentication
title: "API v2: Authentication with OAuth 2.0"
area: api
audience: public
updated: 2026-05-14
version: v2
---
# API v2: Authentication with OAuth 2.0

API v2 uses OAuth 2.0. API access requires the Pro or Enterprise plan.

## Server-to-server: client credentials

For back-end integrations, create an **API client** under **Settings → API → Clients**. You get a client ID and a client secret. Exchange them for an access token:

```
curl -X POST https://auth.larkspur.io/oauth/token \
  -d grant_type=client_credentials \
  -d client_id=$CLIENT_ID -d client_secret=$CLIENT_SECRET \
  -d scope="shifts:read timesheets:read"
```

Send the token as `Authorization: Bearer <token>`. Access tokens are valid for **1 hour**; request a new one when it expires. Client credentials do not return refresh tokens.

## Apps for other workspaces: authorisation code

Marketplace apps that act for other workspaces use the authorisation-code flow with PKCE. Refresh tokens last 90 days and rotate on every use.

## Scopes

Scopes follow `resource:action`, for example `shifts:read`, `shifts:write`, `timesheets:read`, `people:write`. Request only the scopes you need; a token without the right scope gets `403 insufficient_scope`.

## Secrets

Client secrets are shown once. Store them in a secrets manager, never in client-side code. If a secret leaks, rotate it under **Settings → API → Clients → Rotate secret**; the old secret stops working after 24 hours.
