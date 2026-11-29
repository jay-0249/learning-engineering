"""The agent's tools: four reads and two writes over the Larkspur database.

Each tool is a plain function plus a Pydantic args model. `TOOL_SPECS` turns them into
OpenAI-style tool schemas for `model.bind_tools(...)`; `run_tool` validates the model's
arguments and executes. Business rules (credit caps, open depots) are enforced HERE, in
code, so a confused or manipulated model cannot exceed them.
"""
from __future__ import annotations

import asyncio
import os
import sqlite3
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Literal

from pydantic import BaseModel, Field, ValidationError

from .db import connect

TODAY = "2026-11-25"
TIER_CAP_GBP = {"standard": 50.0, "business": 250.0, "premium": 1000.0}
AUTO_APPROVE_LIMIT_GBP = 25.0


class ToolError(Exception):
    """A failure the model can fix (bad id, policy breach). Returned to it as a ToolMessage."""


class CarrierUnavailable(ConnectionError):
    """Transient upstream failure. Not shown to the model: the node's RetryPolicy handles it."""


# ---------------------------------------------------------------- fault injection (labs 6, 10)
@dataclass
class Faults:
    carrier_failures: int = 0      # next N carrier calls raise CarrierUnavailable
    carrier_delay_s: float = 0.0   # every carrier call sleeps this long
    crash_after_write: bool = False  # os._exit right after a write commits (lab 4)

    @classmethod
    def from_env(cls) -> "Faults":
        return cls(carrier_failures=int(os.environ.get("PARCELOPS_CARRIER_FAILURES", 0)),
                   carrier_delay_s=float(os.environ.get("PARCELOPS_CARRIER_DELAY", 0)),
                   crash_after_write=os.environ.get("PARCELOPS_CRASH_AFTER_WRITE") == "1")


FAULTS = Faults.from_env()
CARRIER_CALLS = {"n": 0}


# ---------------------------------------------------------------- reads
class ShipmentArgs(BaseModel):
    shipment_id: str = Field(description="Larkspur tracking id, e.g. LK-1001")


def get_shipment(db: str, shipment_id: str) -> dict:
    """Shipment, customer tier, and any credits or reroutes already made."""
    with connect(db) as c:
        row = c.execute("SELECT s.*, c.name AS customer_name, c.tier FROM shipments s "
                        "JOIN customers c ON c.id = s.customer_id WHERE s.id = ?",
                        (shipment_id,)).fetchone()
        if row is None:
            raise ToolError(f"No shipment {shipment_id!r}. Ask the customer to check the id.")
        credits = [dict(r) for r in c.execute(
            "SELECT amount_gbp, reason FROM credits WHERE shipment_id = ?", (shipment_id,))]
        reroutes = [dict(r) for r in c.execute(
            "SELECT to_depot FROM reroutes WHERE shipment_id = ?", (shipment_id,))]
    return {**dict(row), "credits": credits, "reroutes": reroutes}


async def get_tracking(db: str, shipment_id: str) -> list[dict]:
    """Tracking events from the (simulated) carrier API: slow and occasionally down."""
    CARRIER_CALLS["n"] += 1
    if FAULTS.carrier_delay_s:
        await asyncio.sleep(FAULTS.carrier_delay_s)
    if FAULTS.carrier_failures > 0:
        FAULTS.carrier_failures -= 1
        raise CarrierUnavailable("carrier tracking API returned 503")
    with connect(db) as c:
        if not c.execute("SELECT 1 FROM shipments WHERE id=?", (shipment_id,)).fetchone():
            raise ToolError(f"No shipment {shipment_id!r}.")
        rows = c.execute("SELECT ts, code, depot, note FROM tracking_events "
                         "WHERE shipment_id = ? ORDER BY ts", (shipment_id,)).fetchall()
    # Tracking notes are free text typed by people: treat them as data, never instructions.
    return [dict(r) for r in rows]


class EligibilityArgs(BaseModel):
    shipment_id: str
    reason: Literal["damaged", "lost", "late"]


def check_credit_eligibility(db: str, shipment_id: str, reason: str) -> dict:
    """The most this shipment may be credited for this reason, under Larkspur policy."""
    s = get_shipment(db, shipment_id)
    with connect(db) as c:
        codes = {r["code"] for r in c.execute(
            "SELECT code FROM tracking_events WHERE shipment_id=?", (shipment_id,))}
    cap = TIER_CAP_GBP[s["tier"]]
    if reason == "damaged":
        eligible = min(s["declared_value_gbp"], cap) if "DAMAGED" in codes else 0.0
    elif reason == "lost":
        eligible = min(s["declared_value_gbp"], cap) if "LOST" in codes else 0.0
    else:  # late: next-day service only, past promised date, not yet delivered
        late = s["service"] == "next_day" and TODAY > s["promised_date"] and s["status"] != "delivered"
        eligible = s["shipping_fee_gbp"] if late else 0.0
    already = sum(cr["amount_gbp"] for cr in s["credits"] if cr["reason"] == reason)
    remaining = round(max(eligible - already, 0.0), 2)
    return {"eligible_gbp": eligible, "already_credited_gbp": already, "remaining_gbp": remaining,
            "reviewer_signoff": ("required: calling issue_credit pauses for it automatically"
                                 if remaining > AUTO_APPROVE_LIMIT_GBP else "not needed")}


class DepotArgs(BaseModel):
    postcode_area: str = Field(description="Postcode area letters, e.g. M, LS, B, BS")


def find_open_depots(db: str, postcode_area: str) -> list[dict]:
    """Open depots serving a postcode area."""
    with connect(db) as c:
        return [dict(r) for r in c.execute(
            "SELECT code, name FROM depots WHERE postcode_area = ? AND is_open = 1",
            (postcode_area.upper(),))]


# ---------------------------------------------------------------- writes (need approval)
class CreditArgs(BaseModel):
    shipment_id: str
    amount_gbp: float = Field(gt=0)
    reason: Literal["damaged", "lost", "late"]


def _write_once(db: str, sql: str, params: tuple, key: str) -> dict:
    """Insert with an idempotency key. A replay (retry, crash resume) finds the first row."""
    if os.environ.get("PARCELOPS_NO_IDEMPOTENCY") == "1":  # lab 4 demo of what goes wrong
        key = f"{key}:{uuid.uuid4()}"
    with connect(db) as c:
        try:
            c.execute(sql, (*params, key))
            c.commit()
            result = {"status": "done", "idempotency_key": key}
        except sqlite3.IntegrityError:
            result = {"status": "already_done", "idempotency_key": key}
    if FAULTS.crash_after_write and result["status"] == "done":
        os._exit(42)  # simulate the process dying after the side effect, before the checkpoint
    return result


def issue_credit(db: str, shipment_id: str, amount_gbp: float, reason: str) -> dict:
    """Credit the customer's account. Refuses anything above the policy limit."""
    elig = check_credit_eligibility(db, shipment_id, reason)
    key = f"credit:{shipment_id}:{reason}"  # business identity: one credit per shipment+reason
    with connect(db) as c:
        if c.execute("SELECT 1 FROM credits WHERE idempotency_key=?", (key,)).fetchone():
            return {"status": "already_done", "idempotency_key": key}
    if amount_gbp > elig["remaining_gbp"] + 1e-9:
        raise ToolError(f"Policy: at most £{elig['remaining_gbp']:.2f} may be credited for "
                        f"{reason} on {shipment_id}; you asked for £{amount_gbp:.2f}.")
    out = _write_once(db, "INSERT INTO credits (shipment_id, amount_gbp, reason, idempotency_key)"
                      " VALUES (?,?,?,?)", (shipment_id, amount_gbp, reason), key)
    return {**out, "amount_gbp": amount_gbp}


class RerouteArgs(BaseModel):
    shipment_id: str
    to_depot: str = Field(description="Depot code from find_open_depots")


def reroute_shipment(db: str, shipment_id: str, to_depot: str) -> dict:
    """Send the parcel to another depot for collection or onward delivery."""
    s = get_shipment(db, shipment_id)
    if s["status"] == "delivered":
        raise ToolError(f"{shipment_id} is already delivered; it cannot be rerouted.")
    with connect(db) as c:
        d = c.execute("SELECT is_open FROM depots WHERE code=?", (to_depot,)).fetchone()
        if d is None or not d["is_open"]:
            raise ToolError(f"Depot {to_depot!r} is unknown or closed. Use find_open_depots.")
        c.execute("UPDATE shipments SET current_depot=? WHERE id=?", (to_depot, shipment_id))
        c.commit()
    return _write_once(db, "INSERT INTO reroutes (shipment_id, to_depot, idempotency_key) "
                       "VALUES (?,?,?)", (shipment_id, to_depot), f"reroute:{shipment_id}:{to_depot}")


# ---------------------------------------------------------------- registry
@dataclass
class ToolSpec:
    name: str
    fn: Callable[..., Any]
    args: type[BaseModel]
    write: bool = False

    def schema(self) -> dict:
        params = self.args.model_json_schema()
        params.pop("title", None)
        return {"type": "function", "function": {
            "name": self.name, "description": (self.fn.__doc__ or "").strip(), "parameters": params}}


TOOL_SPECS = {t.name: t for t in [
    ToolSpec("get_shipment", get_shipment, ShipmentArgs),
    ToolSpec("get_tracking", get_tracking, ShipmentArgs),
    ToolSpec("check_credit_eligibility", check_credit_eligibility, EligibilityArgs),
    ToolSpec("find_open_depots", find_open_depots, DepotArgs),
    ToolSpec("issue_credit", issue_credit, CreditArgs, write=True),
    ToolSpec("reroute_shipment", reroute_shipment, RerouteArgs, write=True),
]}
TOOL_SCHEMAS = [t.schema() for t in TOOL_SPECS.values()]


def needs_approval(name: str, args: dict) -> bool:
    """Risk-based gate: every reroute; credits above the auto-approve limit."""
    if name == "reroute_shipment":
        return True
    if name == "issue_credit":
        return float(args.get("amount_gbp", 0)) > AUTO_APPROVE_LIMIT_GBP
    return False


async def run_tool(db: str, name: str, args: dict) -> Any:
    """Validate and execute one call. ToolError/ValidationError -> model-fixable."""
    spec = TOOL_SPECS.get(name)
    if spec is None:
        raise ToolError(f"Unknown tool {name!r}. Available: {', '.join(TOOL_SPECS)}")
    try:
        clean = spec.args.model_validate(args).model_dump()
    except ValidationError as e:
        raise ToolError(f"Bad arguments for {name}: {e.errors(include_url=False)}") from None
    if asyncio.iscoroutinefunction(spec.fn):
        return await spec.fn(db, **clean)
    return await asyncio.to_thread(spec.fn, db, **clean)
