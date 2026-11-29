"""One module per lab. Each starts the server(s) it needs, runs a short experiment,
prints a table and saves results/<name>.json so the lab page shows real numbers."""
from __future__ import annotations

import json
import os
import platform
import time

from ..config import LLAMA_TAG, RESULTS_DIR


def env() -> dict:
    """Context for every result file: noisy neighbours change CPU numbers a lot."""
    return {"when": time.strftime("%Y-%m-%d %H:%M"), "llama_cpp": LLAMA_TAG,
            "cpus": os.cpu_count(), "loadavg_1m": round(os.getloadavg()[0], 2),
            "python": platform.python_version()}


def wait_for_quiet(max_load: float | None = None, max_wait_s: int = 180) -> float:
    """Shared machines lie: wait until the 1-minute load average drops below max_load
    (env QUIET_LOAD, default 5 on 4 CPUs) so neighbours don't swamp the measurement."""
    max_load = max_load or float(os.environ.get("QUIET_LOAD", 5))
    t0 = time.time()
    while os.getloadavg()[0] > max_load and time.time() - t0 < max_wait_s:
        time.sleep(10)
    return round(os.getloadavg()[0], 2)


def save(name: str, data: dict) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / f"{name}.json").write_text(json.dumps({"env": env(), **data}, indent=1))


def table(rows: list[dict], cols: list[str]) -> str:
    w = {c: max(len(c), *(len(str(r.get(c, ""))) for r in rows)) for c in cols}
    line = lambda r: "  ".join(str(r.get(c, "")).rjust(w[c]) for c in cols)  # noqa: E731
    return "\n".join([line({c: c for c in cols})] + [line(r) for r in rows])
