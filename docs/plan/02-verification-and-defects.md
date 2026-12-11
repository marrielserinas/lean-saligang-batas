# Plan 02 — Verification, the conveyor, and defects

How a candidate becomes a finding, and how the project stops itself from publishing its own errors. Read with prompts 06–08, 11.

## 1. The epistemic labels (every claim, everywhere)

Every number and defect carries one verification word (CoyStan's `basis` column, adopted):

| Word | Meaning | Ships as finding? |
|---|---|---|
| `proved` | A Lean theorem, kernel-checked (`decide +kernel` over literals, or a general proof) | Yes |
| `mechanical` | Deterministic script over pinned data (scan, pattern, graph query); re-runnable, hash-pinned | Yes, labelled |
| `reading` | A human/LLM reading of quoted words, confirmed by a *second independent* reading against the official text | Yes, labelled, with both readers recorded |
| `unverified` | Candidate only (single reading, extractor hit, AI triage) | **No** — queue only |

## 2. The conveyor (candidates → confirmed)

```
extract (spans + matched_text + pattern_id, never bare conclusions)
  → mechanical filters (resolution, duplicates, figure/list patterns)
  → AI/human triage (parser_error | cites_other_law | cites_other_unit |
                     possible_drafting_error | unclear)
       gate: a verdict is kept only if its evidence quote occurs verbatim
             in the context the reviewer saw
  → official verification record (citing_quote + target_finding +
    official_dates + verified_by + verified_date)
  → confirmed_defects.csv (generated; the only defect list the site reads)
```

Rules copied from CoyStan/lexifina, hardened:

- Triage models have no network and no gazette; they may only triage. “Prefer unclear over guessing” is in the triage prompt verbatim.
- Promotion requires the primary sources: the citing provision's exact words and the rival official text (repeal/renumbering instrument with gazette date). `verified_by` says who/what verified — if a model-assisted pass, the schema says so; “confirmed” never outruns its evidence.
- Taxonomy separates real defects from corpus problems: `confirmed_defect` vs `corpus_gap` (official text valid, our extraction/consolidation stale) vs `extractor_error`. All three classes are published counts; only the first is a finding about the law.
- Corrections are public (`CORRECTIONS`-style log in P11): when a confirmed defect is shown wrong, it moves class with a dated note, never silently disappears.

## 3. Defect taxonomy (adopted from lexifina US, adapted)

| Class | Subtypes | Discovery method |
|---|---|---|
| Reference | dangling (target nonexistent/repealed), mis-aimed (wrong target survives), no antecedent, self-reference | proved (graph) — ships first |
| Structural | duplicate subdivision numbers, missing/garbled numbering sequences | proved (scan theorems) |
| Semantic — figures | count-vs-list mismatch, same figure stated two ways, unit-conversion mismatch | mechanical pattern + double reading |
| Semantic — definitions | circular definitions, conflicting definitions, defined term never used / used undefined | mechanical graph + double reading |
| Semantic — rules | conflicting duties on same conduct (candidate only unless arithmetic/temporal), vacuous conditions (empty ranges) | reading; arithmetic cases proved as Level-2 modules |
| Temporal | effectivity already past at enactment, spent provisions still cited as live | computed from effectivity records |
| Text | substitution slips, missing/extra words where sense is recoverable | double reading |

## 4. Mutation discipline

Two mutation suites, both published with scores as `rejected/total`:

1. **Corpus mutation** (`tools/mutate.py`): byte/text mutants per provision (delete/duplicate/transpose/digit/capital/drop-word/insert-space), reference mutants (retarget to nonexistent), effectivity mutants (shifted dates). Copies only; corpus hash before/after must match.
2. **Spoilt bills** (`data/spoilt/`): ≥200 bill variants with mutated anchors/targets; the linter and the JS engine must refuse each with the same reason class. CoyStan's scanner-mutation module (8 injected failure modes proved caught in Lean) is the P7 template for the Lean side.

Every survivor gets a written explanation in `data/survivors.json`; an unexplained survivor blocks G4.

## 5. Freshness (P12, designed now)

Statutes change under the corpus. The pipeline watches official sources for new amending instruments touching pilot laws, re-extracts, regenerates affected modules, and re-runs the audit — lexifina's rebuild-on-effectivity discipline, with `check_freshness`-style collision/missed-update reports. A finding's `official_dates` are re-verified at each rebuild; changed status is a visible diff, not a silent edit.

## 6. Review checklist (P11 gate G5, abbreviated)

Limits section true and in full-size type; no-lawyer statement or named reviewer; every shipped defect has queue-trail (candidate → triage → verification record); every site number traces to a theorem or named script; corrections workflow tested with one real correction; deployment reproducible from a clean clone.
