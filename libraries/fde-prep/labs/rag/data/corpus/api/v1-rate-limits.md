---
doc_id: api-v1-rate-limits
title: "API v1: Rate limits"
area: api
audience: public
updated: 2025-01-10
version: v1
status: deprecated
---
# API v1: Rate limits

> **Deprecated.** API v1 will be switched off on 30 June 2026.

API v1 allows **60 requests per minute per API key**. Requests over the limit receive `429 Too Many Requests`. v1 does not send a `Retry-After` header; wait until the start of the next minute before retrying.

Bulk endpoints count as one request per item, so a bulk update of 20 shifts uses 20 requests of your limit.
