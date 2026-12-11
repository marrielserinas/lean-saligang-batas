import LeanSaligangBatas.Kernel.Text

/-!
# Findings/Cliffs — LGC §143(a) business-tax schedule (Level 2)

Provenance: Republic Act No. 7160 §143(a) (data/laws/ra7160/0143-sec-143.txt),
quoted words: "On manufacturers, assemblers, repackers, processors, brewers,
distillers, rectifiers, and compounders of liquors, distilled spirits, and
wines or manufacturers of any article of commerce of whatever kind or nature,
in accordance with the following schedule: ... Less than P10,000.00 — P165.00;
P10,000.00 or more but less than 15,000.00 — 220.00; ..." (full bracket table
in the quoted source file; amounts in centavos below).
Gazette witness: RA 7160 page/PDF (manifest w1-gazette-ra7160-lgc-pdf),
fetched 2026-12-11.

Literal reading (encoded here): the schedule states fixed peso amounts of
tax per annum bracket, so crossing a bracket boundary by one centavo can
raise the tax by far more than the extra centavo — after-tax income drops
(a notch). Dual-reading note: §143 says a municipality "may impose" taxes
in accordance with the schedule and the top bracket is a rate "not
exceeding thirty-seven and a half percent (37½%) of one percent (1%)";
municipal ordinances/IRR practice may soften the literal fixed amounts.
This module certifies only the arithmetic of the encoded literal reading,
not any practice effect.
-/

namespace SuriBatas.Findings.Cliffs

/-- §143(a) tax in centavos for gross sales/receipts `g` in centavos
(fixed bracket amounts; top bracket at the 0.375% cap reading). -/
def taxA (g : Nat) : Nat :=
  if g < 1000000 then 16500
  else if g < 1500000 then 22000
  else if g < 2000000 then 30200
  else if g < 3000000 then 44000
  else if g < 4000000 then 66000
  else if g < 5000000 then 82500
  else if g < 7500000 then 132000
  else if g < 10000000 then 165000
  else if g < 15000000 then 220000
  else if g < 20000000 then 275000
  else if g < 30000000 then 385000
  else if g < 50000000 then 550000
  else if g < 75000000 then 800000
  else if g < 100000000 then 1000000
  else if g < 200000000 then 1375000
  else if g < 300000000 then 1650000
  else if g < 400000000 then 1980000
  else if g < 500000000 then 2310000
  else if g < 650000000 then 2437500
  else g * 375 / 100000

/-- Net after this tax (Nat truncated subtraction; boundaries below have g > tax). -/
def net (g : Nat) : Nat := g - taxA g

/-- First boundary (₱10,000): earning one centavo more (₱9,999.99 → ₱10,000.00)
raises tax from ₱165.00 to ₱220.00, so net falls by ₱54.99. -/
theorem cliff_at_10000 : net 999999 > net 1000000 ∧ taxA 999999 = 16500 ∧ taxA 1000000 = 22000 := by
  decide

/-- Every fixed-bracket boundary in §143(a) is a notch: net at
(boundary − 1 centavo) exceeds net at the boundary. -/
theorem cliffs_all : ∀ b : Nat, b ∈ [1000000, 1500000, 2000000, 3000000, 4000000, 5000000,
    7500000, 10000000, 15000000, 20000000, 30000000, 50000000, 75000000, 100000000,
    200000000, 300000000, 400000000, 500000000] → net (b - 1) > net b := by
  decide

/-- The cap boundary is NOT a notch under the cap reading: tax at
₱6,499,999.99 (fixed ₱24,375.00) equals tax at ₱6,500,000.00
(0.375% = ₱24,375.00), so net rises by the extra centavo. -/
theorem cap_boundary_smooth : net 649999999 < net 650000000 ∧
    taxA 649999999 = taxA 650000000 := by
  decide

/-- Inside the top bracket the literal cap reading is 37.5% of 1% = 0.375%. -/
theorem top_bracket_cap (g : Nat) (h : 650000000 ≤ g) : taxA g = g * 375 / 100000 := by
  unfold taxA
  simp [show ¬ g < 1000000 by omega, show ¬ g < 1500000 by omega,
    show ¬ g < 2000000 by omega, show ¬ g < 3000000 by omega,
    show ¬ g < 4000000 by omega, show ¬ g < 5000000 by omega,
    show ¬ g < 7500000 by omega, show ¬ g < 10000000 by omega,
    show ¬ g < 15000000 by omega, show ¬ g < 20000000 by omega,
    show ¬ g < 30000000 by omega, show ¬ g < 50000000 by omega,
    show ¬ g < 75000000 by omega, show ¬ g < 100000000 by omega,
    show ¬ g < 200000000 by omega, show ¬ g < 300000000 by omega,
    show ¬ g < 400000000 by omega, show ¬ g < 500000000 by omega,
    show ¬ g < 650000000 by omega]

end SuriBatas.Findings.Cliffs
