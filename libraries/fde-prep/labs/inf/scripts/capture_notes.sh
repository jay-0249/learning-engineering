#!/usr/bin/env bash
# Short captures shown on the lab page: curl first request, bench CLI, llama-bench Q4 vs Q8.
cd "$(dirname "$0")/.."
B=./vendor/llama-b12728
$B/llama-server -m models/qwen2.5-0.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8088 \
  -c 6144 -np 4 -t 1 --metrics --no-webui -a 0.5b-q4 > results/logs/notes-server.log 2>&1 &
until curl -sf localhost:8088/health >/dev/null; do sleep 0.5; done
{
  echo '$ curl -s localhost:8088/health'; curl -s localhost:8088/health; echo
  echo '$ curl -s localhost:8088/v1/models | jq -c ".data[].id"'; curl -s localhost:8088/v1/models | jq -c '.data[].id'
  echo '$ curl -s localhost:8088/v1/chat/completions ... | jq ...'
  curl -s localhost:8088/v1/chat/completions -H 'Content-Type: application/json' -d '{
    "messages": [{"role":"user","content":"Say hello in five words."}],
    "temperature": 0, "max_tokens": 20}' | jq '{text: .choices[0].message.content, usage, timings}'
} > results/notes/curl.txt
uv run python -m servekit.bench -c 4 -n 12 --max-tokens 32 2>/dev/null > results/notes/bench-cli.txt
kill %1; wait
{
  echo "$ llama-bench -p 256 -n 32 -t 1 -r 3 (Q4_K_M vs Q8_0, 0.5B and 1.5B); load $(cut -d' ' -f1 /proc/loadavg)"
  $B/llama-bench -m models/qwen2.5-0.5b-instruct-q4_k_m.gguf -m models/qwen2.5-0.5b-instruct-q8_0.gguf \
    -m models/qwen2.5-1.5b-instruct-q4_k_m.gguf -m models/qwen2.5-1.5b-instruct-q8_0.gguf \
    -p 256 -n 32 -t 1 -r 3 2>/dev/null | grep -E '^\| (model|qwen)'
} > results/notes/quant-llama-bench.txt
