#!/usr/bin/env bash
# Run the named experiments in order (default: all after anatomy).
cd "$(dirname "$0")/.."
for e in ${@:-prefill sweep quant kv determinism structured prod}; do
  echo "=== $e $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  uv run python -m servekit.experiments.$e 2>&1 | grep -v UV_NATIVE | tee results/$e.txt
done
