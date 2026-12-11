#!/usr/bin/env python3
"""Official re-fingerprinting (P2/P4 input): for each pilot law, test
whether each data/laws provision body (whitespace-collapsed) occurs in
the official witness text (Gazette PDF via pymupdf, or E-Library HTML
stripped). Output data/fingerprint.json with per-law matched counts
and unmatched unit keys. Unmatched = witness-disagreement candidate,
recorded, never normalised away. Laws whose only witness is a
browser-read Gazette HTML page (urllib 403) are listed as pending
browser containment checks with their method.
"""
import html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

WITNESS_PDF = {"ra386": "w1-gazette-ra386-civil-pdf", "ra7160": "w1-gazette-ra7160-lgc-pdf"}
WITNESS_HTML = {"rules": ["w2-elibrary-rules-373", "w2-elibrary-rules-374"]}
PENDING_BROWSER = {"pd442": "Gazette HTML (urllib 403; browser 200) — batch containment via browser eval",
                   "eo209": "Gazette HTML (urllib 403; browser 200) — batch containment via browser eval",
                   "act3815": "Gazette HTML (urllib 403; browser 200) — batch containment via browser eval",
                   "eo292": "Gazette PDF is image-only (0 extractable chars, checked 2026-12-11) and tesseract not installed; Gazette chapter HTML pages (browser) — batch containment via browser eval"}

def collapse(s: str) -> str:
    s = re.sub(r"-\s*\n\s*", "", s)          # dehyphenate line-break splits
    s = s.casefold().replace("-", "").replace("\u2013", " ").replace("\u2014", " ")
    return re.sub(r"\s+", " ", s).strip()

def body_variants(body: str):
    """Full body, plus body minus leading ARTICLE/SECTION n. prefix
    (witnesses insert short titles after the number, e.g. LGC)."""
    full = collapse(body)
    stripped = re.sub(r"^\s*(article|section|sec\.?|art\.)\s*\d+\s*[.)]?\s*", "", collapse(body))
    return [v for v in (full, stripped) if v and v != full] + [full] if stripped != full else [full]

def contained(body: str, wt: str) -> bool:
    return any(v in wt for v in body_variants(body))

class Stripper(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []
    def handle_data(self, d): self.parts.append(d)

def witness_text(manifest, mid: str) -> str:
    e = next(x for x in manifest if x["id"] == mid)
    raw = ROOT / e["raw_path"]
    if e.get("content_type") == "application/pdf" or raw.suffix == ".pdf" or mid.endswith("pdf"):
        import pymupdf
        doc = pymupdf.open(raw)
        return "\n".join(p.get_text() for p in doc)
    s = Stripper(); s.feed(raw.read_text(encoding="utf-8", errors="replace"))
    return html.unescape(" ".join(s.parts))

def main() -> int:
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    out = {}
    for law_id, mid in WITNESS_PDF.items():
        try:
            wt = collapse(witness_text(manifest, mid))
        except Exception as ex:
            out[law_id] = {"witness": mid, "error": f"{type(ex).__name__}: {ex}"}
            continue
        secs = json.loads((DATA / "laws" / law_id / "sections.json").read_text(encoding="utf-8"))
        matched, unmatched = 0, []
        for s in secs:
            body = collapse((DATA / "laws" / law_id / s["file"]).read_text(encoding="utf-8", errors="replace"))
            if body and contained(body, wt): matched += 1
            else: unmatched.append(s["unit_key"])
        rec = {"witness": mid, "witness_chars_collapsed": len(wt),
               "matched": matched, "total": len(secs), "unmatched": unmatched[:50],
               "unmatched_count": len(unmatched)}
        if law_id == "ra386":
            arts = sorted({int(x) for x in re.findall(r"\barticle\s+(\d{1,4})\s*\.", wt)})
            have = sorted({int(s["unit_key"].split("-")[1]) for s in secs})
            rec["witness_article_numbers"] = {"count": len(arts), "max": max(arts) if arts else None,
                                              "in_lexifina_not_witness": sorted(set(have) - set(arts))[:50],
                                              "in_witness_not_lexifina": sorted(set(arts) - set(have))[:50]}
        out[law_id] = rec
        print(f"{law_id}: matched {matched}/{len(secs)} vs {mid}")
    for law_id, mids in WITNESS_HTML.items():
        wt = collapse(" ".join(witness_text(manifest, m) for m in mids))
        secs = json.loads((DATA / "laws" / law_id / "sections.json").read_text(encoding="utf-8"))
        matched, unmatched = 0, []
        for s in secs:
            body = collapse((DATA / "laws" / law_id / s["file"]).read_text(encoding="utf-8", errors="replace"))
            if body and contained(body, wt): matched += 1
            else: unmatched.append(s["unit_key"])
        out[law_id] = {"witness": mids, "witness_chars_collapsed": len(wt),
                       "matched": matched, "total": len(secs), "unmatched": unmatched[:50],
                       "unmatched_count": len(unmatched)}
        print(f"{law_id}: matched {matched}/{len(secs)} vs {mids}")
    for law_id, method in PENDING_BROWSER.items():
        out[law_id] = {"witness": "pending", "method": method}
        print(f"{law_id}: pending browser containment ({method})")
    # Merge recorded browser-run results (tools cannot drive the browser itself)
    bp = DATA / "fingerprint-browser.json"
    if bp.exists():
        b = json.loads(bp.read_text(encoding="utf-8"))
        for law_id in ("act3815", "pd442", "eo209"):
            if law_id in b:
                r = dict(b[law_id]); r["witness"] = "Gazette HTML via browser (see method)"
                r["method"] = b["method"]; r["date"] = b["date"]
                out[law_id] = r
        out["eo292"] = {"witness": "pending",
                       "method": "Gazette PDF image-only (0 chars); chapter HTML batch containment not run in P2"}
    (DATA / "fingerprint.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("wrote data/fingerprint.json")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
