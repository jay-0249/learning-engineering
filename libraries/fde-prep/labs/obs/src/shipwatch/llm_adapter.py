"""One tiny interface over three ways to call an LLM.

    llm = get_llm()            # picks a backend from env vars
    text = llm.complete(prompt, system="...")

Backends:
  - AnthropicLLM   : needs ANTHROPIC_API_KEY (pip install anthropic)
  - OpenAICompatLLM: any OpenAI-compatible server (Ollama, llama.cpp, vLLM, LM Studio),
                     set LLM_BASE_URL e.g. http://localhost:11434/v1 and LLM_MODEL
  - ClaudeCLI      : uses your logged-in Claude Code (`claude -p`), no API key needed.
                     Good for learning on a Claude plan; not for production traffic.
Choose explicitly with LLM_BACKEND=anthropic|openai|claude-cli.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import dataclass, field


@dataclass
class Usage:
    calls: int = 0
    cost_usd: float = 0.0
    seconds: float = 0.0
    log: list = field(default_factory=list)
    # shipwatch addition: details of the most recent call, so telemetry can record
    # gen_ai.response.model, token usage and finish reason on the inference span.
    last: dict = field(default_factory=dict)


class ClaudeCLI:
    def __init__(self, model: str | None = None):
        self.model = model or os.environ.get("LLM_MODEL", "haiku")
        self.usage = Usage()

    def complete(self, prompt: str, system: str = "You are a helpful assistant.",
                 max_retries: int = 2) -> str:
        cmd = ["claude", "-p", prompt, "--model", self.model, "--system-prompt", system,
               "--tools", "", "--output-format", "json", "--no-session-persistence"]
        for attempt in range(max_retries + 1):
            t0 = time.time()
            r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                               timeout=180)
            try:
                d = json.loads(r.stdout)
                self.usage.calls += 1
                self.usage.cost_usd += float(d.get("total_cost_usd") or 0)
                self.usage.seconds += time.time() - t0
                if not d.get("is_error"):
                    u = d.get("usage") or {}
                    self.usage.last = {
                        "response_model": next(iter(d.get("modelUsage") or {}), self.model),
                        "response_id": d.get("uuid"),
                        "input_tokens": int(u.get("input_tokens", 0)),
                        "output_tokens": int(u.get("output_tokens", 0)),
                        "cache_read_input_tokens": int(u.get("cache_read_input_tokens", 0)),
                        "cache_write_input_tokens": int(u.get("cache_creation_input_tokens", 0)),
                        "cache_write_1h_input_tokens": int((u.get("cache_creation") or {})
                                                           .get("ephemeral_1h_input_tokens", 0)),
                        "finish_reason": d.get("stop_reason") or "end_turn",
                        "provider_cost_usd": float(d.get("total_cost_usd") or 0),
                    }
                    return d.get("result", "")
            except json.JSONDecodeError:
                pass
            time.sleep(2 ** attempt)
        raise RuntimeError(f"claude -p failed: {r.stderr[:300]}")


class AnthropicLLM:
    def __init__(self, model: str | None = None):
        import anthropic
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("LLM_MODEL", "claude-haiku-5-5")
        self.usage = Usage()

    def complete(self, prompt: str, system: str = "You are a helpful assistant.") -> str:
        t0 = time.time()
        msg = self.client.messages.create(model=self.model, max_tokens=1024, system=system,
                                          messages=[{"role": "user", "content": prompt}])
        self.usage.calls += 1
        self.usage.seconds += time.time() - t0
        return "".join(b.text for b in msg.content if b.type == "text")


class OpenAICompatLLM:
    def __init__(self, base_url: str | None = None, model: str | None = None):
        import httpx
        self.base = (base_url or os.environ["LLM_BASE_URL"]).rstrip("/")
        self.model = model or os.environ.get("LLM_MODEL", "local")
        self.http = httpx.Client(timeout=300)
        self.usage = Usage()

    def complete(self, prompt: str, system: str = "You are a helpful assistant.") -> str:
        t0 = time.time()
        r = self.http.post(f"{self.base}/chat/completions", json={
            "model": self.model, "temperature": 0,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
        r.raise_for_status()
        self.usage.calls += 1
        self.usage.seconds += time.time() - t0
        return r.json()["choices"][0]["message"]["content"]


def get_llm():
    backend = os.environ.get("LLM_BACKEND")
    if backend == "anthropic" or (not backend and os.environ.get("ANTHROPIC_API_KEY")):
        return AnthropicLLM()
    if backend == "openai" or (not backend and os.environ.get("LLM_BASE_URL")):
        return OpenAICompatLLM()
    return ClaudeCLI()
