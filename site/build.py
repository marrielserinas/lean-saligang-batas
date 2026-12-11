#!/usr/bin/env python3
"""Site build (P9): site/src/data/*.json (tools/export.py) + copy
templates with {{key}} placeholders -> site/dist/.
Fails (exit 1) on any missing {{key}}. No framework, no npm.
Every number on the site traces to a JSON key; charts are inline SVG
with a data table beside every chart.
"""
import html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site" / "src"
DIST = ROOT / "site" / "dist"

def lookup(counts, key):
    cur = counts
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise KeyError(key)
        cur = cur[part]
    return cur

def substitute(text: str, counts: dict, where: str) -> str:
    def repl(m):
        key = m.group(1).strip()
        try:
            return str(lookup(counts, key))
        except KeyError:
            print(f"build.py: MISSING KEY {{{{{key}}}}} in {where}", file=sys.stderr)
            raise SystemExit(1)
    return re.sub(r"\{\{([^}]+)\}\}", repl, text)

def md_to_html(md: str) -> str:
    out = []
    for line in md.splitlines():
        if line.startswith("# "): out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "): out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("- "): out.append(f"<p>• {html.escape(line[2:])}</p>")
        elif line.strip() == "": continue
        else: out.append(f"<p>{html.escape(line)}</p>")
    return "\n".join(out)

def bar_svg(data: dict) -> str:
    mx = max(data.values()) or 1
    bars = []
    y = 0
    for k, v in data.items():
        w = int(560 * v / mx)
        bars.append(f'<rect x="0" y="{y}" width="{w}" height="16" fill="#e8b34b"></rect>'
                    f'<text x="{w + 6}" y="{y + 13}" fill="#f0e8d8" font-size="12">{html.escape(k)}: {v}</text>')
        y += 22
    return (f'<svg width="100%" viewBox="0 0 640 {y}" role="img" aria-label="Provisions per law">'
            + "".join(bars) + "</svg>")

def page(template: str, title: str, body: str) -> str:
    return template.replace("{{title}}", html.escape(title)).replace("{{body}}", body)

def main() -> int:
    counts = json.loads((SRC / "data" / "counts.json").read_text(encoding="utf-8"))
    laws = json.loads((SRC / "data" / "laws.json").read_text(encoding="utf-8"))
    defects = json.loads((SRC / "data" / "defects.json").read_text(encoding="utf-8"))
    template = (SRC / "templates" / "page.html").read_text(encoding="utf-8")
    DIST.mkdir(parents=True, exist_ok=True)
    # index
    idx = (SRC / "copy" / "index.md").read_text(encoding="utf-8")
    how = (SRC / "copy" / "how.md").read_text(encoding="utf-8")
    limits = (SRC / "copy" / "limits.md").read_text(encoding="utf-8")
    chart = bar_svg(counts["provisions_per_law"])
    table = ("<div class=\"scrollx\"><table><tr><th>Law</th><th>Provisions (computed)</th></tr>"
             + "".join(f"<tr><td>{html.escape(l)}</td><td>{v}</td></tr>"
                       for l, v in counts["provisions_per_law"].items()) + "</table></div>")
    body = (md_to_html(substitute(idx, counts, "index.md")) + chart + table
            + md_to_html(substitute(how, counts, "how.md"))
            + "<h2>Reader</h2><ul>"
            + "".join(f'<li><a href="reader/{l["law"]}.html">{html.escape(l["label"])}</a> ({len(l["provisions"])} provisions)</li>' for l in laws)
            + "</ul>"
            + md_to_html(substitute(limits, counts, "limits.md")))
    (DIST / "index.html").write_text(page(template, "Home", body), encoding="utf-8")
    # reader pages
    (DIST / "reader").mkdir(exist_ok=True)
    for l in laws:
        rows = []
        for p in l["provisions"]:
            hist = "".join(f'<br>Amended by {html.escape(str(h["amending_law"]))} (day {h["day"]})'
                           for h in p["history"])
            rows.append(f'<details><summary>{html.escape(p["unit"])} — {html.escape(p["heading"])}{hist}</summary>'
                        f'<p>{html.escape(p["snippet"])}…</p></details>')
        (DIST / "reader" / f'{l["law"]}.html').write_text(
            page(template, l["label"], f"<h1>{html.escape(l['label'])}</h1>" + "".join(rows)), encoding="utf-8")
    # defects page
    drows = []
    for d in defects:
        drows.append(f"<details><summary>{html.escape(d['law_id'])}/{html.escape(d['unit_id'] or '')} — {html.escape(d['citing_quote'][:80])}</summary>"
                     f"<p><strong>Finding:</strong> {html.escape(d['target_finding'])}</p>"
                     f"<p><strong>Official dates:</strong> {html.escape(d['official_dates'])}</p>"
                     f"<p><strong>Verified by:</strong> {html.escape(d['verified_by'])} · {html.escape(d['verified_date'])} · basis: {html.escape(d['basis'])} (proved)</p></details>")
    unverified_note = (f'<p class="note">Unverified candidates: {counts["candidates_unverified"]} (unverified — '
                       f'not findings; held in the repository queue). Corpus gaps: {counts["corpus_gaps"]} '
                       f'extractor errors: {counts["extractor_errors"]}.</p>')
    (DIST / "defects.html").write_text(
        page(template, "Defects", "<h1>Confirmed defects</h1>" + "".join(drows) + unverified_note), encoding="utf-8")
    # lint editor shell (engine wired in P10)
    lint_body = ("<h1>Lint a bill</h1><p>Paste bill JSON (clauses: replace / replaceWhole / repeal "
                 "over pilot provisions), then run the linter. It runs entirely in your browser "
                 "against the pilot corpus snapshot; no network after load.</p>"
                 '<textarea id="bill" rows="12" style="width:100%" aria-label="Bill JSON">'
                 '{"clauses":[{"kind":"replaceWhole","law":"eo209","unit":"art-039","replacement":"Art. 39. The action or defense for the declaration of absolute nullity of a marriage shall not prescribe."}]}</textarea>'
                 '<p><button id="run">Lint</button></p><pre id="out" aria-live="polite"></pre>'
                 '<script type="module" src="engine/editor.mjs"></script>')
    (DIST / "lint.html").write_text(page(template, "Lint a bill", lint_body), encoding="utf-8")
    # data + engine copies
    (DIST / "data").mkdir(exist_ok=True)
    for f in ["texts.json", "counts.json", "defects.json", "laws.json"]:
        shutil.copy(SRC / "data" / f, DIST / "data" / f)
    eng = SRC / "engine"
    if eng.exists():
        (DIST / "engine").mkdir(exist_ok=True)
        for f in eng.glob("*.mjs"):
            shutil.copy(f, DIST / "engine" / f.name)
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    urls = ["index.html", "defects.html", "lint.html"] + [f"reader/{l['law']}.html" for l in laws]
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
    print(f"site built: {len(urls)} pages -> {DIST}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
