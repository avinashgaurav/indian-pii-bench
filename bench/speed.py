"""Time each local tool on the same 100 messages, spread evenly over the dataset. Run it with nothing else busy.

    python -m bench.speed --adapters maskflow,indimask

Time for 101 messages minus time for 1 message, so starting the tool and loading its model are not counted.
Writes results/speed.json. Cloud tools are not timed here.
"""
from __future__ import annotations

import argparse
import json
import platform
import time
from pathlib import Path

from .adapters import REGISTRY
from .adapters.base import SkipAdapter
from .run import load_cases

OUT = Path(__file__).resolve().parents[1] / "results" / "speed.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapters", required=True)
    a = ap.parse_args()
    texts = [c["text"] for c in load_cases()]
    sample = [texts[round(i * (len(texts) - 1) / 99)] for i in range(100)]
    out = json.loads(OUT.read_text()) if OUT.exists() else {"tools": {}}
    out["machine"] = f"{platform.system()} {platform.machine()}, CPU only"
    for name in a.adapters.split(","):
        ad = REGISTRY[name]()
        if ad.paid:
            print(f"[skip] {name}: cloud tool")
            continue
        try:
            ad.check()
        except SkipAdapter as e:
            print(f"[skip] {name}: {e}")
            continue
        ad.predict(sample[:1])  # fill the file cache first
        t0 = time.perf_counter()
        ad.predict(sample[:1])
        t1 = time.perf_counter()
        ad.predict(sample[:1] + sample)
        t2 = time.perf_counter()
        out["tools"][name] = {"seconds_per_100": round(max(0.0, (t2 - t1) - (t1 - t0)), 2),
                              "date": time.strftime("%Y-%m-%d")}
        print(f"[done] {name}: {out['tools'][name]['seconds_per_100']}s per 100 messages", flush=True)
        OUT.write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
