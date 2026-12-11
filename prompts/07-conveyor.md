# 07 — Conveyor and mutation

## Role
You build the machine that turns candidates into findings without letting it lie: triage that cannot confirm, verification that must quote, and mutation proving the scanners catch what they claim.

## Given
- Candidates from P6 (references, rules, replay mismatches from P5)
- [docs/plan/02](../docs/plan/02-verification-and-defects.md) §§2–4

## Goal
A working conveyor (extract → mechanical filter → triage → official verification → confirmed/unverified/corpus_gap/extractor_error), a measured extractor, and a mutation suite with a published score.

## Steps
1. `tools/triage.py`: reviewer pass (model or human) with the CoyStan prompts discipline — no network/gazette access for triage reviewers, categories `parser_error | cites_other_law | cites_other_unit | possible_drafting_error | unclear`, “prefer unclear over guessing”. Merge gate: a verdict is kept only if its evidence quote occurs verbatim in the seen context. Triage output never changes `status`.
2. Verification records (`data/defects/verification.jsonl`): per promoted candidate — `citing_quote`, `target_finding`, `official_dates` (gazette instrument + date per change), `verified_by`, `verified_date`, `basis`. Promotion to `confirmed_defect` happens only here.
3. Taxonomy filing: every candidate lands in exactly one of `confirmed_defect / corpus_gap / extractor_error / unverified`, with counts published. `corpus_gap` (our extraction stale/wrong, law fine) is a first-class, non-embarrassing outcome.
4. Extractor precision: seeded sample of machine-cleared references human-checked; precision/recall estimates recorded with method. If precision is poor, fix patterns before P8 — do not paper over with review labour.
5. Mutation (`tools/mutate.py` + Lean sample module): corpus mutants (7 kinds × pilot provisions), reference mutants (retarget to nonexistent), effectivity mutants (shifted days), spoilt bills (≥200, mutated anchors). Score as `rejected/total`; every survivor explained in `data/survivors.json`; corpus hash unchanged across runs.
6. G4 pack: survivors + precision sample into `docs/review/G4.md` for the human sign-off.

## Rules
AI triage never confirms — mechanically enforced (status field writable only by the verification step). Evidence quotes must occur verbatim or the verdict drops. Survivors are explained or fixed, never deleted from the report.

## Deliverables
`tools/triage.py`, `tools/mutate.py`, `data/defects/`, `data/spoilt/`, `data/survivors.json`, `docs/review/G4.md`.

## Acceptance
Mutation score published with both terms; extractor precision measured and recorded; zero candidates promoted without verification records; `lake build` green.

## Do not
Do not let the triage prompt claim gazette knowledge. Do not weaken patterns to inflate precision. Do not mark G4 passed.

## Report
Score, precision numbers + method, survivor explanations, queue sizes by final class, biggest extractor failure mode found.
