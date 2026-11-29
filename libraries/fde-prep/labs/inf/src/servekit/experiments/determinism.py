"""Lab 8: sampling and determinism.

Is temperature 0 repeatable? Same prompt, 64 tokens, compared across:
sequential runs, identical requests batched together, the same request batched with
*different* neighbours, and seeded vs unseeded sampling at temperature 0.8.
"""
from __future__ import annotations

import asyncio

import httpx

from ..client import stream_chat
from ..prompts import make_messages
from ..server import LlamaServer
from . import save, table, wait_for_quiet

N = 6
PROMPT = make_messages(3, seed=11)


async def run(url: str) -> tuple[list[dict], dict]:
    async with httpx.AsyncClient(base_url=url, timeout=600) as http:
        async def one(msgs=PROMPT, **kw):
            kw.setdefault("extra", {"ignore_eos": True})
            return (await stream_chat(http, msgs, max_tokens=64, **kw)).text

        ref = await one(extra={"ignore_eos": True, "cache_prompt": False})
        outs = {
            "t=0 sequential, cache on": [await one() for _ in range(N)],
            "t=0 sequential, cache off": [await one(extra={"ignore_eos": True,
                                                           "cache_prompt": False})
                                          for _ in range(N)],
            "t=0 x6 identical, concurrent": await asyncio.gather(*(one() for _ in range(N))),
        }
        # same target request, batched alongside 5 different prompts
        mixed = []
        for rnd in range(3):
            got = await asyncio.gather(one(), *(one(make_messages(100 + rnd * 10 + j, seed=5))
                                                for j in range(N - 1)))
            mixed.append(got[0])
        outs["t=0 with different neighbours"] = mixed
        outs["t=0.8 seed=42 sequential"] = [await one(temperature=0.8, seed=42) for _ in range(4)]
        outs["t=0.8 no seed"] = [await one(temperature=0.8) for _ in range(4)]

    rows = []
    for name, texts in outs.items():
        rows.append({"condition": name, "runs": len(texts), "unique_outputs": len(set(texts)),
                     "equal_to_reference": sum(t == ref for t in texts)})
    examples = {k: sorted(set(v))[:2] for k, v in outs.items() if len(set(v)) > 1}
    return rows, {"reference": ref, "differing_examples": examples}


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    with LlamaServer("0.5b-q4", parallel=8, ctx=8 * 1024) as srv:
        rows, detail = asyncio.run(run(srv.base_url))
    print(table(rows, ["condition", "runs", "unique_outputs", "equal_to_reference"]))
    print("reference:", detail["reference"][:160])
    for k, v in detail["differing_examples"].items():
        print(f"\n[{k}] differing outputs:")
        for t in v:
            print("  -", t[:160].replace("\n", " "))
    save("determinism", {"rows": rows, **detail})


if __name__ == "__main__":
    main()
