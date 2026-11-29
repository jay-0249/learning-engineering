---
name: write-eval
description: Add eval cases for a failure mode or new behaviour to the project's eval set, then run the eval gate. Use when a quality bug is found or a rule changes.
argument-hint: "<failure mode or behaviour to cover>"
---
Find the project's eval set and runner (look in CLAUDE.md first, then evals/).
Add 3-5 realistic cases covering: $ARGUMENTS, including one hard or ambiguous case.
Never use real personal data. Run the eval, report before/after numbers and misses.
If the gate fails, explain what would fix it; never lower thresholds.
