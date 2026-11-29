"""Lab 4: concurrency sweep -> the latency-throughput curve.

One server with 8 slots; closed-loop load at 1, 2, 4, 8 and 12 concurrent users.
At 12 there are more users than slots, so requests queue and TTFT jumps.
"""
from __future__ import annotations

import argparse
import asyncio

from ..bench import run_bench
from ..metrics import summarise
from ..server import LlamaServer
from . import env, save, table, wait_for_quiet


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="0.5b-q4")
    ap.add_argument("--levels", default="1,2,4,8,12")
    ap.add_argument("--max-tokens", type=int, default=48)
    a = ap.parse_args()
    rows = []
    with LlamaServer(a.model, parallel=8, ctx=8 * 1536) as srv:
        for c in [int(x) for x in a.levels.split(",")]:
            results, wall = asyncio.run(run_bench(srv.base_url, concurrency=c,
                                                  requests=max(2 * c, 6),
                                                  max_tokens=a.max_tokens))
            s = summarise(results, wall)
            rows.append({"concurrency": c, **s, "loadavg": env()["loadavg_1m"],
                         # per-request timings, so goodput can be recomputed for any SLO
                         "per_request": [[round(r.ttft, 3), round(r.tpot, 4), r.ok]
                                         for r in results],
                         "busy_slots_per_decode":
                             round(srv.metrics().get("llamacpp:n_busy_slots_per_decode", 0), 2)})
            print(table(rows[-1:], ["concurrency", "ttft_p50", "ttft_p95", "tpot_p50",
                                    "tpot_p95", "out_tok_per_s", "goodput_req_per_s",
                                    "slo_attainment", "loadavg"]), flush=True)
    print(table(rows, ["concurrency", "ttft_p50", "ttft_p95", "tpot_p50", "tpot_p95",
                       "e2e_p95", "req_per_s", "out_tok_per_s", "goodput_req_per_s",
                       "slo_attainment", "loadavg"]))
    save(f"sweep-{a.model}", {"model": a.model, "rows": rows})


if __name__ == "__main__":
    main()
