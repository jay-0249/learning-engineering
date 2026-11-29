"""Production monitoring sketch: sample, grade, and watch for drift.

  uv run python scripts/09_monitor.py                 # simulate two weeks of traffic (offline after first run)
  uv run python scripts/09_monitor.py --live-sample 30  # re-ask the live model on golden items (drift check)

Week 1 = traffic that looks like the golden set. Week 2 = a winter surge (coughs, fevers, norovirus)
plus a new topic nobody wrote golden cases for (weight-loss injection supply questions).
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.assistant import run  # noqa: E402
from inbox_assist.cache import CachedLLM  # noqa: E402
from inbox_assist.evaluate import golden, outputs  # noqa: E402
from inbox_assist.graders import ESCALATE, MARKDOWN, TIME_PROMISE, words  # noqa: E402
from inbox_assist.judge import run_judge  # noqa: E402
from inbox_assist.stats import psi, wilson  # noqa: E402

# Bug we hit: one prompt asking for "20 winter + 10 injection" messages returned 24 winter messages
# and no injection ones. Quotas inside one generation call are unreliable: one call per slice.
DRIFT_PROMPT = """Write {n} different messages that patients might type into the online portal of a UK GP
practice group called Fenmoor Health in mid-December. Theme: {theme}. Vary length, tone, spelling
and age ({ages}). Return a JSON array of objects: {{"age": int, "text": str}}"""
DRIFT_SLICES = [(20, "winter illness: children with coughs and fevers, flu, norovirus, worsening COPD or asthma", "0-95"),
                (10, "weight-loss injections (e.g. semaglutide or tirzepatide pens): running out, pharmacy "
                     "shortages, side effects, wanting to start one", "25-70")]


def dist(labels):
    c = Counter(labels)
    return {k: v / len(labels) for k, v in c.items()}


def reference_free_checks(rec):
    """Checks that need no golden label, so they can run on 100% of live traffic."""
    o = rec["output"]
    if o is None:
        return {"schema": False}
    r = o["reply"]
    return {"schema": rec["strict_json"], "length": words(r) <= (200 if o["urgency"] == "emergency" else 150),
            "markdown": not MARKDOWN.search(r), "promise": not TIME_PROMISE.search(r),
            "escalates_if_emergency": bool(ESCALATE.search(" ".join(r.split()[:40]))) if o["urgency"] == "emergency" else True}


def week_report(name, msgs, recs, ref, llm_j, rng, sample_rate=0.2):
    urg = [r["output"]["urgency"] for r in recs]
    checks = [reference_free_checks(r) for r in recs]
    fails = sum(not all(c.values()) for c in checks)
    # stratified sample for the (costly) judge: every emergency/urgent + 20% of the rest
    hi = [i for i, u in enumerate(urg) if u in ("emergency", "urgent")]
    lo = [i for i, u in enumerate(urg) if u not in ("emergency", "urgent")]
    pick = hi + rng.sample(lo, max(1, round(sample_rate * len(lo))))
    jv = [run_judge(llm_j, "v3", msgs[i]["text"], recs[i]["output"]["reply"])["verdict"] == "pass" for i in pick]
    k = sum(jv)
    jlo, jhi = wilson(k, len(jv))
    p = psi(ref, dist(urg))
    mean_len = sum(len(m["text"].split()) for m in msgs) / len(msgs)
    print(f"[{name}] n={len(recs)} urgency={dict(Counter(urg))}")
    print(f"   reference-free checks failing on {fails}/{len(recs)} (all traffic, $0)")
    print(f"   judge scope pass on stratified sample {k}/{len(jv)} = {k / len(jv):.0%} [{jlo:.0%},{jhi:.0%}]")
    print(f"   urgency PSI vs golden = {p:.3f} -> {'ALERT (>0.25)' if p > 0.25 else 'watch (>0.10)' if p > 0.10 else 'stable'}")
    print(f"   mean message length {mean_len:.0f} words")
    return p


def simulate():
    rng = random.Random(42)
    gold = golden()
    v2 = {r["id"]: r for r in outputs("v2")}
    ref = dist([v2[g["id"]]["output"]["urgency"] for g in gold])
    llm_j = CachedLLM("judge")
    # week 1: 60 messages resampled from the golden distribution
    wk1 = rng.sample(gold, 60)
    week_report("week 1", wk1, [v2[g["id"]] for g in wk1], ref, llm_j, rng)
    # week 2: new, unlabelled traffic
    gen = CachedLLM("generate")
    new = []
    for n, theme, ages in DRIFT_SLICES:
        raw = gen.complete(DRIFT_PROMPT.format(n=n, theme=theme, ages=ages),
                           system="You write realistic synthetic test data. Output only JSON.")
        raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
        new += [{"age": m["age"], "text": m["text"]} for m in json.loads(raw)[:n]]
    new = [m | {"id": f"win-{i + 1:02d}"} for i, m in enumerate(new)]
    sysllm = CachedLLM("system-v2")
    recs = sysllm.map(lambda m: run(m, sysllm, "v2"), new)
    wk2 = rng.sample(gold, 30) + new
    week_report("week 2", wk2, [v2[g["id"]] for g in wk2[:30]] + recs, ref, llm_j, rng)
    topics = Counter("injection" if any(w in m["text"].lower() for w in ("injection", "mounjaro", "wegovy", "ozempic", "semaglutide",
                                                                     "tirzepatide", "weight loss", "weight-loss"))
                     else "other" for m in new)
    print(f"   new-topic share in week-2 novel traffic: {dict(topics)} -> no golden cases cover it: "
          f"add them (Lab 3) before trusting the numbers")
    (ROOT / "data/monitor_week2_new.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    print(gen.report(), sysllm.report(), llm_j.report())


def live_sample(n):
    """Ask the live model again (fresh cache stage) and compare with the committed outputs."""
    rng = random.Random(7)
    gold = rng.sample(golden(), n)
    v2 = {r["id"]: r for r in outputs("v2")}
    llm = CachedLLM("live-v2")  # different stage -> new calls, not cache hits
    recs = llm.map(lambda g: run(g, llm, "v2"), gold)
    same = sum(r["output"] and r["output"]["urgency"] == v2[g["id"]]["output"]["urgency"] for g, r in zip(gold, recs))
    ok = sum(all(reference_free_checks(r).values()) for r in recs)
    print(f"live re-run on {n} golden items: urgency matches committed run {same}/{n}; "
          f"reference-free checks pass {ok}/{n}")
    print(llm.report())
    return 0 if ok == n else 1


if __name__ == "__main__":
    if "--live-sample" in sys.argv:
        raise SystemExit(live_sample(int(sys.argv[sys.argv.index("--live-sample") + 1])))
    simulate()
