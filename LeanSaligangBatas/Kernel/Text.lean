/-!
# Kernel/Text — words as numbers

Encoding decision (plan/01 §2.1, leanvidhan method, Apache 2.0):
a text is a base-256 `Nat` code over its UTF-8 bytes, least significant
byte first, with the byte length carried explicitly beside the code
(a bare code cannot distinguish `[0]` from `[]`).

Granularity and timings (P3, 2026-12-11, this machine, `lake env lean`
wall time incl. ~2s startup, `set_option maxRecDepth 100000`):
- literal `⟨len, code⟩`, ~400 bytes: 3.26s OK; ~3,000 bytes: 4.42s OK.
- `Text.ofString`, ~400 bytes: 64.29s OK; ~3,000 bytes: heartbeat
  timeout at `whnf` (fails). Without `maxRecDepth`, both forms hit
  the default recursion-depth limit already at ~400 bytes.
Decision: generated proof data uses literal `⟨len, code⟩` values
(per-provision granularity); generated modules carry
`set_option maxRecDepth 100000`. `ofString` is for small examples only.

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

/-! ## Round-trip and splice theorems (P3) -/

theorem pow256_succ (n : Nat) : 256 ^ (n + 1) = 256 * 256 ^ n := by
  rw [Nat.pow_succ, Nat.mul_comm]

theorem dec_length (n k : Nat) : (dec n k).length = k := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => simp [dec, ih]

theorem dec_lt (n k b : Nat) (h : b ∈ dec n k) : b < 256 := by
  induction k generalizing n with
  | zero => simp [dec] at h
  | succ k ih =>
      simp only [dec, List.mem_cons] at h
      rcases h with rfl | h
      · exact Nat.mod_lt _ (by omega)
      · exact ih _ h

theorem dec_mod (n k : Nat) : dec n (k + 1) = (n % 256) :: dec (n / 256) k := rfl

/-- Decode after encode on bytes `< 256` is the identity (padded decodes
agree on the first `length` entries via `dec_append`). -/
theorem dec_enc : ∀ (bs : List Nat), (∀ b ∈ bs, b < 256) →
    dec (enc bs) bs.length = bs := by
  intro bs
  induction bs with
  | nil => intro _; rfl
  | cons b bs ih =>
      intro hb
      have hb0 : b < 256 := hb b (by simp)
      have hrest : ∀ x ∈ bs, x < 256 := fun x hx => hb x (List.mem_cons_of_mem _ hx)
      have e : enc (b :: bs) = b + 256 * enc bs := rfl
      have hlen : (b :: bs).length = bs.length + 1 := rfl
      rw [hlen, e]
      show dec (b + 256 * enc bs) (bs.length + 1) = b :: bs
      rw [dec_mod]
      have hmod : (b + 256 * enc bs) % 256 = b := by omega
      have hdiv : (b + 256 * enc bs) / 256 = enc bs := by omega
      rw [hmod, hdiv, ih hrest]

theorem enc_dec : ∀ (n k : Nat), n < 256 ^ k → enc (dec n k) = n := by
  intro n k
  induction k generalizing n with
  | zero =>
      intro h
      have : n = 0 := by omega
      subst this; rfl
  | succ k ih =>
      intro h
      rw [pow256_succ] at h
      have hdiv : n / 256 < 256 ^ k := by omega
      show enc ((n % 256) :: dec (n / 256) k) = n
      simp only [enc]
      rw [ih (n / 256) hdiv]
      omega

theorem enc_lt_pow : ∀ (bs : List Nat), (∀ b ∈ bs, b < 256) →
    enc bs < 256 ^ bs.length ∨ bs = [] := by
  intro bs
  induction bs with
  | nil => intro _; exact Or.inr rfl
  | cons b bs ih =>
      intro hb
      have hb0 : b < 256 := hb b (by simp)
      have hrest : ∀ x ∈ bs, x < 256 := fun x hx => hb x (List.mem_cons_of_mem _ hx)
      rcases ih hrest with h | rfl
      · left
        show b + 256 * enc bs < 256 ^ (bs.length + 1)
        rw [pow256_succ]
        omega
      · left
        simp [enc]
        omega

/-- Injectivity of `enc` on bounded byte lists of equal length. -/
theorem enc_injective {bs₁ bs₂ : List Nat}
    (h₁ : ∀ b ∈ bs₁, b < 256) (h₂ : ∀ b ∈ bs₂, b < 256)
    (hlen : bs₁.length = bs₂.length) (h : enc bs₁ = enc bs₂) : bs₁ = bs₂ := by
  have a := dec_enc bs₁ h₁
  have b := dec_enc bs₂ h₂
  rw [← a, ← b, h, hlen]

/-- Decoding a shifted code appends the decodings. -/
theorem dec_append : ∀ (n m k q : Nat), n < 256 ^ m →
    dec (n + 256 ^ m * q) (m + k) = dec n m ++ dec q k := by
  intro n m
  induction m generalizing n with
  | zero =>
      intro k q hn
      have : n = 0 := by simp at hn; omega
      subst this
      simp [dec]
  | succ m ih =>
      intro k q hn
      rw [pow256_succ] at hn
      have hdiv : n / 256 < 256 ^ m := by omega
      have hstep : n + 256 ^ (m + 1) * q = n + 256 * (256 ^ m * q) := by
        rw [pow256_succ]
        exact congrArg (fun x => n + x) (Nat.mul_assoc 256 (256 ^ m) q)
      have hmod : (n + 256 ^ (m + 1) * q) % 256 = n % 256 := by
        rw [hstep]; omega
      have hdiv' : (n + 256 ^ (m + 1) * q) / 256 = n / 256 + 256 ^ m * q := by
        rw [hstep]; omega
      show dec (n + 256 ^ (m + 1) * q) (m + 1 + k) = _
      rw [show m + 1 + k = (m + k) + 1 from by omega, dec_mod, hmod, hdiv',
        ih (n / 256) k q hdiv]
      simp [dec]

/-- Alias named as in plan/01. -/
theorem dec_add_mul (a b m k : Nat) (h : a < 256 ^ m) :
    dec (a + 256 ^ m * b) (m + k) = dec a m ++ dec b k :=
  dec_append a m k b h

namespace Text

theorem bytes_lt (t : Text) {b : Nat} (h : b ∈ t.bytes) : b < 256 :=
  dec_lt _ _ _ h

theorem bytes_length (t : Text) : t.bytes.length = t.len :=
  dec_length _ _

/-- `ofBytes` then `bytes` is the identity on bounded byte lists. -/
theorem ofBytes_bytes (bs : List Nat) (h : ∀ b ∈ bs, b < 256) :
    (ofBytes bs).bytes = bs :=
  dec_enc bs h

/-- Slice then read bytes = the corresponding byte slice. -/
theorem slice_bytes (t : Text) (i j : Nat) :
    (t.slice i j).bytes = (t.bytes.take j).drop i := by
  apply ofBytes_bytes
  intro b hb
  exact bytes_lt t (List.mem_of_mem_take (List.mem_of_mem_drop hb))

/-- Splice then read bytes = take ++ new ++ drop, for bounded new bytes. -/
theorem splice_bytes (t : Text) (start : Nat) (newb : List Nat)
    (hnew : ∀ b ∈ newb, b < 256) :
    (t.splice start newb).bytes =
      t.bytes.take start ++ newb ++ t.bytes.drop (start + newb.length) := by
  unfold splice spliceBytes
  apply ofBytes_bytes
  intro b hb
  rw [List.mem_append, List.mem_append] at hb
  rcases hb with (hb | hb) | hb
  · exact bytes_lt t (List.mem_of_mem_take hb)
  · exact hnew b hb
  · exact bytes_lt t (List.mem_of_mem_drop hb)

/-- Soundness: a true `has` gives a drop/take position. -/
theorem has_sound {bs pat : List Nat} (h : has bs pat = true) :
    ∃ i, (bs.drop i).take pat.length = pat := by
  unfold has at h
  obtain ⟨i, _, hi⟩ := List.any_eq_true.mp h
  exact ⟨i, by simpa using hi⟩

/-- Completeness: a drop/take position within bounds makes `has` true. -/
theorem has_complete {bs pat : List Nat} {i : Nat} (hi : i ≤ bs.length)
    (h : (bs.drop i).take pat.length = pat) : has bs pat = true := by
  unfold has
  apply List.any_eq_true.mpr
  exact ⟨i, List.mem_range.mpr (by omega), by simp [h]⟩

/-- `contains` soundness, both directions stated over bytes. -/
theorem contains_sound {t pat : Text} (h : t.contains pat = true) :
    ∃ i, (t.bytes.drop i).take pat.bytes.length = pat.bytes :=
  has_sound h

theorem contains_complete {t pat : Text} {i : Nat} (hi : i ≤ t.bytes.length)
    (h : (t.bytes.drop i).take pat.bytes.length = pat.bytes) :
    t.contains pat = true :=
  has_complete hi h

end Text

end SuriBatas.Kernel
