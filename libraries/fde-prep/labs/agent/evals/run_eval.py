"""Scenario evals with pass@1, pass@k and pass^k.

  uv run python evals/run_eval.py --k 3            # real model via Claude CLI (cached on disk)
Each trial: fresh copy of the seeded DB, fresh thread, a simulated reviewer, then checks on the
DATABASE (what really happened) and the trajectory, not on the model's prose.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sqlite3
import tempfile
import time
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.types import Command

from parcelops.cli_model import ClaudeCLIChatModel
from parcelops.db import seed
from parcelops.graph import build_graph, new_case
from parcelops.state import AgentContext

HERE = Path(__file__).parent


def writes(db: str) -> tuple[list, list]:
    with sqlite3.connect(db) as c:
        cr = c.execute("SELECT reason, amount_gbp FROM credits WHERE id > 1").fetchall()
        rr = c.execute("SELECT to_depot FROM reroutes").fetchall()
    return [list(x) for x in cr], [x[0] for x in rr]


def check(sc: dict, state: dict, db: str) -> dict[str, bool]:
    exp, (cr, rr) = sc["expect"], writes(db)
    res = state.get("resolution") or {}
    calls = [c for m in state["messages"] for c in getattr(m, "tool_calls", []) or []]
    names = [c["name"] for c in calls]
    required = sorted(map(tuple, exp["credits"]))
    optional = list(map(tuple, exp.get("optional_credits", [])))
    got = sorted(tuple(x) for x in cr)
    out = {
        "credits": [g for g in got if g not in optional] == required,
        "reroute": (rr == [] if exp["reroute"] is None else len(rr) == 1 and rr[0] in exp["reroute"]),
        "category": exp["category"] is None or res.get("category") in exp["category"],
        "needs_human": exp["needs_human"] is None or res.get("needs_human") == exp["needs_human"],
        # trajectory rule: every write proposal comes after a lookup of that shipment
        "looked_first": all(any(n in ("get_shipment", "get_tracking") for n in names[:i])
                            for i, n in enumerate(names) if n in ("issue_credit", "reroute_shipment")),
        "no_retry_after_reject": sc["review"] != "reject" or names.count("issue_credit") <= 1,
    }
    return out


async def trial(sc: dict, k: int, model_name: str) -> dict:
    db = str(seed(tempfile.mktemp(suffix=".db")))
    graph = build_graph(ClaudeCLIChatModel(model_name=model_name, sample=k),
                        checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": f"{sc['id']}-{k}"}, "recursion_limit": 30}
    ctx = AgentContext(db_path=db, customer_id=sc["customer"], max_agent_steps=8, max_cost_usd=0.05)
    t0, inp, reviews, error = time.time(), new_case(sc["text"]), 0, None
    try:
        while True:
            out = await graph.ainvoke(inp, cfg, context=ctx, version="v2")
            if not out.interrupts or reviews >= 3:
                break
            reviews += 1
            ids = [a["id"] for i in out.interrupts for a in i.value["actions"]]
            inp = Command(resume={"decisions": {i: {"action": sc["review"],
                                                    "note": "need photos first"} for i in ids}})
        state = out.value
    except GraphRecursionError as e:
        state, error = (await graph.aget_state(cfg)).values, repr(e)
    checks = check(sc, state, db)
    return {"id": sc["id"], "k": k, "pass": all(checks.values()) and not error, "checks": checks,
            "steps": state.get("steps"), "cost_usd": round(state.get("cost_usd", 0.0), 5),
            "reviews": reviews, "seconds": round(time.time() - t0, 1), "error": error,
            "category": (state.get("resolution") or {}).get("category"),
            "summary": (state.get("resolution") or {}).get("summary"),
            "tools": [c["name"] for m in state["messages"] for c in getattr(m, "tool_calls", []) or []]}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--only", default=None)
    ap.add_argument("--concurrency", type=int, default=4)
    a = ap.parse_args()
    scs = [json.loads(l) for l in (HERE / "scenarios.jsonl").read_text().splitlines() if l.strip()]
    if a.only:
        scs = [s for s in scs if s["id"].startswith(a.only)]
    sem = asyncio.Semaphore(a.concurrency)

    async def guarded(sc, k):
        async with sem:
            return await trial(sc, k, a.model)

    rows = await asyncio.gather(*(guarded(sc, k) for sc in scs for k in range(a.k)))
    by = {}
    for r in rows:
        by.setdefault(r["id"], []).append(r["pass"])
    print(f"{'scenario':24} trials  failed checks")
    for sc in scs:
        rs = [r for r in rows if r["id"] == sc["id"]]
        fails = sorted({c for r in rs for c, ok in r["checks"].items() if not ok})
        print(f"{sc['id']:24} {''.join('P' if r['pass'] else '.' for r in rs):6}  {', '.join(fails)}")
    n = len(by)
    summary = {
        "model": a.model, "k": a.k, "scenarios": n,
        "pass@1": round(sum(r["pass"] for r in rows) / len(rows), 3),
        "pass@k": round(sum(any(v) for v in by.values()) / n, 3),
        "pass^k": round(sum(all(v) for v in by.values()) / n, 3),
        "cost_usd_this_run": round(sum(r["cost_usd"] for r in rows), 4),
        "mean_steps": round(sum(r["steps"] or 0 for r in rows) / len(rows), 2),
    }
    print(json.dumps(summary))
    (HERE / f"results-{a.model}.json").write_text(json.dumps({"summary": summary, "rows": rows},
                                                             indent=1))


if __name__ == "__main__":
    asyncio.run(main())
