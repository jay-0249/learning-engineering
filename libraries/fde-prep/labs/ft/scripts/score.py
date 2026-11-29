"""Re-score any cached predictions file without re-running the model: score.py <name>"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from evaluate import score_file  # noqa: E402

splits = ("test_hard",) if any("hard" in a for a in sys.argv[1:]) else ("test_iid", "test_ood")
for name in sys.argv[1:]:
    m = score_file(Path(f"results/preds_{name}.jsonl"), splits)
    Path(f"results/metrics_{name}.json").write_text(json.dumps(m, indent=1))
    for s, v in m.items():
        print(f"{name:14s} {s:9s} n={v['n']:3d} F1={v['micro_f1']:.3f} {v['micro_f1_ci95']} "
              f"exact={v['exact_match']:.3f} json_valid={v['json_valid']:.3f}")
    print("per-field F1 (all):", m["all"]["per_field_f1"])
