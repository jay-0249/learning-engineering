"""Lab 9: structured output. Ask for a JSON triage record three ways and validate each.

1. prompt only ("reply with JSON")
2. response_format json_object (any valid JSON)
3. response_format json_schema (grammar-constrained to our schema)
plus 4. a raw GBNF grammar restricting the reply to one intent label.
"""
from __future__ import annotations

import asyncio
import json
import statistics as st

import httpx
import jsonschema

from .. import evalset
from ..client import stream_chat
from ..server import LlamaServer
from . import save, table, wait_for_quiet

SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string", "enum": evalset.LABELS},
        "tracking_number": {"type": ["string", "null"], "pattern": "^PW[0-9]{10}GB$"},
        "escalate": {"type": "boolean"},
        "reply": {"type": "string", "maxLength": 300},
    },
    "required": ["intent", "tracking_number", "escalate", "reply"],
    "additionalProperties": False,
}
SYSTEM = (evalset.SYSTEM.split("Reply with")[0] +
          "Return a JSON object with keys intent (one of " + ", ".join(evalset.LABELS) +
          "), tracking_number (PW...GB or null), escalate (true/false) and reply "
          "(one short sentence to the customer).")
GBNF = "root ::= " + " | ".join(f'"{lab}"' for lab in evalset.LABELS)


def check(text: str) -> tuple[bool, dict | None]:
    try:
        obj = json.loads(text)
        jsonschema.validate(obj, SCHEMA)
        return True, obj
    except (json.JSONDecodeError, jsonschema.ValidationError):
        return False, None


async def run(url: str, items: list[dict]) -> list[dict]:
    modes = {
        "prompt only": {},
        "json_object": {"response_format": {"type": "json_object"}},
        "json_schema": {"response_format": {"type": "json_schema", "json_schema": {
            "name": "triage", "strict": True, "schema": SCHEMA}}},
    }
    rows = []
    async with httpx.AsyncClient(base_url=url, timeout=600) as http:
        await stream_chat(http, evalset.messages("hello"), max_tokens=2)
        for name, extra in modes.items():
            valid = right = 0
            secs, bad = [], []
            for it in items:
                msgs = [{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": it["text"]}]
                r = await stream_chat(http, msgs, max_tokens=160, extra=extra)
                ok, obj = check(r.text)
                valid += ok
                right += bool(ok and obj["intent"] == it["intent"])
                secs.append(r.e2e)
                if not ok and len(bad) < 2:
                    bad.append(r.text[:120])
            rows.append({"mode": name, "n": len(items), "schema_valid": valid,
                         "intent_correct": right, "mean_e2e_s": round(st.mean(secs), 2),
                         "invalid_examples": bad})
        # GBNF: the label itself, nothing else is even sampleable
        preds = []
        for it in items:
            r = await stream_chat(http, evalset.messages(it["text"]), max_tokens=8,
                                  extra={"grammar": GBNF})
            preds.append(r.text)
        rows.append({"mode": "GBNF label grammar", "n": len(items),
                     "schema_valid": sum(p in evalset.LABELS for p in preds),
                     "intent_correct": sum(p == it["intent"] for p, it in zip(preds, items)),
                     "mean_e2e_s": None, "invalid_examples": []})
    return rows


def main() -> None:
    print("load before start:", wait_for_quiet(), flush=True)
    items = evalset.load()[::3]  # 12 messages, 2 per intent
    with LlamaServer("1.5b-q4", parallel=1, ctx=4096) as srv:
        rows = asyncio.run(run(srv.base_url, items))
    print(table(rows, ["mode", "n", "schema_valid", "intent_correct", "mean_e2e_s"]))
    for r in rows:
        for b in r["invalid_examples"]:
            print(f"  invalid ({r['mode']}):", b.replace("\n", " "))
    save("structured", {"schema": SCHEMA, "gbnf": GBNF, "rows": rows})


if __name__ == "__main__":
    main()
