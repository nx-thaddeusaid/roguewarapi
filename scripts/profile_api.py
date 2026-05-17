#!/usr/bin/env python3
"""
Measure live API round-trip latency (p50 / p95 / max) over N requests.

Requires API credentials in env vars or as arguments:
  export ROGUEWAR_APP=myapp ROGUEWAR_SECRET=mysecret
  python scripts/profile_api.py [--n 10] [--url https://roguewar.org]

Not run in CI — requires live API access.
"""
import argparse
import os
import time
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from roguewarapi import RogueWarApi


def percentile(data: list[float], p: float) -> float:
    data = sorted(data)
    k = (len(data) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(data) - 1)
    return data[lo] + (data[hi] - data[lo]) * (k - lo)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of requests")
    parser.add_argument("--url", default=None, help="API base URL")
    args = parser.parse_args()

    app = os.environ.get("ROGUEWAR_APP")
    secret = os.environ.get("ROGUEWAR_SECRET")
    if not app or not secret:
        print("Set ROGUEWAR_APP and ROGUEWAR_SECRET env vars.", file=sys.stderr)
        sys.exit(1)

    api = RogueWarApi(app, secret, url=args.url)
    latencies = []

    for i in range(args.n):
        t0 = time.perf_counter()
        sm = api.getStarMap()
        elapsed = (time.perf_counter() - t0) * 1000
        latencies.append(elapsed)
        n_sys = len(sm.systems) if sm else 0
        print(f"  [{i+1:02d}/{args.n}] {elapsed:6.1f} ms  ({n_sys} systems)")

    print(f"\n  p50:  {percentile(latencies, 50):.1f} ms")
    print(f"  p95:  {percentile(latencies, 95):.1f} ms")
    print(f"  max:  {max(latencies):.1f} ms")


if __name__ == "__main__":
    main()
