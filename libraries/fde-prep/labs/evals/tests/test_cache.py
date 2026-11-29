"""The cache must never pay twice, and two writers must not erase each other's entries."""
from inbox_assist.cache import CachedLLM


class FakeLLM:
    calls = 0

    def __init__(self):
        from inbox_assist.llm_adapter import Usage
        self.usage = Usage()

    def complete(self, prompt, system=""):
        FakeLLM.calls += 1
        self.usage.cost_usd = 0.001
        return f"echo:{prompt}"


def test_hit_after_miss(tmp_path):
    c = CachedLLM("t", path=tmp_path / "c.json", factory=FakeLLM, offline=False)
    assert c.complete("a", "s") == c.complete("a", "s")
    assert c.new_calls == 1 and c.hits == 1 and abs(c.new_cost - 0.001) < 1e-9


def test_two_writers_merge(tmp_path):
    p = tmp_path / "c.json"
    a = CachedLLM("t", path=p, factory=FakeLLM, offline=False)
    b = CachedLLM("t", path=p, factory=FakeLLM, offline=False)  # both loaded an empty cache
    a.complete("from a", "s")
    b.complete("from b", "s")  # the old save() would have dropped a's entry here
    fresh = CachedLLM("t", path=p, factory=FakeLLM, offline=True)
    assert fresh.complete("from a", "s") == "echo:from a"
    assert fresh.complete("from b", "s") == "echo:from b"


def test_offline_miss_raises(tmp_path):
    c = CachedLLM("t", path=tmp_path / "c.json", factory=FakeLLM, offline=True)
    try:
        c.complete("never seen", "s")
    except KeyError:
        return
    raise AssertionError("offline cache miss must raise")
