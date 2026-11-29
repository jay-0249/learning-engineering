"""Build vs buy: when does a self-hosted fine-tuned 135M model beat calling a frontier model?

Measured inputs come from results/*.json. ASSUMPTIONS are explicit and editable below.
"""
import json
from pathlib import Path

fr = json.loads(Path("results/frontier_cost.json").read_text())
sv = json.loads(Path("results/serve.json").read_text())
tr = json.loads(Path("results/train_lora_r16_e5.json").read_text())   # the model we would ship
gen = json.loads(Path("results/generate_data.log").read_text().strip().splitlines()[-1])

# ---- ASSUMPTIONS (change these for your situation) ----
HAIKU_IN, HAIKU_OUT = 0.10 / 1e6, 0.50 / 1e6   # $/token, Claude Haiku 5.5 list price (Nov 2026)
CLI_OVERHEAD_TOKENS = 1390     # measured: `claude -p "Say OK"` reported ~1393 input tokens
VM_PER_HOUR = 0.15             # a 4-vCPU cloud VM, on-demand (illustrative, check your provider)
ENGINEER_DAYS, DAY_RATE = 3, 800   # build + eval + deploy + first month of upkeep (illustrative)

calls = fr["new_calls"]
api_in = fr["input_tokens"] / calls - CLI_OVERHEAD_TOKENS
api_out = fr["output_tokens"] / calls
per_call_api = api_in * HAIKU_IN + api_out * HAIKU_OUT
per_call_cli = fr["cost_per_call_usd"]

vm_month = VM_PER_HOUR * 730
capacity_month = sv["msgs_per_hour_batched"] * 730
one_off = gen["cost_usd"] + ENGINEER_DAYS * DAY_RATE

res = {
    "frontier_per_call_measured_cli_usd": per_call_cli,
    "frontier_per_call_api_estimate_usd": round(per_call_api, 6),
    "frontier_tokens_per_call_api_estimate": {"in": round(api_in), "out": round(api_out)},
    "tuned_vm_month_usd": round(vm_month, 2),
    "tuned_capacity_msgs_per_month_one_vm": capacity_month,
    "tuned_marginal_usd_per_msg_at_full_load": round(vm_month / capacity_month, 7),
    "one_off_build_usd": round(one_off, 2),
    "data_generation_usd": gen["cost_usd"],
    "training_cpu_minutes": round(tr["train_seconds"] / 60, 1),
    # break-even monthly volume where API spend == always-on VM spend (ignores one-off cost)
    "breakeven_msgs_per_month_vs_api": int(vm_month / per_call_api),
    "breakeven_msgs_per_month_vs_cli_price": int(vm_month / per_call_cli),
    # months to pay back the one-off build at 1M msgs/month
    "payback_months_at_1M_per_month": round(one_off / max(1e-9, 1e6 * per_call_api - vm_month), 1)
    if 1e6 * per_call_api > vm_month else "never at this volume",
}
Path("results/cost_model.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
