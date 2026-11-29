---
doc_id: api-v2-webhooks
title: "API v2: Webhooks"
area: api
audience: public
updated: 2026-08-25
version: v2
---
# API v2: Webhooks

Webhooks send an HTTPS POST to your endpoint when something happens in a workspace.

## Events

`shift.published`, `shift.updated`, `shift.deleted`, `swap.approved`, `timesheet.approved`, `timeoff.approved`, `person.created`, `person.deactivated`.

## Verifying signatures

Each delivery has an `X-Larkspur-Signature` header: an **HMAC-SHA256** of the raw request body, keyed with your endpoint's signing secret, hex-encoded. Compare it with a constant-time comparison. Reject deliveries whose `X-Larkspur-Timestamp` is more than 5 minutes old to prevent replay.

## Retries

Respond with any 2xx status within 10 seconds. Otherwise Larkspur retries up to **8 times over 24 hours** with exponential backoff. After the final failure, the endpoint is disabled and admins are emailed.

## Ordering and duplicates

Deliveries can arrive out of order and, rarely, more than once. Use the `event_id` field to de-duplicate, and the `occurred_at` field to order events.
