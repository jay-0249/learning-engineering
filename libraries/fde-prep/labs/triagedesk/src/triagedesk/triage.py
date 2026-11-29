from pydantic import ValidationError

from .llm import LLM, PROMPT
from .models import ModelTriage, Ticket, Triage
from .redact import redact

ESCALATION_WORDS = ("lawyer", "legal action", "chargeback", "sue ")
LOW_CONFIDENCE = 0.6


def _ask(llm: LLM, prompt: str) -> ModelTriage | None:
    raw = llm.complete(prompt)
    try:
        return ModelTriage.model_validate_json(raw)
    except ValidationError as err:
        repair = prompt + f"\n\nYour last reply was invalid: {err}. Reply with valid JSON only."
        try:
            return ModelTriage.model_validate_json(llm.complete(repair))
        except ValidationError:
            return None


def triage(ticket: Ticket, llm: LLM) -> Triage:
    subject, body = redact(ticket.subject), redact(ticket.body)
    result = _ask(llm, PROMPT.format(subject=subject, body=body))
    if result is None:
        return Triage(id=ticket.id, category="other", priority="P3",
                      summary="Unclassified: model output invalid", needs_human=True)
    priority = result.priority
    if result.category == "outage" and ticket.customer_tier == "enterprise":
        priority = "P1"  # rule 2: business rule beats the model
    text = f"{subject} {body}".lower()
    needs_human = (
        priority == "P1"
        or result.confidence < LOW_CONFIDENCE
        or any(w in text for w in ESCALATION_WORDS)
    )
    return Triage(id=ticket.id, category=result.category, priority=priority,
                  summary=result.summary, needs_human=needs_human)
