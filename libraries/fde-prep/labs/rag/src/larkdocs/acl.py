"""Who may see what. Enforced as a retrieval filter, BEFORE anything reaches the LLM."""

ROLE_AUDIENCES = {
    "public": ["public"],                          # anonymous visitor on the help centre
    "customer": ["public", "customer"],            # signed-in admin of a paying workspace
    "internal": ["public", "customer", "internal"],  # Larkspur support agent
}


def acl_filter(role: str) -> dict:
    if role not in ROLE_AUDIENCES:
        raise ValueError(f"unknown role {role!r}")     # fail closed: never default to 'see all'
    return {"audience": ROLE_AUDIENCES[role]}
