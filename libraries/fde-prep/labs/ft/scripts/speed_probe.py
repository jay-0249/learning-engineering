"""How fast is THIS machine? Matmul GFLOPS per thread count, then one forward+backward step.

  uv run python scripts/speed_probe.py 2      # thread count for the model step
"""
import sys
import time

import torch
from transformers import AutoModelForCausalLM

a, b = torch.randn(2048, 2048), torch.randn(2048, 2048)
for th in (1, 2, 4):
    torch.set_num_threads(th); a @ b
    t0 = time.time()
    for _ in range(5):
        a @ b
    print(th, "threads", round(5 * 2 * 2048 ** 3 / (time.time() - t0) / 1e9, 1), "GFLOPS", flush=True)

torch.set_num_threads(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
m = AutoModelForCausalLM.from_pretrained("HuggingFaceTB/SmolLM2-135M-Instruct", dtype=torch.float32)
x = torch.randint(0, 1000, (4, 256))
for dtype in (torch.float32, torch.bfloat16):
    m = m.to(dtype)
    for _ in range(3):                      # first iteration includes warm-up
        t0 = time.time(); m(input_ids=x, labels=x).loss.backward()
        print(dtype, "fwd+bwd 4x256 tokens", round(time.time() - t0, 2), "s", flush=True)
