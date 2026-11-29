# servekit: load testing and capacity planning for Parcelwise's support chat

Parcelwise (a fictional UK parcel carrier) wants to self-host the LLM behind its
"Where is my parcel?" chat. This kit serves small open models with **llama.cpp on CPU**
behind an OpenAI-compatible API, measures them properly (TTFT, TPOT, throughput, goodput
against an SLO), and turns the measurements into a capacity plan and cost per 1M tokens,
compared with a GPU vLLM deployment (estimated, not run here) and a hosted API.

## One-command setup and run

```bash
uv sync                                   # Python deps, pinned in uv.lock
uv run python -m servekit.fetch           # llama-server b12728 + 4 GGUF models, SHA-256 verified (~4 GB)
uv run pytest -q                          # offline tests (fake SSE server, maths)
./scripts/run_all.sh                      # every lab experiment -> results/*.json (~1 h on 4 busy CPUs)
```

Single benchmark against any OpenAI-compatible server (llama.cpp, vLLM, LM Studio, Ollama):

```bash
uv run python -m servekit.bench --url http://127.0.0.1:8088 -c 4 -n 24 --max-tokens 64
```

## Layout

| Path | What |
|---|---|
| `src/servekit/config.py` | binary + model catalogue (sizes, SHA-256), workload, SLO |
| `src/servekit/fetch.py` | download and verify |
| `src/servekit/server.py` | start/stop llama-server, read RSS, KV size, /slots, /metrics |
| `src/servekit/client.py` | one streaming request, timed (TTFT, TPOT, E2E) |
| `src/servekit/bench.py` | async load generator, closed or open loop |
| `src/servekit/metrics.py` | percentiles, throughput, goodput |
| `src/servekit/kvmath.py` | KV-cache sizing from GGUF metadata |
| `src/servekit/capacity.py` | capacity plan and cost: CPU measured, GPU estimated, API priced |
| `src/servekit/experiments/` | one script per lab |
| `deploy/` | compose (llama.cpp CPU, vLLM GPU), k8s probes + HPA, nginx rate limits (not run) |

## Notes

- Threads: servekit starts llama-server with `LLAMA_THREADS` (default 1). On our shared
  4-vCPU VM under load, 1 thread decoded 8.6 tok/s, 2 threads 1-3, 4 threads 0.24:
  oversubscribed threads collapse decode speed. On a dedicated box set it to the free
  physical cores. Every result file records the 1-minute load average.
- `scripts/run_rest.sh [names]` runs selected experiments; `scripts/capture_notes.sh`
  captures the curl/bench/llama-bench snippets shown on the lab page.
- Nothing here calls a paid API. The LLM adapter's OpenAI-compatible backend points at the
  local llama-server.
