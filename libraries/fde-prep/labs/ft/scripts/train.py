"""LoRA SFT on CPU with TRL. Writes runs/<name>/ (adapter) and results/train_<name>.json (loss curve).

  uv run python scripts/train.py --name lora_r16                 # default recipe
  uv run python scripts/train.py --name lr2e-5 --lr 2e-5         # the "full-FT learning rate" mistake
"""
import argparse
import json
import os
import time
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

from freightparse.dataset import load, to_trl

torch.set_num_threads(int(os.environ.get("FT_THREADS", "2")))
MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--train_limit", type=int)
    ap.add_argument("--bf16", action="store_true", help="bf16 autocast (fast on CPUs with AMX/AVX-512 BF16)")
    a = ap.parse_args()

    train = load(Path("data/train.jsonl"))[: a.train_limit]
    val = load(Path("data/val.jsonl"))
    ds_train = Dataset.from_list([to_trl(r) for r in train])
    ds_val = Dataset.from_list([to_trl(r) for r in val])

    peft_config = LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05,
                             target_modules="all-linear", task_type="CAUSAL_LM")
    args = SFTConfig(
        output_dir=f"runs/{a.name}",
        learning_rate=a.lr, num_train_epochs=a.epochs,
        per_device_train_batch_size=8, gradient_accumulation_steps=1,
        lr_scheduler_type="cosine", warmup_steps=0.05,   # a float < 1 = fraction of total steps
        max_length=384, logging_steps=4,
        eval_strategy="steps", eval_steps=16, per_device_eval_batch_size=8,
        # checkpoint every 16 steps: our first runs died at step 48/64 when the machine restarted
        save_strategy="steps", save_steps=16, save_total_limit=1, report_to="none", seed=42,
        bf16=a.bf16,
        use_cpu=True, dataloader_num_workers=0,
        model_init_kwargs={"dtype": torch.float32},
    )
    trainer = SFTTrainer(model=a.model, args=args, train_dataset=ds_train, eval_dataset=ds_val,
                         peft_config=peft_config)
    trainable, total = trainer.model.get_nb_trainable_parameters()
    t0 = time.time()
    ckpts = sorted(Path(f"runs/{a.name}").glob("checkpoint-*"))
    trainer.train(resume_from_checkpoint=str(ckpts[-1]) if ckpts else None)
    secs = time.time() - t0
    trainer.save_model(f"runs/{a.name}")  # adapter only (a few MB), plus tokenizer
    hist = trainer.state.log_history
    out = {"name": a.name, "lr": a.lr, "bf16": a.bf16, "threads": torch.get_num_threads(), "rank": a.rank, "epochs": a.epochs, "n_train": len(train),
           "trainable_params": trainable, "total_params": total,
           "train_seconds": round(secs, 1), "steps": trainer.state.global_step,
           "loss": [(h["step"], round(float(h["loss"]), 4)) for h in hist if "loss" in h],
           "eval_loss": [(h["step"], round(float(h["eval_loss"]), 4)) for h in hist if "eval_loss" in h],
           "token_acc": [(h["step"], round(float(h["mean_token_accuracy"]), 4))
                         for h in hist if "mean_token_accuracy" in h]}
    Path(f"results/train_{a.name}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("trainable_params", "total_params", "train_seconds", "steps")}))
    print("loss", out["loss"]); print("eval_loss", out["eval_loss"])


if __name__ == "__main__":
    main()
