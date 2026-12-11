# Red-team pass (P11, agent, 2026-12-11)

Hostile-lawyer pass: searched site copy and Findings modules for
verdict words (`prevails`, `unconstitutional`, `invalid`, `court
would/will`, `illegal`), motive/character words, and superlatives.

Result: one hit — `site/src/copy/limits.md` lines 14–15, inside the
negating disclaimer ("it does not say what a court would hold or
which provision prevails"). No winner is declared anywhere; no
politician is characterised; no motive is attributed. The two
confirmed defects are stated as textual facts (absence of a numbered
provision / fraccion) with both texts quoted.

Hostile-opponent pass: looked for rankings ("worst law"), partisan
framing, and practice claims ("workers lose ₱X"). The Cliffs module
states arithmetic about the encoded literal reading of LGC §143(a)
and carries an explicit dual-reading note (municipal ordinances may
set lower rates; top bracket is a cap). No practice effect is claimed
for any person.

Fixes applied from this pass: none required in shipped copy. One
recorded wording risk remains: `docs/review/G4.md` and site counts
call the mutation score and precision figures by their verification
words (checked by mutation / read) rather than "proved" — intentional
and kept.
