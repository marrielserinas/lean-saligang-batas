/-!
# Kernel/Text — words as numbers

Encoding decision (plan/01 §2.1, leanvidhan method, Apache 2.0):
a text is a base-256 `Nat` code over its UTF-8 bytes, least significant
byte first, with the byte length carried explicitly beside the code
(a bare code cannot distinguish `[0]` from `[]`).

Granularity and timings: measured in P3 (see header record there);
generated proof data uses literal `⟨len, code⟩` values because kernel
`decide` over `Text.ofString` does not unfold reliably.

Definitions only in P0; round-trip and splice theorems proved in P3.
-/

namespace SuriBatas.Kernel

/-- Base-256 encoding, least significant byte first. -/
def enc : List Nat → Nat
  | [] => 0
  | b :: bs => b + 256 * enc bs

/-- Decode `len` bytes from a code. -/
def dec : Nat → Nat → List Nat
  | _, 0 => []
  | n, k + 1 => (n % 256) :: dec (n / 256) k

/-- A text: explicit length beside its base-256 code. -/
structure Text where
  len : Nat
  code : Nat
  deriving DecidableEq, Repr

namespace Text

/-- The bytes of a text. -/
def bytes (t : Text) : List Nat := dec t.code t.len

/-- Text from a byte list (bytes assumed < 256; see `dec_enc` in P3). -/
def ofBytes (bs : List Nat) : Text := ⟨bs.length, enc bs⟩

/-- UTF-8 bytes of one unicode codepoint (manual bit encoding;
core `String` exposes no byte view in 4.36). -/
def utf8Char (n : Nat) : List Nat :=
  if n < 0x80 then [n]
  else if n < 0x800 then [0xC0 + n / 0x40, 0x80 + n % 0x40]
  else if n < 0x10000 then
    [0xE0 + n / 0x1000, 0x80 + (n / 0x40) % 0x40, 0x80 + n % 0x40]
  else
    [0xF0 + n / 0x40000, 0x80 + (n / 0x1000) % 0x40,
     0x80 + (n / 0x40) % 0x40, 0x80 + n % 0x40]

/-- Text from a string via UTF-8 encoded codepoints. -/
def ofString (s : String) : Text :=
  ofBytes (s.toList.flatMap fun c => utf8Char c.toNat)

/-- Byte splice: replace the `newb.length` bytes at `start`. -/
def spliceBytes (bs newb : List Nat) (start : Nat) : List Nat :=
  bs.take start ++ newb ++ bs.drop (start + newb.length)

/-- Splice bytes into a text at `start`. -/
def splice (t : Text) (start : Nat) (newb : List Nat) : Text :=
  ofBytes (spliceBytes t.bytes newb start)

/-- Slice bytes `[i, j)` of a text. -/
def slice (t : Text) (i j : Nat) : Text :=
  ofBytes ((t.bytes.take j).drop i)

/-- Substring search over byte lists (kernel-unfoldable, index based). -/
def has (bs pat : List Nat) : Bool :=
  (List.range (bs.length + 1)).any fun i => (bs.drop i).take pat.length == pat

/-- Substring search over texts. -/
def contains (t pat : Text) : Bool := has t.bytes pat.bytes

end Text

end SuriBatas.Kernel
