"""A LangChain chat model over llm_adapter.get_llm(), with tool calling via a JSON protocol.

Why: LangChain's provider packages (langchain-anthropic etc.) need an API key. This wrapper
lets the same graph run on any text-in/text-out backend (here the logged-in Claude CLI) by
describing the tools in the system prompt and parsing one JSON object back into
AIMessage.tool_calls. Providers with native tool calling do this for you, more reliably.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool

from .db import ROOT
from .llm_adapter import get_llm

PROTOCOL = """You are the decision-making core of a tool-using agent.
Reply with exactly ONE JSON object and nothing else (no prose, no code fences):
{"content": "<text for the user, may be empty>", "tool_calls": [{"name": "<tool>", "args": {...}}]}
Put several independent read calls in one reply if useful. Use "tool_calls": [] when finished.
Only use tools listed below, with arguments matching their JSON schema."""

_LOCK = threading.Lock()


def _render(m: BaseMessage) -> str:
    if isinstance(m, HumanMessage):
        return f"USER: {m.content}"
    if isinstance(m, AIMessage):
        calls = [{"name": c["name"], "args": c["args"], "id": c["id"]} for c in m.tool_calls]
        return "ASSISTANT: " + json.dumps({"content": m.content, "tool_calls": calls})
    if isinstance(m, ToolMessage):
        return f"TOOL RESULT ({m.name}, id {m.tool_call_id}): {m.content}"
    return f"{m.type.upper()}: {m.content}"


def parse_reply(text: str) -> dict:
    """Pull the JSON object out of a reply; tolerate code fences and stray prose."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        i, j = t.find("{"), t.rfind("}")
        if i == -1 or j <= i:
            raise
        return json.loads(t[i:j + 1])


class ClaudeCLIChatModel(BaseChatModel):
    model_name: str = "haiku"
    sample: int = 0          # part of the cache key: trial k of an eval gets its own sample
    tools: list[dict] = []
    tool_choice: str | None = None
    cache_file: str = str(ROOT / "data" / "llm_cache.json")

    @property
    def _llm_type(self) -> str:
        return "json-tool-protocol"

    def bind_tools(self, tools, *, tool_choice: str | None = None, **kwargs: Any):
        return self.model_copy(update={"tools": [convert_to_openai_tool(t) for t in tools],
                                       "tool_choice": tool_choice})

    # -- cache: identical (model, sample, prompt) -> identical reply, free on rerun
    def _cached(self, system: str, prompt: str) -> tuple[str, float, bool]:
        key = hashlib.sha256(json.dumps([self.model_name, self.sample, system, prompt]).encode()
                             ).hexdigest()
        path = Path(self.cache_file)
        with _LOCK:
            cache = json.loads(path.read_text()) if path.exists() else {}
        if key in cache:
            return cache[key]["text"], 0.0, True
        llm = get_llm()
        text = llm.complete(prompt, system=system)
        cost = llm.usage.cost_usd
        with _LOCK:
            cache = json.loads(path.read_text()) if path.exists() else {}
            cache[key] = {"text": text, "cost": cost}
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(cache))
        return text, cost, False

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None,
                  **kwargs: Any) -> ChatResult:
        sys_parts = [PROTOCOL, "TOOLS:\n" + json.dumps([t["function"] for t in self.tools])]
        if self.tool_choice:
            names = [t["function"]["name"] for t in self.tools]
            sys_parts.append(f"You MUST call exactly one of these tools now: {names}.")
        sys_parts += [m.content for m in messages if isinstance(m, SystemMessage)]
        system = "\n\n".join(sys_parts)
        prompt = "\n".join(_render(m) for m in messages if not isinstance(m, SystemMessage))
        prompt += "\nReply with the next JSON object."
        text, cost, cached = self._cached(system, prompt)
        try:
            data = parse_reply(text)
        except (json.JSONDecodeError, ValueError):
            fix = prompt + f"\nYour last reply was not valid JSON:\n{text[:500]}\nReply again."
            text, c2, cached2 = self._cached(system, fix)
            cost += c2
            try:
                data = parse_reply(text)
            except (json.JSONDecodeError, ValueError):
                data = {"content": text, "tool_calls": []}
        digest = hashlib.sha1(prompt.encode()).hexdigest()[:6]
        calls = [{"name": c.get("name", ""), "args": c.get("args") or {},
                  "id": f"call_{digest}_{i}", "type": "tool_call"}
                 for i, c in enumerate(data.get("tool_calls") or []) if isinstance(c, dict)]
        msg = AIMessage(content=str(data.get("content") or ""), tool_calls=calls,
                        response_metadata={"cost_usd": cost, "cached": cached,
                                           "model_name": self.model_name})
        return ChatResult(generations=[ChatGeneration(message=msg)])
