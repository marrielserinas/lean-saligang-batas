#!/usr/bin/env python3
"""P13 wave-3 (CoyStan/lexifina shapes, deeper):
- definition graph per law: cycles (term defined via itself, directly
  or through a chain) + conflicting definitions with overlapping scope
  ("As used in this Title/Code..." lead-ins), lexifina defs.py method.
- sum-vs-total: stated Total vs sum of listed money amounts in window
- shares: >=3 percentages in one provision summing != 100
- duty-vs-prohibition v2: same actor+verbphrase, both polarities,
  neither sentence conditional (if/except/provided/unless/when excluded)
- two-figures-one-duty v2: two different within-N-days in ONE sentence
- spelled-number empty ranges (word_number both ends)
- temporal impossible: in-force day before enacted day (laws.csv, full corpus)
Candidates only -> data/defects/semantic-candidates-3.json; agent reads all.
"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]
sys.path.insert(0, str(ROOT / "tools"))
from apply_amendments import word_number

def texts():
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            yield law, s["unit_key"], (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")

def main():
    ALL = list(texts())
    cands = []
    # --- definition graph per law ---
    DEF_RE = re.compile(r'"([^"]{2,60})"\s+(?:means|refers\s+to|shall\s+mean|includes|is\s+understood\s+to\s+mean)', re.I)
    SCOPE_RE = re.compile(r"(As used in this [A-Za-z]+|For purposes of this [A-Za-z]+|In this [A-Za-z]+|When used in this [A-Za-z]+)", re.I)
    for law in LAWS:
        defs = []  # (unit, term_lower, term_raw, scope, definiens)
        terms = {}
        for lw, unit, text in ALL:
            if lw != law: continue
            for m in DEF_RE.finditer(text):
                window = text[max(0, m.start()-400):m.start()]
                sm = list(SCOPE_RE.finditer(window))
                scope = sm[-1].group(1).lower() if sm else ""
                definiens = text[m.end():m.end()+400]
                t = m.group(1).strip()
                defs.append((unit, t.lower(), t, scope, definiens))
                terms.setdefault(t.lower(), (unit, scope))
        # cycles: edges term -> terms mentioned in definiens
        graph = {}
        for unit, tl, traw, scope, defi in defs:
            graph.setdefault(tl, set())
            for other in terms:
                if other != tl and re.search(r"\b" + re.escape(other) + r"\b", defi.lower()):
                    graph[tl].add(other)
            if re.search(r"\b" + re.escape(tl) + r"\b", defi.lower()):
                graph[tl].add(tl)
        # DFS cycle detection (simple, small graphs)
        WHITE, GREY, BLACK = 0, 1, 2
        color = {n: WHITE for n in graph}
        cycles = []
        def dfs(u, stack):
            color[u] = GREY; stack.append(u)
            for v in graph.get(u, ()): 
                if v not in color: continue
                if color[v] == GREY:
                    cyc = stack[stack.index(v):] + [v]
                    cycles.append(cyc)
                elif color[v] == WHITE:
                    dfs(v, stack)
            stack.pop(); color[u] = BLACK
        for n in list(graph):
            if color[n] == WHITE: dfs(n, [])
        seen_cyc = set()
        for cyc in cycles:
            key = tuple(sorted(set(cyc)))
            if key in seen_cyc: continue
            seen_cyc.add(key)
            unit0 = terms[cyc[0]][0]
            cands.append({"kind": "definition-cycle", "law": law, "unit": unit0,
                          "quote": " -> ".join(cyc), "cycle": cyc})
        # conflicting definitions: same term, overlapping scope, different definiens
        from collections import defaultdict
        by_term = defaultdict(list)
        for unit, tl, traw, scope, defi in defs:
            by_term[tl].append((unit, scope, re.sub(r"\s+", " ", defi)[:160]))
        for tl, ds in by_term.items():
            if len(ds) < 2: continue
            for i in range(len(ds)):
                for j in range(i+1, len(ds)):
                    s1, s2 = ds[i][1], ds[j][1]
                    overlap = (s1 == s2) or (s1 and s1 in s2) or (s2 and s2 in s1) or (not s1 and not s2)
                    if overlap and ds[i][2][:100] != ds[j][2][:100]:
                        cands.append({"kind": "conflicting-definition", "law": law,
                                      "unit": ds[i][0] + "," + ds[j][0], "quote": tl,
                                      "scopes": [s1, s2], "definitions": [ds[i][2], ds[j][2]]})
    print("definitions done", flush=True)
    # --- sum vs total + shares ---
    total_re = re.compile(r"[Tt]otal[^.\n]{0,60}?(\d[\d,]*\.\d{2}|\d[\d,]{2,})")
    amt_re = re.compile(r"(?:P|₱)\s*(\d[\d,]*\.\d{2})")
    for law, unit, text in ALL:
        flat = text
        for m in total_re.finditer(flat):
            stated = float(m.group(1).replace(",", ""))
            window = flat[max(0, m.start()-1800):m.start()]
            amts = [float(a.replace(",", "")) for a in amt_re.findall(window)]
            if len(amts) >= 3 and abs(sum(amts) - stated) > 0.01 and stated > 0:
                cands.append({"kind": "sum-vs-total", "law": law, "unit": unit,
                              "quote": m.group(0)[:160], "stated_total": stated,
                              "listed_sum": round(sum(amts), 2), "amounts": amts[-8:]})
        pcts = [float(p) for p in re.findall(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", text, re.I)]
        if len(pcts) >= 3 and abs(sum(pcts) - 100.0) > 0.5 and max(pcts) <= 100:
            cands.append({"kind": "shares-sum", "law": law, "unit": unit,
                          "quote": f"{len(pcts)} percentages sum to {round(sum(pcts),2)}", "values": pcts})
    print("sums/shares done", flush=True)
    # --- duty vs prohibition v2 (unconditional, same actor+verb) ---
    COND = re.compile(r"\b(if|except|provided|unless|when|whenever)\b", re.I)
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        pairs = {}
        for sent in re.split(r"(?<=[.;])\s+", flat):
            low = sent.lower()
            if COND.search(sent): continue
            m = re.search(r"\b([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,2})\s+shall\s+(not\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,2})", low)
            if not m: continue
            actor = m.group(1).split()[-1]
            verb = m.group(3)
            key = (actor, verb)
            pairs.setdefault(key, {})["neg" if m.group(2) else "pos"] = sent[:220]
        for (actor, verb), d in pairs.items():
            if "pos" in d and "neg" in d:
                cands.append({"kind": "duty-vs-prohibition-unconditional", "law": law, "unit": unit,
                              "quote": f"{actor} shall {verb} / shall not {verb}",
                              "pos": d["pos"], "neg": d["neg"]})
    print("duty/prohibition done", flush=True)
    # --- two figures one sentence ---
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        for sent in re.split(r"(?<=[.;])\s+", flat):
            vals = re.findall(r"within\s+(?:a\s+period\s+of\s+)?(\d+)\s+days", sent.lower())
            if len(set(vals)) > 1:
                cands.append({"kind": "two-figures-one-sentence", "law": law, "unit": unit,
                              "quote": sent[:280], "values": sorted(set(vals))})
    # --- spelled empty ranges ---
    rng_re = re.compile(r"not\s+(?:less|lower|fewer)\s+than\s+([A-Za-z][A-Za-z \-]{2,50}?)\s+(?:but\s+)?(?:not\s+)?more\s+than\s+([A-Za-z][A-Za-z \-]{2,50}?)(?:[.,;)]|$)", re.I)
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        for m in rng_re.finditer(flat):
            lo = word_number(m.group(1)); hi = word_number(m.group(2))
            if lo is not None and hi is not None and lo > hi:
                cands.append({"kind": "empty-range-spelled", "law": law, "unit": unit,
                              "quote": m.group(0)[:220], "lo": lo, "hi": hi})
    print("ranges done", flush=True)
    # --- temporal impossible (full laws.csv) ---
    lex = Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")
    if (lex / "data" / "laws.csv").exists():
        for r in csv.DictReader(open(lex / "data" / "laws.csv", encoding="utf-8")):
            days = (r.get("in_force_days") or "").split(";")[0].strip()
            enacted = (r.get("enacted") or "").strip()
            if days and enacted and days < enacted:
                cands.append({"kind": "temporal-in-force-before-enacted", "law": r["key"], "unit": None,
                              "quote": f"enacted {enacted} but in_force {days}", "enacted": enacted, "in_force": days})
    out = DATA / "defects" / "semantic-candidates-3.json"
    out.write_text(json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in cands)); print("total", len(cands), "->", out)
    for c in cands[:30]:
        print("-", c["kind"], c["law"], c["unit"], "|", str(c.get("quote"))[:130])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
