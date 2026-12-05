# 4 of 5 seats would kill this bet

![premortem: kill, 11% survival](https://img.shields.io/badge/premortem-kill%2C%2011%25%20survival-red)

Survival odds 11%. The most likely cause of failure: no rollback plan, raised by the staff engineer (line 35).

**Verdict: Kill.** Survival odds 11.3% are below the kill line of 35%. 4 of 5 seats vote to kill (a majority).

## Kill memo

It is six months after launch and “Proposal: AI Standup Digest” has failed. The panel's most likely reasons:

1. **No rollback plan** (staff engineer, line 35, risk 25). If this goes wrong on launch day, how do we turn it off? I see no flag, no staged rollout and no rollback plan. That's the difference between a bad hour and a bad quarter.
2. **No success metric with a number** (CFO, line 30, risk 16). There's no number that tells us in three months whether this worked. If we can't fail it, we can't kill it, and zombie projects are the expensive kind.
3. **Everyone at once** (support lead, line 24, risk 16). “The digest is turned on by default for all workspaces so everyone sees the value.” Turning it on for everyone at once means every confused customer arrives on the same morning. We'll drown.

Unsupported claims (would be redacted from the decision record until sourced):

- Line 16: “No one else offers an AI digest built into the task list, so we will be first to market.”
- Line 14: “Managers hate running standups and teams want fewer meetings.”
- Line 14: “Remote teams are desperate for async rituals, and users will love getting their morning summary in one place.”
- Line 9: “This is a game-changer for remote teams and a seamless way to keep everyone aligned.”

## The panel

| Seat | Vote | Objections | Worst risk |
|---|---|--:|--:|
| CFO | kill | 6 | 16 |
| Staff engineer | kill | 7 | 25 |
| Support lead | kill | 7 | 16 |
| Competitor PM | fix first | 6 | 12 |
| Sceptical customer | kill | 9 | 16 |

## Mitigations, biggest gain first

The first 25 lift survival odds from 11% to 71%, past the proceed line.

| # | Fix | Seat | Lines | Survival after |
|--:|---|---|---|--:|
| 1 | Back each customer claim with evidence (number of interviews, a survey result, a ticket count) or rewrite it as a hypothesis to test. | Sceptical customer | 14 | 13% |
| 2 | Ship behind a feature flag with a kill switch, roll out in stages (5%, 25%, 100%) and write the rollback steps down before launch. | Staff engineer | 35 | 15% |
| 3 | Rewrite it as a target: metric, baseline, target and date (“D30 retention from 22% to 25% by the end of Q2”). | CFO | 32, 33 | 17% |
| 4 | Launch opt-in or to a small cohort first, watch ticket volume for a week, and widen only when it is flat. | Support lead | 24 | 19% |
| 5 | Add a success metric with a baseline, a target and a date, plus one guardrail metric that must not get worse. | CFO | 30 | 20% |
| 6 | Estimate week-one ticket volume (a similar past launch is a fine baseline), staff for it, and agree an escalation path with the support lead. | Support lead | 35 | 22% |
| 7 | Talk to five to eight target customers before building, or run a fake-door test, and add what you learned with counts. | Sceptical customer | 12 | 24% |
| 8 | Book a security and privacy review: what data is stored, where, for how long, who can see it and how consent works. Sign a DPA with any vendor that sees customer data. | Staff engineer | 19 | 26% |
| 9 | Open with the customer problem in their words: who has it, how often, and what they do today instead. | Sceptical customer | 1 | 28% |
| 10 | Add a competition section: who already offers this, how they would respond, and what makes yours hard to copy. | Competitor PM | 5 | 29% |
| 11 | Say what makes the AI version yours: proprietary data, workflow position or evaluation results that a rival using the same model can't match. | Competitor PM | 7 | 31% |
| 12 | Ship a frequency cap, snooze and a one-click opt-out on day one, and track the opt-out rate as a guardrail. | Support lead | 7 | 33% |
| 13 | Back the claim with a dated competitor scan, or drop it and argue from what is hard to copy instead. | Competitor PM | 16 | 35% |
| 14 | Tell customers plainly what is collected, where it goes and how long it is kept, and give them an off switch and a delete button. | Sceptical customer | 19 | 38% |
| 15 | Design the first-run experience: what the customer gets in five minutes, plus an import or migration path for existing work. | Sceptical customer | 19 | 40% |
| 16 | Set a latency and capacity budget, load-test at 10x current peak before launch, and add rate limits and alerts. | Staff engineer | 19 | 43% |
| 17 | Model unit cost: vendor or infrastructure cost per active user per month, at today's volume and at 10x, against what that user pays. | CFO | 22 | 45% |
| 18 | Replace effort adjectives with an estimate from the engineers who will build it, ideally after a one-week spike on the riskiest part. | Staff engineer | 27 | 48% |
| 19 | Write the help article, two or three support macros and the release note before launch, not after the first ticket. | Support lead | 35 | 51% |
| 20 | Give the date as a range from the team's estimate, name the buffer, and decide now which scope is cut first if it slips. | Staff engineer | 37 | 55% |
| 21 | List each external dependency with an owner, the date it is confirmed by, and a fallback if it slips or fails. | Staff engineer | 38 | 58% |
| 22 | Test willingness to pay before building: a pricing page test, a paid pilot or a few letters of intent. | Sceptical customer | 41 | 62% |
| 23 | Name what gets deprioritised or delayed to staff this, and why this bet beats it. | CFO | 1 | 65% |
| 24 | Add a payback estimate: expected return per month against total cost, and the month it breaks even. | CFO | 1 | 68% |
| 25 | Name the target segment and persona, and how many accounts fit it today. | Sceptical customer | 5 | 71% |
| 26 | Name the advantage that compounds (data, distribution, integrations or switching cost) and how this bet strengthens it. | Competitor PM | 12 | 74% |
| 27 | Add acceptance criteria per user story and say how each will be tested (automated, staging, dogfooding) before rollout. | Staff engineer | 35 | 78% |
| 28 | Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage. | Support lead | 35 | 82% |
| 29 | Run a support and CS briefing a week before launch with a demo, known issues and the escalation path. | Support lead | 35 | 85% |
| 30 | Stress-test the business case against a competitor offering this for free, and say what still makes customers pay. | Competitor PM | 41 | 89% |
| 31 | Replace the adjective with an observable claim you can test (“set up in under two minutes in usability tests”). | Sceptical customer | 9 | 93% |
| 32 | List the top failure modes and the message the customer sees for each, and give support the same list. | Support lead | 19 | 97% |
| 33 | Add a “why now” paragraph: what changed in the market, and what it costs to wait two quarters. | Competitor PM | 5 | 100% |

## Objections

### CFO: kill

- **L30 · No success metric with a number** (high, severity 4 x likelihood 4 = 16). There's no number that tells us in three months whether this worked. If we can't fail it, we can't kill it, and zombie projects are the expensive kind. *Fix:* Add a success metric with a baseline, a target and a date, plus one guardrail metric that must not get worse.
- **L22 · Variable cost per user not modelled** (medium, severity 4 x likelihood 3 = 12). “We send the activity to a large language model API and ask it to write a short digest.” That's a cost that grows with every user. What does it cost per active account per month at today's volume, and at ten times that? *Fix:* Model unit cost: vendor or infrastructure cost per active user per month, at today's volume and at 10x, against what that user pays.
- **L32 · Vague metric** (medium, severity 3 x likelihood 4 = 12). “Increase engagement with Taskline across all teams.” By how much? Without a baseline and a target, any result can be called a win, and nobody can ever call this a loss. *Fix:* Rewrite it as a target: metric, baseline, target and date (“D30 retention from 22% to 25% by the end of Q2”).
- **L33 · Vague metric** (medium, severity 3 x likelihood 4 = 12). “Improve team satisfaction and drive retention.” By how much? Without a baseline and a target, any result can be called a win, and nobody can ever call this a loss. *Fix:* Rewrite it as a target: metric, baseline, target and date (“D30 retention from 22% to 25% by the end of Q2”).
- **L1 · No opportunity cost** (medium, severity 3 x likelihood 3 = 9). What are we not doing to fund this? Every bet takes people off something else, and this proposal doesn't say what. *Fix:* Name what gets deprioritised or delayed to staff this, and why this bet beats it.
- **L1 · Spend without a return** (medium, severity 3 x likelihood 3 = 9). You priced the spend but not the return. When does this pay for itself, and what happens to the plan if it takes twice as long? *Fix:* Add a payback estimate: expected return per month against total cost, and the month it breaks even.

### Staff engineer: kill

- **L35 · No rollback plan** (critical, severity 5 x likelihood 5 = 25). If this goes wrong on launch day, how do we turn it off? I see no flag, no staged rollout and no rollback plan. That's the difference between a bad hour and a bad quarter. *Fix:* Ship behind a feature flag with a kill switch, roll out in stages (5%, 25%, 100%) and write the rollback steps down before launch.
- **L19 · Customer data with no security review** (high, severity 5 x likelihood 3 = 15). This handles customer data, and the proposal never mentions privacy or security. One leak or one bad press cycle costs more than the feature will ever earn. *Fix:* Book a security and privacy review: what data is stored, where, for how long, who can see it and how consent works. Sign a DPA with any vendor that sees customer data.
- **L19 · No plan for load** (medium, severity 4 x likelihood 3 = 12). This touches every user, but nothing says what happens under load. What's the latency budget, and what breaks first at ten times today's traffic? *Fix:* Set a latency and capacity budget, load-test at 10x current peak before launch, and add rate limits and alerts.
- **L27 · Effort described with adjectives** (medium, severity 3 x likelihood 4 = 12). “The summarisation itself is simple: it is just a prompt over the activity feed, so the core build should be quick.” Every incident review I've sat in started with the word “just”. Which part has been spiked, and by whom? *Fix:* Replace effort adjectives with an estimate from the engineers who will build it, ideally after a one-week spike on the riskiest part.
- **L37 · Date with no buffer** (medium, severity 3 x likelihood 4 = 12). “Two engineers will build it in three weeks and we launch to all users by end of January.” Is that date an estimate from the team or a wish? There's no buffer, and the plan doesn't say what gets cut if we're late. *Fix:* Give the date as a range from the team's estimate, name the buffer, and decide now which scope is cut first if it slips.
- **L38 · Uncontrolled dependency** (medium, severity 4 x likelihood 3 = 12). “The integration with the notifications platform team depends on their new scheduler, which is scheduled for December.” That's a dependency we don't control. What's the fallback when it's late, down or changes its terms? *Fix:* List each external dependency with an owner, the date it is confirmed by, and a fallback if it slips or fails.
- **L35 · No test or QA plan** (medium, severity 3 x likelihood 3 = 9). How do we know it works before customers find out it doesn't? There's no test or QA plan, not even acceptance criteria. *Fix:* Add acceptance criteria per user story and say how each will be tested (automated, staging, dogfooding) before rollout.

### Support lead: kill

- **L24 · Everyone at once** (high, severity 4 x likelihood 4 = 16). “The digest is turned on by default for all workspaces so everyone sees the value.” Turning it on for everyone at once means every confused customer arrives on the same morning. We'll drown. *Fix:* Launch opt-in or to a small cohort first, watch ticket volume for a week, and widen only when it is flat.
- **L35 · No support load estimate** (high, severity 4 x likelihood 4 = 16). Nobody asked support. How many new tickets does this create in week one, who answers them, and with what? *Fix:* Estimate week-one ticket volume (a similar past launch is a fine baseline), staff for it, and agree an escalation path with the support lead.
- **L7 · More notifications, no off switch** (medium, severity 3 x likelihood 4 = 12). “Every morning, Taskline will send each team an AI-written digest of what changed yesterday: tasks completed, tasks that slipped, and who is blocked.” More notifications means more “how do I turn this off” tickets. Where's the off switch? *Fix:* Ship a frequency cap, snooze and a one-click opt-out on day one, and track the opt-out rate as a guardrail.
- **L35 · No help docs or macros** (medium, severity 3 x likelihood 4 = 12). When a customer asks how this works, what do we link them to? No help article, no macros, no release note. *Fix:* Write the help article, two or three support macros and the release note before launch, not after the first ticket.
- **L35 · No escalation path** (medium, severity 3 x likelihood 3 = 9). When this breaks for a paying customer, what's the escalation path? There's no runbook and no on-call. *Fix:* Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage.
- **L35 · Support hears about it on launch day** (medium, severity 3 x likelihood 3 = 9). This changes how customers work, and my team hears about it on launch day. Who trains support and CS, and when? *Fix:* Run a support and CS briefing a week before launch with a demo, known issues and the escalation path.
- **L19 · No failure states described** (medium, severity 2 x likelihood 4 = 8). What does the customer see when it fails? No error states or edge cases are described, so support will be the first to discover them. *Fix:* List the top failure modes and the message the customer sees for each, and give support the same list.

### Competitor PM: fix first

- **L5 · Competition ignored** (medium, severity 4 x likelihood 3 = 12). You wrote this as if you're the only one shipping. I'd ship the same thing within a quarter of your launch, and nothing here says why customers would stay with you. *Fix:* Add a competition section: who already offers this, how they would respond, and what makes yours hard to copy.
- **L7 · AI anyone can rent** (medium, severity 3 x likelihood 4 = 12). “Every morning, Taskline will send each team an AI-written digest of what changed yesterday: tasks completed, tasks that slipped, and who is blocked.” Every competitor has an AI roadmap with the same models behind it. What do you have that they can't rent by the token? *Fix:* Say what makes the AI version yours: proprietary data, workflow position or evaluation results that a rival using the same model can't match.
- **L16 · First-mover claim** (medium, severity 3 x likelihood 4 = 12). “No one else offers an AI digest built into the task list, so we will be first to market.” My team would love to prove that wrong. Being first is a head start of a few months, not a moat. *Fix:* Back the claim with a dated competitor scan, or drop it and argue from what is hard to copy instead.
- **L12 · Nothing hard to copy** (medium, severity 3 x likelihood 3 = 9). What stops me copying this? If it's a feature, I can clone it. If it's your data or your distribution, say so. *Fix:* Name the advantage that compounds (data, distribution, integrations or switching cost) and how this bet strengthens it.
- **L41 · Business case can't survive a price cut** (medium, severity 3 x likelihood 3 = 9). Your price is a number I can beat on Monday. What happens to the business case if I bundle this for free? *Fix:* Stress-test the business case against a competitor offering this for free, and say what still makes customers pay.
- **L5 · No reason it has to be now** (low, severity 2 x likelihood 3 = 6). Why now? If the window is real, say what closes it. If it isn't, this can wait for a better-evidenced quarter. *Fix:* Add a “why now” paragraph: what changed in the market, and what it costs to wait two quarters.

### Sceptical customer: kill

- **L14 · Customer claim with no evidence** (high, severity 4 x likelihood 4 = 16). “Managers hate running standups and teams want fewer meetings.” Did you ask us, or is this what you hope we think? I see no interview count, survey or ticket data behind it. *Fix:* Back each customer claim with evidence (number of interviews, a survey result, a ticket count) or rewrite it as a hypothesis to test.
- **L14 · Customer claim with no evidence** (high, severity 4 x likelihood 4 = 16). “Remote teams are desperate for async rituals, and users will love getting their morning summary in one place.” Did you ask us, or is this what you hope we think? I see no interview count, survey or ticket data behind it. *Fix:* Back each customer claim with evidence (number of interviews, a survey result, a ticket count) or rewrite it as a hypothesis to test.
- **L12 · No customer evidence at all** (high, severity 5 x likelihood 3 = 15). There's no evidence in here that I have this problem. No interviews, no tickets, no usage data. You're asking me to change how I work on a hunch. *Fix:* Talk to five to eight target customers before building, or run a fake-door test, and add what you learned with counts.
- **L1 · Feature without a problem** (medium, severity 4 x likelihood 3 = 12). I read the whole thing and still don't know what problem of mine this solves. You describe the feature, not my day. *Fix:* Open with the customer problem in their words: who has it, how often, and what they do today instead.
- **L19 · Reads my data without saying how** (medium, severity 4 x likelihood 3 = 12). You want to read my data. Who else sees it, is it used for training, and how do I switch it off? Until you answer that, I'm not turning it on. *Fix:* Tell customers plainly what is collected, where it goes and how long it is kept, and give them an off switch and a delete button.
- **L19 · Asks customers to change habits** (medium, severity 3 x likelihood 4 = 12). You're asking me to change how I work. What's in it for me in the first five minutes, and who helps me move my stuff? *Fix:* Design the first-run experience: what the customer gets in five minutes, plus an import or migration path for existing work.
- **L41 · Assumes customers will pay** (medium, severity 4 x likelihood 3 = 12). You're assuming I'll pay for this. Did anyone actually say they would, with money rather than a nod? *Fix:* Test willingness to pay before building: a pricing page test, a paid pilot or a few letters of intent.
- **L5 · No target segment** (medium, severity 3 x likelihood 3 = 9). Who exactly is this for? “Users” is everyone, so it's no one. If I'm not in the target segment, tell me now. *Fix:* Name the target segment and persona, and how many accounts fit it today.
- **L9 · Adjectives instead of outcomes** (medium, severity 2 x likelihood 4 = 8). “This is a game-changer for remote teams and a seamless way to keep everyone aligned.” Every product says that. Show me one customer who'd say it unprompted. *Fix:* Replace the adjective with an observable claim you can test (“set up in under two minutes in usability tests”).

---

Generated locally by [premortem](https://github.com/yashkkapilesh/premortem) from `ai-standup-digest.md` with 40 deterministic probes. Same input, same verdict.
