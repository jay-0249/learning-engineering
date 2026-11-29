"""Lab 1: first request. Health, model list, then one chat call through the project's
LLM adapter (its OpenAI-compatible backend works unchanged against llama-server)."""
from __future__ import annotations

import os
import time

import httpx

from ..server import LlamaServer
from . import save


def main() -> None:
    with LlamaServer("0.5b-q4", parallel=1, ctx=4096) as srv:
        health = httpx.get(f"{srv.base_url}/health").json()
        models = httpx.get(f"{srv.base_url}/v1/models").json()
        os.environ.update(LLM_BACKEND="openai", LLM_BASE_URL=f"{srv.base_url}/v1",
                          LLM_MODEL="0.5b-q4")
        from ..llm_adapter import get_llm
        llm = get_llm()
        t0 = time.perf_counter()
        answer = llm.complete("My parcel PW1234567890GB says 'out for delivery' since 7am. "
                              "Will it still come today?",
                              system="You are Parcelwise Assist. Answer in two sentences.")
        secs = time.perf_counter() - t0
        print("health:", health)
        print("models:", [m["id"] for m in models["data"]])
        print(f"answer ({secs:.2f}s, cost $0.00 local):", answer)
        save("first", {"health": health, "model_ids": [m["id"] for m in models["data"]],
                       "answer": answer, "seconds": round(secs, 2), "rss_mib": round(srv.rss_mib())})


if __name__ == "__main__":
    main()
