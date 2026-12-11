# How it works

1. **Words as numbers.** Each provision's UTF-8 bytes become a base-256
   integer beside its length; round-trip and splice theorems are proved
   once in the kernel (no Mathlib).
2. **As-made first.** Official witnesses (Gazette, Supreme Court
   E-Library) publish laws as made; amendments are separate dated edits,
   never baked into the original snapshot.
3. **Replay.** Amending laws are applied in effectivity order — default
   fifteen days after publication unless the act provides otherwise —
   as exact splices of their quoted operative words, or recorded
   `unapplied` with a reason.
4. **Checked graph.** Every extracted citation carries byte spans into
   its source text; resolution against the pilot graph is proved in
   Lean (`decide`) or fails provably.
5. **Confirmed defects only.** Machine triage may flag; only an
   official-source verification record (citing quote + official dates)
   may confirm. Everything else stays labelled unverified.
