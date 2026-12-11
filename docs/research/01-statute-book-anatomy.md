# 01 — The anatomy of the Philippine statute book

What the object of study actually is. Everything here was read in the browser on 2026-12-11 unless marked **verify**.

## 1. Scale and shape

The Philippines legislates in layered kinds, oldest first: Acts of the Philippine Commission/Legislature (1900–1935), Commonwealth Acts (1935–1946), Republic Acts (1946– ), Presidential Decrees (1972–1986), Batas Pambansa (1978–1986), Executive Orders (continuing). Lexifina's census (`data/laws.csv`, browser-counted): **19,191 instruments** — 11,423 RA, 3,132 Acts, 1,642 EO, 1,491 PD, 865 BP, 636 CA, plus the 1987 Constitution and the Rules of Court — from Act No. 1 (in force 12 September 1900) to RA 12322 (21 August 2026). Its README says 19,187 "other laws"; the CSV (+1 RA, +1 EO, plus the two non-statute entries) is the machine-readable truth — one of many small disagreements between human-written summaries and data that this project exists to catch mechanically.

## 2. As made vs in force — the central structural fact

Publishers print laws **as made**. The Gazette's Civil Code page (RA 386, 1949) carries no amendment annotations; its RPC page (Act 3815, 1930) likewise; its LGC page (RA 7160, 1991) is the original. The Labor Code page is an amalgam whose “As Amended By” header lists amendments only into the ~1990s. The Family Code page *is* annotated (“(As amended by Executive Order 227)”, “(As amended by … Republic Act No. 8533)”). Lexifina follows the same as-made policy, with exactly three hand-tracked exceptions where E-Library editorial notes state precisely what changed and when (Civil Code Art. 2 as amended 1987; Family Code Art. 39 as amended 1998; Rules of Court evidence rules 1989).

Consequence: **no official consolidated text of the big Codes is reliably available as a witness.** “In force today” must be computed by replay. Unofficial consolidations (LawPhil, commercial codes, agency websites) are comparison witnesses at best.

## 3. The pilot Codes

| Code | Instrument | Official text read | Amendment-annotation state |
|---|---|---|---|
| Civil Code | RA 386 (1949) | Gazette inline full text, CDAsia credit | None on page — original only |
| Revised Penal Code | Act 3815 (1930) | Gazette inline full text | None — original only |
| Labor Code | PD 442 (1974) | Gazette inline amalgam (DOLE credit) | “As Amended By” list stops ~1990s |
| Administrative Code | EO 292 (1987) | Gazette TOC + per-chapter sub-pages + PDF | TOC page only read |
| Local Government Code | RA 7160 (1991) | Gazette inline full text | None — original only |
| Family Code | EO 209 (1987) | Gazette inline full text | Annotated (EO 227, RA 8533 seen) |
| Rules of Court | 1964 / 1997 + amendments | SC E-Library shelf 11 (promulgating court) | Amended bundles listed (1989 Evidence, 2000 Criminal Procedure, 2019/2025 amendments) |

## 4. Effectivity — the date arithmetic is law, not metadata

- Default rule, codified twice: laws take effect **fifteen days after publication** in the Gazette or a newspaper of general circulation, “unless otherwise provided” — Civil Code Art. 2; Administrative Code Book I Ch. 5 §18 (both read in the browser).
- Overrides are common and must be read per act: fixed dates (RPC: 1 Jan 1932; LGC §536: 1 Jan 1992), delayed (Family Code Art. 257: one year), immediate (current RAs, e.g. RA 12326 §10).
- “Upon approval” means the approval day, but for post-29-Dec-1986 laws the publication requirement (*Tañada v. Tuvera*) makes the first publication day the operative anchor (lexifina's derivation rule, recorded from its tools).
- Lexifina encodes this as commit-at-noon-on-effectivity-day + `In-force:` trailer, with `Enacted:`/`Published:`/`In-force-basis:` beside it. Pre-1970 effectivity days cannot be git commit dates (git epoch) and are carried in the trailer only — any tooling here must read the trailer, never `git log` dates, for old laws.

## 5. How amendments actually arrive

Amending laws are their own instruments amending named sections, often one section of a code enacted generations earlier (Family Code Art. 39 amended by RA 8533 in 1998 is the type specimen: one sentence deleted). Repeals may be total (a law repealed wholesale — the record keeps it as made, unmarked) or by implication (*DN* clauses: “all laws inconsistent herewith are repealed” — **verify** per code). Renumbering happens (US analogue: a 2014 title move stranded 286 cites). Every one of these events is an edge-deletion or edge-retargeting in the citation graph.

## 6. What this project does with the anatomy

Inventory first (P2): pilot-code provision lists from official texts, amendment events traced law-by-law with effectivity basis. Replay second (P5): apply events in order, compare against any official consolidation that exists, publish deltas as findings. Citations third (P6): extract with spans, resolve against the replayed graph *at the citing provision's date* — a citation valid in 1980 may dangle in 2026, and both facts matter.

## 7. P2 observed counts (2026-12-11, computed by tools/parse.py)

Pilot corpus in `data/laws/` (lexifina pin finding aid, re-fingerprinted in `data/fingerprint.json`): **5,107 provisions** — ra386 2,268 (max Art. 2270; Arts. 1691, 2141 absent in pin and present in Gazette PDF witness numbering — recorded finding), pd442 341, act3815 367, ra7160 536, eo292 80 (partial: pin holds sec-001..080 only), eo209 255 (Arts. 150, 219 absent), rules 1,260. Witness containment (whole-body, normalized): ra386 1977/2268, ra7160 217/536, rules 1113/1260 (vs E-Library /373+/374), act3815 121/367, pd442 25/341 (Gazette page is a 1990s amalgam vs 1974 as-made pin), eo209 202/255 present. Amendment inventory: 415 events (title-scan candidates, precision unknown; 0 applied-in-source annotations in pin texts). Effectivity computed from own clause: act3815 1932-01-01, ra7160 1992-01-01; other pilot laws recorded as relative-clause gaps with lexifina in-force days labelled finding-aid (`data/effectivity.json`).
