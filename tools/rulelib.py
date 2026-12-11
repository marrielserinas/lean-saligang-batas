#!/usr/bin/env python3
"""Grammar-aware parsing primitives for logical-error detectors (P13 accuracy).

Single source of truth for: number parsing (spelled/digit/decimal-comma),
amount-phrase parsing (words + parenthesised numeral), clause polarity
(actor/modal/negation/condition), numeric range extraction with units.
Scanners should import from here instead of re-implementing regexes;
tools/rule_tests.py pins behavior against the judged golden set.
"""
import re

ONES = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
        "ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
        "seventeen":17,"eighteen":18,"nineteen":19,"zero":0}
TENS = {"twenty":20,"thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,"ninety":90}
SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000, "billion": 1000000000}

def parse_spelled_number(s: str):
    """Spelled-out number phrase -> float or None. Handles scales and
    'two and one half billion' (=2.5e9). Tokens must fully parse."""
    low = s.lower()
    m = re.match(r"\s*(.+?)\s+and\s+one\s+half\s+(hundred|thousand|million|billion)\s*$", low)
    if m:
        base = parse_spelled_number(m.group(1))
        if base is not None:
            return (base + 0.5) * SCALES[m.group(2)]
    toks = []
    for t in re.findall(r"[A-Za-z\-]+", low):
        toks += [x for x in t.strip(',').split('-') if x]
    toks = [t for t in toks if t and t != 'and']
    # strip leading non-number words is caller's job; here strict full parse
    total = 0.0; current = 0.0; last_scale = 1
    half_pending = False
    for t in toks:
        if t in ONES: current += ONES[t]
        elif t in TENS: current += TENS[t]
        elif t == 'half':
            half_pending = True
        elif t in SCALES:
            scale = SCALES[t]
            if half_pending:
                current += 0.5
                half_pending = False
            if t == 'hundred':
                current = (current or 1) * 100
            else:
                total += (current or 1) * scale
                current = 0
            last_scale = scale
        else:
            return None
    return total + current or None

def parse_numeral(s: str):
    """Digit string -> float. Decimal comma (last group 2 digits, e.g.
    '10,000,00', '200,00') parses as decimal point; otherwise commas are
    thousands grouping (malformed groupings still strip to digits)."""
    s = s.strip().replace(' ', '')
    if re.fullmatch(r"\d{1,3}(,\d{3})*,\d{2}", s):
        head, tail = s.rsplit(',', 1)
        return float(head.replace(',', '') + '.' + tail)
    if re.fullmatch(r"\d[\d,]*\.\d+", s):
        intpart, frac = s.rsplit('.', 1)
        return float(intpart.replace(',', '') + '.' + frac)
    if re.fullmatch(r"\d[\d,]*", s):
        return float(s.replace(',', ''))
    return None

def _suffix_number_value(tokens):
    """Longest suffix of tokens that fully parses as a number, with the
    truncation guard: token before suffix must not be a scale word."""
    for k in range(len(tokens)):
        v = parse_spelled_number(' '.join(tokens[k:]))
        if v is not None:
            if k > 0 and tokens[k-1] in SCALES:
                continue
            return v
    return None

AMOUNT_RE = re.compile(r"\((?:P|₱|PHP)?\s*([\d,]+(?:\.\d+)?)\)")

def parse_amount_phrase(sentence: str):
    """Find '<words> pesos (<numeral>)' in a sentence -> (words_value, numeral_value, raw) or None.
    Sentence-window based: takes the last parenthesised numeral and the
    spelled phrase immediately before 'pesos'."""
    m = AMOUNT_RE.search(sentence)
    if not m: return None
    before = sentence[:m.start()]
    pm = re.search(r"(pesos?)\s*$", before.strip(), re.I)
    if not pm: return None
    words_part = before[:pm.start()]
    toks = [t.strip(',') for t in re.findall(r"[A-Za-z\-]+", words_part.lower())]
    while toks and toks[-1] in ('peso', 'pesos'):
        toks.pop()
    wv = _suffix_number_value(toks)
    nv = parse_numeral(m.group(1))
    if wv is None or nv is None: return None
    return (wv, nv, m.group(0))

COND_RE = re.compile(r"\b(if|except|provided|unless|when|whenever|in case)\b", re.I)

def clause_polarity(sentence: str):
    """(actor, modal, negated, verb_phrase, conditional) for the first
    shall/may clause, or None. Negation: 'shall not', 'may not',
    'shall never', or leading 'No <actor> shall/may'."""
    low = sentence.lower()
    m = re.search(r"\bshall\s+(not\s+|never\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,3})", low)
    modal = 'shall'
    if not m:
        m = re.search(r"\bmay\s+(not\s+)?([a-z][a-z\-]{2,}(?:\s+[a-z][a-z\-]{2,}){0,3})", low)
        modal = 'may'
    if not m: return None
    negated = bool(m.group(1))
    before = low[:m.start()]
    # 'No employer shall discriminate' pattern: 'no' shortly before modal
    if not negated and re.search(r"\bno\s+(?:[a-z][a-z\-]+\s+){0,3}$", before.strip() + ' ') and 'shall' in low[m.start():m.start()+8]:
        negated = True
    actor = actor_of(sentence[:m.start()])
    verb = m.group(2).strip()
    return (actor, modal, negated, verb, bool(COND_RE.search(sentence)))

def actor_of(prefix: str):
    seg = re.split(r"[.;,]", prefix)[-1].strip().lower()
    toks = [t for t in re.findall(r"[a-z][a-z\-]{1,}", seg)]
    stop_lead = {'the','a','an','and','or','to','it','he','she','they','any','such','no'}
    while toks and toks[0] in stop_lead:
        toks.pop(0)
    content = [t for t in toks if t not in ('shall', 'may', 'must', 'is', 'are', 'was', 'were', 'be', 'been')]
    return ' '.join(content[-3:])

RANGE_RE = re.compile(
    r"(?:not\s+)?(?:less|lower|fewer)\s+than\s+(\d[\d,]*\.\d+|\d[\d,]*|[A-Za-z][A-Za-z\- ]{2,40}?)\s*(pesos|percent|%|days|years|months|hours)?"
    r"[^.]{0,140}?(?:not\s+)?(?:more|greater|higher)\s+than\s+(\d[\d,]*\.\d+|\d[\d,]*|[A-Za-z][A-Za-z\- ]{2,40}?)\s*(pesos|percent|%|days|years|months|hours)?", re.I)

def _num(tok):
    tok = tok.strip()
    if re.fullmatch(r"[\d,]+(?:\.\d+)?", tok):
        return parse_numeral(tok)
    v = _suffix_number_value([t.strip(',') for t in re.findall(r"[A-Za-z\-]+", tok.lower())])
    return v

RANGE_RE2 = re.compile(
    r"(?:not\s+)?(?:more|greater|higher)\s+than\s+(\d[\d,]*\.\d+|\d[\d,]*|[A-Za-z][A-Za-z\- ]{2,40}?)\s*(pesos|percent|%|days|years|months|hours|kilometers)?"
    r"[^.]{0,140}?(?:not\s+)?(?:less|lower|fewer)\s+than\s+(\d[\d,]*\.\d+|\d[\d,]*|[A-Za-z][A-Za-z\- ]{2,40}?)\s*(pesos|percent|%|days|years|months|hours|kilometers)?", re.I)

def parse_range(sentence: str):
    """(lo, hi, unit) from 'not less than X ... not more than Y' (either
    order) in one sentence, with unit agreement required when both stated."""
    m = RANGE_RE.search(sentence)
    if m:
        lo, hi = _num(m.group(1)), _num(m.group(3))
        u1, u2 = (m.group(2) or '').lower(), (m.group(4) or '').lower()
        if lo is None or hi is None: return None
        if u1 and u2 and u1 != u2 and not (u1 == '%' or u2 == '%'):
            return None
        return (lo, hi, u1 or u2)
    m = RANGE_RE2.search(sentence)
    if not m: return None
    hi, lo = _num(m.group(1)), _num(m.group(3))
    u1, u2 = (m.group(2) or '').lower(), (m.group(4) or '').lower()
    if lo is None or hi is None: return None
    if u1 and u2 and u1 != u2 and not (u1 == '%' or u2 == '%'):
        return None
    return (lo, hi, u1 or u2)
