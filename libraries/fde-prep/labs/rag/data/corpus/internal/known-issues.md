---
doc_id: internal-known-issues
title: Known issues tracker (support)
area: support
audience: internal
updated: 2026-11-03
---
# Known issues tracker (support)

Internal. Update when an issue is fixed.

## Android 14: geofence clock-in fails after the phone sleeps

**Status:** open, fix planned in app 8.14.
Some Android 14 phones report a stale location after waking, so clock-ins are blocked even inside the geofence. **Workaround:** ask the employee to open Google Maps for a few seconds to refresh the location, then retry the clock-in in Larkspur.

## Xero export: tips exported as regular hours

**Status:** open. Tips are sent to Xero as a regular-hours line instead of an allowance. **Workaround:** disable tips in the Xero export settings and add tips manually in Xero.

## Calendar sync duplicates after time-zone change

**Status:** fixed in October 2026. If a customer still sees duplicates, ask them to remove and re-add the calendar subscription.
