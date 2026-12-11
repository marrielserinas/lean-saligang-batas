// explain.mjs — findings -> human messages naming law, unit, verdict (P10).

export function explainFindings(findings) {
  return findings.map((f, i) => {
    const c = f.clause;
    const head = `${i + 1}. ${c.law}/${c.unit} [${c.kind}] — ${f.verdict}`;
    return f.detail ? `${head}\n   ${f.detail}` : head;
  });
}
