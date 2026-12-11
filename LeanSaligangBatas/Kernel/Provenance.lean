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

end Prov

end SuriBatas.Kernel
