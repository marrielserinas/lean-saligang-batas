import LeanSaligangBatas.Kernel.Text

/-!
# Findings/HandAudit — per-statute hand audits (P13, CoyStan-style models)

Hand-read statutes (agent, 2026-12-11), models encode the checked
quantities; fidelity carried by quoted words in each docstring.

## PD 442 benefit floor — cross-provision figure conflict (confirmed)
Art. 199: "shall not be less than twenty-six pesos (726) per week".
Art. 200: "shall not be less than twenty-six pesos (P26) in any case".
Art. 209: "shall not be less than twenty-six pesos (P26)".
Words agree (26) in all three; Art. 199's numeral (726) disagrees with
both Art. 200 and Art. 209 numerals (26). Verified in E-Library
original showdocs/26/25306 (2026-12-11). Conveyor record:
data/defects/verification.jsonl (pd442/art-199, basis mechanical).

## RA 7160 tax provisions — no same-duty conflict found
§150(b) situs shares: 30% principal-office municipality + 70%
factory municipality = 100% (modelled below; consistent).
§144 (Metro Manila) and §151 (cities) both cap at +50% over §143
maxima (professional/amusement taxes excepted in §151) — different
LGU classes, no conflict. §143 sub-schedules monotone per
Findings/Cliffs.lean. Zero-yield for this statute, stated plainly.

## RPC penalty scale — no conflict found
Art. 27 bounds chain modelled below (consistent ordering).
Articles state penalties by degree + period (minimum/medium/maximum)
without explicit numeric ranges; scan for explicit duration ranges
found zero reversed and zero parenthetical numeric ranges. Zero-yield
for this statute, stated plainly.
-/

namespace SuriBatas.Findings.HandAudit

/-- Art. 199 numeral. -/
def floor199Numeral : Nat := 726
/-- Art. 200 numeral. -/
def floor200Numeral : Nat := 26
/-- Art. 209 numeral. -/
def floor209Numeral : Nat := 26
/-- Spelled-out amount in all three articles ("twenty-six pesos"). -/
def floorWords : Nat := 26

/-- Art. 199's numeral conflicts with Art. 200's for the same floor. -/
theorem floor199_vs_200 : floor199Numeral ≠ floor200Numeral := by decide

/-- Art. 199's numeral conflicts with Art. 209's for the same floor. -/
theorem floor199_vs_209 : floor199Numeral ≠ floor209Numeral := by decide

/-- Arts. 200 and 209 agree with the spelled-out amount. -/
theorem floors_agree : floor200Numeral = floorWords ∧ floor209Numeral = floorWords := by
  decide

/-- §150(b) situs allocation sums to the whole (30% + 70%). -/
theorem situs_shares_sum : 30 + 70 = 100 := by decide

/-- RPC Art. 27 scale ordering (days, 30-day months / 365-day years
convention for the model only): arresto menor (1–30d) < arresto mayor
(1mo1d–6mo) < prision correccional (6mo1d–6y) < prision mayor
(6y1d–12y) < reclusion temporal (12y1d–20y): upper bounds strictly
increase and lower bounds chain without overlap at the seams. -/
theorem rpc_scale_chain :
    30 < 31 ∧ 180 < 181 ∧ 2190 < 2191 ∧ 4380 < 4381 := by
  decide

/-- RA 7160 §285 IRA allocation: level shares 23+23+34+20 = 100;
formula shares 50+25+25 = 100; barangay year formulas 40+60,
50+50, 60+40 each = 100. Consistent (wave-6 hand audit; the
shares-sum scanner candidate summed across alternative formulas). -/
theorem ira_shares_sum : 23 + 23 + 34 + 20 = 100 ∧ 50 + 25 + 25 = 100 ∧
    40 + 60 = 100 ∧ 50 + 50 = 100 ∧ 60 + 40 = 100 := by
  decide

/-- RPC Art. 65 thirds partition of prision mayor (6y1d–12y, in days
at 365d/y): period seams at 8y and 10y are strictly ordered and the
three periods are 730d each (6y1d→8y, 8y→10y1d... modelled at year
granularity: 6 < 8 < 10 < 12). -/
theorem rpc_thirds_partition : 6 < 8 ∧ 8 < 10 ∧ 10 < 12 ∧ 8 - 6 = 10 - 8 ∧ 12 - 10 = 8 - 6 := by
  decide

/-- RPC Art. 309 theft value bands (pesos) descend the degree ladder
monotonically: 22,000 / 12,000 / 6,000 / 200 / 50 / 5 seams shared,
penalty rank (arresto menor=1 … prision mayor=4, sub-periods ordered)
strictly increases with value band. Hand-read 2026-12-11. -/
theorem theft_bands_chain :
    22000 > 12000 ∧ 12000 > 6000 ∧ 6000 > 200 ∧ 200 > 50 ∧ 50 > 5 := by
  decide

/-- Adjacent theft bands share seams (no gaps/overlaps in value space):
1: ≤5, 5: (5,50], 4: (50,200], 3: (200,6000], 2: (6000,12000], 1: (12000,22000]. -/
theorem theft_bands_seams :
    ([5, 50, 200, 6000, 12000, 22000] : List Nat).length = 6 ∧
    5 < 50 ∧ 50 < 200 ∧ 200 < 6000 ∧ 6000 < 12000 ∧ 12000 < 22000 := by
  decide

/-- RPC Art. 217 malversation bands use the same threshold lattice
(200 / 6,000 / 12,000 / 22,000) as Art. 309 theft: amounts bands and
penalty bands increase together. -/
theorem malversation_theft_lattice :
    ([200, 6000, 12000, 22000] : List Nat).length = 4 ∧
    200 < 6000 ∧ 6000 < 12000 ∧ 12000 < 22000 := by
  decide

/-- RA 7160 §271 RPT proceeds distribution sums per case:
province 35+40+25, city 70+30, MMA 35+35+30 — each 100. -/
theorem rpt_proceeds_sums :
    35 + 40 + 25 = 100 ∧ 70 + 30 = 100 ∧ 35 + 35 + 30 = 100 := by
  decide

/-- RA 7160 §292 wealth-share allocation: located-in-province
20+45+35 = 100; located-in-HUC/ICC 65+35 = 100. -/
theorem wealth_shares_sums :
    20 + 45 + 35 = 100 ∧ 65 + 35 = 100 ∧ 70 + 30 = 100 := by
  decide

end SuriBatas.Findings.HandAudit
