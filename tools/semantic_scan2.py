#!/usr/bin/env python3
"""P13 wave-2 semantic shapes (CoyStan/lexifina classes):
- duty-vs-prohibition: same verb phrase under shall / shall not in one provision
- two-figures-one-duty: two different day-counts for one duty in a paragraph
- empty date windows: on/after DATE ... before/until DATE(earlier)
- reversed ranges: more than X but less than Y (X>=Y), nor-variants
- conversions: number + parenthetical converted number in another unit
Candidates only; agent reading required before any promotion.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]
MONTHS = {m: i+1 for i, m in enumerate(["january","february","march","april","may","june","july","august",
                                       "september","october","november","december"])}
def texts():
    for law in LAWS:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            yield law, s["unit_key"], (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")

def main():
    ALL = list(texts())
    cands = []
    # duty vs prohibition: same leading verb phrase
    shall_re = re.compile(r"\bshall\s+(?:not\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,3})", re.I)
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        pos, neg = {}, {}
        for m in shall_re.finditer(flat):
            phrase = m.group(1).lower()
            is_neg = "not " in flat[m.start():m.start()+12].lower()
            (neg if is_neg else pos).setdefault(phrase, m.group(0))
        for phrase in pos.keys() & neg.keys():
            cands.append({"kind": "duty-vs-prohibition", "law": law, "unit": unit,
                          "quote": phrase, "pos": pos[phrase][:80], "neg": neg[phrase][:80]})
    # two day-counts in one paragraph
    days_re = re.compile(r"within\s+(?:a\s+period\s+of\s+)?(\d+|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|thirty|sixty|ninety)\s+days", re.I)
    wordn = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"fifteen":15,"thirty":30,"sixty":60,"ninety":90}
    for law, unit, text in ALL:
        for para in re.split(r"\n\s*\n", text):
            vals = []
            for m in days_re.finditer(para):
                v = m.group(1).lower()
                vals.append(int(v) if v.isdigit() else wordn.get(v))
            vals = [v for v in vals if v]
            if len(set(vals)) > 1:
                cands.append({"kind": "two-figures-one-duty", "law": law, "unit": unit,
                              "quote": para.replace("\n", " ")[:260], "values": sorted(set(vals))})
    # empty date windows
    date_re = r"((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s*\d{4})"
    win_re = re.compile(r"(?:on or after|from|after)\s+" + date_re + r"[^.]{0,120}?(?:before|until|prior to)\s+" + date_re, re.I)
    def parse_d(s):
        m = re.match(r"(\w+)\s+(\d{1,2}),\s*(\d{4})", s)
        return (int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2)))
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        for m in win_re.finditer(flat):
            if parse_d(m.group(1)) >= parse_d(m.group(2)):
                cands.append({"kind": "empty-date-window", "law": law, "unit": unit,
                              "quote": m.group(0)[:220], "window": [m.group(1), m.group(2)]})
    # reversed ranges (nor-variants + more-than/less-than)
    rev_re = re.compile(r"(?:more|greater|higher)\s+than\s+([\d,]+(?:\.\d+)?)[^.]{0,80}?(?:less|lower|fewer)\s+than\s+([\d,]+(?:\.\d+)?)", re.I)
    for law, unit, text in ALL:
        flat = re.sub(r"\s+", " ", text)
        for m in rev_re.finditer(flat):
            lo = float(m.group(1).replace(",", "")); hi = float(m.group(2).replace(",", ""))
            if lo >= hi:
                cands.append({"kind": "reversed-range", "law": law, "unit": unit,
                              "quote": m.group(0)[:200], "lo": lo, "hi": hi})
    # conversions: number (number+unit) pairs
    conv_re = re.compile(r"([\d,]+(?:\.\d+)?)\s*(mm|cm|inches|inch|in|kg|grams?|lbs?|pounds?|meters?|kilometers?|pesos?)\s*\(\s*([\d,]+(?:\.\d+)?)\s*(mm|cm|inches|inch|in|kg|grams?|lbs?|pounds?|meters?|kilometers?|pesos?)\s*\)", re.I)
    for law, unit, text in ALL:
        for m in conv_re.finditer(text):
            u1, u2 = m.group(2).lower(), m.group(4).lower()
            if u1 == u2: continue
            cands.append({"kind": "conversion-figure", "law": law, "unit": unit,
                          "quote": m.group(0)[:160], "values": [m.group(1), m.group(3)],
                          "units": [u1, u2]})
    out = DATA / "defects" / "semantic-candidates-2.json"
    out.write_text(json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(c["kind"] for c in cands)); print("total", len(cands), "->", out)
    for c in cands[:25]:
        print("-", c["kind"], c["law"], c["unit"], "|", str(c.get("quote"))[:130])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
