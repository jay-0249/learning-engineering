# shipwatch: an observable LLM agent

Kestrel Freight (fictional) runs a shipment-status assistant: retrieval over help-centre
articles, three tools (`track_shipment`, `port_status`, `open_ticket`) and two LLM calls per
question (plan, then answer). This repo instruments it by hand with OpenTelemetry using the
**GenAI semantic conventions** (github.com/open-telemetry/semantic-conventions-genai, read
25 Nov 2026; every `gen_ai.*` name is still *Development* status).

## One-command setup and checks

```bash
uv sync && uv run pytest -q          # 41 offline tests, in-memory exporters, no LLM calls
```

## Run things

| Command | What it does | Cost |
|---|---|---|
| `uv run python scripts/demo.py` | 10 real questions via `get_llm()` (Claude CLI, Haiku); spans to `runs/demo-spans.jsonl`, JSON logs to `runs/demo-logs.jsonl` | ~$0.009 first run, $0 after (cache in `.cache/llm.json`) |
| `uv run python scripts/demo.py --fake` | same, offline | $0 |
| `OTLP=http://127.0.0.1:6006/v1/traces uv run python scripts/demo.py` | also export over OTLP/HTTP (e.g. to Phoenix) | $0 if cached |
| `uv run python scripts/phoenix_check.py` | read spans back from Phoenix's REST API | $0 |
| `uv run python scripts/judge_online.py --phoenix http://127.0.0.1:6006` | sampled LLM-as-judge + user feedback events; annotations to Phoenix | ~$0.003 first run |
| `uv run python scripts/loadgen.py` | 72 simulated hours (17k requests, 88k spans) with three planted incidents | $0 (FakeLLM) |
| `uv run python scripts/slo_report.py` | SLOs, error budget, multi-window burn-rate alerts | $0 |
| `uv run python scripts/sampling_report.py` | head vs tail sampling on the load run | $0 |
| `uv run python scripts/dashboard.py` | terminal dashboard; panel queries in `dashboards/shipwatch.json` | $0 |
| `uv run python -m shipwatch.http_entry` | HTTP endpoint on :8088 honouring W3C `traceparent` | cached |

Phoenix (local OTLP backend) lives in its own venv so its dependencies stay out of this project:

```bash
uv venv ../phoenix-env/.venv && uv pip install --python ../phoenix-env/.venv/bin/python arize-phoenix==22.0.1
PHOENIX_WORKING_DIR=../phoenix-env/work ../phoenix-env/.venv/bin/phoenix serve   # UI on :6006
```

## Layout

- `src/shipwatch/agent.py` the agent and its spans; `telemetry.py` providers, exporters, instruments
- `semconv.py` every attribute/metric name in one place; `pricing.py` tokens to dollars
- `redaction.py` allow-list + regex scrubbing, `RedactingSpanExporter`; `logging_setup.py` JSON logs with trace ids
- `spanstats.py` percentiles/error rate/tokens/cost from spans; `slo.py` burn-rate alerting
- `sampling.py` head decision + `TailSamplingProcessor`; `quality.py` judge sampling, evaluation and feedback events
- `llm_adapter.py` shared adapter (one addition: `usage.last` with token details); `llms.py` FakeLLM + disk cache
