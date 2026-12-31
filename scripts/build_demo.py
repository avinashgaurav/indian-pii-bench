"""Build the files the browser demo needs, into demo/. Run it again after new results.

    python scripts/build_demo.py

Writes demo/data.json (a sample of messages with every tool's saved result), demo/rules.js (the regex baseline's
patterns) and demo/vendor/ (unchanged copies of indimask and taintwall's redactor). Tests compare the browser
versions with the saved predictions.
"""
from __future__ import annotations

import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bench.adapters.regex_baseline import PATTERNS  # noqa: E402
from bench.run import load_cases  # noqa: E402
from bench.scoring import OPTIONAL_DECOYS  # noqa: E402

DEMO = ROOT / "demo"
PER_CATEGORY = 30
NAMES = {
    "chitragupta": "Chitragupta", "openai-privacy-filter": "OpenAI Privacy Filter", "gliner-nvidia-pii": "NVIDIA GLiNER-PII",
    "gliner2-privacy-filter-prompts": "GLiNER2, our label names", "gliner2-privacy-filter": "GLiNER2, built-in labels",
    "indimask": "indimask", "gliner-multi-pii": "GLiNER (urchade)", "gliner-knowledgator-pii": "GLiNER (knowledgator)",
    "maskflow": "maskflow", "presidio": "Presidio", "taintwall": "taintwall", "regex-baseline": "Simple rules",
}


def js_pattern(p: str) -> str:
    """Python's \\b, \\w and \\d know every script. JavaScript's do not, so spell them out."""
    w = r"[\p{L}\p{N}_]"
    p = p.replace(r"(?![.\w])", r"(?![.\p{L}\p{N}_])").replace(r"\d", r"\p{Nd}")
    return p.replace(r"\b", f"(?:(?<={w})(?!{w})|(?<!{w})(?={w}))")


def utf16(text: str, i: int) -> int:
    return len(text[:i].encode("utf-16-le")) // 2


def main():
    cases = load_cases()
    res = json.loads((ROOT / "results" / "results.json").read_text())["results"]
    tools = sorted(NAMES, key=lambda t: -res[t]["overall"]["hidden_recall"])
    preds = {t: {r["id"]: r["spans"] for r in map(json.loads, open(ROOT / "results" / "predictions" / f"{t}.jsonl", encoding="utf-8"))}
             for t in tools}
    rng, by = random.Random(7), {}
    for c in cases:
        by.setdefault(c["category"], []).append(c)
    pick = {c["id"] for cs in by.values() for c in rng.sample(cs, PER_CATEGORY)}
    rows = []
    for c in cases:
        if c["id"] in pick:
            t = c["text"]
            pos = lambda s: [utf16(t, s["start"]), utf16(t, s["end"])]
            rows.append({"id": c["id"], "cat": c["category"], "lang": c["lang"], "text": t,
                         "gold": [[*pos(s), s["label"]] for s in c["spans"]], "decoys": [[*pos(d), int(d["kind"] == "GSTIN_BAD")] for d in c["decoys"] if d["kind"] not in OPTIONAL_DECOYS],
                         "preds": [[[*pos(s), s["label"] or ""] for s in preds[n][c["id"]]] for n in tools]})
    data = {"total": len(cases), "tools": [{"id": t, "name": NAMES[t], "hidden": res[t]["overall"]["hidden_recall"]} for t in tools],
            "cases": rows}
    (DEMO / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DEMO / "rules.js").write_text("// Made by scripts/build_demo.py from bench/adapters/regex_baseline.py. Do not edit.\n"
                                   f"export const PATTERNS = {json.dumps([[l, js_pattern(p)] for l, p in PATTERNS], indent=1)};\n")
    src, dst = ROOT / "node" / "node_modules" / "indimask", DEMO / "vendor" / "indimask"
    dst.mkdir(parents=True, exist_ok=True)
    for f in [*(src / "dist").glob("*.js"), src / "LICENSE"]:
        shutil.copyfile(f, dst / f.name)
    shutil.copyfile(ROOT / "node" / "vendor" / "taintwall" / "redact.js", DEMO / "vendor" / "taintwall-redact.js")
    print(f"wrote {len(rows)} messages, {(DEMO / 'data.json').stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
