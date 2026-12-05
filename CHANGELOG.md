# Changelog

## Unreleased

- Improve report navigation, keyboard focus, mobile controls, and print behavior while retaining the tool-specific visual system.

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-05

### Added
- `premortem` CLI (Python 3.10+, standard library only): parses Markdown or text proposals
  into line-numbered sentences and sections.
- A five-seat panel (CFO, staff engineer, support lead, competitor PM, sceptical customer)
  with 40 deterministic probes stored as JSON, one file per seat. Probes are `absent` or
  `present`, can be conditional (`when_doc`), answered (`unless`, `unless_doc`), scoped to a
  section (`in_section`) and boosted (`boost`).
- Objections with severity, likelihood, risk band, the line they target, a quote and a fix.
- Judge: survival odds, per-seat votes (kill, fix first, back it) and a verdict (kill, proceed
  with mitigations, proceed) with configurable lines (`--kill-under`, `--proceed-at`).
- Kill memo: top causes of failure, unsupported claims redacted, one fix per probe ranked by
  survival gained, and the number of fixes needed to reach the proceed line.
- Outputs: terminal (80 columns, NO_COLOR), Markdown memo, JSON, SARIF 2.1.0, self-contained
  HTML report (no JavaScript, strict CSP, dark mode, 400px layout), 1200×630 SVG share card
  with embedded fonts, shields.io badge.
- CI gates: `--fail-on kill|mitigate`, `--fail-under N`.
- `--probes`, `--disable`, `--seats`, `--list-probes`.
- `--redact` / `--redact-names` for emails, phone numbers and names.
- Optional BYOK model-written seat arguments (`--llm`; Anthropic, OpenAI-compatible, Ollama)
  over stdlib HTTPS. Never changes the verdict.
- Agent Skill with one subagent per seat and a judge pass.
- Examples covering all three verdicts, with generated outputs.

[Unreleased]: https://github.com/yashkkapilesh/premortem/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yashkkapilesh/premortem/releases/tag/v0.1.0
