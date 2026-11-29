"""LLM backends the assistant can use, all with the adapter's interface:
    .model, .complete(prompt, system) -> str, .usage.last (dict for the last call)

FakeLLM  : deterministic, offline, with simulated latency/faults for load runs and tests.
CachedLLM: wraps get_llm() and stores answers on disk so reruns cost nothing.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re

from .llm_adapter import Usage, get_llm


class LLMError(Exception):
    def __init__(self, error_type: str):
        super().__init__(error_type)
        self.error_type = error_type


def _between(text: str, tag: str) -> str:
    m = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.S)
    return m.group(1) if m else ""


class FakeLLM:
    """Pretends to be Haiku. Only reads inside <question>/<tool_results> tags, never the
    instructions (a fake that keyword-matches the whole prompt matches its own tool list)."""

    def __init__(self, clock=None, seed: int = 7, fault=None):
        self.model = "fake-haiku"
        self.provider = "shipwatch.fake"
        self.usage = Usage()
        self.clock, self.rng, self.fault = clock, random.Random(seed), fault

    def _simulate(self, median_s: float):
        if self.clock is None:
            return
        err_rate, slow = self.fault(self.clock.now_ns()) if self.fault else (0.0, 1.0)
        latency = median_s * slow * math.exp(self.rng.gauss(0, 0.45))
        if self.rng.random() < err_rate:
            kind = self.rng.choice(["429", "timeout", "overloaded"])
            self.clock.advance(30.0 if kind == "timeout" else latency * 0.3)
            raise LLMError(kind)
        self.clock.advance(latency)

    def complete(self, prompt: str, system: str = "") -> str:
        if "PLANNER" in system:
            self._simulate(0.9)
            q = _between(prompt, "question")
            ids = re.findall(r"KF\d{8}", q.upper())
            calls = [{"name": "track_shipment", "arguments": {"tracking_id": i}} for i in ids]
            for code in re.findall(r"\b(GBFXT|NLRTM|GBLGP|SGSIN|CNSHA|USLAX)\b", q.upper()):
                calls.append({"name": "port_status", "arguments": {"port_code": code}})
            if ids and re.search(r"ticket|complain|claim|damaged|not received|never arrived", q, re.I):
                calls.append({"name": "open_ticket",
                              "arguments": {"tracking_id": ids[0], "reason": q.strip()[:120]}})
            text = json.dumps({"tool_calls": calls})
        elif "ANSWERER" in system:
            self._simulate(1.6)
            results = json.loads(_between(prompt, "tool_results") or "[]")
            parts = []
            for r in results:
                o = r.get("output") or {}
                if "error" in r:
                    parts.append(f"I could not complete {r['name']} ({r['error']}).")
                elif r["name"] == "track_shipment":
                    parts.append(f"Shipment {o['tracking_id']} is {o['status'].replace('_', ' ')}; "
                                 f"last scan {o['last_scan']}, ETA {o['eta']}.")
                elif r["name"] == "port_status":
                    parts.append(f"{o['name']} congestion is {o['congestion']} "
                                 f"(about {o['avg_wait_hours']} h wait).")
                elif r["name"] == "open_ticket":
                    parts.append(f"I opened ticket {o['ticket_id']}; support replies within 4 hours.")
            text = " ".join(parts) or "Please share your KF tracking number so I can check."
        else:
            text = json.dumps({"score": 1.0, "label": "grounded", "reason": "fake judge"})
        self.usage.calls += 1
        self.usage.last = {"response_model": "fake-haiku", "response_id": f"fake-{self.usage.calls}",
                           "input_tokens": (len(system) + len(prompt)) // 4,
                           "output_tokens": max(1, len(text) // 4), "finish_reason": "end_turn"}
        return text


class CachedLLM:
    def __init__(self, inner=None, path: str = ".cache/llm.json"):
        self.inner = inner or get_llm()
        self.model = getattr(self.inner, "model", "unknown")
        self.provider = getattr(self.inner, "provider", "anthropic")
        self.usage = Usage()
        self.path = path
        self.db = json.load(open(path)) if os.path.exists(path) else {}

    def complete(self, prompt: str, system: str = "") -> str:
        key = hashlib.sha256(f"{self.model}|{system}|{prompt}".encode()).hexdigest()
        if key in self.db:
            hit = self.db[key]
            self.usage.last = {**hit["last"], "cache_hit": True}
            return hit["text"]
        text = self.inner.complete(prompt, system=system)
        last = dict(self.inner.usage.last)
        self.db[key] = {"text": text, "last": last}
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        json.dump(self.db, open(self.path, "w"), indent=1)
        self.usage.calls += 1
        self.usage.cost_usd += last.get("provider_cost_usd", 0.0)
        self.usage.last = {**last, "cache_hit": False}
        return text
