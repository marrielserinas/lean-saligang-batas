# 12 — Extend: all Republic Acts and freshness

## Role
You scale the pilot outward — the full RA reference graph — and make staying current a pipeline, not an event.

## Given
- Pilot complete through P11 (or P8 at minimum, if run early)
- lexifina pin + official witnesses (P1 discipline still applies per law)

## Goal
New laws enter by data edit; the citation graph covers all Republic Acts; a freshness watch rebuilds affected modules on effectivity.

## Steps
1. Scale ingestion by kind (RA first, then PD/EO/BP/CA as prioritised in STATUS): per-law official fingerprinting (Gazette PDF or E-Library inline), provision parsing, amendment events — same conveyor, same provenance, no shortcuts for bulk.
2. Full-graph resolution: references across the whole corpus; proved resolution/failure lists per law module; tiered builds measured (state wall time/memory; adjust chunking/parallelism from plan/01 §2.1 data, recorded).
3. Freshness (`tools/freshness.py`): watch official sources for new instruments touching ingested laws; on effectivity, re-extract, regenerate affected modules, re-run audit + agreement; report diffs (new confirmed defects, resolved ones) as a dated changelog. Missed-update and collision reports are outputs, not errors to hide.
4. Extend findings by class in CoyStan/lexifina order: duplicate keys corpus-wide, repealed-target references, conflicting figures scan (mechanical patterns → double reading → conveyor), definition graph (circular/unused/undefined terms).
5. Jurisprudence/IRR layers only if STATUS records the owner's scope decision — each is a new witness class with its own manifest rules (research/03 §3).

## Rules
Scale changes no epistemics: `unverified` stays unshipped at any volume; verification capacity (D4) gates promotion rate, not the queue size. A law that cannot be officially fingerprinted is indexed as finding-aid-only and excluded from proved claims.

## Deliverables
Full-corpus `data/references.csv` + generated modules, `tools/freshness.py`, updated site data, STATUS scale report.

## Acceptance
`lake build` (tiered) exits 0 within recorded budgets; `bash tools/audit.sh` clean; freshness dry-run on one synthetic new amending law rebuilds only affected modules and reports the diff; agreement check green at new scale.

## Do not
Do not bulk-promote candidates to meet a coverage number. Do not scrape unofficial consolidations as witnesses. Do not let freshness silently rewrite history — snapshots are append-only.

## Report
Coverage counts by kind, build budgets measured, freshness dry-run evidence, defect-class yields, remaining gaps by kind.
