"""Merge the LoRA adapter into the base weights, save a standalone model, serve it with a
transformers pipeline and measure latency (single request, p50/p95) and batched throughput.

  uv run python scripts/export_and_serve.py --adapter runs/lora_r16
"""
import argparse
import json
import os
import statistics
import time
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

from freightparse.dataset import load
from freightparse.prompts import messages
from freightparse.schema import parse

torch.set_num_threads(int(os.environ.get("FT_THREADS", "2")))
MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"


def dir_mb(p: Path) -> float:
    return round(sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e6, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--n", type=int, default=30)
    a = ap.parse_args()
    out_dir = Path(a.adapter + "-merged")

    base = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    merged = PeftModel.from_pretrained(base, a.adapter).merge_and_unload()
    merged.save_pretrained(out_dir)                      # safetensors, no PEFT needed to load
    tok = AutoTokenizer.from_pretrained(a.adapter)
    tok.save_pretrained(out_dir)
    # adapter weights only (the run folder also holds a checkpoint with optimiser state)
    sizes = {"adapter_mb": round(Path(a.adapter, "adapter_model.safetensors").stat().st_size / 1e6, 1),
             "merged_mb": dir_mb(out_dir)}

    gen = pipeline("text-generation", model=str(out_dir), dtype=torch.float32)
    texts = [r["message"] for r in load(Path("data/test_ood.jsonl"))[: a.n]]
    gen(messages(texts[0], "tuned"), max_new_tokens=120, do_sample=False)   # warm-up
    lat, ok = [], 0
    for t in texts:                                       # one request at a time = interactive API
        t0 = time.perf_counter()
        out = gen(messages(t, "tuned"), max_new_tokens=120, do_sample=False)
        lat.append(time.perf_counter() - t0)
        ok += parse(out[0]["generated_text"][-1]["content"])[1] == "ok"
    lat.sort()
    gen.tokenizer.padding_side = "left"
    t0 = time.perf_counter()                              # batched = offline backlog processing
    gen([messages(t, "tuned") for t in texts], max_new_tokens=120, do_sample=False, batch_size=8)
    batch_s = time.perf_counter() - t0
    res = sizes | {"threads": torch.get_num_threads(), "n": len(texts),
                   "single_p50_s": round(statistics.median(lat), 2),
                   "single_p95_s": round(lat[int(0.95 * len(lat)) - 1], 2),
                   "batched_per_msg_s": round(batch_s / len(texts), 2),
                   "msgs_per_hour_batched": int(3600 * len(texts) / batch_s),
                   "json_valid_single": f"{ok}/{len(texts)}"}
    Path("results/serve.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
