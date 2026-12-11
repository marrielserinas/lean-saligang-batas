#!/usr/bin/env python3
"""Fetch starter IRR PDFs (URLs browser-harvested from Gazette IRR index
posts, recorded in data/irr/inventory.json), extract text with pymupdf,
store hashed raw text + parsed section keys under data/irr/.
Re-running re-downloads and overwrites deterministically by URL.
"""
import hashlib, json, re, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "irr"
PDFS = {
    "irr-ra12009": "https://www.officialgazette.gov.ph/downloads/2025/02feb/20250210-IRR-RA-12009-FRM.pdf",
    "irr-eo174": "https://www.officialgazette.gov.ph/downloads/2025/04apr/20240801-IRR-EO-174-FRM.pdf",
    "irr-ra11983": "https://www.officialgazette.gov.ph/downloads/2025/03mar/06102024-IRR-11983-FRM.pdf",
    "irr-ra11981": "https://www.officialgazette.gov.ph/downloads/2024/05may/20240522-IRR-RA-11981-FRM.pdf",
    "irr-ra11966": "https://www.officialgazette.gov.ph/downloads/2024/03mar/20240321-IRR-RA-11966-FRM.pdf",
    "irr-ra11962": "https://www.officialgazette.gov.ph/downloads/2024/03mar/20240312-IRR-RA-11962-FRM.pdf",
}
def main():
    import pymupdf
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    entries = []
    for slug, url in PDFS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                pdf = r.read(); status = r.status
        except Exception as e:
            entries.append({"slug": slug, "pdf_url": url, "status": f"fetch-failed: {e}"})
            print(slug, "FETCH FAIL", e, flush=True); continue
        pdf_sha = hashlib.sha256(pdf).hexdigest()
        doc = pymupdf.open(stream=pdf, filetype="pdf")
        text = "\n".join(p.get_text() for p in doc)
        (OUT / "raw" / f"{slug}.txt").write_text(text, encoding="utf-8", newline="\n")
        text_sha = hashlib.sha256(text.encode()).hexdigest()
        # section keys: headings like "Section 1.", "SECTION 12.", "Rule 1. Section 1."
        keys = []
        for m in re.finditer(r"(?im)^\s*(?:Rule\s+\d+[.\s]*)?(?:Section|Sec\.?|SECTION)\s+(\d+)\s*[.\-]", text):
            k = f"sec-{int(m.group(1)):03d}"
            if k not in keys: keys.append(k)
        d = OUT / slug; d.mkdir(parents=True, exist_ok=True)
        secs = [{"unit_key": k, "file": f"{k}.txt"} for k in keys]
        (d / "sections.json").write_text(json.dumps(
            {"law": slug, "pdf_url": url, "pdf_sha256": pdf_sha, "text_sha256": text_sha,
             "chars": len(text), "pages": len(doc), "sections": secs}, indent=1) + "\n", encoding="utf-8")
        entries.append({"slug": slug, "pdf_url": url, "http_status": status,
                        "pdf_sha256": pdf_sha, "text_sha256": text_sha, "chars": len(text),
                        "pages": len(doc), "section_keys": keys})
        print(slug, "OK", len(text), "chars,", len(keys), "section keys", flush=True)
    inv = {"source": "Official Gazette IRR index (browser-verified 2026-12-12); PDFs downloaded by tools/fetch_irr.py",
           "stored_texts": sum(1 for e in entries if "text_sha256" in e),
           "entries": entries}
    (OUT / "inventory.json").write_text(json.dumps(inv, indent=1) + "\n", encoding="utf-8")
    print("stored:", inv["stored_texts"], "/", len(entries))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
