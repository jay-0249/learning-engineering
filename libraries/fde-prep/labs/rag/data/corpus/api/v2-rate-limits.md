---
doc_id: api-v2-rate-limits
title: "API v2: Rate limits"
area: api
audience: public
updated: 2026-05-14
version: v2
---
# API v2: Rate limits

API v2 limits are per **workspace**, shared by all API clients in that workspace.

| Plan | Sustained rate | Burst |
|---|---|---|
| Pro | 600 requests per minute | 100 requests |
| Enterprise | 3,000 requests per minute | 500 requests |

Limits use a token bucket: the bucket holds the burst size and refills at the sustained rate.

## Headers

Every response includes `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` (seconds until the bucket is full). When you exceed the limit you get `429 Too Many Requests` with a `Retry-After` header in seconds. Back off for at least that long, and add jitter if you run several workers.

## Bulk endpoints

In v2 a bulk request counts as **one request** regardless of the number of items (up to 100 items per request).
