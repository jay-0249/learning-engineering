---
doc_id: audit-log
title: Audit log
area: security
audience: public
updated: 2026-06-18
---
# Audit log

The audit log records who did what in your workspace. It is available on the Pro and Enterprise plans.

## What is recorded

Sign-ins and failed sign-ins, changes to people and roles, published and edited schedules, timesheet edits and approvals, time-off balance adjustments, payroll exports, integration changes and security settings changes.

Each event records the person, the time (UTC), the IP address, and the old and new values.

## Viewing and exporting

Owners and admins open **Settings → Security → Audit log**, filter by person, event type or date, and export to CSV. Audit events cannot be edited or deleted, including by the owner.

## Streaming to your SIEM

Enterprise workspaces can stream audit events to Splunk, Datadog or any HTTPS endpoint as they happen, under **Settings → Security → Log streaming**.
