# Proposal: AI Standup Digest

Owner role: Group PM, Collaboration · Status: draft for the Q1 bet review

## Summary

Every morning, Taskline will send each team an AI-written digest of what changed
yesterday: tasks completed, tasks that slipped, and who is blocked. It replaces the
daily standup meeting for most teams. This is a game-changer for remote teams and a
seamless way to keep everyone aligned.

## Why

Managers hate running standups and teams want fewer meetings. Remote teams are
desperate for async rituals, and users will love getting their morning summary in one
place. No one else offers an AI digest built into the task list, so we will be first
to market.

## Solution

- A nightly job reads every task, comment and status change in a workspace.
- We send the activity to a large language model API and ask it to write a short digest.
- The digest arrives by email and push notification every morning at 8am.
- The digest is turned on by default for all workspaces so everyone sees the value.
- The old "Daily activity" email is removed, since the digest replaces it.

The summarisation itself is simple: it is just a prompt over the activity feed, so the
core build should be quick.

## Goals

- Increase engagement with Taskline across all teams.
- Improve team satisfaction and drive retention.

## Plan

Two engineers will build it in three weeks and we launch to all users by end of
January. The integration with the notifications platform team depends on their new
scheduler, which is scheduled for December.

## Pricing

The digest will be part of a new Pro tier at $4 per seat per month.
