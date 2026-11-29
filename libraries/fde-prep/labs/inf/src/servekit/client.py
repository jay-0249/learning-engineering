"""One streaming chat request, timed from the client's side of the wire.

TTFT  = time from sending the request to the first content token arriving
TPOT  = (time of last token - time of first token) / (output tokens - 1)
E2E   = time from sending to the final byte  (= TTFT + TPOT * (n - 1), roughly)
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field

import httpx


@dataclass
class Result:
    ok: bool
    ttft: float = 0.0          # seconds
    tpot: float = 0.0          # seconds per output token after the first
    e2e: float = 0.0           # seconds
    prompt_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0     # prompt tokens the server reused from its KV cache
    text: str = ""
    error: str = ""
    server: dict = field(default_factory=dict)  # llama.cpp 'timings' block, if sent
    start: float = 0.0         # perf_counter at send, for timeline plots

    def as_dict(self) -> dict:
        return asdict(self)


async def stream_chat(http: httpx.AsyncClient, messages: list[dict], *, model: str = "local",
                      max_tokens: int = 128, temperature: float = 0.0, seed: int | None = None,
                      extra: dict | None = None, timeout: float = 120.0) -> Result:
    body = {"model": model, "messages": messages, "max_tokens": max_tokens,
            "temperature": temperature, "stream": True,
            "stream_options": {"include_usage": True}, **(extra or {})}
    if seed is not None:
        body["seed"] = seed
    t0 = time.perf_counter()
    first = last = None
    pieces: list[str] = []
    res = Result(ok=False, start=t0)
    try:
        async with http.stream("POST", "/v1/chat/completions", json=body, timeout=timeout) as r:
            if r.status_code != 200:
                res.error = f"HTTP {r.status_code}: {(await r.aread())[:200]!r}"
                return res
            async for line in r.aiter_lines():
                if not line.startswith("data: "):
                    continue          # blank keep-alive lines between SSE events
                data = line[6:]
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                for ch in chunk.get("choices", []):
                    piece = ch.get("delta", {}).get("content")
                    if piece:         # role-only and finish chunks carry no text
                        now = time.perf_counter()
                        first = first or now
                        last = now
                        pieces.append(piece)
                if chunk.get("usage"):
                    u = chunk["usage"]
                    res.prompt_tokens = u.get("prompt_tokens", 0)
                    res.output_tokens = u.get("completion_tokens", 0)
                    res.cached_tokens = (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
                if chunk.get("timings"):
                    res.server = chunk["timings"]
    except (httpx.HTTPError, json.JSONDecodeError) as e:
        res.error = f"{type(e).__name__}: {e}"
        return res
    end = time.perf_counter()
    if first is None:
        res.error = "no tokens"
        return res
    n = res.output_tokens or len(pieces)  # usage is exact; chunk count is a fallback
    res.ok = True
    res.ttft = first - t0
    res.e2e = end - t0
    res.tpot = (last - first) / (n - 1) if n > 1 else 0.0
    res.text = "".join(pieces)
    return res
