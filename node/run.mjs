// Reads JSON lines {"text": ...} on stdin, writes one JSON line per input on stdout.
//   node run.mjs indimask   -> {"spans": [{type, start, end, score}]}  (UTF-16 offsets, as indimask returns them)
//   node run.mjs taintwall  -> {"redacted": "..."}                      (spans are recovered in Python)
import { createInterface } from "node:readline";

const tool = process.argv[2];
let fn;
if (tool === "indimask") {
  const { detect } = await import("indimask");
  fn = (text) => ({ spans: detect(text).map((d) => ({ type: d.type, start: d.start, end: d.end, score: d.score })) });
} else if (tool === "taintwall") {
  const { redactText } = await import("./vendor/taintwall/redact.js");
  fn = (text) => ({ redacted: redactText(text).text });
} else {
  console.error(`unknown tool: ${tool}`);
  process.exit(2);
}

const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line.trim()) continue;
  const { text } = JSON.parse(line);
  process.stdout.write(JSON.stringify(fn(text)) + "\n");
}
