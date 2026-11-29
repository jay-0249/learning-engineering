"""Lab 6: quantisation Q4_K_M vs Q8_0 (and 0.5B vs 1.5B): speed, memory, quality.

For each model: file size, resident memory, prefill and decode speed on a ~640-token
prompt, and accuracy on the 36-message intent eval (temperature 0).
"""
from __future__ import annotations

import argparse
import asyncio
import time

import httpx

from .. import evalset
from ..client import stream_chat
from ..config import MODELS
from ..prompts import make_messages
from ..server import LlamaServer
from . import env, save, table, wait_for_quiet


async def measure(url: str) -> dict:
    async with httpx.AsyncClient(base_url=url, timeout=600) as http:
        await stream_chat(http, make_messages(999), max_tokens=4)  # warm-up
        speed = []
        for i in range(2):
            r = await stream_chat(http, make_messages(i, shared_prefix=False, seed=3),
                                  max_tokens=64, extra={"ignore_eos": True, "cache_prompt": False})
            speed.append(r.server)
        items = evalset.load()
        t0 = time.perf_counter()
        preds, replies = [], []
        for it in items:
            r = await stream_chat(http, evalset.messages(it["text"]), max_tokens=8)
            replies.append(r.text)
            preds.append(evalset.parse(r.text))
        sc = evalset.score([it["intent"] for it in items], preds)
        return {
            "prefill_tok_per_s": round(max(s["prompt_per_second"] for s in speed), 1),
            "decode_tok_per_s": round(max(s["predicted_per_second"] for s in speed), 1),
            "eval_seconds": round(time.perf_counter() - t0, 1), **sc,
            "wrong": [(it["text"][:50], it["intent"], p, rep[:30])
                      for it, p, rep in zip(items, preds, replies) if p != it["intent"]],
        }


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="0.5b-q4,0.5b-q8,1.5b-q4,1.5b-q8")
    a = ap.parse_args()
    rows = []
    for key in a.models.split(","):
        with LlamaServer(key, parallel=1, ctx=2048) as srv:
            rss_loaded = srv.rss_mib()
            m = asyncio.run(measure(srv.base_url))
            rows.append({"model": key, "file_mib": round(MODELS[key].size / 2**20),
                         "rss_loaded_mib": round(rss_loaded), "rss_after_mib": round(srv.rss_mib()),
                         "kv_mib": srv.kv_mib(), **m, "loadavg": env()["loadavg_1m"]})
        print(table(rows[-1:], ["model", "file_mib", "rss_after_mib", "prefill_tok_per_s",
                                "decode_tok_per_s", "accuracy", "loadavg"]), flush=True)
    print(table(rows, ["model", "file_mib", "rss_loaded_mib", "rss_after_mib",
                       "prefill_tok_per_s", "decode_tok_per_s", "accuracy", "unparsed",
                       "eval_seconds", "loadavg"]))
    save("quant", {"rows": rows})


if __name__ == "__main__":
    main()
