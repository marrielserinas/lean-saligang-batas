#!/usr/bin/env python3
"""Manifest audit (P1): entries <-> raw files, hash/length agreement,
raw_path existence for fetched entries. Missing-raw is reported as a
gap only when the entry has no sha256 (unfetched); fetched entries
must have their bytes on disk (re-run tools/fetch.py otherwise)."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main() -> int:
    if "--manifest" not in sys.argv:
        print("usage: python tools/audit.py --manifest"); return 2
    man = ROOT / "data" / "manifest.json"
    if not man.exists():
        print("audit.py: data/manifest.json missing"); return 1
    entries = json.loads(man.read_text(encoding="utf-8"))
    problems = []
    for e in entries:
        sha = e.get("sha256")
        if not sha:
            if e.get("http_status") is not None:
                problems.append(f"{e['id']}: no sha256 but http_status set")
            continue
        raw = ROOT / e.get("raw_path", "")
        if not raw.exists():
            problems.append(f"{e['id']}: raw file missing {e.get('raw_path')} (run tools/fetch.py)")
            continue
        body = raw.read_bytes()
        if hashlib.sha256(body).hexdigest() != sha:
            problems.append(f"{e['id']}: sha256 mismatch")
        if e.get("bytes") is not None and len(body) != e["bytes"]:
            problems.append(f"{e['id']}: byte length mismatch")
    fetched = sum(1 for e in entries if e.get("sha256"))
    print(f"audit.py --manifest: {len(entries)} entries, {fetched} fetched, {len(problems)} problems")
    for p in problems:
        print("  PROBLEM:", p)
    return 1 if problems else 0

if __name__ == "__main__":
    raise SystemExit(main())
