"""Collect measured snippets (speed probes, pytest, masking, example outputs) into results/lab_extra.json
for build_lab.py. Speed numbers were printed by scripts/speed_probe.py runs recorded in the ledger."""
import html
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(os.path.join(ROOT, p)).read()  # noqa: E731
pred = lambda n: [json.loads(l) for l in rd(f"results/preds_{n}.jsonl").splitlines()]  # noqa: E731

z, f, t = pred("base_zero"), pred("base_few"), pred("lora_r16_e5")
i = 0  # the first test_iid message, shown for every system
ex = {"message": z[i]["message"], "base_zero": z[i]["output"][:300], "base_few": f[i]["output"][:300],
      "tuned": t[i]["output"], "gold": json.dumps(z[i]["gold"], separators=(",", ":"))}
leak = sum("KF5550123" in r["output"] for r in f)
base_examples = ("<p>One test message, four answers:</p><pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere\">"
                 + html.escape(f"MESSAGE: {ex['message']}\n\nZERO-SHOT 135M: {ex['base_zero']}\n\n2-SHOT 135M: {ex['base_few']}\n\n"
                               f"LoRA 135M (5 ep): {ex['tuned']}\n\nGOLD: {ex['gold']}") + "</pre>"
                 + f"<p>The 2-shot model copied the example’s reference <code>KF5550123</code> into <b>{leak}</b> of 184 answers.</p>")
extra = {
    # contended box (other labs running, load avg ~15-20) vs quieter box after a restart (load ~6-10)
    "gflops": {"1": 135.0, "2": 248.2, "4": 4.6},
    "gflops_quiet": {"1": 135.1, "2": 297.0, "3": 387.5, "4": 393.5},
    "fwdbwd_fp32_2thr": 10.77, "fwdbwd_bf16_2thr": 7.63, "fwdbwd_fp32_4thr": 32.13,
    "fwdbwd_fp32_2thr_quiet": 5.41, "fwdbwd_bf16_2thr_quiet": 2.24, "gen_tok_s": 13.4,
    "sync_tail": html.escape(" + torch==2.15.0+cpu\n + transformers==5.23.0\n + trl==1.18.2\n + peft==0.21.3 ... (54 packages, 9.9 s)"),
    "pytest": html.escape("$ uv run pytest -q\n" + rd("results/pytest.txt").strip()),
    "masking": html.escape(rd("results/masking.txt").strip()),
    "adapter_mb": round(os.path.getsize(os.path.join(ROOT, "runs/lora_r16/adapter_model.safetensors")) / 1e6, 1),
    "base_examples": base_examples, "few_shot_leaks": leak,
}
open(os.path.join(ROOT, "results/lab_extra.json"), "w").write(json.dumps(extra, indent=1))
print("ok", leak)
