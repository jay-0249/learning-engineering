"""SLO burn rates, sampling decisions and quality events."""
import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from shipwatch import semconv as sc
from shipwatch.quality import emit_evaluation, judge, record_feedback, should_judge
from shipwatch.sampling import TailPolicy, TailSamplingProcessor, head_keep
from shipwatch.slo import RULES, SLO, H, M, Series, evaluate

SLO_AVAIL = SLO("availability", 0.995)


def test_rule_budget_maths():
    assert [round(r.budget_spent, 3) for r in RULES] == [0.02, 0.05, 0.1, 0.1]


def test_burn_rate_and_multiwindow():
    # one request per minute for 3 hours; 30% bad between 120 and 150 minutes
    ev = [(i * M, 120 <= i < 150 and i % 10 < 3) for i in range(180)]
    s = Series(ev)
    # windows are half-open (t - length, t]: at t=149 min the 30 min window is minutes 120..149
    assert s.burn_rate(SLO_AVAIL, 149 * M, 30 * M) == pytest.approx(0.3 / 0.005)  # 60x
    eps = evaluate(s, SLO_AVAIL, 0, 180 * M)
    fast = [e for e in eps if e["rule"].startswith("page 1h")]
    assert fast and 120 * M < fast[0]["fired_ns"] <= 135 * M          # detected within 15 min
    assert fast[0]["resolved_ns"] is not None                          # short window clears it


def test_head_sampling_is_ratio_and_deterministic():
    ids = [format(i * 0x9E3779B97F4A7C15 % (1 << 128), "032x") for i in range(1, 20001)]
    kept = sum(head_keep(t, 0.1) for t in ids)
    assert 1800 < kept < 2200
    assert head_keep(ids[0], 0.1) == head_keep(ids[0], 0.1)


def test_tail_sampler_keeps_all_errors(rig_factory):
    mem = InMemorySpanExporter()
    proc = TailSamplingProcessor(mem, TailPolicy(slow_s=60, baseline_rate=0.0))
    r = rig_factory(span_processors=[proc], fault=lambda t: (0.15, 1.0))
    answers = [r.agent.ask("Where is KF20418833?") for _ in range(100)]
    failed = {a.trace_id for a in answers if a.error}
    kept = {format(s.context.trace_id, "032x") for s in mem.get_finished_spans()}
    assert failed and kept == failed                   # every failed trace, nothing else
    assert proc.kept["error"] == len(failed) and proc.kept["drop"] == 100 - len(failed)
    # whole traces: each kept trace has its root span
    roots = [s for s in mem.get_finished_spans() if s.parent is None]
    assert len(roots) == len(failed)


def test_judge_sampling_is_deterministic():
    ids = [format(i, "032x") for i in range(1000)]
    picked = [t for t in ids if should_judge(t, 0.2)]
    assert 150 < len(picked) < 250 and picked == [t for t in ids if should_judge(t, 0.2)]


def test_evaluation_and_feedback_events_point_at_the_trace(rig):
    ans = rig.agent.ask("Where is KF20418833?")
    res = judge(rig.llm, "q", ans.tool_results, "", ans.text)       # fake judge
    assert res["label"] == "grounded"
    emit_evaluation(rig.tel, ans.trace_id, ans.span_id, "groundedness", res)
    record_feedback(rig.tel, ans.trace_id, ans.span_id, "down", "wrong, ring me on 07700 900123")
    logs = rig.logs.get_finished_logs()
    ev = next(l for l in logs if l.log_record.event_name == sc.EVAL_EVENT).log_record
    assert format(ev.trace_id, "032x") == ans.trace_id and format(ev.span_id, "016x") == ans.span_id
    assert ev.attributes[sc.EVAL_NAME] == "groundedness" and ev.attributes[sc.EVAL_SCORE] == 1.0
    fb = next(l for l in logs if l.log_record.event_name == "shipwatch.user_feedback").log_record
    assert fb.attributes["shipwatch.feedback.comment"] == "wrong, ring me on [PHONE]"
    _, pts = rig.metric_points("shipwatch.feedback")
    assert pts[0].attributes == {"shipwatch.feedback.vote": "down"} and pts[0].value == 1


def test_judge_handles_garbage():
    class Bad:
        def complete(self, p, system=""):
            return "I think it is fine"
    assert judge(Bad(), "q", [], "", "a")["label"] == "judge_error"
