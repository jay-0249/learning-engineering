---
doc_id: api-v1-authentication
title: "API v1: Authentication"
area: api
audience: public
updated: 2025-01-10
version: v1
status: deprecated
---
# API v1: Authentication

> **Deprecated.** API v1 is deprecated and will be switched off on 30 June 2026. New integrations should use API v2.

Every v1 request must include your API key in the `X-Larkspur-Key` header:

```
curl https://api.larkspur.io/v1/shifts -H "X-Larkspur-Key: lk_live_..."
```

## Creating keys

Admins create keys under **Settings → API → Keys**. A key has full access to the workspace; v1 has no scopes. Keys do not expire, so rotate them manually at least once a year.

## Errors

A missing or invalid key returns `401 Unauthorized` with the body `{"error": "invalid_key"}`.
