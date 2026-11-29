"""SLOs and burn-rate alerts over the simulated load run.

    uv run python scripts/slo_report.py        # needs runs/load-spans.jsonl.gz (loadgen.py)
"""
import json
from datetime import datetime, timezone

from shipwatch import semconv as sc
from shipwatch.slo import H, M, RULES, SLO, Series, evaluate
from shipwatch.spanstats import duration_s, load_jsonl

START = int(datetime(2026, 11, 22, tzinfo=timezone.utc).timestamp() * 1e9)
AVAIL = SLO("availability: request did not fail", 0.995)
LATENCY = SLO("latency: request finished within 6 s", 0.95)
LATENCY_THRESHOLD_S = 6.0


def hhmm(t_ns):
    if t_ns is None:
        return "still firing"
    h = (t_ns - START) / H
    return f"day {int(h // 24) + 1} {int(h % 24):02d}:{int(round(h * 60)) % 60:02d}"


def main():
    roots = [s for s in load_jsonl("runs/load-spans.jsonl.gz")
             if s["attributes"].get(sc.OPERATION) == sc.OP_INVOKE_AGENT]
    end = max(s["end_ns"] for s in roots)
    avail = Series([(s["end_ns"], s["status"] == "ERROR") for s in roots])
    lat = Series([(s["end_ns"], duration_s(s) > LATENCY_THRESHOLD_S) for s in roots])
    n = len(roots)
    per_30d = n * (30 * 24) / 72          # traffic scaled to a 30-day SLO period
    out = {"requests": n, "requests_per_30d_est": round(per_30d)}
    for slo, series in ((AVAIL, avail), (LATENCY, lat)):
        bad = series.bad[-1]
        allowed = slo.budget * per_30d
        out[slo.name] = {
            "objective": slo.objective, "bad": bad, "bad_fraction": round(bad / n, 5),
            "budget_allowed_30d": round(allowed, 1),
            "budget_used_in_72h": f"{bad / allowed:.1%}",
            "episodes": [{**e, "fired": hhmm(e["fired_ns"]), "resolved": hhmm(e["resolved_ns"])}
                         for e in evaluate(series, slo, START, end)],
        }
        for e in out[slo.name]["episodes"]:
            e.pop("fired_ns"), e.pop("resolved_ns")
    # worked numbers at three moments in the availability series
    probes = {"day 2 08:00 (slow burn B)": START + 32 * H,
              "day 3 14:10 (outage C, 10 min in)": START + 62 * H + 10 * M,
              "day 3 14:40 (outage C ends)": START + 62 * H + 40 * M}
    out["probes"] = {}
    for label, t in probes.items():
        row = {}
        for r in RULES:
            for w in (r.long_ns, r.short_ns):
                cnt, bad = avail.window(t, w)
                key = f"{w // H}h" if w >= H else f"{w // M}m"
                row[key] = f"{bad}/{cnt} bad -> burn {avail.burn_rate(AVAIL, t, w):.1f}"
        out["probes"][label] = row
    print(json.dumps(out, indent=1))
    json.dump(out, open("runs/slo-report.json", "w"), indent=1)


if __name__ == "__main__":
    main()
