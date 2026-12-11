#!/usr/bin/env python3
"""P12 full-corpus graph (data level): inventory + reference extraction
over ALL laws in the pinned lexifina clone (finding aid, CC0 layer).
This is NOT witness-proved per provision — the pilot 7 laws (data/laws)
remain the proved tier. Resolution here is mechanical against the
full-corpus key sets. Outputs: data/full/inventory.json,
data/full/references.csv, data/full/summary.json.
Reproducible from the pin: needs the lexifina clone (data/corpus/pin.json).
Single-walk + single combined-regex pass (sequential, bounded memory).
"""
import csv, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "full"

COMBINED = re.compile(
    r"(?P<k1>Section|Sec\.?|Article|Art\.)\s*(?P<n1>\d+)\s+of\s+(?:Republic\s+Act|RA)\s*No\.?\s*(?P<ra>\d+)"
    r"|(?P<k2>Section|Sec\.?|Article|Art\.)\s*(?P<n2>\d+)\s+of\s+(?P<instr>Presidential\s+Decree|PD|Executive\s+Order|EO|Act)\s*No\.?\s*(?P<inum>\d+)"
    r"|(?P<k3>Section|Sec\.?|Article|Art\.)\s*(?P<n3>\d+)\s+of\s+(?:the\s+)?(?P<named>Civil Code|Labor Code|Revised Penal Code|Local Government Code|Family Code|Administrative Code)"
    r"|(?P<k4>Section|Sec\.?|Article|Art\.)\s*(?P<n4>\d+)\b(?!\s+of\b)", re.I)
NAMED_LAW = {"civil code": "ra-386", "labor code": "pd-442", "revised penal code": "act-3815",
             "local government code": "ra-7160", "family code": "eo-209-1987", "administrative code": "eo-292-1987"}
INSTR_PREFIX = {"presidential decree": "pd", "pd": "pd", "executive order": "eo", "eo": "eo", "act": "act"}
HEADING_TAIL = re.compile(r"\s*\.\s+[A-Z][^.\n]{1,120}\.\s*[-—–]")
HEADING_DASH = re.compile(r"\s*\.?\s*[-—–]\s*[A-Z]")
ANNOT_BEFORE = re.compile(r"\([\dna,\s]+\)\s*$")

def unit_num(stem: str):
    m = re.search(r"-(\d+)$", stem)
    return int(m.group(1)) if m else None

def body_of(path) -> str:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if lines and lines[0].startswith("#"): lines = lines[1:]
    return "\n".join(lines)

def main() -> int:
    lex = Path(sys.argv[sys.argv.index("--lexifina") + 1]) if "--lexifina" in sys.argv else \
        Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")
    shard_i, shard_n = None, None
    if "--shard" in sys.argv:
        a, b = sys.argv[sys.argv.index("--shard") + 1].split("/")
        shard_i, shard_n = int(a), int(b)
    paths = json.loads((lex / "data" / "paths.json").read_text(encoding="utf-8"))["paths"]
    rows = list(csv.DictReader(open(lex / "data" / "laws.csv", encoding="utf-8")))
    rel2key = {}
    for k, v in paths.items():
        rel2key.setdefault(v, k)
    for alias_key, canon in [("revised-penal-code", "act-3815"), ("labor-code", "pd-442")]:
        if alias_key in paths and canon not in rel2key.values():
            rel2key[paths[alias_key]] = canon
    # single walk: group .md files by law dir (longest-prefix rel match)
    rel_dirs = sorted(rel2key.keys(), key=len, reverse=True)
    files_by_key = {}
    for dirpath, dirs, files in os.walk(lex):
        rel_dir = os.path.relpath(dirpath, lex).replace(os.sep, "/")
        if rel_dir.startswith(".git") or rel_dir == ".git":
            dirs[:] = []
            continue
        key = None
        for rd in rel_dirs:
            if rel_dir == rd or rel_dir.startswith(rd + "/"):
                key = rel2key[rd]; break
        if key is None: continue
        lst = files_by_key.setdefault(key, [])
        for fn in files:
            if fn.endswith(".md") and fn not in ("README.md", "preamble.md"):
                lst.append(os.path.join(dirpath, fn))
    inventory = {}
    missing_path = []
    for r in rows:
        key = r["key"]
        files = sorted(files_by_key.get(key, []))
        rel = paths.get(key)
        if rel is None and key in ("act-3815", "pd-442"):
            rel = paths.get({"act-3815": "revised-penal-code", "pd-442": "labor-code"}[key])
        if rel is None and not files:
            missing_path.append(key)
        nums = {n for f in files if (n := unit_num(Path(f).stem)) is not None}
        inventory[key] = {"provisions": len(files), "dir": rel, "files": files, "numbers": nums}
    total_prov = sum(v["provisions"] for v in inventory.values())
    print(f"inventory: {len(rows)} laws ({len(missing_path)} without path), {total_prov} provision files", flush=True)
    eo_by_num = {}
    for k in inventory:
        m = re.match(r"eo-(\d+)-", k)
        if m: eo_by_num.setdefault(int(m.group(1)), k)
    keyset = {k: v["numbers"] for k, v in inventory.items()}
    def resolve(tkey, tnum):
        if tkey in keyset:
            return "resolved" if tnum in keyset[tkey] else "unresolved"
        return "unresolved-in-corpus"
    OUT.mkdir(parents=True, exist_ok=True)
    nrefs = 0
    out_csv = OUT / (f"shard_{shard_i}.csv" if shard_i is not None else "references.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["source_law", "source_unit", "target_law", "cited_num", "matched_text", "pattern_id", "resolution"])
        shard_rows = rows[shard_i::shard_n] if shard_i is not None else rows
        for r in shard_rows:
            key = r["key"]
            for f in inventory[key]["files"]:
                text = body_of(Path(f))
                stem = Path(f).stem
                for m in COMBINED.finditer(text):
                    if m.start() == 0: continue
                    gd = m.groupdict()
                    if gd["k1"]:
                        pid, tkey, tnum = "cross-ra", f"ra-{gd['ra']}", int(gd["n1"])
                    elif gd["k2"]:
                        pref = INSTR_PREFIX[gd["instr"].lower()]
                        tkey = eo_by_num.get(int(gd["inum"]), f"eo-{gd['inum']}") if pref == "eo" else f"{pref}-{gd['inum']}"
                        pid, tnum = "cross-instr", int(gd["n2"])
                    elif gd["k3"]:
                        pid, tkey, tnum = "cross-named", NAMED_LAW[gd["named"].lower()], int(gd["n3"])
                    else:
                        pid, tkey, tnum = "same-law", key, int(gd["n4"])
                        after = text[m.end():m.end() + 180]
                        if HEADING_TAIL.match(after) or HEADING_DASH.match(after): continue
                        before = text[max(0, m.start() - 16):m.start()]
                        if ANNOT_BEFORE.search(before) and re.match(r"\s*\.\s+[A-Z]", after): continue
                    w.writerow([key, stem, tkey, tnum, m.group(0), pid, resolve(tkey, tnum)])
                    nrefs += 1
    import collections
    res_counts = collections.Counter()
    with open(out_csv, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            res_counts[row["resolution"]] += 1
    if shard_i is None or shard_i == 0:
        inv_out = {"total_laws": len(rows), "total_provisions": total_prov,
                   "laws_without_path": missing_path,
                   "per_law": {k: {"provisions": v["provisions"], "dir": v["dir"]} for k, v in inventory.items()}}
        (OUT / "inventory.json").write_text(json.dumps(inv_out, indent=1) + "\n", encoding="utf-8")
    summary = {"laws": len(rows), "provisions": total_prov, "references": nrefs,
               "resolution": dict(res_counts), "shard": shard_i,
               "note": "mechanical extraction over lexifina pin (finding aid); pilot 7 laws are the witness-proved tier (data/laws)"}
    (OUT / (f"shard_{shard_i}-summary.json" if shard_i is not None else "summary.json")).write_text(
        json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
