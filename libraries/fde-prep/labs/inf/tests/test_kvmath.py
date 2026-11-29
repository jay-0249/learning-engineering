from servekit.kvmath import LLAMA31_8B, QWEN25_0_5B, QWEN25_1_5B


def test_bytes_per_token():
    assert QWEN25_0_5B.kv_bytes_per_token() == 12_288        # 2*24*2*64*2
    assert QWEN25_1_5B.kv_bytes_per_token() == 28_672        # 2*28*2*128*2
    assert LLAMA31_8B.kv_bytes_per_token() == 131_072        # 128 KiB per token


def test_matches_llama_server_log():
    # llama-server -c 4096 -np 2 logged "KV buffer size = 48.00 MiB" for Qwen2.5-0.5B
    assert QWEN25_0_5B.kv_mib(4096) == 48.0


def test_q8_cache_roughly_halves():
    assert 0.5 < QWEN25_0_5B.kv_mib(8192, "q8_0") / QWEN25_0_5B.kv_mib(8192) < 0.54


def test_tokens_that_fit():
    # 16 GiB of KV for Llama-3.1-8B fp16 -> 131072 tokens (e.g. 32 users x 4k context)
    assert LLAMA31_8B.tokens_that_fit(16 * 1024) == 131_072
