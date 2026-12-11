# AGENTS.md — the standing rules

Rules for anyone working in this repository, human or model. They outrank the phase prompt you were given, except where a phase prompt is stricter.

## 1. The one fact

**Philippine statutes amend constantly; official sources publish them as made.** There is no single official consolidated text to transcribe. “In force today” is a computation (as-made text + amending laws in effectivity order), and every claim of that form must show its computation. If a source suggests a consolidated text is official, verify it — most are not.

## 2. Work in one phase at a time

You are running one prompt from `prompts/`. Do not do another phase's work because it would be convenient. If your phase needs an input that does not exist, stop and say so, with the path you expected.

## 3. Never invent

- No quotation that is not in a file under `data/`.
- No statute, date, effectivity day or number you did not read or compute. Effectivity is derived from the act's own clause plus its cited publication — never assumed.
- No “probably”, “approximately” or “around” in a generated artefact. If it is not exact, it is not in.
- No plausible-looking placeholder that could survive into the published work. Use `TODO(unverified)` and make the build fail on it.

## 4. Provenance on every byte

Every text file under `data/` traces to a `data/manifest.json` entry: url, retrieval date, http status, byte length, sha256, tool that read it. A text with no manifest entry does not exist. Upstream corpora (e.g. lexifina) are finding aids: pin the exact commit, and re-fingerprint against an official witness before anything is proved against a text.

## 5. The text is not ours to improve

Transcribe what is published, including misprints, with a note. As-made texts stay as made; amendments are applied as separate, dated edits — never by rewriting the original snapshot. Where witnesses disagree, record the disagreement and the ruling; never split the difference or silently prefer the convenient copy.

## 6. Report, do not adjudicate

The project proves structure (references resolve or provably don't, replay matches or measurably doesn't, figures conflict arithmetically) and flags candidate conflicts with both texts quoted. It does not say what a court would hold, which provision prevails under *lex posterior*/*lex specialis*, or whether a bill is wise. Where a candidate conflict needs interpretation, label it `reading`/`mechanical` and stop.

## 7. Every number is computed

If a figure appears on the site, in the README or in a report, it comes from Lean or from a named script that can be re-run, with a verification word beside it: **proved**, **computed**, **checked by mutation**, **read**, or **unverified** (unverified does not ship).

## 8. Keep the build honest

- `lake build` must pass. `tools/audit.sh` must report no `sorry`, no `native_decide`, no custom axioms — recursively over *all* modules (generated included), with `#print axioms` over every exported headline theorem, not a sample.
- Regenerating from `data/` must reproduce the committed Lean byte for byte.
- The conveyor: machine/AI triage may *flag* candidates; only an official-source verification record (citing quote + target finding + official dates) may confirm a defect. `unverified` stays `unverified`.
- Do not add a dependency — Lean, Python or JavaScript — without saying so plainly and giving the reason.

## 9. Small chunks, verified

Write large files in pieces, verifying each. After every few files, run the check that covers them: `lake build`, `tools/*.py --check`, a link check. Do not hand over a phase that has never been run.

## 10. Say what you did not verify

Your report lists, separately: what passed its check, what did not, and what needs a human decision. “Should work” is not a verification.

## 11. Commits (when git is connected, D1)

One phase, one or a few commits. Subject in the imperative, fifty characters or so. Body: what changed, which check proves it, anything a reviewer should look at first. No signatures, no attribution lines.

## 12. When rules collide

If two rules here conflict, or a rule conflicts with the phase prompt, stop and ask. A wrong decision made quietly costs more than a delay.

## 13. Read with the right tool

Read [docs/reading-the-web.md](docs/reading-the-web.md) before fetching a source. `webfetch` reads pages, not PDFs. Use a browser for anything with pages, layout, images or JavaScript, and for every source whose printed page numbers or effectivity data this project cites. Record which tool read each source in the manifest. Never quote from a search snippet or a single OCR reading: image-only pages need two independent readings.
