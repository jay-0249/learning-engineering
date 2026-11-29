---
name: add-endpoint
description: Add a new HTTP endpoint to the TriageDesk FastAPI app with a pydantic model, a test and a CLAUDE.md-compliant implementation. Use when the user asks for a new API route.
argument-hint: "<METHOD /path> <what it does>"
---
Add the endpoint: $ARGUMENTS

Follow this checklist in order and show the test output at the end:
1. Read `src/triagedesk/api.py` and `src/triagedesk/models.py`.
2. Write a failing test first in `tests/test_api.py` using `TestClient` and `FakeLLM` (see [template.md](template.md)).
3. Add request/response models to `models.py` if needed.
4. Implement the route inside `create_app()`; business logic goes in a module, not the route.
5. Run `uv run pytest -q` until green, then `uv run ruff check .`.
6. Reply with: files changed, the test you added, and the passing test output.
