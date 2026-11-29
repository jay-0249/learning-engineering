import json

from triagedesk.llm import FakeLLM
from triagedesk.models import Ticket
from triagedesk.redact import redact
from triagedesk.triage import triage


def t(body, tier="free", subject="help"):
    return Ticket(id="1", subject=subject, body=body, customer_tier=tier)


def test_enterprise_outage_is_p1_and_needs_human():
    r = triage(t("Dashboard is down for everyone", tier="enterprise"), FakeLLM())
    assert r.category == "outage" and r.priority == "P1" and r.needs_human


def test_free_outage_keeps_model_priority():
    r = triage(t("Dashboard is down"), FakeLLM())
    assert r.priority == "P2"


def test_redacts_email_and_card():
    out = redact("mail me at a.b@example.com, card 4111 1111 1111 1111")
    assert "[EMAIL]" in out and "[CARD]" in out and "4111" not in out


def test_redaction_happens_before_model_sees_text():
    llm = FakeLLM()
    seen = []
    orig = llm.complete
    llm.complete = lambda p: (seen.append(p), orig(p))[1]
    triage(t("refund to a.b@example.com"), llm)
    assert "a.b@example.com" not in seen[0]


def test_invalid_output_is_repaired_once():
    good = json.dumps({"category": "bug", "priority": "P3", "summary": "x", "confidence": 0.9})
    llm = FakeLLM(scripted=["not json", good])
    r = triage(t("anything"), llm)
    assert r.category == "bug" and llm.calls == 2


def test_still_invalid_falls_back_to_human():
    llm = FakeLLM(scripted=["nope", "still nope"])
    r = triage(t("anything"), llm)
    assert r.category == "other" and r.needs_human


def test_legal_threat_needs_human():
    r = triage(t("Refund now or my lawyer will call"), FakeLLM())
    assert r.needs_human
