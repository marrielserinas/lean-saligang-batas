# 02 — Prior art

Three projects define the method. All read in the browser, 2026-12-11.

## 1. leanvidhan (India) — replay

github.com/Kuberwastaken/leanvidhan. The 1949 Constitution + 106 amendments as 710 exact edits; 16,261 lines of Lean 4.36, no Mathlib, zero `sorry`; 2,623 rules noted beside the text; findings include 2,321 stale/broken references, 23 articles where the printed edition disagrees with replay, and a corpus of 206 readable private-member bills run as bills. Kernel: text as a base-256 `Nat` with length; `dec`/`enc`; `splice_bytes` proved once. Site: scrubber over the replay + bill editor. **What we copy:** kernel design and proof obligations, `#lint`/`#test` command UX, mutation testing, three-engine agreement discipline, site shape. **What differs:** Philippines statutes replay; the Constitution (previous project here) did not.

## 2. CoyStan/lean-mexican-law (Mexico) — generated structure + confirmed defects

824 statutes (475 federal, 349 state incl. all 32 state constitutions); 261,217 articles; 67,591 extracted citations (52,017 intra-law, 15,574 cross-law); **255 confirmed defects, 0 unverified shipped**. Pipeline, in order:

0. **Pin** an upstream corpus commit + SHA-256'd enrichment manifests; findings header prints cutoff date, toolchain, pinned commit.
1. **Extract** citations from plain text with spans, matched text, pattern ids, confidence tiers (official texts carry no markup — every reference is an extraction).
2. **Generate** Level-1 Lean: one module per law (structural lists only — keys, repealed flags, fractions, paragraph counts), Python-computed expected fault lists written *as theorem statements*; `lake build` fails unless kernel `decide +kernel` recomputes the same lists. Default fault status marshalled as `unverified`.
3. **AI triage** (eight parallel reviewers, no network/gazette): categories `parser_error / cites_other_law / cites_other_unit / possible_drafting_error / unclear`; merge gate keeps a verdict only if its evidence quote occurs in the seen context. AI can never confirm.
4. **Official verification**: entries carry `citing_quote`, `target_finding`, `official_dates` (gazette + date per change), `verified_by`. Only these land in `confirmed_defects.csv`.
5. **Hand findings modules**: minimal encodings in integer minor units (centavos, basis points) proving cliffs/dead zones/contradictions — e.g. a $0.01 raise dropping net pay $235.52; CPEUM Art. 94 vs Art. 97 presidency-term contradiction; an empty pension band. Plus a bill linter replaying historical breakages, and mutation proofs (8 injected failure modes caught).
6. **Audit gate**: `tools/audit.sh` greps away `sorry`/`native_decide`/custom axioms/`@[extern`/`implemented_by`; `Audit.lean` `#print axioms` over headline theorems must show only the three standard axioms.
7. **Deterministic exports** (faults CSV/JSONL/SQLite with self-test SHA checks; site data; freshness checks).
8. **Tiered build** for large generated modules (size-tiered parallelism, RAM-safe).

**Gaps we will not copy:** the audit grep is non-recursive (their `Gen/` modules unscanned) and axiom-printing covers only 77 headline theorems; their repealed-flags lean on Mexican consolidations that mark derogations inline — Philippine sources don't, so repeal state must be *computed* (P5), not read off the page. Their `basis` column taxonomy — `proved / mechanical / reading` — is adopted verbatim here.

## 3. Lexifina US-law audit — taxonomy and double-reading

Blog: “Formally detecting logical errors in US law” (5 Dec 2026), plus sibling posts on tax-loophole search and a Gödel-snapshot formalization. Method in one paragraph: encode all US federal law (302,443 sections, 2.6M subdivisions) in Lean; every reference list carries a theorem that each cited provision exists and is in force (1,214,903 pass; failures proved); each section's words become typed rules quoting exact words (2,175,207 rules); errors are found by four methods — **proved** in Lean, **mechanical** script patterns (read before counting), **official notes** (publisher's own errata), and **reading confirmed by a second reading** — and curated by class:

| Class | Count |
|---|---|
| Semantic — conflicting figures | 992 |
| Semantic — conflicting rules | 722 |
| Semantic — circular definitions | 346 |
| Semantic — vacuous conditions | 167 |
| Semantic — conflicting definitions | 63 |
| Reference (self/mis-aimed/no antecedent) | 55 |
| Text / Temporal / Designation | 20 |
| **Total logic errors (double-read)** | **2,365** |

Origin tracing matters: ~1 in 5 errors names its exact introducing amendment; 5,934 broke *later* when another law removed/moved their target. Their bill-lint demo (H.R. 930: 7 errors → 7 fixes → passes) is the UX target for our editor. The tax-loophole post adds: models rebuilt from source on every amendment (freshness as a pipeline stage), candidates re-derived inside Lean so they cannot be search artefacts, and a human reviewer reading the actual provision before anything is claimed.

## 4. What to copy, what to fix

Copy: pinning, span-provenanced extraction, generate-expected-faults-as-theorems, triage-never-confirms conveyor, confirmed-only publishing, integer-minor-unit numeric modules, tiered builds, bill linter, freshness stage. Fix on day one: recursive audit scope, axioms over *all* exported theorems, repeal state computed by replay (not read off consolidations), single generated module registry (CoyStan maintains its module list in several places — drift-prone), and an explicit `basis` + `verified_by` honesty schema (if an LLM verified it, the schema says so).
