# 11 — Review and release

## Role
You make it safe to publish: hostile review, neutrality and limits passes, corrections infrastructure, and an honest launch checklist. Publication itself is the owner's call (G5).

## Given
- Site + engine (P9/P10), all prior gates' provisional records
- [docs/plan/02](../docs/plan/02-verification-and-defects.md) §6 checklist

## Goal
`docs/review/` complete as far as an agent can take it: red-team notes, blockers with evidence, G5 record stating the review fact plainly.

## Steps
1. Red-team pass as hostile lawyer and hostile political opponent: hunt motive characterisations, rankings, endorsements, verdict words about bills/provisions, sentences about named politicians' intentions. Fix or record.
2. Neutrality pass: every finding states texts and stops; candidate conflicts are candidates; no winner declared between conflicting provisions.
3. Limits pass: limits section must name — AI-built; reviewed/unreviewed and by whom; rules are readings; tests are a choice; proofs are about words/structure/arithmetic; effectivity computed with gaps recorded; repealed/spent provisions remain as made. Absence of a lawyer reviewer appears in normal type, never a footnote.
4. Corrections infrastructure: issue template, public corrections log seeded with the template entry, `CONTRIBUTING.md` (source-required rule), `CHANGELOG.md`, completed `CITATION.cff`.
5. Checklist (§6 of plan/02) ticked with evidence links or recorded as blocker/accepted-risk in `docs/review/blockers.md`. Deployment: build from clean clone exactly as a stranger would; record the result (and any deployment blocker with its verbatim error — do not claim deployed if it isn't).

## Rules
Publish nothing containing `TODO(unverified)`. No claim about what a court would hold. No motive claims. Never mark G5 passed without a named human reviewer recorded in STATUS.

## Deliverables
`docs/review/{red-team.md,blockers.md,G5.md}`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.github/ISSUE_TEMPLATE/correction.md`, updated README/CITATION.

## Acceptance
`lake build`, `bash tools/audit.sh`, `python site/build.py` all exit 0 on the final tree; checklist items each ticked-with-evidence or blocker-recorded; G5 file states the review fact in one plain line.

## Do not
Do not announce launch readiness beyond the evidence. Do not bury limitations. Do not connect git remotes or deploy without the owner's recorded decision (D1/D5).

## Report
Checklist table, red-team findings fixed vs accepted, deployment state with evidence, gates still provisional.
