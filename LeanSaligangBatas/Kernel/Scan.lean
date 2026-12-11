import LeanSaligangBatas.Kernel.Text

/-!
# Kernel/Scan — structural scans over provision keys (P4)

Single-pass duplicate scan used by generated modules: the kernel
recomputes the duplicate list and `lake build` fails unless it equals
the Python-computed expectation written into the theorem statement.
-/

namespace SuriBatas.Kernel.Scan

/-- Keys occurring more than once, in order of second occurrence. -/
def dupScan (keys : List Nat) : List Nat :=
  (keys.foldl (fun (seen, dups) k =>
    if seen.contains k then
      (seen, if dups.contains k then dups else dups ++ [k])
    else
      (k :: seen, dups)) ([], [])).2

/-- References whose target key is not in the pilot key set. -/
def unresolvedRefs (keys : List Nat) (refs : List (Nat × Nat)) : List (Nat × Nat) :=
  refs.filter fun r => !(keys.contains r.2)

/-- Adjacent pairs strictly increasing (numbering-sequence check). -/
def adjacentIncreasing : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: rest => (a < b) && adjacentIncreasing (b :: rest)

end SuriBatas.Kernel.Scan
