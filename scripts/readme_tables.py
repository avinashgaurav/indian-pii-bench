"""Refresh the tables in README.md from results/results.json and results/pairs.json. Run it after bench.report and bench.pairs."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bench.report import speed_text  # noqa: E402

LINKS = {
    "chitragupta": "[Chitragupta](https://huggingface.co/LatentAILabs/chitragupta-pii-indic)",
    "openai-privacy-filter": "[OpenAI Privacy Filter](https://huggingface.co/openai/privacy-filter)",
    "gliner-nvidia-pii": "[NVIDIA GLiNER-PII](https://huggingface.co/nvidia/gliner-PII)",
    "indimask": "[indimask](https://www.npmjs.com/package/indimask) 1.0.0",
    "gliner2-privacy-filter-prompts": "[GLiNER2 Privacy Filter](https://huggingface.co/fastino/gliner2-privacy-filter-PII-multi), our label names",
    "gliner2-privacy-filter": "GLiNER2 Privacy Filter, its own label names",
    "regex-baseline": "Simple rules (reference, not a product)",
    "gliner-multi-pii": "GLiNER [`urchade/gliner_multi_pii-v1`](https://huggingface.co/urchade/gliner_multi_pii-v1)",
    "maskflow": "[maskflow](https://pypi.org/project/maskflow-sdk/) 0.9.2",
    "presidio": "[Presidio](https://github.com/data-privacy-stack/presidio) 2.2.366 (+ Indian recognizers, all scores)",
    "gliner-knowledgator-pii": "GLiNER [`knowledgator/gliner-pii-base-v1.0`](https://huggingface.co/knowledgator/gliner-pii-base-v1.0)",
    "taintwall": "[taintwall](https://github.com/avinashgaurav/taintwall) 0.3.1 `redactText`",
    "presidio@0.5": "Presidio, score >= 0.5",
}
SHORT = {**{k: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", v) for k, v in LINKS.items()}, "indimask": "indimask", "taintwall": "taintwall"}


def p(x):
    return f"{100 * x:.1f}%"


def main():
    res = json.loads((ROOT / "results" / "results.json").read_text())["results"]
    pairs = json.loads((ROOT / "results" / "pairs.json").read_text())
    order = sorted(res, key=lambda t: -res[t]["overall"]["hidden_recall"])
    main_t = ["| Tool | Hidden | Look-alikes wrongly flagged | Types covered | Right label | Messy text | Speed (100 messages) |",
              "|---|---|---|---|---|---|---|"]
    for t in order:
        o = res[t]["overall"]
        main_t.append(f"| {LINKS[t]} | {p(o['hidden_recall'])} | {p(o['decoy_flag_rate'])} | {len(o['supported_labels'])} of 14 | "
                      f"{p(o['right_label_rate'])} | {p(o['messy_hidden_recall'])} | {speed_text(res[t]['seconds_per_100'])} |")
    names = ["| Tool | Names hidden | Addresses fully hidden | Shop and place names wrongly flagged |", "|---|---|---|---|"]
    for t in sorted(res, key=lambda t: -res[t]["overall"]["names_hidden"]):
        o = res[t]["overall"]
        if o["names_hidden"] > 0 and "@" not in t:
            names.append(f"| {SHORT[t]} | {p(o['names_hidden'])} | {p(o['addresses_hidden'])} | {p(o['name_lookalike_flag_rate'])} |")
    pt = ["| Goal | Best pair | Hidden | Look-alikes wrongly flagged |", "|---|---|---|---|"]
    for goal in ("some false alarms (at most 20%)", "hide the most"):
        b = pairs["picks"][goal]["pair"]
        label = "Hide a lot, with at most 20% false alarms" if "20" in goal else "Hide as much as possible"
        pt.append(f"| {label} | {' + '.join(SHORT[x] for x in b['tools'])} | {p(b['hidden'])} | {p(b['flagged'])} |")
    s = (ROOT / "README.md").read_text(encoding="utf-8")
    for key, rows in {"scores": main_t, "names": names, "pairs": pt}.items():
        a, b = f"<!-- {key} -->\n", f"\n<!-- /{key} -->"
        i, j = s.index(a) + len(a), s.index(b)
        s = s[:i] + "\n".join(rows) + s[j:]
    (ROOT / "README.md").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main()
