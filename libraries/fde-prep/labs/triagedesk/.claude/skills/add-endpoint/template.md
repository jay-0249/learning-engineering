# Test template

```python
def test_<name>(tmp_path):
    app = create_app(llm=FakeLLM(), store=Store(tmp_path / "t.db"))
    c = TestClient(app)
    r = c.<method>("/<path>", json={...})
    assert r.status_code == 200
    assert r.json() == {...}
```
