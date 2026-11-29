---
name: write-eval
description: Add eval cases to evals/cases.jsonl for a failure mode or new behaviour, then run the eval gate. Use when a bug is found in triage quality or a rule changes.
argument-hint: "<failure mode or behaviour to cover>"
allowed-tools: Read, Edit, Bash(uv run python evals/run_eval.py *)
---
Current eval status:
!`uv run python evals/run_eval.py --summary`

Add 3-5 eval cases to `evals/cases.jsonl` covering: $ARGUMENTS

Rules:
- One JSON object per line with id, subject, body, customer_tier, expect_category, expect_p1.
- Use realistic wording, including one hard or ambiguous case.
- Never put real emails or card numbers in cases.
- Run `uv run python evals/run_eval.py` and report the before/after numbers and any MISS lines.
- If the gate now fails, explain which rule or prompt change would fix it; do not change thresholds.
