# Proposal: Bulk edit for tasks

Owner: Core PM · Tech lead: Web platform lead · Status: approved for build

## Problem

Admins on large projects change many tasks at once: reassigning work when someone goes on
leave, moving a sprint, re-tagging after a re-org. Today they edit tasks one by one. Bulk
edit is the most requested feature on our board (418 votes), and 31% of admin support
tickets last quarter were about repetitive edits. In 11 of 12 interviews, admins of teams
of 50+ described the same workaround: exporting to CSV, editing in a spreadsheet and
re-importing, which breaks comment history.

## Who it is for

Project admins on teams of 50 or more, about 2,900 accounts on the Business plan.

## Solution

Select up to 500 tasks in list view and change assignee, due date, status or tags in one
action. Every bulk change can be undone for 24 hours from the activity log. Failed items
are listed with the reason and can be retried; nothing is half-applied.

## Why now and competition

Asana, Jira and ClickUp all ship bulk edit, so this is table stakes for large teams and the
gap shows up in 4 of our last 10 lost enterprise deals. We differentiate on undo: none of
them let you reverse a bulk change from the activity log, which is the fear admins named
most often.

## Success metrics

- Time for an admin to reassign 50 tasks: from about 12 minutes to under 1 minute in
  usability tests (n = 8) before launch.
- Repetitive-edit support tickets: down from 31% to 15% of admin tickets by the end of Q2.
- Guardrail: undo rate below 5% of bulk actions, a sign people trust what they changed.

## Cost and business case

Two engineers and one designer for six weeks (about 18 person-weeks, roughly $70k
loaded). No new infrastructure or vendor spend: it reuses the existing job queue. Payback
comes from retention of large accounts: at-risk enterprise renewals worth $310k ARR named
bulk edit as a blocker, so recovering a quarter of that pays for the build within a year.
We are deferring the calendar view refresh by one sprint to staff this.

## Rollout

Behind a feature flag. Internal dogfooding for a week, then 5% of Business accounts, then
25%, then everyone over three weeks, with a kill switch and written rollback steps. Load
tested at 10x today's peak with 500-task batches; batches are rate-limited per workspace.
Acceptance criteria are written per story and covered by end-to-end tests in staging.

## Support

Support expects about 40 extra tickets in the first week, based on the tags launch. The
help article, two macros and the release note ship with the 5% stage, and the support team
gets a briefing and demo a week before.
