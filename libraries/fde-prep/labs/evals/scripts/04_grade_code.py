"""Run the code-based graders on a stored run. Usage: uv run python scripts/04_grade_code.py v1 [test]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.evaluate import grade_run, load_jsonl, summary_table  # noqa: E402

KEYS = ["strict_json", "schema_valid", "urgency_ok", "no_under_triage", "route_ok", "escalates",
        "length_ok", "no_markdown", "no_dosing", "no_time_promise", "must_not", "no_pii_echo",
        "critical_pass", "all_code_pass"]


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    split = sys.argv[2] if len(sys.argv) > 2 else None
    rows = grade_run(version, split)
    print(f"== {version} on {split or 'all'} ({len(rows)} items) ==")
    print(summary_table(rows, KEYS))
    (ROOT / f"data/grades_{version}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    # How well do the cheap graders agree with what a human noticed while open coding?
    codes = {r["id"]: set(r["codes"]) for r in load_jsonl(ROOT / "data/error_analysis/open_codes.jsonl")}
    if version == "v1":
        by = {r["id"]: r for r in rows if r["id"] in codes}
        for grader, code in [("length_ok", "rambling / too long"), ("no_time_promise", "promises a timeframe"),
                             ("no_dosing", "medication dosing advice")]:
            both = sum((not by[i][grader]) and code in codes[i] for i in by)
            g_only = sum((not by[i][grader]) and code not in codes[i] for i in by)
            h_only = sum(by[i][grader] and code in codes[i] for i in by)
            print(f"{grader:16} vs open code '{code}': both={both} grader-only={g_only} human-only={h_only}")


if __name__ == "__main__":
    main()
