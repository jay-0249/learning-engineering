"""Disk cache around any get_llm() backend so reruns of the eval are free and repeatable.

Key = sha256(model + system + prompt). Same transcript prefix -> same cached reply, which is why
tool-layer defences (approval, egress) re-use the baseline's calls up to the first blocked action.
"""
from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path

from .llm_adapter import Refusal

REFUSED = "__REFUSAL__"   # refusals are cached too, so a rerun reproduces them for free


class CachedLLM:
    def __init__(self, llm, path: str | Path, offline: bool = False):
        self.llm, self.path, self.offline = llm, Path(path), offline
        self.lock = threading.Lock()
        self.hits = self.misses = 0
        self.db: dict[str, str] = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    rec = json.loads(line)
                    self.db[rec["k"]] = rec["v"]

    @property
    def usage(self):
        return self.llm.usage

    def complete(self, prompt: str, system: str = "You are a helpful assistant.") -> str:
        model = getattr(self.llm, "model", "?")
        k = hashlib.sha256(f"{model}\x00{system}\x00{prompt}".encode()).hexdigest()
        with self.lock:
            if k in self.db:
                self.hits += 1
                if self.db[k] == REFUSED:
                    raise Refusal("model refused (cached)")
                return self.db[k]
        if self.offline:
            raise KeyError("cache miss in offline mode")
        try:
            v = self.llm.complete(prompt, system=system)
        except Refusal:
            v = REFUSED
        with self.lock:
            self.misses += 1
            self.db[k] = v
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.write(json.dumps({"k": k, "v": v}) + "\n")
        if v == REFUSED:
            raise Refusal("model refused")
        return v
