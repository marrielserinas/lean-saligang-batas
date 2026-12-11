import LeanSaligangBatas.Kernel.Provenance
import Lean.Elab.Term

/-!
# Kernel/Cite — `cite … at <day> says "…"` (P3)

`cite p at d says "q"` is a term of type `Bool`, used as
`theorem h : cite p at d says "q" = true := by decide (+kernel)`.
The quote is elaborated to a literal `⟨len, code⟩` `Text` (computed
from the string's UTF-8 bytes at elaboration time), because kernel
`decide` over `Text.ofString` does not unfold reliably (measured in
P3; see Examples). Day guard: before the first snapshot `checkAt`
is `false`, so any `= true` claim fails to compile — see
`Prov.saysAt_false_of_forall_lt`.
-/

open Lean Lean.Elab.Term Lean.Meta in
/-- Elaborate a string literal to a literal `Text` term. -/
elab "#textLit" s:str : term => do
  let sval : String := s.getString
  let bytes : List Nat := sval.toList.flatMap fun c => SuriBatas.Kernel.Text.utf8Char c.toNat
  let len := bytes.length
  let code := bytes.foldr (fun b acc => b + 256 * acc) 0
  return mkApp2 (mkConst ``SuriBatas.Kernel.Text.mk) (mkNatLit len) (mkNatLit code)

namespace SuriBatas.Kernel.Cite

open SuriBatas.Kernel

def check (t pat : Text) : Bool := t.contains pat

/-- Check `pat` occurs in the text of `p` in force at day `d`. -/
def checkAt (p : Prov) (d : Nat) (pat : Text) : Bool := p.saysAt d pat

/-- `cite p at d says "q"` — Bool term; prove `= true` by `decide`. -/
syntax "cite " term " at " term " says " str : term

macro_rules
  | `(cite $p:term at $d:term says $s:str) =>
    `(checkAt $p $d (#textLit $s : SuriBatas.Kernel.Text))

end SuriBatas.Kernel.Cite
