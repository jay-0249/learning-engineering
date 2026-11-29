"""Prove the OTLP export arrived: read our spans back out of a local Phoenix.

    # terminal 1 (own venv, so Phoenix's many deps stay out of the project)
    uv venv ../phoenix-env/.venv && uv pip install --python ../phoenix-env/.venv/bin/python arize-phoenix==22.0.1
    ../phoenix-env/.venv/bin/phoenix serve
    # terminal 2
    OTLP=http://127.0.0.1:6006/v1/traces uv run python scripts/demo.py
    uv run python scripts/phoenix_check.py
"""
import collections
import json
import sys

import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:6006"


def main():
    print("phoenix version:", requests.get(f"{BASE}/arize_phoenix_version", timeout=5).text)
    spans = requests.get(f"{BASE}/v1/projects/default/spans", params={"limit": 1000},
                         timeout=10).json()["data"]
    traces = {s["context"]["trace_id"] for s in spans}
    kinds = collections.Counter((s["name"].split(" ")[0], s["span_kind"]) for s in spans)
    print(f"spans: {len(spans)}  traces: {len(traces)}")
    for (name, kind), n in sorted(kinds.items()):
        print(f"  {name:<14} -> span_kind {kind:<10} x{n}")
    llm = next(s for s in spans if s["span_kind"] == "LLM")
    mapped = {k: v for k, v in llm["attributes"].items() if k.startswith(("llm.", "session."))}
    print("attributes Phoenix derived from gen_ai.* on one LLM span:")
    print(json.dumps(mapped, indent=1)[:900])


if __name__ == "__main__":
    main()
