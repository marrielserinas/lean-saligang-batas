#!/usr/bin/env python3
"""P8: export faults/confirmed_defects.csv deterministically from
data/defects/verification.jsonl (status == confirmed_defect only).
--check regenerates in memory and byte-compares (self-test re-hash):
the committed CSV's sha256 is printed and must match.
"""
import csv, hashlib, io, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["law_id", "unit_id", "citing_quote", "target_finding", "official_dates",
          "verified_by", "verified_date", "basis", "status"]

def render() -> bytes:
    recs = []
    with open(ROOT / "data" / "defects" / "verification.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("status") == "confirmed_defect":
                recs.append(r)
    recs.sort(key=lambda r: (r["law_id"], r["unit_id"] or ""))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS)
    w.writeheader()
    for r in recs:
        w.writerow({k: r.get(k, "") for k in FIELDS})
    return buf.getvalue().replace("\r\n", "\n").encode("utf-8"), len(recs)

def main() -> int:
    data, n = render()
    sha = hashlib.sha256(data).hexdigest()
    out = ROOT / "faults" / "confirmed_defects.csv"
    if "--check" in sys.argv:
        cur = out.read_bytes() if out.exists() else b""
        ok = cur == data
        print(f"export_faults --check: {'OK' if ok else 'FAILED'} rows={n} sha256={sha}")
        return 0 if ok else 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"export_faults: wrote {out} rows={n} sha256={sha}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
