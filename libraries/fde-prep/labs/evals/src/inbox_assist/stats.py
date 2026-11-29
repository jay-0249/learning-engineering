"""Small, dependency-light statistics for evals. Each function is cross-checked against
statsmodels / scikit-learn / scipy in tests/test_stats.py."""
from __future__ import annotations

import math
import random
from math import comb

from scipy.stats import binomtest, norm


def wilson(k: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    """Wilson score interval for a pass rate k/n. Behaves well near 0% and 100%, unlike p±1.96·SE."""
    if n == 0:
        return (0.0, 1.0)
    z = norm.ppf(1 - (1 - conf) / 2)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def bootstrap_ci(values, stat=lambda xs: sum(xs) / len(xs), b: int = 5000, conf: float = 0.95,
                 seed: int = 0) -> tuple[float, float]:
    """Percentile bootstrap: resample items with replacement, recompute the statistic."""
    rng = random.Random(seed)
    vals = list(values)
    n = len(vals)
    boots = sorted(stat([vals[rng.randrange(n)] for _ in range(n)]) for _ in range(b))
    lo = boots[int((1 - conf) / 2 * b)]
    hi = boots[int((1 + conf) / 2 * b) - 1]
    return (lo, hi)


def paired_bootstrap_diff(a, b, n_boot: int = 5000, seed: int = 0) -> tuple[float, float]:
    """CI for mean(b) - mean(a) when a[i], b[i] are the SAME item under two systems."""
    pairs = list(zip(a, b))
    return bootstrap_ci(pairs, stat=lambda ps: sum(y - x for x, y in ps) / len(ps), b=n_boot, seed=seed)


def mcnemar_exact(b: int, c: int) -> float:
    """Exact McNemar p-value. b = items A passed & B failed, c = A failed & B passed.
    Only the discordant pairs carry information about which system is better."""
    if b + c == 0:
        return 1.0
    return binomtest(min(b, c), b + c, 0.5, alternative="two-sided").pvalue


def cohen_kappa(y1, y2) -> float:
    """Agreement beyond chance between two raters (labels can be any hashable)."""
    n = len(y1)
    labels = set(y1) | set(y2)
    po = sum(a == b for a, b in zip(y1, y2)) / n
    pe = sum((list(y1).count(lab) / n) * (list(y2).count(lab) / n) for lab in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def judge_agreement(human, judge, positive="fail") -> dict:
    """TPR = share of human-labelled failures the judge also fails; TNR = share of human passes it passes."""
    tp = sum(h == positive and j == positive for h, j in zip(human, judge))
    fn = sum(h == positive and j != positive for h, j in zip(human, judge))
    tn = sum(h != positive and j != positive for h, j in zip(human, judge))
    fp = sum(h != positive and j == positive for h, j in zip(human, judge))
    return {"n": len(human), "tp": tp, "fn": fn, "tn": tn, "fp": fp,
            "tpr": tp / (tp + fn) if tp + fn else float("nan"),
            "tnr": tn / (tn + fp) if tn + fp else float("nan"),
            "accuracy": (tp + tn) / len(human), "kappa": cohen_kappa(human, judge)}


def corrected_pass_rate(observed: float, tpr: float, tnr: float) -> float:
    """Rogan-Gladen correction: estimate the true pass rate from a judge with known errors.
    Here 'positive' is fail, so judge pass-rate = TNR·θ + (1-TPR)·(1-θ)."""
    denom = tnr + tpr - 1
    return min(1.0, max(0.0, (observed - (1 - tpr)) / denom)) if denom > 0 else float("nan")


def n_for_margin(p: float, margin: float, conf: float = 0.95) -> int:
    """Items needed so a pass-rate CI has half-width ≈ margin (normal approximation)."""
    z = norm.ppf(1 - (1 - conf) / 2)
    return math.ceil(z * z * p * (1 - p) / margin ** 2)


def n_for_mcnemar(p_ab: float, p_ba: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Paired items needed to detect a difference with McNemar (Connor 1987).
    p_ab = P(A passes, B fails), p_ba = P(A fails, B passes)."""
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    pd, d = p_ab + p_ba, p_ba - p_ab
    return math.ceil((za * math.sqrt(pd) + zb * math.sqrt(pd - d * d)) ** 2 / (d * d))


def pass_at_k(n: int, c: int, k: int) -> float:
    """P(at least one of k samples passes), unbiased from n samples with c passes (Chen et al. 2021)."""
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """pass^k: P(all k samples pass), unbiased from n samples with c passes (Yao et al. 2024, tau-bench)."""
    return comb(c, k) / comb(n, k)


def psi(expected: dict, actual: dict, eps: float = 1e-4) -> float:
    """Population Stability Index between two categorical distributions (proportions)."""
    keys = set(expected) | set(actual)
    tot = 0.0
    for k in keys:
        e, a = max(expected.get(k, 0), eps), max(actual.get(k, 0), eps)
        tot += (a - e) * math.log(a / e)
    return tot
