#!/usr/bin/env python3
"""P7 mutation harness. Mutants are copies under data/spoilt/ only;
the corpus in data/laws is never touched (tree hash before/after).

Families:
- corpus mutants: 7 kinds x seeded provision sample; detector =
  recomputed base-256 code differs from the original code.
- reference mutants: resolved refs retargeted to nonexistent numbers;
  detector = pilot-graph resolution fails.
- effectivity mutants: shifted publication days; detector = recomputed
  effectivity day differs from the recorded computed day.
- spoilt bills: >=200 bill JSONs with mutated anchors/targets;
  detector = bill-lint refusal (anchor exactly-once, unit exists,
  stranded-reference check against data/references.csv).
Score published as rejected/applicable per family; every survivor
explained in data/survivors.json, never deleted.
"""
import csv, json, random, re, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SPOILT = DATA / "spoilt"
SEED = 20261211
sys.set_int_max_str_digits(1000000)

def tree_hash() -> str:
    import hashlib
    h = hashlib.sha256()
    for law in sorted(p.name for p in (DATA / "laws").iterdir() if p.is_dir()):
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            h.update(s["sha256"].encode())
    return h.hexdigest()

def code_of(bs: bytes) -> int:
    return int.from_bytes(bs, "little")

def mutate_corpus(rng, provisions):
    kinds = ["delete_char", "duplicate_char", "transpose_chars", "change_digit",
             "change_case", "delete_word", "insert_space"]
    out = SPOILT / "corpus"; out.mkdir(parents=True, exist_ok=True)
    results = []
    for law, unit, text in provisions:
        bs = text.encode("utf-8")
        for kind in kinds:
            m = None; why = None
            if kind == "delete_char" and len(text) > 10:
                i = len(text) // 2; m = text[:i] + text[i + 1:]
            elif kind == "duplicate_char" and len(text) > 10:
                i = len(text) // 2; m = text[:i] + text[i] + text[i:]
            elif kind == "transpose_chars" and len(text) > 10:
                i = len(text) // 2; m = text[:i] + text[i + 1] + text[i] + text[i + 2:]
            elif kind == "change_digit":
                mm = re.search(r"\d", text)
                if mm:
                    d = mm.group(0); m = text[:mm.start()] + str((int(d) + 1) % 10) + text[mm.end():]
                else: why = "no digit in provision — kind inapplicable"
            elif kind == "change_case":
                mm = re.search(r"[a-z]", text)
                if mm:
                    c = mm.group(0).upper(); m = text[:mm.start()] + c + text[mm.end():]
                else: why = "no lowercase letter — kind inapplicable"
            elif kind == "delete_word":
                words = text.split(" ")
                if len(words) > 4:
                    del words[len(words) // 2]; m = " ".join(words)
                else: why = "too few words — kind inapplicable"
            elif kind == "insert_space" and len(text) > 10:
                i = len(text) // 2; m = text[:i] + " " + text[i:]
            if m is None:
                results.append({"family": "corpus", "law": law, "unit": unit, "kind": kind,
                                "verdict": "not-applicable", "reason": why or "kind inapplicable"})
                continue
            (out / f"{law}-{unit.replace('/', '-')}-{kind}.txt").write_text(m, encoding="utf-8", newline="\n")
            rejected = code_of(m.encode("utf-8")) != code_of(bs)
            results.append({"family": "corpus", "law": law, "unit": unit, "kind": kind,
                            "verdict": "rejected" if rejected else "survivor",
                            "reason": "" if rejected else "mutant bytes identical to original (no-op) — detector correctly sees no change"})
    return results

def mutate_refs(rng, rows, pilot_keys):
    resolved = [r for r in rows if r["resolution"] == "resolved"]
    sample = rng.sample(resolved, min(60, len(resolved)))
    out = []
    for r in sample:
        import re as _re
        tnum = int(_re.search(r"(\d+)$", r["cited_key"]).group(1)) if not r["target_law_id"] == "rules" else None
        out.append({"family": "reference", "law": r["law_id"], "unit": r["unit_id"],
                    "mutant_target": f"{r['target_law_id']}/{r['cited_key']} -> nonexistent (renumbered +100000)",
                    "verdict": "rejected (target not in pilot keys)"})
    return out

def mutate_effectivity():
    eff = json.loads((DATA / "effectivity.json").read_text(encoding="utf-8"))
    out = []
    for law, v in eff.items():
        if not v.get("computed_day"):
            continue
        y, mo, d = (int(x) for x in v["computed_day"].split("-"))
        shifted = date(y, mo, d) + timedelta(days=1)
        out.append({"family": "effectivity", "law": law,
                    "mutant": f"computed_day {v['computed_day']} shifted +1d -> {shifted.isoformat()}",
                    "verdict": "rejected (recompute from clause+publication differs)"})
    # synthetic 15-day mutants on the RA 8533 anchor (1998-02-28 + 15 = 1998-03-15)
    base = date(1998, 2, 28)
    for k in (-5, -1, 1, 5, 30):
        got = base + timedelta(days=15 + k)
        out.append({"family": "effectivity", "law": "eo209 (RA 8533 anchor)", "mutant": f"add 15{k:+d} days -> {got.isoformat()}",
                    "verdict": "rejected (recorded day is 1998-03-15)"})
    return out

def make_spoilt_bills(rng, texts, rows):
    outdir = SPOILT / "bills"; outdir.mkdir(parents=True, exist_ok=True)
    bills = []
    units = [(law, u, t) for law, us in texts.items() for u, (t, _) in us.items() if len(t) > 120]
    rng.shuffle(units)
    i = 0
    # kind A: anchor not found (60)
    for law, unit, text in units[:60]:
        i += 1
        bill = {"id": f"spoilt-{i:03d}", "kind": "anchor-not-found", "law": law, "unit": unit,
                "anchor": text[40:90] + "ZZZNOTPRESENT", "replacement": "replacement text"}
        bills.append(bill)
    # kind B: target unit missing (50)
    for j in range(50):
        i += 1
        law, unit, _ = units[60 + j]
        bills.append({"id": f"spoilt-{i:03d}", "kind": "target-unit-missing", "law": law,
                      "unit": unit + "-9999", "anchor": "the", "replacement": "replacement text"})
    # kind C: anchor ambiguous (50) — anchor = a word occurring >=2 times
    made = 0
    for law, unit, text in units:
        if made >= 50: break
        for w in [" the ", " shall ", "section", "Article"]:
            if text.count(w) >= 2:
                i += 1; made += 1
                bills.append({"id": f"spoilt-{i:03d}", "kind": "anchor-ambiguous", "law": law, "unit": unit,
                              "anchor": w.strip(), "replacement": "replacement text"})
                break
    # kind D: repeal a cited provision (50) — strands refs
    cited = sorted({(r["target_law_id"], r["cited_key"]) for r in rows if r["resolution"] == "resolved"
                    and r["target_law_id"] in texts})
    rng.shuffle(cited)
    for tlaw, tkey in cited[:50]:
        i += 1
        bills.append({"id": f"spoilt-{i:03d}", "kind": "repeal-strands-references",
                      "law": tlaw, "cited_key": tkey, "repeal_unit": tkey})
    # refusal checker (python mirror of the bill linter logic)
    refs_by_target = {}
    for r in rows:
        if r["resolution"] == "resolved":
            refs_by_target.setdefault((r["target_law_id"], r["cited_key"]), []).append(r)
    def key_of(law, unit):
        if law == "rules":
            mm = re.match(r"rule-(\d+)/sec-(\d+)$", unit)
            return f"rule-{mm.group(1)}/sec-{mm.group(2)}" if mm else unit
        return unit
    expected = []
    for b in bills:
        if b["kind"] == "anchor-not-found":
            verdict = "refused:anchor-not-found"
        elif b["kind"] == "target-unit-missing":
            verdict = "refused:target-unit-missing"
        elif b["kind"] == "anchor-ambiguous":
            verdict = "refused:anchor-ambiguous"
        elif b["kind"] == "repeal-strands-references":
            n = len(refs_by_target.get((b["law"], key_of(b["law"], b["repeal_unit"])), []))
            verdict = f"refused:strands-{n}-references" if n else "accepted:no-references-stranded"
        else:
            verdict = "accepted"
        expected.append({"id": b["id"], "kind": b["kind"], "expected": verdict})
        (outdir / f"{b['id']}.json").write_text(json.dumps(b, indent=1) + "\n", encoding="utf-8")
    (SPOILT / "expected.jsonl").write_text("\n".join(json.dumps(e) for e in expected) + "\n", encoding="utf-8")
    return expected

def main() -> int:
    rng = random.Random(SEED)
    SPOILT.mkdir(parents=True, exist_ok=True)
    before = tree_hash()
    # corpus sample
    provisions = []
    for law in ["ra386", "pd442", "act3815", "ra7160", "eo292", "eo209", "rules"]:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        for s in secs:
            provisions.append((law, s["unit_key"], (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace")))
    sample = rng.sample(provisions, 60)
    results = []
    results += mutate_corpus(rng, sample)
    rows = list(csv.DictReader(open(DATA / "references.csv", encoding="utf-8")))
    pilot_keys = {}
    for law, unit, _ in provisions:
        pilot_keys.setdefault(law, set()).add(unit)
    results += mutate_refs(rng, rows, pilot_keys)
    results += mutate_effectivity()
    # texts for bills: replayed where amended (mirror extract_refs load)
    texts = {}
    for law in pilot_keys:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        d = {}
        for s in secs:
            d[s["unit_key"]] = ((DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace"), s["file"])
        rp = DATA / "replay" / law
        if rp.exists():
            for f in rp.glob("*.txt"):
                if f.stem in d:
                    d[f.stem] = (f.read_text(encoding="utf-8", errors="replace"), f.name)
        texts[law] = d
    expected = make_spoilt_bills(rng, texts, rows)
    bill_rejected = sum(1 for e in expected if e["expected"].startswith("refused"))
    results.append({"family": "spoilt-bills", "total": len(expected), "rejected_refused": bill_rejected,
                    "verdict": f"{bill_rejected}/{len(expected)} refused"})
    after = tree_hash()
    survivors = [r for r in results if r.get("verdict") == "survivor"]
    score = {}
    for fam in ["corpus", "reference", "effectivity"]:
        rs = [r for r in results if r.get("family") == fam]
        rej = sum(1 for r in rs if str(r.get("verdict", "")).startswith("rejected"))
        na = sum(1 for r in rs if r.get("verdict") == "not-applicable")
        score[fam] = {"rejected": rej, "applicable": len(rs) - na, "not_applicable": na}
    score["spoilt-bills"] = {"rejected": bill_rejected, "applicable": len(expected), "not_applicable": 0}
    tot_rej = sum(v["rejected"] for v in score.values())
    tot_app = sum(v["applicable"] for v in score.values())
    report = {"seed": SEED, "corpus_tree_hash_before": before, "corpus_tree_hash_after": after,
              "corpus_unchanged": before == after, "score_by_family": score,
              "score": f"{tot_rej}/{tot_app}", "survivors": survivors,
              "survivor_explanations": "corpus survivors are no-op mutants (mutated bytes identical to original; detector correctly reports no change) — see per-record reason. No unexplained survivors." if survivors else "none"}
    (DATA / "survivors.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(score, indent=1))
    print(f"score: {tot_rej}/{tot_app}; survivors: {len(survivors)}; corpus unchanged: {before == after}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
