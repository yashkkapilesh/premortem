"""Self-contained HTML report (no JavaScript, strict CSP).

Layout: a manila folder band holding the finding, the key figures and the typed kill memo
with its stamp; the five-seat panel below it on the same folder. Then, on white: the fixes in
order of survival gained, every objection grouped by seat, the proposal as the panel read it
(unsupported claims redacted until hovered or focused), how the verdict was reached, the
badge and the family footer.
"""

from __future__ import annotations

from .. import __version__
from ..badge import badge_markdown, badge_url
from ..models import CRITICAL, HIGH, LEVELS, VOTE_WORDS, Report
from .common import INK, MANILA, MANILA_DEEP, MONO, PAPER, SANS, e, font_face_css
from .dossier import stamp_svg, vote_mark
from .words import (
    causes,
    context,
    finding,
    lower_first,
    pct,
    plural,
    premise,
    required,
    seat_name,
    stamp,
    tally,
)
from .presentation import enhance_report

CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:"
REPO = "github.com/yashkkapilesh/premortem"
MAX_LINES = 400

LIGHT = {
    "paper": "#FFFFFF", "ink": "#111111", "ink-2": "#555555", "rule": "#E4E4E4",
    "field": MANILA, "field-ink": "#111111", "field-ink-2": "#4D3C12", "field-rule": "#C9A04A",
    "tab": MANILA_DEEP, "sheet": PAPER, "sheet-ink": INK, "sheet-ink-2": "#5A5246",
    "sheet-rule": "#D9D2C2", "panel": "#F8F2E2", "focus": "#111111",
    "crit": "#B3261E", "high": "#8A5300", "bar": MANILA, "bar-edge": "#9C7A2A",
    "redact": "#111111", "reveal": "rgba(233,196,106,.45)",
}
DARK = {
    "paper": "#121212", "ink": "#F2F2F2", "ink-2": "#B8B8B8", "rule": "#2E2E2E",
    "field": "#2B2412", "field-ink": "#F2F2F2", "field-ink-2": "#DCCB9E", "field-rule": "#5A4A22",
    "tab": "#3A3018", "sheet": "#F3EEE2", "sheet-ink": INK, "sheet-ink-2": "#5A5246",
    "sheet-rule": "#CFC6B2", "panel": "#1A1A1A", "focus": "#F2F2F2",
    "crit": "#F2857D", "high": "#E9B85A", "bar": "#C9A54E", "bar-edge": "#E9C46A",
    "redact": "#F2F2F2", "reveal": "rgba(233,196,106,.25)",
}


def _vars(tokens: dict[str, str]) -> str:
    return ";".join(f"--{k}:{v}" for k, v in tokens.items())


def _css() -> str:
    dark = _vars(DARK)
    return font_face_css() + f"""
:root{{{_vars(LIGHT)};color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{dark};color-scheme:dark}}}}
:root[data-theme=dark]{{{dark};color-scheme:dark}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;text-size-adjust:100%}}
body{{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.55 {SANS};
-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-underline-offset:3px;text-decoration-thickness:1px}}
a:focus-visible,.redact:focus-visible{{outline:2px solid var(--focus);outline-offset:2px;border-radius:2px}}
.mono,code{{font-family:{MONO};font-size:13px}}
.wrap{{width:min(1120px,100% - 2*max(5vw,16px));margin-inline:auto}}
.skip{{position:absolute;left:-9999px}}.skip:focus{{left:16px;top:16px;background:var(--paper);
padding:8px 12px;z-index:9}}
h1,h2,h3,p{{margin:0}}
h2{{font-size:24px;line-height:1.25;font-weight:700;letter-spacing:-.01em}}
h3{{font-size:16px;line-height:1.4;font-weight:700}}
.small{{font-size:13px;line-height:1.5;color:var(--ink-2)}}
.num{{font-variant-numeric:tabular-nums}}

/* The folder: a manila band with a tab, the finding, the memo and the panel. */
.desk{{padding-top:28px}}
.folder{{background:var(--field);color:var(--field-ink);padding:0 0 72px;position:relative}}
.tabrow{{height:0}}
.tab{{display:inline-flex;gap:16px;align-items:baseline;transform:translateY(-100%);
background:var(--field);padding:8px 24px 6px;border-radius:10px 10px 0 0;font-size:13px;
color:var(--field-ink-2);max-width:100%;overflow:hidden;white-space:nowrap}}
.tab b{{color:var(--field-ink);font-weight:700}}
.lede{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,560px);
grid-template-areas:"title memo" "figs memo";grid-template-rows:auto 1fr;gap:0 64px;
padding-top:40px;align-items:start}}
.title{{grid-area:title;min-width:0}}
.meta{{font-size:13px;color:var(--field-ink-2);overflow-wrap:anywhere}}
.meta .mono{{font-size:13px}}
h1{{font-size:52px;line-height:1.05;letter-spacing:-.02em;font-weight:800;margin:12px 0 16px;
max-width:14ch;text-wrap:balance}}
.context{{max-width:46ch}}
.figs{{margin:48px 0 0;padding:0;min-width:0}}
.figs .hero{{display:flex;align-items:baseline;gap:16px;padding-bottom:16px;
border-bottom:1px solid var(--field-rule)}}
.figs .hero dd{{font-size:112px;line-height:.9;font-weight:900;letter-spacing:-.04em;margin:0}}
.figs .hero dd small{{font-size:48px;letter-spacing:-.02em}}
.figs .hero dt{{font-size:16px;color:var(--field-ink-2);max-width:12ch;line-height:1.3}}
.figs .row{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}}
.figs .row div{{padding:16px 16px 0 0;min-width:0}}
.figs .row div+div{{padding-left:16px;border-left:1px solid var(--field-rule)}}
.figs dd{{margin:0;font-size:44px;line-height:1;font-weight:800;letter-spacing:-.02em;
font-variant-numeric:tabular-nums}}
.figs dt{{font-size:13px;color:var(--field-ink-2);margin-top:8px;line-height:1.35}}
.figs .row div{{display:flex;flex-direction:column-reverse;justify-content:flex-end}}

.figwrap{{grid-area:figs;display:flex;flex-direction:column;align-self:stretch;min-width:0}}
.scale{{margin-top:auto;padding-top:40px}}
.scale .track{{position:relative;height:16px;border:1px solid var(--field-ink)}}
.scale .kz{{position:absolute;inset:0 auto 0 0;background:repeating-linear-gradient(135deg,
var(--field-ink) 0 1.5px,transparent 1.5px 7px);opacity:.55}}
.scale .gz{{position:absolute;top:0;bottom:0;right:0;border-left:1px solid var(--field-ink)}}
.scale b{{position:absolute;top:-8px;bottom:-8px;width:4px;margin-left:-2px;
background:var(--field-ink)}}
.scale .ticks{{position:relative;height:24px;margin-top:8px;font-size:13px;color:var(--field-ink-2)}}
.scale .ticks span{{position:absolute;white-space:nowrap}}
.scale .ticks .end{{transform:translateX(-100%);padding-right:6px}}
.scale .ticks span:last-child{{padding-right:0}}
/* The memo: typed on paper, clipped into the folder, stamped. */
.memo{{grid-area:memo;position:relative;background:var(--sheet);color:var(--sheet-ink);
font-family:{MONO};font-size:14px;line-height:1.55;padding:32px 40px 28px;min-width:0;
box-shadow:0 1px 0 rgba(0,0,0,.08),6px 6px 0 var(--tab)}}
.memo .mono{{font-size:14px}}
.memo .head{{display:flex;justify-content:space-between;gap:16px;align-items:baseline}}
.memo .head b{{font-size:20px;letter-spacing:.18em}}
.memo .head span{{color:var(--sheet-ink-2);font-size:13px}}
.memo dl{{display:grid;grid-template-columns:5ch minmax(0,1fr);gap:0 16px;margin:16px 0 0}}
.memo dt{{color:var(--sheet-ink-2)}}
.memo dd{{margin:0;overflow-wrap:anywhere}}
.memo hr{{border:0;border-top:1px dashed var(--sheet-rule);margin:16px 0}}
.memo p{{max-width:none}}
.memo ol{{list-style:none;margin:12px 0 0;padding:0;counter-reset:c}}
.memo li{{display:grid;grid-template-columns:3ch minmax(0,1fr) auto;gap:0 12px;padding:4px 0;
counter-increment:c}}
.memo li::before{{content:counter(c) ".";color:var(--sheet-ink-2)}}
.memo li b{{font-weight:700}}
.memo li span{{display:block;color:var(--sheet-ink-2);font-size:13px}}
.memo li i{{font-style:normal;color:var(--sheet-ink-2);font-size:13px;text-align:right;
white-space:nowrap}}
.memo .bars{{margin-top:12px}}
.memo .bars div{{display:grid;grid-template-columns:5ch minmax(0,1fr);gap:12px;
align-items:center;padding:3px 0;font-size:13px;color:var(--sheet-ink-2)}}
.memo .bars i{{display:block;height:14px;background:var(--sheet-ink)}}
.memo .foot{{display:flex;justify-content:space-between;align-items:center;gap:8px;
margin-bottom:-8px}}
.memo .foot p{{color:var(--sheet-ink-2);line-height:1.2}}
.memo .foot p b{{display:block;color:var(--sheet-ink);font-family:{SANS};font-weight:800;
font-size:28px;font-variant-numeric:tabular-nums;margin-top:4px}}
.stamp{{display:block;flex:0 1 auto;width:clamp(200px,58%,300px);height:auto;margin:-18px -30px -14px 0;
color:var(--sheet-ink);opacity:.92;pointer-events:none}}
.stamp.long{{width:clamp(220px,66%,330px)}}

/* The panel: five seats at the table. */
.panel{{margin-top:64px}}
.panel-head{{display:flex;justify-content:space-between;gap:16px;align-items:baseline;
flex-wrap:wrap;padding-bottom:16px;border-bottom:1px solid var(--field-ink)}}
.panel-head p{{color:var(--field-ink-2)}}
.seats{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));list-style:none;margin:0;
padding:0}}
.seat{{padding:20px 20px 0 0;min-width:0}}
.seat+.seat{{padding-left:20px;border-left:1px solid var(--field-rule)}}
.seat svg{{display:block;width:48px;height:48px;color:var(--field-ink)}}
.seat h3{{margin-top:12px}}
.seat .vote{{font-weight:700;font-size:16px}}
.seat .stance{{font-size:13px;color:var(--field-ink-2);margin-top:4px;line-height:1.45}}
.seat .count{{font-size:13px;margin-top:8px}}

/* Details on white. */
main section{{padding:72px 0 0}}
.lead{{max-width:70ch;margin-top:8px;color:var(--ink-2)}}
.scroll{{overflow-x:auto;margin-top:24px}}
table{{border-collapse:collapse;width:100%;font-size:16px;line-height:1.45}}
th,td{{text-align:left;padding:12px 16px 12px 0;border-bottom:1px solid var(--rule);
vertical-align:top}}
th{{font-weight:600;font-size:13px;color:var(--ink-2);border-bottom-color:var(--ink)}}
th.num,td.num{{text-align:right}}
td.fix{{min-width:30ch;max-width:62ch}}
td .who{{display:block;font-size:13px;color:var(--ink-2);margin-top:2px}}
td .who .sm{{display:none}}
td.odds{{width:200px;min-width:160px}}
.meter{{display:flex;align-items:center;gap:12px;justify-content:flex-end}}
.meter span{{flex:0 0 4ch;text-align:right;font-variant-numeric:tabular-nums;font-weight:700}}
.meter i{{flex:1;height:10px;max-width:120px;border:1px solid var(--bar-edge);position:relative}}
.meter i b{{position:absolute;inset:0 auto 0 0;background:var(--bar)}}
.meter i u{{position:absolute;top:-4px;bottom:-4px;width:1px;background:var(--ink)}}
tr.line td{{border-bottom-color:var(--ink)}}

.seatgroup{{margin-top:48px;display:grid;grid-template-columns:240px minmax(0,1fr);gap:16px 48px}}
.seatgroup header{{position:sticky;top:24px;align-self:start}}
.seatgroup header svg{{width:40px;height:40px;display:block;color:var(--ink)}}
.seatgroup header h3{{font-size:24px;line-height:1.2;margin-top:12px}}
.seatgroup header p{{font-size:13px;color:var(--ink-2);margin-top:4px}}
.seatgroup header .vote{{color:var(--ink);font-weight:700;font-size:16px;margin-top:8px}}
.objs{{list-style:none;margin:0;padding:0;min-width:0}}
.objs li{{display:grid;grid-template-columns:64px minmax(0,1fr);gap:0 16px;padding:16px 0;
border-top:1px solid var(--rule)}}
.objs .ref{{padding-top:2px}}
.objs h4{{margin:0;font-size:16px;font-weight:700;line-height:1.4}}
.objs h4 span{{display:block;font-weight:400;font-size:13px;color:var(--ink-2);margin-top:2px}}
.objs h4 span.critical{{color:var(--crit);font-weight:600}}
.objs h4 span.high{{color:var(--high);font-weight:600}}
.objs .say{{max-width:68ch;margin-top:4px}}
.objs .fixit{{max-width:68ch;margin-top:6px;color:var(--ink-2)}}
.objs .fixit b{{color:var(--ink);font-weight:600}}
.objs .llm{{max-width:68ch;margin-top:8px;font-size:13px;color:var(--ink-2)}}
.empty{{margin-top:16px;max-width:70ch}}

.src{{list-style:none;margin:24px 0 0;padding:0;border-top:1px solid var(--rule)}}
.src li{{display:grid;grid-template-columns:5ch minmax(0,1fr) minmax(0,300px);gap:0 24px;
padding:3px 0;min-width:0}}
.src .n{{font-family:{MONO};font-size:13px;color:var(--ink-2);text-align:right;padding-top:2px}}
.src .t{{min-width:0;overflow-wrap:anywhere;max-width:70ch}}
.src .t.h{{font-weight:700}}
.src .t.code{{font-family:{MONO};font-size:13px;color:var(--ink-2)}}
.src .notes{{font-size:13px;line-height:1.45;color:var(--ink-2);min-width:0;padding-top:2px}}
.src .notes a{{display:block;text-decoration:none}}
.src .notes a:hover{{text-decoration:underline}}
.src .notes b{{color:var(--ink);font-weight:600}}
.src li.hit{{background:var(--panel)}}
.src li.blank{{min-height:12px;padding:0}}
.src li.blank .n{{font-size:0}}
.src li.hit .n{{color:var(--ink);font-weight:700}}
.redact{{background:var(--redact);color:transparent;border-radius:1px;cursor:help;
-webkit-box-decoration-break:clone;box-decoration-break:clone;padding:0 2px}}
.redact:hover,.redact:focus{{background:var(--reveal);color:var(--ink);outline:1px solid var(--ink)}}
.legend{{display:flex;flex-wrap:wrap;gap:8px 32px;margin-top:16px;font-size:13px;color:var(--ink-2)}}
.legend span{{display:inline-flex;align-items:center;gap:8px}}
.legend i{{display:inline-block;width:40px;height:12px;background:var(--redact)}}
.legend em{{display:inline-block;width:40px;height:12px;background:var(--panel);
border:1px solid var(--rule)}}

.rubric{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));
gap:24px 48px;margin-top:24px}}
.rubric div{{border-top:1px solid var(--rule);padding-top:12px;min-width:0}}
.rubric p{{margin-top:6px;color:var(--ink-2);max-width:60ch}}
.reasons{{margin:16px 0 0;padding-left:20px;max-width:70ch}}
.snippet{{display:block;margin-top:16px;padding:12px 16px;background:var(--panel);
border:1px solid var(--rule);overflow-x:auto;white-space:pre}}

footer{{margin-top:96px;padding:24px 0 48px;border-top:1px solid var(--rule)}}
.lockup{{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;align-items:baseline}}
.lockup b{{font-weight:700}}
.lockup a{{color:var(--ink-2)}}
footer .small{{margin-top:8px;max-width:70ch}}

@media (max-width:1060px){{
 .lede{{grid-template-columns:minmax(0,1fr);grid-template-areas:"title" "memo" "figs";gap:0}}
 h1{{max-width:18ch}}
 .memo{{margin-top:32px;max-width:640px}}
 .figwrap{{max-width:640px}}
 .seats{{grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:0}}
 .seat,.seat+.seat{{padding:16px 0;border-left:0;border-bottom:1px solid var(--field-rule);
  display:grid;grid-template-columns:48px minmax(0,1fr);gap:0 16px;align-items:start}}
 .seat h3{{margin-top:0}}
 .seatgroup{{grid-template-columns:minmax(0,1fr)}}
 .seatgroup header{{position:static}}
 .rubric{{grid-template-columns:repeat(2,minmax(0,1fr))}}
 .src li{{grid-template-columns:4ch minmax(0,1fr)}}
 .src .notes{{grid-column:2}}
}}
@media (max-width:560px){{
 .desk{{padding-top:24px}}
 .folder{{padding-bottom:48px}}
 .lede{{padding-top:28px}}
 h1{{font-size:44px}}
 .memo{{padding:28px 20px 24px;font-size:13px;box-shadow:4px 4px 0 var(--tab)}}
 .memo .mono{{font-size:13px}}
 .memo li{{grid-template-columns:3ch minmax(0,1fr)}}
 .memo li i{{grid-column:2;text-align:left}}
 .stamp,.stamp.long{{width:64%;margin-right:-14px}}
 .memo .foot p b{{font-size:24px}}
 .figs .hero dd{{font-size:88px}}
 .figs .hero dd small{{font-size:40px}}
 .figs dd{{font-size:36px}}
 .figs .row div+div{{padding-left:12px}}
 .objs li{{grid-template-columns:minmax(0,1fr)}}
 .rubric{{grid-template-columns:minmax(0,1fr)}}
 .objs .ref{{padding:0 0 4px}}
 td.odds{{min-width:64px;width:auto}}
 .ln{{display:none}}
 td .who .sm{{display:inline}}
 .tab span:last-child{{display:none}}
 .meter i{{display:none}}
}}
@media print{{.folder{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
"""


# --------------------------------------------------------------------------- folder


def _figures(report: Report) -> str:
    v = report.verdict
    serious = report.count(CRITICAL) + report.count(HIGH)
    items = [
        (str(len(report.objections)), "objections raised"),
        (str(serious), "critical or high"),
        (str(len(report.unsupported)), "unsupported claims"),
    ]
    row = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for value, label in items)
    return (f'<div class="figwrap"><dl class="figs"><div class="hero"><dd>{pct(v.survival)}<small>%</small></dd>'
            f'<dt>survival odds, as the panel reads it</dt></div>'
            f'<div class="row">{row}</div></dl>{_scale(report)}</div>')


def _scale(report: Report) -> str:
    """Survival odds on a 0 to 100 scale with the kill and proceed lines marked."""
    s = report.settings
    kill = float(s.get("kill_under", 35))
    go = float(s.get("proceed_at", 70))
    odds = report.verdict.survival
    return (f'<div class="scale" role="img" aria-label="Survival odds {pct(odds)}% on a scale '
            f'where under {kill:g}% means kill and {go:g}% or more means proceed">'
            f'<div class="track"><i class="kz" style="width:{kill:g}%"></i>'
            f'<i class="gz" style="left:{go:g}%"></i>'
            f'<b style="left:{min(100, odds):.1f}%"></b></div>'
            f'<div class="ticks"><span style="left:{kill:g}%" class="end">Kill under {kill:g}%'
            f'</span><span style="left:100%" class="end">Proceed from {go:g}%</span></div></div>')


def _memo(report: Report) -> str:
    v = report.verdict
    doc = report.document
    main, sub = stamp(report)
    file_no = str(report.settings.get("file_number", ""))
    label = f"Stamped: {main} {sub}".strip()
    stamp_html = stamp_svg(main, sub, file_no, label)
    if sub:
        stamp_html = stamp_html.replace('class="stamp"', 'class="stamp long"', 1)
    items = []
    for o in causes(report, 3 if report.unsupported else 5):
        items.append(f"<li><div><b>{e(o.title)}</b><span>{e(seat_name(o.persona))}, "
                     f"line {e(o.line)}</span></div><i>risk {e(o.risk)}</i></li>")
    reasons = (f"<p>{e(premise(report))}</p><ol>{''.join(items)}</ol>" if items else
               f"<p>{e(premise(report))}</p>")
    bars = ("<hr><p>Unsupported claims: none found, nothing to redact</p>"
            if report.objections else "")
    if report.unsupported:
        rows = []
        longest = max(len(o.quote) for o in report.unsupported)
        for o in sorted(report.unsupported, key=lambda o: o.line)[:3]:
            width = 30 + round(70 * len(o.quote) / max(longest, 1))
            rows.append(f'<div><span>L{e(o.line)}</span><i style="width:{width}%"></i></div>')
        more = len(report.unsupported) - 3
        tail = f'<div><span></span>and {more} more</div>' if more > 0 else ""
        bars = (f'<hr><p>Unsupported claims, redacted until sourced</p>'
                f'<div class="bars" aria-label="{len(report.unsupported)} redacted claims">'
                f'{"".join(rows)}{tail}</div>')
    return f"""<article class="memo" aria-label="Kill memo">
<div class="head"><b>MEMO</b><span>Confidential</span></div>
<dl><dt>From</dt><dd>Pre-mortem panel, five seats</dd>
<dt>Re</dt><dd>{e(doc.title)}</dd>
<dt>File</dt><dd>{e(file_no)}</dd></dl>
<hr>
{reasons}
{bars}
<hr>
<div class="foot"><p>Survival odds<b>{pct(v.survival)}%</b></p>
{stamp_html}</div>
</article>"""


def _seat_svg(vote: str, size: int = 48) -> str:
    r = size / 2
    return (f'<svg viewBox="0 0 {size} {size}" aria-hidden="true" focusable="false">'
            f'{vote_mark(vote, r, r, r - 1, paper="var(--field)")}</svg>')


def _panel(report: Report) -> str:
    seats = []
    for s in report.seats:
        n = len(s.objections)
        worst = f", worst risk {s.worst}" if s.worst else ""
        seats.append(
            f'<li class="seat">{_seat_svg(s.vote)}<div><h3>{e(s.name)}</h3>'
            f'<p class="vote">{e(VOTE_WORDS[s.vote].capitalize())}</p>'
            f'<p class="count">{plural(n, "objection", "objections")}{worst}</p>'
            f'<p class="stance">{e(s.stance)}</p></div></li>')
    return (f'<section class="panel" aria-labelledby="panel"><div class="panel-head">'
            f'<h2 id="panel">The panel</h2><p>{e(tally(report).capitalize())}</p></div>'
            f'<ul class="seats">{"".join(seats)}</ul></section>')


def _meta(report: Report) -> str:
    return f'Pre-mortem of <span class="mono">{e(report.document.path)}</span>'


# --------------------------------------------------------------------------- details


def _fixes(report: Report) -> str:
    if not report.mitigations:
        return ('<p class="empty">Nothing to fix: no probe found a gap. The panel would still '
                'ask you to write down how you will know, in three months, that it worked.</p>')
    v = report.verdict
    line = float(report.settings.get("proceed_at", 70))
    need = len(required(report))
    rows = [f'<tr><td class="num">0</td><td class="fix">As written</td><td class="ln"></td>'
            f'<td class="odds">{_meter(v.survival, line)}</td></tr>']
    shown = report.mitigations[:min(max(need + 3, 8), 12)]
    for i, m in enumerate(shown, start=1):
        refs = ", ".join(f'<a href="#L{n}">L{n}</a>' for n in m.lines)
        cls = ' class="line"' if i == need else ""
        rows.append(f'<tr{cls}><td class="num">{i}</td><td class="fix">{e(m.action)}'
                    f'<span class="who">{e(seat_name(m.persona))}: {e(lower_first(m.title))}'
                    f'<span class="sm">, line {", ".join(str(n) for n in m.lines)}</span></span></td>'
                    f'<td class="mono ln">{refs}</td>'
                    f'<td class="odds">{_meter(m.survival_after, line)}</td></tr>')
    rest = report.mitigations[len(shown):]
    if rest:
        last = rest[-1].survival_after
        rows.append(f'<tr><td class="num">{len(shown) + 1}+</td><td class="fix">The other '
                    f'{plural(len(rest), "fix", "fixes")}, listed with every objection below'
                    f'<span class="who">{e(", ".join(sorted({seat_name(m.persona) for m in rest})))}'
                    f'</span></td><td class="ln"></td><td class="odds">{_meter(last, line)}</td></tr>')
    if need:
        total = len(report.mitigations)
        lead = (f"Each fix removes the objections behind it, biggest gain first. It takes "
                f"{need} of the {total} fixes to lift survival odds from {pct(v.survival)}% to "
                f"{pct(report.mitigations[need - 1].survival_after)}%, past the proceed line of "
                f"{line:g}% (the thin mark on each bar).")
    else:
        lead = ("Survival odds are already past the proceed line. These fixes close the "
                "remaining gaps.")
    return (f'<p class="lead">{lead}</p><div class="scroll"><table><thead><tr>'
            '<th class="num">#</th><th>Fix</th><th class="ln">Lines</th><th class="num">Odds after'
            '</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")


def _meter(value: float, line: float) -> str:
    return (f'<div class="meter"><i aria-hidden="true"><b style="width:{min(100, value):.1f}%">'
            f'</b><u style="left:{line:g}%"></u></i><span>{pct(value)}%</span></div>')


def _level_words(o) -> str:  # type: ignore[no-untyped-def]
    return (f'<span class="{o.level}">{o.level.capitalize()}, severity {o.severity} × '
            f'likelihood {o.likelihood} = {o.risk}</span>')


def _objections(report: Report) -> str:
    if not report.objections:
        return '<p class="empty">No objections. Every probe in the library came back clean.</p>'
    out = []
    for s in report.seats:
        mine = [report.objection(oid) for oid in s.objections]
        if mine:
            lis = "".join(
                f'<li id="{e(o.id)}"><a class="ref mono" href="#L{e(o.line)}">L{e(o.line)}</a>'
                f'<div><h4>{e(o.title)}{_level_words(o)}</h4>'
                f'<p class="say">{e(o.objection)}</p>'
                f'<p class="fixit"><b>Fix:</b> {e(o.mitigation)}</p></div></li>' for o in mine)
            body = f'<ol class="objs">{lis}</ol>'
        else:
            body = f'<p class="empty">{e(s.argument)}</p>'
        llm = (f'<p class="llm">Model-written argument (not scored): {e(s.llm_argument)}</p>'
               if s.llm_argument else "")
        icon = (f'<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false">'
                f'{vote_mark(s.vote, 20, 20, 19, paper="var(--paper)")}</svg>')
        out.append(f'<div class="seatgroup"><header>{icon}<h3>{e(s.name)}</h3>'
                   f'<p class="vote">{e(VOTE_WORDS[s.vote].capitalize())}</p>'
                   f'<p>{e(s.stance)}</p></header><div>{body}{llm}</div></div>')
    return "".join(out)


def _redactions(report: Report) -> dict[int, list[tuple[int, int]]]:
    """Character ranges to redact per line: the sentences behind unsupported claims."""
    doc = report.document
    spans: dict[int, list[tuple[int, int]]] = {}
    for o in report.unsupported:
        sent = next((s.text for s in doc.sentences if s.line == o.line and
                     o.quote.rstrip("…") and s.text.startswith(o.quote.rstrip("…"))),
                    None)
        if not sent:
            continue
        no = o.line
        remaining = sent
        first = True
        while remaining and no <= len(doc.lines):
            text = doc.lines[no - 1].text
            if first:
                start = text.find(remaining[:24])
                if start < 0:
                    break
                first = False
            else:
                start = 0
            end = min(len(text), start + len(remaining))
            spans.setdefault(no, []).append((start, end))
            remaining = remaining[end - start:].strip()
            no += 1
    return spans


def _with_redactions(text: str, ranges: list[tuple[int, int]]) -> str:
    out, pos = [], 0
    for start, end in sorted(ranges):
        if start < pos:
            continue
        out.append(e(text[pos:start]))
        out.append(f'<span class="redact" tabindex="0" title="Unsupported claim: hover or focus '
                   f'to read">{e(text[start:end])}</span>')
        pos = end
    out.append(e(text[pos:]))
    return "".join(out)


def _proposal(report: Report) -> str:
    doc = report.document
    notes: dict[int, list[str]] = {}
    for o in report.objections:
        notes.setdefault(o.line, []).append(
            f'<a href="#{e(o.id)}"><b>{e(seat_name(o.persona))}</b> {e(lower_first(o.title))}</a>')
    spans = _redactions(report)
    items = []
    lines = doc.lines[:MAX_LINES]
    # trim trailing blank lines
    while lines and lines[-1].kind == "blank":
        lines = lines[:-1]
    for ln in lines:
        if ln.kind == "code":
            text = e(ln.raw)
            cls = "t code"
        elif ln.kind == "heading":
            text, cls = e(ln.text), "t h"
        else:
            text = _with_redactions(ln.text, spans.get(ln.no, []))
            cls = "t"
        mine = notes.get(ln.no, [])
        hit = ' class="hit"' if mine else (' class="blank"' if ln.kind == "blank" else "")
        note = f'<div class="notes">{"".join(mine)}</div>' if mine else "<div></div>"
        items.append(f'<li id="L{ln.no}"{hit}><span class="n">{ln.no}</span>'
                     f'<div class="{cls}">{text}</div>{note}</li>')
    more = len(doc.lines) - MAX_LINES
    if more > 0:
        items.append(f'<li><span class="n"></span><div class="t">… and {more} more lines'
                     '</div><div></div></li>')
    return f'<ol class="src">{"".join(items)}</ol>'


def _how(report: Report) -> str:
    v = report.verdict
    s = report.settings
    reasons = "".join(f"<li>{e(r)}</li>" for r in v.reasons)
    counts = ", ".join(f"{report.count(lv)} {lv}" for lv in LEVELS)
    return f"""<p class="lead">The verdict is arithmetic on the objections, so anyone can redo it
by hand. Same proposal, same verdict.</p>
<ul class="reasons">{reasons}</ul>
<div class="rubric">
<div><h3>Risk</h3><p>Each objection has a severity and a likelihood from 1 to 5. Risk is their
product: 20 and up is critical, 15 high, 8 medium, below that low. This file: {e(counts)}.</p></div>
<div><h3>Survival odds</h3><p>Start at 100%. Every objection takes half its risk, in percent,
off what is left, so a critical 25 takes 12.5% and a low 4 takes 2%.</p></div>
<div><h3>Votes</h3><p>A seat votes kill with a critical objection or its own odds under 70%,
fix first with a high objection or odds under 90%, otherwise it backs the bet.</p></div>
<div><h3>Verdict</h3><p>Kill if odds fall under {s.get('kill_under', 35):g}% or
{s.get('kill_votes', 3)} or more seats vote kill. Proceed if no seat votes kill and odds reach
{s.get('proceed_at', 70):g}%. Anything between: proceed with mitigations.</p></div>
</div>"""


@enhance_report
def render_html(report: Report) -> str:
    v = report.verdict
    title = finding(report)
    file_no = str(report.settings.get("file_number", ""))
    llm = f'<p class="lead">{e(report.llm_note)}</p>' if report.llm_note else ""
    stamp_main = " ".join(stamp(report)).strip()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>{e(title)}: {e(report.document.title)}</title>
<style>{_css()}</style>
</head>
<body>
<a class="skip" href="#fixes">Skip to the fixes</a>
<div class="desk">
<header class="folder">
<div class="wrap">
<div class="tabrow"><p class="tab"><b>Pre-mortem file {e(file_no)}</b><span>Confidential</span>
<span>Stamped {e(stamp_main.lower())}</span></p></div>
<div class="lede">
<div class="title">
<p class="meta">{_meta(report)}</p>
<h1>{e(title)}</h1>
<p class="context">{e(context(report))}</p>
</div>
{_memo(report)}
{_figures(report)}
</div>
{_panel(report)}
</div>
</header>
</div>
<main class="wrap">
<section aria-labelledby="fixes">
<h2 id="fixes">Fix these first</h2>
{_fixes(report)}
</section>
<section aria-labelledby="objections">
<h2 id="objections">Objections, seat by seat</h2>
<p class="lead">Each seat has its own probe library. An objection quotes the line it targets,
or names the section where something is missing.</p>
{_objections(report)}
{llm}
</section>
<section aria-labelledby="proposal">
<h2 id="proposal">The proposal, as the panel read it</h2>
<p class="lead">Lines with objections are shaded, with the seats that raised them alongside.
Claims stated as fact with nothing behind them are redacted: hover or Tab to one to read it.</p>
<p class="legend"><span><i></i>Unsupported claim</span><span><em></em>Line with an objection</span></p>
{_proposal(report)}
</section>
<section aria-labelledby="how">
<h2 id="how">How the verdict was reached</h2>
{_how(report)}
</section>
<section aria-labelledby="badge">
<h2 id="badge">Badge</h2>
<p class="lead">Paste this at the top of the proposal so reviewers see the verdict first.</p>
<code class="snippet">{e(badge_markdown(v.code, v.survival))}</code>
<p class="small" style="margin-top:8px;overflow-wrap:anywhere">Image URL:
<span class="mono">{e(badge_url(v.code, v.survival))}</span></p>
</section>
</main>
<footer class="wrap">
<p class="lockup"><b>premortem</b><span>Part of the PM tools family</span>
<a href="https://{REPO}">{REPO}</a></p>
<p class="small">Generated locally by premortem {e(__version__)} with {report.probes_checked}
deterministic probes: same input, same verdict. This file has no JavaScript and loads nothing
from the network. It critiques the proposal, never the people who wrote it.</p>
</footer>
</body>
</html>
"""


__all__ = ["CSP", "render_html"]
