#!/usr/bin/env python3
"""P6 citation extraction over pilot texts (as-made data/laws, plus
replayed final text where P5 amended a provision — source column says
which). Every row carries byte spans into its source file; --check
re-verifies every span. Resolution is against the pilot provision
graph (as-made keys; P5 applied whole-replaces, no repeals, so key
set is unchanged — recorded). External targets are
`unresolved-in-pilot` (corpus gap), never guessed resolved.

Outputs: data/references.csv, Generated/Refs/<Law>.lean (kernel-proved
unresolved lists for pilot-target refs), data/rules/*.json (mechanical
v1 readings), docs/review/g3-sample.md (seeded 50, reviewed:false).
"""
import csv, json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEED = 20261211
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules", "const1987"]
CONST_INDEX = {}

def const_index(law, unit):
    return CONST_INDEX.get((law, unit), 0)
LAW_IDX = {l: i for i, l in enumerate(LAWS)}

def unit_number(law: str, unit: str) -> int:
    if law == "const1987":
        return CONST_INDEX.get((law, unit), 0)
    if unit.startswith("rule-"):
        m = re.match(r"rule-(\d+)/sec-(\d+)$", unit)
        if m: return int(m.group(1)) * 1000 + int(m.group(2))
        m = re.match(r"rule-(\d+)", unit)
        return int(m.group(1)) * 1000 if m else 0
    m = re.search(r"-(\d+)$", unit)
    return int(m.group(1)) if m else 0

def key_code(law: str, num: int) -> int:
    return LAW_IDX[law] * 1000000 + num

def load_texts():
    """law -> unit -> (text, source_relpath). Replayed text wins where amended."""
    out = {}
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        if law == "const1987":
            for i, s in enumerate(secs):
                CONST_INDEX[(law, s["unit_key"])] = i
        d = {}
        for s in secs:
            p = DATA / "laws" / law / s["file"]
            d[s["unit_key"]] = (p.read_text(encoding="utf-8", errors="replace"), f"data/laws/{law}/{s['file']}")
        rp = DATA / "replay" / law
        if rp.exists():
            for f in rp.glob("*.txt"):
                unit = f.stem
                if unit in d:
                    d[unit] = (f.read_text(encoding="utf-8", errors="replace"), f"data/replay/{law}/{f.name}")
        out[law] = d
    return out

PATTERNS = [
    ("cross-ra", re.compile(r"(Section|Sec\.?|Article|Art\.)\s*(\d+)\s+of\s+(?:Republic\s+Act|RA)\s*No\.?\s*(\d+)", re.I)),
    ("cross-instr", re.compile(r"(Section|Sec\.?|Article|Art\.)\s*(\d+)\s+of\s+(Presidential\s+Decree|PD|Executive\s+Order|EO|Act)\s*No\.?\s*(\d+)", re.I)),
    ("cross-named", re.compile(r"(Section|Sec\.?|Article|Art\.)\s*(\d+)\s+of\s+(?:the\s+)?(Civil Code|Labor Code|Revised Penal Code|Local Government Code|Family Code|Administrative Code|1987 Constitution)", re.I)),
    ("same-law", re.compile(r"(?<!\w)(Section|Sec\.?|Article|Art\.)\s*(\d+)\b(?!\s+of\b)", re.I)),
    ("rules-cite", re.compile(r"\bRule\s+(\d+)(?:\s*(?:,?\s*Section|Sec\.?)\s*(\d+))?", re.I)),
]
NAMED_LAW = {"civil code": "ra386", "labor code": "pd442", "revised penal code": "act3815",
             "local government code": "ra7160", "family code": "eo209", "administrative code": "eo292",
             "1987 constitution": "const1987"}
INSTR_PREFIX = {"presidential decree": "pd", "pd": "pd", "executive order": "eo", "eo": "eo", "act": "act"}

def kind_of(word: str) -> str:
    return "sec" if word.lower().startswith("sec") else "art"

def extract(texts):
    rows = []
    pilot_keys = {}  # law -> {num}
    for law, units in texts.items():
        pilot_keys[law] = {unit_number(law, u) for u in units}
    for law, units in texts.items():
        for unit, (text, src) in sorted(units.items()):
            tb = text.encode("utf-8")
            claimed = []
            for pid, pat in PATTERNS:
                if pid == "rules-cite" and law != "rules":
                    continue
                for m in pat.finditer(text):
                    s, e = len(text[:m.start()].encode("utf-8")), len(text[:m.end()].encode("utf-8"))
                    if s == 0:
                        continue  # provision's own heading, not a citation
                    if pid == "same-law":
                        # provision heading inside lumped files (e.g. eo292 sec-071):
                        # "Section 54. Standard Costs. - ..." / Civil "SECTION 2.—Title"
                        after = text[m.end():m.end() + 180]
                        if re.match(r"\s*\.\s+[A-Z][^.\n]{1,120}\.\s*[-—–]", after):
                            continue
                        if re.match(r"\s*\.?\s*[-—–]\s*[A-Z]", after):
                            continue
                        before = text[max(0, m.start() - 16):m.start()]
                        if re.search(r"\([\dna,\s]+\)\s*$", before) and re.match(r"\s*\.\s+[A-Z]", after):
                            continue  # "(n) ART. 141. ..." / "(167a) Section 7. ..." headings
                    if any(not (e <= cs or s >= ce) for cs, ce in claimed):
                        continue
                    claimed.append((s, e))
                    if pid == "cross-ra":
                        _, num_s, ra = m.group(1), m.group(2), m.group(3)
                        target, tnum, corr, tier = f"ra-{ra}", int(num_s), "", "high"
                        ckey = f"{kind_of(m.group(1))}-{int(num_s)}"
                    elif pid == "cross-instr":
                        pref = INSTR_PREFIX[m.group(3).lower()]
                        target, tnum = f"{pref}-{m.group(4)}", int(m.group(2))
                        corr, tier = f"instrument '{m.group(3)}' normalized to {pref}- id", "high"
                        ckey = f"{kind_of(m.group(1))}-{int(m.group(2))}"
                    elif pid == "cross-named":
                        target = NAMED_LAW[m.group(3).lower()]
                        tnum, corr, tier = int(m.group(2)), "", "high"
                        ckey = f"{kind_of(m.group(1))}-{int(m.group(2))}"
                        if target == "const1987":
                            u = f"art-{int(m.group(2)):02d}"
                            tnum = CONST_INDEX.get(("const1987", u), -1)
                            ckey = u; corr = "Article cite resolved to article unit index"
                    elif pid == "same-law":
                        target, tnum, corr, tier = law, int(m.group(2)), "", "medium"
                        ckey = f"{kind_of(m.group(1))}-{int(m.group(2))}"
                        if law == "const1987":
                            want_sec = int(m.group(2))
                            prefix = unit.split("-sec-")[0] if "-sec-" in unit else unit
                            # "Section 26, Article VI" / "Article VI, Section 26" cross-article cites
                            win = text[max(0, m.start()-40):m.end()+40]
                            ROMAN = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,
                                     "XI":11,"XII":12,"XIII":13,"XIV":14,"XV":15,"XVI":16,"XVII":17,"XVIII":18}
                            hit = None
                            mm = re.search(r"Section\s*(\d+)\s*,?\s*Article\s+([IVX]+)\b", win) or \
                                 re.search(r"Article\s+([IVX]+)\b[^.]{0,20}?Section\s*(\d+)", win)
                            if mm:
                                if mm.lastindex == 2 and mm.group(1).isdigit():
                                    an, sn = ROMAN.get(mm.group(2)), int(mm.group(1))
                                elif mm.lastindex == 2:
                                    an, sn = ROMAN.get(mm.group(1)), int(mm.group(2))
                                else:
                                    an, sn = None, None
                                if an:
                                    cand = f"art-{an:02d}-sec-{sn:02d}"
                                    if cand in texts[law]:
                                        hit = cand
                            if not hit:
                                for cand in texts[law]:
                                    cm = re.match(r"(art-\d+[a-z]?)-sec-(\d+)$", cand)
                                    if cm and cand.startswith(prefix + "-sec-") and int(cm.group(2)) == want_sec:
                                        hit = cand; break
                            if hit:
                                tnum = CONST_INDEX[("const1987", hit)]
                                ckey = hit; corr = "bare Section in Constitution read as same-article section"
                            else:
                                tnum = -1; ckey = f"{prefix}-sec-{want_sec:02d}"
                        elif law == "rules":
                            rm = re.match(r"rule-(\d+)/", unit)
                            rnum = int(rm.group(1)) if rm else 0
                            tnum = rnum * 1000 + int(m.group(2))
                            ckey = f"rule-{rnum:03d}/sec-{int(m.group(2)):03d}"
                            corr = "bare Section in Rules read as same-rule section"
                    else:  # rules-cite
                        target = "rules"
                        if m.group(2):
                            tnum = int(m.group(1)) * 1000 + int(m.group(2))
                            corr, tier = "", "medium"
                            ckey = f"rule-{m.group(1)}/sec-{m.group(2)}"
                        else:
                            tnum = int(m.group(1)) * 1000 + 1
                            corr, tier = "bare Rule cite resolved to that rule's Sec. 1 (whole-rule cite)", "medium"
                            ckey = f"rule-{m.group(1)}/sec-001"
                    frac = ""
                    fm = re.match(r"\s*\((\d+|[a-z])\)", text[m.end():m.end() + 8])
                    if fm: frac = fm.group(1)
                    # resolution (pilot-internal)
                    if target in pilot_keys:
                        if tnum in pilot_keys[target]:
                            res, resn = "resolved", ""
                            # fraccion check (mechanical)
                            if frac:
                                tgt_text = next((t for u, (t, _) in texts[target].items()
                                                  if unit_number(target, u) == tnum), "")
                                if f"({frac})" not in tgt_text:
                                    res, resn = "resolved-missing-fraccion", f"fraccion ({frac}) not found in target text"
                        else:
                            res, resn = "unresolved", "target number not in pilot corpus for that law"
                    else:
                        res, resn = "unresolved-in-pilot", "target law outside pilot corpus (corpus gap, not a defect claim)"
                    rows.append({
                        "source": src, "law_id": law, "unit_id": unit,
                        "target_law_id": target, "extracted_target": m.group(0),
                        "correction": corr, "cited_key": ckey, "cited_fracciones": frac,
                        "span_start": s, "span_end": e, "matched_text": m.group(0),
                        "confidence_tier": tier, "pattern_id": pid,
                        "resolution": res, "resolution_note": resn,
                        "_target_num": tnum, "_src_num": unit_number(law, unit)})
    rows.sort(key=lambda r: (r["law_id"], r["unit_id"], r["span_start"]))
    return rows, pilot_keys

def emit_refs_lean(rows, pilot_keys):
    outdir = ROOT / "Generated" / "Refs"; outdir.mkdir(parents=True, exist_ok=True)
    all_keys = sorted(key_code(l, n) for l, nums in pilot_keys.items() for n in nums)
    modname = {"ra386": "Ra386", "pd442": "Pd442", "act3815": "Act3815", "ra7160": "Ra7160",
               "eo292": "Eo292", "eo209": "Eo209", "rules": "Rules", "const1987": "Const1987"}
    for law in LAWS:
        pilot_refs = [(r["_src_num"], key_code(r["target_law_id"], r["_target_num"]))
                      for r in rows if r["law_id"] == law and r["target_law_id"] in pilot_keys]
        exp_unres = [(s, t) for (s, t) in pilot_refs if t not in set(all_keys)]
        src_codes = [(LAW_IDX[law] * 1000000 + s, t) for (s, t) in pilot_refs]
        exp_codes = [(LAW_IDX[law] * 1000000 + s, t) for (s, t) in exp_unres]
        text = ("-- GENERATED by tools/extract_refs.py from data/references.csv — do not hand-edit.\n"
                "import LeanSaligangBatas.Kernel.Scan\n"
                "set_option maxRecDepth 100000\nset_option maxHeartbeats 1600000\n\n"
                f"namespace SuriBatas.Generated.Refs.{modname[law]}\n\n"
                f"def pilotKeys : List Nat := {all_keys}\n"
                f"def refs : List (Nat × Nat) := {src_codes}\n"
                f"theorem unresolved_eq : SuriBatas.Kernel.Scan.unresolvedRefs pilotKeys refs = {exp_codes} := by decide\n\n"
                f"end SuriBatas.Generated.Refs.{modname[law]}\n")
        (outdir / f"{modname[law]}.lean").write_text(text, encoding="utf-8", newline="\n")

def mechanical_rules(texts):
    kinds = [("duty", re.compile(r"\bshall\b[^.]{0,120}", re.I)),
             ("permission", re.compile(r"\bmay\b[^.]{0,120}", re.I)),
             ("penalty", re.compile(r"(penalty|punished|imprisonment|罚款|fine of)[^.]{0,120}", re.I)),
             ("definition", re.compile(r"\"([^\"]{2,60})\"\s+(means|refers to|shall mean)[^.]{0,140}", re.I))]
    records, unread = [], []
    for law, units in texts.items():
        for unit, (text, src) in sorted(units.items()):
            tb = text.encode("utf-8")
            found = False
            for kind, pat in kinds:
                m = pat.search(text)
                if not m: continue
                found = True
                s, e = len(text[:m.start()].encode("utf-8")), len(text[:m.end()].encode("utf-8"))
                records.append({"law": law, "unit": unit, "source": src, "kind": kind,
                                "span_start": s, "span_end": e, "quote": m.group(0)[:200],
                                "basis": "mechanical", "read_by": "tools/extract_refs.py mechanical v1",
                                "reviewed": False})
            if not found:
                unread.append({"law": law, "unit": unit,
                               "reason": "no shall/may/penalty/definition mechanical pattern matched (v1)"})
    return records, unread

def main() -> int:
    texts = load_texts()
    rows, pilot_keys = extract(texts)
    fields = ["source", "law_id", "unit_id", "target_law_id", "extracted_target", "correction",
              "cited_key", "cited_fracciones", "span_start", "span_end", "matched_text",
              "confidence_tier", "pattern_id", "resolution", "resolution_note"]
    if "--check" in sys.argv:
        bad = 0
        with open(DATA / "references.csv", encoding="utf-8") as f:
            cur = list(csv.DictReader(f))
        if len(cur) != len(rows):
            print(f"--check FAILED: row count {len(cur)} != regenerated {len(rows)}"); bad += 1
        for r in cur:
            src = ROOT / r["source"]
            tb = src.read_bytes()
            got = tb[int(r["span_start"]):int(r["span_end"])].decode("utf-8", errors="replace")
            if got != r["matched_text"]:
                print(f"--check FAILED span {r['source']} {r['span_start']}-{r['span_end']}"); bad += 1
                if bad > 5: break
        print(f"--check {'OK' if not bad else 'FAILED'}: {len(rows)} rows, spans re-verified")
        return 1 if bad else 0
    with open(DATA / "references.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})
    emit_refs_lean(rows, pilot_keys)
    records, unread = mechanical_rules(texts)
    (DATA / "rules").mkdir(exist_ok=True)
    for law in LAWS:
        recs = [r for r in records if r["law"] == law]
        (DATA / "rules" / f"{law}.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA / "rules" / "_unread.json").write_text(json.dumps(unread, indent=1) + "\n", encoding="utf-8")
    # G3 sample: seeded 50 across refs(unresolved pilot) + rules
    rng = random.Random(SEED)
    pool = ([{"type": "reference", "law": r["law_id"], "unit": r["unit_id"], "key": r["cited_key"],
              "target": r["target_law_id"], "matched": r["matched_text"], "resolution": r["resolution"]}
             for r in rows if r["resolution"] in ("unresolved", "resolved-missing-fraccion")]
            + [{"type": "rule", "law": r["law"], "unit": r["unit"], "kind": r["kind"], "quote": r["quote"]}
               for r in records])
    sample = rng.sample(pool, min(50, len(pool)))
    lines = ["# G3 sample — readings to be human-sampled (PROVISIONAL)", "",
             f"Seeded sample (seed={SEED}), generated by tools/extract_refs.py on 2026-12-11.",
             "reviewed: false for every record. Error rate: UNKNOWN (no human has read these yet).",
             "G3 is NOT passed. A human reads each quoted provision and records agree/disagree.", ""]
    for i, s in enumerate(sample, 1):
        lines.append(f"{i}. reviewed: false — {json.dumps(s, ensure_ascii=False)[:300]}")
    (ROOT / "docs" / "review" / "g3-sample.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"references: {len(rows)}  {Counter(r['resolution'] for r in rows)}")
    print(f"rules mechanical records: {len(records)}, unread: {len(unread)}")
    print(f"G3 sample: {len(sample)} (seed={SEED}), error rate unknown")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
