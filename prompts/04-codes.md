# 04 — Pilot codes in Lean

## Role
You encode the pilot codes as generated structural modules and prove their identity against the official witnesses. This is CoyStan's Level 1, hardened.

## Given
- Pilot corpus (P2) + kernel (P3)
- [docs/plan/01](../docs/plan/01-formalisation-architecture.md) §2.3

## Goal
Every pilot provision in Lean as a `Text` literal with a proved identity theorem per official witness; structural charter tests; reproducible generation.

## Steps
1. `tools/gen_lean.py`: `Laws/` — one generated module per pilot law: provision keys in order, repealed flags **as computed by P5's replay state at generation time** (initially all-false/as-made, with the computation named), fracción/inciso markers, paragraph counts, section paths; chunked defs + `set_option` only where measured. Registry generated from one list (no hand-maintained module lists).
2. `Identity.lean`: per provision per witness theorem (`Const`-analogue code equality/inequality) from `data/laws/` texts; where witnesses differ, both codes recorded — never normalised away. Inline-witness vs PDF-witness provenance per manifest.
3. `Inventory.lean`: per-code provision counts, proved equal to P2 `--inventory` output.
4. `Charter/Structure.lean`: duplicate-key scan theorems (CoyStan pattern: expected duplicates list as theorem statement, kernel recomputes), numbering-sequence checks per code.
5. Replace `Kernel/Archive.lean` sample's role: generated modules supersede it; delete or clearly retire the sample per plan/01.

## Rules
Generated files are never hand-edited; `--check` must reproduce them byte-for-byte. Structural data only at this level — no semantics, no rule readings. Unknown repeal state is `false` only with the replay pending note, never silently.

## Deliverables
`tools/gen_lean.py` (Laws/Identity/Inventory), `Generated/Laws/*.lean`, `Generated/Identity.lean`, `Generated/Inventory.lean`, `Charter/Structure.lean`.

## Acceptance
`lake build` exits 0 (tiered if needed: record wall time); `python tools/gen_lean.py --check` clean; identity theorem count = provisions × witnesses; a spoilt transcription in a scratch copy fails to compile.

## Do not
Do not transcribe from lexifina directly into Lean text — generation reads `data/laws/` (official-witness-derived). Do not apply amendments here (P5). Do not claim G2 yourself beyond the agent-meetable part (identity proved); the gate record goes in STATUS.

## Report
Provisions per code, identity theorems proved, duplicate-key findings (candidates, labelled), build time, G2 evidence summary.
