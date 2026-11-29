"""Lab 5: prompt length (prefill cost) and prompt caching.

A. TTFT vs prompt length, cache off: prefill time grows with every prompt token.
B. Same 6 requests four ways on one slot: cache off, cache on with a shared system prompt,
   cache on but a unique first line (defeats it), and a multi-turn follow-up.
"""
from __future__ import annotations

import asyncio
import statistics as st

import httpx

from ..client import stream_chat
from ..prompts import make_messages
from ..server import LlamaServer
from . import save, table, wait_for_quiet


async def part_a(http) -> list[dict]:
    rows = []
    for events in [0, 20, 40, 80]:          # ~550 .. ~3100 prompt tokens
        for rep in range(2):
            r = await stream_chat(http, make_messages(rep, history_events=events,
                                                      shared_prefix=False, seed=events),
                                  max_tokens=4, extra={"cache_prompt": False})
            if not r.ok:                        # e.g. HTTP 400: prompt longer than the slot
                raise RuntimeError(f"{events} events: {r.error}")
            rows.append({"history_events": events, "prompt_tok": r.prompt_tokens,
                         "ttft_s": round(r.ttft, 3),
                         "prefill_tok_per_s": round(r.server["prompt_per_second"], 1)})
    return rows


async def part_b(http) -> list[dict]:
    rows = []

    async def scenario(name, shared, cache):
        res = []
        for i in range(6):
            res.append(await stream_chat(http, make_messages(i, shared_prefix=shared, seed=7),
                                         max_tokens=16, extra={"cache_prompt": cache}))
        later = res[1:]  # request 0 always pays the full prefill
        rows.append({"scenario": name, "prompt_tok": res[0].prompt_tokens,
                     "first_ttft_s": round(res[0].ttft, 3),
                     "later_ttft_mean_s": round(st.mean(r.ttft for r in later), 3),
                     "later_cached_tok_mean": round(st.mean(r.cached_tokens for r in later))})

    await scenario("cache off", True, False)
    await scenario("cache on, shared system prompt", True, True)
    await scenario("cache on, unique first line", False, True)

    # multi-turn: turn 2 resends turn 1 + the answer + a new question
    msgs = make_messages(42, seed=9)
    t1 = await stream_chat(http, msgs, max_tokens=48)
    msgs2 = msgs + [{"role": "assistant", "content": t1.text},
                    {"role": "user", "content": "Thanks. Can I collect it from a Point instead?"}]
    t2 = await stream_chat(http, msgs2, max_tokens=16)
    rows.append({"scenario": "multi-turn follow-up", "prompt_tok": t2.prompt_tokens,
                 "first_ttft_s": round(t1.ttft, 3), "later_ttft_mean_s": round(t2.ttft, 3),
                 "later_cached_tok_mean": t2.cached_tokens})
    return rows


async def run(url):
    async with httpx.AsyncClient(base_url=url, timeout=600) as http:
        await stream_chat(http, make_messages(999), max_tokens=4)  # warm-up
        return await part_a(http), await part_b(http)


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    with LlamaServer("0.5b-q4", parallel=1, ctx=4096) as srv:
        a, b = asyncio.run(run(srv.base_url))
    print(table(a, ["history_events", "prompt_tok", "ttft_s", "prefill_tok_per_s"]))
    print(table(b, ["scenario", "prompt_tok", "first_ttft_s", "later_ttft_mean_s",
                    "later_cached_tok_mean"]))
    save("prefill", {"length": a, "caching": b})


if __name__ == "__main__":
    main()
