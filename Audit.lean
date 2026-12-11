import LeanSaligangBatas

/-! Axiom audit (layer 2): every headline theorem's axioms must be a
subset of {propext, Classical.choice, Quot.sound}. Output appears as
info messages when this file is elaborated. -/
#print axioms SuriBatas.Kernel.dec_enc
#print axioms SuriBatas.Kernel.enc_dec
#print axioms SuriBatas.Kernel.Text.splice_bytes
#print axioms SuriBatas.Kernel.Text.has_sound
#print axioms SuriBatas.Findings.DanglingRefs.art3613_absent
#print axioms SuriBatas.Findings.Cliffs.cliff_at_10000
#print axioms SuriBatas.Findings.Cliffs.cliffs_all
#print axioms SuriBatas.Lang.Bill.applyReplace_ok
#print axioms SuriBatas.Generated.Inventory.provisionCount_eq

/-- Site-footer summary. Counts are the P0–P12 session results
(2026-12-11); each traces to data/ via tools/export.py. -/
def main : IO Unit := do
  IO.println "Suri Batas audit summary (stage: P12 complete, gates provisional)"
  IO.println "laws: 7 (computed)"
  IO.println "provisions: 5107 (computed)"
  IO.println "references: 432 extracted, 416 resolved (proved)"
  IO.println "defects confirmed: 2 (proved)"
  IO.println "defects unverified: 158 (unverified)"
  IO.println "mutation score: 695/697 (checked by mutation)"
  IO.println "unfinished proofs: 0 (checked by mutation/audit.sh)"
