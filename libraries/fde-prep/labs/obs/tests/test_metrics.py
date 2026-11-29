"""Metrics: OTel instruments, and the same numbers recomputed from spans."""
import pytest

from shipwatch import semconv as sc
from shipwatch.spanstats import bucket_counts, histogram_quantile, percentile, summarize

QS = ["Where is KF20418833?", "Is GBFXT congested?", "Where is KF99999999?",
      "My KF20423388 arrived damaged, please open a ticket", "hello"]


def run(rig, n=40):
    for i in range(n):
        rig.agent.ask(QS[i % len(QS)])


def test_percentile_matches_numpy_linear():
    xs = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    assert percentile(xs, 50) == 5.5
    assert percentile(xs, 95) == pytest.approx(9.55)
    assert percentile(xs, 99) == pytest.approx(9.91)


def test_histogram_quantile_is_an_estimate():
    bounds = sc.DURATION_BUCKETS
    vals = [0.8, 1.2, 1.4, 1.9, 2.2, 2.4, 2.6, 3.1, 4.0, 9.0]
    est = histogram_quantile(bounds, bucket_counts(vals, bounds), 50)
    exact = percentile(vals, 50)
    assert exact == pytest.approx(2.3)
    assert est == pytest.approx(2.2)          # 1 + 1.5 * (5 - 1) / 5: interpolated in 1..2.5
    # whatever the estimate, it is in the same bucket as the truth
    assert 1 <= est <= 2.5 and 1 <= exact <= 2.5


def test_instruments_have_semconv_names_units_and_buckets(rig):
    run(rig, 10)
    m, points = rig.metric_points(sc.M_INFERENCE_DURATION)
    assert m.unit == "s"
    assert list(points[0].explicit_bounds) == sc.DURATION_BUCKETS
    assert sum(p.count for p in points) == 20                      # 2 LLM calls x 10 requests
    assert {p.attributes[sc.OPERATION] for p in points} == {"chat"}
    m, points = rig.metric_points(sc.M_OP_INPUT_TOKENS)
    assert m.unit == "{token}" and list(points[0].explicit_bounds) == sc.TOKEN_BUCKETS
    _, tool_points = rig.metric_points(sc.M_TOOL_DURATION)
    errs = [p for p in tool_points if p.attributes.get(sc.ERROR_TYPE) == "tracking_id_not_found"]
    assert errs and errs[0].count == 2


def test_counters_equal_span_sums(rig):
    run(rig)
    s = summarize(rig.spans())
    _, pts = rig.metric_points(sc.M_USAGE_INPUT_TOKENS)
    assert sum(p.value for p in pts) == s["tokens_in"]
    _, pts = rig.metric_points("shipwatch.cost")
    assert sum(p.value for p in pts) == pytest.approx(s["cost_usd"], abs=1e-6)


def test_summary_from_spans(rig_factory):
    r = rig_factory(fault=lambda t: (0.1, 1.0))      # 10% of LLM calls fail
    run(r, 200)
    s = summarize(r.spans())
    assert s["requests"] == 200 and s["llm_calls"] > 300
    assert 0.1 < s["error_rate"] < 0.3              # two calls per request: ~1-(0.9^2)=19%
    assert set(s["error_types"]) <= {"429", "timeout", "overloaded"}
    assert s["latency_s"]["p50"] < s["latency_s"]["p95"] <= s["latency_s"]["p99"]
    assert s["tools"]["track_shipment"]["error_rate"] > 0
    # the classic double count: agent spans repeat their children's token totals
    assert s["tokens_in_naive_sum_all_spans"] == 2 * s["tokens_in"]
