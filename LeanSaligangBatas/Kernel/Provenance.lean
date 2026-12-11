import LeanSaligangBatas.Kernel.Text

/-!
# Kernel/Provenance — dated snapshots

A provision is a history of dated snapshots. `len`/`code` carry the
snapshot's text (plan/01 §2.2 shows provenance fields; the text code is
added here so `cite … at <day>` can select text by day — recorded
deviation, see docs/STATUS.md P3).
-/

namespace SuriBatas.Kernel

inductive Source where
  | gazette
  | elibrary
  | lexifinaPin
  deriving DecidableEq, Repr

/-- Law identifier, e.g. `ra7160`, `pd442`, `act3815`. -/
abbrev LawId := String

structure Snapshot where
  day : Nat
  source : Source
  sha256 : String
  amendingLaw : Option LawId
  len : Nat
  code : Nat
  deriving DecidableEq, Repr

namespace Snapshot

def text (s : Snapshot) : Text := ⟨s.len, s.code⟩

end Snapshot

/-- A provision: dated snapshots, as enacted first, then one per
applying amendment (P5). Lists are kept in effectivity order. -/
structure Prov where
  snaps : List Snapshot
  deriving DecidableEq, Repr

namespace Prov

def versions (p : Prov) : List Snapshot := p.snaps

/-- Last snapshot on or before `d` (in list order); `none` before the
first snapshot. (`atDay`: `at` is a keyword.) -/
def atDay (p : Prov) (d : Nat) : Option Snapshot :=
  p.snaps.foldl (fun acc s => if s.day ≤ d then some s else acc) none

def firstDay (p : Prov) : Option Nat := p.snaps.head?.map Snapshot.day

/-- Text of the snapshot in force at `d`, if any. -/
def textAt (p : Prov) (d : Nat) : Option Text := (p.atDay d).map Snapshot.text

/-- Does the text in force at `d` contain `pat`? Before the first
snapshot: `false` (the day guard — no text is in force yet). -/
def saysAt (p : Prov) (d : Nat) (pat : Text) : Bool :=
  match p.textAt d with
  | some t => t.contains pat
  | none => false

private theorem foldl_atDay_of_forall_lt (d : Nat) :
    ∀ (l : List Snapshot) (acc : Option Snapshot),
      (∀ s ∈ l, d < s.day) →
      l.foldl (fun acc s => if s.day ≤ d then some s else acc) acc = acc := by
  intro l
  induction l with
  | nil => intro acc _; rfl
  | cons s rest ih =>
      intro acc h
      have hs : d < s.day := h s (by simp)
      have hrest : ∀ x ∈ rest, d < x.day := fun x hx => h x (List.mem_cons_of_mem _ hx)
      simp only [List.foldl_cons]
      have hnd : ¬ s.day ≤ d := by omega
      simp only [hnd, ite_false]
      exact ih acc hrest

/-- Before every snapshot day, `atDay` is `none`. -/
theorem atDay_none_of_forall_lt {p : Prov} {d : Nat}
    (h : ∀ s ∈ p.snaps, d < s.day) : p.atDay d = none := by
  unfold atDay
  exact foldl_atDay_of_forall_lt d p.snaps none h

/-- Corollary for `textAt uses`: no snapshot ⇒ no text ⇒ `saysAt` false. -/
theorem saysAt_false_of_forall_lt {p : Prov} {d : Nat} {pat : Text}
    (h : ∀ s ∈ p.snaps, d < s.day) : p.saysAt d pat = false := by
  unfold saysAt
  rw [textAt, atDay_none_of_forall_lt h]
  rfl

end Prov

end SuriBatas.Kernel
