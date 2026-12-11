# 03 — Kernel

## Role
You prove text editing once, in the kernel, before any law is encoded. Everything above this phase rests on `splice_bytes`.

## Given
- Building skeleton (P0) with `Kernel/Text.lean` definitions (`enc`/`dec`/`Text`/`splice`/`has`)
- [docs/plan/01](../docs/plan/01-formalisation-architecture.md) §2

## Goal
Words as numbers with dated provenance: round-trip and splice theorems proved, `cite … at <day>` working, search working, timing measured.

## Steps
1. Prove in `Kernel/Text.lean`: `dec_enc` (decode∘encode on bytes <256), `enc_dec` on the image, `enc_injective`, `dec_append`, `dec_add_mul`, `dec_mod`, `Text.slice_bytes`, **`Text.splice_bytes`** (splice then bytes = take ++ new ++ drop), `has_sound`/`has_complete`, `contains` search + soundness both ways. Method may follow leanvidhan (Apache 2.0, credited); adapt names to this project's `Text` surface. No Mathlib.
2. Record the encoding decision at the top of the file: UTF-8 in full, length carried explicitly, granularity from the timing run (step 5).
3. `Kernel/Provenance.lean`: `Prov.at` (last snapshot on/before day), `versions`, `says` helpers. Do not assume snapshot count 1.
4. `Kernel/Cite.lean`: `Cite.check/checkAt` term API + the `cite name : <text> [at <day>] says "…"` macro elaborating to a proved `check … = true` with the quote as a literal code (kernel `decide` over `ofString` gets stuck — literals are load-bearing; measure and record). Day guard: before first snapshot = elaboration error.
5. Timing: `decide +kernel` on ~400-byte and ~3,000-byte provisions (literal vs `ofString`); record numbers + granularity recommendation (per provision vs per paragraph) in the file header and plan/01 §2.1. If whole-code checks would exceed build budgets, recommend CoyStan-style single-pass scans + trie oracles now, not later.
6. `Kernel/Search.lean`: find phrase positions (by day where meaningful); `Kernel/Examples.lean`: passing cites compile; a deliberately wrong quote documented with its exact readable error (commented out, verified by compiling then removing).

## Rules
No `sorry`, no `native_decide`, standard axioms only. Theorems proved once, generally — never per-provision. The kernel must not import Generated/ or know what a statute is.

## Deliverables
`Kernel/{Text,Provenance,Cite,Search,Examples}.lean`, timing note in plan/01 §2.1, root import updated.

## Acceptance
`lake build` exits 0; `bash tools/audit.sh` exits 0; wrong-quote example fails with the documented error when uncommented in a scratch copy; timings recorded.

## Do not
Do not transcribe law text here beyond Examples' toy strings. Do not bake day-selection semantics that assume one snapshot.

## Report
Theorems proved, timings table, granularity decision, macro semantics (incl. at-day behaviour at both sides of the first snapshot).
