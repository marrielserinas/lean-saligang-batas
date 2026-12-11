#!/usr/bin/env python3
"""Full-prose computational audit (P13 wave-9):
RPC Arts. 264-367: extract every penalty (degree, period-range, fine)
per article; verify ranges ordered on the Art.27/70 ladder and fine
classes against Art. 26 thresholds (afflictive >6000, correctional
200..6000, light <200). Deviations listed for full reading.
PD 442 Arts. 84-164: extract numeric limit ranges (digit+spelled)
lo>hi per article; same-article duplicate limits listed.
Output: data/defects/full-audit-deviations.json + per-article log summary.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(r'C:\Users\Mark\documents\code\lean-saligang-batas')
sys.path.insert(0, str(ROOT / 'tools'))
from apply_amendments import word_number

def load(law):
    secs = json.loads((ROOT / f'data/laws/{law}/sections.json').read_text(encoding='utf-8'))
    return [(s['unit_key'], re.sub(r'\s+', ' ', (ROOT / 'data/laws' / law / s['file']).read_text(encoding='utf-8', errors='replace'))) for s in secs]

DEGREES = ['death', 'reclusion perpetua', 'reclusion temporal', 'prision mayor',
           'prision correccional', 'arresto mayor', 'arresto menor']
PERIOD = {'minimum': 0, 'medium': 1, 'maximum': 2}
def rank(degree, period_word):
    # severity increases with (len-1-index): death highest
    return (len(DEGREES) - 1 - DEGREES.index(degree)) * 3 + PERIOD.get(period_word, 1)

def audit_rpc():
    devs = []
    checked = 0
    mentions = 0
    for unit, t in load('act3815'):
        art = int(unit.split('-')[1])
        if not (264 <= art <= 367): continue
        checked += 1
        low = t.lower()
        # range mentions: "X in its A period to Y in its B period" / "X in its A and B periods" / single
        for m in re.finditer(r"(reclusion temporal|reclusion perpetua|prision mayor|prision correccional|arresto mayor|arresto menor)\s+in its\s+(minimum|medium|maximum)(?:\s+and\s+(minimum|medium|maximum))?(?:\s+periods?|\s+period)?(?:\s+to\s+(reclusion temporal|reclusion perpetua|prision mayor|prision correccional|arresto mayor|arresto menor)\s+in its\s+(minimum|medium|maximum)(?:\s+periods?)?)?", low):
            mentions += 1
            d1, p1, p2, d2, p3 = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
            if d2:
                if rank(d1, p1) > rank(d2, p3):
                    devs.append({'kind': 'rpc-range-inverted', 'unit': unit, 'quote': m.group(0)[:160],
                                 'rank_from': rank(d1, p1), 'rank_to': rank(d2, p3)})
            elif p2 and PERIOD[p2] < PERIOD[p1]:
                devs.append({'kind': 'rpc-period-order', 'unit': unit, 'quote': m.group(0)[:160]})
        # fine class vs degree class (Art. 26 thresholds)
        for m in re.finditer(r"(prision mayor|reclusion temporal|prision correccional|arresto mayor|arresto menor)[^.]{0,120}?fine[^.]{0,80}?(\d[\d,]*)\s*(?:pesos)?", low):
            deg, fine = m.group(1), int(m.group(2).replace(',', ''))
            if fine > 6000 and deg in ('prision correccional', 'arresto mayor', 'arresto menor'):
                devs.append({'kind': 'rpc-fine-class', 'unit': unit, 'quote': m.group(0)[:200],
                             'degree': deg, 'fine_max': fine})
            if fine < 200 and deg in ('reclusion temporal', 'prision mayor'):
                devs.append({'kind': 'rpc-fine-class-low', 'unit': unit, 'quote': m.group(0)[:200],
                             'degree': deg, 'fine_max': fine})
    print(f'RPC 264-367: {checked} articles, {mentions} penalty mentions, {len(devs)} deviations')
    return devs

NUM = r"(\d[\d,]*(?:\.\d+)?|[a-z][a-z\- ]{2,40}?)"
def numval(s):
    s = s.strip().lower()
    if re.fullmatch(r"[\d,]+(?:\.\d+)?", s):
        return float(s.replace(',', ''))
    v = word_number(s)
    return float(v) if v else None

def audit_pd442():
    devs = []
    checked = 0
    rng_re = re.compile(r"(?:not less than|at least|minimum of?|no less than)\s+" + NUM + r"\s*(pesos|percent|%|days|years|hours|months)?[^.]{0,140}?(?:not more than|not exceeding|no more than|maximum of?|up\s+to)\s+" + NUM + r"\s*(pesos|percent|%|days|years|hours|months)?", re.I)
    for unit, t in load('pd442'):
        art = int(unit.split('-')[1])
        if not (84 <= art <= 164): continue
        checked += 1
        for m in rng_re.finditer(t):
            lo, hi = numval(m.group(1)), numval(m.group(3))
            u1, u2 = (m.group(2) or ''), (m.group(4) or '')
            if lo is not None and hi is not None and (not u1 or not u2 or u1.lower() == u2.lower()) and lo > hi:
                devs.append({'kind': 'pd442-range-reversed', 'unit': unit, 'quote': m.group(0)[:200], 'lo': lo, 'hi': hi})
        # same-article duplicate hour/day limits with different values (context window per number)
        hits = {}
        for m in re.finditer(r"(\d+)\s*(hours|hour|days|day)\b", t.lower()):
            ctx = t[max(0, m.start()-60):m.start()].lower()
            key = m.group(2)
            hits.setdefault(key, set()).add(int(m.group(1)))
        for k, vals in hits.items():
            if len(vals) > 1 and k in ('hours', 'hour'):
                devs.append({'kind': 'pd442-hours-multiple', 'unit': unit, 'quote': f'{k} values {sorted(vals)} in one article', 'values': sorted(vals)})
    print(f'PD442 84-164: {checked} articles, {len(devs)} deviations')
    return devs

def main():
    devs = audit_rpc() + audit_pd442()
    (ROOT / 'data/defects/full-audit-deviations.json').write_text(json.dumps(devs, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    for d in devs[:30]:
        print('-', d['kind'], d['unit'], '|', str(d.get('quote'))[:160])
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
