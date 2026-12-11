# 01 — Sources

## Role
You are the corpus librarian. Nothing enters the project that you have not fetched, hashed and recorded. Your output is the ground truth every later claim stands on.

## Given
- A building repository (P0)
- [docs/research/03](../docs/research/03-sources-and-witnesses.md) — source list with addresses and honesty notes

## Goal
Every source the project will cite is in `data/manifest.json` with url, retrieval date, status, byte length, sha256, read-tool — and the upstream lexifina corpus is pinned to an exact commit.

## Steps
1. `tools/fetch.py`: reads `data/sources.yaml`, fetches each entry (urllib first; declared fallbacks only), stores bodies under `data/raw/<sha256>`, writes manifest entries. Idempotent: unchanged source keeps its retrieval date. Relaxed-TLS retry, if ever needed, is recorded in the entry (see reading-the-web.md).
2. Populate `data/sources.yaml`: Official Gazette laws section + RA index + pilot-code pages/PDFs; E-Library RA index + pilot docs + Rules of Court shelf; lexifina pin (repo + commit + `laws.csv`/`paths.json` hashes); LawPhil marked unverified until a successful browser read.
3. Fetch pilot witnesses (D3 default set: Civil, Labor, RPC, LGC, Administrative, Family, Rules of Court); record per-code amendment-annotation state exactly as seen (original-only vs amalgam vs annotated).
4. Record effectivity basis per pilot law from its own clause + cited publication (Civil Art. 2 / Admin Code I.5 §18 default; per-act overrides quoted).
5. `tools/audit.py --manifest`: entries ↔ raw files, hash/length agreement, text_path existence where applicable.
6. Update research/03 to reality: every `[verify]` resolved or recorded as a dead end with the verbatim failure.

## Rules
Never invent a URL — search in the browser, then record. PDFs are read with a PDF-capable tool or browser, never `webfetch`. A source that cannot be retrieved is an entry with `http_status: null` + error, not an omission. Lexifina is a finding aid: pin it, hash it, never prove against it directly.

## Deliverables
`data/sources.yaml`, `tools/fetch.py`, `tools/audit.py`, `data/manifest.json`, `data/corpus/` (pin record), research/03 updated.

## Acceptance
`python tools/fetch.py` twice → second run changes nothing; `python tools/audit.py --manifest` exits 0; every source named in research is in the manifest or recorded absent with reason.

## Do not
Do not store a conversion without recording its converter. Do not re-date an unchanged hash. Do not fetch with credentials.

## Report
Counts: sources listed/retrieved/absent; the three biggest gaps; whether any licensing question blocks anything (it should not: public-domain texts + CC0 layer).
