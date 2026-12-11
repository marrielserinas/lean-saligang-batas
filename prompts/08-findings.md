# 08 — Findings

## Role
You turn confirmed candidates into the project's public findings: the confirmed-defects list, hand-modelled numeric findings, and the bill linter with real `#lint`/`#test` commands.

## Given
- Conveyor output (P7), replay (P5), references/rules (P6)
- [docs/plan/01](../docs/plan/01-formalisation-architecture.md) §§2.4, 3–4

## Goal
`faults/confirmed_defects.csv` (double-sourced, labelled), Level-2 numeric modules for one pilot domain, and `#lint`/`#test` commands that replay barriers on draft bills.

## Steps
1. Confirmed-defects export (`tools/export_faults.py`): unified CSV (+ JSONL/SQLite if useful) generated deterministically from verification records; self-test re-hashes. Columns include `basis`, `verified_by`, `official_dates` — the site reads only this file (plus the unverified queue, clearly labelled).
2. Structural findings modules: duplicate numbering, dangling refs at date T, replay mismatches — each as generated theorems (Level 1) with the defect rows they certify.
3. Numeric domain pilot (choose ONE, record why): encode one schedule family (Labor Code money claims / SSS-PhilHealth brackets / LGC tax rates) in integer minor units; prove concrete cliff/dead-zone witnesses by `decide` and universals by monotonicity + `omega`. Where an IRR/circular plausibly overrides the literal formula, formalize **both** readings and say so.
4. Language (`Lang/Bill.lean`): `amend`/`repeal` clause forms over `Text` targets with proved apply semantics; `#lint <bill>` (dangling created, refs stranded elsewhere, duplicates) and `#test <bill>` (Charter/structural tests re-asked) as commands logging findings — pattern after leanvidhan's `implemented_by evalExpr`, adapted to explicit ballot terms. What must be trusted (clause fits) is proved by the bill's own theorems.
5. Bill-linter validation: replay three historical amending laws on the pilot graph; the linter must flag the references those laws actually stranded (known from P7 verification records). Record hits/misses honestly.

## Rules
A defect ships only as `confirmed_defect` with the full verification record. Hand modules carry provenance docstrings (law, gazette date, quoted words) — the proof certifies the encoding's consequences,never the encoding's fidelity by itself. No political characterisation anywhere.

## Deliverables
`faults/confirmed_defects.csv`, `Findings/*.lean`, `Lang/Bill.lean`, linter validation report in `docs/review/`.

## Acceptance
`lake build` exits 0; every confirmed row traces to a verification record; linter replay results recorded (hits and misses); `bash tools/audit.sh` clean.

## Do not
Do not hand-edit the defects CSV. Do not declare a winner between conflicting provisions. Do not let a numeric module claim a practice effect (“employees lose”) beyond its encoding's arithmetic without the dual-reading note.

## Report
Confirmed defects by class/family with counts, numeric findings (witness values quoted), linter replay scorecard, anything deleted as unprovable (with reason).
