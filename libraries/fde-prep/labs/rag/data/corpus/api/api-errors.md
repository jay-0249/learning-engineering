---
doc_id: api-errors
title: "API v2: Errors"
area: api
audience: public
updated: 2026-05-14
version: v2
---
# API v2: Errors

Errors return a JSON body with `code`, `message` and `request_id`. Quote the `request_id` when you contact support.

| HTTP status | code | Meaning |
|---|---|---|
| 400 | `invalid_request` | A parameter is missing or malformed |
| 401 | `invalid_token` | The access token is missing, expired or revoked |
| 403 | `insufficient_scope` | The token lacks the scope for this endpoint |
| 404 | `not_found` | The resource does not exist or is not visible to this client |
| 409 | `conflict` | The change conflicts with the current state, for example editing a deleted shift |
| 422 | `validation_failed` | The request is well formed but breaks a business rule |
| 429 | `rate_limited` | Too many requests; see `Retry-After` |
| 500 | `internal_error` | Something went wrong on our side; safe to retry with backoff |

## Idempotency

`POST` requests accept an `Idempotency-Key` header. Retrying with the same key within 24 hours returns the original response instead of creating a duplicate.
