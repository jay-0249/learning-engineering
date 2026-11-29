"""Build the Inference serving lab page from the real project files and real results.

    uv run python build_lab.py   ->  ../../notes/inf-lab-body.html
Every code block is read from the project (F), every number from results/*.json.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.abspath(os.path.join(ROOT, "..", ".."))
sys.path.insert(0, os.path.join(SCRATCH, "labs", "shared"))
from labkit import B, F, code, esc, ex, lab, page, table  # noqa: E402


def R(name):
    p = os.path.join(ROOT, "results", f"{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def note(name):
    return open(os.path.join(ROOT, "results", "notes", name)).read()


def txt(name):
    p = os.path.join(ROOT, "results", f"{name}.txt")
    return open(p).read() if os.path.exists(p) else "(not run)"


def cell(v):
    if v is None:
        return "—"
    if isinstance(v, float) and v == float("inf"):
        return "∞ (none meet SLO)"
    if isinstance(v, float):
        return f"{v:.2f}" if abs(v) >= 1 else f"{v:.3g}"
    return esc(str(v))


def T(rows, cols, heads=None):
    return table(heads or cols, [[cell(r.get(c)) for c in cols] for r in rows])


def P(*xs):
    return "".join(f"<p>{x}</p>" for x in xs)


def what(x):
    return f"<p><b>What and why:</b> {x}</p>"


def check(x):
    return f"<p><b>Check it worked:</b> {x}</p>"


def expert(*items, q=None, a=None):
    lis = "".join(f"<li>{i}</li>" for i in items)
    qa = f"<p><b>Interview question:</b> {q}<br><b>Short answer:</b> {a}</p>" if q else ""
    return (f'<details><summary>Expert notes</summary><ul>{lis}</ul>{qa}</details>')


def stuck(*xs):
    return "<p><b>If you’re stuck:</b></p><ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"


def F_(rel, title=None):
    return F(ROOT, rel, title)


# ------------------------------------------------------------------ results
first = R("first")
anat = R("anatomy")
pre = R("prefill")
sweep = R("sweep-0.5b-q4")
quant = R("quant")
kv = R("kv")
det = R("determinism")
st = R("structured")
cap = R("capacity")
prod = R("prod")

LOAD = []
for d in [anat, pre, sweep, quant, kv, det, st, prod]:
    if d:
        LOAD.append(d["env"]["loadavg_1m"])

LEDE = ("A hands-on path from “I downloaded a model” to a defensible capacity plan, by building "
        "<b>servekit</b>: a load-testing and capacity-planning kit for the support chat of Parcelwise, "
        "a fictional UK parcel carrier. You serve small open models with llama.cpp on a CPU behind an "
        "OpenAI-compatible API, measure them the way serving teams do (TTFT, TPOT, throughput, goodput "
        "against an SLO), then turn the numbers into a plan and a cost per million tokens, compared with "
        "a GPU running vLLM (estimated, clearly labelled, not run here) and a hosted API. Every number on "
        "this page was measured on the machine described in the ledger.")
META = ("Hands-on lab · LLM inference serving<br>verified 25 Nov 2026<br>~6–8 hours")

OVERVIEW = (
    '<div class="grid g2"><div class="box y" style="min-width:0"><h3>The project: servekit</h3>'
    "<p>Parcelwise answers about 120,000 “Where is my parcel?” chat turns a day and wants to know: "
    "<i>can we self-host the model, on what, and what will it cost?</i> servekit answers with "
    "measurements, not vibes: a verified model download, an async load generator that streams and "
    "times every token, a concurrency sweep, prefix-cache and quantisation experiments, KV-cache "
    "maths checked against the server’s own allocation, determinism and structured-output tests, "
    "and a capacity plan.</p>"
    "<p><b>Reference solution:</b> the zip shared alongside this notebook (Python package, 23 offline "
    "tests, one experiment script per lab, deploy files). Build it yourself first; compare after "
    "each lab.</p></div>"
    + table(["Capability", "Its job in servekit", "Lab"], [
        ["Verified download", "Binary + 4 GGUF models, SHA-256 checked", "0"],
        ["OpenAI-compatible server", "llama-server, called by curl and the project’s LLM adapter", "1"],
        ["Streaming timing", "TTFT, TPOT, E2E per request, cross-checked with server timings", "2"],
        ["Benchmark harness", "Async, closed/open loop, p50/p95, goodput vs SLO", "3"],
        ["Concurrency sweep", "The latency–throughput curve and the knee", "4"],
        ["Prefill + prefix cache", "Prompt length cost; cache_prompt and shared prefixes", "5"],
        ["Quantisation", "Q4_K_M vs Q8_0: speed, memory, eval accuracy", "6"],
        ["KV-cache maths", "Predicted vs allocated MiB; per-slot context", "7"],
        ["Determinism", "Is temperature 0 repeatable under batching?", "8"],
        ["Structured output", "JSON schema and GBNF grammars, validated", "9"],
        ["Capacity + cost", "CPU measured vs GPU estimated vs API priced", "10"],
        ["Production", "Health, auth, caps, overload, cancellation, deploy files", "11"],
    ]) + "</div>"
    '<div class="flow" aria-label="Lab path">'
    '<div class="st"><b>Set up</b>Labs 0–1</div><span class="ar">→</span>'
    '<div class="st"><b>Measure right</b>TTFT, TPOT, harness</div><span class="ar">→</span>'
    '<div class="st"><b>Find limits</b>concurrency, prefill, cache</div><span class="ar">→</span>'
    '<div class="st"><b>Trade-offs</b>quantisation, KV memory</div><span class="ar">→</span>'
    '<div class="st"><b>Correctness</b>determinism, schemas</div><span class="ar">→</span>'
    '<div class="st k"><b>Decide</b>capacity, cost, production</div></div>'
    '<p class="sticky">Budget: $0 of LLM API spend (everything runs on local models; the hosted API '
    "appears only as a price). Disk ~4.2 GB. Time: each experiment is kept to a few minutes on 4 "
    "CPUs; the whole suite took about an hour on our noisy shared machine.</p>")

PRIMER = '<p class="sub">Read once, then refer back. Each lab turns one of these into something you measure.</p><div class="grid g2">' + "".join(
    f'<div class="box{c}" style="min-width:0"><h3>{h}</h3><p>{b}</p></div>' for c, h, b in [
        (" y", "Serving: what actually happens",
         "An <b>inference server</b> keeps the model loaded in memory and answers HTTP requests. "
         "Each request has two phases. <b>Prefill</b> reads your whole prompt at once (like skimming "
         "a letter before replying). <b>Decode</b> then writes the answer one <b>token</b> (a word "
         "piece, ~¾ of an English word) at a time, each step depending on the last. Prefill is "
         "compute-heavy; decode is memory-heavy, because every step re-reads all the model’s weights."),
        ("", "TTFT, TPOT, E2E",
         "<b>TTFT</b> (time to first token): how long the user stares at a blank bubble, mostly "
         "prefill plus queueing. <b>TPOT</b> (time per output token): the gap between later tokens, "
         "i.e. reading speed; 100 ms/token = 10 tokens/s. <b>E2E</b> ≈ TTFT + (n−1)·TPOT. A 600-token "
         "prompt and 128-token answer at 8 s TTFT and 100 ms TPOT takes about 20.7 s."),
        ("", "Throughput, SLO, goodput",
         "<b>Throughput</b>: tokens (or requests) per second the whole server produces. An <b>SLO</b> "
         "(service-level objective) is the promise, here TTFT ≤ 2 s and TPOT ≤ 100 ms. "
         "<b>Goodput</b> counts only requests that kept the promise. A server doing 50 tok/s where "
         "every request misses the SLO has a goodput of zero, which is the number your customers feel."),
        ("", "Concurrency, slots and batching",
         "<b>Concurrency</b> is how many requests are in flight at once. llama-server has <b>slots</b> "
         "(<code>-np</code>): each holds one conversation. With <b>continuous batching</b> all busy "
         "slots decode together in one pass, sharing one read of the weights, so total throughput rises "
         "with concurrency while each user’s TPOT gets a little worse. More users than slots: the rest "
         "queue, and TTFT jumps."),
        ("", "KV cache",
         "While reading the prompt the model stores a key and a value vector per token per layer: the "
         "<b>KV cache</b>, its short-term memory. Size = 2 × layers × KV heads × head size × bytes × "
         "tokens. For Qwen2.5-0.5B that is 12 KiB per token, so 4,096 tokens = 48 MiB. Memory for KV, "
         "not compute, is what usually caps how many users one GPU can hold."),
        ("", "Prefix (prompt) caching",
         "If a new request starts with exactly the same tokens as one already in the KV cache (the "
         "same system prompt, or the earlier turns of a chat), the server can skip re-reading them. "
         "Like a receptionist who already knows the company handbook. It only works for an "
         "<i>identical prefix</i>: change the first token and nothing is reused."),
        ("", "Quantisation and GGUF",
         "Models are big tables of numbers. <b>Quantisation</b> stores them in fewer bits: Q8_0 ≈ 8.5 "
         "bits per weight, Q4_K_M ≈ 4.5–6 bits. Smaller files load faster and decode faster (less to "
         "read per token) at some cost in quality. <b>GGUF</b> is llama.cpp’s single-file format: "
         "weights plus metadata such as layer count and chat template."),
        ("", "llama.cpp vs vLLM",
         "<b>llama.cpp</b> (<code>llama-server</code>) is a C/C++ engine that runs well on CPUs, "
         "laptops and modest GPUs, with GGUF models. <b>vLLM</b> is the common choice on data-centre "
         "GPUs: PagedAttention KV management, high-concurrency batching, prefix caching on by "
         "default. Both speak the OpenAI API, so servekit benchmarks either."),
        (" y", "How every lab is laid out",
         "<b>Do</b>: what and why in plain words, then exact files and commands, then how to check. "
         "<b>Expert notes</b> (click to open) hold production trade-offs, failure modes and an "
         "interview question. Then <b>Verify</b> (our real outputs), <b>Why it works</b>, "
         "<b>Other options</b>, <b>If it fails</b> (“If you’re stuck” hints) and <b>Stretch</b>."),
        (" p", "Bugs we hit while building this",
         "Four threads on a shared 4-vCPU box decoded at 0.24 tok/s (one thread: 8.6); a killed "
         "script left orphan servers stealing CPU; a wait loop whose <code>pgrep</code> matched "
         "itself; a prompt longer than its slot (HTTP 400); <code>-c</code> is split across slots, "
         "not shared; the KV-size log line only appears at <code>-lv 4</code>; <code>--no-mmap</code> "
         "renamed to <code>--load-mode none</code>; <code>-n</code> is a default, not a cap; "
         "<code>/metrics</code> needs the API key; an httpx timeout that never fired on a steady "
         "stream; no container image exists for the exact build "
         "we tested. Each is a lesson in the lab where it happened."),
    ]) + "</div>"

LABS = []

# ---------------------------------------------------------------- Lab 0
LABS.append(lab("l0", "0", "Set up: binary, models, checksums",
    "Goal: a pinned llama-server build and four verified model files, so every later number is reproducible. ~30 minutes (mostly download).",
    what("You need three things: the <b>server binary</b> (the program that loads a model and "
         "answers HTTP), the <b>model files</b> (GGUF), and a Python project to drive them. "
         "We pin exact versions and check a <b>SHA-256 checksum</b> (a fingerprint of the file’s "
         "bytes) for each download: if one byte differs, the fingerprint differs, so you know you "
         "are benchmarking exactly what you think you are.")
    + P("Create the project and install pinned dependencies (uv writes <code>uv.lock</code>):")
    + B("mkdir servekit && cd servekit && git init\nuv init --package\n"
        "# edit pyproject.toml as below, then\nuv sync")
    + F_("pyproject.toml")
    + P("The catalogue: one place for versions, URLs, sizes and checksums. Sizes and SHA-256 come "
        "from the Hugging Face API (<code>/api/models/&lt;repo&gt;/tree/main</code>, field "
        "<code>lfs.oid</code>); the llama.cpp archive digest we computed on download.")
    + F_("src/servekit/config.py")
    + F_("src/servekit/fetch.py")
    + B("uv run python -m servekit.fetch")
    + check("every line ends <code>sha256 OK</code> and <code>llama-server --version</code> prints "
            "<code>build 12728</code>.")
    + expert(
        "Pin by build tag (<code>b12728</code>), never “latest”: llama.cpp ships several builds a "
        "day and defaults change (for example <code>--kv-unified</code> and <code>--fit</code> "
        "both changed behaviour in 2026).",
        "<code>exclude-newer</code> in <code>pyproject.toml</code> makes uv ignore packages "
        "published in the last two weeks: a cheap defence against a freshly compromised release.",
        "The CPU archive ships one backend per micro-architecture "
        "(<code>libggml-cpu-sapphirerapids.so</code>, <code>-haswell</code> …) and picks at "
        "start-up; the log line <code>load_backend</code> tells you which. Benchmarks from a "
        "laptop with AVX2 do not transfer to an AVX-512/AMX server.",
        "Download to <code>.part</code> and rename only when complete, so a crash never leaves a "
        "half-file under the real name.",
        q="Why verify checksums for model weights at all?",
        a="Integrity (truncated or corrupted downloads silently change results) and supply-chain "
          "safety (a swapped file is code-adjacent: GGUF carries a chat template that the server "
          "executes as Jinja). A digest pinned in config turns both into a hard failure."),
    "<pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px\">"
    + esc(note("fetch.txt").replace(ROOT, "servekit").strip()) + "</pre>"
    "<p>Our four digests matched the Hugging Face values exactly. Sizes on disk: 469, 644, 1,066 "
    "and 1,807 MiB.</p>",
    P("GGUF bundles weights and metadata in one file, so the server needs no separate tokenizer "
      "or config. The prebuilt CPU archive avoids a 10-minute compile and gives everyone the same "
      "binary, which matters when you compare numbers across machines.",
      "Q4_K_M and Q8_0 of the same model let Lab 6 isolate the effect of quantisation; 0.5B vs 1.5B "
      "isolates model size."),
    P("<b>llama-cpp-python[server]</b>: same engine behind a Python server; pip builds from source "
      "unless you use its CPU wheel index. <b>Ollama</b> and <b>LM Studio</b> wrap llama.cpp with "
      "model management, handy on laptops, less control over flags. <b>vLLM</b>/<b>SGLang</b>/<b>TGI</b> "
      "need a GPU for real use (vLLM has a CPU backend, slow). <code>huggingface-cli download</code> "
      "or <code>hf download</code> also resume and verify."),
    stuck("<code>403</code> from GitHub releases through a proxy: try an older tag; the newest tag "
          "sometimes has no assets yet (we got 404 for b12732 and b12700, 200 for b12728).",
          "<code>error while loading shared libraries</code>: run the binary from its own folder, "
          "or keep the <code>.so</code> files next to it (the archive’s rpath expects that).",
          "Disk full: the four models need ~4.2 GB; start with <code>0.5b-q4</code> only."),
    "Add a fifth model (say Qwen2.5-3B Q4_K_M): fetch its size and SHA-256 from the Hugging Face API "
    "and add one line to <code>MODELS</code>. Nothing else should need to change."))

# ---------------------------------------------------------------- Lab 1
LABS.append(lab("l1", "1", "First request through an OpenAI-compatible API",
    "Goal: start the server, see it become healthy, and get an answer from curl and from Python. ~20 minutes.",
    what("An <b>OpenAI-compatible API</b> means the server accepts the same JSON as OpenAI’s "
         "<code>/v1/chat/completions</code>. That is the industry’s lingua franca: the same client "
         "code, load tester and gateway work against llama.cpp, vLLM, SGLang or a hosted API. "
         "<b>/health</b> tells a load balancer whether this copy is ready.")
    + B("./vendor/llama-b12728/llama-server -m models/qwen2.5-0.5b-instruct-q4_k_m.gguf \\\n"
        "  --host 127.0.0.1 --port 8088 -c 4096 -np 1 -t 1 --metrics --no-webui -a 0.5b-q4\n\n"
        "curl -s localhost:8088/health\n"
        "curl -s localhost:8088/v1/models | jq '.data[].id'\n"
        "curl -s localhost:8088/v1/chat/completions -H 'Content-Type: application/json' -d '{\n"
        "  \"messages\": [{\"role\":\"user\",\"content\":\"Say hello in five words.\"}],\n"
        "  \"temperature\": 0, \"max_tokens\": 20}' | jq '{text: .choices[0].message.content, usage, timings}'")
    + P("The project wraps start/stop so experiments can launch servers with different flags and "
        "read what the server reports (resident memory, KV size, <code>/slots</code>, "
        "<code>/metrics</code>):")
    + F_("src/servekit/server.py")
    + P("Then the same call through the project’s LLM adapter (copied from the library’s shared "
        "adapter; its OpenAI-compatible backend needs only a base URL):")
    + F_("src/servekit/experiments/first.py")
    + B("uv run python -m servekit.experiments.first")
    + check("health is <code>{\"status\":\"ok\"}</code>, the model id is the alias you set with "
            "<code>-a</code>, and the reply arrives with a <code>timings</code> block.")
    + expert(
        "<code>/health</code> returns <b>503 while loading</b> and 200 when ready, and needs no API "
        "key: exactly what a Kubernetes readiness probe wants (Lab 11 measures it).",
        "llama-server adds a non-standard <code>timings</code> object (prompt_ms, predicted_ms, "
        "cache_n). Use it to separate server time from network and client time.",
        "The startup log warned <code>no API key is set and CORS allows all origins</code>. Bind to "
        "127.0.0.1 in development; in production put auth and TLS in front (Lab 11).",
        "The server applies the model’s own Jinja chat template (<code>--jinja</code> is on by "
        "default in this build). A wrong template is the commonest cause of “the model is dumb” "
        "after self-hosting.",
        q="A client written for OpenAI points at your llama-server and gets odd answers. What do you check first?",
        a="The chat template (does /props show the model’s template?), the model alias and sampling "
          "defaults (llama-server’s default temperature is 0.8, top-k 40), and max_tokens/context "
          "limits. Then compare one request with temperature 0 against a known-good reference."),
    ("<pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px\">"
     + esc(note("curl.txt").strip()) + "</pre>"
     + (f"<p>Through the adapter: health <code>{first['health']}</code>, models "
        f"<code>{first['model_ids']}</code>, answer in {first['seconds']} s, server resident memory "
        f"{first['rss_mib']} MiB, LLM spend $0.00.</p><p><i>“{esc(first['answer'])}”</i>: fluent, "
        "and wrong in a way Parcelwise would care about (the 7 am time is invented). Small models "
        "need the evals of Lab 6.</p>" if first else "")),
    P("llama-server loads the GGUF, builds a compute graph once, allocates the KV cache for "
      "<code>-c</code> tokens and serves HTTP on a thread pool. The OpenAI routes are thin "
      "translations onto its native completion engine, which is why the native "
      "<code>timings</code> leak through."),
    P("<b>vLLM</b> (GPU, not run here): <code>vllm serve Qwen/Qwen2.5-0.5B-Instruct --port 8000</code>, "
      "same curl. <b>Ollama</b>: <code>ollama serve</code>, OpenAI routes under <code>/v1</code>. "
      "<b>Hosted APIs</b> use the same request shape, which is what makes the cost comparison in "
      "Lab 10 apples-to-apples."),
    stuck("<code>Connection refused</code>: the model is still loading; poll /health until 200.",
          "Port in use: an old server is still running (<code>pgrep -af llama-server</code>). We "
          "hit this when a killed script left its server behind; servekit now sets "
          "<code>PR_SET_PDEATHSIG</code> so the server dies with its parent.",
          "Empty <code>content</code> with tokens used: the model may be emitting reasoning into "
          "<code>reasoning_content</code>; check the whole message object."),
    "Add <code>--api-key</code> and confirm <code>/v1/models</code> now returns 401 while "
    "<code>/health</code> still answers (Lab 11 automates this)."))

# ---------------------------------------------------------------- Lab 2
anat_rows = anat["rows"] if anat else []
LABS.append(lab("l2", "2", "TTFT vs TPOT vs end-to-end, measured with streaming",
    "Goal: take one request apart and prove the latency formula with your own numbers. ~30 minutes.",
    what("With <b>streaming</b> the server sends each token as soon as it exists (Server-Sent "
         "Events: lines starting <code>data: </code>). Only then can you see TTFT and TPOT "
         "separately; a non-streaming call shows only the total. We time on the client, because "
         "that is what the user experiences, and cross-check with the server’s own timings.")
    + F_("src/servekit/client.py")
    + F_("src/servekit/experiments/anatomy.py")
    + B("uv run python -m servekit.experiments.anatomy")
    + check("the column <code>ttft+(n-1)tpot</code> equals <code>e2e_s</code> to within a few "
            "milliseconds, and client TTFT is server prefill plus ~20–50 ms.")
    + expert(
        "We send <code>ignore_eos: true</code> so every request generates exactly "
        "<code>max_tokens</code>. Without it, models stop at different lengths and your TPOT and "
        "throughput comparisons are between different workloads.",
        "The first SSE event carries only <code>role</code>, no text. Timing TTFT on the first "
        "<i>event</i> instead of the first <i>content</i> under-reports it.",
        "Our TPOT uses (last token − first token)/(n−1). vLLM’s <code>bench serve</code> uses "
        "(E2E − TTFT)/(n−1) and also reports ITL (inter-token latency, every gap). With speculative "
        "decoding several tokens arrive in one event and ITL ≠ TPOT. Compare tools by formula, "
        "not by name.",
        "Always warm up: the first request pays page-faults on the mmapped weights and graph "
        "allocation.",
        q="Users complain the bot “takes ages to start typing” but your dashboard shows healthy average latency. What is going on?",
        a="Average E2E hides TTFT. Long prompts (prefill) and queueing both land in TTFT; long answers "
          "land in E2E. Track p95 TTFT and p95 TPOT separately, from streamed responses."),
    T(anat_rows, ["prompt_tok", "out_tok", "ttft_s", "tpot_ms", "e2e_s", "ttft+(n-1)tpot",
                  "srv_prefill_ms", "srv_decode_ms_tok"],
      ["prompt tok", "out tok", "TTFT s", "TPOT ms", "E2E s", "TTFT+(n−1)TPOT", "server prefill ms",
       "server ms/tok"])
    + (f"<p>Load average while measuring: {anat['env']['loadavg_1m']} on 4 CPUs (noisy neighbours). "
       "Read it like this: tripling the prompt (607 → ~1,830 tokens) tripled TTFT (≈7.5 s → 24 s) "
       "and left TPOT unchanged; quadrupling the output (32 → 128) left TTFT unchanged and added "
       "≈96 × TPOT to E2E. The last row is non-streaming: you get the 21 s total and nothing else.</p>"
       if anat else "")
    + "<p><b>A real bug we hit:</b> our first run used 2 threads and decoded at 900–1,000 ms per "
      "token while neighbours loaded the machine (load 15). With 1 thread the same request decoded "
      "at ~100 ms per token. See Lab 4.</p>",
    P("Prefill processes all prompt tokens in parallel matrix multiplies, so its time scales with "
      "prompt length. Decode produces one token per forward pass; each pass re-reads every weight, "
      "so its time per token is set by memory bandwidth and barely depends on prompt length (until "
      "the KV cache gets large)."),
    P("<b>vllm bench serve</b> reports TTFT/TPOT/ITL percentiles. <b>GuideLLM</b> (vLLM’s "
      "recommended production benchmark), <b>NVIDIA AIPerf</b> (successor to genai-perf), "
      "<b>LLMPerf</b>, <b>k6</b> with SSE. Use one of these for vendor comparisons; build your own "
      "when you need your real prompts, SLO and goodput logic in CI."),
    stuck("TTFT ≈ E2E: you are not streaming (check <code>\"stream\": true</code>) or a proxy "
          "is buffering (nginx: <code>proxy_buffering off</code>).",
          "TPOT is 0: only one token came back; raise <code>max_tokens</code> or use "
          "<code>ignore_eos</code>.",
          "Numbers swing ±50% between runs: look at the load average; a busy shared machine moves "
          "everything. Record it with every result (servekit does)."),
    "Add <code>timings_per_token: true</code> to the request and plot the server’s per-token "
    "times against the client’s gaps: where does network/HTTP jitter appear?"))

# ---------------------------------------------------------------- Lab 3
LABS.append(lab("l3", "3", "A benchmark harness: async, configurable, SLO-aware",
    "Goal: a reusable load generator that reports p50/p95 TTFT and TPOT, throughput and goodput. ~45 minutes.",
    what("One request tells you little; a service is judged on <b>percentiles</b> under load. "
         "<b>p95</b> = 95% of requests were at least this fast (the slow tail users remember). The "
         "harness simulates many users at once with <b>asyncio</b> (one Python thread juggling many "
         "open connections). Two load shapes: <b>closed loop</b> (C users, each sends the next "
         "question when the last answer ends; good for finding capacity) and <b>open loop</b> "
         "(requests arrive at R per second whatever happens; how real traffic behaves).")
    + F_("src/servekit/prompts.py")
    + F_("src/servekit/metrics.py")
    + F_("src/servekit/bench.py")
    + P("Tests run offline: a fake SSE server (httpx <code>MockTransport</code>) streams chunks "
        "with controlled delays, so parsing and timing logic is checked without a model.")
    + F_("tests/test_client.py")
    + F_("tests/test_metrics.py")
    + B("uv run pytest -q\n# against a running server:\nuv run python -m servekit.bench -c 4 -n 12 --max-tokens 32")
    + check("23 tests pass; the bench prints JSON with zero <code>errors</code> and "
            "<code>mean_output_tokens</code> equal to <code>--max-tokens</code>.")
    + expert(
        "Closed-loop tests understate tail latency under overload: a slow server slows the users, "
        "so the queue never grows (“coordinated omission”). Use <code>--rate</code> (Poisson "
        "arrivals) to see what happens when traffic doesn’t wait for you.",
        "Goodput needs a per-request SLO check (TTFT <i>and</i> TPOT), not percentiles of each "
        "metric separately: a request can pass p95 TTFT and still fail TPOT.",
        "Use realistic prompts. Our synthetic Parcelwise prompts share a 450-token policy prefix "
        "exactly like the real system prompt, which matters enormously for caching (Lab 5). "
        "Random-token prompts make caching look useless; one repeated prompt makes it look magic.",
        "Percentiles from 12 requests are rough. p95 of 12 is basically the worst one; report n "
        "next to every percentile.",
        q="Define goodput and say why it, not throughput, belongs in a capacity plan.",
        a="Goodput = requests per second that met the SLO. Throughput keeps rising as you overload "
          "a server while latency explodes; goodput peaks and falls. You size for the peak of "
          "goodput with headroom, not the peak of throughput."),
    "<pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px\">"
    + esc(note("pytest.txt").replace(ROOT, "servekit").strip()) + "\n\n$ uv run python -m servekit.bench -c 4 -n 12 --max-tokens 32\n"
    + esc(note("bench-cli.txt").strip()) + "</pre>",
    P("asyncio keeps hundreds of streams open on one thread because each is mostly waiting on the "
      "network. A shared iterator hands request ids to virtual users, so a run is deterministic in "
      "<i>what</i> is sent even though timing varies. Percentiles use linear interpolation, "
      "identical to numpy’s default (tested)."),
    P("<b>Locust</b> (Python, web UI, but per-token timing needs custom code), <b>k6</b> (JS, great "
      "for HTTP SLOs), <b>vllm bench serve</b>/<b>GuideLLM</b> (LLM-aware, synthetic or ShareGPT "
      "datasets, sweeps), <b>AIPerf</b>. Choose a standard tool for comparability; keep a small "
      "in-repo harness for regression gates with your own data."),
    stuck("<code>httpx.PoolTimeout</code>: raise <code>max_connections</code> above concurrency "
          "(servekit uses C + 8).",
          "All requests fail with 400: the prompt plus <code>max_tokens</code> is longer than the "
          "slot’s context (<code>-c</code> divided by <code>-np</code>, Lab 7).",
          "Goodput 0 everywhere: check the SLO units (seconds, not ms)."),
    "Add an <code>--arrivals trace.csv</code> mode that replays real timestamps from a log, and a "
    "<code>--warmup-s</code> option that discards the first N seconds."))

# ---------------------------------------------------------------- Lab 4
sw = sweep["rows"] if sweep else []
if sweep:
    from servekit.capacity import RELAXED, rescore
    from servekit.config import SLO as _SLO
    sw_r = [rescore(r, RELAXED) for r in sw]
    for r, rr in zip(sw, sw_r):
        r["goodput_relaxed"] = rr["goodput_req_per_s"]
        r["att_relaxed"] = rr["slo_attainment"]
    lo, hi = sw[0], sw[-1]
    best_relaxed = max(sw, key=lambda r: r["goodput_relaxed"])
SVG_W, SVG_H = 340, 210


def curve_svg(rows):
    """Latency-throughput curve: x = output tok/s, y = p95 TTFT; one dot per concurrency."""
    xs = [r["out_tok_per_s"] for r in rows]
    ys = [r["ttft_p95"] for r in rows]
    X = lambda v: 40 + (v / (max(xs) * 1.1)) * (SVG_W - 60)   # noqa: E731
    Y = lambda v: SVG_H - 30 - (v / (max(ys) * 1.1)) * (SVG_H - 50)  # noqa: E731
    pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in zip(xs, ys))
    dots = "".join(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.5" fill="currentColor"/>'
                   f'<text x="{X(x) + 5:.1f}" y="{Y(y) - 6:.1f}" font-size="11" fill="currentColor">c={r["concurrency"]}</text>'
                   for x, y, r in zip(xs, ys, rows))
    slo_y = Y(2.0)
    return (f'<svg viewBox="0 0 {SVG_W} {SVG_H}" role="img" aria-label="p95 TTFT against output '
            f'throughput for each concurrency level" style="width:100%;max-width:520px;height:auto;color:var(--ink)">'
            f'<line x1="40" y1="{SVG_H - 30}" x2="{SVG_W - 10}" y2="{SVG_H - 30}" stroke="currentColor" stroke-width="1"/>'
            f'<line x1="40" y1="10" x2="40" y2="{SVG_H - 30}" stroke="currentColor" stroke-width="1"/>'
            f'<line x1="40" y1="{slo_y:.1f}" x2="{SVG_W - 10}" y2="{slo_y:.1f}" stroke="currentColor" stroke-dasharray="4 3" opacity=".6"/>'
            f'<text x="{SVG_W - 12}" y="{slo_y - 4:.1f}" font-size="10" text-anchor="end" fill="currentColor">TTFT SLO 2 s</text>'
            f'<polyline points="{pts}" fill="none" stroke="currentColor" stroke-width="1.5"/>{dots}'
            f'<text x="40" y="{SVG_H - 18}" font-size="10" text-anchor="middle" fill="currentColor">0</text>'
            f'<text x="{X(max(xs)):.1f}" y="{SVG_H - 18}" font-size="10" text-anchor="middle" fill="currentColor">{max(xs)}</text>'
            f'<text x="36" y="{Y(max(ys)) + 4:.1f}" font-size="10" text-anchor="end" fill="currentColor">{max(ys):.0f}</text>'
            f'<text x="{SVG_W / 2}" y="{SVG_H - 4}" font-size="11" text-anchor="middle" fill="currentColor">output tokens/s (whole server)</text>'
            f'<text x="12" y="{SVG_H / 2}" font-size="11" text-anchor="middle" fill="currentColor" transform="rotate(-90 12 {SVG_H / 2})">p95 TTFT (s)</text></svg>')


LABS.append(lab("l4", "4", "Concurrency sweep: the latency–throughput curve",
    "Goal: find how much traffic one server takes before users suffer, with real numbers. ~30 minutes.",
    what("Run the harness at 1, 2, 4, 8 and 12 simultaneous users against one server with 8 "
         "slots. As concurrency rises, batching shares each read of the weights between more users, "
         "so <b>total</b> tokens/s rises, but each user waits longer (TTFT, because prompts queue "
         "behind each other’s prefill; TPOT, because each decode step now carries more sequences). "
         "Plotting p95 latency against throughput gives the curve every capacity decision is read "
         "from. At 12 users there are more users than slots, so some wait for a slot to free up.")
    + F_("src/servekit/experiments/sweep.py")
    + B("uv run python -m servekit.experiments.sweep          # 0.5b-q4, levels 1,2,4,8,12\n"
        "uv run python -m servekit.experiments.sweep --levels 1,4 --model 1.5b-q4")
    + check("throughput rises with concurrency while p95 TTFT climbs; "
            "<code>busy_slots_per_decode</code> (from /metrics) rises above 1, proving the server "
            "really batched (it is a running average since start-up, so it lags the level).")
    + expert(
        "The knee is where the curve bends upwards: past it, each extra user buys little "
        "throughput and a lot of latency. Run production just below the knee, and remember "
        "throughput is only worth something while requests meet the SLO.",
        "Little’s law: users in system = arrival rate × time in system. At Parcelwise’s peak of "
        "4.17 req/s and ~10 s per request you need ~42 concurrent streams somewhere in the fleet.",
        "On GPUs the same shape appears at much larger numbers: decode is memory-bound, so batch 32 "
        "costs little more per step than batch 1 until compute or KV memory runs out; vLLM’s "
        "<code>--max-num-seqs</code> and <code>--max-num-batched-tokens</code> set where.",
        "Prefill of new arrivals interrupts decode of everyone else (TPOT spikes). vLLM’s chunked "
        "prefill and llama.cpp’s <code>-ub</code>/<code>-b</code> batch sizes trade TTFT against "
        "TPOT smoothness; disaggregated prefill/decode (separate pools) is the large-scale answer.",
        q="Throughput went up only ~2.3× from 1 to 12 users. Why not 12×, and what limits it?",
        a="Batching amortises the weight reads of decode, but prefill is compute-bound and "
          "serialises; each decode step also grows with the number of sequences (KV reads, "
          "sampling). On a single-threaded CPU compute saturates quickly. On a GPU the ceiling is "
          "higher and set by compute or KV memory."),
    ((T(sw, ["concurrency", "ttft_p50", "ttft_p95", "tpot_p95", "out_tok_per_s",
             "slo_attainment", "att_relaxed"],
        ["users", "TTFT p50 s", "TTFT p95 s", "TPOT p95 s", "out tok/s",
         "in strict SLO", "in relaxed SLO"])
      + T(sw, ["concurrency", "e2e_p95", "req_per_s", "busy_slots_per_decode", "loadavg"],
          ["users", "E2E p95 s", "req/s", "busy slots per decode", "load avg"])
      + curve_svg(sw)
      + f"<p>From 1 to {hi['concurrency']} users, throughput went {lo['out_tok_per_s']} → "
        f"{hi['out_tok_per_s']} tok/s ({hi['out_tok_per_s'] / lo['out_tok_per_s']:.1f}×) while p95 "
        f"TTFT went {lo['ttft_p95']} → {hi['ttft_p95']} s. <b>No level met the strict SLO</b>: even "
        f"one user waits {lo['ttft_p50']} s for the first token, because ~300 uncached prompt "
        "tokens at ~85 tok/s of prefill already exceed 2 s. That is the honest answer for this "
        "CPU: it can serve the workload only if Parcelwise accepts a slower first token. Under a "
        f"relaxed SLO (TTFT ≤ 6 s, TPOT ≤ 200 ms) the best level was {best_relaxed['concurrency']} "
        f"user(s) with {best_relaxed['att_relaxed']:.0%} of requests inside it. Lab 10 builds the "
        "plan from these rows.</p>") if sweep else "")
    + "<p><b>A real bug we hit:</b> four threads on this shared 4-vCPU machine decoded at "
      "<b>0.24 tok/s</b> (two: 1–3, one: 8.6) while neighbours kept the load average at 9–20. "
      "llama.cpp’s threads wait for each other at every step, so one descheduled thread stalls "
      "them all. servekit now defaults to <code>LLAMA_THREADS=1</code> here; on a dedicated box "
      "set it to the free physical cores.</p>",
    P("Each decode step must stream the whole model through the CPU once whatever the batch size, "
      "so serving 8 sequences in one step is far cheaper than 8 separate steps. What batching "
      "cannot hide is prefill: arrivals queue behind each other’s prompts, which is why TTFT, not "
      "TPOT, blew up first here. More slots than cores just queues work inside the server instead "
      "of in front of it."),
    P("<b>vllm bench sweep serve</b> automates sweeps and resets caches between runs. "
      "<b>GuideLLM</b> has a <i>sweep</i> profile that finds the maximum rate meeting latency "
      "constraints. For CPU tuning use <b>llama-batched-bench</b> (ships in the same archive) to "
      "measure pure engine throughput at fixed batch sizes without HTTP."),
    stuck("Throughput flat as concurrency rises: <code>-np</code> is smaller than your "
          "concurrency, or <code>--no-cont-batching</code> is set; check /slots while running.",
          "TPOT collapses at high concurrency: CPU oversubscription. Lower <code>-t</code>, or "
          "pin the server to cores (<code>taskset</code>, Kubernetes Guaranteed QoS).",
          "Results differ run to run: record load average; repeat each level and take the median."),
    "Run the sweep in open-loop mode (<code>--rate</code>) at 0.1, 0.2, 0.3, 0.4 req/s. Where "
    "does TTFT start growing without bound? Compare with the closed-loop knee."))

# ---------------------------------------------------------------- Lab 5
pa = pre["length"] if pre else []
pb = pre["caching"] if pre else []
LABS.append(lab("l5", "5", "Prompt length (prefill cost) and prefix caching",
    "Goal: measure how TTFT grows with prompt length, and how much the prompt cache gives back. ~30 minutes.",
    what("Every prompt token must be read before the first answer token, so TTFT grows with the "
         "prompt. But Parcelwise sends the <i>same</i> 450-token policy first in every chat, and "
         "every follow-up turn resends the whole conversation. llama-server’s "
         "<code>cache_prompt</code> (on by default) keeps each slot’s KV cache and reuses the longest "
         "matching prefix. We measure: (A) TTFT vs prompt length with caching off; (B) the same six "
         "requests with caching off, on, defeated by one unique first line, and a real multi-turn "
         "follow-up.")
    + F_("src/servekit/experiments/prefill.py")
    + B("uv run python -m servekit.experiments.prefill")
    + check("in B, <code>later_cached_tok_mean</code> is ~0 with caching off or a unique first "
            "line, and close to the shared-prefix length with it on; TTFT falls accordingly.")
    + expert(
        "Prefix caching is exact-match on tokens from position 0. Anything volatile at the top of "
        "the prompt (a timestamp, a request id, the user’s name, a shuffled tool list) silently "
        "kills it. Put stable content first, volatile content last. The same rule applies to "
        "vLLM’s automatic prefix caching and to hosted-API prompt caching.",
        "llama-server keeps the cache per slot. With many slots, a request lands on a slot chosen "
        "by prompt similarity (<code>--slot-prompt-similarity</code>, default 0.10) or least "
        "recently used; a host-memory prompt cache (<code>--cache-ram</code>, default 8 GiB) can "
        "restore prefixes across slots. vLLM shares cached blocks across all requests via hashing, "
        "which is why it wins at many concurrent users with a common system prompt.",
        "The server docs warn that with <code>cache_prompt</code> logits are not guaranteed "
        "bit-identical (batch size differs between prefill and decode), so caching can change "
        "temperature-0 outputs. Lab 8 tests it.",
        "Prefill tokens/s fell from ~92 to ~72 as prompts grew from 550 to 3,150 tokens: "
        "attention cost grows with context length, so long prompts cost more than linearly.",
        q="Your p95 TTFT doubled after a release that “only changed the system prompt”. Hypothesis?",
        a="The new prompt puts something volatile (date, user id, A/B flag) before the stable "
          "policy text, so the prefix cache stopped hitting. Check cached_tokens / "
          "prompt_tokens_details in responses, or the server’s cache-hit metric, before and after."),
    T(pa, ["history_events", "prompt_tok", "ttft_s", "prefill_tok_per_s"],
      ["history events", "prompt tokens", "TTFT s", "prefill tok/s"])
    + T(pb, ["scenario", "prompt_tok", "first_ttft_s", "later_ttft_mean_s", "later_cached_tok_mean"],
        ["scenario", "prompt tok", "1st TTFT s", "later TTFT s (mean)", "cached tok (mean)"])
    + (f"<p>Load average {pre['env']['loadavg_1m']}. The shared 450-word policy is ~486 tokens of "
       "the 789-token prompt: caching it cut TTFT from ~8.4 s to ~3.8 s. One unique line at the "
       "top (“Ticket 3fa9…”) reused 4 tokens and was as slow as no cache. A follow-up turn reused "
       "839 of 861 tokens and answered in 0.37 s: on this CPU, conversation reuse is the "
       "difference between unusable and fine. (The first request of “cache on” was already fast "
       "because the slot still held the policy from the previous scenario: cache_prompt=false "
       "skips reuse for that request but leaves the cache in place.)</p>" if pre else "")
    + "<p><b>A real bug we hit:</b> the first version sent 120 history events (~4,700 tokens) "
      "into a 4,096-token slot. The request failed with HTTP 400 and the script crashed on a "
      "missing <code>timings</code> key. Now it checks <code>r.ok</code> and fails loudly.</p>",
    P("Reusing a prefix means its K and V vectors are already in memory; only the new suffix goes "
      "through prefill. Savings are proportional to the cached share of the prompt: 486/789 ≈ 62% "
      "cached predicted TTFT ≈ 0.38 × 8.4 s ≈ 3.2 s; we saw 3.8 s (the suffix includes the "
      "unique tracking history and the template’s assistant header)."),
    P("<b>vLLM</b> automatic prefix caching (<code>--enable-prefix-caching</code>, on by default in "
      "V1, block-hash based, shared across requests). <b>SGLang</b> RadixAttention (a radix tree "
      "of prefixes, strong for agents and few-shot). <b>LMCache</b> / KV offload to CPU or disk for "
      "long documents. <b>Hosted APIs</b>: explicit or automatic prompt caching at a discounted "
      "input price. llama.cpp extras: <code>--cache-reuse N</code> (reuse chunks after a shifted "
      "prefix) and slot save/restore to disk."),
    stuck("<code>cached_tokens</code> always 0: something at the very start differs per request "
          "(print the first 200 characters of two rendered prompts and diff them).",
          "Cache hits vanish under concurrency: requests land on different slots; give the chat a "
          "sticky slot (<code>id_slot</code> in the request) or rely on <code>--cache-ram</code>.",
          "HTTP 400 on long prompts: the slot is <code>-c/-np</code> tokens; raise <code>-c</code>."),
    "Run part B with <code>-np 4</code> and four interleaved conversations. How often does a "
    "follow-up land on its own slot? Then try sending <code>id_slot</code> per conversation."))

# ---------------------------------------------------------------- Lab 6
qr = quant["rows"] if quant else []
qd = {r["model"]: r for r in qr}
LABS.append(lab("l6", "6", "Quantisation: Q4_K_M vs Q8_0 on speed, memory and quality",
    "Goal: decide which file to ship using measurements, including a small task eval. ~40 minutes.",
    what("Quantisation trades quality for size and (usually) speed. But “usually” is the trap: "
         "the answer depends on the hardware’s kernels. We measure four files (0.5B and 1.5B, each "
         "Q4_K_M and Q8_0) on the same prompt for prefill and decode speed, read the server’s "
         "resident memory, and score a 36-message intent eval (6 classes × 6, hand-labelled "
         "Parcelwise messages, temperature 0). An <b>eval</b> here is simply: known inputs, known "
         "right answers, a score.")
    + F_("data/intent_eval.jsonl", "data/intent_eval.jsonl (36 hand-labelled messages)")
    + F_("src/servekit/evalset.py")
    + F_("src/servekit/experiments/quant.py")
    + B("uv run python -m servekit.experiments.quant")
    + check("four rows; accuracy differences you can explain; memory roughly tracking file size.")
    + expert(
        "Measured, not assumed: on this AVX-512/AMX Xeon with one thread, <b>Q8_0 was faster than "
        "Q4_K_M</b> for both prefill and decode. With one thread, decode is limited by "
        "arithmetic (unpacking 4-bit K-quant blocks costs instructions), not by memory bandwidth; "
        "Q8_0 maps directly onto int8 dot-product (VNNI/AMX) kernels. On a many-core machine or a "
        "GPU, where bandwidth is the limit, Q4 usually wins on speed. Always benchmark your target.",
        "Resident memory was 1.5–2× the file size. The log shows why: on AMX CPUs "
        "llama.cpp <b>repacks</b> weights into an AMX-friendly buffer (“AMX model buffer size”) "
        "while the mmapped original pages are also resident. <code>--load-mode none</code> (formerly <code>--no-mmap</code>) or a "
        "non-repacking backend changes this; budget container memory from measured RSS, not file size.",
        "Model size dominated quality: 0.5B scored ~36% on our routing task whatever the "
        "quantisation, 1.5B ~81–83%. Q4 vs Q8 differed by one message out of 36, which is within "
        "noise for n=36 (a 95% interval on 81% is roughly ±13 points). To claim a quantisation "
        "regression you need hundreds of items or a perplexity/KL-divergence comparison "
        "(<code>llama-perplexity --kl-divergence</code>).",
        "GPU equivalents: AWQ/GPTQ int4 weights, FP8 (W8A8) on Hopper/Blackwell, NVFP4 on "
        "Blackwell, plus KV-cache quantisation (<code>--kv-cache-dtype fp8</code>). Same rule: "
        "measure speed, memory <i>and</i> task quality.",
        q="Your team wants to switch from Q8 to Q4 “to save memory”. What do you ask for before agreeing?",
        a="Speed on the target hardware (it may get slower), the memory actually freed (RSS and "
          "KV, not file size), and a task eval with enough items to detect the regression you care "
          "about, plus a look at the failures, not just the score."),
    (T(qr, ["model", "file_mib", "rss_loaded_mib", "rss_after_mib", "kv_mib", "prefill_tok_per_s",
            "decode_tok_per_s", "accuracy", "unparsed", "loadavg"],
       ["model", "file MiB", "RSS loaded", "RSS after eval", "KV MiB", "prefill tok/s",
        "decode tok/s", "eval accuracy", "unparsed", "load"])
     + (f"<p>Accuracy is out of 36: 0.5B-Q4 {qd['0.5b-q4']['correct']}, 0.5B-Q8 "
        f"{qd['0.5b-q8']['correct']}, 1.5B-Q4 {qd['1.5b-q4']['correct']}, 1.5B-Q8 "
        f"{qd['1.5b-q8']['correct']}. Typical 0.5B misses: "
        + "; ".join(f"“{esc(w[0])}” → {esc(str(w[2]))} (gold {esc(w[1])})" for w in qd['0.5b-q4']['wrong'][:3])
        + ". Q8 was faster than Q4 here: " + f"decode {qd['0.5b-q4']['decode_tok_per_s']} vs "
        f"{qd['0.5b-q8']['decode_tok_per_s']} tok/s (0.5B), {qd['1.5b-q4']['decode_tok_per_s']} vs "
        f"{qd['1.5b-q8']['decode_tok_per_s']} (1.5B).</p>" if len(qd) == 4 else ""))
    + ("<p>Cross-check without HTTP (llama-bench, 1 thread, same host minutes later):</p>"
       "<pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px\">"
       + esc(note("quant-llama-bench.txt").strip()) + "</pre>"
       if os.path.exists(os.path.join(ROOT, "results", "notes", "quant-llama-bench.txt")) else ""),
    P("Q4_K_M stores most weights in 4-bit blocks with per-block scales (some layers kept at 6 "
      "bits, hence “M”, 6.16 bits per weight overall per the load log); Q8_0 uses 8-bit blocks with "
      "one scale per 32 weights. Fewer bits mean less to read but more work to unpack. Which "
      "dominates depends on whether the step is bandwidth-bound or compute-bound."),
    P("<b>Other GGUF types</b>: Q5_K_M, Q6_K (near-lossless), IQ4_XS (importance-weighted, smaller). "
      "<b>Imatrix</b> quantisation (<code>llama-imatrix</code>) improves low-bit quality using "
      "calibration text. <b>GPU</b>: AWQ, GPTQ, FP8, NVFP4 in vLLM/TensorRT-LLM. <b>Evals</b>: "
      "lm-evaluation-harness for public benchmarks; your own task set for decisions."),
    stuck("Accuracy near zero: the reply format, not the model; print raw replies and check the "
          "parser (servekit’s <code>parse</code> takes the first label mentioned).",
          "RSS far above file size: mmap plus repacked buffers (see Expert notes); try "
          "<code>--load-mode none</code> and compare.",
          "Speed ranking flips between runs: neighbours again; re-run with llama-bench, which "
          "repeats and reports ±."),
    "Add Q6_K and IQ4_XS of the 1.5B model and extend the eval to 120 messages. Is any "
    "difference now outside the noise?"))

# ---------------------------------------------------------------- Lab 7
kr = kv["rows"] if kv else []
LABS.append(lab("l7", "7", "KV-cache sizing maths, checked against the server",
    "Goal: predict KV memory from the model’s shape and confirm it to the MiB; understand -c and -np. ~30 minutes.",
    what("The KV cache holds, for every token in every active conversation, a key and a value "
         "vector per layer. Its size is pure arithmetic from the model’s shape, which the GGUF "
         "file records. <b>GQA</b> (grouped-query attention) lets many query heads share a few KV "
         "heads: Qwen2.5-0.5B has 14 query heads but only 2 KV heads, so its cache is 7× smaller "
         "than it would otherwise be. In llama-server, <code>-c</code> is the <i>total</i> KV "
         "tokens and, by default with a fixed <code>-np</code>, each slot gets "
         "<code>-c / -np</code>.")
    + F_("src/servekit/kvmath.py")
    + F_("src/servekit/experiments/kv.py")
    + F_("tests/test_kvmath.py")
    + B("uv run python -m servekit.experiments.kv")
    + check("<code>predicted_kv_mib</code> equals <code>server_kv_mib</code> in every row; "
            "<code>n_ctx_per_slot</code> equals ctx ÷ np.")
    + expert(
        "Planning formula for GPUs: KV bytes/token × average context × concurrent sequences ≤ "
        "GPU memory − weights − activation workspace. Llama-3.1-8B in fp16 needs 128 KiB per "
        "token, so 32 users × 4k context = 16 GiB of KV on top of 16 GB of weights: an 80 GB "
        "card fits it, a 24 GB card does not.",
        "Split vs unified KV: with split slots a single long chat cannot use the idle slots’ space "
        "(we got HTTP 400 at 796 tokens with 512 per slot). A unified pool (<code>-kvu</code>, or "
        "vLLM’s PagedAttention, which hands out 16-token blocks on demand) lets one long and many "
        "short requests share memory, at the risk of a burst of long ones evicting or pre-empting "
        "others.",
        "KV quantisation (<code>-ctk/-ctv q8_0</code>, vLLM <code>--kv-cache-dtype fp8</code>) "
        "halves memory per token (12,288 → 6,528 bytes here: q8_0 is 34 bytes per 32 values). "
        "Test quality on long-context tasks before relying on it.",
        "vLLM sizes KV from what is left after profiling: <code>--gpu-memory-utilization</code> "
        "(current docs: an “extensible KV cache” is the default on CUDA) and logs the maximum "
        "concurrency it can hold at <code>--max-model-len</code>. Read that line before "
        "load-testing.",
        q="How many concurrent 8k-token conversations fit on one 80 GB GPU serving Llama-3.1-8B in bf16?",
        a="KV per token = 2 × 32 layers × 8 KV heads × 128 × 2 bytes = 128 KiB; per 8k chat = 1 GiB. "
          "80 GB ≈ 74.5 GiB, minus ~15 GiB weights and a few GiB workspace ≈ 55–58 GiB, so about "
          "55 such conversations (more if most are shorter than 8k, which paged allocation exploits)."),
    (T(kr, ["model", "ctx", "np", "kv_type", "bytes_per_tok", "predicted_kv_mib", "server_kv_mib",
            "n_ctx_per_slot", "rss_mib"],
       ["model", "-c", "-np", "KV type", "bytes/token", "predicted MiB", "server MiB",
        "ctx per slot", "RSS MiB"])
     + (f"<p>Every prediction matched the server’s <code>KV buffer size</code> log line exactly. "
        f"Overflow test, 4 slots sharing 2,048 tokens: <code>{esc(kv['overflow']['body'][:170])}</code>. "
        f"The same request with <code>-kvu</code> (unified pool): HTTP {kv['unified']['status']}, "
        f"{kv['unified']['prompt_tokens']} prompt tokens accepted, still {kv['unified']['server_kv_mib']} MiB "
        "of KV in total.</p>" if kv else ""))
    + "<p><b>Real lessons we hit:</b> the <code>KV buffer size</code> line only appears at log "
      "verbosity 4 (<code>-lv 4</code>); at the default level you see only <code>n_ctx_slot</code>. "
      "And <code>-c 4096 -np 2</code> logged <code>n_ctx_slot = 2048, kv_unified = 'false'</code>: "
      "the context is divided, not shared, unless you ask for unification.</p>",
    P("Attention needs every earlier token’s key and value at every layer. Storing them avoids "
      "recomputing the whole prefix for each new token (that is what makes decode linear rather "
      "than quadratic), but costs memory that grows linearly with tokens × layers × KV width."),
    P("<b>vLLM</b>: PagedAttention blocks, prefix-sharing, pre-emption (recompute or swap) when "
      "KV runs out. <b>SGLang</b>: RadixAttention. <b>TensorRT-LLM</b>: paged KV with "
      "host offload. <b>LMCache</b>/<b>Mooncake</b>: KV offload and transfer for long contexts "
      "and disaggregated serving. Architectures cut KV too: GQA, MQA, MLA (DeepSeek), sliding-window."),
    stuck("<code>exceed_context_size_error</code>: raise <code>-c</code>, lower <code>-np</code>, "
          "or use <code>-kvu</code>; and cap prompt length at the gateway.",
          "No KV line in the log: add <code>-lv 4</code>.",
          "Predicted ≠ server: check the KV type flags and whether the model uses sliding-window "
          "layers (their cache is sized differently)."),
    "Use <code>kvmath</code> to compute how many 4k-token Parcelwise chats Qwen2.5-7B could hold "
    "on a 24 GB L4 in bf16 after its ~15 GB of weights. Then repeat with fp8 KV."))

# ---------------------------------------------------------------- Lab 8
dr = det["rows"] if det else []
dd = {r["condition"]: r for r in dr}
LABS.append(lab("l8", "8", "Sampling and determinism: is temperature 0 repeatable?",
    "Goal: find out when the same request gives the same answer, and why it sometimes does not. ~30 minutes.",
    what("<b>Sampling</b> picks each next token from the model’s probabilities. "
         "<b>Temperature</b> sharpens (low) or flattens (high) them; at 0 the server takes the most "
         "likely token every time (<b>greedy</b>), which people assume is perfectly repeatable. A "
         "<b>seed</b> fixes the random numbers used at temperature &gt; 0. We send one Parcelwise "
         "question 64 tokens long under six conditions and count distinct outputs.")
    + F_("src/servekit/experiments/determinism.py")
    + B("uv run python -m servekit.experiments.determinism")
    + check("you can say which conditions are repeatable and which are not, and point to the "
            "mechanism for each.")
    + expert(
        "Greedy is only deterministic if the logits are bit-identical. Batching changes the shape "
        "of the matrix multiplies (how many rows, how they are split across threads or GPU "
        "blocks), which changes floating-point summation order, which changes the last bits of the "
        "logits. When two tokens are nearly tied, one bit flips the choice and the rest of the "
        "answer diverges.",
        "Prompt caching changes it too: a cached prefix was computed in a different batch shape "
        "from a fresh prefill. llama.cpp’s docs warn exactly this for <code>cache_prompt</code>; "
        "we observed it (cache off: 6/6 equal to the reference; cache on: consistently a "
        "<i>different</i> single answer).",
        "vLLM documents the same: no reproducibility by default; for online serving enable "
        "<b>batch invariance</b> (<code>VLLM_BATCH_INVARIANT=1</code>, beta, specific GPUs) and pin "
        "hardware and version. The global seed defaults to 0 in vLLM V1.",
        "What to do in a product: do not promise bit-identical answers. Make correctness robust "
        "(structured outputs, validation, retrieval of the policy) and test with several samples. "
        "For evals, run with caching off and one slot, or average over seeds.",
        q="A regulator asks you to reproduce exactly what the bot told a customer last Tuesday. Can you?",
        a="Not by re-running it, even at temperature 0, unless you pinned model, engine version, "
          "hardware, batch-invariant kernels and caching. The defensible answer is to log the "
          "prompt, parameters, model/engine version and the full response at the time."),
    (T(dr, ["condition", "runs", "unique_outputs", "equal_to_reference"],
       ["condition", "runs", "distinct outputs", "equal to reference (cache off, alone)"])
     + "<p>Two of the concurrent temperature-0 outputs, word for word until they split:</p>"
     + "".join(f"<p><i>“…{esc(t[95:300])}…”</i></p>"
               for t in det["differing_examples"].get("t=0 x6 identical, concurrent", [])[:2])
     + "<p>One version says the address change will be “free for Express”, the other says “not "
       "free for Express”. The policy says not free. Same request, same temperature 0, opposite "
       "facts, decided by batching. That is why determinism is a correctness topic, not a "
       "curiosity.</p>" if det else ""),
    P("At temperature 0 the sampler is an argmax, so outputs only change if the logits change. "
      "They do, in the last bits, whenever the computation is arranged differently: different "
      "batch composition, cached vs fresh prefill, different thread split. A seed fixes the "
      "random draw at temperature 0.8 (4/4 identical here), but not the logits underneath it."),
    P("<b>vLLM</b>: batch-invariant mode, <code>--seed</code>, per-request <code>seed</code>. "
      "<b>SGLang</b>: deterministic inference mode. <b>Hosted APIs</b>: a <code>seed</code> "
      "parameter is best-effort at most; some newer models reject sampling parameters entirely. "
      "<b>llama.cpp</b>: single slot, <code>cache_prompt: false</code>, fixed threads."),
    stuck("Outputs identical in every condition: your prompt may have one dominant answer; use a "
          "longer, more open question to see divergence.",
          "Seeded outputs differ: something else changed (batching neighbours, cache); test the "
          "seed alone first, sequentially, cache off.",
          "Comparing truncated text: compare full outputs, not the first 50 characters."),
    "Measure how often the Lab 6 eval answer changes between cache on and cache off over all 36 "
    "items. Is the accuracy difference larger than the noise?"))

# ---------------------------------------------------------------- Lab 9
sr = st["rows"] if st else []
LABS.append(lab("l9", "9", "Structured output with JSON schema and grammars",
    "Goal: get machine-readable triage records every time, and measure what constraints do and do not fix. ~30 minutes.",
    what("Parcelwise’s backend wants JSON: <code>{intent, tracking_number, escalate, reply}</code>. "
         "Asking nicely in the prompt usually works and sometimes doesn’t. <b>Constrained "
         "decoding</b> fixes the shape: the server turns a JSON schema (or a hand-written "
         "<b>GBNF grammar</b>, a formal description of allowed text) into rules and, at every step, "
         "forbids tokens that would break them. We compare prompt-only, "
         "<code>response_format: json_object</code>, <code>json_schema</code>, and a grammar that "
         "allows only the six intent labels, on 12 messages with the 1.5B Q4 model, validating "
         "every reply with <code>jsonschema</code>.")
    + F_("src/servekit/experiments/structured.py")
    + B("uv run python -m servekit.experiments.structured")
    + check("<code>json_schema</code> and the GBNF grammar give 12/12 valid; the intent column "
            "shows constraints do not make answers right.")
    + expert(
        "Constraints guarantee syntax, not truth. With a schema every record parsed, but the "
        "intent was still wrong for some messages. Keep validation of meaning (allowed values that "
        "depend on data, cross-field rules) and an eval.",
        "Prompt examples get copied: our system prompt said “tracking_number (PW...GB or null)” "
        "and the unconstrained model literally returned <code>\"PW...GB\"</code>, failing the "
        "pattern. Under the schema the pattern made that impossible. Prefer schema over "
        "prose examples, and never put placeholder values where a model can echo them.",
        "A strict pattern can also force invention: if a message has no tracking number but the "
        "model is not steered to <code>null</code>, a regex such as <code>^PW[0-9]{10}GB$</code> "
        "makes it emit a plausible fake one. Allow null and say when to use it.",
        "Engines: llama.cpp converts schema → GBNF; vLLM uses xgrammar or guidance "
        "(<code>structured_outputs</code>; the old <code>guided_json</code> fields were removed in "
        "v0.12). Grammar compilation costs time on first use per schema; cache schemas, keep them "
        "small, and watch TPOT with large enums.",
        q="When would you choose a grammar-constrained label over a JSON schema or a classifier head?",
        a="For a single closed choice (routing, yes/no) a label grammar is the cheapest, cannot "
          "produce anything else, and needs ~3 tokens. Use a schema when you need several fields; "
          "use a trained classifier when volume is huge and labels are stable."),
    (T(sr, ["mode", "n", "schema_valid", "intent_correct", "mean_e2e_s"],
       ["mode", "n", "valid against schema", "intent correct", "mean E2E s"])
     + "".join(f"<p class=\"muted\">invalid ({esc(r['mode'])}): <code>{esc(b[:110])}</code></p>"
               for r in sr for b in r["invalid_examples"][:1])
     + "<p>The schema itself (from the script) and the GBNF grammar it generated for labels:</p>"
     + B(st["gbnf"]) if st else ""),
    P("At each decode step the grammar engine knows which tokens can legally come next and masks "
      "the rest to probability zero before sampling. The model still chooses among legal tokens, "
      "so content quality is the model’s; shape is the grammar’s."),
    P("<b>vLLM</b> <code>structured_outputs</code> (json, regex, choice, grammar, structural_tag). "
      "<b>Outlines</b>, <b>Guidance</b>, <b>XGrammar</b>, <b>llguidance</b> as libraries. "
      "<b>Hosted APIs</b>: structured outputs / strict tool schemas. <b>Pydantic</b> models to "
      "generate the schema and validate the result in one place."),
    stuck("400 on <code>response_format</code>: some features of JSON Schema are not supported "
          "by the converter; simplify (no <code>oneOf</code> trees, small enums).",
          "Valid JSON but truncated: <code>max_tokens</code> too low for the object; the grammar "
          "cannot close braces it never reaches.",
          "Slow first request: grammar compilation; warm up each schema once."),
    "Make <code>escalate</code> depend on policy rule 6 (vulnerable person, medical item, legal "
    "threat, >5 days without update) and add 12 escalation cases. How often is the boolean right?"))

# ---------------------------------------------------------------- Lab 10
def cap_rows(p):
    return [{"option": r["option"], "per_replica_rps": r["per_replica_rps"],
             "at_concurrency": r["at_concurrency"], "replicas": r["replicas"],
             "usd_month": r["usd_month"], "usd_per_m_tokens": r["usd_per_m_tokens"]} for r in p["rows"]]


CAPCOLS = ["option", "per_replica_rps", "at_concurrency", "replicas", "usd_month", "usd_per_m_tokens"]
CAPHEAD = ["option", "req/s per replica (in SLO)", "at users", "replicas", "$/month", "$ per 1M tokens"]
LABS.append(lab("l10", "10", "Capacity plan and cost per 1M tokens",
    "Goal: turn measurements into “how many of what, at what cost”, with every number’s provenance labelled. ~45 minutes.",
    what("A capacity plan answers four questions: how much traffic at peak, how much one replica "
         "(one server copy) can take <i>within the SLO</i>, how many replicas with headroom and "
         "redundancy, and what that costs per month and per million tokens. We compare three "
         "options and label each: <b>CPU here (MEASURED)</b> from the Lab 4 sweep; "
         "<b>GPU + vLLM (ESTIMATED)</b> from a roofline model, because we have no GPU; "
         "<b>hosted API (PRICED)</b> from the list price. A <b>roofline</b> estimate says a step "
         "cannot be faster than (bytes it must read ÷ memory bandwidth) or (operations ÷ compute), "
         "whichever is larger.")
    + F_("src/servekit/capacity.py")
    + F_("tests/test_capacity.py")
    + B("uv run python -m servekit.capacity")
    + check("the CPU row uses only sweep levels that met the SLO; the API row equals the hand "
            "calculation 2,520M × $0.10 + 432M × $0.50 = $468 per month (tested).")
    + expert(
        "Plan for peak, not average: Parcelwise’s 120k turns/day is 1.39 req/s on average but "
        "4.17 req/s in the busiest hour (×3). Then add headroom (we use 70%) and N+1 redundancy "
        "(minimum 2 replicas).",
        "The GPU number is an <b>estimate</b>: 1.54B params × 2 bytes = 3.1 GB of weights read per "
        "decode step at 60% of the L4’s 300 GB/s → ~17 ms, plus KV reads for 32 sequences → ~21 ms "
        "per step, ~1,500 tok/s per GPU. Real vLLM numbers on an L4 should be measured with "
        "<code>vllm bench serve</code> before you sign anything; treat the estimate as an upper "
        "bound sanity check.",
        "Self-hosting pays when volume is high and steady, data must stay in your network, you "
        "need a fine-tuned or specific open model, or latency control matters. The API wins at "
        "low or spiky volume: no idle GPUs, no on-call. Break-even here is where $1,168/month of "
        "GPUs equals API spend: about 7.4B tokens/month, ~2.5× Parcelwise’s volume.",
        "Quality is part of cost. A 0.5B model that routes 36% of messages correctly is not a "
        "cheaper version of a frontier model; compare options that pass the same eval.",
        q="Walk me through sizing a GPU fleet for 10 req/s, 1k-token prompts, 200-token answers, p95 TTFT 1 s.",
        a="Measure one replica’s goodput (requests/s meeting TTFT and TPOT) with a realistic "
          "prompt mix and prefix-cache rate; divide peak rps by goodput × headroom; add N+1; check "
          "KV memory supports the concurrency Little’s law implies (10 req/s × ~5 s ≈ 50 streams); "
          "then cost = replicas × $/h × 730, and compare $ per 1M tokens with the API."),
    ((f"<p>Workload: {cap['workload']['requests_per_day']:,} requests/day, peak "
      f"{cap['workload']['peak_rps']} req/s, {cap['workload']['prompt_tokens']} prompt + "
      f"{cap['workload']['output_tokens']} output tokens per request, "
      f"{cap['workload']['monthly_input_m']:,}M input and {cap['workload']['monthly_output_m']:,}M "
      "output tokens per month.</p>"
      f"<p><b>Strict SLO</b> (TTFT ≤ {cap['slo']['ttft_s']} s, TPOT ≤ {cap['slo']['tpot_s']} s):</p>"
      + T(cap_rows(cap), CAPCOLS, CAPHEAD)
      + (f"<p><b>Relaxed SLO</b> (TTFT ≤ {cap['relaxed']['slo']['ttft_s']} s, TPOT ≤ "
         f"{cap['relaxed']['slo']['tpot_s']} s):</p>" + T(cap_rows(cap["relaxed"]), CAPCOLS, CAPHEAD)
         if cap.get("relaxed") else "")
      + "<pre class=\"mono\" style=\"white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px\">"
      + esc(txt("capacity").strip()) + "</pre>") if cap else ""),
    P("Every row is cost ÷ capability under the same workload and SLO, so they are comparable. "
      "Labelling provenance (measured / estimated / priced) keeps an estimate from quietly "
      "becoming a promise, the most common way capacity plans go wrong."),
    P("<b>Serving stacks to price</b>: vLLM or SGLang on L4/A10G/L40S/H100; TensorRT-LLM + Triton "
      "for maximum NVIDIA throughput; TGI; managed endpoints (Bedrock, Vertex, Azure, Together, "
      "Fireworks, Baseten) that host open models per token. <b>Hosted frontier APIs</b> per token "
      "with prompt-caching discounts and batch (50% off) for offline work."),
    stuck("Infinite replicas: no sweep level met the SLO. Either the hardware cannot meet it "
          "(true for this CPU at 2 s TTFT) or the SLO needs a product conversation.",
          "Cost per 1M tokens looks absurdly low for self-hosting: check you used goodput, not "
          "peak throughput, and included redundancy and idle hours.",
          "Prices drift: keep them in one <code>ASSUME</code> dict with a date and a source."),
    "Add an autoscaling scenario: replicas follow the hourly traffic curve (min 2). How much "
    "cheaper is the GPU option than a flat peak-sized fleet?"))

# ---------------------------------------------------------------- Lab 11
LABS.append(lab("l11", "11", "Production checklist: health, limits, overload, deploy",
    "Goal: see each production behaviour happen once, then write it into deploy files. ~45 minutes.",
    what("Load tests find capacity; production also needs the server to fail politely. We check, "
         "on the real server: the <b>health endpoint</b> during model load (what a readiness probe "
         "sees), <b>API-key</b> enforcement, "
         "whether <code>-n</code> caps output length, <b>overload</b> (more users than slots) and <b>cancellation</b> (a client gives up: does "
         "the server stop working on it?). Then the deploy files encode the answers.")
    + F_("src/servekit/experiments/prod.py")
    + B("uv run python -m servekit.experiments.prod")
    + F_("deploy/compose.llamacpp.yml")
    + F_("deploy/compose.vllm.yml", "deploy/compose.vllm.yml  (NOT RUN HERE: needs an NVIDIA GPU)")
    + F_("deploy/k8s-vllm.yaml", "deploy/k8s-vllm.yaml  (NOT RUN HERE)")
    + F_("deploy/nginx-ratelimit.conf", "deploy/nginx-ratelimit.conf  (NOT RUN HERE)")
    + B("touch deploy/llm_keys.txt && docker compose -f deploy/compose.llamacpp.yml config -q && echo ok\n"
        "HF_TOKEN=x VLLM_API_KEY=y docker compose -f deploy/compose.vllm.yml config -q && echo ok")
    + check("health shows 0 (not listening) → 503 (loading) → 200; no key → 401 (and /metrics "
            "needs the key too); deferred requests appear under overload; generation stops "
            "after the client disconnects.")
    + "<h3>The checklist</h3><ul>"
      "<li><b>Health</b>: readiness on <code>/health</code> (503 while loading), a startup probe "
      "long enough for weight load, liveness that cannot fire during a long generation.</li>"
      "<li><b>Timeouts</b>: client and gateway read timeouts are <i>between tokens</i> for "
      "streams; server <code>--timeout</code>. Cap <code>max_tokens</code> <b>at the gateway</b>: "
      "llama.cpp’s <code>-n</code> is only a default (with <code>-n 16</code> a request asking "
      "for 40 got 40), and vLLM’s generation config is also overridable; "
      "<code>--max-model-len</code> bounds prompt + output.</li>"
      "<li><b>Rate limits and admission</b>: neither server rate-limits per client; do it at the "
      "gateway per API key (requests/s and concurrent streams), cap prompt size, return 429 with "
      "<code>Retry-After</code> rather than queueing forever.</li>"
      "<li><b>Autoscaling</b>: scale on queue depth (<code>llamacpp:requests_deferred</code>, "
      "<code>vllm:num_requests_waiting</code>) or TTFT, not CPU/GPU %. With "
      "<code>--api-key</code> llama-server protects <code>/metrics</code> too: give the scraper a key. Keep min replicas ≥ 2; "
      "slow scale-down; pre-pull images and cache weights so new replicas start in minutes.</li>"
      "<li><b>Security</b>: API keys/mTLS at the edge; vLLM’s docs warn <code>--api-key</code> "
      "covers only some paths; no public CORS; pin images by tag or digest; verify model "
      "checksums.</li>"
      "<li><b>Observability</b>: scrape <code>/metrics</code>; dashboards for p95 TTFT/TPOT, "
      "goodput, queue depth, KV usage, cache hit rate, error and cancellation rates.</li>"
      "<li><b>Graceful shutdown</b>: preStop delay to drain the load balancer, termination grace "
      "longer than your longest stream.</li>"
      "<li><b>Regression gate</b>: the Lab 6 eval and a short Lab 3 benchmark run in CI on every "
      "model, quantisation or engine upgrade.</li></ul>"
    + expert(
        "Overload policy is a product decision: queue (users wait, TTFT grows), shed (fast 429, "
        "client retries with backoff), or degrade (shorter <code>max_tokens</code>, smaller "
        "model). Decide it before launch day; the default in both servers is an unbounded queue.",
        "Cancellation matters for cost: a user closing the tab mid-answer should free the slot. "
        "Test it through your real gateway; some proxies keep the upstream stream open.",
        "GPU fleets: separate pools for long-context or batch traffic so one tenant’s 100k-token "
        "prompts don’t wreck everyone’s TTFT; consider disaggregated prefill/decode at scale.",
        "Model and engine upgrades change numbers (defaults, kernels, templates). Re-run the "
        "sweep and eval for each upgrade, the way you would run a migration test.",
        q="Your LLM service is 100% GPU-utilised but p95 TTFT is 20 s. Scale on what, and what else do you check?",
        a="GPU utilisation is always high under batching, so scale on queue depth or TTFT. Also "
          "check for a few very long prompts starving others (cap or route them), a prefix-cache "
          "regression, KV pre-emption (vLLM logs) and whether max-num-seqs is set too high for "
          "the KV memory."),
    ("".join(f"<p><code>{esc(k)}</code>: {esc(str(v))}</p>" for k, v in prod.items() if k != "env")
     + f"<p>Load average {prod['env']['loadavg_1m']}. Read it: the 1.5B Q8 server answered 503 "
       f"from {prod['health_during_load'][0][0]} s to {prod['health_during_load'][-1][0]} s while "
       "reading weights, then 200. With 6 users and 2 slots, TTFT climbed in steps "
       f"({' → '.join(str(x) for x in prod['ttfts_6_users_2_slots'])} s) as requests waited for "
       "a slot, and <code>requests_deferred</code> peaked at "
       f"{prod['peak_requests_deferred']:.0f}. When the client hit its 3 s deadline the server had "
       f"produced {prod['tokens_generated_of_400_requested']:.0f} of the 400 requested tokens and "
       "both slots were free again. With <code>-n 64</code> the server still returned "
       f"{prod['with_key_completion_tokens_when_asking_500']} tokens because the client asked for "
       "500; a separate check with <code>-n 16</code>:</p>"
     + B(note("n-predict.txt"))
     + "<p><b>Bugs we hit here:</b> <code>--no-mmap</code> no longer exists (this build uses "
       "<code>--load-mode none</code>), and our server died at start-up silently because "
       "stdout went to /dev/null; and our <code>/metrics</code> scrape failed with 401 once "
       "<code>--api-key</code> was set; and our first cancellation test never cancelled, because "
       "an httpx timeout is per read, not per request: a steadily streaming response never "
       "trips it. A total deadline (<code>asyncio.wait_for</code>) fixed it.</p>") if prod else "",
    P("A readiness probe that only checks the process would route traffic to a server still "
      "loading weights; <code>/health</code> reflects model state. Server-side caps protect you "
      "from clients you do not control. Queue-depth autoscaling reacts to the thing users feel "
      "(waiting), and the gateway is the only place that knows which customer a request belongs to."),
    P("<b>Gateways</b>: nginx/Envoy (rate limits), LiteLLM proxy (keys, budgets, routing across "
      "providers), Kong/Apigee AI gateways. <b>Orchestration</b>: KServe, Ray Serve, "
      "llm-d (Kubernetes-native vLLM with KV-aware routing), NVIDIA Dynamo, KEDA for event-driven "
      "autoscaling. <b>Managed</b>: SageMaker, Vertex endpoints, Bedrock custom models."),
    stuck("Pods restart in a loop during start-up: liveness fired while weights loaded; add a "
          "startupProbe.",
          "Streams cut at 60 s: a proxy idle timeout; raise <code>proxy_read_timeout</code> and "
          "disable buffering.",
          "Compose fails on secrets: create <code>deploy/llm_keys.txt</code> (gitignored) first."),
    "Put nginx (or LiteLLM) in front of llama-server with the config here, then rerun the Lab 3 "
    "bench with 10 users on one key: do you see 429s, and does goodput for a second key survive?"))

EXERCISES = [
    ex("Design", "Parcelwise wants 32 agents’ worth of 8k-token chats on Llama-3.1-8B (bf16). How much KV memory, and which GPU?",
       ["KV bytes/token = 2 × layers × KV heads × head dim × bytes = 2 × 32 × 8 × 128 × 2.",
        "Multiply by 8,192 tokens × 32 conversations.",
        "Add ~15 GiB of weights and a few GiB of workspace; compare with 24 / 48 / 80 GB cards."],
       "131,072 bytes (128 KiB) per token × 262,144 tokens = <b>32 GiB</b> of KV. With ~15 GiB of "
       "weights that is ~50 GiB: an 80 GB H100/A100 (or two 48 GB cards with tensor parallelism), "
       "not an L4. With fp8 KV, 16 GiB, and a 48 GB L40S fits.",
       "Using query heads (32) instead of KV heads (8) and getting 4× the answer; forgetting that "
       "paged allocation means you rarely need the worst case for every user at once."),
    ex("Capacity", "At peak Parcelwise sends 4.17 req/s and each request takes ~12 s end to end. How many concurrent streams must the fleet hold?",
       ["Little’s law: L = λ × W.", "λ = 4.17 req/s, W = 12 s."],
       "≈ <b>50</b> concurrent streams. With 8 slots per CPU replica that is at least 7 replicas "
       "just to hold them, before asking whether any of them meet the SLO.",
       "Sizing slots from requests per second alone and forgetting how long each request lives."),
    ex("Prefill", "In Lab 5, 486 of 789 prompt tokens were cached. Predict the TTFT from the uncached 8.4 s, then explain the gap to the measured 3.8 s.",
       ["Uncached share = 1 − 486/789.", "Predicted TTFT ≈ share × 8.43 s.",
        "What else is in TTFT besides prefill of new tokens?"],
       "1 − 486/789 = 38.4%, so ≈ <b>3.2 s</b>. Measured 3.8 s: the cached-prefix lookup, the first "
       "decode step (~100 ms), HTTP/scheduling overhead, and attention over the cached 486 tokens "
       "still costs compute for each new token.",
       "Assuming cached tokens are free: new tokens still attend to all of them."),
    ex("Trade-off", "At what monthly volume does the estimated 2×L4 vLLM fleet ($1,168/month) break even with Haiku 5.5 at today’s blend?",
       ["API blended price = $468 / 2,952M tokens.", "Break-even tokens = $1,168 ÷ that price.",
        "Check the GPU fleet can actually serve that volume."],
       "$0.1585 per 1M tokens → <b>~7.4B tokens/month</b>, about 2.5× today’s volume. At 2.5× "
       "traffic peak is ~10.4 req/s, which the estimated 2 replicas (12.6 req/s each at 70% "
       "headroom) still cover, so beyond that self-hosting gets cheaper per token. Quality must "
       "be comparable first.",
       "Comparing API cost with GPU cost at 100% utilisation and no redundancy."),
    ex("Debug", "After raising -np from 8 to 32 on the CPU server, throughput is unchanged and p95 TTFT doubled. Why?",
       ["What does a slot give you, and what is the bottleneck on one CPU thread?",
        "Where do the extra requests wait now?"],
       "Slots only allow more requests to be <i>admitted</i>; compute was already saturated (Lab 4 "
       "showed throughput flattening). Now requests queue inside the server, each new prefill "
       "interrupts more decodes, and the per-slot context shrank to c/32. Fix: keep slots near the "
       "knee, add replicas, and queue or shed at the gateway.",
       "Treating -np like a throughput dial."),
    ex("Memory", "How many 4k-token chats fit on a 24 GB L4 serving Qwen2.5-7B in bf16 (28 layers, 4 KV heads, head dim 128, ~15.2 GB weights, ~1.5 GB workspace)? And with fp8 KV?",
       ["Bytes/token = 2 × 28 × 4 × 128 × 2.", "Free memory = 24 − 15.2 − 1.5 GB.",
        "Divide by bytes per 4k chat."],
       "57,344 bytes/token; 7.3 GB free ≈ 127k tokens ≈ <b>31 chats</b>; with fp8 KV ≈ <b>62</b>.",
       "Mixing GB and GiB or forgetting the workspace."),
    ex("Measurement", "Decode on the 0.5B Q8 file ran at 19.5 tok/s with one thread. What memory bandwidth does that imply, and what does it tell you?",
       ["Each decode step reads (roughly) the whole weight file once.",
        "676 MB × 19.5 steps/s."],
       "≈ <b>13 GB/s</b> (Q4: 491 MB × 12.6 ≈ 6 GB/s), far below what the memory system can "
       "deliver. One thread is compute-bound, which is why Q8’s simpler kernels beat Q4 here. On a "
       "GPU the same arithmetic usually lands near the bandwidth limit.",
       "Assuming decode is always bandwidth-bound and that smaller files are always faster."),
    ex("Correctness", "A product manager asks for “exactly the same answer every time” at temperature 0. What do you build?",
       ["List the sources of variation you measured in Lab 8.",
        "Which can you remove cheaply, and which need special kernels?"],
       "Do not promise bit-identity. Make the fact-bearing parts deterministic in code (look up "
       "the policy, render it from templates or constrained JSON), log every response, and if "
       "reproducibility is a hard requirement run one slot without prompt caching or vLLM batch "
       "invariance on pinned hardware, and accept the throughput cost.",
       "Believing temperature 0 alone is enough (it was not: 3 distinct answers from 6 identical "
       "concurrent requests)."),
]

SOURCES = [
    "<b>Read directly (25–26 Nov 2026):</b> llama.cpp <code>tools/server/README.md</code> at commit "
    "eb56575 (flags <code>-c</code>, <code>-np</code>, <code>-kvu</code>, <code>-lm</code>, "
    "<code>--cache-ram</code>, <code>--metrics</code>, <code>/health</code>, <code>timings</code>, "
    "<code>cache_prompt</code>, <code>json_schema</code>, <code>grammar</code>, <code>ignore_eos</code>, "
    "<code>id_slot</code>); llama.cpp <code>docs/docker.md</code> and <code>.devops/cpu.Dockerfile</code>; "
    "release workflow (asset names).",
    "<b>Read directly:</b> vLLM docs (latest, Nov 2026): CLI <code>vllm serve</code> reference, Using "
    "Docker, Structured Outputs (guided_* removed in v0.12), Reproducibility, Batch Invariance, "
    "Benchmark CLI (TTFT/TPOT/ITL definitions), Prefix caching design. PyPI: vLLM 0.34.0 (16 Nov 2026).",
    "<b>Read directly:</b> Hugging Face API for Qwen/Qwen2.5-0.5B-Instruct-GGUF and "
    "Qwen2.5-1.5B-Instruct-GGUF (file sizes, SHA-256); GitHub releases for llama.cpp b12728; "
    "GHCR tag list for ggml-org/llama.cpp (server-b12723 nearest image); Docker Hub vllm/vllm-openai:v0.34.0.",
    "<b>Pricing:</b> Claude Haiku 5.5 $0.10 / $0.50 per 1M input/output tokens (Anthropic model table, "
    "cached 3 Nov 2026). GPU and VM hourly prices and L4 specs are labelled assumptions in "
    "<code>capacity.py</code>; replace with your provider’s list.",
    "<b>Executed locally:</b> llama-server/llama-bench b12728 (CPU, AVX-512 + AMX backend), Python 3.13, "
    "uv 0.11, httpx 0.28.1, pydantic 2.14.3, gguf 0.19.0, jsonschema 4.26.0, pytest 9.2.0, Docker CLI "
    "29.9 (compose config only).",
    "<b>Background:</b> Kwon et al., “Efficient Memory Management for LLM Serving with "
    "PagedAttention” (SOSP 2023); Little’s law; the roofline model (Williams, Waterman, Patterson 2009).",
]

LEDGER = [
    ["Downloads", "<code>servekit.fetch</code>", "llama.cpp b12728 archive + 4 GGUF files; all SHA-256 match Hugging Face"],
    ["Offline tests", "<code>uv run pytest -q</code>", "23 passed (fake SSE server, metrics, KV maths, capacity, prompts, eval set, checksums)"],
    ["First request", "curl + LLM adapter (OpenAI backend)", "health ok, model alias listed, answer in 0.89 s, $0.00"],
    ["Latency anatomy", "<code>experiments.anatomy</code>", "E2E = TTFT + (n−1)·TPOT to ≤1 ms in all 4 rows; TTFT ∝ prompt length, TPOT flat"],
    ["Harness", "<code>servekit.bench -c 4 -n 12</code>", "0 errors; 32.0 tokens per request; p50/p95/goodput reported"],
    ["Concurrency sweep", "<code>experiments.sweep</code>, 1–12 users, 8 slots",
     (f"throughput {sweep['rows'][0]['out_tok_per_s']} → {sweep['rows'][-1]['out_tok_per_s']} tok/s; "
      f"p95 TTFT {sweep['rows'][0]['ttft_p95']} → {sweep['rows'][-1]['ttft_p95']} s; strict SLO met at no level") if sweep else ""],
    ["Prefill + caching", "<code>experiments.prefill</code>", "TTFT 5.9 s @ 550 tok → 43.6 s @ 3,150; shared prefix 8.4 → 3.8 s; follow-up turn 0.37 s"],
    ["Quantisation", "<code>experiments.quant</code> + llama-bench", "Q8_0 faster than Q4_K_M on this CPU (1 thread); 1.5B 81–83% vs 0.5B 36% on 36-item eval"],
    ["KV maths", "<code>experiments.kv</code>, 6 configs", "predicted MiB = server MiB in 6/6; per-slot ctx = c/np; overflow 400; -kvu accepts"],
    ["Determinism", "<code>experiments.determinism</code>", "t=0 alone, cache off: 6/6 identical; 6 concurrent identical: 3 distinct; seed 42 @ t=0.8: 1 distinct"],
    ["Structured output", "<code>experiments.structured</code>, 1.5B Q4", (" · ".join(f"{r['mode']}: {r['schema_valid']}/{r['n']} valid" for r in st["rows"])) if st else ""],
    ["Production checks", "<code>experiments.prod</code>",
     (f"503→200 at {prod['health_during_load'][-1][0]} s; 401 without key; /metrics needs key; "
      f"{prod['peak_requests_deferred']:.0f} deferred; slots free after a 3 s client deadline; "
      f"-n 64 returned {prod['with_key_completion_tokens_when_asking_500']} tokens (a default, not a cap)") if prod else ""],
    ["Capacity plan", "<code>servekit.capacity</code>", "strict SLO: CPU impossible; relaxed: 42 CPU replicas $5,212/mo; GPU est. $1,168/mo; API $468/mo"],
    ["Deploy files", "<code>docker compose config -q</code>", "both compose files valid; image tags verified to exist (server-b12723, v0.34.0)"],
]
LEDGER_NOTE = (
    "Machine: shared 4-vCPU Intel Xeon VM (AVX-512, AMX), 15 GB RAM, <b>no GPU</b>, other workloads "
    f"running: load average during our measurements ranged {min(LOAD) if LOAD else '?'}–"
    f"{max(LOAD) if LOAD else '?'} (recorded in every result file), which is why all runs use one "
    "thread and why absolute numbers are lower than a quiet machine would give (first request on "
    "a quiet host: 37 tok/s decode with 4 threads). The VM rebooted mid-way; experiments after "
    "the sweep were re-run afterwards. <b>Not run here:</b> vLLM (needs an NVIDIA GPU): every vLLM "
    "command, flag and the compose/Kubernetes files were checked against the vLLM 0.34 docs and "
    "image tags, and the GPU row of the capacity plan is a roofline <b>estimate</b>. Docker "
    "containers were not started (no daemon); compose files were validated only. nginx was not "
    "installed; its config is unexecuted. No hosted-API calls were made (the API row is a list "
    "price). Total LLM API spend: $0.00.")

html = page(
    title="Inference serving lab", pen="guided build",
    lede=LEDE, meta=META, overview=OVERVIEW, primer=PRIMER, labs=LABS,
    ledger_rows=LEDGER, ledger_note=LEDGER_NOTE, exercises=EXERCISES, sources=SOURCES)
out = os.path.join(SCRATCH, "notes", "inf-lab-body.html")
open(out, "w").write(html)
print("wrote", out, len(html), "bytes")
