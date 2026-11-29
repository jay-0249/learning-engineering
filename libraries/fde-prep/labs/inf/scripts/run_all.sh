#!/usr/bin/env bash
# Run every lab experiment in order; each writes results/<name>.json and a log line.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
for exp in first anatomy prefill sweep quant kv determinism structured prod; do
  echo "=== $exp $(date +%H:%M:%S) load $(cut -d' ' -f1 /proc/loadavg)"
  uv run python -m servekit.experiments.$exp 2>&1 | tee results/$exp.txt
done
uv run python -m servekit.capacity | tee results/capacity.txt
