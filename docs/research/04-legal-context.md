# 04 — Legal context and limits of the method

## 1. Effectivity is a legal computation, not a date field

Default: effectivity fifteen days after publication in the Gazette or a newspaper of general circulation, “unless otherwise provided” (Civil Code Art. 2; Administrative Code Book I Ch. 5 §18 — both verified in the browser). Overrides include fixed calendar dates, delayed effectivity (Family Code: one year), and immediate effectivity (common in current RAs). For laws after 29 December 1986, the publication requirement of *Tañada v. Tuvera* makes the first publication the operative anchor for “upon approval” clauses (lexifina's derivation rule). Every effectivity claim in this project records its basis: clause text + publication record, or an explicit gap. A guessed date is a fabricated finding.

## 2. Amendment, repeal, and the limits of “in force”

- **Express amendment** (named sections changed) is mechanically replayable.
- **Repeal** may be express (rarely total), by implication (“inconsistent laws are repealed”), or by desuetude arguments courts rarely accept. Implied repeal is a lawyer's conclusion — the project records the clause and the candidate edges, never the conclusion.
- **Consolidations are unofficial.** Codification commissions and agency websites publish amended texts without legal authority; where a consolidation exists, replay-vs-consolidation deltas are findings (P5), and the replay — built from as-made official texts — is the project's position, labelled as such.
- **Transitory clauses** routinely carry their own mini-timelines (vacatio, phased effectivity, sunset). Lexifina stores *transitorios* as units; so do we (CoyStan schema). A transitory provision's expiry is computed, not assumed.

## 3. When two provisions conflict

Philippine doctrine resolves apparent conflicts by interpretation: *lex posterior derogat priori* (later law prevails over earlier on the same matter), *lex specialis* (specific prevails over general), harmonization presumptions, and constitutional supremacy. A checker that flags “Provision A says shall, Provision B says shall not” has found a *candidate*; whether B actually conflicts with A depends on scope, subject-matter identity, and those canons. Hence the project's rule (BLUEPRINT §10.1.6): ship candidates as candidates with both texts quoted; ship as *confirmed defects* only structural failures (dangling refs, duplicate numbers, impossible figures, empty ranges) that need no canon to see.

## 4. The encoding-fidelity gap (the main honest limit)

Neither CoyStan's audit nor ours can prove an encoding *is* the law. Level-1 generated modules prove the scan matches the data files; Level-2 modules prove consequences of a hand encoding. The link encoding→statute is carried by quoted words, provenance, and double-reading — documentary discipline, not theorem. IRRs, circulated rules and jurisprudence can soften literal readings in practice; where a plausible override exists, formalize both readings (CoyStan's rule) and say so.

## 5. Publication ethics

Findings name laws, not villains: a dead citation is usually a drafting accident decades old, often introduced by a *technical-corrections* law that itself introduced new errors (lexifina US: 44 such laws introduced 170 errors). The site states texts and stops (AGENTS §6). Corrections are a first-class workflow (public corrections log, per-defect `verified_by`, issue template in P11) — a project that exists to catch other people's silent errors must be loudly correctable about its own.
