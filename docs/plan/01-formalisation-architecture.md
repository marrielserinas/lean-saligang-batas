# Plan 01 — Formalisation architecture

How the Lean side is put together. Read with [BLUEPRINT §6](../BLUEPRINT.md#6-architecture) and prompts 03–06, 08.

## 1. The layers

```
  Findings    │ confirmed defects · cliff modules · bill linter results   │ what the site reads
              ├────────────────────────────────────────────────────────────┤
  Language    │ amend / repeal clauses · #lint · #test · statute form      │
              ├────────────────────────────────────────────────────────────┤
  Generated   │ per-law structural modules · refs · replay · inventory     │ Level 1 (proved scans)
              ├────────────────────────────────────────────────────────────┤
  Kernel      │ Text · dated Prov · Cite (`cite … at day`) · Search        │
```

Each layer depends only on the ones below it. Nothing in `Kernel` knows what a statute is.

## 2. Kernel

### 2.1 Text

A provision's characters become a `Nat` (UTF-8 bytes, base 256, least significant first, length kept beside the number — a bare number cannot distinguish `[0]` from `[]`). Copy leanvidhan's encoding and proof method (Apache 2.0 credit in NOTICE): `dec_enc`, `enc_dec` on the image, `splice_bytes` (splice = take ++ new ++ drop), `has`/`contains` substring checks. No Mathlib.

Practical concern (measured in the predecessor project, same kernel): kernel `decide` over `Text.ofString` values gets stuck (well-founded `ByteArray.toList` won't unfold); over `⟨len, code⟩` literals it is fast (~2s baseline per 400-byte text, growing with scans, not size). **All generated proof data is therefore literals**, and the `cite` macro converts quoted strings to literal codes at elaboration time. Phase 3 re-measures and records timings; big codes (Civil Code: 2,267 articles) use per-provision texts and CoyStan's tiered build (size-tiered parallelism, chunked defs, `set_option maxRecDepth` only where measured necessary).

**P3 timing record (2026-12-11, repository machine, `lake env lean` wall time incl. ~2s startup):** literal `⟨len, code⟩` `contains` decide: ~400B 3.26s, ~3,000B 4.42s. `Text.ofString`: ~400B 64.29s, ~3,000B heartbeat timeout at `whnf`. Default `maxRecDepth` (512) fails both forms at ~400B; generated modules therefore carry `set_option maxRecDepth 100000` (measured necessary). Granularity: per provision. Deviation from §2.2 sketch: `Snapshot` also carries `len`/`code` (its text), so `cite … at <day>` can select text by day.

### 2.2 Provenance and dated snapshots

```lean
inductive Source | gazette | elibrary | lexifinaPin
structure Snapshot where
  day : Nat              -- effectivity day YYYYMMDD
  source : Source
  sha256 : String        -- of the source file
  amendingLaw : Option LawId
structure Prov where snaps : Array Snapshot
def Prov.at (p : Prov) (d : Nat) : Option Snapshot
```

A provision's history starts at enactment (source = official witness of the as-made text) and gains a snapshot per applying amendment (P5). `cite heirs : <text> at 19980101 says "…"` selects via `Prov.at`; days before the first snapshot are elaboration errors.

### 2.3 Generated structural modules (Level 1)

Per law, generated from `data/` by `tools/gen_lean.py` (CoyStan pattern, hardened):

- Structural data only: article keys in document order, repealed flags *as computed by our replay* (never copied from a consolidation's marks), fracción/inciso markers, paragraph counts, section paths (Book/Title/Chapter reconstructed from official headings — lexifina omits headings, so P2 records them from W1/W2).
- Expected fault lists computed in Python and written into the module as theorem statements; `lake build` fails unless the kernel recomputes the same lists (`scanRefs`, duplicate-key scan via trie oracle to avoid O(N²) list lookups — CoyStan's `ByteTrie` pattern).
- One module registry generated from one list — registering a law updates exactly the places the generator owns; no hand-maintained module lists (CoyStan's drift pitfall).

### 2.4 Hand findings modules (Level 2)

One file per defect family, zero generated imports: amounts in minor units (centavos), rates in basis points, dates as YYYYMMDD, schedules as `Fin`-indexed bracket lists. Theorems are of two kinds: concrete witnesses by `decide` (this input cliffs by exactly ₱X), and universal claims by monotonicity lemma + `omega` + endpoint `decide`s. Every module header carries provenance: law, gazette date, quoted words, and the dual-reading note where an IRR/circular plausibly alters practice.

## 3. Language — the bill

```
amend pd442.art-285 replace "…" with "…"
repeal ra1234.sec-5
#lint <bill>    -- dangling refs created; refs stranded elsewhere; duplicate numbers
#test <bill>    -- Charter/structural tests re-asked inside the bill
```

`#lint`/`#test` follow leanvidhan's command pattern (ballot evaluated at elaboration via the `implemented_by evalExpr` trick; findings logged as info — what must be trusted is proved when the bill's own theorems compile). CoyStan's linter additionally *replays historical breakages*: our P8 acceptance includes re-running the linter on past amending laws and recovering their known stranded references.

## 4. Model

| File | What it states | Why a model, not a test |
|---|---|---|
| `Effectivity.lean` | The 15-day default, per-act overrides, *Tañada* publication anchor, date arithmetic with leap rules | Publication records are data; the rule combining them is a reading |
| `Replay.lean` | Amendment application as splice operations in effectivity order; snapshot derivation | The *mechanism* is proved; which amendments exist is data (P2/P5) |
| `Schedules.lean` | Bracket/cliff programme templates (payroll, contributions, penalties) | Instantiations are findings (Level 2), templates are machinery |

Rule-reading (typed rules: duty/permission/definition/penalty quoting exact words) lives in `data/rules/`, not Lean types — Level 3 readings are data with provenance, promoted to findings only through the conveyor (plan/02).

## 5. Generated files and the reproducibility rule

`Generated/` is written by `tools/gen_lean.py` from `data/`; nothing in it is edited by hand. `python tools/gen_lean.py --check` (in `tools/audit.sh`) regenerates to a temp dir and diffs — drift fails the build. `data/references.csv` and fault CSVs are likewise generated outputs with committed hashes; hand edits are corruption, detected by regeneration.

## 6. Build and audit

```sh
lake build                 # tiered for large modules; target minutes, not hours
bash tools/audit.sh        # layer 1: recursive grep (sorry/native_decide/axiom/extern/implemented_by... generated included)
                           # layer 2: lake env lean Audit.lean — #print axioms over ALL exported headline theorems ⊆ {propext, Classical.choice, Quot.sound}
python tools/gen_lean.py --check
```

`Audit.lean` at the root is the human-readable summary (line counts, theorem counts by level, axiom list, mutation score, reproducibility) — its output is what the site footer prints, so site numbers and build numbers cannot diverge.
