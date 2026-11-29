"""Disk cache in front of any get_llm() backend, so reruns of evals cost nothing.

Key = sha256(model, system, prompt). Spend is tracked per RUN in a ledger (record_run), not per
call: with 4 threads sharing one adapter, "cost after - cost before" around a call also counts the
other threads' calls. Our first version did that and reported $0.227 for a $0.073 run.
"""
from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path

from .llm_adapter import get_llm

CACHE = Path(__file__).resolve().parents[2] / ".cache" / "llm.json"
LEDGER = Path(__file__).resolve().parents[2] / ".cache" / "llm_spend.json"


class CachedLLM:
    def __init__(self, llm=None, path: Path = CACHE):
        self.llm = llm or get_llm()
        self.path = path
        self.lock = threading.Lock()
        self.data = json.loads(path.read_text()) if path.exists() else {}
        self.hits = self.misses = 0

    @property
    def model(self) -> str:
        return getattr(self.llm, "model", "unknown")

    def complete(self, prompt: str, system: str = "You are a helpful assistant.") -> str:
        key = hashlib.sha256(f"{self.model}\x1f{system}\x1f{prompt}".encode()).hexdigest()
        with self.lock:
            if key in self.data:
                self.hits += 1
                return self.data[key]["text"]
        text = self.llm.complete(prompt, system=system)
        with self.lock:
            self.misses += 1
            self.data[key] = {"text": text}
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=0))
        return text

    def record_run(self, tag: str) -> dict:
        """Append this run's real spend (from the adapter's usage counter) to the ledger."""
        runs = json.loads(LEDGER.read_text()) if LEDGER.exists() else []
        run = {"tag": tag, "calls": self.misses, "cache_hits": self.hits,
               "cost_usd": round(getattr(self.llm.usage, "cost_usd", 0.0), 4)}
        runs.append(run)
        LEDGER.write_text(json.dumps(runs, indent=1))
        return {**run, "ledger_total_usd": round(sum(r["cost_usd"] for r in runs), 4)}
