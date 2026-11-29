"""Lab 2: what a single request's latency is made of.

Streams one request at a time (no contention) and compares the client's view
(TTFT, TPOT, E2E) with the server's own 'timings' block (prefill ms, decode ms/token).
"""
from __future__ import annotations

import asyncio
import time

import httpx

from ..client import stream_chat
from ..prompts import make_messages
from ..server import LlamaServer
from . import save, table, wait_for_quiet


async def run(url: str) -> list[dict]:
    rows = []
    async with httpx.AsyncClient(base_url=url, timeout=300) as http:
        await stream_chat(http, make_messages(999), max_tokens=4)  # warm-up
        for events, max_tokens in [(2, 32), (2, 128), (40, 32), (40, 128)]:
            msgs = make_messages(events * 1000 + max_tokens, history_events=events,
                                 shared_prefix=False)            # no cache help
            r = await stream_chat(http, msgs, max_tokens=max_tokens,
                                  extra={"ignore_eos": True, "cache_prompt": False})
            s = r.server
            rows.append({
                "prompt_tok": r.prompt_tokens, "out_tok": r.output_tokens,
                "ttft_s": round(r.ttft, 3), "tpot_ms": round(r.tpot * 1000, 1),
                "e2e_s": round(r.e2e, 3),
                "ttft+(n-1)tpot": round(r.ttft + (r.output_tokens - 1) * r.tpot, 3),
                "srv_prefill_ms": round(s.get("prompt_ms", 0)),
                "srv_decode_ms_tok": round(s.get("predicted_per_token_ms", 0), 1),
            })
        # Non-streaming: the client only learns the total; TTFT is invisible.
        t0 = time.perf_counter()
        j = (await http.post("/v1/chat/completions", json={
            "messages": make_messages(7, shared_prefix=False), "max_tokens": 128,
            "ignore_eos": True, "cache_prompt": False})).json()
        rows.append({"prompt_tok": j["usage"]["prompt_tokens"],
                     "out_tok": j["usage"]["completion_tokens"], "ttft_s": "hidden",
                     "tpot_ms": "hidden", "e2e_s": round(time.perf_counter() - t0, 3)})
    return rows


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    with LlamaServer("0.5b-q4", parallel=1, ctx=4096) as srv:
        rows = asyncio.run(run(srv.base_url))
    cols = ["prompt_tok", "out_tok", "ttft_s", "tpot_ms", "e2e_s", "ttft+(n-1)tpot",
            "srv_prefill_ms", "srv_decode_ms_tok"]
    print(table(rows, cols))
    save("anatomy", {"rows": rows})


if __name__ == "__main__":
    main()
