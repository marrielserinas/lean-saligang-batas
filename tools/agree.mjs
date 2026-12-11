#!/usr/bin/env node
// agree.mjs — JS browser engine vs Lean (P10).
// Lean side: Lang/Bill.lean verdict()/charterTests() strings, proved by
// theorems in Lang/Bill.lean (toys) and Findings/Bills.lean (historical
// RA 8533 / RA 6715 / RA 7641). Spoilt-bill expectations come from
// data/spoilt/expected.jsonl (python mirror, P7). Any mismatch prints
// both sides and exits nonzero. Prerequisite: python tools/export.py
// (writes site/src/data/texts.json). Lean is presumed right.
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parseBill } from "../site/src/engine/parse.mjs";
import { lintBill, applyReplace, unitNumber } from "../site/src/engine/apply.mjs";
import { charterTests } from "../site/src/engine/tests.mjs";

// run from the repository root: node tools/agree.mjs
const R = (p) => readFileSync(join(process.cwd(), p), "utf8");

// minimal CSV parser (quoted fields, "" escapes)
function parseCsv(text) {
  const rows = []; let row = [], field = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else q = false; }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); field = ""; rows.push(row); row = []; }
    else if (c !== "\r") field += c;
  }
  if (field || row.length) { row.push(field); rows.push(row); }
  const head = rows[0];
  return rows.slice(1).filter(r => r.length === head.length)
    .map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

const corpus = JSON.parse(R("site/src/data/texts.json"));
const refs = parseCsv(R("data/references.csv"));
let failures = 0, checks = 0;
function expect(label, got, want) {
  checks++;
  if (got !== want) {
    failures++;
    console.log(`MISMATCH ${label}\n  JS:   ${got}\n  Lean: ${want}`);
  }
}

// --- Lean Lint theorems (Lang/Bill.lean toys) ---
const toyCorpus = { toy: { a: "hello world hello", b: "hello world", c: "hello" } };
expect("toy ambiguous", lintBill({ clauses: [{ kind: "replace", law: "toy", unit: "a", anchor: "hello", replacement: "X" }] }, toyCorpus, null)[0].verdict, "refused: anchor-ambiguous");
expect("toy splice", applyReplace("hello world", "wor", "wom"), "hello womld");
expect("toy absent", applyReplace("hello", "zz", "x"), null);

// --- Historical bills (Findings/Bills.lean theorems) ---
const replay = JSON.parse(R("data/replay.json"));
const LEAN_HISTORICAL = "ok: whole-provision replacement (anchor is the whole text)";
for (const key of ["ra-8533", "ra-6715", "ra-7641"]) {
  const ev = replay.events.find(e => e.status === "applied" && e.amending_law_key === key);
  const bill = { clauses: [{ kind: "replaceWhole", law: ev.target_law, unit: ev.target_unit, replacement: ev.operative_quote }] };
  const got = lintBill(bill, corpus, refs)[0].verdict;
  expect(`historical ${key}`, got, LEAN_HISTORICAL);
}

// --- Charter tests vs Generated Laws theorems (adjacentIncreasing/dupScan) ---
for (const law of Object.keys(corpus)) {
  // const1987 keys are document-order indices (Lean gen uses range());
  // section numbers repeat across articles, so unitNumber would collide.
  const keys = law === "const1987"
    ? Object.keys(corpus[law]).map((_, i) => i)
    : Object.keys(corpus[law]).map(u => unitNumber(law, u)).sort((a, b) => a - b);
  const [a, d] = charterTests(keys);
  expect(`charter ${law} adjacent`, a, "ok: numbering strictly increasing");
  // dupScan theorem exists in Lean only for laws with <=800 keys (tiered, recorded);
  // JS checks all laws; a JS dup here would still be reported as mismatch vs [] expectation.
  expect(`charter ${law} dups`, d, "ok: no duplicate keys");
}

// --- Spoilt bills (210) ---
const expected = new Map(
  R("data/spoilt/expected.jsonl").trim().split("\n").map(l => { const o = JSON.parse(l); return [o.id, o]; }));
const t0 = Date.now();
for (const file of readdirSync(join(process.cwd(), "data/spoilt/bills")).sort()) {
  const b = JSON.parse(R(`data/spoilt/bills/${file}`));
  let clause;
  if (b.kind === "repeal-strands-references") {
    // cited_key is unpadded (art-39); corpus units are padded (art-039)
    const num = unitNumber(b.law, b.repeal_unit.startsWith("rule-") ? b.repeal_unit : `x-${b.repeal_unit.split("-")[1]}`);
    const unit = Object.keys(corpus[b.law]).find(u => unitNumber(b.law, u) === num);
    clause = { kind: "repeal", law: b.law, unit };
  }
  else if (b.kind === "target-unit-missing") clause = { kind: "replace", law: b.law, unit: b.unit, anchor: b.anchor, replacement: b.replacement };
  else clause = { kind: "replace", law: b.law, unit: b.unit, anchor: b.anchor, replacement: b.replacement };
  const f = lintBill({ clauses: [clause] }, corpus, refs)[0];
  const exp = expected.get(b.id);
  let want, got;
  if (b.kind === "repeal-strands-references") {
    const n = Number((exp.expected.match(/strands-(\d+)-/) || [])[1] ?? -1);
    want = `flagged strands=${n}`;
    got = `flagged strands=${f.stranded}`;
  } else {
    want = exp.expected.replace("refused:", "refused: ");
    got = f.verdict;
  }
  expect(`spoilt ${b.id} (${b.kind})`, got, want);
}
const ms = Date.now() - t0;
console.log(`agree.mjs: ${checks} checks, ${failures} mismatches, spoilt lint ${ms} ms`);
process.exit(failures ? 1 : 0);
