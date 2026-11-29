from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["billing", "bug", "outage", "account", "how_to", "other"]
Priority = Literal["P1", "P2", "P3", "P4"]


class Ticket(BaseModel):
    id: str
    subject: str
    body: str
    customer_tier: Literal["free", "pro", "enterprise"] = "free"


class ModelTriage(BaseModel):
    """What we ask the LLM for. Validated before use."""

    category: Category
    priority: Priority
    summary: str = Field(max_length=160)
    confidence: float = Field(ge=0, le=1)


class Triage(BaseModel):
    id: str
    category: Category
    priority: Priority
    summary: str
    needs_human: bool
