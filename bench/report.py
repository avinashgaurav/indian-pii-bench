"""Score every saved prediction file and write results/results.json and results/LEADERBOARD.md.

    python -m bench.report
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from .adapters import REGISTRY
from .labels import LABELS
from .run import load_cases
from .scoring import NAME_DECOYS, OPTIONAL_DECOYS, hidden_state, score

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "results" / "predictions"
# Extra rows computed from the same predictions with a score cut-off.
VARIANTS = {"presidio@0.5": ("presidio", 0.5)}
MESSY_CATS = ("ocr_noise", "split_format")
NEG_CATS = {"checksum_fail_negative", "near_miss_negative"}
NAME_CATS = {"names_addresses", "name_lookalike_negative"}  # shown in their own table
ORDER = ["regex-baseline"]


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def messy_hidden(res: dict) -> float | None:
    """Share of values hidden in the scanning-error and split-number cases together."""
    cats = [res["per_category"][c] for c in MESSY_CATS]
    n = sum(c["gold_spans"] for c in cats)
    return round(sum(c["hidden_recall"] * c["gold_spans"] for c in cats) / n, 4) if n else None


def speed_text(sec: float | None) -> str:
    if sec is None:
        return "not timed"
    return "under 0.1 s" if sec < 0.1 else f"{sec:.1f} s" if sec < 10 else f"{sec:.0f} s"


def hidden_range(cases, preds, thr, rounds: int = 500) -> list[float]:
    """95% range for "hidden". Messages from one template are alike, so whole templates are redrawn, not messages."""
    by = {}
    for c in cases:
        ps = [p for p in preds[c["id"]] if thr is None or p["score"] is None or p["score"] >= thr]
        row = by.setdefault(c["template"], [0, 0])
        for g in c["spans"]:
            if g["label"] in LABELS:
                row[0] += hidden_state(c["text"], g, ps)[0]
                row[1] += 1
    rows, rng, vals = [r for r in by.values() if r[1]], random.Random(1), []
    for _ in range(rounds):
        pickd = rng.choices(rows, k=len(rows))
        vals.append(sum(r[0] for r in pickd) / sum(r[1] for r in pickd))
    vals.sort()
    return [round(vals[int(0.025 * rounds)], 4), round(vals[int(0.975 * rounds) - 1], 4)]


def main():
    cases = load_cases()
    meta_path = ROOT / "results" / "run_meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    speed_path = ROOT / "results" / "speed.json"
    speed = json.loads(speed_path.read_text()) if speed_path.exists() else {"tools": {}, "machine": None}
    runs = {}
    for f in sorted(PRED.glob("*.jsonl")):
        runs[f.stem] = ({json.loads(l)["id"]: json.loads(l)["spans"] for l in open(f, encoding="utf-8")}, None)
    for v, (base, thr) in VARIANTS.items():
        if base in runs:
            runs[v] = (runs[base][0], thr)
    results = {}
    for name, (preds, thr) in runs.items():
        if set(preds) != {c["id"] for c in cases}:
            raise SystemExit(f"{name}: predictions do not cover this dataset, run it again")
        results[name] = score(cases, preds, min_score=thr)
        results[name]["hidden_range"] = hidden_range(cases, preds, thr)
        m = {**meta.get(name.split("@")[0], {}), "min_score": thr}
        results[name]["meta"] = m
        sup = [l for l in m.get("supported") or LABELS if l in LABELS]
        pl = results[name]["per_label"]
        n = sum(pl[l]["gold_spans"] for l in sup)
        hid = sum(pl[l]["hidden_recall"] * pl[l]["gold_spans"] for l in sup if pl[l]["gold_spans"])
        results[name]["overall"]["supported_labels"] = sup
        results[name]["overall"]["messy_hidden_recall"] = messy_hidden(results[name])
        base = name.split("@")[0]
        results[name]["seconds_per_100"] = speed["tools"].get(base, {}).get("seconds_per_100")
        results[name]["runs_on"] = "cloud" if base in REGISTRY and REGISTRY[base]().paid else "your computer"
        results[name]["overall"]["hidden_recall_supported"] = round(hid / n, 4) if n else None
    out = {
        "benchmark": "indian-pii-bench",
        "version": "v1",
        "dataset": {"cases": len(cases), "gold_spans": sum(s["label"] in LABELS for c in cases for s in c["spans"]),
                    "templates": len({c["template"] for c in cases}),
                    "decoys": sum(d["kind"] not in NAME_DECOYS | OPTIONAL_DECOYS for c in cases for d in c["decoys"])},
        "note": "v1, free tools only; cloud results pending",
        "speed_machine": speed["machine"],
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
        "# Leaderboard (v1, free tools only; cloud results pending)",
        "",
        f"Dataset: {d['cases']} synthetic cases from {d['templates']} templates, {d['gold_spans']} ID and contact values, {d['decoys']} look-alike decoys. "
        "All numbers are percentages. See README for what each metric means.",
        "",
        "## Summary",
        "",
        "| Tool | Hidden | Wrongly flagged | Types covered | Right label | Messy text | Speed (100 messages) | Runs on |",
        "|---|---|---|---|---|---|---|---|",
        *[f"| {t} | {pct(res[t]['overall']['hidden_recall'])}% | {pct(res[t]['overall']['decoy_flag_rate'])}% | "
          f"{len(res[t]['overall']['supported_labels'])} of 14 | {pct(res[t]['overall']['right_label_rate'])}% | "
          f"{pct(res[t]['overall']['messy_hidden_recall'])}% | {speed_text(res[t]['seconds_per_100'])} | "
          f"{res[t]['runs_on']} |" for t in tools],
        "",
        "- **Hidden**: personal data fully hidden, across all 14 types. Higher is better.",
        "- **Wrongly flagged**: harmless look-alikes the tool flagged. Lower is better.",
        "- **Types covered**: how many of the 14 types the tool is built for, or was asked for.",
        "- **Right label**: when it found personal data, how often it named the right type.",
        "- **Messy text**: personal data hidden when text has scanning errors or split numbers.",
        f"- **Speed**: time for 100 messages on one computer ({out.get('speed_machine') or 'not timed'}), without start-up time.",
        "",
        "## Full metrics",
        "",
        "- **Hidden**: share of PII spans fully covered by the tool's output (any label). The redaction number.",
        "- **Hidden, supported labels**: the same, counting only the labels the tool says it handles (n/14 shown).",
        "- **Typed P / R / F1**: label must match and spans must overlap.",
        "- **Exact F1**: label and both span edges must match.",
        "- **Decoy flags**: share of look-alikes (failed checksums, order ids, PNRs...) the tool hid, under any label. Lower is better.",
        "- **Decoys flagged as an ID**: the same, but only when the tool called it an ID or contact detail.",
        "- **Clean negatives flagged**: share of PII-free cases where the tool flagged anything. Lower is better.",
        "",
        "## Overall",
        "",
        "| Tool | Hidden | Hidden, supported labels | Cases fully hidden | Typed P | Typed R | Typed F1 | Exact F1 | Decoy flags | Decoys flagged as an ID | Clean negatives flagged |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in tools:
        o = res[t]["overall"]
        ns = len(o["supported_labels"])
        L.append(f"| {t} | {pct(o['hidden_recall'])} | {pct(o['hidden_recall_supported'])} ({ns}/14) | {pct(o['cases_fully_hidden'])} | {pct(o['overlap']['precision'])} | "
                 f"{pct(o['overlap']['recall'])} | {pct(o['overlap']['f1'])} | {pct(o['exact']['f1'])} | "
                 f"{pct(o['decoy_flag_rate'])} | {pct(o['decoy_flag_rate_as_id'])} | {pct(o['negative_flag_rate'])} |")
    L += ["", "## Per label: hidden (share of spans fully covered)", "",
          "| Label | n | " + " | ".join(tools) + " |", "|---|---|" + "---|" * len(tools)]
    for lab in LABELS:
        n = res[tools[0]]["per_label"][lab]["gold_spans"]
        L.append(f"| {lab} | {n} | " + " | ".join(pct(res[t]["per_label"][lab]["hidden_recall"]) for t in tools) + " |")
    L += ["", "## Per label: typed F1 (overlap)", "",
          "| Label | " + " | ".join(tools) + " |", "|---|" + "---|" * len(tools)]
    for lab in LABELS:
        L.append(f"| {lab} | " + " | ".join(pct(res[t]["per_label"][lab]["overlap"]["f1"]) for t in tools) + " |")
    L += ["", "## Names and addresses", "",
          "Not part of the numbers above. **Look-alikes** are shop names, public places and festivals tagged as a person or address.", "",
          "| Tool | Names hidden | Addresses fully hidden | Look-alikes wrongly flagged |", "|---|---|---|---|"]
    for t in sorted(tools, key=lambda t: -res[t]["overall"]["names_hidden"]):
        o = res[t]["overall"]
        L.append(f"| {t} | {pct(o['names_hidden'])} | {pct(o['addresses_hidden'])} | {pct(o['name_lookalike_flag_rate'])} |")
    langs = list(res[tools[0]]["per_language"])
    L += ["", "## Per language: hidden (IDs in Indian-script messages)", "",
          "| Language | " + " | ".join(tools) + " |", "|---|" + "---|" * len(tools)]
    for g in langs:
        L.append(f"| {g} | " + " | ".join(pct(res[t]["per_language"][g]["hidden_recall"]) for t in tools) + " |")
    L += ["", "## How sure is \"hidden\"?", "", "95% range, redrawing whole message templates.", "",
          "| Tool | Hidden | Range |", "|---|---|---|"]
    L += [f"| {t} | {pct(res[t]['overall']['hidden_recall'])} | {pct(res[t]['hidden_range'][0])} to {pct(res[t]['hidden_range'][1])} |" for t in tools]
    cats = [c for c in res[tools[0]]["per_category"] if c not in NAME_CATS]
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
