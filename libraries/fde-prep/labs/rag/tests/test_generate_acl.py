import pytest

from larkdocs.acl import acl_filter
from larkdocs.chunking import Chunk
from larkdocs.generate import ABSTAIN, answer, build_prompt, parse


class FakeLLM:
    """Offline stand-in for get_llm(): returns a canned reply and records the prompt."""
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def complete(self, prompt, system=""):
        self.prompts.append(prompt)
        return self.reply


CH = [Chunk("shift-swaps#02", "shift-swaps", "Swaps need 12 hours notice.", "", {"updated": "2026-07-21"}),
      Chunk("api-v1-rate-limits#00", "api-v1-rate-limits", "60 per minute", "",
            {"updated": "2025-01-10", "status": "deprecated"})]


def test_prompt_numbers_sources_and_marks_deprecated():
    p = build_prompt("q?", CH)
    assert "[1] (doc=shift-swaps; updated=2026-07-21)" in p and "status=deprecated" in p


def test_citations_map_to_chunk_ids_and_bad_numbers_are_reported():
    a = parse("At least 12 hours [1]. Also [7].", CH)
    assert a.citations == ["shift-swaps#02"] and a.invalid_citations == [7] and not a.abstained


def test_abstention_detected_and_no_llm_call_without_sources():
    assert parse(ABSTAIN, CH).abstained
    llm = FakeLLM("should not be called")
    assert answer("anything", [], llm).abstained and llm.prompts == []


def test_acl_roles_and_fail_closed():
    assert acl_filter("public") == {"audience": ["public"]}
    assert "internal" in acl_filter("internal")["audience"]
    with pytest.raises(ValueError):
        acl_filter("admin")
