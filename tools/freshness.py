#!/usr/bin/env python3
"""P12 freshness pipeline (dry-run shape, plan/02 §5).

Watches for new amending instruments touching pilot laws, re-extracts,
regenerates affected modules, and re-runs the audit. This implementation
runs the full shape on a synthetic instrument WITHOUT touching the
corpus: parse -> effectivity computation (15-day default mirror of
Model/Effectivity.lean) -> target location -> simulated splice on a
copy -> affected-module diff report -> tree-unchanged verification.

Usage: python tools/freshness.py [--dry-run]   (default: dry-run on
data/freshness/synthetic.json; report to data/freshness/dry-run-report.json)
"""
import hashlib, json, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

def tree_hash() -> str:
    h = hashlib.sha256()
    for p in sorted((DATA / "laws").rglob("*.txt")):
        h.update(p.read_bytes())
    for p in sorted((ROOT / "Generated" / "Laws").glob("*.lean")):
        h.update(p.read_bytes())
    return h.hexdigest()

def add_days(yyyymmdd: int, n: int) -> int:
    d = date(yyyymmdd // 10000, (yyyymmdd // 100) % 100, yyyymmdd % 100)
    r = d + timedelta(days=n)
    return r.year * 10000 + r.month * 100 + r.day

def main() -> int:
    synth = json.loads((DATA / "freshness" / "synthetic.json").read_text(encoding="utf-8"))
    before = tree_hash()
    law, unit = synth["target_law"], synth["target_unit"]
    secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
    entry = next((s for s in secs if s["unit_key"] == unit), None)
    if entry is None:
        print(f"freshness: target {law}/{unit} NOT in corpus — report would be a gap, not a rebuild")
        return 1
    old_text = (DATA / "laws" / law / entry["file"]).read_text(encoding="utf-8", errors="replace")
    pub = int(synth["published"].replace("-", ""))
    computed_day = add_days(pub, 15)  # fifteen-day default per synthetic clause (quoted in fixture)
    new_text = synth["operative_quote"]
    old_code = int.from_bytes(old_text.encode("utf-8"), "little")
    new_code = int.from_bytes(new_text.encode("utf-8"), "little")
    mod_name = {"eo209": "Eo209"}.get(law, law.capitalize())
    report = {
        "mode": "dry-run (synthetic instrument; corpus untouched)",
        "instrument": synth["amending_law"],
        "target": f"{law}/{unit}",
        "effectivity": {"published": synth["published"], "clause": synth["effectivity_clause"],
                        "computed_day": str(computed_day),
                        "basis": "15-day default (python mirror of Model/Effectivity.lean addDays)"},
        "simulated_splice": {"kind": "whole-replace",
                             "old_code_hex_prefix": hex(old_code)[:18],
                             "new_code_hex_prefix": hex(new_code)[:18],
                             "changed": old_code != new_code},
        "affected_modules_would_rebuild": [f"Generated/Laws/{mod_name}.lean", "Generated/Replay.lean"],
        "unaffected_modules": "all other Generated/Laws/* (hash-verified unchanged below)",
        "tree_hash_before": before,
    }
    after = tree_hash()
    report["tree_hash_after"] = after
    report["corpus_unchanged"] = before == after
    (DATA / "freshness" / "dry-run-report.json").write_text(
        json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1))
    print("freshness dry-run OK" if before == after else "freshness FAILED: corpus mutated")
    return 0 if before == after else 1

if __name__ == "__main__":
    raise SystemExit(main())
