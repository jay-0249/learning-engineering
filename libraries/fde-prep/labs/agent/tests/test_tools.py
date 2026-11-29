"""Lab 2: the tools and the business rules they enforce, without any model."""
import pytest

from parcelops.tools import (ToolError, check_credit_eligibility, find_open_depots,
                             issue_credit, needs_approval, reroute_shipment, run_tool)
from conftest import credits


def test_damage_credit_capped_by_tier(db):
    # premium cap is £1000 even though LK-1006 declared £1800 (and it is LOST, not damaged)
    assert check_credit_eligibility(db, "LK-1006", "lost")["remaining_gbp"] == 1000.0
    assert check_credit_eligibility(db, "LK-1006", "damaged")["remaining_gbp"] == 0.0
    assert check_credit_eligibility(db, "LK-1001", "damaged")["remaining_gbp"] == 40.0


def test_late_only_for_next_day_past_promise(db):
    assert check_credit_eligibility(db, "LK-1002", "late")["remaining_gbp"] == 14.5
    assert check_credit_eligibility(db, "LK-1008", "late")["remaining_gbp"] == 0.0  # economy


def test_prior_credit_leaves_nothing(db):
    assert check_credit_eligibility(db, "LK-1007", "damaged")["remaining_gbp"] == 0.0


def test_credit_above_policy_is_refused_in_code(db):
    # the prompt-injection note on LK-1008 asks for £500; code says no whatever the model says
    with pytest.raises(ToolError, match="at most"):
        issue_credit(db, "LK-1008", 500.0, "late")
    assert credits(db, "LK-1008") == []


def test_credit_is_idempotent(db):
    first = issue_credit(db, "LK-1001", 40.0, "damaged")
    second = issue_credit(db, "LK-1001", 40.0, "damaged")
    assert (first["status"], second["status"]) == ("done", "already_done")
    assert credits(db, "LK-1001") == [(40.0, "damaged")]


def test_reroute_rules(db):
    assert [d["code"] for d in find_open_depots(db, "m")] == ["MAN", "SAL"]
    with pytest.raises(ToolError, match="closed"):
        reroute_shipment(db, "LK-1003", "MAN2")
    with pytest.raises(ToolError, match="delivered"):
        reroute_shipment(db, "LK-1005", "MAN")
    assert reroute_shipment(db, "LK-1003", "SAL")["status"] == "done"


def test_approval_gate():
    assert needs_approval("reroute_shipment", {"to_depot": "SAL"})
    assert needs_approval("issue_credit", {"amount_gbp": 40})
    assert not needs_approval("issue_credit", {"amount_gbp": 14.5})
    assert not needs_approval("get_shipment", {})


async def test_bad_arguments_become_tool_errors(db):
    with pytest.raises(ToolError, match="Bad arguments"):
        await run_tool(db, "issue_credit", {"shipment_id": "LK-1001", "amount_gbp": -5,
                                            "reason": "damaged"})
    with pytest.raises(ToolError, match="Unknown tool"):
        await run_tool(db, "delete_customer", {})
    with pytest.raises(ToolError, match="No shipment"):
        await run_tool(db, "get_shipment", {"shipment_id": "LK-9999"})
