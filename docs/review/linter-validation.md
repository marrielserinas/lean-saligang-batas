# Bill-linter validation — three historical amending laws (2026-12-11)

Bills are encoded in `LeanSaligangBatas/Findings/Bills.lean` as
whole-provision replacement clauses over the Generated as-made texts,
replaying the P5-applied amendments. `lintBill` theorems are proved by
kernel `decide`; `#lint` logs the same findings at elaboration time
(build output lines: three `ok: whole-provision replacement` infos,
plus `#test` on Eo209 keys: strictly increasing, no duplicates).

| Law | Target | Effectivity (computed) | References into target | Cites inside new text | Linter verdict |
|---|---|---|---|---|---|
| RA 8533 (1998) | eo209/art-039 | 1998-03-15 (15-day clause + 1998-02-28 publication) | 1 self-heading row (eo209/art-039 "Art. 39") — key unchanged by whole-replace, not stranded | Art. 39 (self) only | accept (correct) |
| RA 6715 (1989) | pd442/art-110 | 1989-03-21 | none | ART. 110 (self) only | accept (correct) |
| RA 7641 (1992) | pd442/art-287 | 1992-12-29 | none | Art. 287 (self), Article 288 (exists in PD 442 — resolves) | accept (correct) |

Scorecard, honestly framed: **0 stranded references existed to flag**
in these three laws (whole-provision replacements do not renumber or
repeal keys), so hits = 0/0 on the flag-stranded task; **misses = 0**
(no broken bill was accepted — the one inside-cite, Article 288,
resolves). The refusal path is validated separately: 210/210 spoilt
bills refused in P7 (anchor-not-found / ambiguous / missing-unit /
repeal-strands-references), and toy theorems in Lang/Bill.lean prove
`applyReplace` refuses zero/two anchors. The linter's stranded-ref
flagging for repeal bills is exercised by the spoilt corpus kind D
(50 bills), not by these three historical laws.
