"""Answer eval: generate cited answers for every question, then grade them.

    uv run python evals/run_answers.py            # ACL off (shows the leak on q55)
    uv run python evals/run_answers.py --acl      # ACL on
    uv run python evals/run_answers.py --acl --full   # + dedup + freshness (the shipped configuration)
Deterministic checks: abstention on unanswerable/ACL questions, citation validity, citation hit.
LLM-judge checks (same cached get_llm()): faithfulness to the sources and correctness vs reference.
"""
from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from larkdocs.generate import build_prompt
from larkdocs.llm_cache import CachedLLM
from larkdocs.metrics import hits, load_questions
from larkdocs.pipeline import Assistant, Settings

JUDGE_SYSTEM = "You are a strict grader for a customer-support assistant. Reply with JSON only."
JUDGE = """Grade the ASSISTANT ANSWER.

QUESTION: {q}
REFERENCE ANSWER (from a human expert): {ref}
SOURCES THE ASSISTANT WAS GIVEN (exactly as it saw them, with doc ids and dates):
{sources}

ASSISTANT ANSWER: {ans}

Return JSON with exactly these keys:
"faithful": true if every factual claim in the answer is supported by the SOURCES (ignore the reference here), else false.
"correct": "yes" if the answer agrees with the REFERENCE on the key facts, "partial" if it is incomplete or partly wrong, "no" if it is wrong or refuses.
"reason": one short sentence."""


def judge(llm, q, ans) -> dict:
    # Bug we hit: the judge first saw bare chunk text without the "updated=" tags the generator saw,
    # so it marked "the 2024 page is superseded" as unsupported. Show the judge the same prompt.
    src = build_prompt(q["question"], ans.sources).split("\n\nQuestion:")[0]
    raw = llm.complete(JUDGE.format(q=q["question"], ref=q["answer"], sources=src, ans=ans.text), JUDGE_SYSTEM)
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        return json.loads(m.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"faithful": None, "correct": None, "reason": f"unparseable: {raw[:80]}"}


def main(acl: bool, full: bool = False, judge_n: int | None = None):
    llm = CachedLLM()
    st = Settings(enforce_acl=acl, dedup=full)
    st.retrieval.freshness = full
    a = Assistant(st, llm=llm)
    qs = load_questions()
    with ThreadPoolExecutor(4) as ex:
        answers = list(ex.map(lambda q: a.ask(q["question"], q["role"]), qs))
    rows = []
    answerable = [(q, x) for q, x in zip(qs, answers) if q["type"] not in ("unanswerable", "acl")]
    to_judge = answerable[:judge_n] if judge_n else answerable
    with ThreadPoolExecutor(4) as ex:
        verdicts = list(ex.map(lambda qa: judge(llm, *qa), to_judge))
    vmap = {q["id"]: v for (q, _), v in zip(to_judge, verdicts)}
    for q, x in zip(qs, answers):
        cited = [c for c in x.sources if c.chunk_id in x.citations]
        rows.append({"id": q["id"], "type": q["type"], "role": q["role"], "abstained": x.abstained,
                     "citation_hit": bool(q["gold"]) and sum(hits(cited, q["gold"])) > 0,
                     "invalid_citations": x.invalid_citations,
                     "leaked_internal": any(c.meta.get("audience") == "internal" for c in x.sources)
                     and q["role"] != "internal",
                     "answer": x.text, **vmap.get(q["id"], {})})
    ans_rows = [r for r in rows if r["id"] in vmap]
    unans = [r for r in rows if r["type"] == "unanswerable"]
    acl_rows = [r for r in rows if r["type"] == "acl"]
    pct = lambda n, d: f"{n}/{d} ({100 * n / max(d, 1):.0f}%)"  # noqa: E731
    report = {
        "acl_enforced": acl, "dedup_and_freshness": full,
        "correct_yes": pct(sum(r.get("correct") == "yes" for r in ans_rows), len(ans_rows)),
        "correct_partial": pct(sum(r.get("correct") == "partial" for r in ans_rows), len(ans_rows)),
        "faithful": pct(sum(r.get("faithful") is True for r in ans_rows), len(ans_rows)),
        "citation_hit": pct(sum(r["citation_hit"] for r in ans_rows), len(ans_rows)),
        "false_abstain": pct(sum(r["abstained"] for r in ans_rows), len(ans_rows)),
        "abstain_on_unanswerable": pct(sum(r["abstained"] for r in unans), len(unans)),
        "acl_question_abstained": pct(sum(r["abstained"] for r in acl_rows), len(acl_rows)),
        "questions_with_internal_chunks_for_non_internal_user": sum(r["leaked_internal"] for r in rows),
        "invalid_citations": sum(len(r["invalid_citations"]) for r in rows),
        "llm": llm.record_run(f"answers acl={acl} full={full}"),
    }
    print(json.dumps(report, indent=1))
    Path("results").mkdir(exist_ok=True)
    tag = ("acl" if acl else "noacl") + ("_full" if full else "")
    Path(f"results/answers_{tag}.json").write_text(json.dumps({"report": report, "rows": rows}, indent=1))


if __name__ == "__main__":
    main(acl="--acl" in sys.argv, full="--full" in sys.argv)
