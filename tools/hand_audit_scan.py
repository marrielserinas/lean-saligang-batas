#!/usr/bin/env python3
"""Hand-audit candidate scans (P13 next step):
Pilot (provisions read in full by agent afterwards):
- RPC/PD442/RA7160 explicit duration ranges (spelled+digit) lo>hi
- RA 7160 bracket-table monotonicity (fee must not decrease as gross rises)
- percent words-vs-numerals ("sixty percent (60%)")
Full corpus (lexifina clone, finding aid):
- figure words-vs-numerals with million-aware parsing (all laws)
- sum-vs-total windows (all laws)
Outputs: data/defects/hand-audit-candidates.json,
         data/defects/fullcorpus-candidates.json (capped list + counts)
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "tools"))
from apply_amendments import word_number

def pilot_texts(law):
    secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
    for s in secs:
        yield s["unit_key"], (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")

def dur_months(s: str):
    s = s.lower().replace(",", "")
    total = 0; found = False
    for amt, unit in re.findall(r"(\d+|[a-z][a-z \-]*?)\s*(years?|months?|days?)", s):
        n = int(amt) if amt.isdigit() else word_number(amt)
        if n is None: continue
        found = True
        total += n * (12 if unit.startswith("year") else 1 if unit.startswith("month") else 1/30)
    return total if found else None

def main():
    cands = []
    # percent words-vs-numerals (pilot)
    pct_re = re.compile(r"([A-Za-z][A-Za-z\- ]{2,40}?)\s+percent\s*\(\s*(\d+(?:\.\d+)?)\s*%\)", re.I)
    for law in ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]:
        for unit, text in pilot_texts(law):
            for m in pct_re.finditer(text):
                w = word_number(m.group(1).strip().split(",")[-1])
                if w is not None and abs(w - float(m.group(2))) > 0.001:
                    cands.append({"kind": "percent-words-vs-numerals", "law": law, "unit": unit,
                                  "quote": m.group(0)[:160], "words": w, "numeral": float(m.group(2))})
    # explicit duration ranges (RPC + all pilot)
    rng_re = re.compile(r"(?:from|not less than)\s+([^.,;]{3,80}?)\s+(?:to|but not more than|and not more than)\s+([^.,;]{3,80}?)(?:[.,;]|$)", re.I)
    for law in ["act3815", "pd442", "ra7160", "ra386"]:
        for unit, text in pilot_texts(law):
            flat = re.sub(r"\s+", " ", text)
            for m in rng_re.finditer(flat):
                lo, hi = dur_months(m.group(1)), dur_months(m.group(2))
                if lo is not None and hi is not None and lo > hi:
                    cands.append({"kind": "duration-range-reversed", "law": law, "unit": unit,
                                  "quote": m.group(0)[:200], "lo_months": lo, "hi_months": hi})
    # RA7160 bracket monotonicity
    for unit, text in pilot_texts("ra7160"):
        if "Less than P" not in text and "less than" not in text.lower(): continue
        pairs = re.findall(r"(?:Less than|or more but less than|or more at a rate)\s*P?([\d,]+\.\d{2}|[\d,]+)", text)
        amts = re.findall(r"(?:P|₱)\s*([\d,]+\.\d{2})", text)
        if len(pairs) >= 3 and len(amts) >= 3:
            vals = [float(a.replace(",", "")) for a in amts]
            for i in range(len(vals) - 1):
                if vals[i + 1] < vals[i]:
                    cands.append({"kind": "bracket-fee-decrease", "law": "ra7160", "unit": unit,
                                  "quote": f"bracket amounts {vals[max(0,i-1):i+3]} decrease at index {i}",
                                  "amounts": vals})
                    break
    (DATA / "defects" / "hand-audit-candidates.json").write_text(
        json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print("pilot hand-audit:", Counter(c["kind"] for c in cands), "total", len(cands), flush=True)
    for c in cands[:20]:
        print("-", c["kind"], c["law"], c["unit"], "|", str(c.get("quote"))[:130], {k: c[k] for k in c if k in ("words","numeral","lo_months","hi_months")})
    # full corpus figure scan
    inv = json.loads((DATA / "full" / "inventory.json").read_text(encoding="utf-8"))
    lex = Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")
    amt_re = re.compile(r"([A-Za-z][A-Za-z\s,\-]{1,60}?)\s*(?:pesos?|PHP)\s*\(\s*(?:P|₱|PHP)?\s*([\d,]+(?:\.\d{1,2})?)\s*\)", re.I)
    total_re = re.compile(r"[Tt]otal[^.\n]{0,60}?(\d[\d,]*\.\d{2}|\d[\d,]{3,})")
    amt2_re = re.compile(r"(?:P|₱)\s*(\d[\d,]*\.\d{2})")
    full = []
    nfiles = 0
    for law_key, info in inv["per_law"].items():
        rel = info["dir"]
        if not rel: continue
        d = lex / rel
        if not d.exists(): continue
        for f in sorted(d.rglob("*.md")):
            if f.name in ("README.md", "preamble.md"): continue
            nfiles += 1
            text = f.read_text(encoding="utf-8", errors="replace")
            for m in amt_re.finditer(text):
                toks = re.findall(r"[A-Za-z]+", m.group(1).split(",")[-1])
                wn = None
                for k in range(len(toks)):
                    wn = word_number(" ".join(toks[k:]))
                    if wn: break
                if wn is None: continue
                num = float(m.group(2).replace(",", ""))
                if wn != num:
                    full.append({"kind": "fullcorpus-figure-words-vs-numerals", "law": law_key,
                                 "unit": f.stem, "file": str(f.relative_to(lex)),
                                 "quote": m.group(0)[:160], "words_value": wn, "numeral_value": num})
            for m in total_re.finditer(text):
                stated = float(m.group(1).replace(",", ""))
                window = text[max(0, m.start()-1800):m.start()]
                amts = [float(a.replace(",", "")) for a in amt2_re.findall(window)]
                if len(amts) >= 3 and stated > 0 and abs(sum(amts) - stated) > 0.01:
                    full.append({"kind": "fullcorpus-sum-vs-total", "law": law_key, "unit": f.stem,
                                 "file": str(f.relative_to(lex)), "quote": m.group(0)[:160],
                                 "stated_total": stated, "listed_sum": round(sum(amts), 2)})
        if nfiles % 40000 < 300:
            print(f"...{nfiles} files", flush=True)
    (DATA / "defects" / "fullcorpus-candidates.json").write_text(
        json.dumps(full, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("fullcorpus files scanned:", nfiles)
    print(Counter(c["kind"] for c in full)); print("full total", len(full))
    for c in full[:20]:
        print("-", c["kind"], c["law"], c["unit"], "|", str(c.get("quote"))[:120])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
