"""Deterministic stand-ins for a chat model, built on langchain_core's fake models."""
from __future__ import annotations

import json
import re
from typing import Any, Iterator

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult


class FakeToolCallingModel(GenericFakeChatModel):
    """The docs' pattern: GenericFakeChatModel has no bind_tools, so return self.

    Replies come from an iterator, one per call, so it only suits a single process run.
    """

    def bind_tools(self, tools, **kwargs):
        return self

    def _stream(self, messages, stop=None, run_manager=None, **kwargs) -> Iterator[ChatGenerationChunk]:
        """Bug we hit: the parent's _stream only emits text chunks, so a tool-call-only reply
        streams NOTHING ("No generations found in stream") once stream_mode="messages" makes
        LangChain call the model in streaming mode. Emit text word by word, then tool calls."""
        msg = self._generate(messages, stop=stop, run_manager=run_manager, **kwargs
                             ).generations[0].message
        for tok in re.split(r"(\s)", msg.content) if msg.content else []:
            chunk = ChatGenerationChunk(message=AIMessageChunk(content=tok, id=msg.id))
            if run_manager:
                run_manager.on_llm_new_token(tok, chunk=chunk)
            yield chunk
        yield ChatGenerationChunk(message=AIMessageChunk(
            content="", id=msg.id, chunk_position="last",
            tool_call_chunks=[{"name": c["name"], "args": json.dumps(c["args"]), "id": c["id"],
                               "index": i, "type": "tool_call_chunk"}
                              for i, c in enumerate(msg.tool_calls)]))


class ScriptedChatModel(FakeToolCallingModel):
    """Picks reply N by counting AI messages already in the prompt.

    Unlike an iterator, this gives the same answer after a crash and resume in a new
    process (the checkpoint already holds the earlier AI turns), so replay is deterministic.
    """

    script: list[AIMessage]
    messages: Any = iter(())  # unused; required field on the parent

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None,
                  **kwargs) -> ChatResult:
        n = sum(isinstance(m, AIMessage) for m in messages)
        msg = self.script[min(n, len(self.script) - 1)]
        return ChatResult(generations=[ChatGeneration(message=msg.model_copy())])


def call(name: str, args: dict, id: str) -> dict:
    return {"name": name, "args": args, "id": id, "type": "tool_call"}


def ai(*calls: dict, text: str = "") -> AIMessage:
    return AIMessage(content=text, tool_calls=list(calls))


def record(shipment_id, category, needs_human=False, summary="done", msg="Sorted.") -> AIMessage:
    """What a model returns for with_structured_output(Resolution): one forced tool call."""
    return ai(call("Resolution", {"shipment_id": shipment_id, "category": category,
                                  "summary": summary, "customer_message": msg,
                                  "needs_human": needs_human}, "rec"))


def damaged_credit_script() -> list[AIMessage]:
    """LK-1001: look up, check policy, propose a £40 credit (needs approval), summarise."""
    return [
        ai(call("get_shipment", {"shipment_id": "LK-1001"}, "c1"),
           call("get_tracking", {"shipment_id": "LK-1001"}, "c2")),
        ai(call("check_credit_eligibility", {"shipment_id": "LK-1001", "reason": "damaged"}, "c3")),
        ai(call("issue_credit", {"shipment_id": "LK-1001", "amount_gbp": 40.0,
                                 "reason": "damaged"}, "c4")),
        ai(text="Credited £40 for the damaged parcel LK-1001."),
        record("LK-1001", "damaged", summary="Damaged at MAN; £40 credit issued."),
    ]
