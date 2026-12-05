# Proceed only after 4 fixes

![premortem: proceed with mitigations, 54% survival](https://img.shields.io/badge/premortem-proceed%20with%20mitigations%2C%2054%25%20survival-orange)

Survival odds 54%. The most likely cause of failure: no support load estimate, raised by the support lead (line 30).

**Verdict: Proceed with mitigations.** Survival odds 54.5% are below 70%.

## Kill memo

It is six months after launch and “Proposal: Offline mode for the mobile app” has failed. The panel's most likely reasons:

1. **No support load estimate** (support lead, line 30, risk 16). Nobody asked support. How many new tickets does this create in week one, who answers them, and with what?
2. **No business case** (CFO, line 1, risk 12). Nothing here says how this makes or saves money. Is it a paid tier, a retention play, a cost cut? Pick one and put a number on it.
3. **No plan for load** (staff engineer, line 18, risk 12). This touches every user, but nothing says what happens under load. What's the latency budget, and what breaks first at ten times today's traffic?

## The panel

| Seat | Vote | Objections | Worst risk |
|---|---|--:|--:|
| CFO | fix first | 2 | 12 |
| Staff engineer | fix first | 2 | 12 |
| Support lead | fix first | 4 | 16 |
| Competitor PM | fix first | 3 | 12 |
| Sceptical customer | back it | 0 | - |

## Mitigations, biggest gain first

The first 4 lift survival odds from 54% to 71%, past the proceed line.

| # | Fix | Seat | Lines | Survival after |
|--:|---|---|---|--:|
| 1 | Estimate week-one ticket volume (a similar past launch is a fine baseline), staff for it, and agree an escalation path with the support lead. | Support lead | 30 | 59% |
| 2 | State the business case: which line it moves (revenue, retention or cost) and by how much, with the assumption behind the number. | CFO | 1 | 63% |
| 3 | Add a competition section: who already offers this, how they would respond, and what makes yours hard to copy. | Competitor PM | 1 | 67% |
| 4 | Set a latency and capacity budget, load-test at 10x current peak before launch, and add rate limits and alerts. | Staff engineer | 18 | 71% |
| 5 | Write the help article, two or three support macros and the release note before launch, not after the first ticket. | Support lead | 30 | 76% |
| 6 | List each external dependency with an owner, the date it is confirmed by, and a fallback if it slips or fails. | Staff engineer | 34 | 81% |
| 7 | Name what gets deprioritised or delayed to staff this, and why this bet beats it. | CFO | 1 | 84% |
| 8 | Name the advantage that compounds (data, distribution, integrations or switching cost) and how this bet strengthens it. | Competitor PM | 1 | 88% |
| 9 | Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage. | Support lead | 30 | 93% |
| 10 | Run a support and CS briefing a week before launch with a demo, known issues and the escalation path. | Support lead | 30 | 97% |
| 11 | Add a “why now” paragraph: what changed in the market, and what it costs to wait two quarters. | Competitor PM | 1 | 100% |

## Objections

### CFO: fix first

- **L1 · No business case** (medium, severity 4 x likelihood 3 = 12). Nothing here says how this makes or saves money. Is it a paid tier, a retention play, a cost cut? Pick one and put a number on it. *Fix:* State the business case: which line it moves (revenue, retention or cost) and by how much, with the assumption behind the number.
- **L1 · No opportunity cost** (medium, severity 3 x likelihood 3 = 9). What are we not doing to fund this? Every bet takes people off something else, and this proposal doesn't say what. *Fix:* Name what gets deprioritised or delayed to staff this, and why this bet beats it.

### Staff engineer: fix first

- **L18 · No plan for load** (medium, severity 4 x likelihood 3 = 12). This touches every user, but nothing says what happens under load. What's the latency budget, and what breaks first at ten times today's traffic? *Fix:* Set a latency and capacity budget, load-test at 10x current peak before launch, and add rate limits and alerts.
- **L34 · Uncontrolled dependency** (medium, severity 4 x likelihood 3 = 12). “The sync engine depends on the new storage layer from the platform team.” That's a dependency we don't control. What's the fallback when it's late, down or changes its terms? *Fix:* List each external dependency with an owner, the date it is confirmed by, and a fallback if it slips or fails.

### Support lead: fix first

- **L30 · No support load estimate** (high, severity 4 x likelihood 4 = 16). Nobody asked support. How many new tickets does this create in week one, who answers them, and with what? *Fix:* Estimate week-one ticket volume (a similar past launch is a fine baseline), staff for it, and agree an escalation path with the support lead.
- **L30 · No help docs or macros** (medium, severity 3 x likelihood 4 = 12). When a customer asks how this works, what do we link them to? No help article, no macros, no release note. *Fix:* Write the help article, two or three support macros and the release note before launch, not after the first ticket.
- **L30 · No escalation path** (medium, severity 3 x likelihood 3 = 9). When this breaks for a paying customer, what's the escalation path? There's no runbook and no on-call. *Fix:* Write a one-page runbook: symptoms, how to check, who to page, and the customer message for an outage.
- **L30 · Support hears about it on launch day** (medium, severity 3 x likelihood 3 = 9). This changes how customers work, and my team hears about it on launch day. Who trains support and CS, and when? *Fix:* Run a support and CS briefing a week before launch with a demo, known issues and the escalation path.

### Competitor PM: fix first

- **L1 · Competition ignored** (medium, severity 4 x likelihood 3 = 12). You wrote this as if you're the only one shipping. I'd ship the same thing within a quarter of your launch, and nothing here says why customers would stay with you. *Fix:* Add a competition section: who already offers this, how they would respond, and what makes yours hard to copy.
- **L1 · Nothing hard to copy** (medium, severity 3 x likelihood 3 = 9). What stops me copying this? If it's a feature, I can clone it. If it's your data or your distribution, say so. *Fix:* Name the advantage that compounds (data, distribution, integrations or switching cost) and how this bet strengthens it.
- **L1 · No reason it has to be now** (low, severity 2 x likelihood 3 = 6). Why now? If the window is real, say what closes it. If it isn't, this can wait for a better-evidenced quarter. *Fix:* Add a “why now” paragraph: what changed in the market, and what it costs to wait two quarters.

---

Generated locally by [premortem](https://github.com/yashkkapilesh/premortem) from `offline-mode.md` with 40 deterministic probes. Same input, same verdict.
