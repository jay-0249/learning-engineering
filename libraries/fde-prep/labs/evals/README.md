# Inbox Assist evals (Fenmoor Health, fictional)

An evaluation harness for an LLM feature: triage a patient's portal message (urgency + queue + red
flags) and draft a reply that staff check before sending. All patients, messages and the company
are synthetic.

## One-command setup and check (offline, $0)

    uv sync && EVAL_OFFLINE=1 uv run pytest -q && EVAL_OFFLINE=1 uv run python scripts/08_gate.py v2 v1

`EVAL_OFFLINE=1` makes any LLM cache miss an error, so nothing is called or paid for.
The committed cache (`data/cache/llm_cache.json`) holds every model call used in the lab.

## Re-run the pipeline (uses the cache; new prompts/rubrics cost money)

    uv run python scripts/00_generate_messages.py      # corpus (122 messages incl. 20 hand-written edge cases)
    uv run python scripts/01_run_system.py v1          # run the feature
    uv run python scripts/02_error_analysis.py tally   # failure taxonomy from human open codes
    uv run python scripts/03_build_golden.py           # golden set + dev/test split
    uv run python scripts/04_grade_code.py v2          # code graders with Wilson CIs
    uv run python scripts/05_judge_validate.py v3 holdout   # judge vs human labels (TPR/TNR/kappa)
    uv run python scripts/05b_judge_consistency.py v3  # judge self-agreement
    uv run python scripts/06_compare_prompts.py test   # v1 vs v2: McNemar, paired bootstrap, sample size
    uv run python scripts/01_run_system.py v2 5 && uv run python scripts/07_pass_k.py v2 5
    uv run python scripts/09_monitor.py                # monitoring simulation (drift, sampling)
    uv run python scripts/10_cost_report.py            # what the evals cost
    npx -y promptfoo@0.126.0 eval -c promptfooconfig.yaml --no-cache   # same graders in promptfoo

LLM backend: `get_llm()` in `src/inbox_assist/llm_adapter.py` (default: logged-in `claude -p`,
model `haiku`; `LLM_BACKEND=anthropic` with `ANTHROPIC_API_KEY` needs `uv sync --extra live`).

## Layout

- `src/inbox_assist/` feature (`assistant.py`), contract (`schema.py`), `graders.py`, `judge.py`,
  `stats.py`, `gate.py`, disk cache (`cache.py`)
- `data/` messages, golden set + changelog, outputs, human labels with rationale, error analysis, reports
- `tests/` offline tests incl. the regression gate; `.github/workflows/evals.yml` CI
