"""Build the Fine-tuning lab page from the REAL project files and result JSONs.

    python3 build_lab.py   ->  ../../notes/ft-lab-body.html
Every code block is read from disk with F(), every number from results/*.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
from labkit import B, F, code, ex, lab, page, table  # noqa: E402

ROOT = HERE
OUT = os.path.join(HERE, "..", "..", "notes", "ft-lab-body.html")


def R(name):
    return json.load(open(os.path.join(ROOT, "results", name)))


def P(x, d=3):
    return f"{x:.{d}f}"


def ci(m):
    lo, hi = m["micro_f1_ci95"]
    return f"{m['micro_f1']:.3f} <span class=\"muted\">[{lo:.3f}, {hi:.3f}]</span>"


def expert(*items):
    """Collapsible expert layer: production trade-offs, failure modes, an interview question."""
    body = "".join(f"<p>{i}</p>" for i in items)
    return f'<details><summary><b>Expert notes</b></summary>{body}</details>'


def stuck(text):
    return f'<p class="muted"><b>If you’re stuck:</b> {text}</p>'


def steps(*s):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in s) + "</ol>"


# ---------- results ----------
gen = json.loads(open(os.path.join(ROOT, "results/generate_data.log")).read().strip().splitlines()[-1])
SPL = json.loads(open(os.path.join(ROOT, "results/splits.json")).read())
SPOT = R("spot_check.json")
FR = R("frontier_cost.json")
FRH = R("frontier_cost_test_hard.json")
SPEND = gen["cost_usd"] + FR["cost_usd_new_calls"] + FRH["cost_usd_new_calls"] + 0.0031  # + one pilot batch and one smoke call
M = {n: R(f"metrics_{n}.json") for n in ("base_zero", "base_few", "frontier", "lora_r16", "lr2e-5", "lora_r4", "lora_r16_e5")}
T = {n: R(f"train_{n}.json") for n in ("lora_r16", "lr2e-5", "lora_r4", "lora_r16_e5")}
TIME = {n: R(f"timing_{n}.json") for n in ("base_zero", "base_few", "lora_r16", "lora_r16_e5")}
CMP = R("compare_base_few_vs_lora_r16.json")
CMP5 = R("compare_lora_r16_vs_lora_r16_e5.json")
CMPF = R("compare_lora_r16_e5_vs_frontier.json")
G = {n: R(f"general_{n}.json") for n in ("base", "lora_r16", "lora_r16_e5")}
ERR, ERR5 = R("errors_lora_r16.json"), R("errors_lora_r16_e5.json")
RECHECK = R("recheck_truncated.json")
SV = R("serve.json")
SV_NAME = "lora_r16_e5"
COST = R("cost_model.json")
HARD = {"frontier": R("metrics_frontier_test_hard.json")["all"], "e5": R("metrics_lora_r16_e5_hard.json")["all"]}
FL = R("format_ladder.json")
EXTRA = R("lab_extra.json")

# ---------- primer ----------
PRIMER = '''<p class="sub">Read once, then refer back. Every term used later is defined here first, with a tiny number you can check.</p>
<div class="grid g2">
<div class="box y" style="min-width:0"><h3>Prompting vs fine-tuning</h3><p><b>Prompting</b> is handing a temp a laminated checklist with every job: flexible, but you pay to re-read the checklist every time. <b>Fine-tuning</b> is training a new hire until the checklist is second nature: costly up front, then fast and cheap per job. Here the “checklist” is a 273-token extraction spec (544 tokens of prompt with two examples); the fine-tuned model gets an 11-token system prompt instead.</p></div>
<div class="box" style="min-width:0"><h3>Model, parameters, base vs instruct</h3><p>A language model is a function with millions of adjustable numbers (<b>parameters</b>, or weights) that predicts the next token. SmolLM2-135M has 134.5 million: at 4 bytes each (fp32) that is about 540 MB. An <b>instruct</b> model has already been fine-tuned once to follow chat instructions; we tune it a second time for one narrow job.</p></div>
<div class="box" style="min-width:0"><h3>Tokens and the chat template</h3><p>Models read <b>tokens</b> (word pieces; “Kestrel” may be 2–3 tokens). A <b>chat template</b> is the exact text wrapper that turns a list of messages into one string, e.g. <code>&lt;|im_start|&gt;user … &lt;|im_end|&gt;</code>. Train and serve with different wrappers and the model sees a format it never learned.</p></div>
<div class="box" style="min-width:0"><h3>Loss, and loss masking</h3><p><b>Loss</b> measures surprise: cross-entropy of the true next token. Loss 2.0 means the model gave the right token about e<sup>−2.0</sup> ≈ 14% probability on average; loss 0.1 means ≈ 90%. <b>Loss masking</b> sets the prompt tokens’ labels to −100 so only the answer is graded: like marking an exam on the answers, not on whether the student copied the questions neatly.</p></div>
<div class="box y" style="min-width:0"><h3>LoRA (Low-Rank Adaptation)</h3><p>Instead of changing a big weight matrix W, LoRA freezes it and learns a small correction B·A, like sticky notes on a textbook. For one 576×576 matrix, full tuning changes 331,776 numbers; LoRA with <b>rank</b> r = 16 learns 16 × (576 + 576) = 18,432. The <b>adapter</b> (all the sticky notes) is a few MB and can be merged back into W for serving.</p></div>
<div class="box" style="min-width:0"><h3>Learning rate, batch, step, epoch</h3><p>The <b>learning rate</b> (LR) is the step size of each update. A <b>batch</b> is the examples averaged per update (8 here); one update is a <b>step</b>; one pass over the training set is an <b>epoch</b>. 255 examples ÷ 8 = 32 steps per epoch. LoRA needs roughly 10× the LR of full fine-tuning (TRL docs: 2e-4 vs 2e-5).</p></div>
<div class="box" style="min-width:0"><h3>Overfitting and held-out data</h3><p><b>Overfitting</b> is memorising the practice paper instead of learning the subject: training loss keeps falling while loss on unseen data stops improving or rises. So we keep a <b>validation</b> set (to watch during training) and a <b>test</b> set nobody looks at until the end. We split by <b>persona</b> (writing style) so the test set includes styles training never saw.</p></div>
<div class="box" style="min-width:0"><h3>Field-level F1</h3><p>Each non-null field is a fact to extract. <b>Precision</b> = of the facts the model wrote, how many were right; <b>recall</b> = of the true facts, how many it got. F1 is their harmonic mean. Toy: 8 true facts, model writes 9, 7 correct → P = 7/9, R = 7/8, F1 = 2·7/(2·7+2+1) = 0.824. A hallucinated reference costs precision; a missed postcode costs recall.</p></div>
<div class="box" style="min-width:0"><h3>Confidence intervals and the bootstrap</h3><p>A score on 184 messages is an estimate. The <b>bootstrap</b> resamples the 184 messages with replacement 2,000 times and recomputes F1 each time; the middle 95% of those values is the <b>95% CI</b>. A <b>paired</b> bootstrap compares two models on the same resampled messages, which is far more sensitive than comparing two separate CIs.</p></div>
<div class="box p" style="min-width:0"><h3>Bugs we hit while building this</h3><p>4 torch threads ran <b>~50× slower</b> than 2 on a shared box; <code>warmup_ratio</code> is gone in Transformers 5 (use a float <code>warmup_steps</code>); Trainer logs now print numbers as strings; a killed 40-minute eval lost everything until we made it resumable; the LLM writer copied our hint text verbatim; an unlabelled-looking date “12/02” fooled even the frontier model; a self-matching <code>pgrep</code> queued a job that waited for itself; a machine restart killed two 40-minute training runs with no checkpoints; <code>--bf16</code> on this CPU changed nothing (bit-identical losses); <code>apply_chat_template(tokenize=True)</code> now returns a dict, not a list. Each lesson sits in the lab where it happened.</p></div>
</div>'''

LABS = []

# ---------- Lab 0: setup ----------
LABS.append(lab(
    "l0", "Lab 0", "Set up a reproducible CPU training environment",
    "Goal: a pinned, CPU-only Python environment that can load the model and run a training step. ~20 minutes.",
    '<p><b>What and why.</b> A <b>virtual environment</b> is a private folder of Python packages for one project, so versions never clash with another project. '
    '<b>Pinning</b> means writing exact versions (<code>trl==1.18.2</code>) so the lab behaves the same next month; the <b>lock file</b> (<code>uv.lock</code>) pins every indirect dependency too. '
    'PyTorch publishes a separate CPU-only wheel (about 200 MB instead of several GB of CUDA libraries), so we point <code>uv</code> at that index for torch only.</p>'
    + steps("Install <code>uv</code> (<code>curl -LsSf https://astral.sh/uv/install.sh | sh</code>) and Python 3.12 or 3.13.",
            "Create the project and save this <code>pyproject.toml</code>, then run <code>uv sync</code>.",
            "Copy the shared <code>llm_adapter.py</code> into <code>src/freightparse/</code> (we added token counting to it for the cost lab).")
    + F(ROOT, "pyproject.toml")
    + '<p>We pinned versions that had been out for at least a week (TRL 1.19.0 was released the day we built this; 1.18.2 had a week of bug reports behind it). '
      'Check what is current with <code>curl -s https://pypi.org/pypi/trl/json</code>.</p>'
    + expert("<b>Threads on shared hardware.</b> PyTorch defaults to one thread per core. On our 4-vCPU box shared with other jobs, a 2048×2048 matmul ran at "
             f"<b>{EXTRA['gflops']['1']} GFLOPS with 1 thread, {EXTRA['gflops']['2']} with 2, and {EXTRA['gflops']['4']} with 4</b>: every op waits for its slowest thread, and with oversubscription one thread is always descheduled. "
             "All our scripts read <code>FT_THREADS</code> (default 2). On a dedicated machine, benchmark 4.",
             "<b>Reproducibility in production</b> means more than pins: record the model <i>revision</i> (a commit hash on the Hub), the dataset hash, the seed and the exact command for every run. Our <code>results/train_*.json</code> keeps hyperparameters next to the curve.",
             "<b>Interview question:</b> “Training is 10× slower on the new box with more cores. First check?” <i>Thread oversubscription: compare <code>torch.get_num_threads()</code> with free cores and other processes; then BLAS backend and CPU flags (AVX-512/AMX).</i>"),
    '<pre class="mono" style="white-space:pre-wrap">' + EXTRA["sync_tail"] + '</pre>'
    + f"<p>Speed probe (<code>scripts/speed_probe.py</code>, 4×256 tokens, forward + backward, full model): <b>{EXTRA['fwdbwd_fp32_2thr']} s</b> fp32 and <b>{EXTRA['fwdbwd_bf16_2thr']} s</b> bf16 with 2 threads; with 4 threads it took {EXTRA['fwdbwd_fp32_4thr']} s. Generation ran at about {EXTRA['gen_tok_s']} tokens/s single-stream.</p>",
    "<p><code>uv sync</code> resolves once and writes <code>uv.lock</code>; the explicit <code>pytorch-cpu</code> index stops uv from pulling CUDA wheels for a machine with no GPU. "
    "Separating the CPU index from PyPI (<code>explicit = true</code>) means only torch comes from it.</p>",
    "<p><b>pip + venv</b> with a <code>requirements.txt</code> works; <b>conda/mamba</b> if you need non-Python libraries; <b>Docker</b> when the target is a server. For GPU work, <b>Unsloth</b> ships its own tuned install. uv is simply the fastest way to get a locked, repeatable environment.</p>",
    "<p>CUDA wheels downloading: you missed <code>[tool.uv.sources]</code>. <code>torch==2.15.0+cpu</code> should appear in <code>uv sync</code> output. Training absurdly slow: set <code>FT_THREADS=1</code> or <code>2</code> and re-measure.</p>",
    "<p>Run <code>scripts/speed_probe.py</code> with 1, 2 and 4 threads on your own machine and pick the fastest.</p>"))

# ---------- Lab 1: task + eval first ----------
LABS.append(lab(
    "l1", "Lab 1", "Define the task and the eval before any model",
    "Goal: a strict JSON contract and a scorer you trust, with tests. ~45 minutes.",
    '<p><b>What and why.</b> Kestrel Freight’s booking desk gets messages like “pls move coll on KF3771312 to 7 Jan”. The booking system needs nine fields. '
    'Before training anything we write down <i>exactly</i> what a correct answer is (the <b>schema</b>) and how we score an answer (the <b>eval</b>). If you skip this, every later number is an opinion. '
    '<b>Pydantic</b> is a Python library that checks data against a declared shape; <code>extra="forbid"</code> rejects unknown keys and <code>strict=True</code> refuses to turn the string "4" into the number 4.</p>'
    + F(ROOT, "src/freightparse/schema.py")
    + '<p>The scorer gives partial credit per field, pools facts into a micro-F1, and resamples <i>messages</i> (not fields) for confidence intervals, because the nine fields in one message succeed or fail together.</p>'
    + F(ROOT, "src/freightparse/metrics.py")
    + '<p>Tests pin down the behaviour, including the tricky cases (fenced JSON, hallucinated fields, strict types) and a fake LLM for the data pipeline:</p>'
    + F(ROOT, "tests/test_core.py")
    + '<p>Run: <code>uv run pytest -q</code></p>'
    + stuck("if <code>Field(pattern=...)</code> on an optional string errors, check you are on Pydantic 2; the pattern applies only when the value is a string.")
    + expert("<b>Three metrics, three questions.</b> JSON validity asks “can the pipeline even parse it?”; field F1 asks “how many facts are right?”; exact match asks “how many messages need no human touch?”. Business cost usually tracks exact match (a booking with one wrong postcode is a wrong booking), so report all three.",
             "<b>Normalisation is policy.</b> We forgive case and spaces in postcodes and “1,200” vs 1200; we do <i>not</i> forgive 2026-12-02 for 2026-02-12. Write these rules down before seeing model outputs, or you will unconsciously tune the scorer to the model.",
             "<b>Why resample messages?</b> Fields within a message are correlated (a misread message usually breaks several). Bootstrapping fields would pretend you have 9× more independent evidence and give CIs that are too narrow.",
             "<b>Interview question:</b> “Your extractor has 0.95 F1 but ops say it is useless. How?” <i>F1 is per fact; with 9 fields, 0.95 per-field accuracy can mean only ~63% of messages fully right (0.95⁹). Report exact match and per-field F1 weighted by business cost.</i>"),
    f'<pre class="mono" style="white-space:pre-wrap">{EXTRA["pytest"]}</pre><p>The fake-LLM test proves three properties without any network: 60 writer calls for 12 personas × 40 messages, a second run makes <b>0</b> calls (cache), and no persona appears in both train and test.</p>',
    "<p>The contract is the single source of truth: training targets are produced by <code>json.dumps(gold)</code> in a fixed key order, and every model’s output goes through the same <code>parse()</code>. Because the scorer existed first, nothing about it was chosen to flatter a model.</p>",
    "<p><b>Structured outputs / constrained decoding</b> (Anthropic and OpenAI JSON schema modes, <b>Outlines</b>, <b>XGrammar</b>, llama.cpp grammars) guarantee valid JSON at decode time; they do not guarantee correct <i>values</i>. <b>DeepEval</b>, <b>Promptfoo</b> and <b>Inspect</b> are eval harnesses if you want dashboards; for extraction, a 100-line scorer you can read is usually better.</p>",
    "<p>All tests failing on import: run from the project root so <code>uv</code> installs the package (<code>[tool.uv] package = true</code>).</p>",
    "<p>Add a cost-weighted score: a wrong <code>hazardous</code> flag (dangerous goods on the wrong vehicle) costs 20× a wrong piece count.</p>"))

# ---------- Lab 2: baselines ----------
def row(name, label, m):
    a, i, o = m["all"], m["test_iid"], m["test_ood"]
    return [label, ci(a), P(i["micro_f1"]), P(o["micro_f1"]), P(a["exact_match"]), P(a["json_valid"])]


BASE_TABLE = table(["System", "F1 all [95% CI]", "F1 iid", "F1 ood", "Exact", "JSON valid"],
                   [row("base_zero", "SmolLM2-135M, zero-shot", M["base_zero"]),
                    row("base_few", "SmolLM2-135M, 2-shot", M["base_few"]),
                    row("frontier", f"Frontier (Claude {FR['model'].title()} 5.5), zero-shot", M["frontier"])])

LABS.append(lab(
    "l2", "Lab 2", "Baselines: is fine-tuning even needed?",
    "Goal: measure the cheapest options first: the small model prompted, and a frontier model prompted. ~40 minutes of compute.",
    '<p><b>What and why.</b> A <b>baseline</b> is the score you get without the expensive thing. If a well-written prompt already works, fine-tuning is waste. '
    '<b>Zero-shot</b> means instructions only; <b>few-shot</b> adds worked examples to the prompt. We try both on the 135M model, and the same spec on a frontier model through <code>get_llm()</code>, recording its cost and latency.</p>'
    + F(ROOT, "src/freightparse/prompts.py")
    + F(ROOT, "src/freightparse/infer.py")
    + F(ROOT, "scripts/evaluate.py")
    + F(ROOT, "scripts/frontier_baseline.py")
    + '<p>Run:</p>' + B("uv run python scripts/evaluate.py --name base_zero --mode zero\n"
                        "uv run python scripts/evaluate.py --name base_few  --mode few\n"
                        "uv run python scripts/frontier_baseline.py && uv run python scripts/score.py frontier")
    + stuck("batched generation needs <b>left</b> padding for decoder-only models (<code>tok.padding_side = \"left\"</code>); with right padding the model continues from pad tokens and outputs garbage for every row but the longest.")
    + expert("<b>Make the baseline strong.</b> A weak baseline makes any fine-tune look good. We gave the frontier model the full spec and zero examples and it was already near-perfect, which tells you the task is learnable, and that the case for fine-tuning here is cost, latency and data control, not capability.",
             "<b>Circularity warning.</b> Our messages were <i>written</i> by a Claude model (Lab 3), and a Claude model extracts them. Same-family writer and reader share phrasing habits, which flatters the frontier baseline; see the investigation in Verify. In production, score on real customer messages.",
             f"<b>Its 3 errors are instructive:</b> “12/02” read as 2 December (US order) for a UK customer; “2 boxes wet through” filled <code>pieces</code> although our label policy leaves it null for damage reports (a labelling-policy question, not a model bug); one missed origin postcode.",
             "<b>Interview question:</b> “Prompted GPT/Claude scores 99.8% F1. Why would you still fine-tune a small model?” <i>Cost at volume, latency, data residency/offline operation, vendor independence, and a fixed behaviour you version yourself. Only if those matter more than the quality gap and the engineering cost.</i>"),
    BASE_TABLE
    + f'<p>Frontier cost: <b>{FR["new_calls"]} calls, ${FR["cost_usd_new_calls"]:.4f}</b> (${FR["cost_per_call_usd"]:.6f}/call through the CLI), p50 latency <b>{FR["latency_p50_s"]} s</b>, p95 {FR["latency_p95_s"]} s. '
      f'Small-model speed under our shared CPU: {TIME["base_zero"]["per_example_s"]} s/message zero-shot and {TIME["base_few"]["per_example_s"]} s/message few-shot (batch 8).</p>'
    + EXTRA["base_examples"]
    + '<p><b>Is the frontier’s perfect test_iid score circular?</b> We checked three things. '
      '(1) <i>Who made the labels?</i> Python sampled every label before any text existed (Lab 3), so no model labelled anything, and nothing from the test set was ever shown to the extractor. '
      '(2) <i>Who wrote the text?</i> Claude Haiku, the same family as the extractor, and the spot check found it pasting our hint phrases. That part <i>is</i> circular: the messages state facts in a style this model reads easily. '
      f'(3) <i>Does the score hold off-distribution?</i> On the three held-out personas it is {M["frontier"]["test_ood"]["micro_f1"]:.3f} F1. On 12 hard messages written and labelled by hand for this check (<code>data/test_hard.jsonl</code>: quoted old bookings, two references, spelled-out numbers, an unspaced postcode, chemicals and UN numbers absent from the training goods list) it scored {HARD["frontier"]["exact_match"] * 12:.0f}/12 exact. '
      'Twelve cases only bound its error rate below about 25% (rule of three), and they were written by the lab author, itself a Claude model, so they are not fully independent. '
      f'Conclusion: the ceiling is real for messages of this difficulty, the synthetic test sets are easier than real traffic, and the bigger finding is the fine-tuned model’s drop on the same 12 messages to F1 {HARD["e5"]["micro_f1"]:.3f} (Lab 6).</p>',
    "<p>The 135M model has never seen this schema; with 273 tokens of instructions it mostly echoes or paraphrases the message. A frontier model has the reading comprehension and the instruction following to do it from the spec alone. "
    "Fine-tuning tries to move the small model’s behaviour, not its knowledge: the facts are all in the message, it only has to learn where to copy them and in what shape.</p>",
    "<p><b>Bigger small models</b> (Qwen2.5-0.5B/1.5B-Instruct, SmolLM2-1.7B, Llama 3.2 1B/3B, Gemma 3 1B) prompt much better: try one before tuning. <b>Constrained decoding</b> fixes JSON validity but not value accuracy. <b>Prompt optimisers</b> such as DSPy can find better instructions and examples automatically. Classic NER/regex works for references and postcodes but not for intent or “is this dangerous goods”.</p>",
    "<p>Frontier calls failing: check <code>claude -p \"hi\"</code> works, or set <code>ANTHROPIC_API_KEY</code>. Eval very slow: lower <code>max_new_tokens</code> only after checking outputs are not truncated.</p>",
    "<p>Run the same baselines with <code>--model Qwen/Qwen2.5-0.5B-Instruct</code>: does a 4× bigger model close the gap without training?</p>"))

# ---------- Lab 3: dataset ----------
LABS.append(lab(
    "l3", "Lab 3", "Build the training data: labels first, then text",
    "Goal: a clean, deduplicated dataset with a held-out test set that shares no writing style with training. ~30 minutes (LLM calls run in parallel).",
    '<p><b>What and why.</b> <b>Synthetic data</b> is training data written by a model instead of collected from users. The usual trap is asking an LLM to write messages <i>and</i> label them: then your labels are only as good as the LLM. '
    'We flip it: Python samples the correct JSON (so labels are right by construction), and the LLM only writes a message that states those facts in a given <b>persona</b> (a writing style such as “terse SMS” or “voicemail transcript”). '
    'Automatic checks reject messages that drop a postcode or invent a reference; a human reads a random sample; near-duplicates are removed; and whole personas are held out for testing.</p>'
    + F(ROOT, "src/freightparse/datagen.py")
    + F(ROOT, "src/freightparse/dataset.py")
    + F(ROOT, "scripts/spot_check.py")
    + '<p>Run:</p>' + B("uv run python scripts/generate_data.py 40     # 12 personas x 40 = 480 messages, 60 LLM calls, cached\n"
                        "uv run python scripts/build_splits.py\n"
                        "uv run python scripts/spot_check.py           # READ the 24 rows it prints")
    + stuck("if the writer returns prose around the JSON array, the parser takes the text between the first <code>[</code> and the last <code>]</code>; if a whole batch fails, delete that cache file and rerun (only that batch is re-requested).")
    + expert("<b>Split by template, not by row.</b> Messages from one persona and one LLM call share phrasing. A random row split puts near-twins in train and test and inflates scores. We hold out three personas (test_ood) and one whole generation batch per training persona (test_iid), then audit the closest train neighbour of every test message (max word-trigram Jaccard).",
             "<b>Spot checks find what code can’t.</b> Ours found the writer pasting our hint text verbatim (“ask for express / next-day service”) and some personas drifting back to polite email. Those are distribution problems: a model can learn to key on our hint phrasing, which real customers never use. Fixes: paraphrase hints, sample real messages for style, or have a second model rewrite.",
             "<b>What top teams do:</b> seed with 50–200 real, PII-scrubbed messages; label a gold set by hand with two annotators and measure agreement; use the LLM for diversity, not truth; version the dataset and keep a never-trained-on test set that grows from production errors.",
             "<b>Interview question:</b> “Your fine-tune scores 99% on test but 80% in production. Data suspects?” <i>Leakage between train and test (templates, near-duplicates), synthetic style unlike real traffic, label-policy drift, and a test set too easy (missing the hard intents).</i>"),
    f'<p>Generation: <b>{gen["calls"]} calls, ${gen["cost_usd"]:.4f}</b>, {gen["llm_seconds"]:.0f} s of LLM time (4 in flight). Splits report:</p>'
    + table(["raw", "failed checks", "exact dups", "near dups", "train", "val", "test_iid", "test_ood", "max Jaccard iid / ood vs train"],
            [[SPL["raw"], SPL["failed_checks"], SPL["exact_dups"], SPL["near_dups"], SPL["train"], SPL["val"], SPL["test_iid"], SPL["test_ood"],
              f'{SPL["max_jaccard_test_iid_vs_train"]} / {SPL["max_jaccard_test_ood_vs_train"]}']])
    + f'<p>Train intents: {", ".join(f"{k} {v}" for k, v in SPL["intents_train"].items())}. Human spot check: <b>{SPOT["labels_consistent_with_message"]}</b> labels consistent with their message. Findings:</p><ul>'
    + "".join(f"<li>{x}</li>" for x in SPOT["findings"]) + "</ul>",
    "<p>Because the label is fixed before the text exists, an error can only be “the message doesn’t say what the label says”, which is cheap to detect: string checks for references and postcodes, eyes for the rest. "
    "Holding out personas measures what you actually care about: does the model handle a customer who writes differently from anyone in training?</p>",
    "<p><b>Real data + human labels</b> (Label Studio, Argilla, Prodigy) is the gold standard. <b>Distillation</b>: let a frontier model label real unlabelled messages, then train on its outputs (cheap, inherits its errors). <b>Data-generation frameworks</b>: distilabel, NVIDIA NeMo Curator; Gretel and other synthetic-data vendors. Dedup at scale: MinHash/LSH (datasketch) instead of our O(n²) Jaccard.</p>",
    "<p>Rejections spike: print <code>problems</code> from <code>data/raw.jsonl</code>; ours was one message that wrote “Manchester” instead of the postcode. Zero near-dups is plausible for different personas, but lower the threshold to 0.4 and look at the pairs it finds.</p>",
    "<p>Add 10 hand-written “nasty” messages (two references, a cancelled-then-rebooked thread, a forwarded reply with the old booking quoted) as a separate hard test set.</p>"))

# ---------- Lab 4: chat template + masking ----------
LABS.append(lab(
    "l4", "Lab 4", "Chat-template formatting and assistant-only loss",
    "Goal: see the exact string the model trains on and prove only the JSON answer carries loss. ~15 minutes.",
    '<p><b>What and why.</b> TRL’s <code>SFTTrainer</code> accepts a <b>prompt-completion</b> dataset in chat form: <code>prompt</code> = system + user messages, <code>completion</code> = the assistant message. '
    'It renders both with the model’s chat template and, by default for this format, masks the prompt so the loss is computed only on the completion (TRL docs: <i>“By default, the trainer computes the loss on the completion tokens only”</i>). '
    'Without masking, most of the gradient would go into learning to reproduce customer emails, which is not the job.</p>'
    + F(ROOT, "scripts/inspect_masking.py")
    + '<p>Run: <code>uv run python scripts/inspect_masking.py</code></p>'
    + stuck("if you use a plain <code>messages</code> list instead, you need <code>assistant_only_loss=True</code>, which requires <code>{% generation %}</code> markers in the chat template. SmolLM2’s template has none, so TRL cannot find the assistant span; the prompt-completion format avoids this.")
    + expert("<b>Train what you serve.</b> The system prompt in training (11 tokens) must be byte-identical at inference, and the template must come from the same tokenizer. SmolLM2’s template silently injects “You are a helpful AI assistant named SmolLM…” when there is no system message: if training had a system message and serving didn’t, the model would see an unfamiliar prompt.",
             "<b>The end-of-turn token is trained too.</b> The completion ends with <code>&lt;|im_end|&gt;</code>; learning to emit it is what makes the tuned model stop after the JSON instead of rambling to <code>max_new_tokens</code>. That is why the tuned model is also faster at inference.",
             "<b>Packing</b> (concatenating short examples into one long sequence) speeds up training on GPUs; with masking you need position-aware attention so examples don’t attend across boundaries (TRL’s <code>padding_free</code>/BFD packing handles this). Not worth it on our tiny CPU run.",
             "<b>Interview question:</b> “Your SFT model starts repeating user text in answers. What did you check?” <i>That loss masking is on (labels −100 on prompt tokens), that EOS is in the trained span, and that the chat template at inference matches training.</i>"),
    '<pre class="mono" style="white-space:pre-wrap;overflow-wrap:anywhere">' + EXTRA["masking"] + "</pre>",
    "<p>The collator builds <code>labels</code> as a copy of <code>input_ids</code> with −100 wherever <code>completion_mask</code> is 0. PyTorch’s cross-entropy ignores index −100, so those 164 prompt tokens contribute exactly zero gradient; the 77 completion tokens (JSON + end-of-turn) carry all of it.</p>",
    "<p><b>Axolotl</b> and <b>LLaMA-Factory</b> do the same via YAML (<code>train_on_inputs: false</code>). <b>Unsloth</b> has <code>train_on_responses_only</code>. Hand-rolled: tokenise prompt and answer separately and set labels yourself, which is fine for one format and error-prone for many.</p>",
    "<p>“0 tokens carry loss”: your completion was truncated by <code>max_length</code> (prompt too long) or the template put the assistant turn in the prompt. TRL drops fully masked examples and logs it.</p>",
    "<p>Train one run <i>without</i> masking (<code>completion_only_loss=False</code>) and compare test F1 and how often outputs start with something other than <code>{</code>.</p>"))

# ---------- overview ----------
OVERVIEW = '''<div class="grid g2">
<div class="box y" style="min-width:0"><h3>The project: FreightParse at Kestrel Freight</h3><p>Kestrel Freight, a fictional UK road-freight firm, gets booking-desk messages all day: new pickups, reschedules, address changes, tracking requests, damage reports, in every style from formal email to voicemail transcript. FreightParse turns each into strict JSON with nine fields for the booking system. You will measure prompting first, then fine-tune a 135-million-parameter model with LoRA on an ordinary CPU, prove whether it helped with confidence intervals, check it did not break anything else, serve it, and decide with real numbers whether it beats paying a frontier model per message.</p><p><b>Reference solution:</b> the zip shared alongside this page (code, data, results; no model weights). Build it yourself first; compare after each lab.</p></div>
''' + table(["Capability", "Its job in FreightParse", "Lab"],
            [["Pinned CPU environment", "Reproducible runs on a laptop", "0"],
             ["Schema + field-level F1", "The contract and the scorer, written first", "1"],
             ["Baselines", "Is training even needed? Small model prompted vs frontier", "2"],
             ["Synthetic data", "Labels sampled in code, text written by an LLM, split by persona", "3"],
             ["Chat template + masking", "Train only on the JSON answer", "4"],
             ["LoRA SFT (TRL + PEFT)", "The actual training run, with its loss curve", "5"],
             ["Before/after eval + regression", "CIs, paired bootstrap, ARC-Easy, format bleed", "6"],
             ["Hyperparameters", "LR 2e-4 vs 2e-5, epochs, overfitting", "7"],
             ["Merge, export, serve", "Standalone model, pipeline latency", "8"],
             ["Cost decision", "Break-even vs the frontier API", "9"],
             ["GPU / QLoRA / managed", "What changes at scale (documented)", "10"]]) + '''
</div>
<div class="flow" aria-label="Lab path">
<div class="st"><b>Set up</b>Lab 0</div><span class="ar">→</span>
<div class="st"><b>Measure first</b>task, eval, baselines</div><span class="ar">→</span>
<div class="st"><b>Data</b>generate, split, mask</div><span class="ar">→</span>
<div class="st"><b>Train</b>LoRA on CPU, tune</div><span class="ar">→</span>
<div class="st"><b>Prove</b>CIs, regression</div><span class="ar">→</span>
<div class="st k"><b>Decide</b>serve, cost, scale</div>
</div>
<p class="sticky">Budget: total LLM spend in our build was ''' + f"${SPEND:.2f}" + ''' (data generation, frontier baselines, a pilot), all cached. Compute: one CPU, no GPU; each training run takes tens of minutes on 2 threads. Allow ~5–6 hours including reading.</p>'''

# ---------- Lab 5: LoRA SFT ----------
TR = T["lora_r16"]
ev = dict(TR["eval_loss"])
curve = table(["Step", "Epoch", "Train loss", "Val loss", "Token accuracy"],
              [[s, f"{s / 32:.2f}", f"{l:.3f}", f"{ev[s]:.3f}" if s in ev else "", f"{dict(TR['token_acc']).get(s, 0):.3f}"]
               for s, l in TR["loss"] if s % 8 == 0])
LABS.append(lab(
    "l5", "Lab 5", "LoRA SFT on CPU: the training run",
    "Goal: a trained adapter, a real loss curve and an honest timing. ~35 minutes on a shared CPU.",
    '<p><b>What and why.</b> <b>SFT</b> (supervised fine-tuning) shows the model input/answer pairs and nudges weights so the answer becomes more likely. '
    'With <b>LoRA</b> only small adapter matrices are trained; the 135M base stays frozen. Our recipe follows the TRL and PEFT docs: rank 16, <code>lora_alpha</code> = 2 × rank (alpha scales the adapter’s effect), adapters on every linear layer (<code>target_modules="all-linear"</code>), LR 2e-4 with a short warm-up and cosine decay, 2 epochs, batch 8. '
    'The validation set (one whole persona) is scored every 16 steps, and a checkpoint is saved every 16 steps.</p>'
    + F(ROOT, "scripts/train.py")
    + '<p>Run: <code>uv run python scripts/train.py --name lora_r16</code> (add <code>--bf16</code> only after checking it changes anything: see Expert notes).</p>'
    + stuck("“0% … s/it” for minutes: check CPU contention with <code>uptime</code> and set <code>FT_THREADS</code>; one step here is 8 examples × ~240 tokens forward and backward. If you get an error about <code>warmup_ratio</code>, you are copying a pre-Transformers-5 recipe: use a float <code>warmup_steps</code>.")
    + expert(f"<b>Count what you train.</b> {TR['trainable_params']:,} trainable of {TR['total_params']:,} ({100 * TR['trainable_params'] / TR['total_params']:.1f}%). Check by hand: per layer, q and o get 16×(576+576), k and v 16×(576+192) (3 key-value heads × 64), gate/up/down 16×(576+1536); sum 162,816 × 30 layers = 4,884,480. A mismatch means LoRA landed on layers you did not intend.",
             "<b>Checkpoint or lose it.</b> Our first pair of runs (save_strategy “no”) died at step 48 and 40 of 64 when the machine restarted: 40 minutes gone. With <code>save_steps=16</code> and <code>resume_from_checkpoint</code>, a restart costs at most 16 steps. Spot/preemptible GPUs make this mandatory.",
             "<b>Determinism is a debugging tool.</b> The rerun after the restart logged <i>identical</i> losses to four digits at every step (2.146, 1.919, 1.519 …), because the seed, data order and maths were the same. That also exposed a no-op: adding <code>--bf16</code> on this CPU changed nothing, so it was not running mixed precision in our setup. Verify a flag by its effect, not its name.",
             "<b>Interview question:</b> “Training loss goes to 0.08. Is the model good?” <i>Unknown: loss is per token on the training distribution. You need held-out task metrics (field F1, exact match) on data the model never saw, and a check for regressions.</i>"),
    curve + f"<p>Wall-clock: <b>{TR['train_seconds'] / 60:.1f} minutes</b> for {TR['steps']} steps on {TR['threads']} threads of a CPU shared with other jobs (≈{TR['train_seconds'] / TR['steps']:.0f} s/step). Adapter on disk: <b>{EXTRA['adapter_mb']} MB</b>.</p>",
    "<p>Loss falls from 2.15 to under 0.1 because the answer is mostly copying: once the model learns the key order, where references and postcodes sit, and how dates normalise, most JSON tokens become near-certain. Validation loss tracks training loss all the way down (0.93 → 0.21 → 0.10 → 0.097), so two epochs did not overfit: the curves have not separated.</p>",
    "<p><b>Unsloth</b> (2× faster, less memory, GPU), <b>Axolotl</b>/<b>LLaMA-Factory</b> (YAML configs, multi-GPU), <b>MLX-LM</b> on Macs, managed APIs (Lab 10). Other adapter methods in PEFT: <b>DoRA</b> (decomposes magnitude and direction), <b>rsLoRA</b> scaling, IA³, prompt tuning. Full fine-tuning of 135M is also feasible on CPU, but you then ship a whole new model per task.</p>",
    "<p>Loss flat at ~2.1: LR too low (Lab 7) or adapters not attached (trainable count 0). Loss NaN: LR far too high. Out of memory: lower <code>per_device_train_batch_size</code> and raise <code>gradient_accumulation_steps</code>.</p>",
    "<p>Plot <code>results/train_lora_r16.json</code>. Then train with 1 epoch and with 4 and compare test F1: where does more data-passes stop paying?</p>"))

# ---------- Lab 8: merge, export, serve ----------
LABS.append(lab(
    "l8", "Lab 8", "Merge the adapter, export a standalone model and serve it",
    "Goal: a model folder anyone can load without PEFT, served through a transformers pipeline, with measured latency. ~15 minutes.",
    '<p><b>What and why.</b> <b>Merging</b> adds the learned correction B·A (times its scale) into each frozen weight W, so the result is an ordinary model with zero adapter overhead. '
    'You keep the small adapter for versioning (swap adapters per customer on one base), and ship the merged folder where simplicity matters. '
    'A <b>pipeline</b> is Transformers’ one-line inference wrapper; <b>latency</b> is time per request (p50 = median, p95 = the slow tail one request in twenty sees); <b>throughput</b> is messages per hour when you batch.</p>'
    + F(ROOT, "scripts/export_and_serve.py")
    + f'<p>Run: <code>uv run python scripts/export_and_serve.py --adapter runs/{SV_NAME}</code></p>'
    + stuck("pipeline output for chat input is the whole conversation: the reply is <code>out[0][\"generated_text\"][-1][\"content\"]</code>. If latency is huge, check you warmed up (the first call loads kernels) and that <code>max_new_tokens</code> is not hit (the tuned model should stop at <code>&lt;|im_end|&gt;</code>).")
    + expert("<b>Adapter vs merged in production.</b> Multi-tenant servers (vLLM, SGLang, LoRAX, TGI) keep one base in memory and hot-swap hundreds of LoRA adapters per request; merged weights are simpler and slightly faster for a single task. Never merge into a different base revision than you trained on.",
             "<b>CPU serving options.</b> llama.cpp/GGUF with 4–8-bit quantisation is usually 2–5× faster than eager PyTorch on CPU (convert with <code>convert_hf_to_gguf.py</code>, then <code>llama-server</code>); ONNX Runtime and OpenVINO are alternatives. Re-run the eval on the quantised artefact: quantisation can cost accuracy on exact-copy tasks like postcodes.",
             "<b>Constrain the decoder.</b> The merged model still produces invalid JSON sometimes (Lab 6). In production put a JSON-schema grammar in the decoder (llama.cpp grammars, Outlines, XGrammar in vLLM) so the intent can only be one of six words, then validate with the same Pydantic model, and route failures to a human or to the frontier model.",
             "<b>Interview question:</b> “p50 is fine but p95 is 3× worse. Causes on CPU?” <i>Long inputs, outputs that run to max_new_tokens (no EOS), noisy neighbours stealing cores, batching queues, and garbage collection; fix with stop tokens, length caps, pinned cores and admission control.</i>"),
    table(["Measure", "Value"],
          [["Adapter size", f"{SV['adapter_mb']} MB"], ["Merged model size", f"{SV['merged_mb']} MB"],
           ["Single request p50 / p95", f"{SV['single_p50_s']} s / {SV['single_p95_s']} s"],
           ["Batched (8) per message", f"{SV['batched_per_msg_s']} s"],
           ["Throughput, batched, one process", f"{SV['msgs_per_hour_batched']:,} messages/hour"],
           ["Valid JSON in the latency run", SV["json_valid_single"]], ["Threads", SV["threads"]]])
    + f'<p>Measured on {SV["n"]} test_ood messages, CPU shared with other jobs. For comparison the frontier API had p50 {FR["latency_p50_s"]} s and p95 {FR["latency_p95_s"]} s (network + queueing included).</p>',
    "<p>LoRA’s update is linear: y = Wx + (α/r)·B(Ax) = (W + (α/r)·BA)x. Folding the product into W once gives identical outputs (up to float rounding) with no extra matmuls. The merged folder is plain safetensors + config + tokenizer, so <code>pipeline(model=path)</code> loads it like any Hub model.</p>",
    "<p><b>llama.cpp/GGUF</b> or <b>Ollama</b> for laptops and CPUs; <b>vLLM</b>/<b>SGLang</b>/<b>TGI</b> on GPUs (multi-LoRA serving); <b>ONNX Runtime</b>/<b>OpenVINO</b> for Intel CPUs; managed endpoints (Hugging Face Inference Endpoints, Bedrock custom model import).</p>",
    "<p>“Unrecognised model” loading the merged folder: you saved only the adapter (call <code>merge_and_unload()</code> first). Outputs differ after merge: you merged into fp16/bf16 weights but evaluated in fp32; keep dtypes consistent.</p>",
    "<p>Convert the merged model to GGUF (Q8_0) with llama.cpp, serve it with <code>llama-server</code>, and re-run <code>evaluate.py</code> against its OpenAI-compatible endpoint via <code>LLM_BASE_URL</code>.</p>"))

# ---------- Lab 9: cost decision ----------
LABS.append(lab(
    "l9", "Lab 9", "The decision: fine-tuned small model vs prompting the frontier",
    "Goal: a break-even volume and a recommendation you could defend to a finance lead. ~20 minutes.",
    '<p><b>What and why.</b> Fine-tuning is an investment: one-off costs (engineering time, data, evals) buy a cheaper or faster per-message cost later. '
    'The <b>break-even volume</b> is how many messages per month it takes before the investment pays for itself. The model below uses measured numbers from earlier labs and labels every assumption.</p>'
    + F(ROOT, "scripts/cost_model.py")
    + '<p>Run: <code>uv run python scripts/cost_model.py</code></p>'
    + stuck("the CLI backend’s reported cost includes about 1,390 tokens of Claude Code’s own prompt on every call; for API maths we subtract it. With <code>ANTHROPIC_API_KEY</code> set, read real <code>usage</code> from the response instead.")
    + expert("<b>Quality is part of cost.</b> A wrong booking costs a human correction (say 2 minutes, ~£1) or worse. Expected cost per message = compute + P(error) × cost of error. With the frontier at ~98% exact match and our tuned model far lower, the error term dominates the compute saving at any realistic volume.",
             "<b>Cheaper ways to cut frontier cost first:</b> prompt caching of the 273-token spec, the Batch API (50% off for non-urgent backlogs), shorter outputs (compact JSON, no thinking), and routing: send only messages the small model is unsure about (invalid JSON, low log-probability) to the frontier.",
             "<b>When fine-tuning wins anyway:</b> data must not leave the building; offline sites (depots with poor connectivity); a latency budget under the API’s round trip; volumes in the tens of millions; or a stable, narrow task where a 1–3B tuned model reaches the quality bar.",
             "<b>Interview question:</b> “Build vs buy for 2M messages a month?” <i>Compute both sides with measured tokens and latency, include engineering and error costs, and propose a cascade: small model + schema-constrained decoding first, frontier fallback on low confidence, monitored by a live eval sample.</i>"),
    table(["Quantity", "Value"],
          [["Frontier cost per message (measured, CLI)", f"${COST['frontier_per_call_measured_cli_usd']:.6f}"],
           ["Frontier cost per message (API estimate)", f"${COST['frontier_per_call_api_estimate_usd']:.6f} ({COST['frontier_tokens_per_call_api_estimate']['in']} in / {COST['frontier_tokens_per_call_api_estimate']['out']} out tokens)"],
           ["Always-on CPU VM (assumed $0.15/h)", f"${COST['tuned_vm_month_usd']:.2f}/month"],
           ["Tuned-model capacity, one VM (measured throughput)", f"{COST['tuned_capacity_msgs_per_month_one_vm']:,} messages/month"],
           ["One-off build (data ${COST['data_generation_usd']:.2f} + assumed 3 engineer-days)", f"${COST['one_off_build_usd']:,.0f}"],
           ["Break-even vs API price (ignoring one-off)", f"{COST['breakeven_msgs_per_month_vs_api']:,} messages/month"],
           ["Payback of the one-off at 1M messages/month", f"{COST['payback_months_at_1M_per_month']} months"]]),
    "<p>Per message the frontier model is already a fraction of a cent, because Haiku-class pricing is $0.10 per million input tokens. A VM costs the same whether it handles 1 message or its full capacity, so the tuned model only wins when volume fills the machine, and only if its quality is acceptable.</p>",
    "<p><b>Prompt the frontier model</b> (best quality, zero training, pay per call), <b>a bigger open model prompted</b> (no training, self-hosted), <b>fine-tune a 1–8B open model</b> on a GPU (Lab 10), <b>distil</b>: use frontier outputs on real traffic as training labels, <b>managed fine-tuning</b> on a cloud platform.</p>",
    "<p>If your numbers say “never”, that is a valid outcome: write it down with the assumptions that would flip it.</p>",
    "<p>Add the error-cost term to <code>cost_model.py</code> (P(error) from exact match, £1 per correction) and recompute break-even.</p>"))

# ---------- assemble labs in order ----------
from lab67 import labs67  # noqa: E402
from lab10 import lab10  # noqa: E402

L6, L7 = labs67(ROOT, M, T, CMP, CMP5, CMPF, G, ERR, ERR5, RECHECK, HARD, FL, expert, stuck, ci, P)
L10 = lab10(expert, stuck)
ORDER = LABS[:6] + [L6, L7] + LABS[6:8] + [L10]

E5 = M["lora_r16_e5"]["all"]
LEDGER = [
    ["Offline tests", "<code>uv run pytest -q</code>", EXTRA["pytest"].splitlines()[-1]],
    ["Data generation", f"{gen['calls']} Haiku calls, 4 in flight, cached", f"480 messages, {gen['rejected']} rejected, ${gen['cost_usd']:.4f}"],
    ["Splits + leakage audit", "<code>build_splits.py</code>", f"train {SPL['train']} / val {SPL['val']} / iid {SPL['test_iid']} / ood {SPL['test_ood']}; max Jaccard {SPL['max_jaccard_test_iid_vs_train']}"],
    ["Human spot check", "24 random rows read", f"{SPOT['labels_consistent_with_message']} consistent; hint-copying and persona drift found"],
    ["Loss masking", "<code>inspect_masking.py</code>", "241 tokens, 77 trained (JSON + end-of-turn), 164 masked"],
    ["Base zero-shot", "184 held-out messages", f"F1 {M['base_zero']['all']['micro_f1']:.3f}, 0 valid JSON; 11 truncated re-run at 300 tokens: still 0 valid"],
    ["Base 2-shot", "184 messages", f"F1 {M['base_few']['all']['micro_f1']:.3f}; copied example reference into {EXTRA['few_shot_leaks']} answers"],
    ["Frontier baseline", f"{FR['new_calls']} calls via get_llm()", f"F1 {M['frontier']['all']['micro_f1']:.3f}, exact {M['frontier']['all']['exact_match']:.3f}, ${FR['cost_usd_new_calls']:.4f}, p50 {FR['latency_p50_s']} s"],
    ["LoRA r16, 2 epochs", f"64 steps, {T['lora_r16']['train_seconds'] / 60:.0f} min", f"val loss {T['lora_r16']['eval_loss'][-1][1]}; F1 {M['lora_r16']['all']['micro_f1']:.3f}, exact {M['lora_r16']['all']['exact_match']:.3f}"],
    ["LoRA r16, 5 epochs", f"160 steps, {T['lora_r16_e5']['train_seconds'] / 60:.0f} min", f"val loss {T['lora_r16_e5']['eval_loss'][-1][1]}; F1 {E5['micro_f1']:.3f} [{E5['micro_f1_ci95'][0]:.3f}, {E5['micro_f1_ci95'][1]:.3f}], exact {E5['exact_match']:.3f}"],
    ["LR 2e-5 (full-FT default)", "64 steps", f"val loss {T['lr2e-5']['eval_loss'][-1][1]}; F1 {M['lr2e-5']['all']['micro_f1']:.3f}"],
    ["Rank 4", "64 steps", f"val loss {T['lora_r4']['eval_loss'][-1][1]}; F1 {M['lora_r4']['all']['micro_f1']:.3f}"],
    ["Paired bootstrap", "<code>compare.py</code>, 2,000 resamples", f"LoRA(2ep) − 2-shot {CMP['all']['mean_diff']:+.3f}; 5ep − 2ep {CMP5['all']['mean_diff']:+.3f}; frontier − 5ep {CMPF['all']['mean_diff']:+.3f}"],
    ["Regression", "ARC-Easy 200 + 12 chat prompts", f"ARC {G['base']['arc_easy_acc_200']} → {G['lora_r16']['arc_easy_acc_200']} (2ep) / {G['lora_r16_e5']['arc_easy_acc_200']} (5ep); JSON replies {G['lora_r16_e5']['json_replies_to_chat']}/12"],
    ["Determinism after restart", "Interrupted runs vs reruns, same seed", "All 14 (LR 2e-4) and 12 (LR 2e-5) logged losses identical to 4 digits"],
    ["Merge + serve", "<code>export_and_serve.py</code>", f"p50 {SV['single_p50_s']} s, p95 {SV['single_p95_s']} s, {SV['msgs_per_hour_batched']:,} msgs/h batched; JSON valid {SV['json_valid_single']}"],
    ["Cost model", "<code>cost_model.py</code>", f"API ${COST['frontier_per_call_api_estimate_usd']:.6f}/msg; break-even {COST['breakeven_msgs_per_month_vs_api']:,} msgs/month vs one VM"],
    ["Total LLM spend", "adapter usage.cost_usd", f"${SPEND:.2f} (budget $1.50)"],
]
LEDGER_NOTE = ("Not executed here: anything needing a GPU (QLoRA, bf16 GPU training, vLLM multi-LoRA serving), managed fine-tuning platforms (need paid accounts), and GGUF/llama.cpp conversion (described as a stretch, not run). "
               "Timings were measured on a 4-vCPU machine shared with other jobs and vary 2–5× with load; the first two training runs were lost to a machine restart and rerun from scratch (identical losses). "
               "The <code>--bf16</code> flag was passed to the reruns but made no measurable difference on this CPU, so treat all runs as fp32. Haiku is the ‘frontier’ model through the Claude CLI; its cost includes CLI overhead, corrected in the API estimate.")

# ---------- exercises ----------
EXS = [
    ex("Metrics", "Per-field accuracy is 95% on all nine fields, independently. What exact-match rate should you expect, and what per-field accuracy do you need for 90% exact match?",
       ["Exact match needs all nine fields right: multiply the probabilities.", "0.95⁹ ≈ 0.630.", "Solve p⁹ = 0.90: p = 0.90^(1/9)."],
       "About 63% exact match; you need ≈ 98.8% per field for 90%. Field F1 flatters multi-field extraction; report exact match next to it.",
       "Treating 0.95 F1 as ‘95% of bookings correct’."),
    ex("LoRA maths", "How many trainable parameters does rank 8 add to SmolLM2-135M with all-linear targets? Check against our runs.",
       ["LoRA adds r × (d_in + d_out) per linear layer.", "Rank 16 gave 162,816 per layer × 30 layers = 4,884,480 (logged).", "The count is linear in r."],
       "2,442,240 (half of rank 16); our rank-4 run logged 1,221,120, a quarter, consistent.",
       "Forgetting grouped-query attention: k and v project to 192 dims, not 576."),
    ex("Data design", "A teammate splits the 480 messages randomly 80/20 instead of by persona and reports higher test F1. Is the model better?",
       ["What do messages from one persona and one LLM call share?", "Near-identical phrasing in train and test makes the test easier.", "Compare their test set’s max Jaccard to train with ours (0.13)."],
       "No: the test got easier (template leakage), the model did not get better. Keep a held-out-persona test set and report iid and ood separately, as we do.",
       "Believing a dedup pass alone removes template leakage: paraphrases from the same template are not duplicates."),
    ex("Debug", "In production the tuned model suddenly scores ~0 F1. The API gateway now adds a system prompt “You are a helpful assistant.” Why, and the fix?",
       ["What system prompt did training use?", "Lab 4: the chat template renders the system turn into the input string.", "The model never saw this prompt with these messages."],
       "Train/serve skew: the adapter learnt to extract after the exact 11-token system prompt. Pin the prompt in the serving code (not the gateway), add a contract test that renders the template and diffs it against training, or train with a mix of system prompts.",
       "Retraining with more epochs: the model is fine; its input changed."),
    ex("Trade-off", f"Cascade design: the 5-epoch model handles messages whose output passes the schema; the rest go to the frontier. With our numbers, what fraction goes to the frontier and what is the blended API spend per 1M messages?",
       [f"Fallback fraction = 1 − JSON-valid rate = 1 − {E5['json_valid']:.3f}.", f"API cost per fallback ≈ ${COST['frontier_per_call_api_estimate_usd']:.6f}.", "Multiply by 1M; add the VM."],
       f"{1 - E5['json_valid']:.1%} fallback → about ${(1 - E5['json_valid']) * 1e6 * COST['frontier_per_call_api_estimate_usd']:,.0f} API spend per 1M messages plus the VM (${COST['tuned_vm_month_usd']:.0f}/month). But schema-valid is not correct: exact match is only {E5['exact_match']:.0%}, so you still need a confidence signal (token log-probabilities, field cross-checks) to route wrong-but-valid answers.",
       "Routing on JSON validity alone and calling it quality control."),
    ex("Statistics", "Our ARC-Easy check moved from 0.505 to 0.53 after tuning. Did fine-tuning improve general knowledge?",
       ["Standard error of a proportion near 0.5 with n = 200: √(0.25/200) ≈ 0.035.", "95% half-width ≈ 1.96 × 0.035 ≈ 0.069.", "A 2.5-point change is well inside it."],
       "No evidence either way beyond ‘no large regression’: ±7 points of noise swamps a 2.5-point move. Use the full test set (2,376 questions) or a paired test on the same questions to detect small changes.",
       "Reporting a regression check as an improvement."),
    ex("Memory", "You move to an 8B model. Estimate weight-related memory for full fine-tuning (Adam, mixed precision) and for QLoRA.",
       ["Full FT ≈ 16 bytes/parameter (bf16 weights + grads, fp32 master + two Adam moments).", "QLoRA ≈ 0.5 bytes/parameter for the 4-bit base, plus small adapter state.", "Then add activations, which scale with batch × context."],
       "≈ 128 GB for full fine-tuning (multi-GPU) vs ≈ 4 GB of base weights for QLoRA, so 6–10 GB total fits one consumer GPU.",
       "Quoting QLoRA numbers for merged-model serving: once merged into bf16, the 8B model needs ≈ 16 GB again."),
    ex("Hyperparameters", "A run with LR 2e-5 ends at loss 1.89 and outputs nested JSON with invented keys. Your manager suggests more data. What do you try first and why?",
       ["Which rung of the ladder did it reach (Lab 7)?", "LoRA’s optimal LR is ~10× full fine-tuning’s (TRL docs, LoRA Without Regret).", "More data at the same LR means more slow steps."],
       "Raise the LR to ~2e-4 (our identical-seed rerun reached val loss 0.10 and F1 0.72 in the same 64 steps), then add epochs; only then judge whether data is the bottleneck.",
       "Changing three things at once (LR, data, epochs) so you can’t tell what helped."),
]

SOURCES = [
    "<b>Official docs read directly (25–26 Nov 2026):</b> Hugging Face TRL <i>SFT Trainer</i> (dataset formats, completion-only loss, assistant_only_loss and {% generation %}, SFTConfig defaults) and <i>PEFT integration</i> (LoRA 10× learning-rate table); PEFT <i>LoRA developer guide</i> and <i>LoRA reference</i> (target_modules=\"all-linear\", merge_and_unload) and <i>Quantization guide</i> (QLoRA, NF4, double quantisation); Transformers <i>Pipelines</i>, <i>Chat templating</i> and TrainingArguments source (warmup_steps float, no warmup_ratio); SmolLM2-135M-Instruct model card (Apache-2.0); PyPI release pages for every pinned package.",
    "<b>Read directly:</b> Thinking Machines, <i>LoRA Without Regret</i> (Schulman et al., 29 Sep 2025): optimal LoRA LR ≈ 10× full fine-tuning; capacity of LoRA for typical post-training datasets.",
    "<b>Executed locally:</b> Python 3.13, uv 0.11, torch 2.15.0+cpu, transformers 5.23.0, trl 1.18.2, peft 0.21.3, datasets 5.2.0, accelerate 1.16.0, pydantic 2.14; Claude Haiku 5.5 through the Claude CLI via <code>get_llm()</code>; ARC-Easy from <code>allenai/ai2_arc</code>.",
    "<b>Pricing:</b> Claude Haiku 5.5 $0.10 / $0.50 per million input/output tokens (Anthropic model table, cached 3 Nov 2026). VM price and engineer-day rate are labelled assumptions.",
    "<b>Secondary:</b> Hu et al., LoRA (2021); Dettmers et al., QLoRA (2023); our <i>Fine-tuning in practice</i> deep notes (platform status Nov 2026); llama.cpp, Unsloth, Axolotl, LLaMA-Factory, vLLM project docs (named as options, not run).",
]

html_out = page(
    title="Fine-tuning lab", pen="guided build",
    lede=("A hands-on path from zero to a defensible fine-tuning decision, by building FreightParse: a 135M-parameter model LoRA-tuned on an ordinary CPU to turn "
          "Kestrel Freight’s booking messages into strict JSON. Eleven labs: setup, the eval first, baselines (small model and frontier), synthetic data split by persona, "
          "chat templates and loss masking, a real LoRA run, before/after with confidence intervals and regression checks, hyperparameters, merging and serving, "
          "the cost decision, and what changes on GPUs and managed platforms. Every number on this page was measured; every file shown was run."),
    meta="Hands-on lab · Fine-tuning (TRL + PEFT, CPU)<br>verified 25–26 Nov 2026<br>~5–6 hours",
    overview=OVERVIEW, primer=PRIMER, labs=ORDER, ledger_rows=LEDGER, exercises=EXS, sources=SOURCES,
    ledger_note=LEDGER_NOTE)
open(OUT, "w").write(html_out)
print("wrote", OUT, len(html_out))
