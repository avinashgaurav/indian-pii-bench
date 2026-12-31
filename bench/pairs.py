"""Score every pair of tools used together: text is hidden if either tool flags it.

    python -m bench.pairs        # reads results/predictions/, writes results/PAIRS.md and results/pairs.json

Two tools together hide more, but also make both tools' mistakes. So there are three picks, each the pair that
hides the most while wrongly flagging at most 10%, 20% or any share of the look-alikes.

Picking the best of many pairs flatters the winner. So the message templates are split in two halves: the pick is
made on one half and its score is read from the other, both ways round. The table shows scores on all messages.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from .labels import LABELS
from .run import load_cases
from .scoring import NAME_DECOYS, OPTIONAL_DECOYS, hidden_state, wrongly_flagged

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "results" / "predictions"
LIMITS = {"few false alarms (at most 10%)": 0.10, "some false alarms (at most 20%)": 0.20, "hide the most": 1.0}
NOT_A_PRODUCT = {"regex-baseline"}  # a reference written with knowledge of the formats


def half(template: str) -> int:
    return int(hashlib.sha256(template.encode()).hexdigest(), 16) % 2


def tally(cases, *preds) -> dict:
    """half -> [ids hidden, ids, look-alikes flagged, look-alikes]"""
    t = defaultdict(lambda: [0, 0, 0, 0])
    for c in cases:
        ps = [s for p in preds for s in p[c["id"]]]
        row = t[half(c["template"])]
        for g in c["spans"]:
            if g["label"] in LABELS:
                row[0] += hidden_state(c["text"], g, ps)[0]
                row[1] += 1
        for d in c["decoys"]:
            if d["kind"] not in NAME_DECOYS | OPTIONAL_DECOYS:
                row[2] += wrongly_flagged(d, ps)
                row[3] += 1
    return dict(t)


def rates(t: dict, halves=(0, 1)) -> tuple[float, float]:
    a, b, c, d = (sum(t[h][i] for h in halves) for i in range(4))
    return a / b, c / d


def pick(tallies: dict, limit: float, halves=(0, 1)):
    ok = [k for k, t in tallies.items() if rates(t, halves)[1] <= limit]
    return max(ok, key=lambda k: (rates(tallies[k], halves)[0], -rates(tallies[k], halves)[1]), default=None)


def main():
    cases = load_cases()
    preds = {}
    for f in sorted(PRED.glob("*.jsonl")):
        rows = {r["id"]: r["spans"] for r in map(json.loads, open(f, encoding="utf-8"))}
        if set(rows) != {c["id"] for c in cases}:
            raise SystemExit(f"{f.name} does not cover this dataset: run it again")
        if f.stem not in NOT_A_PRODUCT:
            preds[f.stem] = rows
    # Presidio with its low-confidence guesses dropped, as in the main table.
    if "presidio" in preds:
        preds["presidio@0.5"] = {i: [s for s in sp if (s["score"] or 0) >= 0.5] for i, sp in preds["presidio"].items()}
    single = {(n,): tally(cases, p) for n, p in preds.items()}
    same = [{"presidio", "presidio@0.5"}, {"gliner2-privacy-filter", "gliner2-privacy-filter-prompts"}]
    pairs = {(a, b): tally(cases, preds[a], preds[b]) for a, b in combinations(preds, 2) if {a, b} not in same}
    picks = {}
    for name, lim in LIMITS.items():
        picks[name] = {}
        for kind, pool in (("single", single), ("pair", pairs)):
            best = pick(pool, lim)
            held = [(p, rates(pool[p], (1 - h,))) for h in (0, 1) if (p := pick(pool, lim, (h,)))]
            picks[name][kind] = None if best is None else {
                "tools": best, "hidden": round(rates(pool[best])[0], 4), "flagged": round(rates(pool[best])[1], 4),
                "held_out": [{"tools": p, "hidden": round(r[0], 4), "flagged": round(r[1], 4)} for p, r in held]}
    table = sorted(((k, *rates(t)) for k, t in pairs.items()), key=lambda r: -r[1])
    out = {"picks": picks, "single": {k[0]: [round(x, 4) for x in rates(t)] for k, t in single.items()},
           "pairs": [{"tools": k, "hidden": round(h, 4), "flagged": round(f, 4)} for k, h, f in table]}
    (ROOT / "results" / "pairs.json").write_text(json.dumps(out, indent=2) + "\n")
    text = render(out)
    (ROOT / "results" / "PAIRS.md").write_text(text)
    print(text)


def render(out: dict) -> str:
    p = lambda x: f"{100 * x:.1f}%"
    L = ["# Two tools together", "",
         "Text counts as hidden if either tool flags it. The checked column picks the pair on half of the message",
         "templates and scores it on the other half, both ways round.", "",
         "| Goal | Best single tool | Hidden | Wrongly flagged | Best pair | Hidden | Wrongly flagged | Checked: hidden / flagged |",
         "|---|---|---|---|---|---|---|---|"]
    for name, k in out["picks"].items():
        cells = []
        for kind in ("single", "pair"):
            b = k[kind]
            cells += [" + ".join(b["tools"]), p(b["hidden"]), p(b["flagged"])] if b else ["none", "", ""]
        chk = "; ".join(f"{p(h['hidden'])} / {p(h['flagged'])}" + ("" if h["tools"] == k["pair"]["tools"] else f" ({' + '.join(h['tools'])})")
                        for h in k["pair"]["held_out"]) if k["pair"] else ""
        if k["pair"] and len(k["pair"]["held_out"]) < 2:
            chk += "; no pair met the limit on the other half"
        L.append(f"| {name} | " + " | ".join(cells) + f" | {chk} |")
    L += ["", "## All pairs", "", "| Pair | Hidden | Wrongly flagged |", "|---|---|---|"]
    L += [f"| {' + '.join(r['tools'])} | {p(r['hidden'])} | {p(r['flagged'])} |" for r in out["pairs"]]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
