"""Lab 7: KV-cache sizing maths checked against what llama-server allocates.

Predict KV MiB from GGUF metadata, start the server with each (-c, -np, cache type),
read the 'KV buffer size' it logs and the per-slot context it reports on /slots,
then show what happens when one prompt is longer than its slot.
"""
from __future__ import annotations

import httpx

from ..kvmath import read_arch
from ..config import MODELS
from ..prompts import make_messages
from ..server import LlamaServer
from . import save, table, wait_for_quiet

CONFIGS = [  # model, ctx, parallel, extra flags, kv dtype for the prediction
    ("0.5b-q4", 2048, 1, [], "f16"),
    ("0.5b-q4", 8192, 4, [], "f16"),
    ("0.5b-q4", 32768, 4, [], "f16"),
    ("0.5b-q4", 8192, 4, ["-ctk", "q8_0", "-ctv", "q8_0"], "q8_0"),
    ("1.5b-q4", 8192, 4, [], "f16"),
    ("1.5b-q8", 8192, 4, [], "f16"),
]


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    rows = []
    for key, ctx, np_, extra, dtype in CONFIGS:
        arch = read_arch(str(MODELS[key].path))
        with LlamaServer(key, parallel=np_, ctx=ctx, extra=extra,
                         log_name=f"kv-{key}-c{ctx}-np{np_}-{dtype}.log") as srv:
            slots = srv.slots()
            rows.append({"model": key, "ctx": ctx, "np": np_, "kv_type": dtype,
                         "bytes_per_tok": int(arch.kv_bytes_per_token(dtype)),
                         "predicted_kv_mib": round(arch.kv_mib(ctx, dtype), 2),
                         "server_kv_mib": srv.kv_mib(),
                         "n_ctx_per_slot": slots[0]["n_ctx"], "rss_mib": round(srv.rss_mib())})
        print(table(rows[-1:], list(rows[-1])), flush=True)

    # Overflow: 4 slots sharing 2048 tokens -> 512 per slot; send a ~640-token prompt.
    with LlamaServer("0.5b-q4", parallel=4, ctx=2048, log_name="kv-overflow.log") as srv:
        r = httpx.post(f"{srv.base_url}/v1/chat/completions", timeout=120, json={
            "messages": make_messages(1), "max_tokens": 8})
        overflow = {"status": r.status_code, "body": r.text[:300]}
        with LlamaServer("0.5b-q4", parallel=4, ctx=2048, port=8089, extra=["-kvu"],
                         log_name="kv-overflow-unified.log") as uni:
            r2 = httpx.post(f"{uni.base_url}/v1/chat/completions", timeout=300, json={
                "messages": make_messages(1), "max_tokens": 8})
            unified = {"status": r2.status_code, "n_ctx_per_slot": uni.slots()[0]["n_ctx"],
                       "server_kv_mib": uni.kv_mib(),
                       "prompt_tokens": r2.json().get("usage", {}).get("prompt_tokens")}
    print(table(rows, list(rows[0])))
    print("overflow (split KV):", overflow)
    print("same prompt, unified KV (-kvu):", unified)
    save("kv", {"rows": rows, "overflow": overflow, "unified": unified})


if __name__ == "__main__":
    main()
