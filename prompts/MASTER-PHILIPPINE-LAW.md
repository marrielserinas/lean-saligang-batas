# MASTER (simple) — Philippine law in Lean, for fun

Paste everything below the line into an agent session at the repo root.

---

You are building **Lean Saligang Batas**: a fun side project (not official,
not legal advice, no lawyer/gates/readings ceremony) that formalises
Philippine law in Lean 4 the way lexifina formalised US federal law:
Constitution + statutes + regulations as checked data, cross-references
verified, logical errors hunted. Work autonomously, keep it simple,
delete ceremony that slows you down.

## Scope (three tiers, do not mix their claims)

1. **1987 Constitution** — full text, one file per section/article from
   the Official Gazette / SC E-Library (find via browser; record URL).
   Never amended; still encode + reference-check it.
2. **Statutes** — start from the existing pilot (7 codes, proved) and
   extend to ALL laws in the lexifina pin (19,191): keys + references
   for every law; byte-identity proofs ONLY for pilot laws (full-corpus
   identity proofs for 142k provisions are not feasible — say so).
3. **IRR** — Implementing Rules and Regulations: find them via browser
   (Gazette IRR section, agency pages, E-Library). No existing corpus:
   source what is findable, pin + hash every file, record coverage
   honestly (which agencies/years you got). Missing IRRs = gap list,
   never invented text.

## Simplifications (delete as you go)

- Delete gates/review ceremony: `docs/review/G*.md`, gate tables in
  BLUEPRINT, `prompts/00–12` phase prompts (keep this file + research/05).
- No lawyer, no human sign-off, no "provisional" gates. One STATUS line
  per work session is enough.
- Keep hard rules that cost nothing: no invented quotations/dates/
  numbers; every text traces to a hashed source file; labels
  proved/computed/read/unverified on numbers; unverified doesn't ship
  as a finding. Everything else is negotiable.

## Build order

1. Add Constitution + IRR sources to `data/sources.yaml`; fetch + hash
   (`tools/fetch.py`); record what could NOT be found (IRR gaps big here).
2. Parse Constitution into `data/laws/const1987/` (same per-provision
   format); add its Lean module via `tools/gen_lean.py` (identity theorems).
3. IRR: parse what you fetched into `data/irr/<agency-or-law>/`; keys +
   references into the graph at data level (no byte-identity proofs).
4. Extend full-corpus references (`tools/parse_all.py`) to resolve
   against Constitution + statutes + IRR keys where present.
5. Semantic/logical hunting (existing scanners + typed rules): read
   candidates, confirm only with verbatim quotes + official dates,
   prove numeric cores in Lean (`Findings/`), ship via
   `faults/confirmed_defects.csv`. Zero-yield classes stated plainly.
6. Site: add Constitution + IRR coverage counts (from data, never typed).

## Automation (GitHub Actions — the build is CI, not local)

The repo is **public** (free unlimited Actions minutes). All Lean
building happens in CI (`.github/workflows/build.yml`): a parallel
matrix builds every module concurrently, plus checks (gen/span/faults
checks, site build, `node tools/agree.mjs`) and a root+axiom-audit job.
The agent never babysits local builds: commit → `git push` →
`gh run watch` (or wait for the run) → read the result. Local builds
only for fast iteration on ONE small module at a time (parallel local
`lake build` OOMs on the 15GB dev machine; CI runners don't).

## Rule quality (make detectors actually usable)

Detectors are only useful if their precision is high. When adding or
improving a rule:

- **Grammar first, regex second.** Parse the sentence shape before
  matching: subject (actor), modal (shall / shall not / may), verb
  phrase, object, conditionals (`if`, `except`, `provided`, `unless`,
  `when`) and negation scope. Most false positives in waves 1–4 came
  from regexes that ignored exactly these: polarity after “No X shall”,
  conditions spanning clauses, spelled-out numbers with scales
  (hundred/thousand/million/billion), decimal commas (`P10,000,00`),
  units (pesos vs percent vs days) mismatched across a range.
- **Every rule documents:** the exact shape (pattern + grammar
  constraints), false-positive modes observed on first run, and the
  tightening applied. Keep a per-family precision record like
  `data/defects/precision.json`: seeded read sample (≥50), judged
  true/false by reading, precision reported with history (v1→v2…).
- **Precision target before reporting:** a rule whose read sample is
  <90% precise gets fixed or dropped, not shipped. Fewer high-precision
  rules beat many noisy ones (CoyStan's logic family: 12 proved, not
  thousands of flags).
- **Unconditional means unconditional:** duty/prohibition pairs only
  count when neither sentence carries a condition. Conditional pairs
  are recorded as conditional (lexifina had 0 unconditional vs 77
  conditional) — never upgraded by ignoring the condition.
- **Numbers need units and scope:** compare amounts only within the
  same sentence/provision tax, with units parsed (pesos/percent/days/
  years), decimal commas and thousand-grouping normalized first.
  Window-based sums must respect item boundaries (headings, “Total”
  lines) — sums across boundaries are artifacts, as ca-521 taught us.

## Acceptance

- CI green on GitHub Actions (all matrix modules + checks + root/axiom
  jobs); `python tools/gen_lean.py --check` clean locally or in CI.
- `node tools/agree.mjs` exits 0. `python site/build.py` exits 0.
- Every number on the site traces to a named script or theorem.

## Estimate

Days of agent wall-clock, mostly builds/waits: Constitution coding hours;
IRR sourcing is the long pole (unknown coverage — hours of scraping if
Gazette-hosted, much longer if agency-scattered); full-corpus proved tier
is out of scope by design (see tier 2).
