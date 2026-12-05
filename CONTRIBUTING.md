# Contributing to premortem

Thanks for helping proposals die early and cheaply. Contributions of every size are welcome:
a new probe, a better objection, a phrase that should count as a rollback plan, or a bug
report with a one-line repro.

## Dev setup

```bash
git clone https://github.com/yashkkapilesh/premortem && cd premortem
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
premortem --demo
```

Runtime code must stay **standard library only** (Python 3.10+). `pytest` and `ruff` are
dev-only.

## Run the checks

```bash
ruff check .
python -m pytest -q
# if your change affects output, regenerate the committed examples:
cd examples
premortem ai-standup-digest.md offline-mode.md bulk-edit.md --out-dir output -q
premortem ai-standup-digest.md --no-color > output/ai-standup-digest.premortem.txt
```

If the HTML or card changes, refresh `docs/report.png` (the HTML report at 1280×800, device
scale factor 2) with Playwright or any browser, and look at it at 400px wide and in dark mode
before you open the PR.

The bundled demo (`src/premortem/demo/ai-standup-digest.md`) is a copy of
`examples/ai-standup-digest.md`; a test fails if they drift.

## Project layout

| Module | What it does |
|---|---|
| `parse.py` | `.md/.txt` → line-numbered lines, sections and sentences |
| `probes/*.json` | **The probe library, one file per seat (start here)** |
| `probes.py` | Loads and validates probes; `--probes` files |
| `personas.py` | The five seats: names, stances and the fixed voice used by `--llm` |
| `engine.py` | Runs probes, votes, judges, ranks mitigations |
| `report/words.py` | The finding, context, stamp and memo lines every surface shares |
| `report/` | Text, Markdown, JSON, SARIF, HTML report and SVG card |
| `llm.py` | Optional BYOK seat arguments |

## Add a probe

A probe is one question a seat asks every proposal. Add it to the seat's file in
`src/premortem/probes/`:

```json
{
  "id": "sup/no-localisation",
  "persona": "support-lead",
  "title": "No plan for other languages",
  "kind": "absent",
  "when_doc": ["\\b(international|EU|Japan|global launch)\\b"],
  "patterns": ["locali[sz]|translat|i18n"],
  "anchor": ["rollout|launch"],
  "severity": 3,
  "likelihood": 3,
  "objection": "This launches abroad, and my team answers in English only. Who translates the help article?",
  "mitigation": "List the launch languages and budget translation of the UI, help article and macros.",
  "tags": ["support"]
}
```

| Field | Meaning |
|---|---|
| `kind` | `absent`: fires once if no `patterns` match anywhere. `present`: fires per sentence that matches |
| `patterns` | Case-insensitive regexes |
| `unless` | (`present`) a sentence matching any of these is fine (e.g. it already cites evidence) |
| `unless_doc` / `when_doc` | skip the probe if the proposal matches / doesn't match these |
| `in_section` | (`absent`) only look in sections whose heading matches this regex |
| `anchor` | (`absent`) the heading to point at, first match wins; else the title |
| `boost` | `[{"pattern": "...", "severity": 1, "likelihood": 1}]` raises the levels when present |
| `max_hits` | (`present`) at most this many objections (default 3) |
| `unsupported` | mark the quoted sentence as an unsupported claim (redacted in the memo) |
| `objection` / `mitigation` | `{quote}` is replaced by the sentence, `{title}` by the proposal title |

Write the objection in the seat's voice, about the proposal, never about the author. Then add
a test in `tests/test_engine.py` with one proposal that should trigger it and one that should
not, and check the three examples still land on kill, proceed with mitigations and proceed.

## Add a probe without code

Teams can keep their own probes outside this repo: put them in a JSON file (a list, or
`{"probes": [...]}`) and pass `--probes team-probes.json`. A probe with the same `id` as a
built-in one replaces it, and `--disable ID` turns one off.

## Style

- Plain words, sentence case, no emoji. Critique the document, never the person.
- Every surface uses `report/words.py` so the finding reads the same everywhere.
- Escape every string from the proposal (`report.common.e`) in HTML and SVG.

## Releasing

Maintainers tag `vX.Y.Z`; `.github/workflows/release.yml` tests, builds and publishes to PyPI
with trusted publishing.

To record the README demo GIF: `vhs docs/demo.tape` ([vhs](https://github.com/charmbracelet/vhs)).
