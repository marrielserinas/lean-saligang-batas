#!/usr/bin/env python3
"""Parse 1987 Constitution from lexifina pin clone into data/laws/const1987/
(pilot format: NNNN-unit.txt + sections.json). Finding-aid texts;
official re-fingerprint vs Gazette page recorded in fingerprint-const.json
(browser batch containment, see tools/fingerprint.py method)."""
import hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LEX = Path(r"C:\Users\Mark\AppData\Local\Temp\opencode\lexifina-ph")
def main() -> int:
    base = LEX / "constitution" / "constitution"
    files = sorted(base.glob("*.md"))
    out = ROOT / "data" / "laws" / "const1987"
    out.mkdir(parents=True, exist_ok=True)
    sections = []
    for idx, f in enumerate(files, 1):
        if f.name == "README.md": continue
        unit = f.stem
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        heading = ""
        if lines and lines[0].startswith("#"):
            heading = lines[0].lstrip("# ").strip(); lines = lines[1:]
        body = "\n".join(lines).strip("\n")
        fname = f"{idx:04d}-{unit}.txt"
        (out / fname).write_text(body, encoding="utf-8", newline="\n")
        bb = body.encode("utf-8")
        paras = []
        pos = 0
        for para in re.split(r"\n\s*\n", body):
            b = para.encode("utf-8")
            start = bb.find(b, pos) if para else pos
            if start < 0: start = pos
            paras.append({"start": start, "end": start + len(b)})
            pos = start + len(b)
        sections.append({"law": "const1987", "unit_key": unit, "file": fname, "heading": heading,
                         "sha256": hashlib.sha256(bb).hexdigest(), "bytes": len(bb),
                         "paragraphs": paras,
                         "source": "lexifina-pin finding aid; Gazette fingerprint in data/fingerprint-const.json"})
    (out / "sections.json").write_text(json.dumps(sections, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"const1987: {len(sections)} provisions")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
