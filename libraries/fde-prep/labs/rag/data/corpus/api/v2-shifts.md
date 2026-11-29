---
doc_id: api-v2-shifts
title: "API v2: Shifts endpoint"
area: api
audience: public
updated: 2026-08-25
version: v2
---
# API v2: Shifts endpoint

## List shifts

`GET /v2/shifts` returns published shifts. Required scope: `shifts:read`.

Query parameters:

- `start` and `end` (ISO 8601 dates, required; at most 31 days apart)
- `location_id` (optional)
- `person_id` (optional)
- `include_open` (boolean, default `false`)

## Pagination

Results are paginated with a cursor. Each page has up to `limit` items (default 50, **maximum 200**). When more results exist, the response contains `next_cursor`; pass it as `cursor` to get the next page. Cursors expire after 10 minutes.

## Create a shift

`POST /v2/shifts` with scope `shifts:write`. Shifts created through the API are drafts until published with `POST /v2/schedules/{id}/publish`.

## Example

```
curl "https://api.larkspur.io/v2/shifts?start=2026-11-02&end=2026-11-08&limit=200" \
  -H "Authorization: Bearer $TOKEN"
```
