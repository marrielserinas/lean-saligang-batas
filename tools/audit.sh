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
lake build
fail=0
for pat in 'sorry' 'native_decide' '\baxiom\b' 'TODO(unverified)'; do
  if grep -rnE "$pat" --include='*.lean' . --exclude-dir=.lake --exclude-dir=.git 2>/dev/null; then
    echo "audit.sh: forbidden token matched pattern: $pat" >&2; fail=1
  fi
done
"$PY" tools/gen_lean.py --check
if [ "$fail" -ne 0 ]; then echo "audit.sh FAILED" >&2; exit 1; fi
echo "audit.sh OK: build clean, zero forbidden tokens"
