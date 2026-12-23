"""List gold spans a tool did not fully hide, and decoys it flagged.

    python scripts/misses.py indimask [--label UPI] [--category ocr_noise] [--n 20] [--decoys]
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bench.scoring import hidden_state, _overlap  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("tool"); ap.add_argument("--label"); ap.add_argument("--category"); ap.add_argument("--n", type=int, default=15)
ap.add_argument("--decoys", action="store_true"); ap.add_argument("--min-score", type=float)
a = ap.parse_args()
cases = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/cases.jsonl", encoding="utf-8")}
preds = {json.loads(l)["id"]: json.loads(l)["spans"] for l in open(ROOT / f"results/predictions/{a.tool}.jsonl", encoding="utf-8")}
rows, cnt = [], Counter()
for cid, c in cases.items():
    if a.category and c["category"] != a.category:
        continue
    p = [x for x in preds[cid] if a.min_score is None or (x["score"] or 0) >= a.min_score]
    if a.decoys:
        for d in c["decoys"]:
            hit = [x for x in p if x["label"] and _overlap(d, x) > 0]
            if hit:
                cnt[d["kind"]] += 1
                rows.append(f"{cid} {d['kind']} {d['text']!r} -> {[(x['raw_label'], c['text'][x['start']:x['end']]) for x in hit]}")
        continue
    for g in c["spans"]:
        if a.label and g["label"] != a.label:
            continue
        full, _ = hidden_state(c["text"], g, p)
        if not full:
            cnt[(g["label"], c["category"])] += 1
            near = [(x["raw_label"], c["text"][x["start"]:x["end"]]) for x in p if _overlap(g, x) > 0]
            rows.append(f"{cid} {g['label']} {g['text']!r} got {near}")
for k, v in cnt.most_common(25):
    print(v, k)
print()
for r in rows[: a.n]:
    print(r)
