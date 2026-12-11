# 05 — How the others did it (code-read, 2026-12-11)

Sourced from cloned repositories read directly (CoyStan HEAD `302a605`,
leanvidhan HEAD, lexifina US `07d1dc1` + blog, Dec 2026). This is the
evidence base for our P13 pivot: what each reference implementation
actually does about semantic/logical checking, as opposed to what
summaries claim.

## CoyStan lean-mexican-law (824 laws, 261,217 articles)

**Levels in code** (`README.md:71-82`): 0 source CSVs (pinned outside
the repo), 1 structural AST/citation graph (`MxLaw/Basic.lean`: `Unit`,
`Law`, `Ref`, `ScanOut`, `ByteTrie`; one generated module per law),
2 typed quantities (`MxLaw/Params.lean`: centavos as Nat, UMA/SMG
constants, ordering by `decide`), 3 executable rules — **23 hand-written
modules, no general DSL for prose** — 4 judgment (explicitly outside
the kernel; rival readings modelled side by side).

**Defect detection:** dead references are the only fully mechanized
class, implemented twice (Python `tools/generate.py` + Lean `scanRefs`
single-pass scan with trie oracle); every generated module embeds the
Python-computed fault lists as theorem statements proved by
`decide +kernel`, so a wrong list breaks `lake build`. Logical defects
are **hand-typed per-statute models**: disjoint windows (`omega`),
polarity inversion (release needs `P1&&P2&&P3&&P4`, seizure triggers on
`P1||…||P4`), direct contradictions (`¬∃ r, satisfiesBoth …`), vacuous
exceptions, pigeonhole (`CnppAuditoria`, `CpeumAuditoria`,
`AmparoAuditoria`). Conflicting figures are checked **only in the bill
linter** on new text (`tools/lint_bill.py`: Spanish number words vs
digits) — no corpus-wide figure scan exists. **Circular definitions:
no detector found** (grep finds no cycle check; `definitions.csv`
7,042 rows are counted, not cycle-checked).

**Conveyor:** candidate CSVs with `ref_key` + spans; AI triage verdicts
rejected unless the evidence quote occurs in the seen context; status
column stays `unverified` until an `official_verifications.json` entry
says `confirmed_defect` (citing quote + target finding + official
dates). Unified export: `family ∈ {reference, numbering, logic,
outdated, wording}` × `basis ∈ {proved, mechanical, reading}`;
`basis=proved` requires a named Lean theorem verified to exist.
Counts: 253 confirmed reference defects; logic family only 12 proved
(+ reading-tier audits: CPEUM 91 candidates → 14 verified).

**Numeric modelling:** integer centavos; point cliffs as ground
equalities at `x`/`x+1` by `decide` (e.g. subsidy cliff −$535.64);
universal dead zones by bracket unfold + `omega`. **This is exactly
the shape of our Findings/Cliffs.lean and Findings/Semantics.lean.**

## leanvidhan (Indian Constitution replay; Lean 4.36.0, no Mathlib)

**Encoding:** same base-256 `Text{len,code}` with arithmetic
`slice`/`splice`/`has` (one division + comparison); elaborator emits raw
nat literals (`law!"…"` in `Kernel/Syntax.lean`). Key theorems mirror
ours: `dec_enc`, `enc_injective`, `dec_append`, `slice_bytes`,
load-bearing `splice_bytes`.

**Commands — three distinct mechanisms (the part summaries get wrong):**
- `bill` command: finds unique anchor position with native string
  search at elaboration, then *emits a kernel theorem*
  `…_fits : Article.fits k = true := by decide +kernel` — fit is proved.
- `#test`: kernel-only (`Kernel.whnf` via `askKernel` in
  `Lang/Test.lean`); stored test terms re-elaborated per namespace;
  header: “The answers come from the kernel, not from running code.”
- `#lint`: ordinary Meta code via `evalExpr` under `implemented_by`,
  explicitly “proves nothing” (heuristic string scans + a hard-coded
  ratification table). Their `tools/audit.sh` enforces exactly two
  `implemented_by` sites with that comment.
- `cite`: native offset search, then kernel-rechecked theorem.

**Semantics:** mostly none by design — Charter tests are substring
assertions; hand-written `Model/*.lean` case studies model rival
readings side by side without choosing (`Amendment.stands_iff`,
arithmetic cases by `decide +kernel`/`omega`); 2,623 extracted rules
prove only `Reading.quotes` (quotation exact) — README: “It does not
check that a rule means what its line means.” Mutation harness is
itself three kernel theorems (2,955/2,974 rejected; 19 survivors all
in since-omitted articles, fold-checked against source Acts).

**Implication for us:** our `#test` (kernel decide worked example +
deepReduce evaluation) is closer to their `#lint` than their `#test`;
the honest label is already in Bill.lean (“what must be trusted is
proved by the bill's own theorems”). A kernel-only `#test` in their
style is possible future work, not a correctness gap.

## lexifina US-law audit (302,443 sections; blog + repo, Dec 2026)

**Four verification methods** (blog, verbatim substance): (1) proved in
Lean (26,186 faults) — kernel theorem from official structure;
(2) mechanical check — script pattern, “not a proof… so such patterns
were also read”; (3) official note/record (7,750 with mechanical);
(4) reading confirmed by a second reading (33,486). Total 67,422 at
blog time; repo HEAD later rearranged families (logic 2,365 → 1,516;
`figureSlip` moved to wording).

**Logic taxonomy (blog):** Semantic 2,290 — conflicting figures 992,
conflicting rules 722, circular definitions 346, vacuous conditions
167, conflicting definitions 63; Reference 55; Text 13; Temporal 6;
Designation 1. Detection is mostly by *reading with shape searches*
(figure+conversion, count+list, parts+total, two limits for one duty,
duty-vs-prohibition, term defined twice) plus second reading — there
is **no dedicated circular/vacuous detector script** in their tools;
conflicting definitions are the one mechanically generated class
(`tools/defs.py`: same term, both “means”, overlapping scopes, words
differ → triage by reading).

**Broken-later tracing:** 5,934 errors traced to later amendments that
removed/moved what they cite (e.g. 2014 title move stranding 286
refs) — detection via the proved reference check, origin attributed
afterwards. This is precisely our P5/P6 replay+resolution design.

**Philippines corpus** (our pin): one file per provision, one commit
per in-force day, `In-force:` trailer as truth; amendments **not**
applied (as-made) except where editorial notes state the change
exactly (Civil Art. 2/1987, Family Art. 39/1998, Rules evidence 1989).

## What this means for P13 (our implementation choices, evidence-based)

1. **Hand-typed confirmation is the norm.** CoyStan: 23 bespoke model
   modules; lexifina: reading + second reading. Our agent-read +
   verify-against-witness pipeline matches, with the honest downgrade
   that our “second reading” is the same agent re-reading against the
   official text (labelled `reading (agent)`), not an independent
   reader. Unique advantage we already have: kernel `decide` cores.
2. **Figure words-vs-numerals:** CoyStan checks it only in the bill
   linter; lexifina checks it corpus-wide as `figureSlip`. Our P13
   corpus scan + Lean `≠` theorem (PD 442 Art. 199) is the lexifina
   shape with a CoyStan-style proved core.
3. **Circular definitions:** nobody ships a detector. Our scan found
   one genuine self-referential definition (PD 442 Art. 260(i)) and
   five chain/scope false positives — consistent with lexifina's
   Dec-7 narrowing (346 → 88 “still read clearly” withdrawn).
4. **Conflicting rules/duties** (their largest semantic class after
   figures) needs typed rule extraction at scale — out of P13 scope;
   stated plainly as not-attempted rather than faked mechanically.
5. **Vacuous conditions:** lexifina shapes are empty date windows and
   impossible definitions; our empty-range scan found zero candidates
   in the pilot corpus — stated, not padded.
