import LeanSaligangBatas.Kernel.Text
import LeanSaligangBatas.Kernel.Scan
import Lean.Elab.Command

/-!
# Lang/Bill — amendments as data, `#lint`/`#test` commands (P8)

A bill is a list of clauses over `Text` targets. `applyReplace` splices
only when the anchor occurs **exactly once** in the target bytes
(anchor-not-found and anchor-ambiguous are refusals, by construction).
`lintBill` returns one finding string per clause; the `#lint` command
evaluates it at elaboration time and logs the findings, and `#test`
re-asks Charter structural checks. What must be trusted (that a clause
fits its statutory target) is proved by each bill's own theorems —
see Findings/Bills.lean validation in docs/review/.
Usage note: `#lint`/`#test` take terms (named bill/key constants are
the tested form; bare numeral lists hit a core-elaborator synthetic
metavariable for `OfNat` instances).
-/

namespace SuriBatas.Lang.Bill

open SuriBatas.Kernel

inductive Clause where
  | replace (target : Text) (anchor repl : List Nat)
  | replaceWhole (target : Text) (repl : List Nat)
  | repeal (target : Text)
  deriving DecidableEq, Repr

abbrev Bill := List Clause

/-- All start positions of `pat` in `bs`. -/
def positions (bs pat : List Nat) : List Nat :=
  (List.range (bs.length + 1)).filter fun i => (bs.drop i).take pat.length == pat

/-- Splice `repl` for the unique occurrence of `anchor`; refuses
(`none`) when the anchor occurs zero or several times. -/
def applyReplace (t : Text) (anchor repl : List Nat) : Option Text :=
  match positions t.bytes anchor with
  | [i] => some ⟨(t.bytes.take i ++ repl ++ t.bytes.drop (i + anchor.length)).length,
      SuriBatas.Kernel.enc (t.bytes.take i ++ repl ++ t.bytes.drop (i + anchor.length))⟩
  | _ => none

/-- One finding per clause: `ok:…` or a named refusal. -/
def verdict : Clause → String
  | .replace t anchor _ =>
      match positions t.bytes anchor with
      | [_] => "ok: anchor occurs once"
      | [] => "refused: anchor-not-found"
      | _ => "refused: anchor-ambiguous"
  | .replaceWhole _ _ => "ok: whole-provision replacement (anchor is the whole text)"
  | .repeal _ => "flagged: repeal — citing provisions must be re-checked (see #test)"

def lintBill (b : Bill) : List String := b.map verdict

/-- Charter structural tests over a law's key list. -/
def charterTests (keys : List Nat) : List String :=
  [if SuriBatas.Kernel.Scan.adjacentIncreasing keys then "ok: numbering strictly increasing" else "flagged: numbering not strictly increasing",
   if SuriBatas.Kernel.Scan.dupScan keys == [] then "ok: no duplicate keys" else "flagged: duplicate keys present"]

/-- Toy apply example: unique anchor splices. -/
theorem applyReplace_ok : applyReplace (Text.ofString "hello world") [119, 111, 114] [119, 111, 109] =
    some (Text.ofString "hello womld") := by decide

/-- Anchor occurring twice is refused. -/
theorem applyReplace_ambiguous : applyReplace (Text.ofString "ababab") [97, 98] [120] = none := by
  decide

/-- Anchor absent is refused. -/
theorem applyReplace_absent : applyReplace (Text.ofString "hello") [122, 122] [120] = none := by
  decide

/-- Lint of a toy bill. -/
theorem lint_toy : lintBill [.replace (Text.ofString "hello world hello") [104, 101, 108, 108, 111] [88]] =
    ["refused: anchor-ambiguous"] := by decide

end SuriBatas.Lang.Bill

open Lean Elab Command Term Meta in
/-- Extract string literals from a reduced `List String` expression. -/
def extractStrings : Expr → List String
  | .app (.app (.app (.const ``List.cons _) _) x) xs =>
      (match x with | .lit (.strVal s) => [s] | _ => [])
      ++ extractStrings xs
  | _ => []

open Lean Elab Command Term Meta in
/-- Deep reduction with fuel: whnf, then recurse into subterms. -/
def deepReduce : Nat → Expr → MetaM Expr
  | 0, e => return e
  | fuel + 1, e => do
      let e ← whnf e
      match e with
      | .app f a => do
          let f' ← deepReduce fuel f
          let a' ← deepReduce fuel a
          return mkApp f' a'
      | .lam n t b bi => do
          let t' ← deepReduce fuel t
          let b' ← deepReduce fuel b
          return .lam n t' b' bi
      | .forallE n t b bi => do
          let t' ← deepReduce fuel t
          let b' ← deepReduce fuel b
          return .forallE n t' b' bi
      | _ => return e

open Lean Elab Command Term Meta in
def deepReduceApp (e : Expr) : MetaM Expr := deepReduce 100000 e

open Lean Elab Command Term Meta in
/-- `#lint <billTerm>` — elaborate the bill term, reduce `lintBill`
applied to it, and log one finding per clause. -/
elab "#lint " t:term : command => do
  let e ← liftTermElabM do
    elabTerm t (some (mkConst ``SuriBatas.Lang.Bill.Bill))
  let app := mkApp (mkConst ``SuriBatas.Lang.Bill.lintBill) e
  let r ← liftTermElabM do deepReduceApp app
  for f in extractStrings r do
    logInfo f

open Lean Elab Command Term Meta in
/-- `#test <keysTerm>` — Charter structural tests on a key list,
evaluated and logged like `#lint`. -/
elab "#test " t:term : command => do
  let e ← liftTermElabM do
    let ty ← elabType (← `(List Nat))
    let e ← elabTerm t (some ty)
    let _ ← synthesizeSyntheticMVars
    pure e
  let app := mkApp (mkConst ``SuriBatas.Lang.Bill.charterTests) e
  let r ← liftTermElabM do deepReduceApp app
  for f in extractStrings r do
    logInfo f
