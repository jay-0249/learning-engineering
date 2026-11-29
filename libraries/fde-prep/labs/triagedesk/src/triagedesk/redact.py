import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")


def redact(text: str) -> str:
    """Remove emails and card-like numbers before text reaches the model or the database."""
    return CARD.sub("[CARD]", EMAIL.sub("[EMAIL]", text))
