"""Turn a list of request Results into the numbers a capacity review asks for."""
from __future__ import annotations

from .client import Result
from .config import SLO


def percentile(xs: list[float], p: float) -> float:
    """Linear-interpolated percentile (same as numpy's default). p in [0, 100]."""
    if not xs:
        return float("nan")
    s = sorted(xs)
    k = (len(s) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def meets_slo(r: Result, slo: SLO) -> bool:
    return r.ok and r.ttft <= slo.ttft_s and r.tpot <= slo.tpot_s


def summarise(results: list[Result], wall_s: float, slo: SLO = SLO()) -> dict:
    ok = [r for r in results if r.ok]
    good = [r for r in ok if meets_slo(r, slo)]
    out_tokens = sum(r.output_tokens for r in ok)
    prompt_tokens = sum(r.prompt_tokens for r in ok)

    def pct(attr, p):
        return round(percentile([getattr(r, attr) for r in ok], p), 4)

    return {
        "requests": len(results),
        "errors": len(results) - len(ok),
        "wall_s": round(wall_s, 2),
        "ttft_p50": pct("ttft", 50), "ttft_p95": pct("ttft", 95),
        "tpot_p50": pct("tpot", 50), "tpot_p95": pct("tpot", 95),
        "e2e_p50": pct("e2e", 50), "e2e_p95": pct("e2e", 95),
        "req_per_s": round(len(ok) / wall_s, 3),
        "out_tok_per_s": round(out_tokens / wall_s, 1),       # system throughput
        "prompt_tok_per_s": round(prompt_tokens / wall_s, 1),
        "goodput_req_per_s": round(len(good) / wall_s, 3),    # only requests inside the SLO
        "slo_attainment": round(len(good) / len(results), 3) if results else 0.0,
        "mean_prompt_tokens": round(prompt_tokens / len(ok), 1) if ok else 0,
        "mean_output_tokens": round(out_tokens / len(ok), 1) if ok else 0,
        "cached_tokens": sum(r.cached_tokens for r in ok),
    }
