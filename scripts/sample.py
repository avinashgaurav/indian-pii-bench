"""Print a stratified sample of cases with gold spans marked, for hand-checking.

    python scripts/sample.py --per-category 10 --seed 1
Gold spans show as [[LABEL: text]], decoys as <<KIND: text>>.
"""
import argparse, json, random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(c):
    marks = [(s["start"], s["end"], f"[[{s['label']}: ", "]]") for s in c["spans"]]
    marks += [(d["start"], d["end"], f"<<{d['kind']}: ", ">>") for d in c["decoys"]]
    t, out, pos = c["text"], [], 0
    for st, en, a, b in sorted(marks):
        out += [t[pos:st], a, t[st:en], b]
        pos = en
    out.append(t[pos:])
    return "".join(out)


ap = argparse.ArgumentParser()
ap.add_argument("--per-category", type=int, default=10)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
cases = [json.loads(l) for l in open(ROOT / "data/cases.jsonl", encoding="utf-8")]
by = defaultdict(list)
for c in cases:
    by[c["category"]].append(c)
r = random.Random(a.seed)
for cat, cs in by.items():
    for c in r.sample(cs, a.per_category):
        print(f"--- {c['id']} ({c['lang']}/{c['style']})")
        print(render(c))
