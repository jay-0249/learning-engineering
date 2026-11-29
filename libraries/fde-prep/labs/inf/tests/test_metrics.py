import math

from servekit.client import Result
from servekit.config import SLO
from servekit.metrics import percentile, summarise


def test_percentile_matches_numpy_linear():
    xs = [1, 2, 3, 4, 10]
    assert percentile(xs, 50) == 3
    assert math.isclose(percentile(xs, 95), 8.8)   # numpy.percentile(xs, 95) == 8.8
    assert math.isnan(percentile([], 50))


def test_goodput_counts_only_requests_inside_slo():
    rs = [Result(ok=True, ttft=0.5, tpot=0.05, e2e=3, prompt_tokens=700, output_tokens=50),
          Result(ok=True, ttft=2.5, tpot=0.05, e2e=5, prompt_tokens=700, output_tokens=50),  # slow TTFT
          Result(ok=True, ttft=0.5, tpot=0.2, e2e=9, prompt_tokens=700, output_tokens=50),   # slow TPOT
          Result(ok=False, error="timeout")]
    s = summarise(rs, wall_s=10.0, slo=SLO(ttft_s=2.0, tpot_s=0.1))
    assert s["errors"] == 1
    assert s["req_per_s"] == 0.3
    assert s["goodput_req_per_s"] == 0.1
    assert s["slo_attainment"] == 0.25
    assert s["out_tok_per_s"] == 15.0
