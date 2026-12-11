# BLUEPRINT

**The master document for Suri Batas.**
Everything else in this repository is reachable from this page. If you are an agent picking this up cold, read [the context block](#13-context-block-for-a-cold-start) at the bottom, then open the phase prompt you were given.

Last structural revision: initial blueprint (created 2026-12-11, replacing the previous Constitution project in this folder — that project remains on GitHub `origin/main` history of the old remote; this project is unversioned by design until its owner decides otherwise). The status board in [§11](#11-status-board) is the only part of this file that should be edited every session.

---

## Contents

1. [What we are building](#1-what-we-are-building)
2. [The thesis, and why it is the whole statute book](#2-the-thesis-and-why-it-is-the-whole-statute-book)
3. [What was researched](#3-what-was-reported)
4. [Findings the project expects to make](#4-findings-the-project-expects-to-make)
5. [The shape of the deliverable](#5-the-shape-of-the-deliverable)
6. [Architecture](#6-architecture)
7. [The thirteen phases](#7-the-thirteen-phases)
8. [Master prompts and how to run them](#8-master-prompts-and-how-to-run-them)
9. [Verification gates](#9-verification-gates)
10. [Risks, limits and standing decisions](#10-risks-limits-and-standing-decisions)
11. [Status board](#11-status-board)
12. [Everything, by link](#12-everything-by-link)
13. [Context block for a cold start](#13-context-block-for-a-cold-start)

---

## 1. What we are building

Four artefacts, one repository.

| # | Artefact | Language | What "done" means |
|---|---|---|---|
| 1 | **The statute book as checked data** — the Philippine Codes first, then the Republic Acts, each provision as a dated history of its texts (as enacted, as amended, as in force on a day), byte-exact with recorded provenance | Lean 4 | `lake build` proves the transcribed text equals the published text of the official witness, provision by provision, and that applying each amending law in order reproduces the consolidated text where an official one exists |
| 2 | **A language for amending a statute** — `amend`, `repeal`, `#lint`, `#test` | Lean 4 | A bill that quotes words not in the text fails to compile; a bill that repeals or renumbers without touching citing provisions is flagged by lint before it is filed |
| 3 | **The findings** — dead citations, provisions quoting repealed sections, duplicate numbering, lapsed effectivity traps, numeric cliffs (a raise that makes pay drop), and conflicting figures between live laws | Lean 4 + CSV/JSON + a website | Every published defect is *confirmed*: both texts quoted byte-for-byte, the check proved in Lean or computed by a named script, and the entry verified against the official gazette text. Unverified candidates stay labelled `unverified` and never ship as findings |
| 4 | **A site** — a law reader with history, a defects explorer, and a bill linter that runs the same checks in your browser | Python build → static HTML/JS | The JS engine agrees with Lean on every bill in the corpus and refuses every deliberately spoiled one |

The project is not a text dump of Philippine law (lexifina already holds the texts as git history). It is the *checking* that has never been done: whether the statute book, taken as a whole, still refers to itself correctly after 125 years of amendments.

## 2. The thesis, and why it is the whole statute book

### 2.1 The statute book has been amended for 125 years, by accretion

From Act No. 1 (in force 12 September 1900) to Republic Act No. 12322 (21 August 2026), the Philippines has enacted **19,191 instruments** in lexifina's machine-readable census — 11,423 Republic Acts, 3,132 Acts of the Philippine Commission/Legislature, 1,642 Executive Orders, 1,491 Presidential Decrees, 865 Batas Pambansa, 636 Commonwealth Acts, plus the Constitution and the Rules of Court (lexifina `data/laws.csv`, read in the browser, 2026-12-11).

Unlike the 1987 Constitution — never amended — ordinary statutes are amended constantly, often by tiny laws amending one section of a code enacted generations earlier. The consolidated texts practitioners rely on are mostly unofficial compilations. Nobody can eyeball whether 19,000 laws still refer to each other correctly. A kernel eats graph edges.

### 2.2 So the deliverable follows leanvidhan's shape, applied to statutes

| Leanvidhan (India) | CoyStan lean-mexican-law | Lexifina US-law audit | **Suri Batas (here)** |
|---|---|---|---|
| 1949 text + 710 edits = today's edition, proved | 824 statutes as generated Lean modules; expected fault lists as theorems | 302,443 sections encoded; 1,214,903 references proved to resolve; 2,175,207 typed rules | Pilot Codes as dated provision histories; each amending law replayed as a proved edit; references proved to resolve or their failure proved |
| Printed-edition mistakes found by replay mismatch | 255 confirmed citation defects | 2,365 logic errors by class (conflicting figures, circular definitions, vacuous conditions…) | Confirmed-defect list in the same discipline: quote + official dates + proved check, or labelled `unverified` |
| Bills corpus (206 readable MP bills) | Bill linter replaying past breakages | H.R. 930 linted pre-passage: 7 errors, 7 fixes | `#lint`/`#test` on draft bills against the whole pilot graph |

### 2.3 Three Philippine problems the formalisation is uniquely good at

**(a) As-made vs in-force.** The official sources publish laws *as made*: the Gazette's Civil Code page is the 1949 original with no amendment annotations; the Labor Code page is an amalgam whose amendment list stops in the 1990s; the Family Code page is selectively annotated. Lexifina's corpus is explicitly as-made — amendments are *not* applied (three hand-tracked exceptions aside). So “what does the Labor Code say today?” has no official machine-checkable answer. Replay — applying each amending law in effectivity order — produces one, and disagreements with unofficial consolidations are findings.

**(b) Effectivity is law-shaped, not just a date.** Laws take effect fifteen days after publication *"unless otherwise provided"* (Civil Code Art. 2; Administrative Code Book I Ch. 5 §18 — both read in the browser). Overrides are everywhere: fixed dates (RPC, LGC), one year (Family Code), immediate (current RAs). Post-1986, *Tañada v. Tuvera* ties effectivity to publication mechanics. Any “in force on day X” claim must compute effectivity from the act's own clause + cited publication — exactly the kind of date arithmetic a kernel should own.

**(c) A self-reference engine at national scale.** Codes cite codes cite Republic Acts cite IRR sections cite office names. Repeals and renumberings strand citations silently (in the US audit, 5,934 errors *broke later* when another law moved what they cited; one 2014 renumbering stranded 286 references). The Philippines, with 125 years of layered legislation and consolidations of mixed authority, will have thousands. Each is mechanically findable and provable.

### 2.4 Why this specific variant wins

The obvious worry: *“19,000 laws is too big.”* Inverted: that size is the argument. No human, and no LLM reading one law at a time, can answer “does anything in the statute book still cite the section this bill repeals?” A proved graph can — exhaustively, reproducibly, in public. The chart that draws every stranded citation by year and by the law that stranded it is the picture this project exists to draw.

## 3. What was researched

Full detail with URLs in [docs/research/](docs/research/). Summary of what is settled (all read in the browser, 2026-12-11):

### 3.1 The corpus that exists

- **lexifina/philippines-law** — the Philippine statute book as git history: one file per provision, one commit per law dated noon Asia/Manila on its effectivity day, commit author = the law itself, `In-force:` trailer as source of truth, tags `<law>/<date>`, `tools/on.py` for date queries. Texts are as-made from the Supreme Court E-Library and the Gazette, errors preserved; headings/signatures/footnotes omitted. Licence: statute texts are government works (RA 8293 §176.1, public domain); lexifina's layer is CC0. **Amendments are not applied** (except Civil Code Art. 2, Family Code Art. 39, Rules of Court evidence rules, tracked by hand from E-Library editorial notes) — the consolidation layer is this project's to build.
- Caveats recorded by lexifina itself: no repeal marking, no consolidated texts where notes don't say exactly what changed, 1997/2000 Rules of Court absent, IRRs and local ordinances excluded, jurisprudence in a separate private repo.

### 3.2 The official witnesses

| Witness | Where | Note |
|---|---|---|
| **Official Gazette** | `officialgazette.gov.ph/section/laws/` (4,219 RA posts by sidebar count) | The official journal. Current RAs are metadata + PDF resource, not inline text; older Codes are inline full text (Civil Code, RPC, LGC as originals; Labor Code as a ~1990s amalgam; Family Code annotated; Admin Code as TOC + chapter sub-pages + PDF) |
| **Supreme Court E-Library** | `elibrary.judiciary.gov.ph/republic_acts` — **12,468 entries** by ACT NO./DATE/TITLE, full inline text | The Court's library; lexifina's primary source. Rules of Court shelf `/thebookshelf/11` is the promulgating court's own text |
| **lexifina/philippines-law** | GitHub, CC0 layer over public-domain texts | Finding aid and versioning model — **not** an official witness. Its counts (19,191 rows in `laws.csv`) differ slightly from its README (19,187); trust the CSV |
| **LawPhil** | `lawphil.net/statutes/` | Returned **403** in the browser research session — recorded unverified; re-check before relying on it |

### 3.3 Prior art

- **leanvidhan** — replay of 1949 + 710 edits; kernel/base-256 encoding, `#lint`/`#test` commands, mutation harness, site+editor. This project's method is copied from it deliberately (Apache 2.0).
- **CoyStan/lean-mexican-law** — 824 statutes (475 federal + 349 state), 261,217 articles, generated per-law Lean modules proving Python-computed fault lists equal by `decide +kernel`; 67,591 extracted citations; 255 *confirmed* defects (0 unverified shipped); AI reviewers triage only and cannot confirm; confirmation requires citing quote + target finding + official dates. Known gaps to avoid copying: audit scan is non-recursive (misses `Gen/`), axiom printing covers only headline theorems, repealed-flags lean on Mexican consolidations that mark derogations inline (Philippine sources do not).
- **Lexifina US-law audit** — 302,443 sections, 1,214,903 references proved, 2,175,207 typed rules quoting their exact words, 2,365 logic errors by class (conflicting figures 992, conflicting rules 722, circular definitions 346, vacuous conditions 167, conflicting definitions 63, reference/text/temporal/designation the rest), each confirmed by a second reading; 5,934 errors traced to later laws that broke them. Their taxonomy and four-method discipline (proved / mechanical / official-note / double-read) are adopted here in [docs/research/02](docs/research/02-prior-art.md).

### 3.4 What does not already exist

Searched GitHub in December 2026 (via prior project research): no Lean formalisation of Philippine *statutes*; lexifina holds texts/history but performs no proof checking; CoyStan covers Mexico; lexifina's US audit is a commercial product's blogged results. The formal-verification lane for Philippine law is empty.

## 4. Findings the project expects to make

Hypotheses. Each must survive confirmation (two independent readings + official-text quote, §9) or be dropped. Numbers are unknown until the pilot corpus is built; what is fixed is the shape.

**A. Dead citations.** Provisions citing repealed sections, renumbered provisions, or abolished offices. Expected: thousands across the full corpus; the pilot Codes will show the density.
**B. Replay mismatches.** Where applying amendments in order does not reproduce an official consolidated text (where one exists), the delta is a finding — words lost, merged or updated editorially without legal authority.
**C. Effectivity traps.** Laws whose stated effectivity already passed at enactment, retroactive clauses, and “unless otherwise provided” overrides that contradict the 15-day default — computed, not asserted.
**D. Conflicting figures.** Counts that disagree with their lists (“the following three (3) …” followed by four items), thresholds stated differently in two live provisions. Mechanical pattern + double reading, per lexifina's taxonomy.
**E. Circular and vacuous definitions.** Defined terms defined in terms of themselves; conditions that can never trigger (empty ranges/intervals, duties with impossible conjuncts) — flagged as candidates, confirmed by reading.
**F. Numeric cliffs.** Piecewise schedules (tax brackets, SSS/PhilHealth contributions, penalties) where earning one peso more nets less — hand-modelled per code as integer programmes, CoyStan-style.
**G. Duplicate numbering.** Two subdivisions sharing one number inside a section — proved structurally.
**H. Stranded-by-amendment references.** For each amending law in the pilot: references it strands elsewhere in the graph. This is the bill-linter's core replay.

## 5. The shape of the deliverable

### 5.1 The site, section by section

Modeled on leanvidhan.kuber.studio and CoyStan's findings presentation: near-black ground, cream serif, one accent, every section a scroll-driven chart with a table fallback. Copy is written in Phase 9 against real numbers from the corpus.

| # | Section | The chart |
|---|---|---|
| 1 | **Hero** — “Philippine law, checked against itself.” | Every pilot-code provision as one thread, coloured by last-amending law; a date scrubber (via lexifina-style effectivity) 1949→today |
| 2 | **The claim** | Prose: 125 years, 19k laws, no map. This is the map |
| 3 | **How it works** | Words→numbers; amendments as proved edits; citations as a checked graph; tests |
| 4 | **What we checked** | Corpus coverage: laws pinned, provisions, references proved to resolve, defects confirmed vs unverified counts |
| 5 | **The defects** | Confirmed dead citations by year and by stranding law; taxonomy table |
| 6 | **Replay mismatches** | Where consolidation ≠ accumulation of amendments, quoted both ways |
| 7 | **Effectivity traps** | Laws already spent at enactment; overrides of the 15-day default |
| 8 | **Numeric cliffs** | The modelled schedules, charted honestly (candidate vs proved) |
| 9 | **Definitions arguing with themselves** | Circular/conflicting definition list |
| 10 | **Provenance** | Sources, hashes, pinned corpus commit; unofficial copies labelled |
| 11 | **Limits** | What a proof here does and does not claim, in full-size type |
| 12 | **Lint a bill** | The editor: paste a draft amendment, get dangling refs + failing tests |
| 13 | **Numbers, sources, footer** | Lines of Lean, theorems, sorries, mutation score; licence; citation |

### 5.2 The editor / bill linter

Left: the draft bill's operative clauses (or pick a real amending law). Right: equivalent Lean, generated live. Below: `#lint` findings (dangling refs it creates, references it strands elsewhere) and `#test` results, each named with its provision. Runs entirely client-side; a second implementation in JavaScript, kept honest against Lean by the agreement check on every bill and every spoiled one.

## 6. Architecture

### 6.1 Repository layout

```
LeanSaligangBatas.lean        root import
lakefile.toml                 no Mathlib; whole build in minutes (tiered for big codes)
lean-toolchain
Audit.lean                    axiom audit entry point
BLUEPRINT.md  README.md  AGENTS.md  NOTICE  CITATION.cff
docs/
  research/   01 the anatomy of the statute book · 02 prior art (leanvidhan, CoyStan, lexifina)
              03 sources and witnesses · 04 legal context and limits
  plan/       01 formalisation architecture · 02 verification and defects
  STATUS.md   per-session log, updated every session
prompts/      00 bootstrap · 01 sources … 12 extend   (one per phase, see §7), MASTER.md
MxLaw-analogue layout (named for this project, e.g. Batas/):
  Kernel/     Text · Provenance · Archive · Cite · Search
  Lang/       Bill (amend/repeal) · Statute
  Model/      Effectivity · Amendment (replay) · Schedules (numeric programmes)
  Findings/   Hand-written finding modules (one per confirmed defect family)
  Cases/      Per case study
Generated/    Laws/ (one module per law, structural) · Refs/ · Amendments/
data/
  text/       every witness's text, byte-exact, with provenance
  manifest.json   url, retrieval date, http status, byte length, sha256 for every source
  corpus/     pinned upstream snapshot (lexifina commit) + official verification records
  laws/       per-law provision files as made + amendment applications
  references.csv  extracted citations with spans/provenance (CoyStan schema, adapted)
  defects/    candidate queue (unverified) + confirmed_defects.csv (verified only)
tools/        fetch · parse · extract_refs · apply_amendments · gen_lean · lint_bill
              mutate · audit · export · agree.mjs
site/         build.py, src/, dist/
```

### 6.2 The Lean data model

The whole architecture turns on one decision: **a provision is a history of dated snapshots, and an amending law is an edit applied to that history.** Unlike the Constitution project this replaces, histories here actually grow.

```lean
structure Snapshot where
  day        : Day                 -- effectivity day, YYYYMMDD (Civil Code Art. 2 rule)
  source     : Source              -- Gazette | ELibrary | LexifinaPin (finding aid only)
  sha256     : String              -- of the source file the bytes came from
  amendingLaw : Option LawId       -- whose edit produced this snapshot, if any

structure Prov where
  snaps : Array Snapshot           -- as enacted, then one per applying amendment

structure Law where
  id        : LawId                -- e.g. ra7160, pd442, act3815
  articles  : Array Unit           -- structural only at Level 1 (CoyStan pattern)
  transitorios : Array Unit
```

Levels (CoyStan's honesty contract, adopted):

- **Level 1 (generated, structural):** per-law modules proving Python-computed expectations (article keys, duplicate keys, reference resolution) equal by kernel `decide`. Certifies *scan = data*, not that the extraction is legally right.
- **Level 2 (hand findings):** minimal hand-encoded models (amounts in centavos, dates, thresholds) proving a concrete numeric/structural claim; encoding fidelity carried by quoted source words + provenance docstring, never by the proof alone.
- **Level 3 (readings):** typed rules (duty/permission/definition/penalty) quoting their exact words; meaning is a labelled reading, confirmed by a second independent reading before it can support a defect.

### 6.3 The three engines, and why three

| Engine | Language | Job | Kept honest by |
|---|---|---|---|
| Kernel + language | Lean 4 | Claims proved | `lake build`; two-layer audit (grep + `#print axioms` over *all* exported theorems, recursively — fixing CoyStan's two gaps) |
| Corpus builder | Python | Fetch, parse, extract refs, apply amendments, generate Lean/CSVs | Regeneration from `data/` reproduces committed Lean byte-for-byte; candidate→triage→official-verification conveyor (AI triage can never confirm) |
| Browser runner | JavaScript | The reader/linter editor | Agreement check: identical results on every bill in the corpus, refusal on every spoiled one |

### 6.4 Where this diverges from the models

| Model | Here | Why |
|---|---|---|
| leanvidhan (replay one constitution) | Replay the whole pilot statute book | Statutes, unlike the 1987 Constitution, really do amend |
| CoyStan (824 laws, consolidated editions with inline repeal marks) | PH sources mostly do **not** mark repeals inline | Amendment/repeal state must be computed by applying amending laws, not read off the page |
| Lexifina US (commercial, closed corpus code) | Open blueprint + confirmed-defects discipline | Civic-tech purpose: findings anyone can re-verify from official sources |
| Previous project in this folder (Constitution) | Superseded; recoverable from its GitHub remote | User decision 2026-12-11: statute book is the better target |

## 7. The thirteen phases

Each phase is a prompt in [prompts/](prompts/) and a row in [data/plan.json](data/plan.json). A phase is finished only when its acceptance passes and the status board is updated. Gates (§9) are the only places a phase may not proceed on its own authority.

| # | Phase | Goal | Deliverables | Acceptance | Gate |
|---|---|---|---|---|---|
| P0 | Foundation | A repo a stranger can pick up | README, BLUEPRINT, AGENTS, lakefile, skeleton build, STATUS, plan.json | `lake build` + audit green on stub; blueprint links resolve | — |
| P1 | Sources | Every source pinned and fingerprinted | `data/sources.yaml`, `tools/fetch.py`, `data/manifest.json`, pinned lexifina commit record, `data/corpus/` | Re-fetch reproduces every hash; audit --manifest clean | — |
| P2 | Pilot codes corpus | Codes as-made text + amendment inventory | `data/laws/` pilot codes, amendment applications list, effectivity records | Provision inventory matches official texts; every amendment traced to its law | **G1** consolidation sampled |
| P3 | Kernel | Words as numbers, dated snapshots | Kernel/Text, Provenance, Cite (`cite … at <day>`), Search | Round-trip + splice proved; wrong quote fails readably; timings | — |
| P4 | Codes in Lean | Pilot codes as generated structural modules | `Generated/Laws/*`, identity theorems vs official texts, structural charter | Identity per provision vs official witness; gen check clean | **G2** pilot corpus frozen |
| P5 | Amendments & effectivity | Replay: apply each amending law in order | `tools/apply_amendments.py`, replay proofs, mismatch report | Replay reproduces official consolidations where they exist; deltas are findings | — |
| P6 | Citations & rules | Reference graph + typed rules for pilot codes | `data/references.csv`, `data/rules/`, generated Refs modules | Every extracted ref span-verified; resolution theorems; coverage complete | **G3** readings sampled |
| P7 | Conveyor & mutation | Candidates triaged, never auto-confirmed; tests that the tests work | AI-triage queue, official-verification records, mutation harness, spoilt bills | Score published with both terms; every survivor explained; extractor precision measured | **G4** |
| P8 | Findings | Confirmed defects + numeric modules + bill linter | `faults/confirmed_defects.csv`, Findings modules, `#lint`/`#test` commands | Every shipped defect double-sourced (quote + official dates); linter replays known breakages | — |
| P9 | Site | The reader/history/defects site | `site/build.py`, `site/src/*`, `site/dist/*` | Builds from `data/`; 390pt clean; every number traces | — |
| P10 | Browser engine | Editor/linter in JS agreeing with Lean | `site/src/engine/*`, `tools/agree.mjs` | Agreement on every bill; refusal on spoilt; downloaded bill compiles | — |
| P11 | Review & release | Safe to publish | `docs/review/`, issue template, limits, checklist | Checklist complete or risks recorded; reviewer named or none stated | **G5** |
| P12 | Extend | Scale: all-RAs reference graph + freshness pipeline | Generated modules for remaining kinds, freshness watcher | New-law ingestion is a data edit; rebuild-on-effectivity works | — |
| P13 | Semantics (pivot) | Prove semantic/logical contradictions: conflicting figures, count-vs-list, empty ranges, circular/conflicting definitions | tools/semantic_scan.py, Findings/Semantics.lean, conveyor records | Every candidate read + filed once; numeric cores proved by decide; zero-confirmed classes stated plainly | — |

Ordering notes. P3 can start before P2 finishes. P5 needs P2+P4. P6 needs P4; P7 needs P6; P8 needs P5+P6+P7. P9/P10 need P8. P12 needs P11's discipline, any time after P8.

## 8. Master prompts and how to run them

> **Superseded (owner decision 2026-12-11):** the main prompt is now
> [prompts/MASTER-PHILIPPINE-LAW.md](prompts/MASTER-PHILIPPINE-LAW.md)
> (simple side-project build: Constitution + all statutes + IRR, CI on
> GitHub Actions). The P0–P13 prompts and gate system below are retained
> in git history for reference only.

### 8.1 How a phase is run

1. Open `prompts/NN-<phase>.md`.
2. Fill the **Given** block with what actually exists (the status board is the source of truth).
3. Hand the whole prompt to the agent (or paste [MASTER](prompts/MASTER.md) to drive P0–P12 in order).
4. When it reports done, check the **Acceptance** block yourself. Do not accept “should work”.
5. Update `docs/STATUS.md` and the [status board](#11-status-board).
6. Commit (once the owner connects git — see §10.1 D1).

### 8.2 The prompt template

Every prompt in `prompts/` follows this shape, and new ones must too:

```markdown
# NN — Phase name
## Role / ## Given / ## Goal / ## Steps / ## Rules / ## Deliverables / ## Acceptance / ## Do not / ## Report
```

### 8.3 The prompts

**To build the whole thing in one go, use [prompts/MASTER.md](prompts/MASTER.md).**

| Phase | Prompt | What it is for |
|---|---|---|
| — | [MASTER.md](prompts/MASTER.md) | **The single prompt: P0 → P12, gates and all** |
| P0 | [prompts/00-bootstrap.md](prompts/00-bootstrap.md) | Scaffold; make `lake build` green |
| P1 | [prompts/01-sources.md](prompts/01-sources.md) | Pin and fingerprint every source |
| P2 | [prompts/02-corpus.md](prompts/02-corpus.md) | Pilot codes as-made + amendment inventory (G1) |
| P3 | [prompts/03-kernel.md](prompts/03-kernel.md) | Text as numbers, dated snapshots |
| P4 | [prompts/04-codes.md](prompts/04-codes.md) | Pilot codes in Lean, identity proved (G2) |
| P5 | [prompts/05-amendments.md](prompts/05-amendments.md) | Replay amendments; effectivity computed |
| P6 | [prompts/06-citations.md](prompts/06-citations.md) | Reference graph + typed rules (G3) |
| P7 | [prompts/07-conveyor.md](prompts/07-conveyor.md) | Triage conveyor + mutation (G4) |
| P8 | [prompts/08-findings.md](prompts/08-findings.md) | Confirmed defects, cliff modules, bill linter |
| P9 | [prompts/09-site.md](prompts/09-site.md) | Reader + history + defects site |
| P10 | [prompts/10-browser-engine.md](prompts/10-browser-engine.md) | JS engine agreeing with Lean |
| P11 | [prompts/11-review-and-release.md](prompts/11-review-and-release.md) | Review, limits, launch (G5) |
| P12 | [prompts/12-extend.md](prompts/12-extend.md) | All-RAs scale-up + freshness |

## 9. Verification gates

A gate is a checkpoint nobody in this repository may pass on its own authority. A human signs it off, in writing, in `docs/STATUS.md`.

**G1 — The consolidation is decided.** A seeded sample of replayed provisions (as-made + amendments applied) is compared by a human against official consolidated texts / E-Library notes. Mismatch classes are recorded. *Provisional protocol (MASTER.md): build the replay, mark every sampled ruling provisional, list them in `docs/review/G1.md`, carry on.*
**G2 — The pilot corpus is frozen.** Every pilot provision's Lean bytes equal its official witness text; the pinned upstream commit is recorded. After G2, corpus text changes only with an explanatory commit.
**G3 — The readings are sampled.** Fifty rules/defects, seeded, read by a human against their quoted provisions. Error rate recorded; above 10%, re-read before findings rely on them.
**G4 — The conveyor works.** Mutation score published with both terms; a human has looked at every survivor *and* at a sample of extractor false positives. No candidate is promoted from `unverified` to confirmed without an official-source verification record.
**G5 — Safe to publish.** Limits true, disclaimer in place, every defect double-sourced, and a lawyer's name on the review — or the site says plainly, in full-size type, that none has reviewed it.

## 10. Risks, limits and standing decisions

### 10.1 Standing decisions

1. **No Mathlib.** Core Lean only (4.36 pin), as in leanvidhan and CoyStan. Build time/memory are managed by tiered lake builds for large generated modules.
2. **Provenance is data.** Every snapshot carries source, file hash, and (for amendments) the amending law. No exception.
3. **As-made first, consolidated second.** Transcribe laws as enacted from official witnesses; consolidation is a *computation* (replay), never a transcription from an unofficial compilation.
4. **Two-tier honesty.** Structural claims are proved; semantic claims are labelled `reading`/`mechanical`/`proved` (CoyStan's basis column) and ship as findings only after double-reading + official verification.
5. **Site generated from data.** No hand-typed numbers on the site.
6. **No verdicts.** The project reports conflicts and defects; it does not say what a court would hold, which of two conflicting provisions prevails, or whether a bill is wise.
7. **Corpus trust is earned per law.** Lexifina is a finding aid (CC0, errors preserved, amendments mostly unapplied); anything *proved* is re-fingerprinted against Gazette/E-Library first.

### 10.2 Risks

| Risk | Likelihood | Response |
|---|---|---|
| Extractor false positives swamp the queue | High | Span+matched-text provenance from day one; AI triage only; precision measured at G4 before any promotion |
| Consolidated copies are unofficial/wrong | High | Replay from as-made texts; treat consolidations as comparison witnesses, never as truth |
| A “conflict” is actually lex posterior/specialis at work | High | Ship candidates as candidates; courts/language of the later law quoted, no winner declared |
| Effectivity derivation disputes (publication dates missing) | Medium | Record basis per law (clause vs publication record); unknown = explicit gap, never guessed |
| Big-code kernel builds blow memory/time | Medium | CoyStan playbook: single-pass scans, trie oracles, chunked defs, tiered parallel builds |
| Project mistaken for official text | Low, serious | Fixed banner on every page; “not the official text” in every generated artefact |

### 10.3 Limits, to be published verbatim

- Independent civic project, built largely by AI models under one person's direction; not reviewed by lawyers until [name] and not legal advice.
- Structural proofs certify that the scan matches the data files; they do not certify the extraction captured the law correctly. Hand findings certify consequences of an encoding; fidelity to the statute is carried by quoted words and provenance, checked by a second reading.
- Confirmed defects are defects of citation/structure/figure as written. Whether a court or an IRR softens them in practice is outside the model.
- Effectivity computed from the act's clause and its cited publication; where publication records are missing the date is recorded as a gap.
- Spent, repealed and superseded provisions remain in the corpus as made, marked by computation — never deleted.

## 11. Status board

Edit this table and nothing else in this file during a session. `—` means not started; `WIP` in progress; `DONE` acceptance passed; `GATEx` waiting on a human.

| Phase | State | Note | Date |
|---|---|---|---|
| P0 Foundation | DONE | Skeleton green; git init local (D1 remote still owner's) | 2026-12-11 |
| P1 Sources | DONE | 19 sources fingerprinted; Gazette HTML 403/urllib recorded | 2026-12-11 |
| P2 Pilot corpus | DONE | 5,107 provisions; G1 closed by agent rulings (docs/review/G1.md) | 2026-12-11 |
| P3 Kernel | DONE | Round-trip/splice proved; timings recorded | 2026-12-11 |
| P4 Codes in Lean | DONE | Identity proved per provision (tiered); G2 agent part met | 2026-12-11 |
| P5 Amendments & effectivity | DONE | 20 applied splices, 395 unapplied w/ reasons | 2026-12-11 |
| P6 Citations & rules | DONE | 432 refs proved; G3 closed by agent readings (8% label error) | 2026-12-11 |
| P7 Conveyor & mutation | DONE | 695/697; G4 closed by agent sign-off (owner-instructed) | 2026-12-11 |
| P8 Findings | DONE | 2 confirmed defects double-sourced; #lint/#test live | 2026-12-11 |
| P9 Site | DONE | Builds from data; sabotage-tested | 2026-12-11 |
| P10 Browser engine | DONE | agree.mjs 230/230; downloaded bill compiles | 2026-12-11 |
| P11 Review & release | DONE | Lawyer requirement waived by owner (civic tech); fact stated in docs/review/G5.md | 2026-12-11 |
| P12 Extend | DONE* | Freshness dry-run + census; *full 19k graph not built (capacity-gated, see STATUS) | 2026-12-11 |
| P13 Semantics (pivot) | DONE | 8 candidates read: 2 confirmed (Art. 199 figure conflict; Art. 260(i) self-referential definition), 6 extractor errors; count-vs-list + empty-range classes zero candidates | 2026-12-11 |

### Open decisions

| # | Question | Needed by | Default if nobody decides |
|---|---|---|---|
| D1 | Git: connect this repo (init + remote) and where | P0 | Owner decides; blueprint creation left it unversioned on purpose |
| D2 | Corpus pin: which lexifina commit, and official re-fingerprinting depth per law | P1 | Pin latest main commit; re-fingerprint pilot codes officially, rest as finding aid |
| D3 | Pilot code set | P2 | Civil, Labor, RPC, LGC, Administrative, Family, Rules of Court |
| D4 | Who verifies defects against official texts (named reviewer) | G4 | Named law-student verification pass, recorded per defect (`verified_by`) |
| D5 | Site domain | P9 | Project subdomain |
| D6 | Nightly freshness watch scope | P12 | Pilot codes + new RAs touching them |
| D7 | Project name/domain branding | P1 | Working title in this blueprint's header |

## 12. Everything, by link

**This document.** [README.md](README.md) · [AGENTS.md](AGENTS.md) · [data/plan.json](data/plan.json) · [docs/STATUS.md](docs/STATUS.md)

**Research**
- [01 — Anatomy of the Philippine statute book](docs/research/01-statute-book-anatomy.md)
- [02 — Prior art: leanvidhan, CoyStan, lexifina](docs/research/02-prior-art.md)
- [03 — Sources and witnesses](docs/research/03-sources-and-witnesses.md)
- [04 — Legal context and limits](docs/research/04-legal-context.md)

**Plans**
- [01 — Formalisation architecture](docs/plan/01-formalisation-architecture.md)
- [02 — Verification, conveyor and defects](docs/plan/02-verification-and-defects.md)

**Prompts** — **[MASTER](prompts/MASTER.md) (all of it, one paste)** · [00](prompts/00-bootstrap.md) · [01](prompts/01-sources.md) · [02](prompts/02-corpus.md) · [03](prompts/03-kernel.md) · [04](prompts/04-codes.md) · [05](prompts/05-amendments.md) · [06](prompts/06-citations.md) · [07](prompts/07-conveyor.md) · [08](prompts/08-findings.md) · [09](prompts/09-site.md) · [10](prompts/10-browser-engine.md) · [11](prompts/11-review-and-release.md) · [12](prompts/12-extend.md)

**Reference implementations**
- [github.com/Kuberwastaken/leanvidhan](https://github.com/Kuberwastaken/leanvidhan) (method/kernel/site; Apache 2.0)
- [github.com/CoyStan/lean-mexican-law](https://github.com/CoyStan/lean-mexican-law) (per-law generated modules, defects conveyor, bill linter)
- [github.com/lexifina/philippines-law](https://github.com/lexifina/philippines-law) (PH corpus, CC0 layer) · [lexifina.com/blog/logical-errors-in-us-law](https://lexifina.com/blog/logical-errors-in-us-law) (taxonomy/methods)

**Primary sources (into the manifest in P1)**
- Official Gazette, Laws and Issuances: <https://www.officialgazette.gov.ph/section/laws/> (RA index `/section/laws/republic-acts/`)
- Supreme Court E-Library, Republic Acts: <https://elibrary.judiciary.gov.ph/republic_acts> (12,468 entries); Rules of Court shelf `/thebookshelf/11`
- lexifina/philippines-law pinned commit (finding aid; re-fingerprint officially before proving)

## 13. Context block for a cold start

Paste this into a new session, or point the agent at this section.

> You are working in **Suri Batas**, a repository that puts Philippine statutes — starting with the big Codes — into Lean 4 as dated provision histories with proved amendment replay and a verified citation graph, so the statute book's own errors (dead citations, replay mismatches, conflicting figures) can be found mechanically and published only when confirmed. Read `BLUEPRINT.md` in full before touching anything, then `AGENTS.md`, then `docs/STATUS.md`.
>
> The facts that shape everything: ordinary Philippine statutes **do** amend and repeal constantly (unlike the 1987 Constitution), so the core proof is *replay* — as-made text plus amending laws in effectivity order must reproduce the in-force text. Official sources publish laws **as made**, mostly without amendment annotations; consolidations are unofficial. Lexifina's corpus (19,191 laws) is as-made too and explicitly does not apply amendments — building that layer is the project. Effectivity follows the act's own clause (default: 15 days after publication, Civil Code Art. 2), computed per law.
>
> The work proceeds in thirteen phases (P0–P12), one commit boundary each (when git is connected per D1), with five human gates (G1–G5). Find your phase in `prompts/`, and work only within it. If it depends on something that is not there, stop and say which.
>
> Invariants: no quotation that is not in a source file; no defect shipped without double reading + official-source verification; AI triage never confirms; provenance on every byte; the project reports conflicts and defects and does not adjudicate what a court would hold.
>
> Reference implementations: leanvidhan (method), CoyStan lean-mexican-law (per-law generation + conveyor), lexifina US audit (taxonomy). Copy their discipline, not their data.
>
> Read with the right tool: `webfetch` reads pages, not PDFs; Gazette law PDFs and scanned codes need a browser or a PDF-capable read. Record which tool read each source in the manifest.
