# 03 — Sources and witnesses

Every source the project needs, what it is good for, and how it is fingerprinted. Read in the browser, 2026-12-11. Phase 1 turns this document into `data/manifest.json`; after Phase 1 this document must not name a source that is not in the manifest.

---

## 1. The witnesses of a law's text

A Philippine statute has up to four relevant publications, and they are not interchangeable:

| # | Witness | Address | What it is | Known limits |
|---|---|---|---|---|
| W1 | **Official Gazette** | `officialgazette.gov.ph/section/laws/` (RA index `/section/laws/republic-acts/`, 4,219 posts by sidebar count; category counts seen: Laws and Issuances 37,056) | The official journal (Commonwealth Act No. 638 masthead). Current RAs: metadata page + PDF resource (`/YYYY/MM/DD/republic-act-no-XXXXX/`), **not** inline text. Older Codes inline | By-type reverse-chron feed — no by-number index; retrieval by search or date-slug. PDF-only for recent RAs |
| W2 | **Supreme Court E-Library** | `elibrary.judiciary.gov.ph/republic_acts` (12,468 entries: ACT NO. / DATE / TITLE, inline full text) + bookshelf by kind (`/thebookshelf/2` RAs, `/11` Rules of Court, `/26` PDs, `/5` EOs, …) | The Court's library republication; lexifina's primary source. Rules of Court shelf is the promulgating court's own text | Secondary republication; its cited publication dates drive effectivity derivation. Includes IRRs interleaved |
| W3 | **lexifina/philippines-law** | GitHub (CC0 layer); pinned commit recorded in Phase 1 | As-made texts, one file per provision, effectivity trailers, 19,191-row census | **Finding aid, not a witness.** Amendments not applied (3 exceptions); headings/signatures/footnotes omitted; pre-1970 dates only in trailers |
| W4 | **LawPhil** | `lawphil.net/statutes/` | Private database | Returned **403 Forbidden** in the browser research session (both hosts) — organisation/counts **unverified**; re-check before any reliance. Recorded as unofficial regardless |

Code pages read on W1 (status 200): Civil Code RA 386 (inline, CDAsia credit, unannotated), RPC Act 3815 (inline, unannotated), Labor Code PD 442 (inline amalgam, DOLE credit, amendment list into ~1990s), Administrative Code EO 292 (TOC + chapter sub-pages + PDF, SC Library credit), LGC RA 7160 (inline, unannotated), Family Code EO 209 (inline, annotated amendments seen). Rules of Court on W2 shelf 11: 1964 Rules (`showdocs/11/373`), 1997 Rules as amended (`/374`), later amendment bundles.

**Checked, and what it settles.** W1 and W2 are the official witnesses; they publish *as made*. Neither marks most amendments or repeals inline. A law's current text is therefore a computation (P5 replay), and any unofficial consolidated copy is a comparison witness at best — useful for finding mismatches (P5 findings), never as transcription truth.

### 1.1 What Phase 1 does with them

1. Pin lexifina commit; record path-layout version (`data/paths.json` layout since 2026-11-10) and `laws.csv` hash.
2. Fetch pilot-code official texts from W1/W2, store bodies under `data/raw/<sha256>`, manifest entries per source rules (AGENTS §4/§13).
3. Record effectivity basis per pilot law (clause text + publication record) — from the act itself, never from a summary.

### 1.2 The verification protocol (defects)

Adapted from CoyStan, hardened:

```json
{
  "ref_key": "pd442|art-001|span|0|ra1234|sec-5",
  "fault_kind": "unresolved",
  "citing_quote": "…exact words in the citing provision…",
  "target_finding": "Section 5 of RA 1234 was repealed by RA 9999 (Gazette, 2010-..)",
  "official_dates": "Gazette RA 9999 signed …; effectivity …",
  "basis": "proved | mechanical | reading",
  "verified_by": "name-or-model + date",
  "status": "unverified | confirmed_defect | corpus_gap | extractor_error"
}
```

A row ships as a finding only with `status: confirmed_defect`, a `citing_quote` that occurs verbatim in the pinned official text, and `official_dates` naming the gazette entries. AI triage verdicts (`parser_error`, `cites_other_law`, `possible_drafting_error`, `unclear`) are queue management, never confirmation.

## 2. Amendment and repeal sources

Amendments arrive as their own instruments (Gazette RA/EO/PD posts; E-Library shelves by kind). Lexifina records each amending law as its own folder with original wording; its three hand-tracked exceptions (Civil Art. 2/1987, Family Art. 39/1998, Rules evidence 1989) mark where E-Library editorial notes state the change exactly. P5 builds the general mechanism: parse each amending instrument's operative clauses into edits on target provisions, in effectivity order, with the amending law's own words quoted per edit. Repeals by implication (“all inconsistent laws are repealed”) are recorded as candidate edges, never as facts (see research/04).

## 3. Jurisprudence and IRRs — deliberately out of pilot scope

Supreme Court decisions live in lexifina's private caselaw repo (25,608 decisions listed `unverified` on global-law's stale PH page); IRRs are excluded from lexifina entirely and interleaved in E-Library shelves. The pilot (P2–P8) covers statutes and the Rules of Court only. IRR/jurisprudence layers are P12-extension material, each needing its own source decision — an IRR can soften a literal reading (CoyStan's Level-2 caveat), so findings must not claim practice-effects.

## 4. What Phase 1 must record, for every source

```json
{
  "id": "w1-gazette-ra7160",
  "role": "witness",
  "url": "https://www.officialgazette.gov.ph/1991/10/10/republic-act-no-7160/",
  "retrieved": "2026-12-XX",
  "http_status": 200,
  "content_type": "text/html",
  "bytes": 0,
  "sha256": "…",
  "raw_path": "data/raw/<sha256>",
  "tool": "browser",
  "notes": "Inline full text as made (1991), no amendment annotations; CDAsia-era Gazette page."
}
```

A source not in this shape cannot be cited, and no phase may cite it.
