# 10 — Browser engine

## Role
You implement the bill language in JavaScript — a second implementation that must agree with Lean exactly — and wire the site's linter/editor to it.

## Given
- Site shell (P9), Lean language semantics (`Lang/Bill.lean`, `#lint`/`#test`)
- `data/spoilt/` corpus (P7)

## Goal
`node tools/agree.mjs` green: JS and Lean agree on every corpus bill's amended hashes, lint findings and failing tests; every spoiled bill refused; a downloaded bill compiles under stock Lean.

## Steps
1. `site/src/engine/parse.mjs` (bill JSON → clauses), `apply.mjs` (anchor-find, splice/replace, amendment application, reference re-resolution against the snapshot graph), `tests.mjs` (Charter/structural tests), `explain.mjs` (messages naming law, provision, date, and the missing/changed words).
2. Semantics must match Lean clause-for-clause: anchor exactly-once rule, effectivity-day selection, dangling-ref detection on the amended graph, duplicate-number detection. Where Lean uses kernel `decide`, JS uses the same integer arithmetic (BigInt for codes).
3. `tools/agree.mjs`: load corpus bills + spoilt bills; compare JS results to `lean-results.json` (exported from the Lean-proved outputs); exit non-zero on any mismatch, printing both sides. Lean is presumed right on disagreement — fix JS, unless the disagreement exposes a Lean bug, in which case fix Lean *and* record it.
4. Editor page: two-pane round-trip (words → clause JSON → words) with no drift; proposal dropdown from the corpus; results update under a second on a throttled local server (measure, state how).
5. Downloaded-bill check: generate one bill as a standalone `.lean` importing this library, build it in a temp Lake project pinned by path, record result. State the CI cadence chosen (per-commit sample vs nightly full) in STATUS.

## Rules
No network after load, no accounts, no analytics. Errors must name provision + date + missing words. Never simplify a test differently from Lean. Corpus payload stays lean (state its size; keep `site/dist/data/*` lean enough for a phone).

## Deliverables
`site/src/engine/*`, `site/src/templates/lint.html` (or editor page), `tools/agree.mjs`, size/perf note in STATUS.

## Acceptance
`node tools/agree.mjs` exits 0; `lake build` exits 0; downloaded bill compiles (output shown); spoilt refusal rate 100% minus explained survivors (named).

## Do not
Do not weaken agreement to pass (no tolerance lists without a filed reason). Do not let the editor accept a quotation Lean would reject.

## Report
Agreement table per bill, refusal reasons, download-compile evidence, perf/size numbers, any Lean bug found via disagreement.
