# TriageDesk

Support-ticket triage API. Spec: @SPEC.md

## Commands
- Install: `uv sync`
- Tests (offline, fake LLM): `uv run pytest -q`
- Eval gate: `uv run python evals/run_eval.py` (must print GATE PASS)
- Lint/format: `uv run ruff check . && uv run ruff format .`
- Run API: `uv run uvicorn triagedesk.api:create_app --factory --reload`

## Conventions
- Business rules live in `src/triagedesk/triage.py`, never in the prompt.
- Every LLM output is validated with pydantic (`ModelTriage`) before use.
- Redact PII with `redact()` before text reaches the model or the database.
- Tests must not call the network: use `FakeLLM`.

## Gotchas
- `FakeLLM` matches keywords only inside `<ticket>`; the prompt itself mentions every category.
- Never read or edit `.env` (hooks block it).
