from fastapi.testclient import TestClient

from triagedesk.api import create_app
from triagedesk.llm import FakeLLM
from triagedesk.store import Store


def test_triage_and_stats(tmp_path):
    app = create_app(llm=FakeLLM(), store=Store(tmp_path / "t.db"))
    c = TestClient(app)
    r = c.post("/triage", json={"id": "a", "subject": "s", "body": "invoice wrong"})
    assert r.status_code == 200 and r.json()["category"] == "billing"
    assert c.get("/stats").json()["by_category"] == {"billing": 1}
