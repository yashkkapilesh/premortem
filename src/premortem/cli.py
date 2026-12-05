"""Command-line interface: ``premortem proposal.md``."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__
from .badge import badge_markdown
from .engine import Options, analyze
from .models import KILL, MITIGATE, Report
from .parse import parse_file
from .personas import BY_ID, PERSONAS
from .probes import load_probes
from .redact import Redactor
from .redact import apply as apply_redaction
from .report import FORMATS, render
from .report.jsonout import to_dict
from .report.sarif import render_sarif

DEMO = Path(__file__).parent / "demo" / "ai-standup-digest.md"

EPILOG = """examples:
  premortem --demo                                keyless demo on the bundled proposal
  premortem proposal.md                           the panel's verdict in the terminal
  premortem proposal.md -f html -o premortem.html
  premortem proposal.md --out-dir premortem-out   HTML, Markdown, JSON, SVG card, SARIF, badge
  premortem docs/bets/*.md --fail-on kill         CI gate: exit 1 if any bet is stamped kill
  premortem --list-probes                         every probe, by seat

exit codes: 0 ok, 1 gate failed (--fail-on / --fail-under), 2 usage or input error
"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="premortem",
        description="A five-seat red-team panel for product bets. A CFO, a staff engineer, a "
                    "support lead, a competitor PM and a sceptical customer attack your "
                    "proposal with deterministic probes, then a judge writes a kill memo: "
                    "proceed, proceed with mitigations, or kill. Local, stdlib-only.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("files", nargs="*", help="proposal files (.md or .txt)")
    p.add_argument("-f", "--format", choices=FORMATS, default="text", help="stdout format")
    p.add_argument("-o", "--output", metavar="FILE", help="write the --format output to FILE")
    p.add_argument("--out-dir", metavar="DIR",
                   help="write HTML, Markdown, JSON, SVG card, SARIF and badge per proposal")
    p.add_argument("--fail-on", choices=("kill", "mitigate"),
                   help="exit 1 if any verdict is kill (or kill/mitigate with 'mitigate')")
    p.add_argument("--fail-under", type=float, metavar="N",
                   help="exit 1 if any proposal's survival odds are below N (0-100)")
    p.add_argument("--kill-under", type=float, default=35.0, metavar="N",
                   help="survival odds below N mean kill (default 35)")
    p.add_argument("--proceed-at", type=float, default=70.0, metavar="N",
                   help="survival odds at or above N, with no kill votes, mean proceed "
                        "(default 70)")
    p.add_argument("--seats", metavar="LIST",
                   help=f"only these seats, comma-separated ({', '.join(BY_ID)})")
    p.add_argument("--probes", action="append", metavar="FILE", default=[],
                   help="extra probe JSON (repeatable; same id replaces a built-in probe)")
    p.add_argument("--disable", action="append", metavar="ID", default=[],
                   help="turn off a probe by id (repeatable), e.g. comp/no-why-now")
    p.add_argument("--list-probes", action="store_true", help="list every probe and exit")
    p.add_argument("--redact", action="store_true",
                   help="redact emails and phone numbers in reports and the LLM payload")
    p.add_argument("--redact-names", metavar="LIST", default="",
                   help="comma-separated names to redact (implies --redact)")
    p.add_argument("--llm", action="store_true",
                   help="optional BYOK pass: each seat's argument written by a model (sends the "
                        "proposal text; never changes the verdict)")
    p.add_argument("--provider", choices=("auto", "anthropic", "openai", "ollama"),
                   default="auto", help="LLM provider (default: from env vars)")
    p.add_argument("--model", help="LLM model name (or env PREMORTEM_MODEL)")
    p.add_argument("--demo", action="store_true",
                   help="run on the bundled example proposal (no key needed)")
    p.add_argument("--no-color", action="store_true", help="disable ANSI colours")
    p.add_argument("-q", "--quiet", action="store_true", help="only print errors and gate result")
    p.add_argument("--version", action="version", version=f"premortem {__version__}")
    return p


def _display(path: str, demo: bool = False) -> str:
    p = Path(path)
    if demo:
        return f"demo/{p.name}"
    try:
        rel = os.path.relpath(p)
    except ValueError:
        return p.as_posix()
    return Path(rel).as_posix() if not rel.startswith("..") else p.as_posix()


def _write(path: str | Path, text: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _write_out_dir(reports: list[Report], out_dir: str) -> None:
    root = Path(out_dir)
    used: set[str] = set()
    index = []
    for r in reports:
        stem = Path(r.document.path).stem or "proposal"
        name, k = stem, 2
        while name in used:
            name, k = f"{stem}-{k}", k + 1
        used.add(name)
        for fmt, ext in (("html", "html"), ("md", "md"), ("json", "json"), ("svg", "svg")):
            _write(root / f"{name}.premortem.{ext}", render(r, fmt))
        _write(root / f"{name}.badge.md",
               badge_markdown(r.verdict.code, r.verdict.survival) + "\n")
        index.append({"proposal": r.document.path, "name": name, "verdict": r.verdict.code,
                      "survival": r.verdict.survival, "objections": len(r.objections)})
    _write(root / "premortem.sarif", render_sarif(reports))
    _write(root / "summary.json", json.dumps({"proposals": index}, indent=2) + "\n")


def _list_probes() -> str:
    probes = load_probes()
    lines = []
    for persona in PERSONAS:
        mine = [p for p in probes if p.persona == persona.id]
        lines.append(f"{persona.name} ({len(mine)} probes): {persona.stance}")
        for p in mine:
            lines.append(f"  {p.id:<34} {p.kind:<8} s{p.severity} l{p.likelihood}  {p.title}")
        lines.append("")
    lines.append(f"{len(probes)} probes. Add your own with --probes FILE (see CONTRIBUTING.md).")
    return "\n".join(lines) + "\n"


def _gate(reports: list[Report], args: argparse.Namespace) -> list[str]:
    failures = []
    bad = {KILL} if args.fail_on == "kill" else {KILL, MITIGATE} if args.fail_on else set()
    for r in reports:
        if r.verdict.code in bad:
            failures.append(f"{r.document.path}: verdict {r.verdict.label.lower()}")
        if args.fail_under is not None and r.verdict.survival < args.fail_under:
            failures.append(f"{r.document.path}: survival odds {r.verdict.survival:g}% < "
                            f"{args.fail_under:g}%")
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list_probes:
        sys.stdout.write(_list_probes())
        return 0
    if args.redact_names:
        args.redact = True
    if args.demo:
        args.files = [str(DEMO)]
    if not args.files:
        parser.print_usage(sys.stderr)
        print("premortem: error: give a proposal file or try `premortem --demo`",
              file=sys.stderr)
        return 2
    if len(args.files) > 1 and args.format in ("html", "svg") and not args.output \
            and not args.out_dir:
        print("premortem: error: use --out-dir for HTML or SVG with several proposals",
              file=sys.stderr)
        return 2
    seats = None
    if args.seats:
        seats = {s.strip() for s in args.seats.split(",") if s.strip()}
        unknown = seats - set(BY_ID)
        if unknown:
            print(f"premortem: error: unknown seat {', '.join(sorted(unknown))} "
                  f"(use {', '.join(BY_ID)})", file=sys.stderr)
            return 2
    try:
        probes = load_probes(args.probes, only=seats, disable=set(args.disable))
    except (OSError, ValueError) as exc:
        print(f"premortem: error: {exc}", file=sys.stderr)
        return 2
    opts = Options(kill_under=args.kill_under, proceed_at=args.proceed_at)
    redactor = Redactor(args.redact, args.redact_names.split(","))
    reports: list[Report] = []
    for f in args.files:
        try:
            doc = parse_file(f)
        except (OSError, ValueError) as exc:
            print(f"premortem: error: {exc}", file=sys.stderr)
            return 2
        doc.path = _display(f, args.demo)
        r = analyze(doc, probes, opts)
        if seats:
            r.settings["seats"] = sorted(seats)
        apply_redaction(r, redactor)
        if args.llm:
            from .llm import LLMError, apply_llm

            try:
                apply_llm(r, args.provider, args.model,
                          notify=(lambda _m: None) if args.quiet else None)
            except LLMError as exc:
                print(f"premortem: error: {exc}", file=sys.stderr)
                return 2
        reports.append(r)

    color = (not args.no_color and not os.environ.get("NO_COLOR") and sys.stdout.isatty()
             and not args.output)
    if args.format == "json" and len(reports) > 1:
        output = json.dumps({"proposals": [to_dict(r) for r in reports]}, indent=2,
                            ensure_ascii=False) + "\n"
    elif args.format == "sarif":
        output = render_sarif(reports)
    else:
        output = "\n".join(render(r, args.format, color=color) for r in reports)
    if args.output:
        _write(args.output, output)
    elif not args.quiet:
        sys.stdout.write(output)
    if args.out_dir:
        _write_out_dir(reports, args.out_dir)

    failures = _gate(reports, args)
    for msg in failures:
        print(f"premortem: gate failed: {msg}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
