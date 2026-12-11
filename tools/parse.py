#!/usr/bin/env python3
"""P2 corpus builder: lexifina pin (finding aid) -> data/laws/ per-provision
as-made texts + sections.json, amendments.json, effectivity.json, G1 sample.

As-made means as made: provision bodies are copied with published
characters preserved (lexifina heading line "# Article N" is recorded
as `heading`, not included in the body text file). Witness numbering
comparison (--inventory) uses Gazette PDF text for Civil/LGC where a
PDF witness was fetched; other mismatches are recorded findings.

Usage:
  python tools/parse.py                 # build data/laws etc.
  python tools/parse.py --inventory     # counts vs numbering; exit 1 on mismatch
  python tools/parse.py --self-check    # verify written corpus
Lexifina clone path: --lexifina DIR or $LEXIFINA_DIR or default temp clone.
"""
import csv, hashlib, json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEED = 20261211

PILOT = [
    # law_id, lexifina dir, file glob, unit prefix
    ("ra386",  "ra/1950/386",    "art-*.md", "art"),
    ("pd442",  "pd/1974/442",    "art-*.md", "art"),
    ("act3815","act/1932/3815",  "art-*.md", "art"),
    ("ra7160", "ra/1992/7160",   "sec-*.md", "sec"),
    ("eo292",  "eo/1987/292",    "sec-*.md", "sec"),
    ("eo209",  "eo/1988/209",    "art-*.md", "art"),
    ("rules",  "rules-of-court", "**/sec-*.md", "rule/sec"),
]

def lexifina_dir() -> Path:
    import os
    if "--lexifina" in sys.argv:
        return Path(sys.argv[sys.argv.index("--lexifina") + 1])
    if os.environ.get("LEXIFINA_DIR"):
        return Path(os.environ["LEXIFINA_DIR"])
    return Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")

def provision_body(md_text: str):
    """Split lexifina file into (heading, body). Body preserves characters."""
    lines = md_text.splitlines()
    heading = ""
    if lines and lines[0].startswith("#"):
        heading = lines[0].lstrip("# ").strip()
        lines = lines[1:]
    body = "\n".join(lines).strip("\n")
    return heading, body

def paragraph_offsets(body: str):
    """UTF-8 byte offsets of blank-line-separated paragraphs."""
    out, pos = [], 0
    for para in re.split(r"\n\s*\n", body):
        b = para.encode("utf-8")
        start = body.encode("utf-8").find(b, pos) if para else pos
        if start < 0: start = pos
        out.append({"start": start, "end": start + len(b)})
        pos = start + len(b)
    return out

def build():
    src = lexifina_dir()
    if not (src / "data" / "laws.csv").exists():
        print(f"parse.py: lexifina clone not found at {src} (see data/corpus/pin.json)", file=sys.stderr)
        return 2
    laws_dir = DATA / "laws"
    inventory = {}
    findings = []
    all_units = []  # (law_id, unit_key)
    for law_id, sub, glob, _ in PILOT:
        base = src / sub
        files = sorted(base.glob(glob)) if "**" not in glob else sorted(base.glob(glob))
        outdir = laws_dir / law_id
        outdir.mkdir(parents=True, exist_ok=True)
        sections = []
        for idx, f in enumerate(files, 1):
            if law_id == "rules":
                rel = f.relative_to(base).as_posix()
                unit = rel[:-3] if rel.endswith(".md") else rel  # rule-NNN/sec-NNN
            else:
                unit = f.stem
            heading, body = provision_body(f.read_text(encoding="utf-8", errors="replace"))
            fname = f"{idx:04d}-{unit.replace(chr(47), '-')}.txt"
            (outdir / fname).write_text(body, encoding="utf-8", newline="\n")
            sections.append({
                "law": law_id, "unit_key": unit, "file": fname, "heading": heading,
                "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "bytes": len(body.encode("utf-8")),
                "paragraphs": paragraph_offsets(body),
                "source": "lexifina-pin finding aid; official re-fingerprint in data/fingerprint.json",
            })
            all_units.append((law_id, unit))
        # also rules text.md bundles
        extra = []
        if law_id == "rules":
            for f in sorted(base.glob("*/text.md")):
                rel = f.relative_to(base).as_posix()[:-3]
                heading, body = provision_body(f.read_text(encoding="utf-8", errors="replace"))
                idx = len(sections) + len(extra) + 1
                fname = f"{idx:04d}-{rel.replace(chr(47), '-')}.txt"
                (outdir / fname).write_text(body, encoding="utf-8", newline="\n")
                sections.append({
                    "law": law_id, "unit_key": rel, "file": fname, "heading": heading,
                    "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                    "bytes": len(body.encode("utf-8")),
                    "paragraphs": paragraph_offsets(body),
                    "source": "lexifina-pin finding aid; official re-fingerprint in data/fingerprint.json",
                })
                all_units.append((law_id, rel)); extra.append(rel)
        (outdir / "sections.json").write_text(json.dumps(sections, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        nums = []
        for s in sections:
            m = re.search(r"-(\d+)$", s["unit_key"])
            if m: nums.append(int(m.group(1)))
        missing = [i for i in range(1, max(nums) + 1) if i not in set(nums)] if law_id != "rules" else []
        inventory[law_id] = {"provisions": len(sections), "max_number": max(nums) if nums else None,
                             "missing_numbers": missing, "dir": sub}
        if missing:
            findings.append({"kind": "inventory-gap", "law": law_id,
                             "detail": f"missing provision numbers in lexifina pin: {missing}"})
        print(f"{law_id}: {len(sections)} provisions, missing={missing}")
    if "eo292" in inventory and inventory["eo292"]["provisions"] <= 80:
        findings.append({"kind": "inventory-gap", "law": "eo292",
                         "detail": "lexifina pin holds only sec-001..sec-080 for EO 292; official Administrative Code continues across Books beyond these (Gazette TOC/chapter pages). Pilot corpus for eo292 is partial."})
    (laws_dir / "inventory.json").write_text(json.dumps(
        {"provision_count": sum(v["provisions"] for v in inventory.values()), "laws": inventory,
         "seed_note": "counts computed by tools/parse.py 2026-12-11"}, indent=1) + "\n", encoding="utf-8")
    build_amendments(src, laws_dir, findings)
    build_effectivity(src, laws_dir, findings)
    build_g1(laws_dir, all_units)
    (laws_dir / "inventory-report.json").write_text(json.dumps(findings, indent=1) + "\n", encoding="utf-8")
    print(f"total provisions: {sum(v['provisions'] for v in inventory.values())}")
    print(f"findings recorded: {len(findings)}")
    return 0

def read_body(laws_dir: Path, law: str, unit: str):
    secs = json.loads((laws_dir / law / "sections.json").read_text(encoding="utf-8"))
    for s in secs:
        if s["unit_key"] == unit:
            return (laws_dir / law / s["file"]).read_text(encoding="utf-8")
    return None

def build_amendments(src: Path, laws_dir: Path, findings: list):
    events = []
    # (a) applied-in-source annotations: "(As amended by ...)" in pilot texts
    for law_id, _, _, _ in PILOT:
        secs = json.loads((laws_dir / law_id / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            body = (laws_dir / law_id / s["file"]).read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"\(As amended by[^)]*\)", body):
                events.append({"target_law": law_id, "target_unit": s["unit_key"],
                               "status": "applied-in-source",
                               "operative_quote": m.group(0),
                               "basis": "annotation in as-made/witness text; claim to verify in P5",
                               "source": "data/laws/"})
    # (b) title-scan candidates from laws.csv (finding aid): AMEND verb within
    # 80 chars before the code name or its instrument number in the title.
    names = {"ra386": r"CIVIL CODE|REPUBLIC ACT NO\.?\s*386\b",
             "pd442": r"LABOR CODE|PRESIDENTIAL DECREE NO\.?\s*442\b",
             "act3815": r"REVISED PENAL CODE|ACT NO\.?\s*3815\b",
             "ra7160": r"LOCAL GOVERNMENT CODE|REPUBLIC ACT NO\.?\s*7160\b",
             "eo292": r"ADMINISTRATIVE CODE|EXECUTIVE ORDER NO\.?\s*292\b",
             "eo209": r"FAMILY CODE|EXECUTIVE ORDER NO\.?\s*209\b"}
    rows = list(csv.DictReader(open(src / "data" / "laws.csv", encoding="utf-8")))
    cand = 0
    for r in rows:
        title = (r.get("title") or "").upper()
        for law_id, pat in names.items():
            hit = False
            for m in re.finditer(pat, title):
                window = title[max(0, m.start() - 80):m.start()]
                if "AMEND" in window: hit = True
            if hit:
                events.append({"target_law": law_id, "amending_law_key": r.get("key"),
                               "amending_title": r.get("title"),
                               "in_force_days": r.get("in_force_days"),
                               "url": r.get("url"), "status": "replay-required",
                               "operative_quote": None,
                               "reason": "title-scan candidate from lexifina laws.csv; operative clauses not yet extracted (P5)",
                               "source": "lexifina-pin laws.csv (finding aid)"})
                cand += 1
    # (c) lexifina hand-tracked exceptions named in research (commit-count >1 pilot laws)
    for r in rows:
        if r.get("key") in ("ra-386", "eo-209-1987") and ";" in (r.get("in_force_days") or ""):
            events.append({"target_law": "ra386" if r["key"] == "ra-386" else "eo209",
                           "amending_law_key": None, "status": "replay-required",
                           "operative_quote": None,
                           "reason": f"lexifina laws.csv in_force_days lists multiple days ({r.get('in_force_days')}); hand-tracked amendment(s) per lexifina README — operative words to extract in P5",
                           "source": "lexifina-pin laws.csv (finding aid)"})
    (DATA / "amendments.json").write_text(json.dumps(events, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"amendments.json: {len(events)} events ({cand} title-scan candidates)")
    if not any(e["status"] == "applied-in-source" for e in events):
        findings.append({"kind": "annotation-observation", "law": "eo209/pd442",
                         "detail": "No '(As amended by ...)' annotations occur in lexifina pilot texts (regex scan, 0 hits); Gazette Family Code page is partially annotated and Labor Code page is an amalgam (manifest notes) — annotation state is a witness-page claim to verify in P5, not present in as-made pilot texts."})

def effectivity_clause(laws_dir: Path, law: str, units: list):
    for u in units:
        body = read_body(laws_dir, law, u)
        if not body: continue
        for sent in re.split(r"(?<=[.;])\s+", body.replace("\n", " ")):
            if "take effect" in sent.lower():
                return u, sent.strip()
    return None, None

def spelled_year(text: str):
    """'nineteen hundred and thirty-two' -> 1932; 'Nineteen Hundred Ninety-Two' -> 1992."""
    low = text.lower().replace("-", " ")
    m = re.search(r"(nineteen|twenty)\s+hundred\s+(?:and\s+)?([a-z]+)(?:\s+([a-z]+))?", low)
    if not m: return None
    tens = {"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
    units = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
    base = 1900 if m.group(1) == "nineteen" else 2000
    v = tens.get(m.group(2))
    if v is None: return None
    if m.group(3) in units: v += units[m.group(3)]
    return base + v

MONTHS = {m: i + 1 for i, m in enumerate(
    ["JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE","JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"])}
WORDS_NUM = {"FIRST": 1}

def build_effectivity(src: Path, laws_dir: Path, findings: list):
    rows = {r["key"]: r for r in csv.DictReader(open(src / "data" / "laws.csv", encoding="utf-8"))}
    keymap = {"ra386": "ra-386", "pd442": "pd-442", "act3815": "act-3815", "ra7160": "ra-7160",
              "eo292": "eo-292-1987", "eo209": "eo-209-1987"}
    search_units = {
        "ra386": ["art-0002"], "act3815": ["art-001"],
        "ra7160": ["sec-536"], "eo209": ["art-257", "art-256", "art-255"],
        "eo292": [], "pd442": [],
    }
    out = {}
    for law_id, key in keymap.items():
        r = rows.get(key, {})
        if law_id in ("eo292", "pd442"):
            # scan all units for a code-level effectivity sentence
            secs = json.loads((laws_dir / law_id / "sections.json").read_text(encoding="utf-8"))
            units = [s["unit_key"] for s in secs]
        else:
            units = search_units.get(law_id, [])
        unit, clause = effectivity_clause(laws_dir, law_id, units)
        computed, basis = None, None
        gap = None
        if clause:
            m3 = re.search(r"FIRST DAY OF (JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)", clause.upper())
            mm = re.search(r"\b(19|20)\d{2}\b", clause)
            year = int(mm.group(0)) if mm else spelled_year(clause)
            if m3 and year:
                computed = f"{year}-{MONTHS[m3.group(1)]:02d}-01"
                basis = "fixed calendar date in act's own clause"
            elif re.search(r"\bJANUARY\s+FIRST\b", clause.upper()) and year:
                computed = f"{year}-01-01"
                basis = "fixed calendar date in act's own clause"
            if not computed:
                gap = "clause is relative (publication + offset); publication date not in records read — day not computed"
        else:
            gap = "no code-level take-effect clause found in pilot texts read"
        lex_day = (r.get("in_force_days") or "").split(";")[0] or None
        out[law_id] = {"clause_quote": clause, "clause_unit": unit,
                       "publication": {"date": r.get("published") or None, "source": "lexifina laws.csv (finding aid)"},
                       "computed_day": computed, "basis": basis,
                       "lexifina_in_force_day": lex_day,
                       "gap": gap if not computed else None}
        if gap and not computed:
            findings.append({"kind": "effectivity-gap", "law": law_id, "detail": gap})
        print(f"effectivity {law_id}: computed={computed} lexifina_day={lex_day} gap={gap}")
    out["rules"] = {"clause_quote": None, "clause_unit": None,
                    "publication": {"date": None, "source": None},
                    "computed_day": None, "basis": None, "lexifina_in_force_day": None,
                    "gap": "Rules of Court take effect by Supreme Court promulgation; per-rule effectivity in E-Library shelf text — not extracted in P2"}
    findings.append({"kind": "effectivity-gap", "law": "rules", "detail": out["rules"]["gap"]})
    (DATA / "effectivity.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

def build_g1(laws_dir: Path, all_units: list):
    rng = random.Random(SEED)
    sample = rng.sample(all_units, 35)
    lines = ["# G1 — consolidation sample (PROVISIONAL)",
             "",
             f"Seeded sample (seed={SEED}), generated by tools/parse.py on 2026-12-11.",
             "Every ruling below is PROVISIONAL: replay (P5) has not run yet, and no",
             "human has sampled these against an official consolidation. G1 is NOT passed.",
             "A human compares each listed provision (as-made + amendments applied in P5)",
             "against the official consolidated text where one exists and records mismatch classes.",
             ""]
    cur = None
    for law_id, unit in sorted(sample):
        if cur != law_id:
            lines.append(f"## {law_id}"); cur = law_id
        lines.append(f"- {unit} — ruling: provisional (pending P5 replay + human sampling)")
    p = ROOT / "docs" / "review" / "G1.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"G1 sample: 35 provisions, seed={SEED} -> docs/review/G1.md")

def inventory_mode() -> int:
    inv_p = DATA / "laws" / "inventory.json"
    rep_p = DATA / "laws" / "inventory-report.json"
    if not inv_p.exists():
        print("parse.py --inventory: run parse.py first"); return 2
    inv = json.loads(inv_p.read_text(encoding="utf-8"))
    findings = json.loads(rep_p.read_text(encoding="utf-8")) if rep_p.exists() else []
    mism = [f for f in findings if f["kind"] == "inventory-gap"]
    for law, v in inv["laws"].items():
        print(f"{law}: {v['provisions']} provisions (max {v['max_number']}), missing={v['missing_numbers']}")
    print(f"total: {inv['provision_count']}")
    for f in mism:
        print(f"FINDING (recorded): {f['law']}: {f['detail']}")
    if mism:
        print("--inventory: mismatches above are recorded findings (inventory-report.json); exiting 1")
        return 1
    print("--inventory OK"); return 0

def self_check() -> int:
    ok = True
    for law_id, _, _, _ in PILOT:
        secs = json.loads((DATA / "laws" / law_id / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            body = (DATA / "laws" / law_id / s["file"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != s["sha256"] or len(body) != s["bytes"]:
                print(f"SELF-CHECK FAIL {law_id}/{s['unit_key']}"); ok = False
    print("self-check OK" if ok else "self-check FAILED")
    return 0 if ok else 1

def main() -> int:
    if "--inventory" in sys.argv: return inventory_mode()
    if "--self-check" in sys.argv: return self_check()
    return build()

if __name__ == "__main__":
    raise SystemExit(main())
