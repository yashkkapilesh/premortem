# Proposal: Offline mode for the mobile app

Owner: Mobile PM · Tech lead: Mobile platform lead · Status: ready for review

## Problem

Field teams (construction, facilities, events) lose signal on site and cannot update
tasks. In 9 of 14 interviews with field-team admins, people described writing updates
on paper and re-typing them later. Support logged 212 tickets tagged "no connection" in
the last 90 days, and mobile sessions from these accounts end in an error 3x more often
than average.

## Target segment

Teams of 10 to 200 on the Business plan with more than 30% of activity on mobile,
about 1,400 accounts today.

## Solution

- Cache the user's assigned tasks and the last 30 days of comments on the device.
- Queue edits while offline and sync them when the connection returns.
- Show a clear offline banner and a per-task "waiting to sync" state.
- If two people edit the same field, keep both versions and ask the second person to pick.

## Success metrics

- Mobile task updates from field accounts: from 3.1 to 4.5 per user per week by end of Q2.
- Guardrail: sync conflicts below 0.5% of synced edits.

## Plan

Three mobile engineers for eight weeks, based on a two-week spike that built the queue.
We ship behind a feature flag to 20 design-partner accounts, then 10% of field accounts,
then everyone. The sync engine depends on the new storage layer from the platform team.

## Risks

Sync conflicts can lose work, so conflict handling is tested with recorded field sessions.
Local data on lost devices is encrypted and cleared on remote sign-out.
