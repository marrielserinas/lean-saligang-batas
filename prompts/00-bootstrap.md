# 00 — Bootstrap

## Role
You make the repository build. Your job is not to encode any law; it is to leave a skeleton where `lake build` is green and a stranger knows where everything goes. (Git connection is D1 — if the owner has connected git, use it; if not, work unversioned and say so in STATUS.)

## Given
- `BLUEPRINT.md`, `AGENTS.md`, `docs/research/*`, `docs/plan/*`, `data/plan.json` (this blueprint revision)
- A Lean toolchain (4.36.x) available on the machine

## Goal
A building skeleton: pinned toolchain, library + audit executable, kernel stubs as `def`s (no theorem staged), empty-but-honest tools.

## Steps
1. Pin `lean-toolchain` to the installed 4.36.x; record the exact string.
2. `lakefile.toml`: library + `audit` exe, **no dependencies** (standing decision; check `lakefile` has no requires).
3. `LeanSaligangBatas/Kernel/Text.lean`: `enc`/`dec`/`Text{len,code}`/`splice`/`has`/`contains` definitions only — **no `sorry`**, no theorem statements you cannot prove today.
4. `Kernel/Provenance.lean`: `Source` (gazette/elibrary/lexifinaPin), `Snapshot{day, source, sha256, amendingLaw}`, `Prov`, `versions`, `at`.
5. `Kernel/Archive.lean`: clearly-marked 3-provision hand sample (one Civil, one Labor, one LGC provision, short excerpts) to design the API against; mark it sample, to be replaced by Generated in P4.
6. `Audit.lean`: prints the summary the site footer will publish (all zeros at this stage, labelled as such); `tools/audit.sh`: lake build + recursive sorry/native_decide/axiom grep + gen check; `tools/gen_lean.py --check` green on empty data; `tools/fetch.py` refuses without `data/sources.yaml` rather than guessing URLs.
7. `.gitignore` (`.lake/`, `data/raw/`, `site/dist/`), `NOTICE` (crediting leanvidhan/CoyStan/lexifina methods + CC0/public-domain layering), `CITATION.cff` skeleton.

## Rules
No dependency without saying so plainly. No `sorry` at the end — a stub is a `def` with a comment. Do not transcribe any law beyond the Archive sample.

## Deliverables
`lean-toolchain`, `lakefile.toml`, root import, `Audit.lean`, `Kernel/{Text,Provenance,Archive}.lean`, `tools/{audit.sh,gen_lean.py,fetch.py}`, `.gitignore`, `NOTICE`, `CITATION.cff`.

## Acceptance
`lake build` exits 0; `bash tools/audit.sh` exits 0 printing zero unfinished proofs; `python tools/gen_lean.py --check` exits 0; `lake exe audit` prints the labelled zero summary.

## Do not
Do not add Mathlib “in case”. Do not hand-write Generated files. Do not connect to any git remote (D1 is the owner's).

## Report
Lean version, build time, audit output, and anything the environment needs (paths, missing tools).
