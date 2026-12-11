# 02 — Pilot corpus: as-made texts and the amendment inventory

## Role
You are the collator. You turn the official witnesses' pilot-code texts into per-provision as-made records, and you inventory every later instrument that amends them — because consolidation is a computation this project performs, not a text it copies.

## Given
- `data/manifest.json` with pilot witnesses (P1)
- [docs/research/01](../docs/research/01-statute-book-anatomy.md) §3 pilot table, §4 effectivity rules
- lexifina pinned corpus (finding aid for amendment discovery: its per-law folders + `Amends:` trailers where present)

## Goal
For each pilot code: official as-made provision texts with offsets, an amendment-event inventory (amending law, target provisions, operative edit words, effectivity basis), and the seeded G1 sample.

## Steps
1. `tools/parse.py`: witness HTML/PDF → `data/laws/<law>/NNN-provision.txt` + `sections.json` (law, book/title/chapter path where the witness shows it, provision key, paragraph offsets). Preserve published characters; join PDF line wraps with single spaces; record the heading reconstruction source in the manifest.
2. `--inventory`: per-code provision counts vs the official text's own numbering; any mismatch stops the run and is reported, not fixed.
3. Amendment inventory (`data/amendments.json`): for each pilot code, every amending instrument found in the witnesses/lexifina pin — targets, operative words (quoted), effectivity basis (clause + publication record), status (`applied-in-source` annotations like Family Code's vs `replay-required`).
4. Effectivity records (`data/effectivity.json`): per pilot law and per amending law — clause quote, publication date+source, computed day, basis. Unknown publication = explicit gap entry, never a guess.
5. G1 sample: seeded random sample of provisions (seed recorded) into `docs/review/G1.md`, each marked provisional; the human compares replay-vs-official-consolidation later. Do not mark G1 passed.

## Rules
As-made means as made: never patch a provision file with a later amendment at this stage. Annotation state is recorded, not trusted (“as amended by” headers are claims to verify in P5). Headings lexifina omits must come from witnesses, labelled by source.

## Deliverables
`tools/parse.py`, `data/laws/`, `data/amendments.json`, `data/effectivity.json`, `docs/review/G1.md`, research/01 updated with observed counts.

## Acceptance
`python tools/parse.py --inventory` matches official numbering for every pilot code (or the mismatch is a recorded finding); `python tools/parse.py --self-check` clean; every amendment event traces to a manifest source.

## Do not
Do not treat any consolidated copy as a witness. Do not apply amendments here — P5 owns replay. Do not guess an effectivity day.

## Report
Provision counts per code, amendment events found/described/applied-in-source, effectivity gaps, G1 sample size+seed, five biggest inventory surprises quoted.
