"""Score every saved prediction file and write results/results.json and results/LEADERBOARD.md.

    python -m bench.report
"""
from __future__ import annotations

import json
from pathlib import Path

from .labels import LABELS
from .run import load_cases
from .scoring import score

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "results" / "predictions"
# Extra rows computed from the same predictions with a score cut-off.
VARIANTS = {"presidio@0.5": ("presidio", 0.5)}
NEG_CATS = {"checksum_fail_negative", "near_miss_negative"}
ORDER = ["regex-baseline"]


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def main():
    cases = load_cases()
    meta_path = ROOT / "results" / "run_meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    runs = {}
    for f in sorted(PRED.glob("*.jsonl")):
        runs[f.stem] = ({json.loads(l)["id"]: json.loads(l)["spans"] for l in open(f, encoding="utf-8")}, None)
    for v, (base, thr) in VARIANTS.items():
        if base in runs:
            runs[v] = (runs[base][0], thr)
    results = {}
    for name, (preds, thr) in runs.items():
        results[name] = score(cases, preds, min_score=thr)
        m = {**meta.get(name.split("@")[0], {}), "min_score": thr}
        results[name]["meta"] = m
        sup = m.get("supported") or LABELS
        pl = results[name]["per_label"]
        n = sum(pl[l]["gold_spans"] for l in sup)
        hid = sum(pl[l]["hidden_recall"] * pl[l]["gold_spans"] for l in sup if pl[l]["gold_spans"])
        results[name]["overall"]["supported_labels"] = sup
        results[name]["overall"]["hidden_recall_supported"] = round(hid / n, 4) if n else None
    out = {
        "benchmark": "indian-pii-bench",
        "version": "v0",
        "dataset": {"cases": len(cases), "gold_spans": sum(len(c["spans"]) for c in cases),
                    "decoys": sum(len(c["decoys"]) for c in cases)},
        "note": "v0, free tools only; cloud results pending",
        "results": results,
    }
    (ROOT / "results" / "results.json").write_text(json.dumps(out, indent=2) + "\n")
    (ROOT / "results" / "LEADERBOARD.md").write_text(render(out))
    print(render(out))


def render(out) -> str:
    res = out["results"]
    tools = sorted(res, key=lambda t: -res[t]["overall"]["hidden_recall"])
    d = out["dataset"]
    L = [
        "# Leaderboard (v0, free tools only; cloud results pending)",
        "",
        f"Dataset: {d['cases']} synthetic cases, {d['gold_spans']} PII spans, {d['decoys']} look-alike decoys. "
        "All numbers are percentages. See README for what each metric means.",
        "",
        "- **Hidden**: share of PII spans fully covered by the tool's output (any label). The redaction number.",
        "- **Hidden, supported labels**: the same, counting only the labels the tool says it handles (n/14 shown).",
        "- **Typed P / R / F1**: label must match and spans must overlap.",
        "- **Exact F1**: label and both span edges must match.",
        "- **Decoy flags**: share of look-alikes (failed checksums, order ids, PNRs...) the tool flagged. Lower is better.",
        "- **Clean negatives flagged**: share of PII-free cases where the tool flagged anything. Lower is better.",
        "",
        "## Overall",
        "",
        "| Tool | Hidden | Hidden, supported labels | Cases fully hidden | Typed P | Typed R | Typed F1 | Exact F1 | Decoy flags | Clean negatives flagged |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in tools:
        o = res[t]["overall"]
        ns = len(o["supported_labels"])
        L.append(f"| {t} | {pct(o['hidden_recall'])} | {pct(o['hidden_recall_supported'])} ({ns}/14) | {pct(o['cases_fully_hidden'])} | {pct(o['overlap']['precision'])} | "
                 f"{pct(o['overlap']['recall'])} | {pct(o['overlap']['f1'])} | {pct(o['exact']['f1'])} | "
                 f"{pct(o['decoy_flag_rate'])} | {pct(o['negative_flag_rate'])} |")
    L += ["", "## Per label: hidden (share of spans fully covered)", "",
          "| Label | n | " + " | ".join(tools) + " |", "|---|---|" + "---|" * len(tools)]
    for lab in LABELS:
        n = res[tools[0]]["per_label"][lab]["gold_spans"]
        L.append(f"| {lab} | {n} | " + " | ".join(pct(res[t]["per_label"][lab]["hidden_recall"]) for t in tools) + " |")
    L += ["", "## Per label: typed F1 (overlap)", "",
          "| Label | " + " | ".join(tools) + " |", "|---|" + "---|" * len(tools)]
    for lab in LABELS:
        L.append(f"| {lab} | " + " | ".join(pct(res[t]["per_label"][lab]["overlap"]["f1"]) for t in tools) + " |")
    cats = list(res[tools[0]]["per_category"])
    L += ["", "## Per category", "",
          "Positive categories show **hidden**. The two negative categories show **decoy flags** (lower is better).", "",
          "| Category | " + " | ".join(tools) + " |", "|---|" + "---|" * len(tools)]
    for c in cats:
        if c in NEG_CATS:
            L.append(f"| {c} (decoy flags) | " + " | ".join(pct(res[t]["per_category"][c]["decoy_flag_rate"]) for t in tools) + " |")
        else:
            L.append(f"| {c} | " + " | ".join(pct(res[t]["per_category"][c]["hidden_recall"]) for t in tools) + " |")
    L += ["", "Raw numbers: [results.json](results.json). Predictions per tool: [predictions/](predictions/).", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
