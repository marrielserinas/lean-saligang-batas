#!/usr/bin/env python3
"""Typed rule extraction v2 (P13): ONE RULE PER ACTION CLAUSE.

Clause = segment of a provision split on sentence/clause boundaries
containing a modal (shall/may), a definition verb, or penalty language.
Each rule carries: canonical actor, verb lemma, object, condition/
exception spans, amounts/deadlines, references, voice (active/by-agent),
UTF-8 byte span, and source (as-made data/laws path or replayed
data/replay path). Stdlib only, deterministic output ordering.

Matcher v2 groups by (law, canonical actor, verb lemma, object head):
- duty-vs-prohibition (priority: unconditional P1 > overlapping
  conditions P2 > other P3)
- same-duty-two-figures (same unit-kind, differing numeric values)
- conflicting-definition (same quoted term, different definiens)
Candidates ONLY — never confirmed defects (confirmation is the
agent-read + conveyor step, tools/triage.py decisions).

Outputs: data/rules-typed/<law>.json, data/rules-typed/summary.json,
         data/defects/contradiction-candidates-v2.json
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules", "const1987"]
sys.path.insert(0, str(ROOT / "tools"))
from rulelib import parse_spelled_number, parse_numeral

MODAL_RE = re.compile(r"\b(shall|may|must)\b", re.I)
DEF_RE = re.compile(r'"([^"]{2,60})"\s+(means|refers\s+to|shall\s+mean|includes|is\s+understood\s+to\s+mean)', re.I)
COND_RE = re.compile(r"\b(if|except|provided(?:\s+that)?|unless|when|whenever|in\s+case)\b[^,;]{0,90}", re.I)
REF_RE = re.compile(r"(?:Section|Sec\.?|Article|Art\.)\s*\d+(?:\s+of\s+(?:Republic\s+Act|Presidential\s+Decree|Executive\s+Order|Act|RA|PD|EO)\s*(?:No\.?\s*)?\d+|\s+of\s+(?:the\s+)?(?:Civil Code|Labor Code|Revised Penal Code|Local Government Code|Family Code|Administrative Code|1987 Constitution))?", re.I)
AMT_RE = re.compile(r"(?:P|₱)?\s*(\d[\d,]*\.\d{2}|\d[\d,]*)\s*(pesos|percent|%|days|years|months|hours)", re.I)
SPLIT_RE = re.compile(r"(?<=[.;])\s+|;\s*|,\s+(?:and|but)\s+")

LEMMA_EXC = {"be": "be", "has": "have", "is": "be", "are": "be", "was": "be", "were": "be"}
def lemma(w: str) -> str:
    w = w.lower()
    if w in LEMMA_EXC: return LEMMA_EXC[w]
    for suf, rep in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)] + rep
    return w

def segments(text):
    """(char_start, char_end) clause segments with spans."""
    segs = []
    start = 0
    for m in SPLIT_RE.finditer(text):
        if m.start() > start:
            segs.append((start, m.start()))
        start = m.end()
    if start < len(text):
        segs.append((start, len(text)))
    return [(s, e) for s, e in segs if text[s:e].strip()]

def byte_offsets(text):
    offs = [0] * (len(text) + 1)
    b = 0
    for i, ch in enumerate(text):
        offs[i] = b
        b += len(ch.encode('utf-8'))
    offs[len(text)] = b
    return offs

def canonical_actor(prefix: str):
    seg = re.split(r"[.;,]", prefix)[-1].strip().lower()
    toks = [t for t in re.findall(r"[a-z][a-z\-]{1,}", seg)]
    lead = {'the','a','an','and','or','to','it','he','she','they','any','such','no','each','every','all'}
    while toks and toks[0] in lead:
        toks.pop(0)
    toks = [t for t in toks if t not in ('shall','may','must','is','are','was','were','be','been','being')]
    return ' '.join(toks[-3:])

def parse_clause(law, unit, src, text, cs, ce, offs):
    seg = text[cs:ce]
    low = seg.lower()
    kinds = []
    dm = DEF_RE.search(seg)
    if dm: kinds.append("definition")
    if re.search(r"\bpunished\b|\bpenalty\b|\bimprisonment\b|\bfine\b", low): kinds.append("penalty")
    mm = MODAL_RE.search(seg)
    if mm:
        modal = mm.group(1).lower()
        after = seg[mm.end():]
        neg = bool(re.match(r"\s+(not|never)\b", after.lower()))
        before = seg[:mm.start()]
        if not neg and modal == 'shall' and re.search(r"\bno\s+(?:[a-z][a-z\-]+\s+){0,3}$", before.strip().lower() + ' '):
            neg = True
        if modal == 'shall':
            kinds.append("prohibition" if neg else "duty")
        elif modal == 'may':
            kinds.append("prohibition" if neg else "permission")
        else:
            kinds.append("prohibition" if neg else "duty")
        verb_words = re.findall(r"[A-Za-z][A-Za-z\-]*", after)
        verb_raw = verb_words[0] if verb_words else ""
        # passive: modal + be + participle (+ by agent)
        passive = bool(re.match(r"\s+(?:not\s+)?be\s+[a-z]+(?:ed|en)\b", after.lower()))
        by_agent = None
        if passive:
            bm = re.search(r"\bby\s+([a-z][a-z\-]*(?:\s+[a-z][a-z\-]*){0,3})", after.lower())
            by_agent = bm.group(1) if bm else None
        actor = canonical_actor(before)
        # object: words after verb phrase until preposition/end (max 5)
        rest = verb_words[1:6]
        obj_tokens = []
        for w in rest:
            if w.lower() in ('of','for','to','in','on','against','by','with','from','under'):
                break
            obj_tokens.append(w.lower())
        obj = ' '.join(obj_tokens)
        conditions = [{"kind": c.group(1).lower().split()[0], "text": c.group(0)[:90]}
                      for c in COND_RE.finditer(seg)]
        amounts = []
        for am in AMT_RE.finditer(seg):
            v = parse_numeral(am.group(1))
            if v is not None:
                amounts.append({"value": v, "unit": am.group(2).lower()})
        refs = [r.group(0) for r in REF_RE.finditer(seg)]
        return {"law": law, "unit": unit, "source": src, "span_start": offs[cs], "span_end": offs[ce],
                "kinds": sorted(set(kinds)), "actor": actor, "actor_head": actor.split()[-1] if actor else "",
                "modal": modal, "negated": neg, "verb_raw": verb_raw, "verb_lemma": lemma(verb_raw),
                "object": obj, "object_head": obj_tokens[0] if obj_tokens else "",
                "voice": "passive" if passive else "active", "by_agent": by_agent,
                "conditions": conditions, "conditional": bool(conditions),
                "amounts": amounts, "references": refs, "quote": seg.strip()[:320]}
    if dm:
        return {"law": law, "unit": unit, "source": src, "span_start": offs[cs], "span_end": offs[ce],
                "kinds": ["definition"], "term": dm.group(1).strip().lower(),
                "actor": canonical_actor(seg[:dm.start()]), "actor_head": "",
                "modal": None, "negated": False, "verb_raw": dm.group(2), "verb_lemma": lemma(dm.group(2).split()[0]),
                "object": "", "object_head": "", "voice": "active", "by_agent": None,
                "conditions": [], "conditional": False, "amounts": [], "references": [],
                "quote": seg.strip()[:320]}
    if "penalty" in kinds:
        return {"law": law, "unit": unit, "source": src, "span_start": offs[cs], "span_end": offs[ce],
                "kinds": sorted(set(kinds)), "actor": "", "actor_head": "", "modal": None, "negated": False,
                "verb_raw": "", "verb_lemma": "", "object": "", "object_head": "",
                "voice": "active", "by_agent": None, "conditions": [], "conditional": False,
                "amounts": [], "references": [], "quote": seg.strip()[:320]}
    return None

def load(law):
    secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
    out = {}
    for s in secs:
        out[s["unit_key"]] = ((DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace"),
                              f"data/laws/{law}/{s['file']}")
    rp = DATA / "replay" / law
    if rp.exists():
        for f in rp.glob("*.txt"):
            if f.stem in out:
                out[f.stem] = (f.read_text(encoding="utf-8", errors="replace"), f"data/replay/{law}/{f.name}")
    return out

def extract():
    outdir = DATA / "rules-typed"; outdir.mkdir(parents=True, exist_ok=True)
    all_rules = []
    summary = {}
    for law in LAWS:
        units = load(law)
        rules = []
        for unit in sorted(units):
            text, src = units[unit]
            offs = byte_offsets(text)
            for cs, ce in segments(text):
                r = parse_clause(law, unit, src, text, cs, ce, offs)
                if r: rules.append(r)
        rules.sort(key=lambda r: (r["unit"], r["span_start"]))
        (outdir / f"{law}.json").write_text(json.dumps(rules, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        summary[law] = len(rules)
        all_rules += rules
        print(law, len(rules), flush=True)
    return all_rules, summary

def match(all_rules):
    cands = []
    by_doc = defaultdict(list)
    by_def = defaultdict(list)
    for r in all_rules:
        if r["kinds"] == ["definition"] and r.get("term"):
            by_def[(r["law"], r["term"])].append(r)
        if r["verb_lemma"] and r["actor"]:
            by_doc[(r["law"], r["actor"], r["verb_lemma"], r["object_head"])].append(r)
    for (law, actor, verb, objh), rs in sorted(by_doc.items()):
        if len(rs) < 2: continue
        units = {r["unit"] for r in rs}
        if len(units) < 2: continue
        kinds = set(k for r in rs for k in r["kinds"])
        def prio(r):
            return 3 if isinstance(r.get("conditions"), list) and r["conditions"] else 1
        # duty vs prohibition
        if "duty" in kinds and "prohibition" in kinds:
            uncond = [r for r in rs if not r["conditional"]]
            p = 1 if any(not r["conditional"] for r in rs if "duty" in r["kinds"]) and \
                       any(not r["conditional"] for r in rs if "prohibition" in r["kinds"]) else 3
            cands.append({"kind": "clause-duty-vs-prohibition", "law": law, "actor": actor, "verb_lemma": verb,
                          "priority": p,
                          "rules": [{"unit": r["unit"], "kinds": r["kinds"], "conditional": r["conditional"], "quote": r["quote"]} for r in rs[:4]]})
        elif ("duty" in kinds or "permission" in kinds):
            by_unit_kind = {}
            for r in rs:
                for a in r["amounts"]:
                    by_unit_kind.setdefault(a["unit"], {}).setdefault(r["unit"], set()).add(a["value"])
            for unit_kind, per in by_unit_kind.items():
                vals = set().union(*per.values()) if per else set()
                if len(vals) > 1:
                    cands.append({"kind": "clause-same-duty-two-figures", "law": law, "actor": actor,
                                  "verb_lemma": verb, "unit_kind": unit_kind, "values": sorted(vals),
                                  "priority": 2,
                                  "rules": [{"unit": r["unit"], "kinds": r["kinds"], "quote": r["quote"]} for r in rs[:4]]})
    for (law, term), rs in sorted(by_def.items()):
        if len(rs) < 2: continue
        defs = {re.sub(r"\s+", " ", r["quote"])[:120] for r in rs}
        if len(defs) > 1:
            cands.append({"kind": "clause-conflicting-definition", "law": law, "term": term, "priority": 2,
                          "rules": [{"unit": r["unit"], "kinds": r["kinds"], "quote": r["quote"]} for r in rs[:4]]})
    cands.sort(key=lambda c: (c.get("priority", 9), c["kind"], c["law"]))
    return cands

def main():
    all_rules, summary = extract()
    cands = match(all_rules)
    (DATA / "defects" / "contradiction-candidates-v2.json").write_text(
        json.dumps(cands, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    from collections import Counter
    summ = {"per_law_rules": summary, "total_rules": len(all_rules),
            "kinds": dict(Counter(k for r in all_rules for k in r["kinds"])),
            "candidates": len(cands), "candidate_kinds": dict(Counter(c["kind"] for c in cands)),
            "candidate_priorities": dict(Counter(str(c.get("priority")) for c in cands))}
    (DATA / "rules-typed" / "summary.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, indent=1))
    for c in cands[:20]:
        print("-", c["kind"], "P" + str(c.get("priority")), c["law"], c.get("actor") or c.get("term"), "|", c.get("verb_lemma", ""))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
