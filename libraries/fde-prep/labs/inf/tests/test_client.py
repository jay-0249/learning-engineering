"""stream_chat against a fake SSE server: no model, no network, controlled timing."""
import asyncio
import json

import httpx

from servekit.client import stream_chat


def sse(*chunks):
    return "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"


def fake_server(body: str, status: int = 200, delay_s: float = 0.0):
    async def handler(request: httpx.Request) -> httpx.Response:
        sent = json.loads(request.content)
        assert sent["stream"] is True and sent["stream_options"] == {"include_usage": True}

        async def stream():
            for part in body.split("\n\n"):
                await asyncio.sleep(delay_s)
                yield (part + "\n\n").encode()
        return httpx.Response(status, content=stream())
    return httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://fake")


def delta(text):
    return {"choices": [{"index": 0, "delta": {"content": text}}]}


BODY = sse({"choices": [{"index": 0, "delta": {"role": "assistant", "content": None}}]},
           delta("Your"), delta(" parcel"), delta(" is"), delta(" at Leeds."),
           {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
           {"choices": [], "usage": {"prompt_tokens": 50, "completion_tokens": 5,
                                     "prompt_tokens_details": {"cached_tokens": 40}},
            "timings": {"prompt_ms": 12.0}})


def run(coro):
    return asyncio.run(coro)


def test_parses_text_usage_and_timings():
    async def go():
        async with fake_server(BODY) as http:
            return await stream_chat(http, [{"role": "user", "content": "hi"}])
    r = run(go())
    assert r.ok and r.text == "Your parcel is at Leeds."
    assert (r.prompt_tokens, r.output_tokens, r.cached_tokens) == (50, 5, 40)
    assert r.server == {"prompt_ms": 12.0}


def test_timing_relationships():
    async def go():
        async with fake_server(BODY, delay_s=0.02) as http:
            return await stream_chat(http, [{"role": "user", "content": "hi"}])
    r = run(go())
    # role chunk carries no text, so TTFT waits for the 2nd event (~2 x 20 ms)
    assert 0.03 < r.ttft < 0.5
    # usage says 5 tokens -> TPOT is spread over 4 gaps
    assert r.tpot > 0.01
    assert r.e2e >= r.ttft + (r.output_tokens - 1) * r.tpot - 1e-6


def test_http_error_is_reported_not_raised():
    async def go():
        async with fake_server('{"error":"busy"}', status=503) as http:
            return await stream_chat(http, [{"role": "user", "content": "hi"}])
    r = run(go())
    assert not r.ok and r.error.startswith("HTTP 503")
