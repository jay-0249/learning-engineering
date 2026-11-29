"""SLOs and multi-window, multi-burn-rate alerts (Google SRE Workbook, ch. 5).

burn rate = (bad fraction in a window) / (1 - objective)
A burn rate of 1 spends exactly the whole error budget over the SLO period (30 days).
An alert fires only when BOTH a long and a short window exceed the threshold: the long
window proves it is significant, the short one proves it is still happening.
"""
from __future__ import annotations

import bisect
from dataclasses import dataclass

H = 3600 * 10**9      # one hour in ns
M = 60 * 10**9


@dataclass(frozen=True)
class SLO:
    name: str
    objective: float          # e.g. 0.995 = 99.5% of requests good
    period_days: int = 30

    @property
    def budget(self) -> float:
        return 1 - self.objective


@dataclass(frozen=True)
class Rule:
    severity: str
    long_ns: int
    short_ns: int
    burn: float

    @property
    def budget_spent(self) -> float:
        """Fraction of a 30-day budget burned if this fires right at the threshold."""
        return self.burn * self.long_ns / (30 * 24 * H)


RULES = [Rule("page", 1 * H, 5 * M, 14.4),     # 2% of budget in 1 hour
         Rule("page", 6 * H, 30 * M, 6.0),     # 5% of budget in 6 hours
         Rule("ticket", 24 * H, 2 * H, 3.0),   # 10% of budget in 1 day
         Rule("ticket", 72 * H, 6 * H, 1.0)]   # 10% of budget in 3 days


class Series:
    """Request outcomes sorted by time, with prefix sums for O(log n) window queries."""

    def __init__(self, events: list[tuple[int, bool]]):   # (end_ns, is_bad)
        events = sorted(events)
        self.t = [e[0] for e in events]
        self.bad = [0]
        for _, b in events:
            self.bad.append(self.bad[-1] + int(b))

    def window(self, end_ns: int, length_ns: int) -> tuple[int, int]:
        i = bisect.bisect_right(self.t, end_ns - length_ns)
        j = bisect.bisect_right(self.t, end_ns)
        return j - i, self.bad[j] - self.bad[i]

    def burn_rate(self, slo: SLO, end_ns: int, length_ns: int, min_events: int = 1) -> float:
        n, b = self.window(end_ns, length_ns)
        return (b / n) / slo.budget if n >= min_events else 0.0


def evaluate(series: Series, slo: SLO, start_ns: int, end_ns: int, step_ns: int = 5 * M,
             rules=RULES, keep_firing_ns: int = 15 * M) -> list[dict]:
    """Walk the timeline like an alert evaluator; return fire/resolve episodes per rule.

    - A rule is only evaluated once the data covers its long window (no warm-up alerts
      from a 72 h window that holds 20 minutes of traffic).
    - keep_firing_ns: once firing, an alert resolves only after the condition has been
      false for this long (Prometheus `keep_firing_for`), so it doesn't flap.
    """
    episodes, active, quiet_since = [], {}, {}
    t = start_ns + step_ns
    while t <= end_ns:
        for r in rules:
            if t - start_ns < r.long_ns:
                continue
            lb = series.burn_rate(slo, t, r.long_ns)
            sb = series.burn_rate(slo, t, r.short_ns)
            firing = lb > r.burn and sb > r.burn
            key = (r.severity, r.long_ns)
            if firing:
                quiet_since.pop(key, None)
                if key not in active:
                    active[key] = {"rule": f"{r.severity} {r.long_ns // H}h/{_fmt(r.short_ns)} >{r.burn}",
                                   "fired_ns": t, "long_burn": round(lb, 1), "short_burn": round(sb, 1)}
                else:
                    active[key]["peak_short_burn"] = max(active[key].get("peak_short_burn", 0),
                                                         round(sb, 1))
            elif key in active:
                quiet_since.setdefault(key, t)
                if t - quiet_since[key] >= keep_firing_ns:
                    ep = active.pop(key)
                    ep["resolved_ns"] = t
                    episodes.append(ep)
                    quiet_since.pop(key)
        t += step_ns
    episodes.extend({**ep, "resolved_ns": None} for ep in active.values())
    return sorted(episodes, key=lambda e: e["fired_ns"])


def _fmt(ns: int) -> str:
    return f"{ns // H}h" if ns >= H else f"{ns // M}m"


def budget_remaining(series: Series, slo: SLO, end_ns: int, total_requests_30d: int) -> float:
    """Share of the 30-day budget left, if the period's traffic were total_requests_30d."""
    n, bad = series.window(end_ns, 30 * 24 * H)
    allowed = slo.budget * total_requests_30d
    return 1 - bad / allowed
