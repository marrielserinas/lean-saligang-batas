#!/usr/bin/env python3
"""P13 wave-3b: definition graph with TIGHT definiens (cut at next
quoted-term definition or item end), scope lead-ins, cycle detection.
Output: data/defects/definition-cycles.json (cycles len>=1 with edges
term -> terms used inside its own tight definiens)."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]
DEF_RE = re.compile(r'"([^"]{2,60})"\s+(?:means|refers\s+to|shall\s+mean|includes|is\s+understood\s+to\s+mean)', re.I)
SCOPE_RE = re.compile(r"(As used in this [A-Za-z]+|For purposes of this [A-Za-z]+|In this [A-Za-z]+|When used in this [A-Za-z]+)", re.I)

def main():
    out = []
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        defs = []  # (unit, term_lower, scope, definiens_tight)
        for s in secs:
            text = (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")
            ms = list(DEF_RE.finditer(text))
            for i, m in enumerate(ms):
                end = ms[i + 1].start() if i + 1 < len(ms) else min(len(text), m.end() + 400)
                definiens = text[m.end():min(end, m.end() + 400)]
                window = text[max(0, m.start() - 400):m.start()]
                sm = list(SCOPE_RE.finditer(window))
                scope = sm[-1].group(1).lower() if sm else ""
                defs.append((s["unit_key"], m.group(1).strip().lower(), scope, definiens))
        terms = {tl: (unit, scope) for unit, tl, scope, _ in defs}
        graph = {}
        for unit, tl, scope, defi in defs:
            edges = graph.setdefault(tl, set())
            low = defi.lower()
            for other in terms:
                if re.search(r"\b" + re.escape(other) + r"\b", low):
                    edges.add(other)
        # self loops
        for tl, edges in graph.items():
            if tl in edges:
                out.append({"kind": "definition-self-loop", "law": law, "unit": terms[tl][0],
                            "quote": tl, "scope": terms[tl][1]})
        # cycles len>=2 via DFS
        color = {n: 0 for n in graph}
        cycles = []
        def dfs(u, stack):
            color[u] = 1; stack.append(u)
            for v in graph.get(u, ()): 
                if v == u or v not in color: continue
                if color[v] == 1:
                    cycles.append(stack[stack.index(v):] + [v])
                elif color[v] == 0:
                    dfs(v, stack)
            stack.pop(); color[u] = 2
        for n in list(graph):
            if color[n] == 0: dfs(n, [])
        seen = set()
        for cyc in cycles:
            if len(set(cyc)) < 2: continue
            key = tuple(sorted(set(cyc)))
            if key in seen: continue
            seen.add(key)
            out.append({"kind": "definition-cycle", "law": law, "unit": terms[cyc[0]][0],
                        "quote": " -> ".join(cyc), "cycle": cyc})
    (DATA / "defects" / "definition-cycles.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in out)); print("total", len(out))
    for c in out[:30]:
        print("-", c["kind"], c["law"], c["unit"], "|", c["quote"][:140])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
