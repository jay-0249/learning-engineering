"""Graph state, run context and structured-output schemas."""
from __future__ import annotations

import operator
from dataclasses import dataclass
from typing import Annotated, Literal, NotRequired

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class CaseState(TypedDict):
    # Reducers say how a node's partial update merges into state:
    messages: Annotated[list[AnyMessage], add_messages]  # append; same id -> replace
    steps: Annotated[int, operator.add]                  # each agent turn returns {"steps": 1}
    cost_usd: Annotated[float, operator.add]             # each LLM call adds its cost
    audit: Annotated[list[dict], operator.add]           # append-only log of tool executions
    decisions: NotRequired[dict]                         # last reviewer decisions (overwrite)
    status: NotRequired[str]                             # "open" | "needs_human" | "resolved"
    resolution: NotRequired[dict]


@dataclass
class AgentContext:
    """Per-run settings (LangGraph 'context'). NOT checkpointed: pass it again on resume."""
    db_path: str
    customer_id: str | None = None
    max_agent_steps: int = 8
    max_cost_usd: float = 0.05


class Resolution(BaseModel):
    """Final case record. The model fills it; code overwrites actions_taken from the audit log."""
    shipment_id: str | None = Field(description="LK-.... id, or null if none was valid")
    category: Literal["damaged", "lost", "late", "misrouted", "address_issue",
                      "delivered_dispute", "not_found", "other"] = Field(description=(
        "damaged: arrived or scanned damaged | lost: carrier cannot find it | late: past the "
        "promised date | misrouted: Larkspur sorted it to the wrong depot | address_issue: "
        "delivery attempt failed (not home, collection depot closed, bad address) | "
        "delivered_dispute: tracking says delivered, customer disagrees | not_found: no such "
        "shipment id | other"))
    summary: str = Field(description="One or two sentences for the case log")
    customer_message: str = Field(description="Short, polite reply to the customer")
    needs_human: bool = Field(description="True if a colleague must follow up")
    actions_taken: list[str] = Field(default_factory=list)


class Decision(BaseModel):
    action: Literal["approve", "reject", "edit"]
    args: dict | None = None   # replacement args when action == "edit"
    note: str = ""


class ReviewResponse(BaseModel):
    """What a reviewer sends back with Command(resume=...): one decision per tool_call id."""
    decisions: dict[str, Decision]
