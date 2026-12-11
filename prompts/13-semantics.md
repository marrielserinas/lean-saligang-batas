# 13 — Semantics: contradictions, proved (pivot phase, owner-directed 2026-12-11)

## Role
Owner pivot: the referential layer (P0–P12) is done; this phase does what
the reference audits (CoyStan, lexifina US) are known for — finding
*semantic/logical* defects in the statute book and proving the mechanical
core of each: conflicting figures, count-vs-list mismatches, empty ranges,
circular/conflicting definitions, vacuous conditions.

## Given
- Pilot corpus + conveyor (P0–P12), taxonomy in docs/plan/02 §3.

## Goal
Every candidate from tools/semantic_scan.py is read by the agent, filed
exactly once (confirmed_defect / corpus_gap / extractor_error /
unverified-with-reason), and every confirmed numeric conflict is proved
in Lean (Findings/Semantics.lean) + shipped via the conveyor
(verification record → faults/confirmed_defects.csv → site).

## Steps
1. Run tools/semantic_scan.py. Read EVERY candidate in context.
2. Confirm only mechanical cores: words≠numerals amounts (both values
   quoted), stated count≠list length (both quoted), empty numeric range
   (bounds quoted), definition cycles/conflicts (both definitions quoted).
   Each confirmation needs citing_quote verbatim in data/laws + official
   witness dates (fingerprint record or browser check) in decisions.json.
3. Findings/Semantics.lean: one theorem per confirmed numeric conflict
   (encoded values unequal by decide) + contains-quote theorems.
4. Rerun triage/export/site; update counts. Report candidates by class,
   confirmed list quoted exactly, and any class with zero confirmed
   (stated plainly, with scan counts).

## Rules
No semantic *legal* conclusion (no "provision X prevails"): state both
texts and the mechanical contradiction, stop. Agent readings are labelled
`reading (agent)`; numeric cores are `mechanical`/`proved` only where Lean
decide carries them. Unverified stays unshipped.
