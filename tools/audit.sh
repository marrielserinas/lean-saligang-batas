#!/usr/bin/env bash
# Layer 1 audit: build + recursive forbidden-token grep + gen check.
# Layer 2 (axiom printing) is Audit.lean via `lake exe audit` in later phases;
# this script must fail while any sorry stands (recursive, Generated included).
set -euo pipefail
cd "$(dirname "$0")/.."
# Environment fallback (recorded in docs/STATUS.md): WinGet Lean 4.36.0 may
# not be on PATH in git-bash on this machine.
if ! command -v lake >/dev/null 2>&1; then
  for d in "$HOME/.elan/bin" "/c/Users/$USER/AppData/Local/Microsoft/WinGet/Packages/Lean.Lean_Microsoft.Winget.Source_8wekyb3d8bbwe/lean-4.36.0-windows/bin"; do
    [ -d "$d" ] && export PATH="$d:$PATH"
  done
fi
PY=$(command -v python3 || command -v python)
# Sequential per-module builds: parallel `lake build` OOMs on this 15GB
# machine (bad_alloc in Generated.Laws.*, recorded 2026-12-11 in STATUS).
for t in LeanSaligangBatas.Kernel.Text LeanSaligangBatas.Kernel.Provenance \
         LeanSaligangBatas.Kernel.Scan LeanSaligangBatas.Kernel.Cite \
         LeanSaligangBatas.Kernel.Search LeanSaligangBatas.Kernel.Examples \
         LeanSaligangBatas.Model.Effectivity LeanSaligangBatas.Lang.Bill \
         Generated.Laws.Eo209_1 Generated.Laws.Eo209_2 Generated.Laws.Pd442_1 \
         Generated.Laws.Pd442_2 Generated.Laws.Act3815_1 Generated.Laws.Act3815_2 \
         Generated.Laws.Eo292 Generated.Laws.Ra7160_1 Generated.Laws.Ra7160_2 \
         Generated.Laws.Ra7160_3 \
         Generated.Laws.Rules_1 Generated.Laws.Rules_2 Generated.Laws.Rules_3 \
         Generated.Laws.Rules_4 Generated.Laws.Rules_5 Generated.Laws.Rules_6 \
         Generated.Laws.Ra386_1 Generated.Laws.Ra386_2 Generated.Laws.Ra386_3 \
         Generated.Laws.Ra386_4 Generated.Laws.Ra386_5 Generated.Laws.Ra386_6 \
         Generated.Laws.Ra386_7 Generated.Laws.Ra386_8 Generated.Laws.Ra386_9 \
         Generated.Laws.Ra386_10 \
         Generated.Laws.Const1987_1 Generated.Laws.Const1987_2 Generated.Inventory \
         Generated.Census Charter.Structure \
         Generated.Replay \
         Generated.Refs.Eo292 Generated.Refs.Eo209 Generated.Refs.Pd442 \
         Generated.Refs.Act3815 Generated.Refs.Ra7160 Generated.Refs.Rules \
         Generated.Refs.Ra386 Generated.Refs.Const1987 \
         LeanSaligangBatas.Findings.Cliffs LeanSaligangBatas.Findings.DanglingRefs \
         LeanSaligangBatas.Findings.Semantics LeanSaligangBatas.Findings.SemanticsFull \
         LeanSaligangBatas.Findings.HandAudit LeanSaligangBatas.Findings.Bills \
         LeanSaligangBatas.Findings.Mutation \
         LeanSaligangBatas; do
  lake build "$t"
done
fail=0
for pat in 'sorry' 'native_decide' '\baxiom\b' 'TODO(unverified)'; do
  if grep -rnE "$pat" --include='*.lean' . --exclude-dir=.lake --exclude-dir=.git 2>/dev/null; then
    echo "audit.sh: forbidden token matched pattern: $pat" >&2; fail=1
  fi
done
"$PY" tools/gen_lean.py --check
if [ "$fail" -ne 0 ]; then echo "audit.sh FAILED" >&2; exit 1; fi
echo "audit.sh OK: build clean, zero forbidden tokens"
