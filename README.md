# Suri Batas

**Philippine law, checked against itself — in Lean 4.**

*Suri* (to inspect/examine) + *Batas* (law). Written in Lean 4, with a companion Python corpus builder and a browser bill-linter, so that claims about the statute book — “this citation is dead”, “this amendment strands 40 references”, “this pay schedule punishes a raise” — are proved or computed, never merely asserted.

> **Status: blueprint.** This repository was created 2026-12-11 as a plan (no code yet, no git connected — see BLUEPRINT §11 D1). Start at [BLUEPRINT.md](BLUEPRINT.md). The previous project in this folder (a Constitution formalisation) was pushed to its GitHub remote before being replaced here; point a browser at that remote to recover it.

## What this is

India's leanvidhan replays 710 amendments to prove today's constitutional text. Mexico's lean-mexican-law compiles 824 statutes and proves their cross-references, shipping only confirmed defects. Lexifina encoded all US federal law and found 2,365 logic errors by class. **Suri Batas does the analogous thing for the Philippines**: encode the Codes (then all Republic Acts) as dated provision histories, replay every amending law as a proved edit, verify every cross-reference resolves — and publish only confirmed defects, each with both texts quoted and the official dates named.

The 1987 Constitution has never been amended, which is why the previous project looked different. Ordinary statutes amend constantly, by accretion, over 125 years and 19,000+ instruments. Their consolidated texts are mostly unofficial. Nobody can eyeball whether the statute book still refers to itself correctly. A kernel can.

## What it is not

Not legal advice. Not the official text of any law. Not a verdict on what a court would hold or which of two conflicting provisions prevails — *lex posterior* and *lex specialis* are for courts; this project flags candidates and proves the mechanical parts. Structural proofs certify the scan matches the data; readings are labelled readings.

## Read next

| | |
|---|---|
| [BLUEPRINT.md](BLUEPRINT.md) | The master document: thesis, architecture, phases, gates, status board |
| [docs/research/](docs/research/) | Statute-book anatomy, prior art, sources/witnesses, legal context |
| [docs/plan/](docs/plan/) | How it gets built: architecture; verification conveyor and defects |
| [prompts/MASTER.md](prompts/MASTER.md) | **One prompt that builds the whole thing**, P0–P12, gates and all |
| [prompts/](prompts/) | The thirteen phase prompts it drives |
| [AGENTS.md](AGENTS.md) | Standing rules for anyone — or any model — working here |
| [docs/reading-the-web.md](docs/reading-the-web.md) | Which tool reads which source — pages, PDFs, browsers — and what to record |

## Licence (intended)

Apache 2.0 for code, proofs, readings and site. Statute texts are works of the Philippine Government (RA 8293 §176.1; public domain). Lexifina's corpus layer is CC0 — re-fingerprint officially before proving against any text (BLUEPRINT §10.1).

Reference implementations: [leanvidhan](https://github.com/Kuberwastaken/leanvidhan) (Apache 2.0), [CoyStan/lean-mexican-law](https://github.com/CoyStan/lean-mexican-law), [lexifina](https://github.com/lexifina/philippines-law) (CC0). This project's method owes its shape to all three.
