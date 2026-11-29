"""promptfoo custom provider: returns Inbox Assist's output for the golden item in vars.id.

Offline by default (reads the committed run in data/outputs_<version>.jsonl, so CI costs $0).
Set PF_LIVE=1 to call the model through our cached get_llm() adapter instead.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def call_api(prompt, options, context):
    version = options.get("config", {}).get("version", "v2")
    item_id = context["vars"]["id"]
    if os.environ.get("PF_LIVE") == "1":
        from inbox_assist.assistant import run
        from inbox_assist.cache import CachedLLM
        llm = CachedLLM(f"system-{version}")
        gold = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "data/golden.jsonl").read_text().splitlines()}
        return {"output": run(gold[item_id], llm, version)["raw"], "cost": llm.new_cost}
    for line in (ROOT / f"data/outputs_{version}.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec["id"] == item_id:
            return {"output": rec["raw"], "cached": True}
    return {"error": f"no stored output for {item_id}"}
