# FreightParse: LoRA fine-tuning a 135M model on CPU (Kestrel Freight)

Kestrel Freight (fictional UK road-freight firm) receives booking-desk messages: new pickups,
reschedules, address changes, tracking requests, damage reports. FreightParse turns each one into
strict JSON (9 fields) for the booking system. We fine-tune `HuggingFaceTB/SmolLM2-135M-Instruct`
with LoRA (TRL + PEFT) on CPU and compare it with prompting the base model and a frontier model.

## Setup (one command)

    uv sync            # Python 3.12/3.13; CPU-only torch wheel from the PyTorch index

## Run the whole pipeline

    uv run pytest -q                                              # offline tests, no model, no LLM
    uv run python scripts/generate_data.py 40                     # LLM writes messages for code-sampled labels (cached)
    uv run python scripts/build_splits.py                         # filter, dedup, split by persona, leakage audit
    uv run python scripts/spot_check.py                           # human reads 24 random rows
    uv run python scripts/inspect_masking.py                      # what the loss is computed on
    uv run python scripts/evaluate.py --name base_zero --mode zero
    uv run python scripts/evaluate.py --name base_few  --mode few
    uv run python scripts/frontier_baseline.py && uv run python scripts/score.py frontier
    uv run python scripts/train.py --name lora_r16                # ~minutes on 2 CPU threads
    uv run python scripts/evaluate.py --name lora_r16 --mode tuned --adapter runs/lora_r16
    uv run python scripts/train.py --name lora_r16_e5 --epochs 5  # Lab 7 runs: also --lr 2e-5, --rank 4
    uv run python scripts/evaluate.py --name lora_r16_e5 --mode tuned --adapter runs/lora_r16_e5
    uv run python scripts/compare.py base_few lora_r16            # paired bootstrap
    uv run python scripts/error_analysis.py lora_r16_e5           # where it fails
    uv run python scripts/format_ladder.py lr2e-5 lora_r4 lora_r16 lora_r16_e5
    uv run python scripts/recheck_truncated.py                    # was the baseline's token cap fair?
    uv run python scripts/frontier_baseline.py test_hard          # 12 hand-written hard cases
    uv run python scripts/evaluate.py --name lora_r16_e5_hard --mode tuned --adapter runs/lora_r16_e5 --splits test_hard
    uv run python scripts/general_bench.py --name lora_r16_e5 --adapter runs/lora_r16_e5
    uv run python scripts/export_and_serve.py --adapter runs/lora_r16_e5
    uv run python scripts/cost_model.py

Every LLM call is cached under `data/llm_cache/`, so reruns are free. Set `FT_THREADS` to change the
torch thread count (default 2: on a shared box, 4 threads was 50x slower; see the lab).

LLM backend: `src/freightparse/llm_adapter.py` (`get_llm()`): logged-in Claude CLI by default,
or `ANTHROPIC_API_KEY`, or any OpenAI-compatible server via `LLM_BASE_URL`.

## Layout

    src/freightparse/  schema.py (contract)  metrics.py (F1, CIs)  datagen.py  dataset.py
                       prompts.py  infer.py  llm_adapter.py
    scripts/           one script per lab step
    data/              generated splits (train/val/test_iid/test_ood) + LLM cache
    results/           every number quoted in the lab (metrics_*.json, train_*.json, ...)

## Headline results (25-26 Nov 2026, shared 4-vCPU box)

| System | micro-F1 (184 held-out) | exact | JSON valid |
|---|---|---|---|
| SmolLM2-135M zero-shot | 0.000 | 0.000 | 0.000 |
| SmolLM2-135M 2-shot | 0.511 | 0.114 | 0.647 |
| LoRA r16, 2 epochs | 0.723 | 0.212 | 0.761 |
| LoRA r16, 5 epochs | 0.921 | 0.641 | 0.940 |
| Claude Haiku 5.5 zero-shot | 0.998 | 0.984 | 1.000 |

Build tooling: `build_lab.py` (+ `lab67.py`, `lab10.py`, `make_extra.py`) renders the lab page from these files.
