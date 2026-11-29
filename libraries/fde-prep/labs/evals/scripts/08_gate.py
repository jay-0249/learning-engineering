"""CLI for the release gate. Usage: EVAL_OFFLINE=1 uv run python scripts/08_gate.py v2 v1"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from inbox_assist.gate import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
