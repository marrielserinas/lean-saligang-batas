import LeanSaligangBatas.Kernel.Cite
import LeanSaligangBatas.Kernel.Search

/-!
# Kernel/Examples — `cite` passing forms (P3)

Toy strings only; no law text here. The deliberately wrong quote
below is commented out; verified failing in a scratch copy during P3
(2026-12-11) with exact error:

  Tactic `decide` proved that the proposition
    Cite.checkAt Examples.toy 20000101 { len := 7, code := 28562436146556775 } = true
  is false

Before-first-snapshot guard: `cite toy at 19990101 says "hello"`
is likewise decidably false because `textAt` is `none` (day 19990101
precedes the only snapshot, 20000101) — by `Prov.saysAt_false_of_forall_lt`.
-/

namespace SuriBatas.Kernel.Examples

open SuriBatas.Kernel

private def toyText : Text := Text.ofString "hello world hello"

def toy : Prov :=
  ⟨[⟨20000101, .elibrary, "toy", none, toyText.len, toyText.code⟩]⟩

/-- Passing cite at the snapshot day. -/
theorem hello_ok : Cite.checkAt toy 20000101
    (Text.ofString "world") = true := by decide

/-- The `cite … at … says …` macro form (literal-code quote). -/
theorem hello_macro : cite toy at 20000101 says "world" = true := by decide

/-- Search finds both occurrences of "hello" (positions 0 and 12). -/
theorem search_hello : Search.findAll toyText (Text.ofString "hello") = [0, 12] := by
  decide

-- Deliberately wrong (verified failing in scratch, see header):
-- theorem wrong : cite toy at 20000101 says "goodbye" = true := by decide
-- theorem too_early : cite toy at 19990101 says "hello" = true := by decide

end SuriBatas.Kernel.Examples
