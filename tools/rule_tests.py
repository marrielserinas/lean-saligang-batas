#!/usr/bin/env python3
"""Golden regression tests for tools/rulelib.py (accuracy gate).
Positives = confirmed figure conflicts (decisions.json, verified vs
official texts). Negatives = judged extractor errors from waves 1-3
(agent-read). Every case must classify as expected or this exits 1.
Report: data/defects/rule-precision.json (per-function pass rates).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rulelib import parse_amount_phrase, parse_numeral, parse_spelled_number, clause_polarity, parse_range

results = {"figure": [0, 0], "spelled": [0, 0], "numeral": [0, 0], "polarity": [0, 0], "range": [0, 0]}
def check(bucket, name, got, want):
    results[bucket][1] += 1
    ok = got == want
    if ok: results[bucket][0] += 1
    else: print(f"FAIL {bucket}: {name} got={got!r} want={want!r}")
    return ok

# --- figure conflicts (positives: differ) ---
FIG_POS = [
 ("His income benefit shall not be less than twenty-six pesos (726)", True),
 ("The sum of Nine Hundred Thousand Pesos (P9,000)", True),
 ("Five Million Pesos (P5,000.00)", True),
 ("ten million pesos (P10,000.00)", True),
 ("Ten Billion Pesos (P10,000,000.00)", True),
 ("Fifty Million Pesos (P50,000.00)", True),
 ("one thousand pesos (P10,000.00)", True),
 ("not less than ten million pesos (P10,000,00)", True),
 ("not more than fifty thousand pesos (P50,00)", True),
 ("not exceeding ten thousand pesos (P1,000.00)", True),
 ("Two billion pesos (P2,000,000.00)", True),
 ("Ten million pesos (P10,0000,000.00)", True),
 ("One billion pesos (10,000,000,000.00)", True),
 ("Five million pesos (P5,000,000,000.00)", True),
 ("One million pesos (P1,000,000,000.00)", True),
 ("One hundred million pesos (P1,000,000,000)", True),
 ("Five billion pesos (P5,000,000,00)", True),
 ("Fifty-two pesos (P59.00)", True),
 ("Five hundred million pesos (P500,000.00)", True),
 ("Three Hundred Million Pesos (P300,00,000)", True),
 ("Five thousand pesos (P15,000.00)", True),
]
# --- figure agreements (negatives: no mismatch) ---
FIG_NEG = [
 ("equivalent to one million five hundred thousand pesos (P1,500,000)", False),
 ("at least Two million five hundred thousand pesos (P2,500,000.00)", False),
 ("capital shall be Two and One Half Billion Pesos (P2,500,000,000.00)", False),
 ("shall pay a fine of two hundred pesos (P200,00)", False),
 ("of One hundred million pesos (P100,000,000.00)", False),
 ("One hundred thousand pesos (P100,000.00)", False),
 ("Five hundred thousand pesos (P500,000.00)", False),
 ("increased by twenty-five pesos (P 25.00) per day", False),
 ("TWO THOUSAND FIVE HUNDRED PESOS ( P 2,500.00)", False),
 ("shall not be less than twenty-six pesos (P26)", False),
]
for q, want_differ in FIG_POS + FIG_NEG:
    r = parse_amount_phrase(q)
    got = (r is not None and r[0] != r[1])
    check("figure", q[:50], got, want_differ)

# --- spelled numbers ---
for s, want in [("two and one half billion", 2500000000.0), ("one million five hundred thousand", 1500000.0),
                ("nine hundred ninety-nine", 999.0), ("three hundred eighty-seven", 387.0),
                ("twenty-six", 26.0), ("fifty-two", 52.0)]:
    check("spelled", s, parse_spelled_number(s), want)

# --- numerals (decimal comma / grouping) ---
for s, want in [("10,000,00", 10000.0), ("200,00", 200.0), ("300,00,000", 30000000.0),
                ("10,0000,000", 100000000.0), ("2,500,000,000.00", 2500000000.0), ("59.00", 59.0)]:
    check("numeral", s, parse_numeral(s), want)

# --- polarity (wave-2/typed golden negatives + art-133 artifact) ---
p = clause_polarity("No employer shall discriminate against any woman with respect to terms and conditions of employment on account of her sex.")
check("polarity", "art133 negated", (p[2], p[3].startswith("discriminate")) if p else None, (True, True))
p = clause_polarity("If the offender shall not have attained his purpose, the penalty lower by two degrees shall be imposed.")
check("polarity", "art282 conditional", p[4] if p else None, True)
p = clause_polarity("Authority and responsibility shall apply to all authorized activities whether inside or outside the premises.")
check("polarity", "art218 authority", (p[0], p[2]) if p else None, ("authority and responsibility", False))
p = clause_polarity("The respective liabilities of those referred to in the preceding paragraph shall not apply if it is proved that they exercised the proper diligence.")
check("polarity", "art218 liabilities neg+cond", (p[2], p[4]) if p else None, (True, True))

# --- ranges ---
r = parse_range("which shall be not more than 250 and not less than 25 kilometers from the place designated")
check("range", "art087 valid range lo<hi", (r[0] < r[1]) if r else None, True)
r = parse_range("a fine of not less than five thousand pesos but not more than one thousand pesos")
check("range", "synthetic reversed spelled", (r[0] > r[1]) if r else None, True)
r = parse_range("not less than two hundred pesos but not more than six thousand pesos")
check("range", "synthetic valid spelled", (r[0] < r[1]) if r else None, True)

report = {k: {"passed": v[0], "total": v[1], "rate": (v[0]/v[1] if v[1] else None)} for k, v in results.items()}
out = Path(__file__).resolve().parent.parent / "data" / "defects" / "rule-precision.json"
out.write_text(json.dumps({"functions": report, "note": "golden cases from waves 1-3 judged candidates (decisions.json); synthetic range cases labeled synthetic in test names"}, indent=1) + "\n", encoding="utf-8")
print(json.dumps(report, indent=1))
fails = sum(v[1]-v[0] for v in results.values())
print("TOTAL FAILS:", fails)
sys.exit(1 if fails else 0)
