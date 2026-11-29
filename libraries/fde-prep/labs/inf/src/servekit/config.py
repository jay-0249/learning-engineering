"""Single source of truth: binaries, models, the Parcelwise workload and its SLO."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = ROOT / "models"
RESULTS_DIR = ROOT / "results"

# llama.cpp CPU build from the official GitHub releases (ggml-org/llama.cpp).
LLAMA_TAG = "b12728"
LLAMA_ASSET = f"llama-{LLAMA_TAG}-bin-ubuntu-x64.tar.gz"
LLAMA_URL = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/{LLAMA_ASSET}"
LLAMA_SHA256 = "7c8d787ff15384423d6742a42fad8e7e453d61b94a9c4cd85296e800d538b178"  # computed on download
LLAMA_SERVER = ROOT / "vendor" / f"llama-{LLAMA_TAG}" / "llama-server"


@dataclass(frozen=True)
class Model:
    key: str
    repo: str
    file: str
    size: int      # bytes, from the Hugging Face API
    sha256: str    # LFS oid from the Hugging Face API

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo}/resolve/main/{self.file}"

    @property
    def path(self) -> Path:
        return MODELS_DIR / self.file


MODELS = {m.key: m for m in [
    Model("0.5b-q4", "Qwen/Qwen2.5-0.5B-Instruct-GGUF", "qwen2.5-0.5b-instruct-q4_k_m.gguf",
          491400032, "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"),
    Model("0.5b-q8", "Qwen/Qwen2.5-0.5B-Instruct-GGUF", "qwen2.5-0.5b-instruct-q8_0.gguf",
          675710816, "ca59ca7f13d0e15a8cfa77bd17e65d24f6844b554a7b6c12e07a5f89ff76844e"),
    Model("1.5b-q4", "Qwen/Qwen2.5-1.5B-Instruct-GGUF", "qwen2.5-1.5b-instruct-q4_k_m.gguf",
          1117320736, "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"),
    Model("1.5b-q8", "Qwen/Qwen2.5-1.5B-Instruct-GGUF", "qwen2.5-1.5b-instruct-q8_0.gguf",
          1894532128, "d7efb072e7724d25048a4fda0a3e10b04bdef5d06b1403a1c93bd9f1240a63c8"),
]}


@dataclass(frozen=True)
class SLO:
    """What 'good' means for Parcelwise's support chat."""
    ttft_s: float = 2.0     # first token within 2 s (user sees the bot "start typing")
    tpot_s: float = 0.10    # >= 10 tokens/s once streaming (faster than people read)


@dataclass(frozen=True)
class Workload:
    """Parcelwise 'Where is my parcel?' chat, peak season (fictional numbers)."""
    requests_per_day: int = 120_000     # chat turns per day
    peak_to_avg: float = 3.0            # busiest hour vs daily average
    prompt_tokens: int = 700            # system prompt + order context + history
    shared_prefix_tokens: int = 450     # identical system prompt + policy for every turn
    output_tokens: int = 120            # typical answer length

    @property
    def avg_rps(self) -> float:
        return self.requests_per_day / 86_400

    @property
    def peak_rps(self) -> float:
        return self.avg_rps * self.peak_to_avg
