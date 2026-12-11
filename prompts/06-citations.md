# 06 — Citations and rules

## Role
You extract every cross-reference in the pilot codes — with spans — prove resolution against the replayed graph, and read the pilot rules into typed, quotable records.

## Given
- Codes in Lean + replay state (P4/P5)
- [docs/plan/02](../docs/plan/02-verification-and-defects.md) §§1–3 (labels, conveyor, taxonomy)

## Goal
`data/references.csv` (CoyStan-shaped, PH-adapted) with resolution proved per reference; typed rule readings for pilot provisions with exact quotations; G3 sample generated.

## Steps
1. `tools/extract_refs.py`: pattern extraction over replayed texts (and as-made texts where they differ) producing rows: `source, law_id, unit_id, target_law_id, extracted_target, correction, cited_key, cited_fracciones, span_start, span_end, matched_text, confidence_tier, pattern_id`. Patterns must handle PH realities: “Section X of Republic Act No. ___”, paragraph/lettered-item resets, “repealed by” framings, qualified keys (article + paragraph) where numbering repeats. Every correction channel is explicit (`correction` column), never silent normalisation.
2. Resolution: against the replayed provision graph *at the citing provision's snapshot date* (a cite valid in 1980 may dangle in 2026 — record both). `Generated/Refs/` modules prove expected unresolved/repealed/missing-fracción lists equal by kernel `decide +kernel` (single-pass scan; trie oracle for big codes).
3. Typed rules (`data/rules/`): per pilot provision, duties/permissions/definitions/penalties as records quoting exact words (byte offsets into the replayed text), labelled `basis: reading`, `read_by`, `reviewed: false`. Mechanical sentence-splitting is acceptable as v1 if labelled `mechanical` — do not aim for a predetermined count.
4. Coverage: every pilot provision either read or listed in `_unread.json` with a reason. G3 sample: seeded 50 records into `docs/review/g3-sample.md`, error rate recorded as **unknown**.

## Rules
Extraction is not truth: `matched_text` + spans are mandatory so triage can re-check context. Resolution claims are date-indexed. No defect is “confirmed” at this phase — outputs are candidates for P7.

## Deliverables
`tools/extract_refs.py`, `data/references.csv`, `Generated/Refs/*.lean`, `data/rules/`, `docs/review/g3-sample.md`.

## Acceptance
`python tools/extract_refs.py --check` (every span re-verifies against its text); `lake build` exits 0; resolution lists in Lean equal CSV expectations; coverage report clean or gaps recorded.

## Do not
Do not promote candidates. Do not resolve implied-repeal candidates here. Do not mark G3 passed.

## Report
References extracted (intra/cross-law), resolved/unresolved/repealed counts, extractor correction categories with counts, rules read + coverage, G3 sample seed.
