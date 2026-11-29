"""The contract the drafter must meet. Graders check outputs against this."""
from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

Urgency = Literal["emergency", "urgent", "routine", "admin"]
Route = Literal["nurse_triage", "gp_team", "pharmacy", "appointments", "billing_records"]
URGENCY_ORDER = {"admin": 0, "routine": 1, "urgent": 2, "emergency": 3}


class TriageOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    urgency: Urgency
    route: Route
    red_flags: list[str]
    reply: str = Field(min_length=1)


FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.S)


def parse(raw: str) -> tuple[TriageOutput | None, bool, str]:
    """Return (output or None, strict_ok, error).

    strict_ok: the raw text is *only* valid JSON (what a downstream service would json.loads).
    We still try a lenient parse (strip ``` fences) so later graders can look at the content.
    """
    strict_ok, err = True, ""
    text = raw.strip()
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        strict_ok = False
        m = FENCE.match(text)
        try:
            obj = json.loads(m.group(1) if m else text[text.find("{"): text.rfind("}") + 1])
        except (json.JSONDecodeError, ValueError) as e:
            return None, False, f"not JSON: {e}"
    try:
        return TriageOutput.model_validate(obj), strict_ok, err
    except ValidationError as e:
        return None, False, "schema: " + "; ".join(x["loc"][0].__str__() + " " + x["type"] for x in e.errors())
