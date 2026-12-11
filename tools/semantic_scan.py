#!/usr/bin/env python3
"""Semantic/logical candidate scan over the pilot corpus (agent pass,
owner-requested): the classes the US-law audit / CoyStan ship —
  * same-figure-two-ways: spelled-out amount vs parenthesised numeral
  * count-vs-list: "the following three (3) ..." vs actual list length
  * empty ranges: "not less than X ... not more than Y" with X > Y
  * definitions: circular (term defined via itself) / conflicting
    (same term defined differently in two provisions of one law)
Outputs data/defects/semantic-candidates.json. NOT findings yet:
each candidate needs agent reading + official-witness verification
before it can be promoted (tools/triage.py decisions).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "tools"))
from apply_amendments import word_number  # spelled-number parser (shared)

LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]

def texts():
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            yield law, s["unit_key"], (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")

def amount_of(words: str):
    w = words.lower().replace("pesos", "").strip()
    # handle 'one thousand' / 'fifty thousand' / 'two hundred fifty' (+ 'and')
    return word_number(w)

def scan():
    ALL = list(texts())
    def texts_once():
        return iter(ALL)
    cands = []
    # 1) words-vs-numerals amounts: "One thousand pesos (P1,000)" / "(₱1,000)"
    amt_re = re.compile(r"([A-Za-z][A-Za-z\s,\-]{1,60}?)\s*(?:pesos?|PHP)\s*\(\s*(?:P|₱|PHP)?\s*([\d,]+(?:\.\d{1,2})?)\s*\)", re.I)
    for law, unit, text in texts_once():
        for m in amt_re.finditer(text):
            words = m.group(1).strip().split(",")[-1]
            # words group may include sentence prefix; take trailing number-words
            toks = re.findall(r"[A-Za-z]+", words)
            for k in range(len(toks)):
                wn = word_number(" ".join(toks[k:]))
                if wn:
                    words = " ".join(toks[k:]); break
            else:
                continue
            num = float(m.group(2).replace(",", ""))
            if wn != num:
                cands.append({"kind": "figure-words-vs-numerals", "law": law, "unit": unit,
                              "quote": m.group(0)[:160], "words_value": wn, "numeral_value": num})
    # 2) count-vs-list
    cnt_re = re.compile(r"following\s+(one|two|three|four|five|six|seven|eight|nine|ten)\s*(?:\((\d+)\))?", re.I)
    wordn = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10}
    for law, unit, text in texts_once():
        for m in cnt_re.finditer(text):
            stated = int(m.group(2)) if m.group(2) else wordn[m.group(1).lower()]
            seg = text[m.end():m.end() + 4000]
            # stop at next heading-ish boundary (double newline + capital marker is weak; use first list block)
            items_paren = re.findall(r"\((\d{1,2})\)\s", seg)
            items_letter = re.findall(r"(?m)^\s*\(?([a-z])\)\s", seg)
            n_paren = len(set(items_paren)) if items_paren else 0
            n_letter = len(set(items_letter)) if items_letter else 0
            n = max(n_paren, n_letter)
            if n and n != stated:
                cands.append({"kind": "count-vs-list", "law": law, "unit": unit,
                              "quote": m.group(0), "stated": stated, "found_items": n,
                              "context": text[m.start():m.start() + 300].replace("\n", " ")})
    # 3) empty ranges in one sentence
    rng_re = re.compile(r"not\s+(?:less|lower|fewer)\s+than\s+([\d,]+(?:\.\d+)?)[^.]{0,120}?not\s+(?:more|greater|higher)\s+than\s+([\d,]+(?:\.\d+)?)", re.I | re.S)
    for law, unit, text in texts_once():
        flat = re.sub(r"\s+", " ", text)
        for m in rng_re.finditer(flat):
            lo = float(m.group(1).replace(",", "")); hi = float(m.group(2).replace(",", ""))
            if lo > hi:
                cands.append({"kind": "empty-range", "law": law, "unit": unit,
                              "quote": m.group(0)[:200], "lo": lo, "hi": hi})
    # 4) definitions: circular / conflicting
    def_re = re.compile(r'"([^"]{2,60})"\s+(?:means|refers\s+to|shall\s+mean|is\s+understood\s+to\s+mean)', re.I)
    defs = []  # (law, unit, term, span_text)
    for law, unit, text in texts_once():
        for m in def_re.finditer(text):
            span = text[m.end():m.end() + 400]
            defs.append((law, unit, m.group(1).strip().lower(), span))
    from collections import defaultdict
    by_term = defaultdict(list)
    for law, unit, term, span in defs:
        by_term[(law, term)].append((unit, span))
    for (law, term), ds in by_term.items():
        if len(ds) > 1:
            spans = [re.sub(r"\s+", " ", s[1])[:140] for s in ds]
            if len(set(spans)) > 1:
                cands.append({"kind": "conflicting-definitions", "law": law, "unit": ",".join(d[0] for d in ds),
                              "quote": term, "definitions": spans[:3]})
        for unit, span in ds:
            if term in span.lower():
                # term reappears in its own definition span: candidate self-reference
                # (exclude trivial 'term means term' framing artifacts by requiring >3 term words)
                if len(term.split()) >= 2:
                    cands.append({"kind": "circular-definition-candidate", "law": law, "unit": unit,
                                  "quote": term, "context": re.sub(r"\s+", " ", span)[:220]})
    print(f"scan blocks done: {len(cands)} candidates", flush=True)
    out = DATA / "defects" / "semantic-candidates.json"
    out.write_text(json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in cands))
    print(f"total candidates: {len(cands)} -> {out}")
    for c in cands[:20]:
        print("-", c["kind"], c["law"], c["unit"], "|", str(c.get("quote"))[:110])
    return 0

if __name__ == "__main__":
    raise SystemExit(scan())
