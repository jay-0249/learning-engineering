"""Async load generator for any OpenAI-compatible chat endpoint.

Closed loop (default): C virtual users, each sends its next request as soon as the last one ends.
Open loop (--rate R):  requests arrive as a Poisson process at R req/s, whatever the server does.

    uv run python -m servekit.bench --url http://127.0.0.1:8088 -c 4 -n 24 --max-tokens 64
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import time

import httpx

from .client import Result, stream_chat
from .config import SLO
from .metrics import summarise
from .prompts import make_messages


async def run_bench(url: str, *, concurrency: int = 4, requests: int = 24, max_tokens: int = 64,
                    history_events: int = 8, shared_prefix: bool = True, rate: float | None = None,
                    fixed_output: bool = True, temperature: float = 0.0, seed: int = 0,
                    model: str = "local", cache_prompt: bool = True,
                    extra: dict | None = None) -> tuple[list[Result], float]:
    body_extra = {"cache_prompt": cache_prompt, **(extra or {})}
    if fixed_output:
        body_extra["ignore_eos"] = True   # llama.cpp/vLLM: always generate max_tokens
    limits = httpx.Limits(max_connections=concurrency + 8)
    async with httpx.AsyncClient(base_url=url, limits=limits, timeout=300) as http:
        # warm-up: first request pays one-off costs (page faults, graph build)
        await stream_chat(http, make_messages(10**6, seed=seed), max_tokens=8, model=model)
        results: list[Result] = []
        t0 = time.perf_counter()
        if rate is None:
            counter = iter(range(requests))

            async def user():
                for i in counter:   # shared iterator: users take the next request id
                    results.append(await stream_chat(
                        http, make_messages(i, history_events=history_events,
                                            shared_prefix=shared_prefix, seed=seed),
                        max_tokens=max_tokens, temperature=temperature, model=model,
                        extra=body_extra))
            await asyncio.gather(*(user() for _ in range(concurrency)))
        else:
            rng = random.Random(seed)
            tasks = []
            for i in range(requests):
                tasks.append(asyncio.create_task(stream_chat(
                    http, make_messages(i, history_events=history_events,
                                        shared_prefix=shared_prefix, seed=seed),
                    max_tokens=max_tokens, temperature=temperature, model=model,
                    extra=body_extra)))
                await asyncio.sleep(rng.expovariate(rate))
            results = list(await asyncio.gather(*tasks))
        return results, time.perf_counter() - t0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--url", default="http://127.0.0.1:8088")
    ap.add_argument("--model", default="local")
    ap.add_argument("-c", "--concurrency", type=int, default=4)
    ap.add_argument("-n", "--requests", type=int, default=24)
    ap.add_argument("--rate", type=float, default=None, help="open-loop arrivals per second")
    ap.add_argument("--max-tokens", type=int, default=64)
    ap.add_argument("--history-events", type=int, default=8, help="prompt length knob (~18 tok each)")
    ap.add_argument("--unique-prefix", action="store_true", help="defeat prefix caching")
    ap.add_argument("--natural-length", action="store_true", help="let the model stop at EOS")
    ap.add_argument("--ttft-slo", type=float, default=SLO.ttft_s)
    ap.add_argument("--tpot-slo", type=float, default=SLO.tpot_s)
    ap.add_argument("--out", help="write summary + per-request rows as JSON")
    a = ap.parse_args()
    results, wall = asyncio.run(run_bench(
        a.url, concurrency=a.concurrency, requests=a.requests, max_tokens=a.max_tokens,
        history_events=a.history_events, shared_prefix=not a.unique_prefix, rate=a.rate,
        fixed_output=not a.natural_length, model=a.model))
    s = summarise(results, wall, SLO(a.ttft_slo, a.tpot_slo))
    print(json.dumps(s, indent=2))
    if a.out:
        with open(a.out, "w") as f:
            json.dump({"args": vars(a), "summary": s,
                       "rows": [r.as_dict() | {"text": r.text[:80]} for r in results]}, f, indent=1)


if __name__ == "__main__":
    main()
