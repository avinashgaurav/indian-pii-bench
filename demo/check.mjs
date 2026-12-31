// node demo/check.mjs : the browser tools must give the same spans as the saved benchmark results, on every message.
import { readFileSync } from "node:fs";
import { LIVE } from "./tools.js";
const read = (p) => readFileSync(new URL(p, import.meta.url), "utf8").trim().split("\n").map((l) => JSON.parse(l));
const cases = read("../data/cases.jsonl");
const cp = (t, i) => [...t.slice(0, i)].length;
let bad = 0;
for (const { id, run } of LIVE) {
  const want = new Map(read(`../results/predictions/${id}.jsonl`).map((r) => [r.id, r.spans]));
  let n = 0;
  for (const c of cases) {
    const key = (s) => s.map((x) => x.slice(0, 2).join("-")).sort().join();
    const got = key(run(c.text).map(([s, e]) => [cp(c.text, s), cp(c.text, e)]));
    if (got !== key(want.get(c.id).map((s) => [s.start, s.end]))) { n++; if (n < 4) console.log(id, c.id, JSON.stringify(c.text), got); }
  }
  console.log(`${id}: ${cases.length - n} of ${cases.length} the same`);
  bad += n;
}
process.exit(bad ? 1 : 0);
