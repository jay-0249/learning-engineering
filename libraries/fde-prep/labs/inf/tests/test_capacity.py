import math

from servekit.capacity import ASSUME, gpu_roofline, plan, replicas_needed
from servekit.config import Workload
from servekit.kvmath import QWEN25_1_5B


def test_workload_maths():
    w = Workload()
    assert math.isclose(w.peak_rps, 120_000 / 86_400 * 3)


def test_replicas_respect_headroom_and_minimum():
    assert replicas_needed(4.17, 10.0) == 2          # 1 would do, HA minimum wins
    assert replicas_needed(4.17, 1.0) == 6           # 4.17 / (1.0 * 0.7) -> 5.96 -> 6
    assert replicas_needed(4.17, 0.0) == math.inf


def test_roofline_is_bandwidth_bound_for_small_model():
    g = gpu_roofline(QWEN25_1_5B, 1.54, Workload())
    weights_only = 1.54e9 * 2 / (ASSUME["gpu_mem_bw_gbs"] * 1e9 * ASSUME["gpu_bw_efficiency"])
    assert g["tpot_s"] >= round(weights_only, 4)     # KV reads only add time
    assert g["tpot_s"] < 0.1                         # inside the 100 ms TPOT SLO


def test_plan_uses_only_slo_meeting_rows():
    sweep = {"model": "fake", "rows": [
        {"concurrency": 1, "goodput_req_per_s": 0.3, "slo_attainment": 1.0},
        {"concurrency": 8, "goodput_req_per_s": 0.9, "slo_attainment": 0.5}]}  # fast but misses SLO
    cpu = plan(sweep)["rows"][0]
    assert cpu["per_replica_rps"] == 0.3 and cpu["at_concurrency"] == 1
    assert cpu["replicas"] == math.ceil(4.17 / (0.3 * 0.7))


def test_api_cost_matches_hand_calculation():
    api = plan(None)["rows"][-1]
    # 3.6M requests/month: 2520M input x $0.10 + 432M output x $0.50
    assert api["usd_month"] == round(2520 * 0.10 + 432 * 0.50)


def test_rescore_recomputes_goodput_for_another_slo():
    from servekit.capacity import rescore
    from servekit.config import SLO
    row = {"wall_s": 10.0, "per_request": [[1.0, 0.05, True], [3.0, 0.05, True],
                                           [1.0, 0.15, True], [0.5, 0.01, False]]}
    strict = rescore(row, SLO(2.0, 0.1))
    relaxed = rescore(row, SLO(6.0, 0.2))
    assert (strict["goodput_req_per_s"], strict["slo_attainment"]) == (0.1, 0.25)
    assert (relaxed["goodput_req_per_s"], relaxed["slo_attainment"]) == (0.3, 0.75)
