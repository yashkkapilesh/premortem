---
name: premortem
description: Runs a pre-mortem on a product proposal, PRD, one-pager, launch plan or business case. A five-seat red-team panel (CFO, staff engineer, support lead, competitor PM, sceptical customer) attacks the bet with deterministic probes, then a judge writes a kill memo with survival odds, a verdict (proceed, proceed with mitigations, kill) and ranked mitigations. Use when asked to "run a pre-mortem", "red-team this proposal", "poke holes in this bet", "what could kill this launch", "should we kill this project", "devil's advocate this PRD", or to stress-test a plan before a bet review.
---

# premortem: a red-team panel for product bets

The objections, votes, survival odds and verdict come from a deterministic CLI. Never invent
them or change them. Your job is to run the tool, then make the panel's arguments sharper and
the memo more useful, on top of the numbers.

## 1. Run the CLI (deterministic, local, no API key)

```bash
pip install premortem-panel          # once; stdlib only. Or: pipx install premortem-panel
premortem path/to/proposal.md -f json -o /tmp/premortem.json
premortem path/to/proposal.md --out-dir premortem-report    # HTML report, memo, SVG card, badge
```

- Want to see it work first? `premortem --demo`.
- Exit code 1 only happens with `--fail-on` or `--fail-under` (CI gates).

Read from the JSON: `finding`, `verdict.code` / `verdict.survival` / `verdict.reasons` /
`verdict.fixes_to_proceed`, `seats[]` (vote, objections), `objections[]` (persona, title,
line, quote, severity, likelihood, risk, objection, mitigation), and `mitigations[]` (ranked,
with `survival_after`).

## 2. Convene the panel (one subagent per seat)

If your harness can run subagents, start five in parallel, one per seat. Give each one only:
the proposal text, its seat brief below, and its own objections from the JSON. Ask for 3 to 5
sentences in that seat's voice that (a) argue its strongest objection with specifics from the
proposal, (b) name the one question the author must answer, and (c) say what evidence would
change its vote. Tell it: do not invent facts, numbers or customers; do not change the vote;
critique the proposal, never the people.

| Seat id | Brief |
|---|---|
| `cfo` | Cost, unit economics, payback and opportunity cost. Dry, exact, unimpressed by adjectives. |
| `staff-engineer` | Rollback, dependencies, scale, migrations, security and honest estimates. Has run many incident reviews. |
| `support-lead` | Ticket volume, docs, training, rollout pace and what an angry customer will write in. |
| `competitor-pm` | Works at the main competitor. How easily they could copy, undercut or out-ship this. |
| `customer` | A sceptical target customer. Is the problem real, what does switching cost, would they pay, what happens to their data. |

No subagents? Write the five arguments yourself, one seat at a time, with the same rules.

## 3. Judge and write the memo

Act as the judge. Keep the CLI's verdict and odds exactly. Write:

1. **The stamp line**: `Verdict: <label>. Survival odds <N>%. <finding>.`
2. **The pre-mortem**: "It is six months after launch and <title> has failed." Then the three
   most likely causes, from the top objections, each with its line number.
3. **The panel**: one line per seat: vote, then its sharpest argument from step 2.
4. **Conditions to proceed**: the first `fixes_to_proceed` mitigations, in order, each as a
   concrete task with an owner role. Note how far each moves the odds (`survival_after`).
5. **What would flip the verdict**: the cheapest evidence that would answer the riskiest
   objection (an interview round, a spike, a pricing test).

If you disagree with an objection (for example the proposal answers it in words the probe
missed), say so and quote the line, but do not change the score. Suggest a probe tweak instead.

## Fallback if the CLI is not installed and cannot be installed

Say clearly that the result is a manual estimate, then:
1. For each seat, check the proposal for its basics: CFO (cost, business case, numeric success
   metric), staff engineer (rollback or feature flag, dependencies with fallbacks, test plan,
   security review if it touches customer data), support lead (ticket estimate, help docs,
   staged rollout), competitor PM (competition named, what is hard to copy, why now), customer
   (evidence with counts, a problem statement, a target segment).
2. Each gap is an objection with severity and likelihood from 1 to 5; risk = severity ×
   likelihood.
3. Survival odds = 100% × product of (1 − risk/200). Kill under 35% or if 3+ seats would kill
   (a seat kills on any risk of 20+); proceed at 70%+ with no kill votes; otherwise proceed
   with mitigations.
4. Print a table: `seat | line | objection | risk | fix`, then the memo as in step 3.
