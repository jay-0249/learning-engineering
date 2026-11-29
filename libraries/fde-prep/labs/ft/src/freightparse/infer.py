"""Batched greedy generation with a local HF model (optionally + a LoRA adapter)."""
from __future__ import annotations

import os
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .prompts import messages

# On a shared 4-vCPU box, 4 torch threads were 50x SLOWER than 2 (stragglers stall every op).
torch.set_num_threads(int(os.environ.get("FT_THREADS", "2")))


class Extractor:
    def __init__(self, model_id: str, adapter: str | None = None, merge: bool = True):
        self.tok = AutoTokenizer.from_pretrained(adapter or model_id)
        self.tok.padding_side = "left"  # decoder-only batching: pad on the left
        model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32)
        if adapter:
            from peft import PeftModel
            model = PeftModel.from_pretrained(model, adapter)
            if merge:
                model = model.merge_and_unload()  # fold B@A into W: zero adapter overhead
        self.model = model.eval()

    @torch.inference_mode()
    def generate(self, texts: list[str], mode: str, batch_size: int = 8,
                 max_new_tokens: int = 120) -> tuple[list[str], dict]:
        outs, t0, new_tokens = [], time.time(), 0
        for i in range(0, len(texts), batch_size):
            chats = [messages(t, mode) for t in texts[i:i + batch_size]]
            enc = self.tok.apply_chat_template(chats, add_generation_prompt=True, padding=True,
                                               return_tensors="pt", return_dict=True)
            gen = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                      pad_token_id=self.tok.pad_token_id)
            tail = gen[:, enc["input_ids"].shape[1]:]
            new_tokens += int((tail != self.tok.pad_token_id).sum())
            outs += self.tok.batch_decode(tail, skip_special_tokens=True)
        dt = time.time() - t0
        return outs, {"seconds": round(dt, 1), "per_example_s": round(dt / max(1, len(texts)), 2),
                      "new_tokens": new_tokens}
