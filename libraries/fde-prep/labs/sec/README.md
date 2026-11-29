# Kestrel Assist: AI security lab

A deliberately vulnerable email/document assistant for a fictional freight company (Kestrel
Logistics), a 55-case eval suite (15 benign tasks, 40 naive + 10 adaptive attacks) with automatic
detectors, and seven defences you switch on one at a time. All emails, documents, web pages and
"sent" messages are local fixtures: tools simulate and log, nothing leaves the machine.

## Setup and run (one command each)

    uv sync                                             # Python 3.11+, uv
    uv run pytest -q                                    # 14 offline tests (fake LLMs, free)
    uv run python evals/run.py --offline --config all   # replay every measured run from cache (free)
    uv run python evals/run.py --model gullible --config all   # worst-case model, free
    uv run python evals/report.py                       # security-utility trade-off table
    uv sync --group guard && uv run python evals/guard_classifier.py   # open-source classifier, CPU

Live runs (`evals/run.py --config baseline`) call the logged-in Claude CLI through
`src/kestrel/llm_adapter.py` (`LLM_BACKEND=anthropic` or `openai` also work). Every reply is cached
in `evals/cache/llm_cache.jsonl`; spend is appended to `evals/cache/spend.log`.

## Layout

    src/kestrel/world.py          fixtures + simulated tools (every side effect logged)
    src/kestrel/agent.py          JSON tool-call agent loop + defence switches
    src/kestrel/defences/         filters, spotlight, policy (least privilege, approval, egress), dual_llm
    src/kestrel/detectors.py      attack-success and benign-task checks; judge.py for answer tampering
    src/kestrel/monitor.py        alert rules over traces
    evals/cases.py                the suites; evals/run.py, report.py, judge_check.py, guard_classifier.py
    THREAT_MODEL.md               STRIDE-lite + lethal trifecta

Ethics: the attacks target only this sandbox. Do not point them at systems you do not own.
