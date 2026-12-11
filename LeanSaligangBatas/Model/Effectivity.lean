import LeanSaligangBatas.Kernel.Text

/-!
# Model/Effectivity — effectivity is computed, not looked up (P5)

Default rule (Civil Code Art. 2; Administrative Code Book I Ch. 5 §18):
laws take effect fifteen days after publication "unless otherwise
provided". Per-act overrides (fixed dates, immediate effect, delayed
periods) are data quoted per act (`data/effectivity.json`); this module
is the arithmetic mechanism. Python mirror: `tools/apply_amendments.py`
(`add_days`), cross-checked on the examples below.
-/

namespace SuriBatas.Model.Effectivity

def isLeap (y : Nat) : Bool :=
  (y % 4 == 0 && y % 100 != 0) || y % 400 == 0

def daysInMonth (y m : Nat) : Nat :=
  match m with
  | 2 => if isLeap y then 29 else 28
  | 4 => 30
  | 6 => 30
  | 9 => 30
  | 11 => 30
  | _ => 31

/-- Next calendar day, dates as YYYYMMDD. -/
def nextDay (d : Nat) : Nat :=
  let y := d / 10000
  let m := (d / 100) % 100
  let dd := d % 100
  if dd < daysInMonth y m then d + 1
  else if m < 12 then (y * 100 + (m + 1)) * 100 + 1
  else (y + 1) * 10000 + 101

/-- Add `n` days to a YYYYMMDD date by stepping. -/
def addDays : Nat → Nat → Nat
  | d, 0 => d
  | d, k + 1 => addDays (nextDay d) k

/-- Effectivity day: per-act override if present, else the 15-day
default after publication. -/
def effectivityDay (published : Nat) (overrideDay : Option Nat) : Nat :=
  overrideDay.getD (addDays published 15)

/-- RA 8533: published 1998-02-28 (laws.csv), 15-day clause → 1998-03-15. -/
theorem ra8533_example : addDays 19980228 15 = 19980315 := by decide

/-- Leap year (2000): Feb 28 + 15 days lands on Mar 14. -/
theorem leap_2000 : addDays 20000228 15 = 20000314 := by decide

/-- Century non-leap (1900): Feb 28 + 15 days lands on Mar 15. -/
theorem nonleap_1900 : addDays 19000228 15 = 19000315 := by decide

theorem override_wins (p o : Nat) : effectivityDay p (some o) = o := rfl

theorem default_is_15 (p : Nat) : effectivityDay p none = addDays p 15 := rfl

end SuriBatas.Model.Effectivity
