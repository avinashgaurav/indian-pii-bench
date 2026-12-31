"""Run adapters over the dataset and save their predictions.

    python -m bench.run --adapters regex-baseline,presidio,taintwall,indimask,gliner-multi-pii,gliner-knowledgator-pii
    python -m bench.run --adapters aws,google,azure        # paid: skipped unless credentials are set
Predictions go to results/predictions/<adapter>.jsonl. Then run `python -m bench.report`.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from .adapters import REGISTRY
from .adapters.base import SkipAdapter

ROOT = Path(__file__).resolve().parents[1]


def load_cases(path=ROOT / "data" / "cases.jsonl"):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapters", default="regex-baseline,presidio,taintwall,indimask")
    ap.add_argument("--limit", type=int, default=None, help="only the first N cases (smoke test)")
    ap.add_argument("--yes-spend-money", action="store_true",
                    help="required for paid adapters, even when credentials are set")
    ap.add_argument("--changed-from", help="older cases.jsonl: run only cases whose text changed, keep the other predictions")
    a = ap.parse_args(argv)
    every = load_cases()
    cases = every[: a.limit]
    if a.changed_from:
        old = {c["id"]: c["text"] for c in load_cases(a.changed_from)}
        cases = [c for c in every if old.get(c["id"]) != c["text"]]
    texts = [c["text"] for c in cases]
    outdir = ROOT / "results" / "predictions"
    outdir.mkdir(parents=True, exist_ok=True)
    meta_path = ROOT / "results" / "run_meta.json"
    for name in a.adapters.split(","):
        ad = REGISTRY[name.strip()]()
        try:
            if ad.paid and not a.yes_spend_money:
                raise SkipAdapter("paid adapter: pass --yes-spend-money to run it (see `python -m bench.cost`)")
            ad.check()
        except SkipAdapter as e:
            print(f"[skip] {ad.name}: {e}")
            continue
        t0 = time.time()
        preds = ad.predict(texts)
        dt = time.time() - t0
        path = outdir / f"{ad.name}.jsonl"
        rows = {c["id"]: p for c, p in zip(cases, preds)}
        if a.changed_from:
            rows = {**{r["id"]: r["spans"] for r in map(json.loads, open(path, encoding="utf-8"))}, **rows}
        with open(path, "w", encoding="utf-8") as f:
            for c in every:
                if c["id"] in rows:
                    f.write(json.dumps({"id": c["id"], "spans": rows[c["id"]]}, ensure_ascii=False) + "\n")
        if a.changed_from:
            print(f"[done] {ad.name}: {len(cases)} changed cases", flush=True)
            continue
        meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}  # read late: two runs may overlap
        meta[ad.name] = {"cases": len(cases), "seconds": round(dt, 1), "date": time.strftime("%Y-%m-%d"),
                         "supported": ad.supported}
        meta_path.write_text(json.dumps(meta, indent=2) + "\n")
        print(f"[done] {ad.name}: {len(cases)} cases in {dt:.1f}s", flush=True)


if __name__ == "__main__":
    sys.exit(main())
