---
name: ship-check
description: Pre-merge checklist for an LLM feature - tests, evals, review, secrets and cost. Run before opening a PR.
disable-model-invocation: true
---
Run the pre-merge checklist and report each item as PASS/FAIL with evidence:
1. Tests: run the project's test command (from CLAUDE.md) and show the summary line.
2. Evals: run the eval gate and show the metrics line.
3. Review: delegate the current diff to the reviewer subagent; list blockers/majors.
4. Secrets: confirm no .env, keys or tokens are in `git diff --cached` or `git diff`.
5. Cost: estimate tokens per request for any new LLM call and note the model used.
Finish with SHIP or DO NOT SHIP and the reasons.
