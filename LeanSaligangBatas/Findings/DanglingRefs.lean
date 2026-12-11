import Generated.Laws.Ra386_1
import Generated.Laws.Pd442_2
import Generated.Laws.Rules_1
import Generated.Laws.Rules_5
import LeanSaligangBatas.Kernel.Text

/-!
# Findings/DanglingRefs — the two confirmed defects, as theorems (Level 1/2)

Both rows ship in faults/confirmed_defects.csv with verification records
in data/defects/verification.jsonl (double-sourced). These theorems
certify the structural half against the generated corpus encodings;
fidelity to the official witnesses is carried by the quoted words +
provenance in the verification records.

1. RA 386 Art. 53 cites "(Sec. 1a, art. 3613)"; RA 386's numbering
   (Generated.Laws.Ra386.keys, witness-extracted Arts. 1–2270) contains
   no 3613.
2. PD 442 Art. 252 cites "Article 251 (b)"; the as-made Art. 251 text
   contains no "(b)" fraccion marker, while Art. 252's citing words do
   occur in its text.
3. Rules of Court Rule 122 Sec. 12 cites "section 8"; Rule 122 has no
   Sec. 8 (key 122008 absent from Generated.Laws.Rules.keys; E-Library
   1964 Rules numbering likewise skips 8). Confirmed by agent
   self-verification under owner instruction, 2026-12-11.
-/

namespace SuriBatas.Findings.DanglingRefs

open SuriBatas.Kernel

set_option maxRecDepth 100000 in
/-- No Article 3613 in the Civil Code numbering. -/
theorem art3613_absent : 3613 ∉ SuriBatas.Generated.Laws.Ra386.keys := by
  decide

set_option maxRecDepth 100000 in
set_option maxHeartbeats 1600000 in
/-- "(b)" does not occur in as-made PD 442 Art. 251. -/
theorem pd251_no_fraccion_b :
    Text.has SuriBatas.Generated.Laws.Pd442.pd442_art_251.bytes [40, 98, 41] = false := by
  decide

set_option maxRecDepth 100000 in
set_option maxHeartbeats 1600000 in
/-- The citing words "Article 251 (b)" do occur in PD 442 Art. 252. -/
theorem pd252_cites_251b :
    Text.has SuriBatas.Generated.Laws.Pd442.pd442_art_252.bytes
      [65, 114, 116, 105, 99, 108, 101, 32, 50, 53, 49, 32, 40, 98, 41] = true := by
  decide

set_option maxRecDepth 100000 in
/-- Rule 122 has no Sec. 8 (key 122*1000+8 absent). -/
theorem rule122_sec8_absent : 122008 ∉ SuriBatas.Generated.Laws.Rules.keys := by
  decide

set_option maxRecDepth 100000 in
set_option maxHeartbeats 1600000 in
/-- The citing words "as provided in section 8" occur in Rule 122 Sec. 12. -/
theorem rule122_cites_section8 :
    Text.has SuriBatas.Generated.Laws.Rules.rules_rule_122_sec_012.bytes
      [97, 115, 32, 112, 114, 111, 118, 105, 100, 101, 100, 32, 105, 110, 32, 115, 101, 99, 116, 105, 111, 110, 32, 56] = true := by
  decide

end SuriBatas.Findings.DanglingRefs
