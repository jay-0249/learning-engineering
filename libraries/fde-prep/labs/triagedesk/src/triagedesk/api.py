import os

from fastapi import FastAPI

from .llm import AnthropicLLM, FakeLLM
from .models import Ticket, Triage
from .store import Store
from .triage import triage


def create_app(llm=None, store: Store | None = None) -> FastAPI:
    llm = llm or (AnthropicLLM() if os.environ.get("ANTHROPIC_API_KEY") else FakeLLM())
    store = store or Store()
    app = FastAPI(title="TriageDesk")

    @app.post("/triage", response_model=Triage)
    def post_triage(ticket: Ticket) -> Triage:
        result = triage(ticket, llm)
        store.save(result)
        return result

    @app.get("/stats")
    def get_stats() -> dict:
        return store.stats()

    return app
