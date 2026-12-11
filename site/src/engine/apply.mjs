// apply.mjs — anchor-find, splice, reference re-resolution (P10).
// Verdict strings match Lang/Bill.lean verdict() clause-for-clause:
//   replace:      exactly-once anchor required (else refused)
//   replaceWhole: whole-provision replacement
//   repeal:       flagged (citing provisions re-checked via refs)

export function positionsOf(text, anchor) {
  const pos = [];
  if (anchor.length === 0) return pos;
  let i = text.indexOf(anchor);
  while (i !== -1) { pos.push(i); i = text.indexOf(anchor, i + 1); }
  return pos;
}

export function applyReplace(text, anchor, replacement) {
  const pos = positionsOf(text, anchor);
  if (pos.length !== 1) return null;
  const i = pos[0];
  return text.slice(0, i) + replacement + text.slice(i + anchor.length);
}

const CITE_RE = /\b(?:Section|Sec\.?|Article|Art\.)\s*(\d+)\b/g;

// simplified cite scan used for dangling-in-replacement checks
export function citesIn(text, law) {
  const out = [];
  for (const m of text.matchAll(CITE_RE)) out.push({ law, num: m[1], matched: m[0] });
  return out;
}

export function unitNumber(law, unit) {
  if (law === "rules") {
    const m = unit.match(/^rule-(\d+)\/sec-(\d+)$/);
    if (m) return Number(m[1]) * 1000 + Number(m[2]);
    const m2 = unit.match(/^rule-(\d+)/);
    return m2 ? Number(m2[1]) * 1000 : 0;
  }
  const m = unit.match(/-(\d+)$/);
  return m ? Number(m[1]) : 0;
}

export function lintClause(clause, corpus, refs) {
  const { kind, law, unit } = clause;
  const units = corpus[law];
  if (!units || !(unit in units)) {
    return { clause, verdict: "refused: target-unit-missing", detail: `${law}/${unit} not in pilot corpus` };
  }
  const text = units[unit];
  if (kind === "replace") {
    const pos = positionsOf(text, clause.anchor);
    if (pos.length === 0) return { clause, verdict: "refused: anchor-not-found", detail: `${law}/${unit}: anchor occurs 0 times` };
    if (pos.length > 1) return { clause, verdict: "refused: anchor-ambiguous", detail: `${law}/${unit}: anchor occurs ${pos.length} times` };
    const after = applyReplace(text, clause.anchor, clause.replacement);
    return { clause, verdict: "ok: anchor occurs once", detail: `${law}/${unit}: spliced at char ${pos[0]}`, after };
  }
  if (kind === "replaceWhole") {
    return { clause, verdict: "ok: whole-provision replacement (anchor is the whole text)",
             detail: `${law}/${unit}: replaced wholesale`, after: clause.replacement };
  }
  // repeal
  let stranded = 0;
  if (refs) {
    const sameTarget = (r) => {
      if (r.target_law_id !== law) return false;
      if (law === "rules") return unitNumber("rules", r.cited_key) === unitNumber("rules", unit);
      const m = r.cited_key.match(/-(\d+)$/); const u = unit.match(/-(\d+)$/);
      return !!(m && u && Number(m[1]) === Number(u[1]));
    };
    stranded = refs.filter(r => r.resolution === "resolved" && sameTarget(r)).length;
  }
  return { clause, verdict: "flagged: repeal — citing provisions must be re-checked (see #test)",
           detail: `${law}/${unit}: repeal strands ${stranded} resolved reference(s)`, stranded };
}

export function lintBill(bill, corpus, refs) {
  return bill.clauses.map(c => lintClause(c, corpus, refs));
}
