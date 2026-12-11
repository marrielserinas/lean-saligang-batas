#!/usr/bin/env python3
"""Fetch sources listed in data/sources.yaml into data/raw/<sha256>
and maintain data/manifest.json. Refuses (exit 2) without sources.yaml
rather than guessing URLs. Idempotent: unchanged hash keeps its date.
P0 stub behaviour is final; P1 populates sources.yaml.
"""
import hashlib, json, sys, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources.yaml"
MANIFEST = ROOT / "data" / "manifest.json"
RAW = ROOT / "data" / "raw"

def parse_sources(text: str):
    # Minimal parser for our flat YAML subset: list of maps, scalar values.
    entries, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("- "):
            if cur: entries.append(cur)
            cur = {}
            s = s[2:].strip()
            if not s: continue
        if cur is not None and ":" in s:
            k, v = s.split(":", 1)
            cur[k.strip()] = v.strip().strip('"').strip("'")
    if cur: entries.append(cur)
    return entries

def main() -> int:
    if not SRC.exists():
        print("fetch.py: data/sources.yaml missing — refusing to guess URLs", file=sys.stderr)
        return 2
    entries = parse_sources(SRC.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else []
    by_id = {e.get("id"): e for e in manifest}
    RAW.mkdir(parents=True, exist_ok=True)
    changed = 0
    for src in entries:
        sid, url = src.get("id"), src.get("url")
        if not sid or not url:
            print(f"skip entry without id/url: {src}", file=sys.stderr); continue
        if sid in by_id and src.get("notes") and by_id[sid].get("notes") != src["notes"]:
            by_id[sid]["notes"] = src["notes"]; changed += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SuriBatas/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body, status, ctype = r.read(), r.status, r.headers.get_content_type()
        except Exception as e:  # recorded, not omitted
            if sid not in by_id:
                entry = {"id": sid, "role": src.get("role", ""), "url": url,
                         "retrieved": str(date.today()), "http_status": None,
                         "error": f"{type(e).__name__}: {e}", "tool": src.get("tool", "urllib")}
                if src.get("notes"): entry["notes"] = src["notes"]
                by_id[sid] = entry
                changed += 1
            continue
        sha = hashlib.sha256(body).hexdigest()
        (RAW / sha).write_bytes(body)
        old = by_id.get(sid)
        if old and old.get("sha256") == sha:
            continue  # unchanged: keep retrieval date (idempotent)
        entry = {"id": sid, "role": src.get("role", ""), "url": url,
                 "retrieved": str(date.today()), "http_status": status,
                 "content_type": ctype, "bytes": len(body), "sha256": sha,
                 "raw_path": f"data/raw/{sha}", "tool": src.get("tool", "urllib")}
        if src.get("notes"): entry["notes"] = src["notes"]
        by_id[sid] = entry
        changed += 1
    MANIFEST.write_text(json.dumps(sorted(by_id.values(), key=lambda e: e["id"]), indent=2) + "\n", encoding="utf-8")
    print(f"fetch.py: {len(entries)} sources, {changed} entries changed")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
