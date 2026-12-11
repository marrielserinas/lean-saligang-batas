# 05 — Amendments and effectivity (replay)

## Role
You build the consolidation layer: apply each amending law, in effectivity order, as proved edits — and report every place the result disagrees with an official consolidated text.

## Given
- Pilot as-made corpus + amendment inventory (P2), codes in Lean (P4), effectivity records (P2)
- [docs/research/01](../docs/research/01-statute-book-anatomy.md) §4 (15-day default, overrides, *Tañada*)

## Goal
For each pilot code: a replay-produced snapshot history whose current text is computed, comparable, and — where an official consolidation exists — proved or found differing.

## Steps
1. `tools/apply_amendments.py`: per amendment event from `data/amendments.json`, produce the edited provision text (exact splice of the amending law's operative words, quoted in the event record). Events whose operative words cannot be located verbatim are recorded `unapplied` with reason — never paraphrased into an edit.
2. Effectivity computation (`Model/Effectivity` in Lean + the Python mirror): default 15-days-after-publication; clause overrides (`immediately`, fixed dates, delayed periods) quoted per act; *Tañada* publication anchor for post-1986 “upon approval” laws. Missing publication record = explicit gap, day stays unknown.
3. `Generated/Replay.lean`: snapshot chain per amended provision (as-made code + each amendment's resulting code as literals) with theorems that each step's code equals the splice computation. Repeal events recorded as `repealed` flags from replay state — **computed**, never copied from a consolidation's marks.
4. Mismatch report (`data/replay.json`): replayed current text vs each official consolidated copy that exists (Gazette amalgam headers, E-Library annotated pages, agency compilations labelled unofficial). Every delta is a candidate finding with both texts quoted; classify `replay-wrong / consolidation-editorial / witness-disagreement / unknown`.
5. G1 support: the seeded sample from P2 gets replayed texts attached for the human's later comparison; rulings stay provisional.

## Rules
An amendment applies only from its quoted operative words. Implied repeals (“inconsistent laws repealed”) are candidate edges, never applied edits. Effectivity gaps block the affected snapshot's date, not the whole replay — record and continue.

## Deliverables
`tools/apply_amendments.py`, `Model/Effectivity.lean`, `Generated/Replay.lean`, `data/replay.json`, mismatch candidates filed to the P7 queue (labelled unconformed).

## Acceptance
`lake build` exits 0; every pilot amendment event is either applied with quoted words or recorded unapplied with reason; replay-vs-consolidation report covers every pilot code that has a consolidation; effectivity computed for every event with a publication record.

## Do not
Do not import consolidated texts as transcription sources. Do not resolve implied-repeal candidates. Do not mark G1 passed.

## Report
Amendments applied/unapplied/gapped per code, mismatches found (quoted), effectivity gaps, biggest replay surprise.
