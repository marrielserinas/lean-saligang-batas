import Generated.Laws.Pd442_1
import Generated.Laws.Pd442_2
import LeanSaligangBatas.Kernel.Text

/-!
# Findings/Semantics — P13 semantic/logical defects, proved cores (Level 2)

Two confirmed defects from tools/semantic_scan.py, agent-read and
verified against the E-Library original (showdocs/26/25306, fetched
2026-12-11); full records in data/defects/verification.jsonl.

1. PD 442 Art. 199 figure conflict: "twenty-six pesos (726)" — the
   spelled-out amount (26) and the parenthesised numeral (726) differ.
2. PD 442 Art. 260(i) self-referential definition: "Unfair labor
   practice" means any unfair labor practice as defined by this Code.

Scan classes with ZERO candidates in the pilot corpus (stated plainly):
count-vs-list mismatches (one pattern hit agreed), empty numeric ranges.
The other three figure candidates agreed once the number-words parser
handled millions (extractor errors, filed in the conveyor).
-/

namespace SuriBatas.Findings.Semantics

open SuriBatas.Kernel

/-- Spelled-out amount in Art. 199's floor clause. -/
def wordsValue199 : Nat := 26

/-- Parenthesised numeral in the same clause. -/
def numeralValue199 : Nat := 726

/-- The two readings of the same figure differ. -/
theorem fig199_values_differ : wordsValue199 ≠ numeralValue199 := by
  decide

set_option maxRecDepth 100000 in
set_option maxHeartbeats 1600000 in
/-- The conflicting words occur verbatim in as-made PD 442 Art. 199. -/
theorem fig199_quote_present :
    Text.has SuriBatas.Generated.Laws.Pd442.pd442_art_199.bytes
      [116, 119, 101, 110, 116, 121, 45, 115, 105, 120, 32, 112, 101, 115, 111, 115, 32, 40, 55, 50, 54, 41] = true := by
  decide

set_option maxRecDepth 100000 in
set_option maxHeartbeats 1600000 in
/-- The self-referential definition occurs verbatim in PD 442 Art. 260. -/
theorem ulp_self_referential :
    Text.has SuriBatas.Generated.Laws.Pd442.pd442_art_260.bytes
      [34, 85, 110, 102, 97, 105, 114, 32, 108, 97, 98, 111, 114, 32, 112, 114, 97, 99, 116, 105, 99, 101, 34, 32, 109, 101, 97, 110, 115, 32, 97, 110, 121, 32, 117, 110, 102, 97, 105, 114, 32, 108, 97, 98, 111, 114, 32, 112, 114, 97, 99, 116, 105, 99, 101, 32, 97, 115, 32, 100, 101, 102, 105, 110, 101, 100, 32, 98, 121, 32, 116, 104, 105, 115, 32, 67, 111, 100, 101, 46] = true := by
  decide

end SuriBatas.Findings.Semantics
