# Models, subagents and cost

## Route work to the cheapest model that does it well
| Model | Use it for |
|---|---|
| Haiku | Mechanical work: cleaning or segmenting text, per-item extraction with clear definitions, stats, format checks, cheap headless test runs (`claude -p --model haiku`). |
| Sonnet | Per-item coding and first-pass analysis, ordinary web research, drafting individual sections. |
| OpenAI Codex CLI (where installed and allowed) | Bulk coding across many items, lookups Claude's tools refuse, and an independent second coder. |
| Fable 5.2 / Opus | Judgement-heavy work only: synthesis, close readings, rubric and patterns, animation design, final findings, orchestration. |

Spot-check about 10% of cheaper models' output, and move a batch up one tier if it fails. Log the
model and approximate tokens per task when the work is large.

## Subagents
- **Delegate bulk work** (research, analysis, writing many sections, visual QA) to keep the main
  conversation clean.
- **Brief them like peers:**
  - the goal and the user's standing rules (point them to this skill);
  - the exact files and where output goes;
  - what not to touch;
  - the verification required;
  - the report format.
- **Run in parallel** when parts are independent. Before asking them to commit, tell them to stage
  only their own files.
- **Never pass a subagent's claims to the user unverified.** Spot-check the numbers and look at
  the screenshots.

## Budgets
- **Labs:** about $1.50 in model calls each, cached so reruns are free.
- **Skill tests:** under $1.
- **Always report actual spend.**
