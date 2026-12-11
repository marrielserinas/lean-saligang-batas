// parse.mjs — bill JSON -> validated clauses (P10).
// Clause forms mirror Lang/Bill.lean: replace / replaceWhole / repeal.

export function parseBill(jsonText) {
  let doc;
  try { doc = JSON.parse(jsonText); }
  catch (e) { throw new Error(`bill JSON does not parse: ${e.message}`); }
  if (!doc || !Array.isArray(doc.clauses)) {
    throw new Error("bill must be an object with a clauses array");
  }
  const clauses = doc.clauses.map((c, i) => {
    const at = `clause ${i + 1}`;
    if (!c || typeof c !== "object") throw new Error(`${at}: not an object`);
    if (!["replace", "replaceWhole", "repeal"].includes(c.kind)) {
      throw new Error(`${at}: kind must be replace/replaceWhole/repeal`);
    }
    if (typeof c.law !== "string" || typeof c.unit !== "string") {
      throw new Error(`${at}: law and unit (strings) are required`);
    }
    if (c.kind === "replace" && (typeof c.anchor !== "string" || typeof c.replacement !== "string")) {
      throw new Error(`${at}: replace needs anchor and replacement strings`);
    }
    if (c.kind === "replaceWhole" && typeof c.replacement !== "string") {
      throw new Error(`${at}: replaceWhole needs a replacement string`);
    }
    return c;
  });
  return { clauses };
}
