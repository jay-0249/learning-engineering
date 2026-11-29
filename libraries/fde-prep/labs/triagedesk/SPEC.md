# TriageDesk: spec

Support teams receive thousands of tickets a day. TriageDesk classifies each ticket,
sets a priority, writes a one-line summary, and flags tickets a human must see.

## API
- POST /triage  {id, subject, body, customer_tier}  ->  {id, category, priority, summary, needs_human}
- GET  /stats   ->  counts by category and priority

## Rules (business logic the model must not override)
1. category is one of: billing, bug, outage, account, how_to, other
2. priority is P1..P4. Any ticket mentioning an outage for an "enterprise" customer is P1.
3. needs_human is true for P1, for low model confidence, and for legal/refund threats.
4. Emails and card-like numbers are redacted before text reaches the model or the database.
5. Invalid model output is repaired once; if still invalid, return category "other", needs_human true.

## Quality bar
- Unit tests pass offline (fake LLM, no network).
- Eval: >= 90% category accuracy and 100% P1 recall on evals/cases.jsonl.
