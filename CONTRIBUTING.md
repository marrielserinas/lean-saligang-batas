# Contributing to Suri Batas

## The source rule (non-negotiable)

No quotation enters the repository unless it is in a file under
`data/` with a manifest entry (url, retrieval date, status, sha256,
tool). No statute, date, or number you did not read or compute.
`TODO(unverified)` must fail the build — nothing unverified ships.

## Confirming a defect

1. Extractors/triage may *flag* a candidate (data/defects/).
2. Verify against the official witness yourself: the citing quote
   must occur verbatim in the pinned text, and you must record
   `target_finding`, `official_dates` (Gazette/E-Library instrument +
   date), `verified_by`, and `basis` in
   `data/defects/decisions.json`, then run `python tools/triage.py`.
   The verification gate drops promotions whose quote is not verbatim
   or whose dates are missing.
3. Regenerate artifacts: `python tools/export_faults.py`,
   `python tools/gen_lean.py`, `python tools/extract_refs.py --check`,
   `python tools/apply_amendments.py` as applicable. Never hand-edit
   generated files or `faults/confirmed_defects.csv`.

## Building

- Lean 4.36.0 (see lean-toolchain). On this machine use
  `bash tools/audit.sh` — it builds modules **sequentially** (parallel
  lake build OOMs on 15 GB; see docs/review/blockers.md).
- Site: `python tools/export.py && python site/build.py`.
- Browser engine agreement: `node tools/agree.mjs`.

## Reporting corrections

Use `.github/ISSUE_TEMPLATE/correction.md`. Corrections that change a
shipped artefact are logged in CHANGELOG.md with date and evidence.

## What not to do

Do not declare what a court would hold or which of two conflicting
provisions prevails. Do not add a dependency (Lean/Python/JS) without
stating it plainly in the commit message. Do not weaken
tools/audit.sh, identity theorems, or the mutation harness to get
green.
