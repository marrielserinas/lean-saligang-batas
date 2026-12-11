// editor.mjs — lint.html wiring (P10). Runs entirely client-side:
// fetches the corpus snapshot once, no network after load.
import { parseBill } from "./parse.mjs";
import { lintBill } from "./apply.mjs";
import { explainFindings } from "./explain.mjs";

const out = document.getElementById("out");
const box = document.getElementById("bill");
const btn = document.getElementById("run");
let corpus = null;

async function load() {
  const res = await fetch("data/texts.json");
  corpus = await res.json();
  out.textContent = "corpus loaded; ready";
}
load().catch(e => { out.textContent = `failed to load corpus: ${e.message}`; });

btn.addEventListener("click", () => {
  if (!corpus) { out.textContent = "corpus not loaded yet"; return; }
  const t0 = performance.now();
  try {
    const bill = parseBill(box.value);
    const findings = lintBill(bill, corpus, null);
    const ms = Math.round(performance.now() - t0);
    out.textContent = explainFindings(findings).join("\n") + `\n(linted in ${ms} ms)`;
  } catch (e) {
    out.textContent = `error: ${e.message}`;
  }
});
