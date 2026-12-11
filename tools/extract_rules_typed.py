#!/usr/bin/env python3
"""Typed rule extraction v2 (P13, CoyStan/lexifina shape): sentence-level
typed rules over pilot provisions (replayed texts where amended):
duty (shall), prohibition (shall not), permission (may), definition
(means/refers to), penalty (punished/penalty/imprisonment/fine).
Each rule: actor heuristic (words before modal), verb phrase (words after
modal), quoted sentence + byte span. Basis: mechanical (v2 extraction);
semantic confirmation happens only through agent reading + conveyor.
Outputs: data/rules-typed/<law>.json, data/rules-typed/summary.json,
data/defects/contradiction-candidates.json (cross-provision pairs).
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]
COND = re.compile(r"\b(if|except|provided|unless|when|whenever|in case)\b", re.I)

def load(law):
    secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
    out = {}
    for s in secs:
        p = DATA / "laws" / law / s["file"]
        out[s["unit_key"]] = p.read_text(encoding="utf-8", errors="replace")
    rp = DATA / "replay" / law
    if rp.exists():
        for f in rp.glob("*.txt"):
            if f.stem in out:
                out[f.stem] = f.read_text(encoding="utf-8", errors="replace")
    return out

def sentences(text):
    flat = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.;])\s+", flat)
    return [p.strip() for p in parts if len(p.strip()) > 12]

def classify(sent):
    low = sent.lower()
    kinds = []
    if re.search(r'"[^"]{2,60}"\s+(means|refers to|shall mean)', sent, re.I): kinds.append("definition")
    if re.search(r"\bpunished\b|\bpenalty\b|\bimprisonment\b|\bfine\b", low): kinds.append("penalty")
    m = re.search(r"\bshall\s+(not\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,3})", low)
    if m:
        kinds.append("prohibition" if m.group(1) else "duty")
    elif re.search(r"\bmay\s+[a-z]", low):
        kinds.append("permission")
    return kinds

def actor_verb(sent):
    low = sent.lower()
    m = re.search(r"\b(.{0,60}?)\s+shall\s+(?:not\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,2})", low)
    if not m and re.search(r"\bmay\s+", low):
        m = re.search(r"\b(.{0,60}?)\s+may\s+([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,2})", low)
    if not m: return None, None
    actor_words = re.findall(r"[a-z][a-z\-]{2,}", m.group(1))
    actor = " ".join(actor_words[-3:]) if actor_words else ""
    # strip leading verbs/fillers from actor tail for matching stability
    actor = re.sub(r"^(the|a|an|and|or|to|it|he|she|they)\s+", "", actor)
    return actor, m.group(2)

def main():
    outdir = DATA / "rules-typed"; outdir.mkdir(parents=True, exist_ok=True)
    all_rules = []
    summary = {}
    for law in LAWS:
        units = load(law)
        rules = []
        for unit, text in sorted(units.items()):
            for sent in sentences(text):
                kinds = classify(sent)
                if not kinds: continue
                actor, verb = actor_verb(sent)
                rules.append({"law": law, "unit": unit, "kinds": kinds, "actor": actor,
                              "verb": verb, "conditional": bool(COND.search(sent)),
                              "quote": sent[:320]})
        (outdir / f"{law}.json").write_text(json.dumps(rules, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        summary[law] = len(rules)
        all_rules += rules
        print(law, len(rules), flush=True)
    # cross-provision contradiction candidates (unconditional only)
    cands = []
    from collections import defaultdict
    by_key = defaultdict(list)
    for r in all_rules:
        if r["conditional"] or not r["actor"] or not r["verb"]: continue
        by_key[(r["law"], r["actor"], r["verb"])].append(r)
    for (law, actor, verb), rs in sorted(by_key.items()):
        if len(rs) < 2: continue
        kinds_present = set()
        for r in rs: kinds_present.update(r["kinds"])
        units = {r["unit"] for r in rs}
        if len(units) < 2: continue
        # duty vs prohibition
        if "duty" in kinds_present and "prohibition" in kinds_present:
            cands.append({"kind": "typed-duty-vs-prohibition", "law": law, "actor": actor, "verb": verb,
                          "rules": [{"unit": r["unit"], "kinds": r["kinds"], "quote": r["quote"]} for r in rs[:4]]})
        # permission vs prohibition
        elif "permission" in kinds_present and "prohibition" in kinds_present:
            cands.append({"kind": "typed-permission-vs-prohibition", "law": law, "actor": actor, "verb": verb,
                          "rules": [{"unit": r["unit"], "kinds": r["kinds"], "quote": r["quote"]} for r in rs[:4]]})
        # same-kind numeric divergence: same actor+verb, differing day/percent amounts
        elif ("duty" in kinds_present or "permission" in kinds_present):
            def nums(q):
                return set(re.findall(r"(\d+)\s*(?:days|percent|%)", q.lower()))
            vals = set()
            for r in rs: vals |= nums(r["quote"])
            if len(vals) > 1:
                cands.append({"kind": "typed-same-duty-two-figures", "law": law, "actor": actor, "verb": verb,
                              "values": sorted(vals),
                              "rules": [{"unit": r["unit"], "kinds": r["kinds"], "quote": r["quote"]} for r in rs[:4]]})
    (DATA / "defects" / "contradiction-candidates.json").write_text(
        json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    summ = {"per_law_rules": summary, "total_rules": len(all_rules),
            "kinds": dict(Counter(k for r in all_rules for k in r["kinds"])),
            "contradiction_candidates": len(cands),
            "candidate_kinds": dict(Counter(c["kind"] for c in cands))}
    (outdir / "summary.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, indent=1))
    for c in cands[:20]:
        print("-", c["kind"], c["law"], c["actor"], "|", c["verb"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
