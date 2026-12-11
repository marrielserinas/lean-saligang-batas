#!/usr/bin/env python3
"""Export site/src/data/*.json from data/ + faults/ (P9).
Every number on the site comes from here; no hand-typed numbers in copy.
Also writes site/src/data/texts.json (pilot provision texts, replayed
where P5 amended) for the reader and the P10 browser engine.
"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "site" / "src" / "data"

LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules", "const1987"]
LAW_LABEL = {"ra386": "Civil Code (RA 386)", "pd442": "Labor Code (PD 442)",
             "act3815": "Revised Penal Code (Act 3815)", "ra7160": "Local Government Code (RA 7160)",
             "eo292": "Administrative Code (EO 292, partial pin)", "eo209": "Family Code (EO 209)",
             "rules": "Rules of Court", "const1987": "1987 Constitution"}

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    inv = json.loads((DATA / "laws" / "inventory.json").read_text(encoding="utf-8"))
    refs = list(csv.DictReader(open(DATA / "references.csv", encoding="utf-8")))
    faults = list(csv.DictReader(open(ROOT / "faults" / "confirmed_defects.csv", encoding="utf-8")))
    cand = json.loads((DATA / "defects" / "summary.json").read_text(encoding="utf-8"))
    surv = json.loads((DATA / "survivors.json").read_text(encoding="utf-8"))
    prec = json.loads((DATA / "defects" / "precision.json").read_text(encoding="utf-8"))
    replay = json.loads((DATA / "replay.json").read_text(encoding="utf-8"))
    sec_counts = {}
    for l in LAWS:
        sp = DATA / "laws" / l / "sections.json"
        sec_counts[l] = len(json.loads(sp.read_text(encoding="utf-8"))) if sp.exists() else 0
    counts = {
        "provisions_total": sum(sec_counts.values()),
        "laws_total": len(LAWS),
        "references_total": len(refs),
        "references_resolved": sum(1 for r in refs if r["resolution"] == "resolved"),
        "references_unresolved": sum(1 for r in refs if r["resolution"] == "unresolved"),
        "defects_confirmed": len(faults),
        "candidates_unverified": cand["by_status"].get("unverified", 0),
        "corpus_gaps": cand["by_status"].get("corpus_gap", 0),
        "extractor_errors": cand["by_status"].get("extractor_error", 0),
        "mutation_score": surv["score"],
        "precision": f"{prec['true_citations']}/{prec['sample_n']}",
        "amendments_applied": replay["applied"],
        "amendments_candidates": replay["candidates"],
        "provisions_per_law": sec_counts,
    }
    (OUT / "counts.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")
    (OUT / "defects.json").write_text(json.dumps(faults, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    laws = []
    texts = {}
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        amended = {e["target_unit"]: e for e in replay["events"]
                   if e["status"] == "applied" and e["target_law"] == law}
        provs = []
        tmap = {}
        for s in secs:
            body = (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")
            hist = []
            if s["unit_key"] in amended:
                ev = amended[s["unit_key"]]
                body = ev.get("operative_quote") or body
                hist.append({"amending_law": ev.get("amending_law_key"), "day": ev.get("effectivity_computed_day"),
                             "kind": "whole-replace (P5 replay)"})
            provs.append({"unit": s["unit_key"], "heading": s["heading"], "history": hist,
                          "snippet": body[:240]})
            tmap[s["unit_key"]] = body
        texts[law] = tmap
        laws.append({"law": law, "label": LAW_LABEL[law], "provisions": provs})
    (OUT / "laws.json").write_text(json.dumps(laws, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "texts.json").write_text(json.dumps(texts, ensure_ascii=False) + "\n", encoding="utf-8")
    size = (OUT / "texts.json").stat().st_size
    print(f"export.py: counts + laws + defects; texts.json bytes={size}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
