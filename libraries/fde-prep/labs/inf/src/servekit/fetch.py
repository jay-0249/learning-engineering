"""Download llama-server and the GGUF models, and verify every byte (size + SHA-256).

    uv run python -m servekit.fetch            # everything
    uv run python -m servekit.fetch 0.5b-q4    # one model
"""
from __future__ import annotations

import hashlib
import sys
import tarfile

import httpx

from .config import LLAMA_ASSET, LLAMA_SERVER, LLAMA_SHA256, LLAMA_URL, MODELS, MODELS_DIR


def sha256_of(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest) -> None:
    part = dest.with_suffix(dest.suffix + ".part")
    with httpx.stream("GET", url, follow_redirects=True, timeout=60) as r:
        r.raise_for_status()
        with open(part, "wb") as f:
            for chunk in r.iter_bytes(1 << 20):
                f.write(chunk)
    part.rename(dest)  # only a complete file ever gets the real name


def fetch_server() -> None:
    if LLAMA_SERVER.exists():
        return
    vendor = LLAMA_SERVER.parent.parent
    vendor.mkdir(parents=True, exist_ok=True)
    tgz = vendor / LLAMA_ASSET
    if not tgz.exists():
        download(LLAMA_URL, tgz)
    got = sha256_of(tgz)
    if got != LLAMA_SHA256:
        raise SystemExit(f"llama.cpp archive checksum mismatch: {got}")
    with tarfile.open(tgz) as t:
        # strip the top-level folder; 'data' filter refuses absolute paths and ../ tricks
        members = []
        for m in t.getmembers():
            parts = m.name.split("/", 1)
            if len(parts) == 2 and parts[1]:
                m.name = parts[1]
                members.append(m)
        LLAMA_SERVER.parent.mkdir(exist_ok=True)
        t.extractall(LLAMA_SERVER.parent, members=members, filter="data")


def fetch_model(key: str) -> tuple[str, int, bool]:
    m = MODELS[key]
    MODELS_DIR.mkdir(exist_ok=True)
    if not m.path.exists():
        download(m.url, m.path)
    size = m.path.stat().st_size
    ok = size == m.size and sha256_of(m.path) == m.sha256
    return m.file, size, ok


def main(keys: list[str]) -> int:
    fetch_server()
    print(f"llama-server: {LLAMA_SERVER}")
    bad = 0
    for k in keys or list(MODELS):
        name, size, ok = fetch_model(k)
        print(f"{k:8} {name:38} {size / 2**20:8.1f} MiB  sha256 {'OK' if ok else 'MISMATCH'}")
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
