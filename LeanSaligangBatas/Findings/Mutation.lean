import LeanSaligangBatas.Kernel.Text

/-!
# Findings/Mutation — Lean sample for the P7 mutation harness

Three concrete mutants (toy strings, no law text) whose mutant codes
differ from the originals, proved by kernel `decide`. The full harness
(695/697) is tools/mutate.py; this module is its Lean sample.
-/

namespace SuriBatas.Findings.Mutation

open SuriBatas.Kernel

/-- delete_char mutant: dropping `x` changes the code. -/
theorem delete_char_rejected :
    Text.ofString "axb" ≠ Text.ofString "ab" := by decide

/-- change_digit mutant. -/
theorem change_digit_rejected :
    Text.ofString "art32" ≠ Text.ofString "art33" := by decide

/-- insert_space mutant. -/
theorem insert_space_rejected :
    Text.ofString "ab" ≠ Text.ofString "a b" := by decide

end SuriBatas.Findings.Mutation
