"""KV-cache sizing from first principles, using the model's own GGUF metadata.

bytes per token = 2 (K and V) x layers x kv_heads x head_dim x bytes per element
KV total        = bytes per token x context tokens (all slots together)
"""
from __future__ import annotations

from dataclasses import dataclass

BYTES = {"f32": 4.0, "f16": 2.0, "bf16": 2.0, "q8_0": 34 / 32, "q4_0": 18 / 32}  # per element


@dataclass(frozen=True)
class Arch:
    name: str
    layers: int
    heads: int
    kv_heads: int
    head_dim: int
    max_ctx: int

    def kv_bytes_per_token(self, dtype: str = "f16") -> float:
        return 2 * self.layers * self.kv_heads * self.head_dim * BYTES[dtype]

    def kv_mib(self, ctx_tokens: int, dtype: str = "f16") -> float:
        return self.kv_bytes_per_token(dtype) * ctx_tokens / 2**20

    def tokens_that_fit(self, budget_mib: float, dtype: str = "f16") -> int:
        return int(budget_mib * 2**20 // self.kv_bytes_per_token(dtype))


def read_arch(path: str) -> Arch:
    """Read layer/head counts straight from a GGUF file (no model load)."""
    from gguf import GGUFReader
    r = GGUFReader(path)

    def val(key):
        f = r.fields[key]
        return f.parts[f.data[0]].tolist()[0] if f.types[0].name != "STRING" else \
            bytes(f.parts[f.data[0]]).decode()

    arch = val("general.architecture")
    heads = val(f"{arch}.attention.head_count")
    emb = val(f"{arch}.embedding_length")
    return Arch(name=val("general.name"), layers=val(f"{arch}.block_count"), heads=heads,
                kv_heads=val(f"{arch}.attention.head_count_kv"), head_dim=emb // heads,
                max_ctx=val(f"{arch}.context_length"))


# Published configs (Hugging Face config.json) for planning bigger deployments.
QWEN25_0_5B = Arch("Qwen2.5-0.5B", 24, 14, 2, 64, 32768)
QWEN25_1_5B = Arch("Qwen2.5-1.5B", 28, 12, 2, 128, 32768)
QWEN25_7B = Arch("Qwen2.5-7B", 28, 28, 4, 128, 32768)
LLAMA31_8B = Arch("Llama-3.1-8B", 32, 32, 8, 128, 131072)
LLAMA31_70B = Arch("Llama-3.1-70B", 80, 64, 8, 128, 131072)
