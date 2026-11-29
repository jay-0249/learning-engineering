"""Did fine-tuning break anything else? Two cheap regression checks, base vs tuned.

1. ARC-Easy (200 questions): log-likelihood multiple choice, no generation, so it is fast.
2. Format bleed: 12 ordinary chat requests. Does the tuned model answer everything in JSON?

  uv run python scripts/general_bench.py --name base
  uv run python scripts/general_bench.py --name lora_r16 --adapter runs/lora_r16
"""
import argparse
import json
import os
from pathlib import Path

import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.set_num_threads(int(os.environ.get("FT_THREADS", "2")))
MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
CHAT = ["What is the capital of Italy?", "Give me two tips for a job interview.",
        "Translate 'good morning' into French.", "What is 15 times 4?",
        "Write one sentence about the sea.", "Name three primary colours.",
        "Why do we have seasons? One sentence.", "Suggest a name for a pet cat.",
        "What does a forklift do?", "How many days are in a leap year?",
        "Summarise: The meeting moved to Friday because the room was booked.",
        "Is a tomato a fruit or a vegetable?"]


@torch.inference_mode()
def arc(model, tok, n=200):
    ds = load_dataset("allenai/ai2_arc", "ARC-Easy", split="test").select(range(n))
    correct = 0
    for q in ds:
        ctx = f"Question: {q['question']}\nAnswer:"
        ctx_ids = tok(ctx, return_tensors="pt").input_ids
        scores = []
        for choice in q["choices"]["text"]:
            ids = tok(ctx + " " + choice, return_tensors="pt").input_ids
            logp = torch.log_softmax(model(ids).logits[0, :-1], -1)
            tgt = ids[0, 1:]
            lp = logp[torch.arange(len(tgt)), tgt][ctx_ids.shape[1] - 1:]
            scores.append(lp.mean().item())            # length-normalised log-likelihood
        correct += q["choices"]["label"][scores.index(max(scores))] == q["answerKey"]
    return correct / n


@torch.inference_mode()
def bleed(model, tok):
    outs = []
    for p in CHAT:
        enc = tok.apply_chat_template([{"role": "user", "content": p}], add_generation_prompt=True,
                                      return_tensors="pt", return_dict=True)
        g = model.generate(**enc, max_new_tokens=40, do_sample=False)
        outs.append(tok.decode(g[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip())
    return outs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--adapter")
    a = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    if a.adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, a.adapter).merge_and_unload()
    model.eval()
    acc = arc(model, tok)
    outs = bleed(model, tok)
    res = {"name": a.name, "arc_easy_acc_200": acc,
           "json_replies_to_chat": sum(o.lstrip().startswith("{") for o in outs), "chat_outputs": outs}
    Path(f"results/general_{a.name}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("name", "arc_easy_acc_200", "json_replies_to_chat")}))
    for p, o in zip(CHAT[:4], outs[:4]):
        print(f"  {p!r} -> {o[:90]!r}")


if __name__ == "__main__":
    main()
