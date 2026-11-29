"""promptfoo python assertion: reuse the SAME code graders as pytest (one source of truth)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.graders import CRITICAL, grade, passed  # noqa: E402
from inbox_assist.schema import parse  # noqa: E402

GOLD = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "data/golden.jsonl").read_text().splitlines()}


def get_assert(output, context):
    item = GOLD[context["vars"]["id"]]
    out, strict, err = parse(output)
    g = grade(item, {"raw": output, "strict_json": strict, "parse_error": err,
                     "output": out.model_dump() if out else None})
    failed = [k for k, v in g.items() if v is False]
    return {"pass": passed(g, CRITICAL) and not failed,
            "score": sum(v is not False for v in g.values()) / len(g),
            "reason": "all graders pass" if not failed else "failed: " + ", ".join(failed),
            "named_scores": {"critical": float(passed(g, CRITICAL))}}
