"""Command line for ExceptionDesk.

  uv run parcelops seed
  uv run parcelops run  --thread t1 "My parcel LK-1001 arrived smashed"   [--model fake]
  uv run parcelops resume --thread t1 --approve | --reject "why" | --edit '{"amount_gbp": 30}'
  uv run parcelops state --thread t1
Checkpoints: data/checkpoints.db (AsyncSqliteSaver). Memory: data/memory.db (AsyncSqliteStore).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.store.sqlite.aio import AsyncSqliteStore
from langgraph.types import Command

from .db import ROOT, db_path, seed
from .graph import build_graph, new_case
from .state import AgentContext

CKPT = os.environ.get("PARCELOPS_CKPT", str(ROOT / "data" / "checkpoints.db"))
MEM = str(ROOT / "data" / "memory.db")
DURABILITY = os.environ.get("PARCELOPS_DURABILITY", "sync")  # sync | async | exit


def make_model(kind: str):
    if kind == "fake":
        from .fakes import ScriptedChatModel, damaged_credit_script
        return ScriptedChatModel(script=damaged_credit_script())
    from .cli_model import ClaudeCLIChatModel
    return ClaudeCLIChatModel()


async def drive(args) -> None:
    cfg = {"configurable": {"thread_id": args.thread}, "recursion_limit": 25}
    ctx = AgentContext(db_path=str(db_path()), customer_id=args.customer)
    async with AsyncSqliteSaver.from_conn_string(CKPT) as saver, \
            AsyncSqliteStore.from_conn_string(MEM) as store:
        await store.setup()
        graph = build_graph(make_model(args.model), checkpointer=saver, store=store)
        if args.cmd == "state":
            snap = await graph.aget_state(cfg)
            print(json.dumps({"next": snap.next, "steps": snap.values.get("steps"),
                              "status": snap.values.get("status"),
                              "interrupts": [i.value for i in snap.interrupts]}))
            return
        if args.cmd == "run":
            inp = new_case(args.text)
        elif args.approve:
            inp = Command(resume={"decisions": await _all(graph, cfg, "approve", None)})
        elif args.reject is not None:
            inp = Command(resume={"decisions": await _all(graph, cfg, "reject", args.reject)})
        elif args.edit:
            inp = Command(resume={"decisions": await _all(graph, cfg, "edit", None,
                                                          json.loads(args.edit))})
        else:  # plain resume after a crash: re-run from the last checkpoint
            inp = None
        async for part in graph.astream(inp, cfg, context=ctx, durability=DURABILITY,
                                        stream_mode=["updates", "custom"], version="v2"):
            if part["type"] == "custom":
                print("  ·", part["data"])
            else:
                for node, upd in part["data"].items():
                    if node == "__interrupt__":
                        print("PAUSED for approval:", json.dumps(upd[0].value["actions"]))
                    else:
                        print(f"[{node}]", _brief(upd))
        snap = await graph.aget_state(cfg)
        if not snap.next:
            print("RESOLUTION:", json.dumps(snap.values.get("resolution"), ensure_ascii=False))
            print(f"steps={snap.values['steps']} cost_usd={snap.values['cost_usd']:.4f}")


async def _all(graph, cfg, action, note, args=None) -> dict:
    snap = await graph.aget_state(cfg)
    ids = [a["id"] for i in snap.interrupts for a in i.value["actions"]]
    return {i: {"action": action, "note": note or "", "args": args} for i in ids}


def _brief(upd) -> str:
    if not isinstance(upd, dict):
        return str(upd)
    out = []
    for m in upd.get("messages", []):
        if getattr(m, "tool_calls", None):
            out.append("calls " + ", ".join(f"{c['name']}{json.dumps(c['args'])}" for c in m.tool_calls))
        elif m.content:
            out.append(f"{m.type}: {str(m.content)[:160]}")
    if "status" in upd:
        out.append(f"status={upd['status']}")
    return " | ".join(out) or ", ".join(upd)


def main() -> None:
    p = argparse.ArgumentParser(prog="parcelops")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    for name in ("run", "resume", "state"):
        s = sub.add_parser(name)
        s.add_argument("--thread", required=True)
        s.add_argument("--model", choices=["claude", "fake"], default="claude")
        s.add_argument("--customer", default=None)
        if name == "run":
            s.add_argument("text")
        if name == "resume":
            s.add_argument("--approve", action="store_true")
            s.add_argument("--reject", default=None)
            s.add_argument("--edit", default=None)
    args = p.parse_args()
    if args.cmd == "seed":
        print("seeded", seed())
        return
    asyncio.run(drive(args))


if __name__ == "__main__":
    main()
