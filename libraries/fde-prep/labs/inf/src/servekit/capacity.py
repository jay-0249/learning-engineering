"""Lab 10: capacity plan and cost per 1M tokens for the Parcelwise workload.

Three options, each labelled with where its numbers come from:
  CPU here     MEASURED  per-server goodput from results/sweep-<model>.json
  GPU + vLLM   ESTIMATED roofline model (memory bandwidth + compute), NOT run here
  Hosted API   PRICED    list price per token, no servers

    uv run python -m servekit.capacity [--model 0.5b-q4]
"""
from __future__ import annotations

import argparse
import json
import math

from .config import MODELS, RESULTS_DIR, SLO, Workload
from .kvmath import QWEN25_1_5B, Arch

HOURS_PER_MONTH = 730
RELAXED = SLO(ttft_s=6.0, tpot_s=0.2)   # "typing..." for up to 6 s, 5 tokens/s: a product decision

# Every price/spec below is an ASSUMPTION to replace with your provider's numbers.
ASSUME = {
    "cpu_vm_usd_per_h": 0.17,     # 4 vCPU / 16 GB general-purpose VM, on-demand (typical list price)
    "gpu_usd_per_h": 0.80,        # 1x NVIDIA L4 24 GB cloud instance, on-demand (typical list price)
    "gpu_mem_bw_gbs": 300,        # L4 spec sheet memory bandwidth
    "gpu_bf16_tflops": 121,       # L4 spec sheet dense BF16 (no sparsity)
    "gpu_bw_efficiency": 0.6,     # fraction of peak bandwidth real kernels reach
    "gpu_flops_efficiency": 0.4,  # fraction of peak FLOPs real prefill reaches
    "gpu_batch": 32,              # concurrent sequences (vLLM --max-num-seqs)
    "api_in_usd_per_m": 0.10,     # Claude Haiku 5.5 input, per 1M tokens (Anthropic price list, Nov 2026)
    "api_out_usd_per_m": 0.50,    # Claude Haiku 5.5 output, per 1M tokens
    "headroom": 0.7,              # plan to run servers at <= 70% of measured capacity
    "min_replicas": 2,            # survive one node failure / rolling deploy
}


def monthly_tokens(w: Workload) -> tuple[float, float]:
    reqs = w.requests_per_day * 30
    return reqs * w.prompt_tokens, reqs * w.output_tokens


def replicas_needed(peak_rps: float, per_replica_rps: float, a=ASSUME) -> int:
    if per_replica_rps <= 0:
        return math.inf
    return max(a["min_replicas"], math.ceil(peak_rps / (per_replica_rps * a["headroom"])))


def gpu_roofline(arch: Arch, params_b: float, w: Workload, a=ASSUME) -> dict:
    """Decode step = read all weights once + read every sequence's KV; prefill = 2*P FLOPs/token."""
    weight_bytes = params_b * 1e9 * 2                      # bf16
    ctx = w.prompt_tokens + w.output_tokens / 2            # average context during decode
    kv_bytes = a["gpu_batch"] * ctx * arch.kv_bytes_per_token()
    bw = a["gpu_mem_bw_gbs"] * 1e9 * a["gpu_bw_efficiency"]
    step_s = (weight_bytes + kv_bytes) / bw
    decode_tok_s = a["gpu_batch"] / step_s
    uncached = w.prompt_tokens - w.shared_prefix_tokens   # prefix caching on (vLLM default)
    prefill_s = 2 * params_b * 1e9 * uncached / (a["gpu_bf16_tflops"] * 1e12 * a["gpu_flops_efficiency"])
    # each request needs output_tokens decode slots and a prefill; decode dominates
    rps = decode_tok_s / w.output_tokens / (1 + prefill_s / (w.output_tokens * step_s))
    return {"tpot_s": round(step_s, 4), "decode_tok_s": round(decode_tok_s),
            "prefill_s": round(prefill_s, 4), "rps": round(rps, 2),
            "ttft_est_s": round(prefill_s + step_s, 3)}


def rescore(row: dict, slo: SLO) -> dict:
    """Goodput and SLO attainment of one sweep level under a (possibly different) SLO."""
    reqs = row.get("per_request")
    if not reqs:
        return row
    good = sum(ok and t <= slo.ttft_s and p <= slo.tpot_s for t, p, ok in reqs)
    return {**row, "goodput_req_per_s": round(good / row["wall_s"], 3),
            "slo_attainment": round(good / len(reqs), 3)}


def plan(sweep: dict | None, w: Workload = Workload(), a=ASSUME, slo: SLO = SLO()) -> dict:
    tin, tout = monthly_tokens(w)
    total_m = (tin + tout) / 1e6
    rows = []

    # CPU here (measured)
    if sweep:
        rows_s = [rescore(r, slo) for r in sweep["rows"]]
        ok = [r for r in rows_s if r["slo_attainment"] >= 0.95]
        best = max(ok, key=lambda r: r["goodput_req_per_s"]) if ok else None
        per = best["goodput_req_per_s"] if best else 0.0
        n = replicas_needed(w.peak_rps, per, a)
        cost = n * a["cpu_vm_usd_per_h"] * HOURS_PER_MONTH if per else math.inf
        rows.append({"option": f"CPU llama.cpp {sweep['model']} (MEASURED)",
                     "per_replica_rps": per,
                     "at_concurrency": best["concurrency"] if best else None,
                     "replicas": n, "usd_month": round(cost) if per else None,
                     "usd_per_m_tokens": round(cost / total_m, 2) if per else None})
    # GPU + vLLM (estimated)
    g = gpu_roofline(QWEN25_1_5B, 1.54, w, a)
    n = replicas_needed(w.peak_rps, g["rps"], a)
    cost = n * a["gpu_usd_per_h"] * HOURS_PER_MONTH
    rows.append({"option": "1x L4 vLLM Qwen2.5-1.5B bf16 (ESTIMATED, not run)",
                 "per_replica_rps": g["rps"], "at_concurrency": a["gpu_batch"],
                 "replicas": n, "usd_month": round(cost),
                 "usd_per_m_tokens": round(cost / total_m, 2), "roofline": g})
    # Hosted API (priced)
    api = tin / 1e6 * a["api_in_usd_per_m"] + tout / 1e6 * a["api_out_usd_per_m"]
    rows.append({"option": "Hosted API, Claude Haiku 5.5 (PRICED)", "per_replica_rps": None,
                 "at_concurrency": None, "replicas": 0, "usd_month": round(api),
                 "usd_per_m_tokens": round(api / total_m, 2)})
    return {"workload": {"requests_per_day": w.requests_per_day, "peak_rps": round(w.peak_rps, 2),
                         "prompt_tokens": w.prompt_tokens, "output_tokens": w.output_tokens,
                         "monthly_input_m": round(tin / 1e6), "monthly_output_m": round(tout / 1e6)},
            "slo": {"ttft_s": slo.ttft_s, "tpot_s": slo.tpot_s}, "assumptions": a, "rows": rows}


def implied_cpu_bandwidth(decode_tok_s: float, model_key: str) -> float:
    """Sanity check of the roofline on hardware we DID measure: GB/s implied by decode speed."""
    return decode_tok_s * MODELS[model_key].size / 1e9


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="0.5b-q4")
    args = ap.parse_args()
    path = RESULTS_DIR / f"sweep-{args.model}.json"
    sweep = json.loads(path.read_text()) if path.exists() else None
    p = plan(sweep)
    relaxed = plan(sweep, slo=RELAXED)
    print(json.dumps(p["workload"]))
    for name, q in [(f"strict SLO {SLO()}", p), (f"relaxed SLO {RELAXED}", relaxed)]:
        print(name)
        for r in q["rows"]:
            print(f"  {r['option']:52} per-replica {r['per_replica_rps']!s:>6} rps "
                  f"(c={r['at_concurrency']})  replicas {r['replicas']!s:>3}  "
                  f"${r['usd_month']!s:>6}/month  ${r['usd_per_m_tokens']}/1M tokens")
    print("GPU roofline:", p["rows"][-2]["roofline"])
    p["relaxed"] = relaxed
    q = RESULTS_DIR / "quant.json"
    if q.exists():
        for r in json.loads(q.read_text())["rows"]:
            print(f"implied CPU bandwidth {r['model']}: "
                  f"{implied_cpu_bandwidth(r['decode_tok_per_s'], r['model']):.1f} GB/s")
    (RESULTS_DIR / "capacity.json").write_text(json.dumps(p, indent=1))


if __name__ == "__main__":
    main()
