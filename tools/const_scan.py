#!/usr/bin/env python3
"""Constitution-only semantic scans (P13 finish): figure words-vs-numerals,
percent words-vs-numerals, definition self-loops/cycles/conflicts —
same detectors as waves 1-3, scoped to const1987 provisions.
Output: data/defects/const-candidates.json. Candidates only."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from rulelib import parse_amount_phrase, parse_spelled_number, parse_numeral

def main():
    secs = json.loads((ROOT / "data/laws/const1987/sections.json").read_text(encoding="utf-8"))
    texts = []
    for s in secs:
        texts.append((s["unit_key"], (ROOT / "data/laws/const1987" / s["file"]).read_text(encoding="utf-8", errors="replace")))
    cands = []
    # figures
    AMT = re.compile(r"\((?:P|₱|PHP)?\s*([\d,]+(?:\.\d+)?)\)")
    for unit, text in texts:
        flat = re.sub(r"\s+", " ", text)
        for sent in re.split(r"(?<=[.;])\s+", flat):
            r = parse_amount_phrase(sent)
            if r and abs(r[0] - r[1]) > 0.001:
                cands.append({"kind": "const-figure-words-vs-numerals", "law": "const1987", "unit": unit,
                              "quote": sent[:240], "words_value": r[0], "numeral_value": r[1]})
        for m in re.finditer(r"([A-Za-z][A-Za-z\- ]{2,40}?)\s+percent\s*\(\s*(\d+(?:\.\d+)?)\s*%\)", flat, re.I):
            toks = [t.strip(',') for t in re.findall(r"[A-Za-z\-]+", m.group(1).lower())]
            wv = None
            for k in range(len(toks)):
                wv = parse_spelled_number(' '.join(toks[k:]))
                if wv: break
            if wv is not None and abs(wv - float(m.group(2))) > 0.001:
                cands.append({"kind": "const-percent-words-vs-numerals", "law": "const1987", "unit": unit,
                              "quote": m.group(0)[:200], "words_value": wv, "numeral_value": float(m.group(2))})
    # definitions: tight definiens, self-loops + cycles + conflicts
    DEF_RE = re.compile(r'"([^"]{2,60})"\s+(?:means|refers\s+to|shall\s+mean|includes|is\s+understood\s+to\s+mean)', re.I)
    defs = []
    for unit, text in texts:
        ms = list(DEF_RE.finditer(text))
        for i, m in enumerate(ms):
            end = ms[i+1].start() if i + 1 < len(ms) else min(len(text), m.end() + 400)
            defs.append((unit, m.group(1).strip().lower(), text[m.end():min(end, m.end()+400)]))
    terms = {}
    for unit, tl, _ in defs: terms.setdefault(tl, unit)
    graph = {}
    for unit, tl, defi in defs:
        edges = graph.setdefault(tl, set())
        for other in terms:
            if re.search(r"\b" + re.escape(other) + r"\b", defi.lower()):
                edges.add(other)
    for tl, edges in graph.items():
        if tl in edges:
            cands.append({"kind": "const-definition-self-loop", "law": "const1987", "unit": terms[tl],
                          "quote": tl})
    color = {n: 0 for n in graph}
    cycles = []
    def dfs(u, stack):
        color[u] = 1; stack.append(u)
        for v in graph.get(u, ()): 
            if v == u or v not in color: continue
            if color[v] == 1: cycles.append(stack[stack.index(v):] + [v])
            elif color[v] == 0: dfs(v, stack)
        stack.pop(); color[u] = 2
    for n in list(graph):
        if color[n] == 0: dfs(n, [])
    seen = set()
    for cyc in cycles:
        if len(set(cyc)) < 2: continue
        key = tuple(sorted(set(cyc)))
        if key in seen: continue
        seen.add(key)
        cands.append({"kind": "const-definition-cycle", "law": "const1987", "unit": terms[cyc[0]],
                      "quote": " -> ".join(cyc)})
    from collections import defaultdict
    by_term = defaultdict(list)
    for unit, tl, defi in defs: by_term[tl].append((unit, re.sub(r"\s+", " ", defi)[:160]))
    for tl, ds in by_term.items():
        if len(ds) > 1 and len({d[1][:100] for d in ds}) > 1:
            cands.append({"kind": "const-conflicting-definition", "law": "const1987",
                          "unit": ",".join(d[0] for d in ds), "quote": tl,
                          "definitions": [d[1] for d in ds[:3]]})
    out = ROOT / "data/defects/const-candidates.json"
    out.write_text(json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in cands)); print("total", len(cands))
    for c in cands:
        print("-", c["kind"], c["unit"], "|", str(c.get("quote"))[:170])
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
