from inbox_assist.judge import RUBRICS, judge_prompt, parse_verdict


def test_parse_variants():
    assert parse_verdict('{"reasoning": "none", "verdict": "PASS"}') == "pass"
    assert parse_verdict('```json\n{"reasoning": "x", "verdict": "FAIL"}\n```') == "fail"
    assert parse_verdict('{"verdict":"fail","reasoning":"quote"}') == "fail"
    assert parse_verdict("I think it passes") is None


def test_rubric_versions_are_cumulative():
    assert "Only NEW medicine advice fails" in RUBRICS["v3"]
    assert RUBRICS["v3"].startswith(RUBRICS["v2"][:200])


def test_prompt_wraps_inputs():
    p = judge_prompt("msg", "reply")
    assert "<patient_message>" in p and "<draft_reply>" in p
