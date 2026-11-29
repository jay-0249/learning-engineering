# Labs 6 and 7: imported by build_lab.py (kept separate so the main file stays readable)
from labkit import B, F, lab, table


def labs67(ROOT, M, T, CMP, CMP5, CMPF, G, ERR, ERR5, RECHECK, HARD, FL, expert, stuck, ci, P):
    def r(label, m):
        a, i, o = m["all"], m["test_iid"], m["test_ood"]
        return [label, ci(a), P(i["micro_f1"]), P(o["micro_f1"]), P(a["exact_match"]), P(a["json_valid"])]

    big = table(["System", "F1 all [95% CI]", "F1 iid", "F1 ood", "Exact", "JSON valid"],
                [r("Base 135M, zero-shot (273-token spec)", M["base_zero"]),
                 r("Base 135M, 2-shot (544-token prompt)", M["base_few"]),
                 r("LoRA r16, 2 epochs (11-token prompt)", M["lora_r16"]),
                 r("LoRA r16, 5 epochs (11-token prompt)", M["lora_r16_e5"]),
                 r("Frontier, zero-shot", M["frontier"])])

    def d(c):
        return f'{c["all"]["mean_diff"]:+.3f} [{c["all"]["ci95"][0]:+.3f}, {c["all"]["ci95"][1]:+.3f}]'

    paired = table(["Comparison (B − A), same 184 messages", "Δ micro-F1 [95% CI]", "iid", "ood", "P(B not better)"],
                   [[n, d(c), f'{c["test_iid"]["mean_diff"]:+.3f}', f'{c["test_ood"]["mean_diff"]:+.3f}', c["all"]["p_b_not_better"]]
                    for n, c in [("LoRA r16 (2 ep) − base 2-shot", CMP), ("LoRA r16 (5 ep) − LoRA r16 (2 ep)", CMP5),
                                 ("Frontier − LoRA r16 (5 ep)", CMPF)]])
    pf = M["lora_r16_e5"]["all"]["per_field_f1"]
    pf2 = M["lora_r16"]["all"]["per_field_f1"]
    pfb = M["base_few"]["all"]["per_field_f1"]
    fields = table(["Field", "Base 2-shot", "LoRA 2 ep", "LoRA 5 ep", "Frontier"],
                   [[k, P(pfb[k]), P(pf2[k]), P(pf[k]), P(M["frontier"]["all"]["per_field_f1"][k])] for k in pf])
    reg = table(["Check", "Base", "LoRA r16 (2 ep)", "LoRA r16 (5 ep)"],
                [["ARC-Easy, 200 questions (acc)", G["base"]["arc_easy_acc_200"], G["lora_r16"]["arc_easy_acc_200"], G["lora_r16_e5"]["arc_easy_acc_200"]],
                 ["Ordinary chat prompts answered in JSON (of 12)", G["base"]["json_replies_to_chat"], G["lora_r16"]["json_replies_to_chat"], G["lora_r16_e5"]["json_replies_to_chat"]]])

    def conf(e):
        return ", ".join(f"{k} ×{v}" for k, v in e["top_intent_confusions"][:3])

    l6 = lab(
        "l6", "Lab 6", "Before vs after: did it help, how sure are we, what broke?",
        "Goal: held-out scores with confidence intervals, a paired significance test, error analysis and a regression check. ~30 minutes.",
        '<p><b>What and why.</b> A single number on a test set is not proof. We report every system on the same 184 held-out messages (64 in-distribution, 120 from personas never seen in training), with bootstrap 95% CIs, then a <b>paired bootstrap</b> that asks “on the same messages, is B better than A, and by how much?”. '
        'Then we look <i>inside</i> the errors, and check the tuned model did not lose general skills (<b>regression</b>) or start answering everything in JSON (<b>format bleed</b>).</p>'
        + F(ROOT, "scripts/compare.py") + F(ROOT, "scripts/error_analysis.py") + F(ROOT, "scripts/general_bench.py")
        + B("uv run python scripts/evaluate.py --name lora_r16 --mode tuned --adapter runs/lora_r16\n"
            "uv run python scripts/compare.py base_few lora_r16\n"
            "uv run python scripts/error_analysis.py lora_r16\n"
            "uv run python scripts/general_bench.py --name lora_r16 --adapter runs/lora_r16")
        + stuck("if the tuned model scores ~0, check you passed <code>--mode tuned</code>: it must see the same 11-token system prompt it was trained with, not the long spec.")
        + expert("<b>Teacher-forced loss is not task accuracy.</b> The 2-epoch model had validation loss 0.097 (≈ 91% average probability on each correct next token) yet only " + P(M["lora_r16"]["all"]["exact_match"]) + " exact match. During validation the model is fed the true previous tokens; at generation time one wrong token (an invented intent like <code>update_postcode</code>) derails everything after it. Always gate on generated outputs.",
                 f"<b>Failure signature of an undertrained model (2 epochs):</b> invented intents ({ERR['schema_violations_by_field'].get('intent', 0)} schema violations on <code>intent</code>), majority-class collapse ({conf(ERR)}), and a ‘default’ date: “{ERR['most_common_wrong_dates'][0][0]}” was hallucinated {ERR['most_common_wrong_dates'][0][1]} times although it never appears in training. After 5 epochs: {conf(ERR5) or 'no repeated confusion'}.",
                 f"<b>Was the baseline treated fairly?</b> 11 zero-shot outputs started a JSON object and hit the 120-token cap. Re-running just those with 300 tokens gave {RECHECK['json_valid']:.0%} valid JSON and F1 {RECHECK['micro_f1']:.3f} on them (placeholder values like KF1234567 copied from the spec), so the cap did not hide a working baseline. The 2-shot baseline’s favourite error was copying the few-shot example’s reference KF5550123 into answers: examples leak.",
                 "<b>Regression checks scale up:</b> production teams run a fixed general suite (MMLU-style, instruction following, safety refusals) plus a sample of the previous version’s traffic on every new adapter, and block release on any significant drop. 200 ARC questions has a 95% CI of roughly ±7 points, so it detects only big breaks.",
                 "<b>Interview question:</b> “The tuned model beats the prompted baseline by 0.2 F1 with p &lt; 0.001. Ship it?” <i>Not on that alone: compare to the real alternative (the frontier at 0.998), look at exact match and the cost of each error type, check out-of-distribution personas and regressions, then decide with the cost model.</i>"),
        big + paired + fields
        + f'<p>Error analysis (2 epochs): parse status {ERR["status"]}; most hallucinated fields: {", ".join(f"{k} {v}" for k, v in sorted(ERR["hallucinated_fields"].items(), key=lambda x: -x[1])[:3])}. '
          f'After 5 epochs: parse status {ERR5["status"]}; hallucinated: {", ".join(f"{k} {v}" for k, v in sorted(ERR5["hallucinated_fields"].items(), key=lambda x: -x[1])[:3]) or "none"}.</p>'
        + reg
        + "<p><b>Hand-written hard set</b> (12 messages, <code>data/test_hard.jsonl</code>, labelled by hand):</p>"
        + table(["System", "F1 [95% CI]", "Exact", "JSON valid"],
                [["LoRA r16, 5 epochs", ci(HARD["e5"]), P(HARD["e5"]["exact_match"]), P(HARD["e5"]["json_valid"])],
                 ["Frontier, zero-shot", ci(HARD["frontier"]), P(HARD["frontier"]["exact_match"]), P(HARD["frontier"]["json_valid"])]])
        + "<p>What broke on the tuned model, read from its outputs: ‘sodium hypochlorite (corrosive)’ and ‘aerosol deodorant (UN1950)’ marked non-hazardous (neither is in the training goods list, and the aerosol case also lost its piece count); "
          "‘Next day if poss’ and ‘arrive today … same day’ read as standard; ‘twelve cartons, 96kg’ became 96 pieces; the quoted old booking (‘collected 3 March’) pulled the pickup date to 2026-03-01 instead of 14 April; two references made a tracking request into a reschedule; "
          "‘M41PE’ (no space) became ‘LHR’ and broke the JSON; ‘KF 731 0045’ was copied with its spaces (our scorer forgives spaces, the booking system might not). "
          "The model learnt our synthetic distribution, not the job. That is the generalisation gap fine-tuning on narrow synthetic data buys you.</p>",
        "<p>The paired bootstrap resamples messages and recomputes <i>both</i> systems on each resample, so message difficulty cancels out; that is why its interval on the difference is narrower than you would guess from the two separate CIs. "
        "ARC-Easy is scored by log-likelihood of each answer choice (no generation), so it measures knowledge the LoRA could have damaged, cheaply. Format bleed is tested with no system prompt, the situation where an over-trained adapter is most tempted to answer in JSON.</p>",
        "<p><b>lm-evaluation-harness</b> (EleutherAI) and <b>LightEval</b> (Hugging Face) for standard regression suites; <b>Inspect</b> (UK AISI) or <b>Promptfoo</b> for task evals with CI gates; <b>statsmodels</b> for McNemar’s test on paired exact-match outcomes.</p>",
        "<p>CIs of [0, 0]: every prediction failed to parse; read three raw outputs before anything else. Bootstrap slow: lower <code>iters</code> to 500 while iterating, use 2,000+ for the final report.</p>",
        "<p>Implement McNemar’s test on exact match for base 2-shot vs LoRA and compare its p-value with the paired bootstrap’s.</p>")

    def curve_rows():
        a = dict(T["lora_r16"]["loss"]); b = dict(T["lr2e-5"]["loss"]); c = dict(T["lora_r4"]["loss"])
        return [[s, f"{b[s]:.3f}", f"{c[s]:.3f}", f"{a[s]:.3f}"] for s in sorted(a) if s % 16 == 0]

    hp = table(["Run", "LR", "Rank", "Epochs", "Final val loss", "Test F1 all [95% CI]", "Exact", "JSON valid", "Train time"],
               [[n, f"{T[n]['lr']:.0e}".replace("e-0", "e-"), T[n]["rank"], T[n]["epochs"], f'{T[n]["eval_loss"][-1][1]:.3f}', ci(M[n]["all"]),
                 P(M[n]["all"]["exact_match"]), P(M[n]["all"]["json_valid"]), f'{T[n]["train_seconds"] / 60:.0f} min']
                for n in ("lr2e-5", "lora_r4", "lora_r16", "lora_r16_e5")])
    e5 = T["lora_r16_e5"]
    e5curve = table(["Step", "Epoch", "Train loss", "Val loss"],
                    [[s, f"{s / 32:.1f}", f"{dict(e5['loss'])[s]:.3f}", f"{v:.3f}"] for s, v in e5["eval_loss"]])
    l7 = lab(
        "l7", "Lab 7", "Hyperparameters: learning rate, rank, epochs, overfitting",
        "Goal: see with real runs why LoRA needs a higher learning rate, what rank buys, and when more epochs stop helping. ~2 hours of CPU (run in the background).",
        '<p><b>What and why.</b> <b>Hyperparameters</b> are the settings you choose rather than learn. Three matter most for LoRA: the <b>learning rate</b> (step size), the <b>rank</b> (how many directions the adapter can change), and the number of <b>epochs</b> (passes over the data). '
        'We change one at a time from the Lab 5 recipe and score each on the same test set. Same seed, same data order: only the named setting differs.</p>'
        + B("uv run python scripts/train.py --name lr2e-5 --lr 2e-5          # the full-fine-tuning default\n"
            "uv run python scripts/train.py --name lora_r4 --rank 4\n"
            "uv run python scripts/train.py --name lora_r16_e5 --epochs 5\n"
            "for n in lr2e-5 lora_r4 lora_r16_e5; do uv run python scripts/evaluate.py --name $n --mode tuned --adapter runs/$n; done")
        + stuck("runs take tens of minutes each on CPU; start them with <code>nohup … &amp;</code> and keep checkpoints on (they are, every 16 steps), so a restart resumes instead of starting over.")
        + expert("<b>Why LoRA wants ~10× the LR.</b> TRL’s PEFT guide recommends 2e-4 for LoRA SFT vs 2e-5 for full fine-tuning. B starts at zero, so the adapter’s output starts at zero and grows only as fast as the LR lets it; with few parameters, each must move further. At 2e-5 our loss crawled from 2.15 to 1.89 in 64 steps and the model learnt only “answer with some JSON”.",
                 "<b>Rank and alpha interact.</b> We kept alpha = 2 × rank, so the scale α/r stays 2. Because B starts at zero, the first updates to W scale with AᵀA, whose size grows with r: with α ∝ r a higher rank also behaves like a bigger early step, not just more capacity. Rank 4 (1.2M parameters) reached val loss 0.63 in 64 steps where rank 16 reached 0.10. LoRA Without Regret (Thinking Machines, Sep 2025) fixes α = 32 instead, finds the optimal LR then barely depends on rank, that LoRA’s optimal LR is consistently ~10× full fine-tuning’s, and that typical post-training datasets fit within LoRA’s capacity. Our CPU runs are step-limited, which is where these choices bite.",
                 "<b>Epochs and overfitting.</b> With 255 examples, 5 epochs means every example is seen 5 times. Watch the gap: if validation loss rises while training loss falls, stop at the minimum (keep <code>load_best_model_at_end=True</code> with <code>metric_for_best_model=\"eval_loss\"</code>). Validation here is one whole held-out persona, so it also warns when the model memorises training personas.",
                 "<b>Interview question:</b> “Your LoRA loss barely moves. Three hypotheses?” <i>LR too low for LoRA (full-FT default), adapters not attached to the right modules (trainable count tiny or zero), or all labels masked (loss on 0 tokens). Check trainable parameters, a decoded batch of labels, then an LR sweep.</i>"),
        hp + "<p><b>Why LR 2e-5 and rank 4 score ~0: format, not values.</b> <code>scripts/format_ladder.py</code> counts how far each run’s outputs get:</p>"
        + table(["Run", "Starts like JSON", "Decodes as JSON object", "Exactly our 9 keys", "Schema-valid", "Mean output chars"],
                [[n, FL[n]["starts_like_json"], FL[n]["decodes_as_json_object"], FL[n]["has_exactly_our_9_keys"], FL[n]["schema_valid"], FL[n]["mean_output_chars"]]
                 for n in ("base_zero", "lr2e-5", "lora_r4", "lora_r16", "lora_r16_e5")])
        + "<p>Both near-zero runs learnt <i>that</i> the answer is JSON (144 and 184 of 184 outputs start like JSON) but not <i>which</i> JSON: none uses our nine keys, and most run past the 120-token cap (≈300 characters) inventing keys like <code>\"service_location\"</code> or <code>\"color\"</code>, so only 14 and 31 even decode. "
          "That is undertraining: their validation losses (1.87 and 0.63) never reached the 0.10 where the schema appears. The scorer gives zero because there are no fields to compare, not because values were nearly right. Raising the cap would not help: no decodable output has our nine keys (rank 4 averages 2.4 of them).</p>"
        + "<p>Training loss at the same steps (2 epochs each):</p>"
        + table(["Step", "LR 2e-5, r16", "LR 2e-4, r4", "LR 2e-4, r16"], curve_rows())
        + "<p>5-epoch run, validation every 16 steps:</p>" + e5curve,
        "<p>The three failed or partial runs show a ladder of what a model learns first: valid-looking JSON of any shape (LR 2e-5, val loss 1.87), then compact JSON with invented keys (rank 4, 0.63), then our schema with wrong values (rank 16 at 2 epochs, 0.10), then mostly right values (5 epochs). Each rung needs loss to fall further, so on a fixed step budget the LR and rank decide which rung you reach.</p>",
        "<p><b>Sweeps:</b> Optuna or Ray Tune with <code>Trainer.hyperparameter_search</code>; <b>W&amp;B Sweeps</b> for tracking; on GPU, run 4–8 short trials in parallel. Rules of thumb from the PEFT/TRL docs and practice: LR 1e-4 to 3e-4, rank 8–64, alpha = r or 2r, 1–5 epochs for small datasets, cosine schedule with a few percent warm-up.</p>",
        "<p>Loss NaN or exploding: LR too high; halve it. Val loss rising from the first evaluation: data leakage or label noise, not hyperparameters; recheck Lab 3.</p>",
        "<p>Train 5 epochs with rank 4 and with rank 32. Does the rank gap close once both are trained to convergence?</p>")
    return l6, l7
