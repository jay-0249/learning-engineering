"""Token -> money. Prices in USD per million tokens (Anthropic list prices, Nov 2026).

Cache multipliers follow Anthropic's scheme: 5-minute cache write = 1.25x input,
1-hour cache write = 2x input, cache read = 0.1x input.
"""

PRICES = {
    # model: (input, output)
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
ALIASES = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5",
           "fake-haiku": "claude-haiku-5-5"}


def cost_usd(model: str, usage: dict) -> float:
    """usage keys: input_tokens, output_tokens, cache_read_input_tokens,
    cache_write_input_tokens, cache_write_1h_input_tokens (subset of cache writes)."""
    inp, out = PRICES[ALIASES.get(model, model)]
    writes = usage.get("cache_write_input_tokens", 0)
    writes_1h = usage.get("cache_write_1h_input_tokens", 0)
    per_tok = 1e-6
    return (usage.get("input_tokens", 0) * inp
            + usage.get("output_tokens", 0) * out
            + usage.get("cache_read_input_tokens", 0) * inp * 0.1
            + (writes - writes_1h) * inp * 1.25
            + writes_1h * inp * 2.0) * per_tok
