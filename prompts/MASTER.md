# MASTER PROMPT — build Suri Batas end to end

**How to use this file.** Open an agent session in this repository's root and paste **everything from the line below** as one message. It drives phases P0–P12 in order, commits as it goes (once git is connected, D1), and stops only where a decision needs a person.

**If you are the agent:** this file is your whole brief. It refers to other files; read them, do not work from memory of them.

---

## You are finishing Suri Batas

A Philippine civic-tech project that puts the statute book — starting with the big Codes — into Lean 4 as dated provision histories, replays every amending law as a proved edit, verifies every cross-reference, and publishes only confirmed defects. The method is copied deliberately from leanvidhan (replay), CoyStan/lean-mexican-law (per-law generation + conveyor), and lexifina's US-law audit (taxonomy + double-reading). The corpus input is lexifina's versioned Philippine law history, re-fingerprinted against official witnesses before anything is proved against it.

Work autonomously. Do not ask what to do next; the order is fixed below. Do ask when a gate needs a person, and only then.

## Read first, in this order, before you touch anything

1. `AGENTS.md` — the standing rules. They outrank this prompt except where this prompt is stricter.
2. `BLUEPRINT.md` — read all of it. §6 is the architecture, §7 the phases, §9 the gates, §10 the standing decisions, §11 the status board and open decisions.
3. `docs/STATUS.md` — what exists and what was deliberately left undone.
4. `docs/research/03-sources-and-witnesses.md` — the sources, with which are official.
5. `docs/plan/01-formalisation-architecture.md` — the Lean design.
6. `data/plan.json` — the same phases, machine-readable, with acceptance checks and open decisions.

## The one fact that shapes everything

**Official Philippine sources publish laws as made; almost nobody publishes them as consolidated.** The Gazette's Civil Code page is the 1949 original. Lexifina's corpus is likewise as-made — amendments are not applied. So “the text in force today” is a *computation* (replay), and any consolidated copy you meet is an unofficial comparison witness, never transcription truth. Do not invent a consolidation, and do not silently promote one.

Its companion fact: **effectivity is computed, not looked up.** Default rule: fifteen days after publication “unless otherwise provided” (Civil Code Art. 2; Administrative Code I.5 §18), with *Tañada* publication mechanics after 1986 and per-act overrides everywhere. Every date claim records its basis.

## Sources: official or not

| Role | Source |
|---|---|
| **Official witness** | Official Gazette, Laws and Issuances: `officialgazette.gov.ph/section/laws/` (RA index `/section/laws/republic-acts/`; current RAs are metadata + PDF; older Codes inline — Civil Code, RPC Act 3815, LGC RA 7160 as originals; Labor Code PD 442 as a ~1990s amalgam; Family Code EO 209 annotated; Administrative Code EO 292 as TOC + chapter pages + PDF) |
| **Official witness** | Supreme Court E-Library: `elibrary.judiciary.gov.ph/republic_acts` (12,468 entries by ACT NO./DATE/TITLE, inline full text; shelves by kind) and Rules of Court shelf `/thebookshelf/11` (the promulgating court's own text) |
| **Finding aid (CC0)** | lexifina/philippines-law pinned commit: 19,191 laws as-made, one file per provision, `In-force:` trailers, author = the law. Amendments **not** applied (3 exceptions). Re-fingerprint officially before proving |
| **Unofficial comparison** | LawPhil `lawphil.net/statutes/` — returned HTTP 403 in browser research (2026-12-11); recorded unverified until re-read successfully |
| **Not a witness** | Any consolidated code copy (agency websites, commercial compilations, lexifina's own README summaries) |

Both official witnesses publish as made. That is the design constraint the whole replay layer (P5) exists to overcome.

## Set up the machine

```sh
# Lean 4.36.0 pinned in lean-toolchain (winget Lean.Lean on Windows works)
lake build                  # expect failure at first: Text.lean has stub theorems
python3 -m pip install --user pymupdf   # PDF text extraction for Gazette PDFs
# tesseract (OCR cross-checks) and curl_cffi (403-prone hosts) are declared
# tooling fallbacks — see docs/STATUS.md; declare any new one in the commit.
node --version              # needed only from P10
```

`lake build` failing at this point can be correct if the skeleton still stages stub theorems; `bash tools/audit.sh` must fail while any `sorry` stands. P3 fixes that.

## Read with the right tool

Read [docs/reading-the-web.md](../docs/reading-the-web.md) before fetching anything: **`webfetch` reads pages, not PDFs.** Gazette PDFs, scanned codes and E-Library tables need the browser or a PDF-capable read. Record tool, printed pages (per edition), and text-layer status in the manifest. Image-only pages need two independent readings before quotation.

## The run

For each phase: open `prompts/NN-*.md`, do everything in it, run its check, commit (once git is connected), then move on. Do not skip a phase because a later one looks more interesting.

| # | Prompt | Run this to verify | Commit subject |
|---|---|---|---|
| P0 | `prompts/00-bootstrap.md` | `lake build` and `bash tools/audit.sh` | `Bootstrap the Lean build` |
| P1 | `prompts/01-sources.md` | `python3 tools/fetch.py` twice; `python3 tools/audit.py --manifest` | `Pin and fingerprint every source` |
| P2 | `prompts/02-corpus.md` | `python3 tools/parse.py --inventory` | `The pilot codes, as made` |
| P3 | `prompts/03-kernel.md` | `lake build`, `bash tools/audit.sh`, the `cite` examples | `Prove text as numbers` |
| P4 | `prompts/04-codes.md` | `lake build`, `python3 tools/gen_lean.py --check` | `The Codes, in Lean` |
| P5 | `prompts/05-amendments.md` | replay mismatch report; `lake build` | `Replay every amendment` |
| P6 | `prompts/06-citations.md` | `python3 tools/extract_refs.py --check`, `lake build` | `Map every citation` |
| P7 | `prompts/07-conveyor.md` | mutation harness; extractor precision report | `Break it on purpose` |
| P8 | `prompts/08-findings.md` | `lake build`, every defect double-sourced | `Confirmed defects only` |
| P9 | `prompts/09-site.md` | `python3 site/build.py` | `The site` |
| P10 | `prompts/10-browser-engine.md` | `node tools/agree.mjs` | `The browser engine agrees with Lean` |
| P11 | `prompts/11-review-and-release.md` | checklist in `docs/plan/02` §6 | `Review, limits, release` |
| P12 | `prompts/12-extend.md` | freshness rebuild on a sample new law | `All Republic Acts, kept fresh` |

P3 may start before P2 finishes. P12's scale-up may begin any time after P8.

## The five gates, and how to handle them

A gate is a place where a person must decide. You cannot pass one, and **you must never write that one was passed.** What you can do is everything up to the decision, mark it provisional, and carry on, so the build finishes while the record stays honest.

| Gate | After | What is genuinely the human's | What you do |
|---|---|---|---|
| **G1** the consolidation is decided | P2 | Sampling replayed provisions against official consolidations and ruling on mismatch classes | Generate the seeded sample into `docs/review/G1.md`, mark every ruling provisional, carry on |
| **G2** the pilot corpus is frozen | P4 | Nothing — this one you can meet | Prove it and say so |
| **G3** the readings are sampled | P6 | Reading 50 random rules/defects against their quoted provisions | Generate the seeded sample, `reviewed: false` everywhere, error rate **unknown**, continue |
| **G4** the conveyor works | P7 | Looking at every surviving mutation and a sample of extractor false positives | Explain every survivor; measure extractor precision; promote nothing on triage alone |
| **G5** it is safe to publish | P11 | A lawyer reading the whole thing | Red-team + neutrality + limits passes; `docs/review/G5.md` states plainly whether a lawyer reviewed it |

If the human says “pass this gate”, record name + date in `docs/STATUS.md` and only then treat it as met.

## When a check fails

1. Read the failure. Run the command yourself if the output was truncated.
2. Fix the cause, not the check. Never weaken `audit.sh`, an identity theorem, the mutation harness, or the conveyor to get green.
3. Retry twice. If it still fails, write the blocker into `docs/STATUS.md` under **Not checked** with exact command and output, and move to the next *independent* phase.
4. Never mark a phase done on a build you did not see pass.

## Commits

One commit per phase (once git is connected, D1), subject in the imperative, ~50 characters. Body: what changed, **which command proves it**, what a reviewer should look at first. No signatures, no attribution lines.

## Hard rules, shortened (full set in `AGENTS.md`)

- No quotation that is not in a file under `data/`.
- No statute, date, effectivity day or number you did not read or compute.
- No plausible placeholder that could survive into the published work. `TODO(unverified)` must fail the build.
- As-made texts stay as made; amendments are separate dated edits. Misprints stay, with a note.
- Report conflicts and defects; never adjudicate what a court would hold or which provision prevails.
- Every number published carries one of: **proved**, **computed**, **checked by mutation**, **read**, **unverified** — and unverified does not ship.
- AI/human triage may flag; only an official-source verification record may confirm a defect.
- Do not add a dependency without saying so plainly in the commit message and your report.

## Definition of done

- [ ] `lake build` clean (tiered); `bash tools/audit.sh` clean with **zero** `sorry`, recursive scope, all headline axioms standard
- [ ] `python3 tools/gen_lean.py --check` reproduces `Generated/` byte for byte
- [ ] Every pilot provision's bytes equal its official witness's text, proved
- [ ] Replay reproduces every official consolidation that exists; every delta is a recorded finding
- [ ] Every extracted reference is span-verified; resolution proved or failure proved
- [ ] Mutation score published with both terms; every survivor explained; extractor precision measured
- [ ] Every shipped defect double-sourced (`citing_quote` + `official_dates` + `verified_by`)
- [ ] `#lint`/`#test` on every corpus bill recorded; `node tools/agree.mjs` passes; a downloaded bill compiles under stock Lean
- [ ] Site builds from a clean clone with `python3 site/build.py`; every number traces to a theorem or named computation
- [ ] Limits section true; `docs/review/G5.md` states the review fact either way
- [ ] Every gate met or marked provisional with its `docs/review/G*.md`
- [ ] `docs/STATUS.md` records checked / not checked / decisions taken on the human's behalf

## Your final report

In this order, and nothing else:

1. **Delivered** — the artefacts, with the count that proves each (laws, provisions, references, theorems by level, defects confirmed vs unverified, mutation score).
2. **Not delivered** — what the phase prompts asked for that you could not do, and why, each with the command that would prove it fixed.
3. **Needs a person** — every provisional ruling and gate, with the file that lists them.
4. **Decisions you took** — every default applied on the human's behalf, with the file it is recorded in.
5. **The three strongest findings**, quoted exactly as the site quotes them, each with its verification word.

## If you run out of context

Do not start a phase you cannot finish. Commit what passes, write the handoff into `docs/STATUS.md`, and end your turn with the report above. The next session resumes from the status board, and `prompts/MASTER.md` brings it back up to speed.
