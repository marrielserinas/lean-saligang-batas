#!/usr/bin/env python3
"""Wave-4 typed pairs: verb-phrase grouping (actor overlap >=1 content word),
unconditional only. Flags (a) duty vs prohibition same verb, (b) same verb
with differing day/percent/amount figures across provisions of one law.
Generic verbs excluded. Output data/defects/contradiction-candidates-2.json."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GENERIC = {"apply", "be liable", "constitute", "have", "be", "include", "includes", "means", "be punished", "be deemed"}

def main():
    rules = []
    for law in ["ra386","pd442","act3815","ra7160","eo292","eo209","rules"]:
        rules += json.loads((DATA / f"rules-typed/{law}.json").read_text(encoding="utf-8"))
    cands = []
    by_verb = defaultdict(list)
    for r in rules:
        if r["conditional"] or not r["verb"]: continue
        v = r["verb"].lower()
        if v in GENERIC or len(v.split()) < 2: continue
        by_verb[(r["law"], v)].append(r)
    def nums(q):
        return set(re.findall(r"(\d[\d,]*)\s*(?:days|percent|%|pesos)", q.lower()))
    for (law, verb), rs in sorted(by_verb.items()):
        units = {r["unit"] for r in rs}
        if len(units) < 2: continue
        kinds = set(k for r in rs for k in r["kinds"])
        actors = [set((r["actor"] or "").split()) for r in rs]
        overlap = any(a & b for i, a in enumerate(actors) for b in actors[i+1:] if a and b)
        if "duty" in kinds and "prohibition" in kinds and overlap:
            cands.append({"kind": "typed2-duty-vs-prohibition", "law": law, "verb": verb,
                          "rules": [{"unit": r["unit"], "kinds": r["kinds"], "actor": r["actor"], "quote": r["quote"]} for r in rs[:4]]})
            continue
        vals = set()
        for r in rs: vals |= nums(r["quote"])
        if vals and ("duty" in kinds or "permission" in kinds):
            per_unit = {}
            for r in rs:
                per_unit.setdefault(r["unit"], set()).update(nums(r["quote"]))
            unit_vals = [v for v in per_unit.values() if v]
            if len(unit_vals) > 1 and any(unit_vals[i] != unit_vals[0] for i in range(1, len(unit_vals))):
                cands.append({"kind": "typed2-same-verb-two-figures", "law": law, "verb": verb,
                              "values": sorted(vals),
                              "rules": [{"unit": r["unit"], "kinds": r["kinds"], "actor": r["actor"], "quote": r["quote"]} for r in rs[:4]]})
    (DATA / "defects" / "contradiction-candidates-2.json").write_text(
        json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in cands)); print("total", len(cands))
    for c in cands[:15]:
        print("-", c["kind"], c["law"], "|", c["verb"], "|", [(r["unit"], r["kinds"]) for r in c["rules"]])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
