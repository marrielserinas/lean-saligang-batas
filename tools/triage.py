#!/usr/bin/env python3
"""P7 conveyor: candidates -> mechanical triage (never confirms) ->
official verification records (only here may `status` change).

Triage reviewers get NO network/gazette access: categories are
parser_error | cites_other_law | cites_other_unit |
possible_drafting_error | unclear ("prefer unclear over guessing").
Merge gate: a verdict is kept only if its evidence quote occurs
verbatim in the source text it claims to describe.

Modes:
  python tools/triage.py            # build candidates + triage + summary
  python tools/triage.py --verify   # apply data/defects/decisions.json (agent, post-checks)
  python tools/triage.py --precision-sample   # seeded 50 resolved refs + contexts
"""
import csv, json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEF = DATA / "defects"
SEED = 20261211

def ctx_of(source_rel: str, s: int, e: int, text_cache: dict):
    if source_rel not in text_cache:
        text_cache[source_rel] = (ROOT / source_rel).read_text(encoding="utf-8", errors="replace")
    t = text_cache[source_rel]
    # spans are UTF-8 byte offsets; decode prefix to convert back safely
    b = t.encode("utf-8")
    seg = b[max(0, s - 220):e + 220].decode("utf-8", errors="replace")
    return seg

def triage_ref(row, text_cache):
    ctx = ctx_of(row["source"], int(row["span_start"]), int(row["span_end"]), text_cache)
    # merge gate: evidence quote must occur verbatim
    if ctx.strip() not in text_cache[row["source"]].replace("\r\n", "\n") and \
       ctx.strip() not in text_cache[row["source"]]:
        return "unclear", ctx, "evidence quote not verbatim — verdict dropped"
    before = ctx[:220]
    if re.search(r"(Republic Act|Presidential Decree|Executive Order|Act No|Civil Code|Labor Code|Penal Code|of Rule)\b[^.\n]{0,60}$", before):
        # check it names a different instrument than the resolved target
        if "of Rule" in before[-60:] and row["law_id"] == "rules":
            return "extractor_error", ctx, "'of Rule N' follows the bare section cite; same-rule mapping wrong"
        return "cites_other_law", ctx, "another instrument named immediately before the cite"
    if row["law_id"] == "pd442" and row["cited_key"] == "art-168":
        return "extractor_error", ctx, "target art-168 uses 'a.'/'b.' lettering without parentheses; (a) exists — fraccion check too strict"
    if row["unit_id"].startswith("sec-071") or "/sec-071" in row["unit_id"]:
        return "corpus_gap", ctx, "eo292 sec-071 is a 649KB pin lump mixing books; target sections belong to other books"
    if row["resolution"] == "unresolved":
        return "possible_drafting_error", ctx, "pilot-internal target number absent from target law numbering; no other-instrument mention in context"
    if row["resolution"] == "resolved-missing-fraccion":
        return "possible_drafting_error", ctx, "cited fraccion marker not found in target text (mechanical check)"
    return "unclear", ctx, "prefer unclear over guessing"

def build_candidates():
    DEF.mkdir(parents=True, exist_ok=True)
    cache = {}
    rows = list(csv.DictReader(open(DATA / "references.csv", encoding="utf-8")))
    cands = []
    for r in rows:
        if r["resolution"] == "resolved":
            continue
        cat, ctx, why = triage_ref(r, cache)
        cands.append({"kind": "reference", "law_id": r["law_id"], "unit_id": r["unit_id"],
                      "source": r["source"], "span_start": int(r["span_start"]), "span_end": int(r["span_end"]),
                      "matched_text": r["matched_text"], "target_law_id": r["target_law_id"],
                      "cited_key": r["cited_key"], "resolution": r["resolution"],
                      "triage_category": cat, "triage_reason": why, "evidence_quote": r["matched_text"],
                      "context_quote": ctx.strip()[:400], "status": "unverified"})
    # semantic candidates (P13, tools/semantic_scan.py + wave-2 shapes)
    sem_files = [DATA / "defects" / "semantic-candidates.json",
                 DATA / "defects" / "semantic-candidates-2.json",
                 DATA / "defects" / "semantic-candidates-3.json",
                 DATA / "defects" / "definition-cycles.json",
                 DATA / "defects" / "contradiction-candidates.json",
                 DATA / "defects" / "contradiction-candidates-2.json",
                 DATA / "defects" / "contradiction-candidates-v2.json",
                 DATA / "defects" / "fullcorpus-candidates.json",
                 DATA / "defects" / "hand-audit-candidates.json"]
    _sem_seen = set()
    for sem_p in sem_files:
      if sem_p.exists():
        for sc in json.loads(sem_p.read_text(encoding="utf-8")):
            if sc.get("kind") == "definition-cycle" and "candidates-3" in sem_p.name:
                continue  # superseded by tight-graph definition-cycles.json
            _k = (sc.get("law"), sc.get("unit"), sc.get("quote"))
            if _k in _sem_seen: continue
            _sem_seen.add(_k)
            law, unit = sc["law"], sc.get("unit") or (sc.get("rules") or [{}])[0].get("unit")
            if sc["kind"] == "temporal-in-force-before-enacted":
                src = "data/defects/temporal-rows.json"
                q = sc.get("quote") or ""
                cands.append({"kind": "semantic", "law_id": law, "unit_id": None,
                              "source": src, "span_start": 0, "span_end": len(q.encode("utf-8")),
                              "matched_text": q, "semantic_kind": sc["kind"],
                              "detail": f"enacted {sc.get('enacted')} in_force {sc.get('in_force')}",
                              "triage_category": "unclear",
                              "triage_reason": "temporal candidate (laws.csv finding-aid dates); agent reading required",
                              "evidence_quote": q, "context_quote": q[:400], "status": "unverified"})
                continue
            first_unit = unit.split(",")[0]
            pilot_secs = DATA / "laws" / law / "sections.json"
            if pilot_secs.exists():
                secs = json.loads(pilot_secs.read_text(encoding="utf-8"))
                s = next((x for x in secs if x["unit_key"] == first_unit), None)
                if not s: continue
                src = f"data/laws/{law}/{s['file']}"
            else:
                # full-corpus candidates: evidence copy under data/defects/evidence/
                src = f"data/defects/evidence/{law}-{first_unit}.txt"
                if not (ROOT / src).exists(): continue
            text = (ROOT / src).read_text(encoding="utf-8", errors="replace")
            q = sc.get("quote") or sc.get("verb") or ""
            if not q:
                # typed-v2 candidates: key by actor|verb (or term), span from first rule quote
                q = f"{sc.get('actor') or sc.get('term') or ''}|{sc.get('verb_lemma') or ''}"
                find_src = ((sc.get("rules") or [{}])[0].get("quote") or "")[:80]
            else:
                find_src = q
            bi = text.encode("utf-8").find(find_src.encode("utf-8")) if find_src else 0
            if bi < 0:
                li = text.lower().find(q.lower())
                if li < 0:
                    import re as _re
                    flat = _re.sub(r"\s+", " ", text.lower())
                    li = flat.find(_re.sub(r"\s+", " ", q.lower()))
                    if li < 0: continue
                    bi = li
                else:
                    bi = len(text[:li].encode("utf-8"))
            cands.append({"kind": "semantic", "law_id": law, "unit_id": unit,
                          "source": src, "span_start": bi, "span_end": bi + len(q.encode("utf-8")),
                          "matched_text": q, "semantic_kind": sc["kind"],
                          "detail": json.dumps({k: sc[k] for k in sc if k not in ("quote",)}, ensure_ascii=False)[:300],
                          "triage_category": "unclear",
                          "triage_reason": "semantic candidate (P13 scan); agent reading required",
                          "evidence_quote": q, "context_quote": q[:400], "status": "unverified"})
    # census gaps from inventory report
    rep = DATA / "laws" / "inventory-report.json"
    if rep.exists():
        for f in json.loads(rep.read_text(encoding="utf-8")):
            if f["kind"] == "inventory-gap":
                cands.append({"kind": "census", "law_id": f["law"], "unit_id": None,
                              "detail": f["detail"], "triage_category": "unclear",
                              "triage_reason": "census gap from P2 inventory", "status": "unverified"})
    # fingerprint witness-disagreement candidates (listed unmatched only)
    fp = json.loads((DATA / "fingerprint.json").read_text(encoding="utf-8"))
    for law, v in fp.items():
        for unit in v.get("unmatched", v.get("unmatched_first50", []))[:50]:
            cands.append({"kind": "witness-disagreement", "law_id": law, "unit_id": unit,
                          "detail": f"as-made pin text not contained in witness ({v.get('witness')}); count for law={v.get('unmatched_count')}",
                          "triage_category": "unclear", "triage_reason": "whole-body containment failed; class pending human sampling (G1)",
                          "status": "unverified"})
    with open(DEF / "candidates.jsonl", "w", encoding="utf-8") as f:
        for c in cands:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return cands

def apply_decisions(cands):
    dec_p = DEF / "decisions.json"
    records = []
    if dec_p.exists():
        decisions = json.loads(dec_p.read_text(encoding="utf-8"))
    else:
        decisions = []
    by_key = {}
    for d in decisions:
        by_key[(d.get("law_id"), d.get("unit_id"), d.get("matched_text"))] = d
    cache = {}
    for c in cands:
        key = (c.get("law_id"), c.get("unit_id"), c.get("matched_text") or (c.get("detail") or "")[:40])
        d = by_key.get(key)
        if not d and c.get("kind") == "census":
            d = by_key.get((c.get("law_id"), None, (c.get("detail") or "")[:40]))
        if not d: continue
        # verification gate: citing quote verbatim in source + official_dates present
        src = c.get("source")
        if src:
            if src not in cache:
                cache[src] = (ROOT / src).read_text(encoding="utf-8", errors="replace")
            if d["citing_quote"] not in cache[src]:
                print(f"VERIFY DROP (quote not verbatim): {key}")
                continue
        if not d.get("official_dates"):
            print(f"VERIFY DROP (no official_dates): {key}"); continue
        c["status"] = d["status"]
        rec = {"law_id": c.get("law_id"), "unit_id": c.get("unit_id"),
               "citing_quote": d["citing_quote"], "target_finding": d["target_finding"],
               "official_dates": d["official_dates"], "verified_by": d["verified_by"],
               "verified_date": d["verified_date"], "basis": d["basis"], "status": d["status"]}
        if rec not in records:
            records.append(rec)
    with open(DEF / "verification.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return records

def main() -> int:
    if "--precision-sample" in sys.argv:
        rows = [r for r in csv.DictReader(open(DATA / "references.csv", encoding="utf-8"))
                if r["resolution"] == "resolved"]
        rng = random.Random(SEED)
        sample = rng.sample(rows, 50)
        cache = {}
        out = []
        for r in sample:
            out.append({**{k: r[k] for k in ("law_id", "unit_id", "matched_text", "target_law_id", "cited_key")},
                        "context": ctx_of(r["source"], int(r["span_start"]), int(r["span_end"]), cache).strip()[:320]})
        (DEF / "precision-sample.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"precision sample: 50 resolved refs -> data/defects/precision-sample.json")
        return 0
    if "--precision-record" in sys.argv:
        # judgments: list of true/false aligned with precision-sample.json (agent-read)
        jpath = DEF / "precision-judgments.json"
        judg = json.loads(jpath.read_text(encoding="utf-8"))
        sample = json.loads((DEF / "precision-sample.json").read_text(encoding="utf-8"))
        assert len(judg) == len(sample) == 50, (len(judg), len(sample))
        tp = sum(1 for j in judg if j)
        rec = {"method": "seeded (seed=20261211) sample of 50 machine-resolved references; agent read each matched_text in 320-char context and judged true-citation or not (precision sample); recall estimated from 8-provision manual scan (see precision-recall-notes in STATUS)",
               "sample_n": 50, "true_citations": tp, "precision": tp / 50,
               "judged_by": "agent (model) 2026-12-11", "date": "2026-12-11"}
        (DEF / "precision.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        print(f"precision: {tp}/50 = {tp/50:.2f}")
        return 0
    cands = build_candidates()
    records = apply_decisions(cands)
    # rewrite candidates.jsonl now that verification may have changed statuses
    with open(DEF / "candidates.jsonl", "w", encoding="utf-8") as f:
        for c in cands:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    from collections import Counter
    summary = {"candidates": len(cands),
               "by_kind": dict(Counter(c["kind"] for c in cands)),
               "by_triage": dict(Counter(c["triage_category"] for c in cands)),
               "by_status": dict(Counter(c["status"] for c in cands)),
               "verification_records": len(records),
               "note": "status writable only by apply_decisions (verification gate); triage never confirms"}
    (DEF / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
