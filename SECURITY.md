# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | Yes       |
| < 0.1   | No        |

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub private vulnerability reporting:
**Security → Report a vulnerability** on https://github.com/yashkkapilesh/premortem.

- Acknowledgement within **3 business days**.
- Triage and severity assessment within **7 days**.
- Fix or mitigation for high or critical issues targeted within **30 days**, followed by a
  coordinated disclosure and a CHANGELOG entry crediting the reporter (if desired).

## Scope

In scope: the `premortem` CLI and library (`src/premortem`), the generated HTML, SVG, SARIF,
JSON and Markdown outputs, the bundled probe library and the Agent Skill instructions.

Out of scope: vulnerabilities in third-party LLM providers, in GitHub-hosted runners, or in
proposal files you choose to process.

## Threat model (local-first)

- **Inputs are untrusted.** Proposals may come from anyone. premortem never executes them: no
  `eval`/`exec`, no `pickle`, no shell, no YAML loading. Files are capped at 1 MiB, probe files
  at 512 KiB, and regexes at 600 characters each.
- **Reports are XSS-safe.** Every string derived from the proposal is escaped in the HTML report
  and SVG card, and inline HTML tags are stripped while parsing. The HTML report contains no
  JavaScript and ships a strict Content-Security-Policy
  (`default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:`). The SVG card
  has no scripts, links or external images.
- **No network by default.** The only network code is the optional `--llm` pass. It sends the
  proposal's prose and the deterministic objections, requires HTTPS (plain HTTP is allowed only
  for `localhost`, e.g. Ollama) and has a 60-second timeout. API keys are read from environment
  variables and are never written to disk, logs or reports.
- **Custom probes** (`--probes`) are regular expressions you supply; a pathological regex can be
  slow (ReDoS). Only load probe files you trust.
