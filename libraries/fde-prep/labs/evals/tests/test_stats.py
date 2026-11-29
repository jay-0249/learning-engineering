"""Our hand-rolled statistics must agree with the reference libraries."""
import math

import numpy as np
import pytest
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.proportion import proportion_confint

from inbox_assist import stats


@pytest.mark.parametrize("k,n", [(0, 20), (17, 20), (20, 20), (61, 80), (3, 7)])
def test_wilson_matches_statsmodels(k, n):
    lo, hi = stats.wilson(k, n)
    slo, shi = proportion_confint(k, n, method="wilson")
    assert lo == pytest.approx(slo, abs=1e-9) and hi == pytest.approx(shi, abs=1e-9)


@pytest.mark.parametrize("b,c", [(2, 9), (0, 5), (7, 7), (1, 12)])
def test_mcnemar_matches_statsmodels(b, c):
    table = [[30, b], [c, 10]]
    assert stats.mcnemar_exact(b, c) == pytest.approx(mcnemar(table, exact=True).pvalue)


def test_kappa_matches_sklearn():
    rng = np.random.default_rng(1)
    a = rng.choice(["pass", "fail"], 70).tolist()
    b = [x if rng.random() < 0.8 else ("fail" if x == "pass" else "pass") for x in a]
    assert stats.cohen_kappa(a, b) == pytest.approx(cohen_kappa_score(a, b))


def test_pass_k_edges():
    assert stats.pass_at_k(5, 5, 3) == 1.0
    assert stats.pass_hat_k(5, 0, 1) == 0.0
    # with n = k the estimators reduce to "any" and "all"
    assert stats.pass_at_k(5, 1, 5) == 1.0 and stats.pass_hat_k(5, 4, 5) == 0.0
    assert stats.pass_hat_k(10, 7, 1) == pytest.approx(0.7)


def test_sample_size_rule_of_thumb():
    # p = 0.5, ±5 points at 95%: the textbook 385
    assert stats.n_for_margin(0.5, 0.05) == 385


def test_bootstrap_brackets_mean():
    vals = [1] * 70 + [0] * 30
    lo, hi = stats.bootstrap_ci(vals)
    assert lo < 0.7 < hi and hi - lo < 0.2


def test_psi_zero_for_identical():
    d = {"a": 0.5, "b": 0.5}
    assert stats.psi(d, d) == 0.0
    assert stats.psi(d, {"a": 0.9, "b": 0.1}) > 0.25


def test_rogan_gladen_inverts_judge_bias():
    theta, tpr, tnr = 0.8, 0.9, 0.95
    observed = tnr * theta + (1 - tpr) * (1 - theta)
    assert stats.corrected_pass_rate(observed, tpr, tnr) == pytest.approx(theta)
    assert not math.isnan(observed)
