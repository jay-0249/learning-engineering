# ExceptionDesk (parcelops)

A delivery-exception agent for **Larkspur Parcels** (a fictional UK carrier), built with
LangGraph 1.2 as an explicit `StateGraph`: real tools over SQLite, human approval before risky
writes (`interrupt()` / `Command(resume=...)`), a durable SQLite checkpointer, retries,
timeouts and an error handler, idempotent writes, streaming, a long-term Store, offline tests
with fake chat models, and a scenario eval with pass^k.

## One-command setup and run

```bash
uv sync && uv run parcelops seed && uv run pytest -q           # 35 tests, offline, ~7 s
```

Real-model run (uses the logged-in Claude CLI through `llm_adapter.get_llm()`; replies cached in
`data/llm_cache.json`, so reruns are free):

```bash
uv run parcelops run --thread t1 --customer C-202 "Parcel LK-1001 arrived smashed"
uv run parcelops state  --thread t1                 # paused at 'review'?
uv run parcelops resume --thread t1 --approve       # or --reject "why" / --edit '{"amount_gbp": 30}'
uv run python evals/run_eval.py --k 3               # 11 scenarios x 3 trials, pass@1 / pass^k
```

Offline demos: `scripts/l1_state_basics.py`, `scripts/crash_demo.py [sync|exit] [--no-idempotency]`,
`scripts/stream_demo.py`. Add `--model fake` to the CLI to use the scripted model.

Layout: `src/parcelops/{db,tools,state,graph,cli_model,fakes,cli}.py`, `tests/`, `evals/`, `scripts/`.
