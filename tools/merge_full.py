#!/usr/bin/env python3
"""Merge sharded full-corpus outputs (CI): shard_*.csv -> references.csv,
recompute summary.json. Inventory comes from shard 0 artifact if present."""
import csv, json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/full"
def main() -> int:
    shards = sorted(OUT.glob("shard_*.csv"))
    if not shards:
        print("merge_full: no shard_*.csv found"); return 1
    rows = []
    for p in shards:
        with open(p, encoding="utf-8") as f:
            rows += list(csv.DictReader(f))
    with open(OUT / "references.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source_law","source_unit","target_law","cited_num","matched_text","pattern_id","resolution"])
        w.writeheader(); w.writerows(rows)
    inv_p = OUT / "inventory.json"
    inv = {"total_laws": 19191, "total_provisions": 0}
    if inv_p.exists():
        txt = inv_p.read_text(encoding="utf-8")
        try:
            inv = json.loads(txt)
        except json.JSONDecodeError:
            inv, _ = json.JSONDecoder().raw_decode(txt)  # tolerate concatenated copies
    counts = Counter(r["resolution"] for r in rows)
    summary = {"laws": inv.get("total_laws", 19191), "provisions": inv.get("total_provisions", 0),
               "references": len(rows), "resolution": dict(counts),
               "note": "mechanical extraction over lexifina pin (finding aid), sharded CI merge; pilot 7 laws are the witness-proved tier (data/laws)"}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
