# Changelog

## 2026-12-11 — first built release (P0–P12 in one session)

- Lean kernel (base-256 Text, Provenance, Cite, Search) with proved
  round-trip/splice/search theorems; no Mathlib.
- Pilot corpus: 5,107 provisions (7 codes), re-fingerprinted against
  Gazette/E-Library witnesses; amendment replay (20 applied splices,
  395 recorded unapplied); 432 extracted references with proved
  resolution lists; mechanical rule readings v1.
- Conveyor + mutation: score 695/697 checked by mutation; extractor
  precision 49/50 after pattern fixes; 2 confirmed defects shipped
  double-sourced (Civil Code Art. 3613 dangling cite; PD 442
  Art. 251(b) dangling fraccion), 7 corpus gaps, 2 extractor errors,
  158 candidates unverified.
- Findings: LGC §143(a) bracket-notch module (decide witnesses);
  bill language with #lint/#test commands; JS engine agrees with Lean
  230/230 (tools/agree.mjs).
- Site builds from data (tools/export.py → site/build.py).
- Gates G1/G3/G4/G5 provisional — no human sign-off yet; no lawyer
  review (docs/review/G5.md).

## Corrections log

- 2026-12-11 — README status corrected: it said "blueprint, no code";
  the repository now contains the full P0–P10 build. Fixed in the
  P11 README update; this entry is the corrections-workflow test
  record (plan/02 §6).
