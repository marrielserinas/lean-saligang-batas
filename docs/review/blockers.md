# Blockers and accepted risks (P11)

Each item is either a blocker for the named gate or an accepted risk
recorded with its evidence. Nothing here is silently dropped.

## Gates awaiting a human (all provisional, none passed)

- **G1** (`docs/review/G1.md`): 35-provision seeded sample generated;
  no human has compared replayed texts against official consolidations
  or ruled on mismatch classes. Replay (P5) has since attached
  computed texts for amended provisions, but the human rulings are
  still outstanding.
- **G3** (`docs/review/g3-sample.md`): 50 seeded records,
  `reviewed: false` everywhere; error rate **unknown**.
- **G4** (`docs/review/G4.md`): mutation score 695/697 with both
  survivors explained; human look at survivors + extractor false
  positives outstanding. Precision measured by the agent (0.98,
  data/defects/precision.json).
- **G5** (`docs/review/G5.md`): no lawyer has reviewed this project.

## Corpus and witness gaps (accepted risks, recorded)

- EO 292 pilot holdings are partial: lexifina pin holds sec-001..080
  only, and sec-071 is a 664,083-byte lump mixing books (tier3
  identity in Generated). Admin Code claims are scoped accordingly.
- Rules of Court fingerprinting covered E-Library /373 (1964) and
  /374 (1997 civil) only; later amendment bundles on shelf 11 were
  not fingerprinted (1113/1260 matched).
- Gazette HTML pages return 403 to urllib (browser 200): Labor,
  Family, RPC and EO 292 chapter evidence is browser-read only.
  Labor/Family Gazette PDF links are dead (404 in browser too,
  recorded in data/manifest.json).
- LGC Gazette PDF text layer is weak (217/536 whole-body containment);
  unmatched provisions are witness-disagreement candidates awaiting
  G1, not resolved findings.
- Civil Arts. 1691/2141 and the EO 209 numbering gaps (150/219,
  official) are recorded in data/defects/verification.jsonl.

## Build/environment risks

- Parallel `lake build` OOMs on this 15 GB machine (bad_alloc in
  Generated.Laws.*); tools/audit.sh therefore builds modules
  sequentially (~70 min cold). Recorded deviation from the usual
  one-command build.
- Clean-clone **site** build verified 2026-12-11 (exit 0). Clean-clone
  Lean build: 5 of 7 law modules built from clean state in the clone
  (Eo209, Pd442, Act3815, Eo292 exit 0; Ra7160 exit 0 on standalone
  retry 874s); Rules/Ra386 clone builds OOM-flake on this 15 GB
  machine (bad_alloc) while identical files pass in the main tree
  (full `bash tools/audit.sh` exit 0 there). Recorded as environment
  flake, not a tree defect; re-running `bash tools/audit.sh` in the
  clone on a quieter machine would close it formally.
- Git is local only (D1 undecided by owner): no remote, no deployed
  site. Nothing is claimed deployed.
- Lean is invoked via the WinGet package path (not on PATH);
  tools/audit.sh carries a documented fallback.

## Checklist (plan/02 §6)

- [x] Limits section true, full-size type, no-lawyer statement plain
- [x] Every shipped defect has queue trail candidate → triage →
      verification record (data/defects/candidates.jsonl now rewritten
      after verification; both confirmed rows show confirmed_defect)
- [x] Every site number traces to counts.json ← tools/export.py ← data/
- [x] Corrections workflow: template in .github/ISSUE_TEMPLATE/;
      first real correction logged in CHANGELOG.md (README status)
- [x] Deployment reproducible from a clean clone — site build only;
      full Lean clean-clone build recorded above as not re-run
