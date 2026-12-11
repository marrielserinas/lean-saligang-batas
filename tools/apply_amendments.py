#!/usr/bin/env python3
"""P5 replay: apply amendment events from data/amendments.json as exact
splices of quoted operative words fetched from the amending law's
official witness (E-Library/Gazette URL in lexifina laws.csv).
Events whose operative words cannot be located verbatim are recorded
`unapplied` with a reason — never paraphrased into an edit.
Implied repeals are candidate edges only, never applied.

Outputs: data/replay.json, data/replay/<law>/<unit>.txt (final texts of
amended provisions), Generated/Replay.lean (snapshot-chain theorems).
Effectivity: 15-day default (Art. 2) mirrored in Model/Effectivity.lean;
clause overrides quoted per act; missing publication record = gap.
"""
import csv, hashlib, html, json, re, sys, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
sys.set_int_max_str_digits(1000000)

def add_days(yyyymmdd: int, n: int) -> int:
    d = date(yyyymmdd // 10000, (yyyymmdd // 100) % 100, yyyymmdd % 100)
    r = d + timedelta(days=n)
    return r.year * 10000 + r.month * 100 + r.day

def clean_text(body: bytes, ctype: str) -> str:
    if "pdf" in (ctype or "") or body[:4] == b"%PDF":
        import pymupdf
        p = RAW / "tmp-replay.pdf"; p.write_bytes(body)
        doc = pymupdf.open(p); p.unlink(missing_ok=True)
        return re.sub(r"\s+", " ", "\n".join(pg.get_text() for pg in doc)).strip()
    s = body.decode("utf-8", errors="replace")
    s = re.sub(r"(?s)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SuriBatas/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body, ctype, status = r.read(), r.headers.get_content_type(), r.status
    sha = hashlib.sha256(body).hexdigest()
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / sha).write_bytes(body)
    return body, ctype, status, sha

INSTRUMENT_LAW = [
    (r"EXECUTIVE ORDER NO\.?\s*209|FAMILY CODE", "eo209"),
    (r"REPUBLIC ACT NO\.?\s*386\b|CIVIL CODE", "ra386"),
    (r"PRESIDENTIAL DECREE NO\.?\s*442\b|LABOR CODE", "pd442"),
    (r"ACT NO\.?\s*3815\b|REVISED PENAL CODE", "act3815"),
    (r"REPUBLIC ACT NO\.?\s*7160\b|LOCAL GOVERNMENT CODE", "ra7160"),
    (r"EXECUTIVE ORDER NO\.?\s*292\b|ADMINISTRATIVE CODE", "eo292"),
]
UNIT_FMT = {"ra386": "art-%04d", "pd442": "art-%03d", "act3815": "art-%03d",
            "ra7160": "sec-%03d", "eo292": "sec-%03d", "eo209": "art-%03d"}

def unit_key(law: str, num: int) -> str:
    return (UNIT_FMT[law] % num)

def load_corpus():
    corpus = {}
    for law in UNIT_FMT:
        secs = json.loads((DATA / "laws" / law / "sections.json").read_text(encoding="utf-8"))
        corpus[law] = {s["unit_key"]: (DATA / "laws" / law / s["file"]).read_text(encoding="utf-8", errors="replace") for s in secs}
    return corpus

STRICT_TARGET = re.compile(
    r"(Article|Section|Sec\.?|Art\.)\s*(\d+)\s+(?:of|under)\s+(?:the\s+)?"
    r"(Republic Act No\.?\s*386\b|Civil Code of the Philippines|"
    r"Executive Order No\.?\s*209\b|Family Code|"
    r"Presidential Decree No\.?\s*442\b|Labor Code of the Philippines|"
    r"Act No\.?\s*3815\b|Revised Penal Code|"
    r"Republic Act No\.?\s*7160\b|Local Government Code|"
    r"Executive Order No\.?\s*292\b|Administrative Code of 1987)", re.I)
INSTRUMENT_OF = {
    "republic act no. 386": "ra386", "civil code of the philippines": "ra386",
    "executive order no. 209": "eo209", "family code": "eo209",
    "presidential decree no. 442": "pd442", "labor code of the philippines": "pd442",
    "act no. 3815": "act3815", "revised penal code": "act3815",
    "republic act no. 7160": "ra7160", "local government code": "ra7160",
    "executive order no. 292": "eo292", "administrative code of 1987": "eo292",
}

def find_target_strict(window: str):
    """Last strict '(Article|Section) N of <named pilot instrument>' in window."""
    hits = list(STRICT_TARGET.finditer(window))
    if not hits: return None, None
    m = hits[-1]
    instr = re.sub(r"\s+", " ", m.group(3).lower().replace("no ", "no. ")).strip()
    instr = re.sub(r"no\.\s*", "no. ", instr).strip()
    for k, law in INSTRUMENT_OF.items():
        if instr.startswith(k): return law, int(m.group(2))
    return None, None

def effectivity(witness: str, published: str, lex_day: str):
    """Return (computed_day_yyyymmdd|None, basis, gap|None, clause_quote|None)."""
    m = re.search(r"shall take effect[^.]{0,220}\.", witness, re.I)
    clause = m.group(0).strip() if m else None
    if not clause:
        return None, None, "no take-effect clause located in witness text", None
    low = clause.lower()
    pub_ymd = None
    if published:
        y, mo, d = published.split("-")[:3]
        pub_ymd = int(y) * 10000 + int(mo) * 100 + int(d)
    if "immediately" in low or "upon approval" in low or "upon its approval" in low:
        return None, "clause: immediate/upon-approval (Tañada publication anchor needs Gazette/newspaper record)", \
               "publication record for Tañada anchor not in records read — day unknown", clause
    if "fifteen" in low or "(15)" in low:
        if pub_ymd: return add_days(pub_ymd, 15), "15-day default per act clause + publication date (laws.csv)", None, clause
        if lex_day:
            return None, "15-day clause; publication date missing", "publication date missing (lexifina in_force is finding-aid only, not used as computed day)", clause
        return None, None, "15-day clause but no publication date", clause
    m2 = re.search(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+((?:19|20)\d{2})", clause, re.I)
    if m2:
        months = {m: i + 1 for i, m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"])}
        return int(m2.group(3)) * 10000 + months[m2.group(1).lower()] * 100 + int(m2.group(2)), "fixed date in act clause", None, clause
    if "one year" in low and pub_ymd:
        return add_days(pub_ymd, 365), "one-year clause + publication (365d approx — leap gap recorded)", "365-day approx may miss leap day; flagged", clause
    return None, None, "effectivity clause pattern not computed mechanically", clause

ONES = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
        "ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
        "seventeen":17,"eighteen":18,"nineteen":19}
TENS = {"twenty":20,"thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,"ninety":90}

def word_number(s: str):
    """'three hundred and twenty' -> 320; 'thirteen hundred eighty-seven' -> 1387."""
    toks = [t for t in re.split(r"[\s\-]+", s.lower()) if t and t != "and"]
    total = 0; current = 0
    for t in toks:
        if t in ONES: current += ONES[t]
        elif t in TENS: current += TENS[t]
        elif t == "hundred": current = (current or 1) * 100
        elif t == "thousand":
            total += (current or 1) * 1000; current = 0
        elif t == "million":
            total += (current or 1) * 1000000; current = 0
        elif t == "billion":
            total += (current or 1) * 1000000000; current = 0
        else: return None
    return total + current or None

def parse_title_target(title: str, claimed: str):
    """Target from the amending law's title: digit or spelled-out article/section
    number plus instrument keyword. Returns (law, num) or (claimed, num) or (None, None)."""
    if not title: return None, None
    low = title.upper()
    law = None
    for pat, l in INSTRUMENT_LAW:
        if re.search(pat, title, re.I): law = l
    m = re.search(r"(?:ARTICLE|SECTION|SEC\.?|ART\.)\s*(\d+)", low)
    if m: return law, int(m.group(1))
    m = re.search(r"(?:ARTICLE|SECTION)\s+([A-Z][A-Z \\-]{2,60}?)(?:\s+OF\b|\s*,|\s*$)", low)
    if m:
        n = word_number(m.group(1))
        if n: return law, n
    return law, None

def loose_target(window: str, title: str, claimed: str):
    """Loose body target: last '(Article|Section) N (is hereby|,) ...' or
    '(Article|Section) N of this Code' in window, with an instrument keyword
    somewhere in window or title. Number must later match the quote marker.
    Also spelled-out numbers ('Article Three Hundred and Twenty ...')."""
    nums = [int(x) for x in re.findall(r"(?:Article|Section|Sec\.?|Art\.)\s*(\d+)", window, re.I)]
    if not nums:
        for m in re.finditer(r"(?:Article|Section)\s+([A-Za-z][A-Za-z \-]{2,50}?)\s+(?:is hereby|of this|of the)\b", window, re.I):
            n = word_number(m.group(1))
            if n: nums.append(n)
    if not nums: return None, None
    law = None
    for pat, l in INSTRUMENT_LAW:
        if re.search(pat, window + " " + (title or ""), re.I): law = l
    if law is None:
        law = claimed
    return law, nums[-1]

Q = r"[\"“]"
QC = r"[\"”]"

def main() -> int:
    events = json.loads((DATA / "amendments.json").read_text(encoding="utf-8"))
    lex = Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")
    rows = {r["key"]: r for r in csv.DictReader(open(lex / "data" / "laws.csv", encoding="utf-8"))}
    corpus = load_corpus()
    # current replayed texts start as as-made; wipe stale replay outputs first
    import shutil
    if (DATA / "replay").exists(): shutil.rmtree(DATA / "replay")
    current = {law: dict(units) for law, units in corpus.items()}
    results = []
    snapshots = {}  # (law,unit) -> list of {day, amending, kind, before, after, quote}
    pending = []    # strict-parsed whole-replace edits, applied in effectivity order below
    cands = [e for e in events if e.get("status") == "replay-required"]
    applied = 0
    for ev in cands:
        key = ev.get("amending_law_key")
        rec = {"target_law_claimed": ev.get("target_law"), "amending_law_key": key,
               "amending_title": ev.get("amending_title"), "status": "unapplied"}
        row = rows.get(key or "", {})
        url = ev.get("url") or row.get("url")
        if not key or not url:
            rec["reason"] = "no amending-law witness URL in inventory — operative words not located"
            results.append(rec); continue
        try:
            body, ctype, status, sha = fetch(url)
        except Exception as ex:
            rec["reason"] = f"witness fetch failed: {type(ex).__name__}: {ex}"
            rec["url"] = url
            results.append(rec); continue
        witness = clean_text(body, ctype)
        rec.update({"url": url, "witness_sha256": sha, "http_status": status,
                    "converter": "html-strip+ws-collapse or pymupdf (apply_amendments.py)"})
        day, basis, gap, clause = effectivity(witness, row.get("published") or "", (row.get("in_force_days") or "").split(";")[0])
        rec.update({"effectivity_computed_day": day, "effectivity_basis": basis,
                    "effectivity_gap": gap, "effectivity_clause_quote": clause})
        # Pattern A: amended to read as follows: "..." (straight or curly quotes)
        mA = re.search(r"amended to read as follows\s*:?\s*" + Q + r"(.{10,12000}?)" + QC + r"\s*(?:SEC\.|SECTION|Approved\b|—|–|-{2,}|$)", witness, re.I)
        if not mA:
            # Pattern A2: unquoted block after the colon, up to next section/approval
            mA2 = re.search(r"amended to read as follows\s*:?\s*(.{10,12000}?)\s*(?:SEC\.\s*\d|SECTION\s+\d+\.|Approved[,:]|$)", witness, re.I)
            if mA2 and re.search(r"(?:Art\.|Article|Section|Sec\.?)\s*\d+", mA2.group(1)[:80], re.I):
                mA = mA2
        # Pattern C: insertion of a new paragraph ("adding ... : \"...\"")
        mC = re.search(r"(?:hereby\s+)?amended by adding[^:]{0,120}:\s*" + Q + r"(.{10,12000}?)" + QC + r"\s*(?:SEC\.|SECTION|Approved\b|$)", witness, re.I)
        # Pattern B: word substitution, either direction, straight/curly quotes
        mB = re.search(r"the words?\s+" + Q + r"([^" + QC + r"]{1,80})" + QC + r"\s+(?:is|are)\s+hereby\s+(?:substituted|replaced)\s+(?:by|with)\s+" + Q + r"([^" + QC + r"]{1,80})" + QC +
                       r"|substituting\s+(?:the\s+words?\s+)?" + Q + r"([^" + QC + r"]{1,80})" + QC + r"\s+(?:with|by)\s+" + Q + r"([^" + QC + r"]{1,80})" + QC, witness, re.I)
        done = False
        lex_day = (row.get("in_force_days") or "").split(";")[0].replace("-", "") or None
        if mA:
            quoted = mA.group(1).strip()
            window = witness[max(0, mA.start() - 1200):mA.start()]
            law, num = find_target_strict(window)
            how = "strict"
            if num is None:
                tl, tn = parse_title_target(ev.get("amending_title") or row.get("title") or "", ev.get("target_law"))
                if tn is not None and re.search(rf"(?:Art\.|Article|Section|Sec\.?)\s*{tn}\b", quoted[:160], re.I):
                    law, num, how = (tl or ev.get("target_law")), tn, "title"
            if num is None:
                ll, ln = loose_target(window, ev.get("amending_title") or row.get("title") or "", ev.get("target_law"))
                if ln is not None and re.search(rf"(?:Art\.|Article|Section|Sec\.?)\s*{ln}\b", quoted[:160], re.I):
                    law, num, how = ll, ln, "loose-body"
            if num is None:
                rec["reason"] = "operative words located but no strict/title/loose target with matching quote marker — not guessed"
            elif not re.search(rf"(?:Art\.|Article|Section|Sec\.?)\s*{num}\b", quoted[:160], re.I):
                rec["reason"] = f"quoted text does not carry target marker for provision {num} in its first 160 chars — not applied"
                rec.update({"target_law": law, "target_unit": unit_key(law, num)})
            else:
                unit = unit_key(law, num)
                if unit not in current.get(law, {}):
                    rec["reason"] = f"target {law}/{unit} not in pilot corpus"
                    rec.update({"target_law": law, "target_unit": unit})
                else:
                    pending.append({"rec": rec, "law": law, "unit": unit, "quoted": quoted, "edit_kind": "whole-replace",
                                    "target_how": how, "day": day, "lex_day": lex_day, "key": key})
                    done = True
        if not done and mC:
            quoted = mC.group(1).strip()
            window = witness[max(0, mC.start() - 1200):mC.start()]
            law, num = find_target_strict(window)
            how = "strict"
            if num is None:
                tl, tn = parse_title_target(ev.get("amending_title") or row.get("title") or "", ev.get("target_law"))
                if tn is not None: law, num, how = (tl or ev.get("target_law")), tn, "title"
            if num is None:
                ll, ln = loose_target(window, ev.get("amending_title") or row.get("title") or "", ev.get("target_law"))
                if ln is not None: law, num, how = ll, ln, "loose-body"
            if num is None:
                rec["reason"] = "insertion words located but target provision not parseable — not applied"
            else:
                unit = unit_key(law, num)
                if unit not in current.get(law, {}):
                    rec["reason"] = f"insertion target {law}/{unit} not in pilot corpus"
                else:
                    pending.append({"rec": rec, "law": law, "unit": unit, "quoted": quoted, "edit_kind": "insert-paragraph",
                                    "target_how": how, "day": day, "lex_day": lex_day, "key": key})
                    done = True
        if not done and mB:
            anchor = mB.group(1) or mB.group(3)
            repl = mB.group(2) or mB.group(4)
            window = witness[max(0, mB.start() - 800):mB.start()]
            law, num = find_target_strict(window)
            how = "strict"
            if num is None:
                law2, num2 = loose_target(window, ev.get("amending_title") or "", ev.get("target_law"))
                law, num, how = law2, num2, "loose-body"
            if num is None or law not in UNIT_FMT:
                rec["reason"] = "substitution words located but target provision not parseable — not applied"
            else:
                unit = unit_key(law, num)
                if unit not in current.get(law, {}):
                    rec["reason"] = f"substitution target {law}/{unit} not in pilot corpus"
                elif current[law][unit].count(anchor) != 1:
                    rec["reason"] = f"substitution anchor occurs {current[law][unit].count(anchor)} times in {law}/{unit} at parse time — reconciliation at apply time decides"
                    pending.append({"rec": rec, "law": law, "unit": unit, "quoted": None, "edit_kind": "substitution",
                                    "anchor": anchor, "repl": repl, "target_how": how, "day": day, "lex_day": lex_day, "key": key})
                else:
                    pending.append({"rec": rec, "law": law, "unit": unit, "quoted": None, "edit_kind": "substitution",
                                    "anchor": anchor, "repl": repl, "target_how": how, "day": day, "lex_day": lex_day, "key": key})
                done = True
        if not done and "reason" not in rec:
            rec["reason"] = "no whole-replace or single-word-substitution operative pattern located verbatim in witness"
        results.append(rec)
    # Apply strict-parsed edits in effectivity order (computed day, else lexifina day labelled)
    def sort_key(p):
        d = p["day"] or (int(p["lex_day"]) if p["lex_day"] and p["lex_day"].isdigit() else None)
        return (d is None, d or 99999999, p["key"] or "")
    for p in sorted(pending, key=sort_key):
        law, unit = p["law"], p["unit"]
        before = current[law][unit]
        if p["edit_kind"] == "substitution":
            anchor, repl = p["anchor"], p["repl"]
            if before.count(anchor) != 1:
                p["rec"]["reason"] = f"substitution anchor occurs {before.count(anchor)} times in replayed {law}/{unit} at apply time — refused"
                continue
            i = before.index(anchor)
            after = before[:i] + repl + before[i + len(anchor):]
            start_byte = len(before[:i].encode("utf-8"))
            current[law][unit] = after
            snapshots.setdefault((law, unit), []).append(
                {"day": p["day"], "amending": p["key"], "kind": "substitution",
                 "before": before, "after": after, "quote": anchor + " -> " + repl,
                 "anchor": anchor, "repl": repl, "start_byte": start_byte})
            p["rec"].update({"status": "applied", "target_law": law, "target_unit": unit,
                             "operative_quote": f"{anchor!r} substituted by {repl!r}", "edit_kind": "substitution",
                             "target_how": p["target_how"],
                             "applied_day_basis": "computed effectivity" if p["day"] else "lexifina in-force day (finding aid) — effectivity gap recorded"})
        elif p["edit_kind"] == "insert-paragraph":
            quoted = p["quoted"]
            after = before + "\n" + quoted
            current[law][unit] = after
            snapshots.setdefault((law, unit), []).append(
                {"day": p["day"], "amending": p["key"], "kind": "insert-paragraph",
                 "before": before, "after": after, "quote": quoted})
            p["rec"].update({"status": "applied", "target_law": law, "target_unit": unit,
                             "operative_quote": quoted, "edit_kind": "insert-paragraph",
                             "target_how": p["target_how"],
                             "applied_day_basis": "computed effectivity" if p["day"] else "lexifina in-force day (finding aid) — effectivity gap recorded"})
        else:
            quoted = p["quoted"]
            current[law][unit] = quoted
            snapshots.setdefault((law, unit), []).append(
                {"day": p["day"], "amending": p["key"], "kind": "whole-replace",
                 "before": before, "after": quoted, "quote": quoted})
            p["rec"].update({"status": "applied", "target_law": law, "target_unit": unit,
                             "operative_quote": quoted, "edit_kind": "whole-replace",
                             "target_how": p["target_how"],
                             "applied_day_basis": "computed effectivity" if p["day"] else "lexifina in-force day (finding aid) — effectivity gap recorded"})
        p["rec"].pop("reason", None)
        applied += 1
    # write final texts
    amended = 0
    for (law, unit), snaps in snapshots.items():
        out = DATA / "replay" / law; out.mkdir(parents=True, exist_ok=True)
        (out / f"{unit}.txt").write_text(current[law][unit], encoding="utf-8", newline="\n")
        amended += 1
    # mismatch candidates from fingerprint (both texts: replay final + witness note)
    fp = json.loads((DATA / "fingerprint.json").read_text(encoding="utf-8"))
    mismatches = []
    for law, v in fp.items():
        if v.get("unmatched_count"):
            mismatches.append({"law": law, "class": "unknown",
                               "detail": f"{v['unmatched_count']} provisions' as-made pin text not contained in witness ({v.get('witness')}); classification pending G1 human sampling",
                               "unmatched_first50": v.get("unmatched", [])[:10]})
    report = {"generated_by": "tools/apply_amendments.py 2026-12-11",
              "candidates": len(cands), "applied": applied, "unapplied": len(cands) - applied,
              "amended_provisions": amended, "events": results,
              "mismatch_candidates": mismatches,
              "notes": ["implied repeals are candidate edges only — none applied",
                        "effectivity gaps block snapshot dates only, replay continues in witness order"]}
    (DATA / "replay.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    emit_replay_lean(snapshots)
    print(f"candidates={len(cands)} applied={applied} unapplied={len(cands)-applied} amended_provisions={amended}")
    return 0

def enc_hex(bs: bytes) -> str:
    return format(int.from_bytes(bs, "little"), "x") or "0"

def emit_replay_lean(snapshots: dict):
    lines = ["-- GENERATED by tools/apply_amendments.py from data/replay.json — do not hand-edit.",
             "import LeanSaligangBatas.Kernel.Scan",
             "set_option maxRecDepth 100000",
             "set_option maxHeartbeats 1600000",
             "",
             "namespace SuriBatas.Generated.Replay",
             "",
             "open SuriBatas.Kernel",
             ""]
    idx = 0
    for (law, unit), snaps in sorted(snapshots.items()):
        for sn in snaps:
            idx += 1
            before_b = sn["before"].encode("utf-8"); after_b = sn["after"].encode("utf-8")
            tag = re.sub(r"[^A-Za-z0-9]", "_", f"{law}_{unit}_{idx}")
            lines.append(f"def {tag}_before : Text := \u27e8{len(before_b)}, 0x{enc_hex(before_b)}\u27e9")
            lines.append(f"def {tag}_after : Text := \u27e8{len(after_b)}, 0x{enc_hex(after_b)}\u27e9")
            if sn["kind"] == "whole-replace":
                lines.append(f"-- whole-provision replacement by {sn['amending']}; day={sn['day']}")
                lines.append(f"theorem {tag}_step : {tag}_after.bytes = {list(after_b)} := by decide")
            elif sn["kind"] == "insert-paragraph":
                lines.append(f"-- paragraph insertion by {sn['amending']}; day={sn['day']}")
                lines.append(f"theorem {tag}_step : {tag}_after.bytes = {list(after_b)} := by decide")
            elif sn["kind"] == "substitution":
                lines.append(f"-- word substitution {sn['anchor']!r} -> {sn['repl']!r} by {sn['amending']}; day={sn['day']}; anchor at byte {sn['start_byte']}")
                lines.append(f"theorem {tag}_step : {tag}_after.bytes = {list(after_b)} := by decide")
            lines.append("")
    lines.append("end SuriBatas.Generated.Replay")
    (ROOT / "Generated" / "Replay.lean").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Generated/Replay.lean: {idx} steps")

if __name__ == "__main__":
    raise SystemExit(main())
