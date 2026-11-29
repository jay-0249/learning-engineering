"""The contract: what a Kestrel Freight booking-desk message must be turned into.

Every downstream system (the TMS booking API, the claims queue) reads this JSON, so the
schema is strict: unknown keys, wrong types or out-of-vocabulary values are failures.
"""
from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

Intent = Literal["book_pickup", "reschedule", "cancel", "report_damage", "change_address", "track"]
Service = Literal["standard", "express", "same_day"]

FIELDS = ["intent", "reference", "pickup_date", "origin_postcode", "destination_postcode",
          "pieces", "weight_kg", "service", "hazardous"]


class Shipment(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    intent: Intent
    reference: str | None = Field(pattern=r"^KF\d{7}$")
    pickup_date: str | None = Field(pattern=r"^2026-\d\d-\d\d$")
    origin_postcode: str | None
    destination_postcode: str | None
    pieces: int | None = Field(ge=1)
    weight_kg: float | int | None = Field(gt=0)
    service: Service
    hazardous: bool


def extract_json(text: str) -> str | None:
    """Pull the first {...} block out of a model reply (models love ```json fences)."""
    text = re.sub(r"```(?:json)?", "", text)
    start = text.find("{")
    if start < 0:
        return None
    depth = 0
    for i, ch in enumerate(text[start:], start):
        depth += ch == "{"
        depth -= ch == "}"
        if depth == 0:
            return text[start:i + 1]
    return None


def parse(text: str) -> tuple[dict | None, str]:
    """Return (record, status). status is 'ok', 'no_json', 'bad_json' or 'schema'."""
    blob = extract_json(text)
    if blob is None:
        return None, "no_json"
    try:
        obj = json.loads(blob)
    except json.JSONDecodeError:
        return None, "bad_json"
    try:
        return Shipment.model_validate(obj).model_dump(), "ok"
    except ValidationError:
        # keep the raw dict so field-level scoring can still give partial credit
        return (obj if isinstance(obj, dict) else None), "schema"
