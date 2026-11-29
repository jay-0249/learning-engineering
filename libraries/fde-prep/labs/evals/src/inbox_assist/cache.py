"""Disk cache in front of get_llm(): identical (stage, system, prompt, sample) never pays twice.

Every entry records what it cost the first time, so `scripts/09_cost_report.py` can say exactly
what each eval stage spent, while reruns cost $0.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .llm_adapter import get_llm

ROOT = Path(__file__).resolve().parents[2]
CACHE_PATH = Path(os.environ.get("LLM_CACHE", ROOT / "data" / "cache" / "llm_cache.json"))


class CachedLLM:
    def __init__(self, stage: str, path: Path = CACHE_PATH, factory=get_llm, offline: bool | None = None):
        self.stage, self.path, self.factory = stage, Path(path), factory
        # offline=True (CI): a cache miss is an error instead of a paid call
        self.offline = os.environ.get("EVAL_OFFLINE") == "1" if offline is None else offline
        self._lock = threading.Lock()
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.new_calls, self.new_cost, self.hits = 0, 0.0, 0

    @staticmethod
    def key(stage: str, system: str, prompt: str, sample: int = 0) -> str:
        raw = json.dumps([stage, system, prompt, sample], ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()[:24]

    def complete(self, prompt: str, system: str, sample: int = 0) -> str:
        k = self.key(self.stage, system, prompt, sample)
        with self._lock:
            if k in self.data:
                self.hits += 1
                return self.data[k]["text"]
        if self.offline:
            raise KeyError(f"cache miss in offline mode (stage={self.stage}, key={k})")
        llm = self.factory()  # fresh client per call -> its usage is this call's usage
        text = llm.complete(prompt, system=system)
        cost = getattr(llm.usage, "cost_usd", 0.0)
        with self._lock:
            self.data[k] = {"stage": self.stage, "text": text, "cost_usd": cost,
                            "seconds": round(getattr(llm.usage, "seconds", 0.0), 2)}
            self.new_calls += 1
            self.new_cost += cost
            self.save()
            # append-only spend log: the true bill, even if a cache entry is ever lost
            with open(self.path.with_name("spend_log.jsonl"), "a") as f:
                f.write(json.dumps({"stage": self.stage, "key": k, "cost_usd": cost}) + "\n")
        return text

    def save(self) -> None:
        """Merge-then-write under an exclusive file lock.

        Bug we hit: two scripts running at once each loaded the cache, then each wrote its own
        whole dict back, so the last writer silently deleted the other's paid-for entries.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if self.path.exists():
                on_disk = json.loads(self.path.read_text())
                on_disk.update(self.data)
                self.data = on_disk
            tmp = self.path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps(self.data, indent=0, ensure_ascii=False))
            tmp.replace(self.path)

    def map(self, fn, items, workers: int = 6):
        """Run fn(item) over items in parallel threads (each fn calls self.complete)."""
        with ThreadPoolExecutor(workers) as ex:
            return list(ex.map(fn, items))

    def report(self) -> str:
        return (f"[llm:{self.stage}] cache hits={self.hits} new calls={self.new_calls} "
                f"new cost=${self.new_cost:.4f}")
