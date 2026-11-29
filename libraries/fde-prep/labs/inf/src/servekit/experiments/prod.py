"""Lab 11: production behaviours you must see once before you rely on them.

1. /health is 503 while the model loads, 200 when ready (readiness probe).
2. --api-key: /v1 needs the key, /health does not.
3. -n is only a DEFAULT output length: a client's max_tokens overrides it (we measured
   70 tokens back with -n 64), so hard caps belong in the gateway.
4. Overload: more concurrent requests than slots -> requests wait (deferred), TTFT grows.
5. A client that gives up (deadline) frees its slot: the server stops generating.
"""
from __future__ import annotations

import asyncio
import subprocess
import time

import httpx

from ..client import stream_chat
from ..config import LLAMA_SERVER, MODELS, RESULTS_DIR
from ..prompts import make_messages
from ..server import LlamaServer
from . import save, wait_for_quiet

KEY = "pw-test-key-123"


def health_during_load(port: int = 8090) -> list[tuple[float, int]]:
    p = subprocess.Popen([str(LLAMA_SERVER), "-m", str(MODELS["1.5b-q8"].path), "--port", str(port),
                          "-c", "2048", "-np", "1", "-t", "1",
                          "-lm", "none"],  # read weights instead of mmap: slower load, visible 503
                         stdout=open(RESULTS_DIR / "logs" / "prod-health.log", "w"),
                         stderr=subprocess.STDOUT)
    seen, t0 = [], time.time()
    try:
        while time.time() - t0 < 120:
            try:
                code = httpx.get(f"http://127.0.0.1:{port}/health", timeout=1).status_code
            except httpx.HTTPError:
                code = 0  # not listening yet
            if not seen or seen[-1][1] != code:
                seen.append((round(time.time() - t0, 2), code))
            if code == 200 or p.poll() is not None:   # ready, or the server died
                break
            time.sleep(0.1)
    finally:
        p.terminate()
        p.wait()
    return seen


async def overload_and_cancel(url: str, srv: LlamaServer) -> dict:
    hdr = {"Authorization": f"Bearer {KEY}"}
    async with httpx.AsyncClient(base_url=url, headers=hdr, timeout=600) as http:
        await stream_chat(http, make_messages(999), max_tokens=4)
        # 6 users, 2 slots: 4 of them wait for a free slot
        peak_deferred = 0

        async def watch():
            nonlocal peak_deferred
            for _ in range(200):
                m = srv.metrics()
                peak_deferred = max(peak_deferred, m.get("llamacpp:requests_deferred", 0))
                await asyncio.sleep(0.2)

        w = asyncio.create_task(watch())
        res = await asyncio.gather(*(stream_chat(http, make_messages(i), max_tokens=32,
                                                 extra={"ignore_eos": True}) for i in range(6)))
        w.cancel()
        ttfts = sorted(round(r.ttft, 2) for r in res)
        # cancellation: client gives up after 3 s on a 400-token answer. NB an httpx timeout
        # is per read (between chunks), so a steady stream never trips it: use a deadline.
        before = srv.metrics().get("llamacpp:tokens_predicted_total", 0)
        try:
            await asyncio.wait_for(stream_chat(http, make_messages(5), max_tokens=400,
                                               extra={"ignore_eos": True}), timeout=3)
            cancel_error = "finished before the deadline"
        except TimeoutError:
            cancel_error = "client deadline hit at 3 s; connection closed"
        await asyncio.sleep(4)
        after = srv.metrics().get("llamacpp:tokens_predicted_total", 0)
        busy = [s["is_processing"] for s in srv.slots()]
    return {"ttfts_6_users_2_slots": ttfts, "peak_requests_deferred": peak_deferred,
            "cancel": cancel_error, "tokens_generated_of_400_requested": after - before,
            "slots_busy_after_cancel": busy}


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    out = {"health_during_load": health_during_load()}
    print("health status over time (s, code):", out["health_during_load"])
    with LlamaServer("0.5b-q4", parallel=2, ctx=4096,
                     extra=["--api-key", KEY, "-n", "64"]) as srv:
        u = srv.base_url
        msg = {"messages": [{"role": "user", "content": "Write a long story."}], "max_tokens": 500}
        out["no_key_status"] = httpx.post(f"{u}/v1/chat/completions", json=msg, timeout=60).status_code
        out["health_no_key_status"] = httpx.get(f"{u}/health").status_code
        ok = httpx.post(f"{u}/v1/chat/completions", json=msg, timeout=120,
                        headers={"Authorization": f"Bearer {KEY}"}).json()
        out["with_key_completion_tokens_when_asking_500"] = ok["usage"]["completion_tokens"]
        out["finish_reason"] = ok["choices"][0]["finish_reason"]
        out.update(asyncio.run(overload_and_cancel(u, srv)))
    for k, v in out.items():
        print(f"{k}: {v}")
    save("prod", out)


if __name__ == "__main__":
    main()
