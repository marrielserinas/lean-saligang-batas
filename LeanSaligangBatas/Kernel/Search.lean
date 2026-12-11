import LeanSaligangBatas.Kernel.Cite

/-!
# Kernel/Search — phrase positions (P3)
-/

namespace SuriBatas.Kernel.Search

open SuriBatas.Kernel

/-- All start positions (≤ byte length) where `pat` occurs in `t`. -/
def findAll (t pat : Text) : List Nat :=
  (List.range (t.bytes.length + 1)).filter fun i =>
    (t.bytes.drop i).take pat.bytes.length == pat.bytes

theorem mem_findAll_iff {t pat : Text} {i : Nat} :
    i ∈ findAll t pat ↔
      i ≤ t.bytes.length ∧ (t.bytes.drop i).take pat.bytes.length = pat.bytes := by
  unfold findAll
  rw [List.mem_filter, List.mem_range]
  constructor
  · rintro ⟨hi, hpat⟩
    exact ⟨by omega, by simpa using hpat⟩
  · rintro ⟨hi, hpat⟩
    exact ⟨by omega, by simp [hpat]⟩

/-- Soundness by day: positions inside the text in force at `d`. -/
def findAllAt (p : Prov) (d : Nat) (pat : Text) : List Nat :=
  match p.textAt d with
  | some t => findAll t pat
  | none => []

end SuriBatas.Kernel.Search
