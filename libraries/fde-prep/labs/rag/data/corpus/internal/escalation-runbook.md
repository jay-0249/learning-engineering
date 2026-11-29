---
doc_id: internal-escalation
title: "Support runbook: incident severity and escalation"
area: support
audience: internal
updated: 2026-10-12
---
# Support runbook: incident severity and escalation

Internal.

## Severity levels

- **P1**: Larkspur is down or clock-ins are failing for many workspaces, or a security incident. Page the on-call engineer through PagerDuty immediately (service *larkspur-core*). The incident commander posts to status.larkspur.io within **15 minutes**.
- **P2**: A major feature is broken for one or more workspaces with no workaround (for example payroll export failing). Create an incident ticket and post in the eng-triage channel; engineering acknowledges within 1 hour during business hours.
- **P3**: A bug with a workaround. File a ticket with steps to reproduce; it goes to weekly triage.

## Enterprise customers

For Enterprise workspaces, also notify the customer's named customer success manager for P1 and P2. Check the Enterprise SLA response times before replying.

## Data and security reports

Anything that looks like data from one workspace visible in another is always P1, even if only one customer reports it. Do not ask the customer for screenshots of other customers' data; ask for the URL and time instead.
