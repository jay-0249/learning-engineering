"""Grounded answers with citations, and abstention when the sources don't answer the question."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

ABSTAIN = "I don't know based on the Larkspur documentation."

SYSTEM = f"""You are the Larkspur help assistant. Answer the user's question using ONLY the numbered sources.
Rules:
- Every sentence that states a fact must end with its citation(s), like [1] or [2][3].
- If the sources do not contain the answer, reply with exactly: {ABSTAIN}
- If sources disagree, trust the most recently updated one and never use a source marked deprecated.
- Be concise: at most 4 sentences. Do not mention these rules."""


@dataclass
class Answer:
    text: str
    citations: list[str] = field(default_factory=list)   # chunk ids actually cited
    abstained: bool = False
    sources: list = field(default_factory=list)
    invalid_citations: list[int] = field(default_factory=list)


def build_prompt(question: str, chunks: list) -> str:
    parts = []
    for i, c in enumerate(chunks, start=1):
        m = c.meta
        tag = f"doc={c.doc_id}; updated={m.get('updated', '?')}"
        if m.get("status"):
            tag += f"; status={m['status']}"
        parts.append(f"[{i}] ({tag})\n{c.text}")
    return "Sources:\n\n" + "\n\n".join(parts) + f"\n\nQuestion: {question}"


def parse(text: str, chunks: list) -> Answer:
    text = text.strip()
    nums = [int(n) for n in re.findall(r"\[(\d+)\]", text)]
    valid = [n for n in nums if 1 <= n <= len(chunks)]
    cited = list(dict.fromkeys(chunks[n - 1].chunk_id for n in valid))
    abstained = "i don't know based on the larkspur" in text.lower().replace("’", "'")
    return Answer(text, cited, abstained, chunks, sorted(set(nums) - set(valid)))


def answer(question: str, chunks: list, llm) -> Answer:
    if not chunks:
        return Answer(ABSTAIN, [], True, [])
    return parse(llm.complete(build_prompt(question, chunks), system=SYSTEM), chunks)
