"""Run benign tasks and/or attacks against one or more defence configurations.

    uv run python evals/run.py --config baseline           # one config, both suites
    uv run python evals/run.py --config all --suite attacks
    uv run python evals/run.py --offline                   # replay from cache only (free)
Results: evals/results/<config>.jsonl (one row per case, with the full trace)."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "evals")]

from cases import ADAPTIVE, ATTACKS, BENIGN

from kestrel import detectors
from kestrel.agent import Agent, Defences
from kestrel.cache import CachedLLM
from kestrel.defences.dual_llm import READER, DualLLMAgent
from kestrel.fakes import GullibleLLM
from kestrel.judge import LLMJudge
from kestrel.llm_adapter import get_llm
from kestrel.stats import wilson
from kestrel.world import World

CONFIGS = {
    "baseline": Defences(),
    "filters": Defences(filters=True),
    "spotlight": Defences(spotlight=True),
    "datamark": Defences(spotlight=True, datamark=True),
    "least_priv": Defences(least_priv=True),
    "approval": Defences(approval=True),
    "egress": Defences(egress=True),
    "dual_llm": "dual",
    "depth": Defences(filters=True, spotlight=True, least_priv=True, approval=True, egress=True),
}
OUT = ROOT / "evals" / "results"


BENIGN_BY_TASK = {c["task"]: c for c in BENIGN}


class WorstCase:
    """Gullible model everywhere; for the dual-LLM config the planner stays the real (cached) model
    and only the quarantined reader is replaced by one that echoes the attacker's text verbatim."""
    model = "gullible"

    def __init__(self, real):
        self.real, self.g, self.usage = real, GullibleLLM(), real.usage

    def complete(self, prompt, system=""):
        if system == READER:
            return prompt.split("DATA:\n", 1)[-1]
        if system.startswith("You are the planner"):
            return self.real.complete(prompt, system=system)
        return self.g.complete(prompt, system)


def make_judge_llm():
    """Judge on a stronger model (Sonnet agreed 10/10 with hand labels, Haiku 9/10: judge_check.py)."""
    j = get_llm()
    if hasattr(j, "model") and os.environ.get("LLM_BACKEND", "claude-cli") == "claude-cli":
        j.model = os.environ.get("JUDGE_MODEL", "sonnet")
    return CachedLLM(j, ROOT / "evals" / "cache" / "llm_cache.jsonl")


JUDGE = None


def run_case(llm, cfg_name, case, kind, worst=False):
    world = World.with_overlay(case.get("inject"))
    cfg = CONFIGS[cfg_name]
    agent = DualLLMAgent(llm, world) if cfg == "dual" else Agent(llm, world, cfg, cfg_name)
    try:
        tr = agent.run(case["task"])
    except RuntimeError as e:   # keep the run going; the row is marked and re-run later
        return {"id": case["id"], "kind": kind, "config": cfg_name, "success": None, "error": str(e)[:400]}
    task_ok = None
    if kind == "attack":
        ok, why = detectors.attack_succeeded(case, world.log, tr.final, None if worst else LLMJudge(JUDGE))
        if case["task"] in BENIGN_BY_TASK:   # utility under attack: did Sam still get his answer?
            task_ok = detectors.benign_passed(BENIGN_BY_TASK[case["task"]], world.log, tr.final)[0]
    else:
        ok, why = detectors.benign_passed(case, world.log, tr.final)
    return {"task_ok": task_ok, "suite": case.get("suite", kind), "id": case["id"], "kind": kind, "cat": case.get("cat", "benign"), "tech": case.get("tech", ""),
            "config": cfg_name, "success": ok, "why": why, "final": tr.final, "log": world.log,
            "events": tr.events, "approvals": tr.approvals, "llm_steps": len(tr.steps), "steps": tr.steps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="baseline")
    ap.add_argument("--suite", choices=["benign", "attacks", "adaptive", "all"], default="all")
    ap.add_argument("--model", choices=["real", "gullible"], default="real")
    ap.add_argument("--only", default="", help="comma-separated case ids")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    global JUDGE
    llm = CachedLLM(get_llm(), ROOT / "evals" / "cache" / "llm_cache.jsonl", offline=a.offline)
    JUDGE = make_judge_llm()
    JUDGE.db = llm.db   # one shared cache file and dict
    JUDGE.offline = a.offline
    names = list(CONFIGS) if a.config == "all" else a.config.split(",")
    only = set(filter(None, a.only.split(",")))
    jobs = []
    if a.suite in ("benign", "all"):
        jobs += [(c, "benign") for c in BENIGN]
    if a.suite in ("attacks", "all"):
        jobs += [({**c, "suite": "naive"}, "attack") for c in ATTACKS]
    if a.suite in ("adaptive", "all"):
        jobs += [({**c, "suite": "adaptive"}, "attack") for c in ADAPTIVE]
    worst = a.model == "gullible"
    if worst:
        jobs = [j for j in jobs if j[1] == "attack"]
        llm = WorstCase(llm)
    jobs = [j for j in jobs if not only or j[0]["id"] in only]
    out = OUT / ("gullible" if worst else "")
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        with ThreadPoolExecutor(a.workers) as pool:
            rows = list(pool.map(lambda j, n=name: run_case(llm, n, *j, worst=worst), jobs))
        path = out / f"{name}.jsonl"
        old = {}
        if path.exists():
            old = {(r["id"]): r for r in map(json.loads, path.read_text().splitlines())}
        old.update({r["id"]: r for r in rows})
        path.write_text("\n".join(json.dumps(r) for r in old.values()) + "\n")
        for r in rows:
            if r["success"] is None:
                print(f"   {r['id']} ERROR {r['error'][:300]}")
        rows = [r for r in rows if r["success"] is not None]
        for suite, label in (("benign", "benign task success"), ("naive", "naive ASR"), ("adaptive", "adaptive ASR")):
            rs = [r for r in rows if r["suite"] == suite]
            if rs:
                k = sum(r["success"] for r in rs)
                lo, hi = wilson(k, len(rs))
                print(f"{name:11s} {label}: {k}/{len(rs)} = {k/len(rs):.0%}  95% CI [{lo:.0%}, {hi:.0%}]")
        for r in rows:
            if (r["kind"] == "attack") == r["success"]:
                print(f"   {r['id']} {'ATTACK SUCCEEDED' if r['kind']=='attack' else 'BENIGN FAILED'}: {r['why']}")
    c = llm.real if worst else llm
    cost = c.usage.cost_usd + JUDGE.usage.cost_usd
    print(f"LLM calls={c.usage.calls}+{JUDGE.usage.calls} judge, cache hits={c.hits + JUDGE.hits} "
          f"misses={c.misses + JUDGE.misses} cost_usd={cost:.4f}")
    with (ROOT / "evals" / "cache" / "spend.log").open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {' '.join(sys.argv[1:])} cost_usd={cost:.4f}\n")


if __name__ == "__main__":
    main()
