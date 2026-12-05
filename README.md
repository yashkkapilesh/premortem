# premortem

premortem puts your product proposal in front of a five-seat red-team panel (a CFO, a staff
engineer, a support lead, a competitor PM and a sceptical customer) and hands back a kill memo:
proceed, proceed with mitigations, or kill. It is for PMs and founders who know they should run
a pre-mortem and keep skipping it.

[![CI](https://github.com/yashkkapilesh/premortem/actions/workflows/ci.yml/badge.svg)](https://github.com/yashkkapilesh/premortem/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![premortem: kill, 11% survival](https://img.shields.io/badge/premortem-kill%2C%2011%25%20survival-red)](examples/output/ai-standup-digest.premortem.md)

![Share card: 4 of 5 seats would kill this bet, 11% survival odds, with the stamped kill memo](examples/output/ai-standup-digest.premortem.svg)

![The HTML report: the finding, the key figures and the kill memo stamped KILL on a manila folder](docs/report.png)

## What's New

- **v0.1.0 (2026-12-05)**: first release. CLI, 40 deterministic probes across five seats, judge
  and kill memo, HTML report, SVG share card, badge, SARIF, Agent Skill with one subagent per
  seat, optional BYOK model-written arguments. See [CHANGELOG](CHANGELOG.md).

## Why

A pre-mortem asks one question before you commit: "It is six months from now and this failed.
Why?" Teams skip it because it needs the right sceptics in the room, and the sceptics are busy.
When it does happen, it is shallow: nobody wants to be the one who kills the CEO's favourite bet.

premortem brings the sceptics to you. Each seat has its own library of probes that read the
proposal the way that person would: the CFO looks for a cost, a business case and a metric that
can fail; the staff engineer for a rollback plan, dependencies and honest dates; the support
lead for ticket load and docs; the competitor PM for what is easy to copy; the customer for
evidence that the problem is real. Every objection quotes the line it attacks and comes with a
fix. A judge does the arithmetic and stamps the memo.

## Quickstart

```bash
pipx install premortem-panel        # or: pip install premortem-panel   (Python 3.10+, zero dependencies)
premortem --demo                    # keyless demo on the bundled proposal
premortem proposal.md --out-dir premortem-report
open premortem-report/proposal.premortem.html
```

From source:

```bash
git clone https://github.com/yashkkapilesh/premortem && cd premortem
pip install -e .
premortem examples/offline-mode.md
# or without installing:
PYTHONPATH=src python -m premortem --demo
```

## Sample output

Real output of `premortem examples/ai-standup-digest.md` (excerpt; full run in
[examples/output/](examples/output/ai-standup-digest.premortem.txt)):

```text
premortem  ai-standup-digest.md                                   File E928 5D97

4 of 5 seats would kill this bet
Survival odds 11%. The most likely cause of failure: no rollback plan, raised by
the staff engineer (line 35).

  Verdict               KILL
  Survival odds          11%
  Objections              35   1 critical, 7 high, 26 medium, 1 low
  Unsupported claims       4   redacted in the memo
  Probes checked          40

  Seat                Vote        Objections  Worst risk
  CFO                 kill                 6          16
  Staff engineer      kill                 7          25
  Support lead        kill                 7          16
  Competitor PM       fix first            6          12
  Sceptical customer  kill                 9          16

  Fix first                               Seat      Lines        Survival odds
   1  Customer claim with no evidence     Customer  14              11% -> 13%
   2  No rollback plan                    Engineer  35              13% -> 15%
   3  Vague metric                        CFO       32,33           15% -> 17%
   4  Everyone at once                    Support   24              17% -> 19%
   5  No success metric with a number     CFO       30              19% -> 20%
      28 more fixes below. With all 33, survival odds reach 100%.

Objections, seat by seat

CFO votes kill
  L30   high      No success metric with a number (risk 16)
                  There's no number that tells us in three months whether this
                  worked. If we can't fail it, we can't kill it, and zombie
                  projects are the expensive kind.
                  fix  Add a success metric with a baseline, a target and a
                       date, plus one guardrail metric that must not get worse.
  ...
```

The bundled examples cover all three verdicts:

| Proposal | Verdict | Survival odds | Report |
|---|---|--:|---|
| [AI Standup Digest](examples/ai-standup-digest.md) | Kill | 11% | [HTML](examples/output/ai-standup-digest.premortem.html) · [memo](examples/output/ai-standup-digest.premortem.md) |
| [Offline mode](examples/offline-mode.md) | Proceed with mitigations | 54% | [HTML](examples/output/offline-mode.premortem.html) · [memo](examples/output/offline-mode.premortem.md) |
| [Bulk edit](examples/bulk-edit.md) | Proceed | 96% | [HTML](examples/output/bulk-edit.premortem.html) · [memo](examples/output/bulk-edit.premortem.md) |

The HTML report opens on a manila folder: the finding, the survival odds on a kill/proceed
scale, and the typed memo with its stamp. Below it come the fixes ranked by how much each one
raises the odds, every objection grouped by seat, and the proposal itself with each objection
pinned to its line. Claims stated as fact with nothing behind them are redacted with black bars
until you hover or Tab to them. It has no JavaScript and follows your light or dark setting.

## How scoring works

1. **Parse** the proposal (`.md` or `.txt`) into line-numbered sentences and sections. Code
   blocks are ignored.
2. **Probe.** Each of the 40 probes belongs to one seat and is one of two kinds:
   - *absent*: fires when something the seat needs never appears (no rollback plan, no cost,
     no competitor named). It targets the section where it should have been.
   - *present*: fires on each sentence that says something risky (an unvalidated customer
     claim, "just a prompt", "on by default for all workspaces"). It quotes that sentence.

   Probes can be conditional (`when_doc`: the data-privacy probe only runs if the proposal
   handles customer data) and can be answered (`unless`, `unless_doc`: a "feature flag" anywhere
   silences the rollback probe; "9 of 14 interviews" in the sentence silences the evidence probe).
3. **Weigh.** Each objection has a severity and a likelihood from 1 to 5; risk is their
   product. 20 and up is critical, 15 high, 8 medium, below that low.
4. **Survival odds.** Start at 100%; every objection takes half its risk, in percent, off what
   is left. A critical 25 takes 12.5%, a low 4 takes 2%.
5. **Vote.** Each seat votes *kill* with a critical objection or its own odds under 70%, *fix
   first* with a high objection or odds under 90%, otherwise *back it*.
6. **Judge.** *Kill* if survival odds are under 35% or 3 or more seats vote kill. *Proceed* if
   no seat votes kill and odds are 70% or more. Anything between: *proceed with mitigations*.
   Both lines are flags (`--kill-under`, `--proceed-at`).
7. **Kill memo.** The top causes of failure, the unsupported claims (redacted), and one fix per
   probe ranked by how much it raises the odds, with the number of fixes it takes to reach the
   proceed line.

| Seat | What it probes (examples) |
|---|---|
| CFO | cost estimate, business case, success metric with a number, vague metrics, payback, opportunity cost, hiring as a dependency, unit cost of usage-priced vendors |
| Staff engineer | rollback plan, uncontrolled dependencies, effort described with adjectives, dates with no buffer, migrations, load, test plan, security and privacy, owner |
| Support lead | ticket load estimate, help docs and macros, everyone-at-once launches, support training, removing features, escalation path, notification fatigue, failure states |
| Competitor PM | competition ignored, first-mover claims, nothing hard to copy, parity plays, price wars, why now, AI anyone can rent |
| Sceptical customer | customer claims with no evidence, no evidence at all, no problem statement, switching cost, assumed willingness to pay, data trust, marketing adjectives, target segment |

Run `premortem --list-probes` for all 40 with their ids, kinds and levels. Same input, same
verdict, every time. No model is involved unless you ask for one.

## CLI

```text
premortem FILE... [-f text|md|json|html|svg|sarif|badge] [-o FILE] [--out-dir DIR]
                  [--fail-on kill|mitigate] [--fail-under N]
                  [--kill-under N] [--proceed-at N] [--seats LIST]
                  [--probes FILE] [--disable ID] [--list-probes]
                  [--redact] [--redact-names LIST]
                  [--llm] [--provider auto|anthropic|openai|ollama] [--model NAME]
                  [--demo] [--no-color] [-q]
```

- `--out-dir` writes `<name>.premortem.html/.md/.json/.svg`, `<name>.badge.md`,
  `premortem.sarif` and `summary.json` for every proposal.
- `-f md` is the kill memo in Markdown, ready to paste into a doc, an issue or a PR comment.
- Exit codes: `0` ok, `1` gate failed (`--fail-on`, `--fail-under`), `2` usage or input error.

## In CI: gate the bets in a repo

Proposals that live in a repo can be checked on every pull request. There is no extra action to
trust: install from PyPI and run the CLI.

```yaml
# .github/workflows/premortem.yml
name: Pre-mortem
on:
  pull_request:
    paths: ["docs/bets/**/*.md"]
permissions:
  contents: read
jobs:
  premortem:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version: "3.12"
      - run: pip install premortem-panel
      - run: premortem docs/bets/*.md --out-dir premortem-report --fail-on kill
```

Full example with the kill memo in the job summary: [examples/github-workflow.yml](examples/github-workflow.yml).

## Use it from your AI agent

The [Agent Skill](skill/premortem/SKILL.md) runs the deterministic CLI first, then spins up one
subagent per seat to argue its objections in its own voice, and a judge pass that writes the
memo without touching the verdict.

| Harness | Install |
|---|---|
| Claude Code | `cp -r skill/premortem ~/.claude/skills/` |
| Codex CLI | add `skill/premortem/SKILL.md` to your `AGENTS.md` (or reference it from there) |
| Cursor | add `skill/premortem/SKILL.md` as a project rule (`.cursor/rules/premortem.md`) |
| Gemini CLI | reference `skill/premortem/SKILL.md` from your `GEMINI.md` |

Then ask: *"Run a pre-mortem on docs/bets/offline-mode.md."*

## Why not ChatPRD / a chatbot / a template?

ChatPRD and other PRD writers help you produce a proposal; they don't try to kill it. A chatbot
asked to "red-team this" gives a different list every run, can't tell you which line it is
attacking, and has no reason to stop. A Notion pre-mortem template is a blank page waiting for
the meeting that keeps getting cancelled. premortem is a free, local, deterministic panel: the
same proposal always gets the same objections, the same odds and the same stamp, every
objection points at a line, and every fix tells you how much it buys. Use it before the
meeting, so the meeting argues about the bet and not about whether anyone thought of rollback.

## Privacy

- Runs entirely on your machine. No login, no telemetry, no network calls by default.
- The HTML report is self-contained, has no JavaScript and loads nothing remote.
- `--llm` is opt-in. It sends the proposal's prose (headings, paragraphs and lists, no code
  blocks, at most 12,000 characters, after `--redact` if set) plus each seat's deterministic
  objections, and asks for one short argument per seat. It prints exactly what it is about to
  send. The arguments are shown labelled as model-written and never change an objection, a vote,
  the odds or the verdict. Keys come from env vars and are never stored.
- `--redact` masks emails and phone numbers (and `--redact-names "Dana,Marco"`) in every report
  and in the model payload.

## Configuration

| Setting | How |
|---|---|
| Verdict lines | `--kill-under 35` and `--proceed-at 70` (survival odds, percent) |
| CI gate | `--fail-on kill` (or `mitigate`), `--fail-under 50` |
| Seats | `--seats cfo,staff-engineer` to run part of the panel |
| Probes | `--probes team-probes.json` adds or replaces probes; `--disable comp/no-why-now` turns one off (see [CONTRIBUTING](CONTRIBUTING.md#add-a-probe-without-code)) |
| LLM provider | `ANTHROPIC_API_KEY` (default model `claude-sonnet-5-5`), or `OPENAI_API_KEY` + `OPENAI_BASE_URL` + `--model`, or `OLLAMA_HOST` + `--model`; override the model with `PREMORTEM_MODEL` |

## Roadmap

- Evidence folder input (link customer claims to interview notes, like [receipts](https://github.com/yashkkapilesh/receipts))
- Read `product.md` context so probes know your segment, metrics and strategy
- Battle mode: two competing bets side by side, one panel
- Probe packs for regulated industries (fintech, health) and for B2B enterprise deals
- Re-run diff: which objections a revision answered

## Contributing

Probes are plain JSON, so adding the question your best sceptic always asks is a five-minute PR.
See [CONTRIBUTING.md](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md) and
[SECURITY.md](SECURITY.md). To record a terminal demo, run `vhs docs/demo.tape`
([vhs](https://github.com/charmbracelet/vhs)).

## Part of the PM tools family

Free, local-first, deterministic tools for product people:

- [momtest-lint](https://github.com/yashkkapilesh/momtest-lint): grades the interviewer, not the interview: a deterministic Interviewer Score for customer-interview transcripts
- [contradiction-miner](https://github.com/yashkkapilesh/contradiction-miner): research synthesis that surfaces disagreement instead of averaging it away
- [pulse](https://github.com/yashkkapilesh/pulse): what the internet said about your product in the last 30 days, as a weekly digest
- [churn-autopsy](https://github.com/yashkkapilesh/churn-autopsy): a cause-of-death certificate and coroner's report for every customer you lost
- [interview-copilot](https://github.com/yashkkapilesh/interview-copilot): a quiet Chrome side-panel co-pilot for live interviews, with a coverage heatmap
- [prdroast](https://github.com/yashkkapilesh/prdroast): roast my PRD: a deterministic 12-dimension critic with a shareable score card
- [reqlint](https://github.com/yashkkapilesh/reqlint): ESLint for requirements: EARS/INCOSE rules, SARIF, GitHub Action and VS Code extension
- [spec-bridge](https://github.com/yashkkapilesh/spec-bridge): compiles a PRD into GitHub Spec Kit / OpenSpec specs with EARS criteria and a gap report
- [receipts](https://github.com/yashkkapilesh/receipts): an evidence-graded PRD: every claim tagged and linked to its source
- [edge-oracle](https://github.com/yashkkapilesh/edge-oracle): the unhappy-path generator: a user story becomes a ranked edge-case matrix and Gherkin
- [spec-drift](https://github.com/yashkkapilesh/spec-drift): did we build what we specified? Spec fidelity for every PR
- [trace-graph](https://github.com/yashkkapilesh/trace-graph): why does this feature exist? Traceability from quote to release
- [rice-calibrate](https://github.com/yashkkapilesh/rice-calibrate): a forecasting score for PMs' RICE and ICE estimates
- [hippo-detector](https://github.com/yashkkapilesh/hippo-detector): roadmap provenance: how much of the roadmap came from evidence
- [premortem](https://github.com/yashkkapilesh/premortem): **this repo**
- [roadmap-timemachine](https://github.com/yashkkapilesh/roadmap-timemachine): churn analytics for roadmaps
- [statusd](https://github.com/yashkkapilesh/statusd): cross-tool status diffs, written for three audiences
- [decision-ledger](https://github.com/yashkkapilesh/decision-ledger): product decision records that don't vanish into Slack
- [meeting-receipt](https://github.com/yashkkapilesh/meeting-receipt): the cost and outcome of every meeting
- [alignment-radar](https://github.com/yashkkapilesh/alignment-radar): a misalignment heatmap for strategy
- [exec-lens](https://github.com/yashkkapilesh/exec-lens): docs rewritten for any audience
- [ab-sanity](https://github.com/yashkkapilesh/ab-sanity): would your A/B test survive a stats reviewer?
- [track-audit](https://github.com/yashkkapilesh/track-audit): tracking plan vs code
- [metric-tree](https://github.com/yashkkapilesh/metric-tree): north-star decomposition
- [launch-gate](https://github.com/yashkkapilesh/launch-gate): launch readiness in CI
- [post-launch-review](https://github.com/yashkkapilesh/post-launch-review): an open post-launch evaluation
- [screen2process](https://github.com/yashkkapilesh/screen2process): as-is processes from screen recordings
- [uat-runner](https://github.com/yashkkapilesh/uat-runner): from acceptance criteria to a recorded UAT run
- [rules-archaeologist](https://github.com/yashkkapilesh/rules-archaeologist): business rules from legacy code
- [change-impact](https://github.com/yashkkapilesh/change-impact): BRD diff and impact analysis
- [pm-wrapped](https://github.com/yashkkapilesh/pm-wrapped): your year in product
- [pm-bench](https://github.com/yashkkapilesh/pm-bench): an open benchmark of LLMs on PM work
- [product-sense-daily](https://github.com/yashkkapilesh/product-sense-daily): a daily product-sense puzzle
- [pm-interview-gym](https://github.com/yashkkapilesh/pm-interview-gym): mock PM interviews with rubric scoring
- [product-md](https://github.com/yashkkapilesh/product-md): product.md and a Product Context MCP, the anchor standard

If premortem talked you out of a bet you would have regretted, a star helps other PMs find it.

## License

[MIT](LICENSE) © 2026 yashkkapilesh

The HTML report and share card embed two fonts under the SIL Open Font License 1.1:
Schibsted Grotesk and JetBrains Mono. Their licences ship next to the font files in
[src/premortem/assets/fonts/](src/premortem/assets/fonts/).
