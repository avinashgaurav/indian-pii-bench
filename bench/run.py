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
    a = ap.parse_args(argv)
    cases = load_cases()[: a.limit]
    texts = [c["text"] for c in cases]
    outdir = ROOT / "results" / "predictions"
    outdir.mkdir(parents=True, exist_ok=True)
    meta_path = ROOT / "results" / "run_meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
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
        with open(outdir / f"{ad.name}.jsonl", "w", encoding="utf-8") as f:
            for c, p in zip(cases, preds):
                f.write(json.dumps({"id": c["id"], "spans": p}, ensure_ascii=False) + "\n")
        meta[ad.name] = {"cases": len(cases), "seconds": round(dt, 1), "date": time.strftime("%Y-%m-%d"),
                         "supported": ad.supported}
        print(f"[done] {ad.name}: {len(cases)} cases in {dt:.1f}s")
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    sys.exit(main())
