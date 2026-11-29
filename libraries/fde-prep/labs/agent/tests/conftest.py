import pytest
from langgraph.checkpoint.memory import InMemorySaver

from parcelops import tools
from parcelops.db import connect, seed
from parcelops.state import AgentContext


@pytest.fixture
def db(tmp_path):
    return str(seed(tmp_path / "larkspur.db"))


@pytest.fixture
def ctx(db):
    return AgentContext(db_path=db, customer_id="C-202")


@pytest.fixture
def cfg():
    return {"configurable": {"thread_id": "t-test"}}


@pytest.fixture
def saver():
    return InMemorySaver()


@pytest.fixture(autouse=True)
def no_faults():
    tools.FAULTS.carrier_failures = 0
    tools.FAULTS.carrier_delay_s = 0.0
    tools.CARRIER_CALLS["n"] = 0
    yield


def credits(db, sid):
    with connect(db) as c:
        return [tuple(r) for r in c.execute(
            "SELECT amount_gbp, reason FROM credits WHERE shipment_id=?", (sid,))]


def tool_names(messages):
    """The trajectory: tool names in the order the model asked for them."""
    return [c["name"] for m in messages for c in getattr(m, "tool_calls", []) or []
            if c["name"] != "Resolution"]
