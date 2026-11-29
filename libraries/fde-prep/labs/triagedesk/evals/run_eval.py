"""Run the triage eval. Usage: python evals/run_eval.py [--real] [--summary]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from triagedesk.llm import AnthropicLLM, FakeLLM  # noqa: E402
from triagedesk.models import Ticket  # noqa: E402
from triagedesk.triage import triage  # noqa: E402


def main() -> int:
    llm = AnthropicLLM() if "--real" in sys.argv else FakeLLM()
    cases = [json.loads(x) for x in Path(__file__).with_name("cases.jsonl").read_text().splitlines() if x]
    correct, p1_hit, p1_total, misses = 0, 0, 0, []
    for c in cases:
        r = triage(Ticket(**{k: c[k] for k in ("id", "subject", "body", "customer_tier")}), llm)
        correct += r.category == c["expect_category"]
        if r.category != c["expect_category"]:
            misses.append(f'{c["id"]}: expected {c["expect_category"]}, got {r.category}')
        if c["expect_p1"]:
            p1_total += 1
            p1_hit += r.priority == "P1"
    acc, p1_recall = correct / len(cases), (p1_hit / p1_total if p1_total else 1.0)
    print(f"cases={len(cases)} category_accuracy={acc:.0%} p1_recall={p1_recall:.0%}")
    if "--summary" not in sys.argv:
        for m in misses:
            print("MISS", m)
    ok = acc >= 0.9 and p1_recall == 1.0
    print("GATE", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
