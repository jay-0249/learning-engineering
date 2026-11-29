---
doc_id: integrations-slack
title: Slack integration
area: integrations
audience: public
updated: 2026-03-02
---
# Slack integration

Connect Slack to post schedule updates to a channel and let people check their shifts without opening Larkspur.

## Connect

An admin opens **Settings → Integrations → Slack → Connect** and approves the Larkspur app in Slack. Then choose a channel for each location.

## What gets posted

- When a schedule is published, a summary is posted to the location's channel.
- Open shifts are posted with a **Claim** button.
- Approved swaps are posted if you turn on *Post swap updates*.

## The /larkspur command

People type `/larkspur shifts` to see their next five shifts and `/larkspur who` to see who is working now at their location. The command only works for people whose Slack email matches their Larkspur email.

The Slack integration is available on all plans, including Starter.
