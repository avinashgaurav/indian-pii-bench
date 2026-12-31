// The three tools that run in the browser. Each takes text and returns [start, end, label] spans.
import { detect } from "./vendor/indimask/index.js";
import { redactText } from "./vendor/taintwall-redact.js";
import { PATTERNS } from "./rules.js";

const RULES = PATTERNS.map(([label, p]) => [label, new RegExp(p, "gu")]);

export function simpleRules(text) {
  const out = [];
  for (const [label, rx] of RULES)
    for (const m of text.matchAll(rx)) {
      const s = m.index, e = s + m[0].length;
      if (!out.some(([a, b]) => s < b && a < e)) out.push([s, e, label]);
    }
  return out.sort((a, b) => a[0] - b[0]);
}

export const indimask = (text) => detect(text).map((d) => [d.start, d.end, d.type]);

// taintwall returns redacted text. Line it up with the original to find what each token replaced.
const TOKENS = {
  "[AADHAAR]": "[\\p{Nd}\\s\\-]+?", "[VID]": "[\\p{Nd}\\s\\-]+?", "[CARD]": "[\\p{Nd}\\s\\-]+?", "[ACCOUNT]": "\\p{Nd}+?",
  "[PAN]": "[A-Za-z0-9]+?", "[IFSC]": "[A-Za-z0-9]+?", "[UPI]": "\\S+?", "[SECRET]": "[^]+?", "[code hidden]": "[^]+?",
  "[PRIVATE KEY]": "[^]+?",
};
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\\/]/g, "\\$&");
const SPLIT = new RegExp("(" + Object.keys(TOKENS).map(esc).join("|") + ")", "u");

export function taintwall(text) {
  const parts = redactText(text).text.split(SPLIT);
  if (parts.length === 1) return [];
  const m = new RegExp("^" + parts.map((p, i) => (i % 2 ? `(${TOKENS[p]}|${esc(p)})` : `(${esc(p)})`)).join("") + "$", "u").exec(text);
  if (!m) throw new Error("could not line up the redacted text");
  const out = [];
  let at = 0;
  parts.forEach((p, i) => {
    const len = m[i + 1].length;
    if (i % 2 && m[i + 1] !== p) out.push([at, at + len, p.slice(1, -1)]); // someone may type "[PAN]" themselves
    at += len;
  });
  return out;
}

export const LIVE = [
  { id: "taintwall", name: "taintwall", run: taintwall },
  { id: "indimask", name: "indimask", run: indimask },
  { id: "regex-baseline", name: "Simple rules", run: simpleRules },
];
