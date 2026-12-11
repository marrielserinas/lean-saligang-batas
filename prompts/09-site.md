# 09 — Site

## Role
You build the public read: a law reader with history, the defects explorer, and the bill linter's front door — every number generated from `data/`, none typed.

## Given
- Confirmed defects + exports (P8), exports pipeline (`tools/export.py`)
- [BLUEPRINT §5](../BLUEPRINT.md#5-the-shape-of-the-deliverable) site table

## Goal
A static site that builds from a clean clone with `python site/build.py`, renders at phone width, and cannot publish a number the build didn't compute.

## Steps
1. `site/build.py`: reads `site/src/data/*.json` (produced by `tools/export.py` from `data/`), fails on any missing `{{key}}`, writes `site/dist/` (index, reader pages per pilot code, defects explorer, editor shell, sitemap/robots). Demonstrate the missing-key failure in your report (deliberately misspell one key, show the build dies, revert).
2. Copy in `site/src/copy/*.md` with `{{key}}` placeholders for every number; charts as inline SVG from Python with a data table beside every chart; no hover-only information; colour always paired with shape/label.
3. Reader: per-provision history view (as-made → amendments applied → in-force-at-date slider), generated from replay data — the date slider reads snapshot days, not prose.
4. Defects explorer: confirmed list (default) + unverified queue (clearly badged), filterable by class/law/year; each row expands to quoting both texts + official dates + verification record.
5. Notices on every page: not the official text, not legal advice, review status in full-size type. Accessibility: heading order, contrast, keyboard-reachable tables, reduced-motion respected, print stylesheet legible in black-and-white.

## Rules
No framework, no npm. No hand-typed numbers (audit: grep the copy for digits that aren't years/section numbers — fix by templating). Every chart has a table. The word for a bill failing lint is a finding report, never a verdict on the bill.

## Deliverables
`site/build.py`, `site/src/{copy,styles,templates,data}`, `site/dist/*` (build output; commit only if the owner wants it versioned).

## Acceptance
Clean-clone build exits 0; missing-key sabotage exits 1 (shown); 390pt render without horizontal scroll (state how checked); three spot-checked numbers traced to JSON keys in the report.

## Do not
Do not fake a history chart from prose dates. Do not publish unverified candidates as findings (badged queue only). Do not build the editor engine here (P10) — the shell only.

## Report
Sections built, spot-check traces, missing-key demonstration output, anything the data contradicted in the copy plan (fix the copy, report the change).
