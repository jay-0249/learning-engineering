"""Start and stop a llama-server process for an experiment, and read what it reports.

    with LlamaServer("0.5b-q4", parallel=4, ctx=8192) as srv:
        print(srv.base_url, srv.rss_mib(), srv.kv_mib())
"""
from __future__ import annotations

import ctypes
import os
import re
import signal
import subprocess
import time
from pathlib import Path

import httpx
import psutil

from .config import LLAMA_SERVER, MODELS, RESULTS_DIR


def _die_with_parent() -> None:
    """Linux: SIGTERM the server if the Python parent dies (no orphaned servers)."""
    ctypes.CDLL("libc.so.6").prctl(1, signal.SIGTERM)  # 1 = PR_SET_PDEATHSIG


class LlamaServer:
    def __init__(self, model: str = "0.5b-q4", *, port: int = 8088, parallel: int = 4,
                 ctx: int = 8192, threads: int | None = None, extra: list[str] | None = None,
                 log_name: str | None = None):
        # Threads: 1 by default. On this shared 4-vCPU VM (load 9-20 from neighbours) one
        # thread decoded 8.6 tok/s while two managed 1-3 and four 0.24. Set LLAMA_THREADS
        # to your free physical cores on a dedicated machine.
        threads = threads or int(os.environ.get("LLAMA_THREADS", 1))
        self.model = MODELS[model]
        self.port = port
        self.args = [
            str(LLAMA_SERVER), "-m", str(self.model.path),
            "--host", "127.0.0.1", "--port", str(port),
            "-c", str(ctx),            # TOTAL KV-cache tokens; split per slot (c / np)
            "-np", str(parallel),      # slots = max requests decoded together
            "-t", str(threads),
            "--metrics",               # Prometheus /metrics
            "--no-webui",
            "-lv", "4",                # info+trace: prints the KV-cache allocation line
            "-a", model,               # model id echoed by /v1/models
            *(extra or []),
        ]
        logs = RESULTS_DIR / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        self.log_path: Path = logs / (log_name or f"server-{model}-np{parallel}-c{ctx}.log")
        self.proc: subprocess.Popen | None = None
        # with --api-key, /metrics and /slots need the key too (only /health is public)
        key = (extra or [])[(extra or []).index("--api-key") + 1] if "--api-key" in (extra or []) else None
        self.headers = {"Authorization": f"Bearer {key}"} if key else {}

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self, timeout: float = 120) -> "LlamaServer":
        self._log = open(self.log_path, "w")
        self.proc = subprocess.Popen(self.args, stdout=self._log, stderr=subprocess.STDOUT,
                                     preexec_fn=_die_with_parent)
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"llama-server exited; see {self.log_path}")
            try:
                if httpx.get(f"{self.base_url}/health", timeout=2).status_code == 200:
                    return self
            except httpx.HTTPError:
                pass  # 503 while loading, or not listening yet
            time.sleep(0.25)
        self.stop()
        raise TimeoutError("llama-server did not become healthy")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        if getattr(self, "_log", None):
            self._log.close()

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()

    # --- what the server tells us -------------------------------------------------
    def rss_mib(self) -> float:
        """Resident memory of the server process (model pages touched + KV + buffers)."""
        return psutil.Process(self.proc.pid).memory_info().rss / 2**20

    def log_text(self) -> str:
        self._log.flush()
        return self.log_path.read_text(errors="replace")

    def kv_mib(self) -> float | None:
        """KV-cache size llama.cpp allocated, parsed from its startup log."""
        m = re.findall(r"KV buffer size\s*=\s*([\d.]+) MiB", self.log_text())
        return sum(float(x) for x in m) if m else None

    def props(self) -> dict:
        return httpx.get(f"{self.base_url}/props", timeout=5, headers=self.headers).json()

    def slots(self) -> list[dict]:
        return httpx.get(f"{self.base_url}/slots", timeout=5, headers=self.headers).json()

    def metrics(self) -> dict[str, float]:
        out = {}
        for line in httpx.get(f"{self.base_url}/metrics", timeout=5, headers=self.headers).text.splitlines():
            if line and not line.startswith("#"):
                k, _, v = line.rpartition(" ")
                out[k] = float(v)
        return out
