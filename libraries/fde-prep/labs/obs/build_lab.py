"""Build the Observability lab page from the real, tested project files.

    python3 build_lab.py   ->  ../../notes/obs-lab-body.html
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
from labkit import B, F, code, ex, lab, page, table  # noqa: E402

R = HERE
OUT = os.path.join(HERE, "..", "..", "notes", "obs-lab-body.html")
LOAD = json.load(open(os.path.join(R, "runs/load-summary.json")))
SLO = json.load(open(os.path.join(R, "runs/slo-report.json")))
SAMP = json.load(open(os.path.join(R, "runs/sampling-report.json")))


def step(what, cmds, check):
    """Layered step: plain what/why, then the exact commands, then how to check."""
    return (f'<p><b>What and why.</b> {what}</p>{cmds}'
            f'<p><b>Check it worked.</b> {check}</p>')


def expert(body):
    return f'<details><summary>Expert notes</summary>{body}</details>'


def stuck(body):
    return f'<p class="muted"><b>If you’re stuck:</b> {body}</p>'


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


# ---------------------------------------------------------------- overview
overview = f'''
<div class="grid g2">
  <div class="box y" style="min-width:0"><h3>The project: shipwatch</h3>
  <p>Kestrel Freight (a fictional ocean-freight forwarder) runs a customer assistant that answers
  “where is my container?”. Each question goes through <b>retrieval</b> (find the right help-centre
  article), a <b>planning LLM call</b> (which tools to use), up to four <b>tool calls</b>
  ({code("track_shipment")}, {code("port_status")}, {code("open_ticket")}) and an <b>answering LLM call</b>.
  You will make every step visible: structured logs, a trace per question with the current
  OpenTelemetry GenAI attributes, token and money accounting, metrics, SLOs with burn-rate alerts,
  sampling, PII redaction, online quality checks and a dashboard, then export it all to a real
  local backend (Arize Phoenix) and read it back.</p>
  <p><b>Reference solution:</b> the zip shared with this notebook (41 offline tests passing; every
  number on this page came from running it). Build it yourself first; compare after each lab.</p></div>
  {table(["Capability", "Its job in shipwatch", "Lab"], [
      ["Pinned OTel SDK, adapter, fakes", "Reproducible setup; tests never call an LLM", "0"],
      ["JSON logs + trace ids + traceparent", "Jump from a log line to the trace; join the caller’s trace", "1"],
      ["Manual spans, gen_ai.* attributes", "Trace tree request → retrieve → llm → tool", "2"],
      ["Token and cost accounting", "Dollars per span, matching the provider bill", "3"],
      ["Exporters: file, console, OTLP → Phoenix", "Get telemetry out of the process and see it", "4"],
      ["Metrics + span maths", "p50/p95/p99, error rate, tokens, cost", "5"],
      ["SLOs, error budget, burn-rate alerts", "Page on what users feel, not on noise", "6"],
      ["Head vs tail sampling", "Keep every failure at 10% of the storage", "7"],
      ["PII redaction", "No phone numbers or e-mails leave the process", "8"],
      ["LLM judge sampling + feedback", "Quality signals tied to traces", "9"],
      ["Dashboard", "What on-call looks at first", "10"],
      ["Platform comparison", "Choosing Langfuse/Phoenix/LangSmith/Datadog/Honeycomb/Grafana", "11"],
  ])}
</div>
<div class="flow" aria-label="Lab path">
  <div class="st"><b>Set up</b>Lab 0</div><span class="ar">→</span>
  <div class="st"><b>See one request</b>logs, traces, cost (1–3)</div><span class="ar">→</span>
  <div class="st"><b>Ship it out</b>OTLP, metrics (4–5)</div><span class="ar">→</span>
  <div class="st"><b>Operate</b>SLOs, sampling, PII (6–8)</div><span class="ar">→</span>
  <div class="st k"><b>Judge and choose</b>quality, dashboards, platforms (9–11)</div>
</div>
<p class="sticky">Budget: total real LLM spend building and verifying this lab was <b>$0.0125</b>
(Claude Haiku 5.5 via the logged-in Claude CLI: 20 assistant calls, 8 judge calls, 1 probe).
Answers are cached on disk, so reruns are free. Time: about 6–8 hours.</p>'''

# ---------------------------------------------------------------- primer
primer = '''
<p class="sub">Read once, then refer back. Every term below is used in the labs.</p>
<div class="grid g2">
 <div class="box y" style="min-width:0"><h3>Observability, in one sentence</h3><p>Being able to answer a
 <i>new</i> question about your running system (“why was Tuesday 14:10 slow for Felixstowe
 customers?”) from the data it already emits, without shipping new code. Like a ship’s black
 box plus its instrument panel.</p></div>
 <div class="box" style="min-width:0"><h3>Logs, metrics, traces: the three signals</h3><p>A <b>log</b> is one
 line of text about one moment (“tool failed”). A <b>metric</b> is a number aggregated over time
 (“1.2% of requests failed this hour”): cheap, but it can’t tell you <i>which</i> request. A
 <b>trace</b> is the story of one request: a tree of timed steps. Analogy: the log is a diary
 entry, the metric is the monthly bank statement, the trace is the itemised receipt.</p></div>
 <div class="box" style="min-width:0"><h3>Span, trace id, parent</h3><p>A <b>span</b> is one timed step
 (start, end, name, attributes, status). Spans share a 32-hex-digit <b>trace id</b>; each has a
 <b>parent</b> except the root. Our question makes 5–7 spans, for example a 9.5 s root with a 4.0 s and
 a 5.5 s LLM call inside it.</p></div>
 <div class="box" style="min-width:0"><h3>OpenTelemetry (OTel)</h3><p>The vendor-neutral standard and SDKs
 for producing telemetry. You write against the OTel <b>API</b>; the <b>SDK</b> batches it; an
 <b>exporter</b> sends it via <b>OTLP</b> (the OTel wire protocol) to any backend. Change backend =
 change one URL.</p></div>
 <div class="box" style="min-width:0"><h3>Semantic conventions (semconv)</h3><p>Agreed attribute names, so
 every tool understands your data: {gen_ai.operation.name = "chat"} means the same in Datadog
 and Phoenix. The GenAI ones moved in 2026 to their own repo and are all still
 <b>Development</b> status: names can change, so we keep them in one file.</p></div>
 <div class="box" style="min-width:0"><h3>Tokens and cost</h3><p>LLMs bill per <b>token</b> (≈ ¾ of a word).
 Haiku 5.5 costs $0.10 per million input and $0.50 per million output tokens; writing to the
 1-hour prompt cache costs 2× input, reading from it 0.1×. One of our questions: ~3,500 input and
 ~300 output tokens ≈ $0.00085.</p></div>
 <div class="box" style="min-width:0"><h3>Percentiles</h3><p><b>p95 = 5.8 s</b> means 95% of requests took
 5.8 s or less. Averages hide the slow tail that angry customers live in; p99 is the 1-in-100
 experience.</p></div>
 <div class="box" style="min-width:0"><h3>SLO, error budget, burn rate</h3><p>An <b>SLO</b> (service level
 objective) is a promise like “99.5% of requests succeed over 30 days”. The 0.5% you may fail is
 the <b>error budget</b>. <b>Burn rate</b> is how fast you spend it: burn 1 uses exactly the whole
 budget in 30 days, burn 10 uses it in 3 days.</p></div>
 <div class="box" style="min-width:0"><h3>Sampling</h3><p>Keeping only some traces to save money.
 <b>Head</b> sampling decides at the start (a coin flip), <b>tail</b> sampling decides at the end
 (after seeing whether the request failed). Like a teacher marking 10 random essays versus
 marking every essay that scored under 40%.</p></div>
 <div class="box y" style="min-width:0"><h3>Bugs we hit while building this</h3><p>The official
 Python semconv package still ships pre-move GenAI names; Anthropic’s {input_tokens} excludes cache
 tokens (semconv says add them); logs written after a span ended lost their span id;
 un-configured logging spewed 600 warnings to stderr; equal simulated timestamps broke span
 ordering; summing tokens over all spans double-counted; a 72-hour alert window “fired” after
 25 minutes of data; burn-rate alerts flapped on low traffic; Phoenix answered 200 with empty data
 to an annotation write that had succeeded; Docker had no daemon and GitHub release downloads were
 blocked, so Jaeger and the Collector binary could not run. Each is a lesson in its lab.</p></div>
</div>'''.replace("{gen_ai.operation.name = \"chat\"}", code('gen_ai.operation.name = "chat"')).replace(
    "{input_tokens}", code("input_tokens"))

# ---------------------------------------------------------------- labs
L = []

L.append(lab("l0", "0", "Set up: pinned SDK, adapter, fakes",
  "Goal: a reproducible project where the whole test suite runs offline in about a second. ~40 minutes.",
  step("Observability libraries change fast (the GenAI conventions had breaking renames this year), so "
       "we <b>pin</b> exact versions: the same code gives the same telemetry next month. "
       f"<b>uv</b> is a fast Python package manager; {code('uv.lock')} records every transitive version. "
       "The LLM is reached only through the shared adapter " + code("get_llm()") + ", copied into the "
       "package; we added one field, " + code("usage.last") + ", so spans can record the model’s token "
       "counts. Tests use a <b>fake LLM</b> (a stand-in that returns canned, deterministic answers) "
       "and a <b>simulated clock</b>, so they are free, fast and exact.",
       B("""mkdir obs && cd obs && git init
uv init --lib --name shipwatch --python 3.13
uv add "opentelemetry-api==1.45.2" "opentelemetry-sdk==1.45.2" \\
       "opentelemetry-exporter-otlp-proto-http==1.45.2" \\
       "opentelemetry-semantic-conventions==0.66b2" "requests==2.34.2"
uv add --dev "pytest==9.2.0"
cp ../shared/llm_adapter.py src/shipwatch/llm_adapter.py
uv run pytest -q""") + F(R, "pyproject.toml") + F(R, "src/shipwatch/clock.py"),
       f"{code('uv run pytest -q')} prints <code>41 passed in 1.29s</code> (our run). "
       f"{code('uv pip list')} shows opentelemetry-api/sdk 1.45.2 and semantic-conventions 0.66b2.")
  + expert(ul("Pin the SDK <i>and</i> the conventions you target. SDK 1.45 accepts structured "
              "(AnyValue) attributes such as a list of message dicts; older SDKs silently rejected "
              "non-primitive values, which is why many blog posts JSON-encode messages. The current "
              "GenAI spec <i>requires</i> structured values and removed the JSON-string fallback.",
              "Keep heavy backends (Phoenix pulls in hundreds of packages) in their own venv: your app "
              "image should only carry the API, SDK and an exporter.",
              "<b>Interview Q:</b> why not just use the vendor’s SDK? <b>A:</b> OTel instrumentation is "
              "portable: you can send the same spans to two backends during a migration, or to a "
              "Collector that fans out, without touching application code."))
  + stuck("if " + code("uv add") + " fails on TLS behind a corporate proxy, point " + code("SSL_CERT_FILE") +
          " at your proxy’s CA bundle; never disable verification."),
  "<p>Real output from the reference run:</p>" + B("41 passed in 1.29s\nopentelemetry-api 1.45.2\n"
      "opentelemetry-sdk 1.45.2\nopentelemetry-exporter-otlp-proto-http 1.45.2\n"
      "opentelemetry-semantic-conventions 0.66b2") +
  "<p>One real probe call through the adapter cost <b>$0.000283</b> and reported "
  "2 input, 4 output and 1,404 cache-write tokens: the numbers Lab 3 reconciles.</p>",
  "Pins plus a lock file make the build deterministic. Fakes and an injectable clock remove the two "
  "sources of flakiness in telemetry tests: the network and wall-clock time. Because "
  + code("setup_telemetry()") + " never touches the global provider, every test builds an isolated "
  "pipeline with its own in-memory exporter.",
  ul("<b>pip-tools / Poetry</b>: also lock; uv is simply faster.",
     "<b>Auto-instrumentation</b> (" + code("opentelemetry-instrument") + ", OpenLIT, OpenLLMetry, "
     "OpenInference instrumentors): zero code, but you get whatever spans the library authors chose. "
     "Manual spans (this lab) give you agent-level structure; most teams combine both."),
  ul("Python must be 3.10+ for OTel 1.45; we used 3.13.",
     "If tests hit the network, a test constructed " + code("CachedLLM()") + " instead of the "
     + code("Rig") + " fixture’s FakeLLM."),
  "Add " + code("ruff") + " and a pre-commit hook; make CI fail if " + code("uv.lock") + " is stale "
  "(" + code("uv lock --check") + ")."))

L.append(lab("l1", "1", "Logs vs metrics vs traces, with correlation ids",
  "Goal: every log line is JSON and carries the trace id and span id of the step that wrote it, and a "
  "caller’s trace continues into ours. ~45 minutes.",
  step("A <b>structured log</b> is a log line that is a JSON object rather than free text, so you can "
       "filter on fields (" + code('level="warning" AND tool="track_shipment"') + "). A <b>correlation "
       "id</b> is an id shared by everything that belongs to one request; OTel’s trace id is the best "
       "one because the same id also finds the trace. We add it in a logging <b>formatter</b> (the "
       "piece that turns a log record into text) by reading the current span.",
       F(R, "src/shipwatch/logging_setup.py") + F(R, "tests/test_logs.py"),
       "the test asserts the three log lines share the answer’s trace id and that the "
       "<code>tool failed</code> line’s span id is the failing tool span’s, not the root’s.")
  + step("Requests rarely start in your service: the web app started the trace. The W3C "
         "<b>traceparent</b> header (" + code("00-<trace id>-<parent span id>-<flags>") + ") carries it. "
         "We <b>extract</b> it and make it the current context, so our root span becomes a child of the "
         "caller’s span.",
         F(R, "src/shipwatch/http_entry.py") + B("""uv run python -m shipwatch.http_entry &
curl -s -i -X POST localhost:8088/ask \\
  -H 'traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01' \\
  -d '{"question":"Where is my shipment KF20418833?"}'"""),
         "the response carries " + code("x-trace-id: 4bf92f3577b34da6a3ce929d0e0e4736") +
         ", the same id you sent, and the console exporter shows all 5 spans under it.")
  + expert(ul("Logs are emitted at the moment the code runs; if you log <i>after</i> the "
              + code("with span") + " block, the formatter sees the parent. We hit exactly this: the "
              "first version logged “tool failed” in the " + code("except") + " outside the tool span, "
              "so the log pointed at the root. Fix: log inside the span, then re-raise.",
              "In production, ship logs through OTel too (" + code("LoggingHandler") + " + OTLP log "
              "exporter): the SDK then attaches trace context natively and the backend links log ↔ "
              "trace in one click. The Python logs SDK is still under " + code("opentelemetry.sdk._logs")
              + " (underscore = not yet stable).",
              "Never trust inbound context blindly at a public edge: a client can force sampling "
              "(flags=01) on every request. Many teams start a new trace at the edge and attach the "
              "caller’s as a <b>span link</b>.",
              "<b>Interview Q:</b> metrics say errors are up 5×; how do you find the cause in under "
              "five minutes? <b>A:</b> filter error logs or error spans for the window, group by "
              + code("error.type") + " and tool, open one exemplar trace, read the failing span."))
  + stuck("no " + code("trace_id") + " in your log lines means no span was current when you logged: "
          "you are outside every " + code("with") + " block (or using a thread that didn’t copy context)."),
  "<p>Real lines from " + code("runs/demo-logs.jsonl") + " (live demo run):</p>" + B(
      '{"ts": "2026-11-25T19:16:18.843+00:00", "level": "info", "logger": "shipwatch.agent",\n'
      ' "msg": "request received", "trace_id": "8044d286bb2ce3ba083e8dc118df6310",\n'
      ' "span_id": "c4c3a02d52dcfb74", "conversation_id": "conv_demo_00", "question_chars": 32}\n'
      '{"ts": "2026-11-25T19:16:25.821+00:00", "level": "info", "msg": "request completed",\n'
      ' "trace_id": "8044d286bb2ce3ba083e8dc118df6310", "duration_s": 6.977,\n'
      ' "input_tokens": 3471, "output_tokens": 250, "cost_usd": 0.0008188}') +
  "<p>Bug we hit: the load generator printed ~600 bare “tool failed” lines to stderr. "
  "Un-configured Python logging falls back to a last-resort handler for warnings; the fix was to "
  "configure the JSON handler (to a file) before the run.</p>",
  "The formatter reads " + code("trace.get_current_span()") + " at format time, which is the span "
  "made current by " + code("use_span") + ". Propagation works because the OTel context is a "
  "context-local variable: " + code("context.attach(PROP.extract(headers))") + " makes the remote span "
  "the parent of whatever starts next.",
  ul("<b>structlog / python-json-logger</b>: nicer APIs for the same idea.",
     "<b>OTel log bridge</b>: export logs over OTLP with trace context; preferred when your backend "
     "accepts OTLP logs (Grafana Loki, Datadog, Honeycomb, Elastic).",
     "<b>B3 headers</b> (Zipkin) instead of W3C: only for legacy meshes."),
  ul("JSON decode errors in tests: something else printed to the same stream; give the handler its own.",
     "Malformed traceparent is ignored by design (test " + code("test_malformed_header_is_ignored") + ")."),
  "Add " + code("baggage") + " with " + code("customer.tier") + " and show it in logs; then explain "
  "why baggage must never hold secrets (it is forwarded to every downstream service)."))

L.append(lab("l2", "2", "Manual spans for an agent run (current GenAI conventions)",
  "Goal: one trace per question shaped request → retrieve → llm → tool → llm, with the attributes the "
  "GenAI semantic conventions define. ~1.5 hours.",
  step("An <b>agent</b> here is code where an LLM decides which tools to call. We wrap each step in a "
       "span using names the spec gives: " + code("invoke_agent {agent}") + " (kind INTERNAL), "
       + code("retrieval") + " (INTERNAL), " + code("chat {model}") + " (kind CLIENT: a call to another "
       "process) and " + code("execute_tool {tool}") + " (INTERNAL). <b>Span kind</b> tells backends "
       "whether a span waits on a remote system. Required attributes: " + code("gen_ai.operation.name")
       + " everywhere and " + code("gen_ai.provider.name") + " on inference. All names live in one "
       "module because they are still Development status.",
       F(R, "src/shipwatch/semconv.py") + F(R, "src/shipwatch/telemetry.py") +
       F(R, "src/shipwatch/agent.py"),
       "run the span tests and the live demo (below); the tree must match exactly.")
  + step("Tests assert attributes through an <b>in-memory exporter</b>: an exporter that keeps finished "
         "spans in a Python list instead of sending them anywhere.",
         F(R, "tests/conftest.py") + F(R, "tests/test_spans.py") +
         B("uv run pytest -q tests/test_spans.py\nuv run python scripts/demo.py   # real Haiku via get_llm()"),
         "8 span tests pass; the demo prints a tree like the one in Verify.")
  + expert(ul("<b>Spec changes in 2026 you must know</b> (from the semantic-conventions-genai v0.1.0 "
              "changelog): " + code("gen_ai.system") + " → " + code("gen_ai.provider.name") + "; "
              + code("gen_ai.usage.cache_creation.input_tokens") + " → " + code("cache_write") + "; the "
              + code("gen_ai.client.token.usage") + " histogram was replaced by "
              + code("gen_ai.client.inference.usage.*") + " counters and "
              + code("…operation.input_tokens/output_tokens") + " histograms; inference moved off "
              + code("gen_ai.client.operation.duration") + " onto " + code("gen_ai.client.inference.duration")
              + "; retrieval spans use " + code("gen_ai.retrieval.top_k") + "; " + code("invoke_workflow")
              + " folded into the internal invoke_agent span.",
              "The Python package " + code("opentelemetry-semantic-conventions 0.66b2") + " still exports "
              + code("GEN_AI_USAGE_CACHE_CREATION_INPUT_TOKENS") + " and " + code("GEN_AI_CLIENT_TOKEN_USAGE")
              + " and has no retrieval top-k constant: importing constants would have silently emitted "
              "stale names.",
              "Instrumentation libraries still gate the new names behind "
              + code("OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental") + " (Datadog’s docs tell "
              "you to set it); manual code like ours just emits the current names.",
              "Set sampling-relevant attributes (" + code("gen_ai.operation.name") + ", "
              + code("gen_ai.agent.name") + ") <i>at span start</i>: samplers only see start-time attributes.",
              "A tool failure is recorded on the tool span (status ERROR, " + code("error.type") +
              "=tracking_id_not_found) while the request succeeds: the agent told the customer. Decide "
              "deliberately which failures count against the SLO.",
              "<b>Interview Q:</b> CLIENT or INTERNAL for the LLM call? <b>A:</b> CLIENT when the model "
              "runs in another process (an API); INTERNAL is allowed for an in-process model."))
  + stuck("spans missing from the exporter usually means a span never ended (an early "
          + code("return") + " before " + code("end()") + "); the helper ends spans in " + code("finally") + "."),
  "<p>Live run with Claude Haiku 5.5 (question “Why is KF20419077 stuck?”, and a bad tracking number):</p>"
  + B("""invoke_agent shipment_assistant        9519.4 ms  in=3548 out=419 $0.000919
  retrieval                                 0.1 ms
  chat haiku                             3979.4 ms  in=1709 out=141 $0.000412
  execute_tool track_shipment               0.1 ms
  chat haiku                             5539.3 ms  in=1839 out=278 $0.000507

invoke_agent shipment_assistant        7567.4 ms  in=3338 out=195 $0.000765
  retrieval                                 0.1 ms
  chat haiku                             3365.2 ms  in=1696 out=46 $0.000362
  execute_tool track_shipment               1.7 ms  ERROR tracking_id_not_found
  chat haiku                             4199.8 ms  in=1642 out=149 $0.000403""")
  + "<p>Note " + code("chat haiku") + ": the request model is the alias we sent; the span’s "
  + code("gen_ai.response.model") + " is " + code("claude-haiku-5-5") + ". Two bugs we hit in the tests: "
  "the root and its first child started in the same simulated nanosecond, so sorting by start time put "
  "the child first (fix: break ties by depth); and an identity check failed because each "
  + code("by_name()") + " call builds new dicts (compare span ids).</p>",
  "The span helper starts spans on our clock, makes them current with " + code("use_span") + " (so "
  "children nest and logs correlate), records the exception and sets ERROR status on failure, adds a "
  "low-cardinality " + code("error.type") + ", and always ends the span. Because nothing is global, "
  "each test sees only its own spans.",
  ul("<b>Decorators</b> (" + code("@tracer.start_as_current_span") + "): tidy, but you can’t set "
     "attributes from the result easily.",
     "<b>OpenInference</b> conventions (Arize): " + code("openinference.span.kind") + ", "
     + code("llm.token_count.*") + "; Phoenix speaks both and maps gen_ai → OpenInference (Lab 4).",
     "<b>Framework instrumentation</b> (LangGraph, OpenAI Agents SDK, Google ADK) emits these spans "
     "for you; check which semconv version it targets."),
  ul("Wrong parent: you started a span with " + code("start_span") + " but never made it current.",
     "Attribute silently missing: value was None (the SDK drops invalid values with a warning)."),
  "Add the " + code("plan") + " operation span (new in v0.1.0) around the planning call and the "
  + code("gen_ai.invoke_agent.tool_calls") + " histogram."))

L.append(lab("l3", "3", "Cost and token accounting per span",
  "Goal: every inference span carries tokens and dollars, and the sum matches what the provider "
  "billed to the cent. ~45 minutes.",
  step("Cost is tokens × price, but the price depends on the <b>kind</b> of token: normal input, "
       "output, written to the prompt cache, read from it. Anthropic reports these separately and its "
       + code("input_tokens") + " <i>excludes</i> cached tokens, while the GenAI spec says "
       + code("gen_ai.usage.input_tokens") + " = input + cache_read + cache_write. So we record the spec "
       "total on the span, but compute money from the breakdown. There is no semconv for money, so cost "
       "goes in our own namespace, " + code("shipwatch.cost.usd") + ".",
       F(R, "src/shipwatch/pricing.py") + F(R, "tests/test_cost.py"),
       "the first test reproduces a real CLI bill ($0.000283) from its usage numbers.")
  + expert(ul("Our own token accounting exposed a real cost problem: in the live run "
              "<b>34,902 of 34,942 input tokens were 1-hour cache writes</b> and 0 were cache reads. "
              "The CLI backend writes the cache on every call and never reuses it, so each call pays 2× "
              "input price. Through the API with a stable prefix you would pay 0.1× on reads instead "
              "(exercise 2 works the numbers: $850 vs $187 per million questions).",
              "Record cost at the span where it happens, then aggregate. The root span also carries run "
              "totals (the spec recommends usage on invoke_agent), which is why naive sums double-count "
              "(Lab 5).",
              "Keep the price table versioned and dated; reprice history from stored token counts when "
              "prices change, rather than trusting a stored dollar value.",
              "Cache hits from our own disk cache are tagged " + code("shipwatch.llm_cache.hit") +
              " and cost $0; they also have ~0 ms latency, so exclude them from latency SLOs.",
              "<b>Interview Q:</b> finance says the LLM bill is 2× your dashboard. First three checks? "
              "<b>A:</b> cache-write pricing ignored; a second caller (judge, batch job) not instrumented; "
              "or retries billed but only the last attempt recorded."))
  + stuck("if your computed cost is about half the bill, you priced cache writes as normal input."),
  "<p>Reconciliation from the live demo (10 questions, 20 calls):</p>" + B(
      "sum of shipwatch.cost.usd on inference spans  = $0.008505\n"
      "sum of total_cost_usd reported by the CLI      = $0.008505\n"
      "tokens: 34,942 input (40 plain + 34,902 cache-write), 3,042 output\n"
      "naive price (all input at $0.10/M) for the probe = $0.0001426 vs real $0.000283") +
  "<p>The two-step answer path makes ~$0.00085 per question; the planning call alone is ~45% of it.</p>",
  "Prices per token kind are linear, so per-span costs add up exactly to the bill when every billed "
  "call is a span and every token kind is priced. The test pins this with a real bill, which catches "
  "a wrong multiplier immediately.",
  ul("<b>Langfuse</b>: infers cost from model + usage with built-in price tables (and subtracts cache "
     "reads/writes from input when it ingests gen_ai.usage.*, read directly in its docs).",
     "<b>Helicone / LiteLLM proxy</b>: cost tracking at a gateway, no code change; loses agent "
     "structure.",
     "<b>Provider usage APIs</b>: the source of truth for invoices; reconcile daily."),
  ul("Different model id strings (alias vs dated id) missing from the price table: map aliases.",
     "Float noise: round only for display, never before summing."),
  "Add a per-conversation budget: stop the agent and return a polite message when a conversation "
  "passes $0.01, with a span event recording why."))

L.append(lab("l4", "4", "Exporting: console, file, OTLP to a real local backend",
  "Goal: get spans out of the process three ways and read them back from a real backend. ~1 hour.",
  step("An <b>exporter</b> is the plug at the end of the pipeline. A <b>span processor</b> decides "
       "when to call it: " + code("SimpleSpanProcessor") + " exports each span immediately (tests), "
       + code("BatchSpanProcessor") + " queues and sends in batches on a background thread "
       "(production; call " + code("shutdown()") + " or you lose the last batch). We use a JSONL "
       "file exporter (one JSON object per line: greppable, diffable), the console exporter, and "
       "OTLP over HTTP.",
       B("""# backend: Arize Phoenix in its own venv (Docker had no daemon here; GitHub
# release downloads for Jaeger / otelcol were blocked by the network policy)
uv venv ../phoenix-env/.venv
uv pip install --python ../phoenix-env/.venv/bin/python arize-phoenix==22.0.1
PHOENIX_WORKING_DIR=../phoenix-env/work ../phoenix-env/.venv/bin/phoenix serve &

OTLP=http://127.0.0.1:6006/v1/traces uv run python scripts/demo.py
uv run python scripts/phoenix_check.py""") + F(R, "scripts/demo.py") + F(R, "scripts/phoenix_check.py"),
       "Phoenix logs " + code('POST /v1/traces HTTP/1.1" 200') + " and " + code("phoenix_check.py") +
       " finds 50 spans in 10 traces.")
  + expert(ul("<b>What actually ran here:</b> Phoenix 22.0.1 (pip). <b>What did not:</b> "
              + code("docker run jaegertracing/jaeger") + " (no Docker daemon in this sandbox) and the "
              "Jaeger v2 / otelcol-contrib binaries (GitHub release downloads returned 403 from the "
              "egress proxy). On your laptop, Jaeger all-in-one on :16686 with OTLP on :4317/:4318 is a "
              "one-liner and works with the same exporter.",
              "Phoenix converts gen_ai.* into its OpenInference model on ingest: span kinds became "
              "AGENT / LLM / TOOL / RETRIEVER and it derived " + code("llm.token_count.prompt") + ", "
              + code("llm.token_count.prompt_details.cache_write") + " and " + code("session.id") + " "
              "(from " + code("gen_ai.conversation.id") + ").",
              "Structured content (AnyValue maps) survives OTLP, but Phoenix flattened it into dotted "
              "keys (" + code("gen_ai.input.messages.0.parts.0.content") + "): queries must use the "
              "flattened names.",
              "Production topology: app → <b>OTel Collector</b> (batching, retries, redaction, tail "
              "sampling, fan-out) → backends. The Collector decouples your release cycle from your "
              "vendor and absorbs backend outages; size its queue for your burst rate.",
              "<b>Interview Q:</b> the backend is down for 10 minutes; what happens to your app? "
              "<b>A:</b> BatchSpanProcessor drops spans when its queue (2,048 by default) fills; the app "
              "keeps working. Never export synchronously on the request path."))
  + stuck("connection refused on :6006 means Phoenix isn’t up yet (it takes ~5 s); "
          + code("curl localhost:6006/healthz") + " must say OK first."),
  "<p>Real output of " + code("phoenix_check.py") + ":</p>" + B("""phoenix version: 22.0.1
spans: 50  traces: 10
  chat           -> span_kind LLM        x20
  execute_tool   -> span_kind TOOL       x10
  invoke_agent   -> span_kind AGENT      x10
  retrieval      -> span_kind RETRIEVER  x10
attributes Phoenix derived from gen_ai.* on one LLM span:
 "llm.provider": "anthropic", "llm.model_name": "haiku",
 "llm.token_count.prompt": 1763,
 "llm.token_count.prompt_details.cache_write": 1761,
 "llm.token_count.completion": 354, "session.id": "conv_demo_09\"""") +
  "<p>With content capture on, the exported retrieval query read "
  + code("Hi, I'm Tom, my number is [PHONE] - any news on KF20419077?") + ": the redaction from Lab 8 "
  "ran before export.</p>",
  "OTLP is the same protobuf schema everywhere, so the exporter doesn’t know or care which backend "
  "receives it. Phoenix understands both conventions because it maps known gen_ai keys at ingest.",
  ul("<b>Jaeger v2</b>: free, OTLP-native trace UI; no LLM-specific views.",
     "<b>Grafana Tempo</b> + Grafana: cheap object-storage traces, TraceQL.",
     "<b>Langfuse / LangSmith / Datadog / Honeycomb</b>: hosted OTLP endpoints; see Lab 11.",
     "<b>OTel Collector</b> in front of any of them: the industry default topology."),
  ul("404 from Phoenix: you posted to " + code("/v1/traces") + " on the wrong port (gRPC is 4317).",
     "Spans in the file but not in the backend: you exited without " + code("tel.shutdown()") + "."),
  "Run a Collector (binary or container on your own machine) with a " + code("transform") +
  " processor that hashes " + code("gen_ai.conversation.id") + ", and point the app at it."))

hist = LOAD["agent_duration_histogram"]
L.append(lab("l5", "5", "Metrics: latency percentiles, error rate, tokens, cost",
  "Goal: emit the spec’s metrics, and compute the same numbers from spans in a test, then over a "
  "three-day load run. ~1 hour.",
  step("A <b>histogram</b> metric counts values into <b>buckets</b> (≤0.5 s, ≤1 s, ≤2.5 s …) so a "
       "backend can estimate percentiles cheaply; a <b>counter</b> only goes up (tokens, dollars). "
       "Metrics are not sampled, so they stay accurate when traces are (Lab 7). We emit "
       + code("gen_ai.client.inference.duration") + ", " + code("gen_ai.execute_tool.duration") + ", "
       + code("gen_ai.invoke_agent.duration") + " with the spec’s bucket boundaries, the two "
       + code("gen_ai.client.inference.usage.*") + " counters, the per-call token histograms and a cost "
       "counter. Then " + code("spanstats.py") + " recomputes percentiles, error rate, tokens and cost "
       "from spans.",
       F(R, "src/shipwatch/spanstats.py") + F(R, "tests/test_metrics.py") + F(R, "scripts/loadgen.py") +
       B("uv run pytest -q tests/test_metrics.py\nuv run python scripts/loadgen.py"),
       "the counters equal the span sums in the test; the load run prints the summary below.")
  + expert(ul(f"Histogram percentiles are estimates. On the load run the exact p95 from spans was "
              f"<b>{LOAD['latency_s']['p95']} s</b> but the bucketed estimate was "
              f"<b>{hist['p95']:.2f} s</b>, because the 5–10 s bucket is wide and linear "
              "interpolation assumes values are spread evenly inside it. Choose bucket edges at your "
              "SLO thresholds, or use exponential (native) histograms.",
              "Never put unbounded values (conversation id, question text) on metric attributes: one "
              "time series per value. 17,174 conversations × ~15 series per histogram = 257,610 series.",
              "The spec warns against summing " + code("gen_ai.usage.*") + " over all spans; agent spans "
              "repeat their children’s totals. Our test proves it: the naive sum is exactly 2×.",
              "The spec says to record the token histograms on failed calls too, with value 0 and "
              + code("error.type") + ", so failure rates are visible per model.",
              "<b>Interview Q:</b> why compute p99 from spans in a test if the backend does it? "
              "<b>A:</b> to pin the definitions (which spans count as a request, how errors are "
              "classified) so a dashboard change can’t silently redefine the KPI."))
  + stuck("if " + code("get_metrics_data()") + " returns None, nothing was recorded yet, or you built a "
          "MeterProvider without the reader."),
  "<p>Load run: 72 simulated hours through the real agent with FakeLLM and SimClock (" +
  f"{LOAD['wall_seconds']} s wall time, seeded):</p>" + B(
      f"requests {LOAD['requests']}  spans {LOAD['spans']}  errors {LOAD['errors']} "
      f"({LOAD['error_rate']:.2%})  error types {LOAD['error_types']}\n"
      f"request latency  p50 {LOAD['latency_s']['p50']} s  p95 {LOAD['latency_s']['p95']} s  "
      f"p99 {LOAD['latency_s']['p99']} s\n"
      f"LLM call latency p50 {LOAD['llm_latency_s']['p50']} s  p95 {LOAD['llm_latency_s']['p95']} s  "
      f"p99 {LOAD['llm_latency_s']['p99']} s\n"
      f"tokens in {LOAD['tokens_in']:,}  out {LOAD['tokens_out']:,}  naive all-span input sum "
      f"{LOAD['tokens_in_naive_sum_all_spans']:,} (2x)\n"
      f"simulated cost ${LOAD['cost_usd']:.2f} = ${LOAD['cost_per_request_usd']:.6f}/request\n"
      f"tools: track_shipment {LOAD['tools']['track_shipment']}\n"
      f"histogram estimate from the OTel metric: p50 {hist['p50']:.2f} s  p95 {hist['p95']:.2f} s  "
      f"p99 {hist['p99']:.2f} s"),
  "Every number is derived from the same spans, so the test can check metric counters against "
  "span sums exactly. The simulated clock makes durations realistic and reproducible while 72 hours "
  "run in 16 seconds.",
  ul("<b>Prometheus + Grafana</b>: the default metrics stack; OTLP ingest is built in.",
     "<b>Span-derived metrics</b> (Tempo metrics-generator, Datadog, Honeycomb): metrics computed "
     "from spans at ingest; careful, they are wrong after sampling unless computed before it.",
     "<b>Exponential histograms</b>: better percentile accuracy without hand-picked buckets."),
  ul("Percentiles over percentiles: never average hourly p95s; recompute from buckets.",
     "Cache hits at 0 ms pull p50 down; filter them out."),
  "Add " + code("gen_ai.invoke_agent.tool_calls") + " and alert when the average tool calls per "
  "request doubles (a looping agent)."))

av = SLO["availability: request did not fail"]
lt = SLO["latency: request finished within 6 s"]
ep_rows = [[e["rule"], e["fired"], e["resolved"], f'{e["long_burn"]} / {e["short_burn"]}']
           for e in av["episodes"]]
probe = SLO["probes"]
L.append(lab("l6", "6", "SLOs and multi-window burn-rate alerts",
  "Goal: define SLOs users would recognise, then alerts that page fast on real outages and stay "
  "quiet otherwise, with worked numbers from the load run. ~1.5 hours.",
  step("An <b>SLI</b> (indicator) is the measurement: “share of requests that didn’t fail”. The "
       "<b>SLO</b> is the target: 99.5% over 30 days. Alerting on “error rate > 1%” pages on every "
       "blip; alerting on <b>burn rate</b> pages only when the budget is being spent fast. The SRE "
       "Workbook (read directly) recommends two long/short window pairs to page (1 h/5 min at burn "
       "14.4, 6 h/30 min at 6) and two to ticket (24 h/2 h at 3, 3 d/6 h at 1). The long window proves "
       "it matters; the short window proves it is still happening, so the alert stops soon after the "
       "fix. Our load run plants three incidents: A provider slow (day 1 18:00–21:00, latency ×2.5), "
       "B slow burn (day 2 06:00–12:00, 2.5% of LLM calls fail), C outage (day 3 14:00–14:40, 30% "
       "fail, latency ×3).",
       F(R, "src/shipwatch/slo.py") + F(R, "scripts/slo_report.py") +
       B("uv run python scripts/slo_report.py"),
       "outage C pages at 14:10 (ten minutes in); the slow burn B pages via the 6 h rule.")
  + expert(ul("<b>Detection time maths:</b> a sustained burn b crosses threshold T on a window W after "
              "≈ T/b × W. Slow burn B ran at ≈ 10× (2.5% per call, two calls, ≈ 5% of requests): the 6 h "
              "rule needs 6/10 × 6 h = 3.6 h; it fired at 09:00, 3 h in (pre-incident traffic was not "
              "zero-burn). The 1 h rule at 14.4 should never fire at 10×, yet it did twice, from noise.",
              "<b>Low traffic makes short windows noisy:</b> at ~20 requests per 5 minutes, one failure "
              "is a 5% error rate, burn 10. Mitigations: require a minimum count, lengthen the short "
              "window, add synthetic probes, or alert on bad-event counts.",
              "Two bugs in our first evaluator: the 3-day ticket rule fired 25 minutes into the data "
              "(a 72 h window holding 25 minutes of traffic is noise), fixed by only evaluating a rule "
              "once data covers its long window; and alerts flapped on/off every few minutes, fixed "
              "with a 15-minute keep-firing period (Prometheus " + code("keep_firing_for") + ").",
              "A latency SLO threshold must be a histogram bucket edge to be computable from metrics: "
              "6 s is not one (5 and 10 are), see Lab 10.",
              "<b>Interview Q:</b> why 14.4? <b>A:</b> it is the burn that spends 2% of a 30-day budget "
              "in one hour: 0.02 × 720 h / 1 h = 14.4."))
  + stuck("if nothing ever fires, check you divide by the budget (1 − 0.995 = 0.005), not by the "
          "objective."),
  "<p>Availability SLO 99.5%: " + f"{av['bad']} failed of {SLO['requests']} → "
  f"{av['budget_used_in_72h']} of a 30-day budget (scaled to {SLO['requests_per_30d_est']:,} requests "
  f"/30 days, budget {av['budget_allowed_30d']} failures) used in 3 days.</p>" +
  table(["Rule", "Fired", "Resolved", "Burn long / short at fire"], ep_rows) +
  "<p>Worked numbers at 10 minutes into outage C: " + code("1h: " + probe["day 3 14:10 (outage C, 10 min in)"]["1h"])
  + ", " + code("5m: " + probe["day 3 14:10 (outage C, 10 min in)"]["5m"]) + ". Both above 14.4 → page. "
  f"Latency SLO (95% under 6 s): {lt['bad']} slow requests, {lt['budget_used_in_72h']} of budget; "
  f"incident A paged once via {lt['episodes'][0]['rule']} at {lt['episodes'][0]['fired']}, almost 3 h "
  "in, because a ×2.5 slowdown only pushes about a third of requests over 6 s.</p>",
  "Burn rate normalises error rate by the budget, so one rule set works for any SLO target. Requiring "
  "both windows trades a little detection speed for far fewer false and stale pages.",
  ul("<b>Prometheus + Sloth / Pyrra</b>: generate these exact multi-window rules from an SLO YAML.",
     "<b>Datadog / Honeycomb / Grafana SLOs</b>: built-in burn-rate alerts; Honeycomb’s are computed "
     "from events, so sampling rates matter.",
     "<b>Nobl9</b>: SLO platform over many data sources."),
  ul("Counting tool errors as request failures would page for customers typing a wrong number: "
     "decide what “bad” means first.",
     "A 30-day budget estimated from 3 days of traffic is a projection; say so."),
  "Add a quality SLO: 97% of judged answers grounded (Lab 9), with a 24 h/2 h ticket rule. Why must it "
  "never page?"))

srows = [[k, v["storage_vs_all"], v["failed_requests_kept"], v["slow_traces_kept"],
          v["error_rate_if_computed_from_kept"]] for k, v in SAMP.items()]
L.append(lab("l7", "7", "Sampling: head vs tail",
  "Goal: cut trace storage to ~10% while keeping every failure, and know what that breaks. ~1 hour.",
  step("<b>Head sampling</b> decides when the first span starts, usually by hashing the trace id "
       "(" + code("TraceIdRatioBased") + "): cheap and consistent across services, but blind. "
       "<b>Tail sampling</b> waits until the trace is complete and keeps it if it failed, was slow, or "
       "fell into a small random baseline. It must buffer every span until the end, so in production "
       "it runs in a Collector. Our in-process " + code("TailSamplingProcessor") + " works because one "
       "process owns the whole trace.",
       F(R, "src/shipwatch/sampling.py") + F(R, "scripts/sampling_report.py") +
       F(R, "tests/test_slo_sampling_quality.py") + B("uv run python scripts/sampling_report.py"),
       "the tail row keeps 212/212 failed requests at the same storage as head 10%.")
  + expert(ul("Error rate computed from sampled traces is wrong in both directions: head 10% kept "
              "only 14 of 212 failures (bad luck is normal at these counts) and read 0.83% instead of "
              "1.23%; the tail-sampled set reads 12.48% because we deliberately kept failures. Compute "
              "SLIs from unsampled metrics, or reweight by recorded sampling probability.",
              "Distributed tail sampling needs every span of a trace on the same Collector instance: "
              "a load-balancing exporter routes by trace id to a second tier. Memory ≈ traffic × "
              "decision wait × spans × span size (exercise 3).",
              "Head sampling must be <b>parent-based</b> so a service never keeps half a trace: "
              + code("ParentBased(TraceIdRatioBased(0.1))") + " is the usual default.",
              "<b>Interview Q:</b> keep all LLM traces but sample health checks to 0.1%. How? "
              "<b>A:</b> a sampler rule on start-time attributes (" + code("gen_ai.operation.name") +
              ", http.route); this is why the spec flags sampling-relevant attributes."))
  + stuck("if the tail processor exports nothing, the local root never ended (or it had a remote "
          "parent and your check only looked for " + code("parent is None") + ")."),
  table(["Strategy", "Storage", "Failed kept", "Slow (≥8 s) kept", "Error rate from kept data"], srows),
  "The tail policy sees the outcome before deciding; head sampling cannot. Both give the same storage "
  "here because failures plus slow traces are only ~3% of traffic.",
  ul("<b>Collector tail_sampling processor</b>: policies for status, latency, attributes, rate limits.",
     "<b>Honeycomb Refinery</b>: dynamic tail sampling that keeps rare keys more often.",
     "<b>Probability (ratio) in the SDK</b>: fine below ~100 rps per service.",
     "<b>Keep 100% for LLM traffic</b>: often affordable; LLM requests are low-volume and costly."),
  ul("Spans from a slow child arrive after the root decision: they’re dropped. Production samplers wait "
     "a fixed decision period instead of keying on the root."),
  "Add a rule that keeps every trace whose judge label was ungrounded. Why can’t a tail sampler do "
  "that by itself? (The judge runs after the trace is exported.)"))

L.append(lab("l8", "8", "PII redaction in telemetry (with tests)",
  "Goal: prove no phone number or e-mail address leaves the process, even with prompt capture on, and "
  "know what regex can’t catch. ~1 hour.",
  step("<b>PII</b> is personally identifiable information: names, phones, e-mails, addresses. The spec "
       "says instrumentation must <b>not</b> capture prompts or outputs by default; it defines "
       + code("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT") + " (" + code("NO_CONTENT") + " default, "
       + code("SPAN_ONLY") + ", " + code("EVENT_ONLY") + ", " + code("SPAN_AND_EVENT") + "; case-insensitive; "
       "anything else means no content). When content is on we defend twice: an <b>allow-list</b> "
       "(only known-safe shipment fields are recorded, so consignee name, phone and e-mail never enter "
       "a span) and a <b>regex scrubber</b> in a wrapping exporter, so nothing leaves unscrubbed.",
       F(R, "src/shipwatch/redaction.py") + F(R, "tests/test_redaction.py"),
       "13 redaction tests pass, including two that pin the limits.")
  + expert(ul("Regex can’t find names. A customer who types “I’m Priya Raman” puts a name in the "
              "captured prompt; a test pins this leak so nobody claims otherwise. Options: don’t capture "
              "prompts in production, an NER model (Presidio) in the Collector, or store content in a "
              "separate access-controlled store and put only a reference on the span "
              "(the spec’s " + code("gen_ai.input.messages_ref") + ").",
              "Minimise at the source: the allow-list also keeps names out of the <i>model’s</i> "
              "prompt, which is why the live answer said “the tracking data doesn’t include the name "
              "of the person who signed”.",
              "Log records and events are not spans: our span exporter can’t scrub them, so feedback "
              "comments are redacted where they are created and the JSON log formatter redacts too.",
              "Card numbers: validate with the Luhn checksum so order numbers aren’t destroyed.",
              "<b>Interview Q:</b> redact in the app or in the Collector? <b>A:</b> both: the app knows "
              "the structure (allow-lists), the Collector is the central control point that also covers "
              "third-party instrumentation."))
  + stuck("if a phone survives, check the format (international vs national) against both patterns."),
  "<p>Real results:</p>" + B("""tests/test_redaction.py  13 passed
Phoenix, exported retrieval query:  "Hi, I'm Tom, my number is [PHONE] - any news on KF20419077?"
user feedback event comment:        "I asked who signed! email me at [EMAIL]"
default (NO_CONTENT): question text never appears in any span (test)"""),
  "The exporter wrapper rebuilds each span with scrubbed attributes and events before the real "
  "exporter sees it, so every destination gets the same clean data. The allow-list works on "
  "structure, which no regex can.",
  ul("<b>Collector</b> " + code("redaction") + " / " + code("transform") + " processors: central rules.",
     "<b>Microsoft Presidio</b>: NER-based PII detection, catches names; slower.",
     "<b>Vendor features</b>: Datadog Sensitive Data Scanner, Langfuse masking functions."),
  ul("UK numbers written with odd spacing; add cases to the parametrised test as you find them."),
  "Hash " + code("gen_ai.conversation.id") + " with a keyed HMAC so analysts can group sessions without "
  "being able to look them up."))

L.append(lab("l9", "9", "Quality signals in production: sampled LLM judge and user feedback",
  "Goal: measure answer quality online, tied to traces, with a control that proves the judge works. "
  "~1 hour.",
  step("Latency and errors don’t tell you an answer was <i>wrong</i>. An <b>LLM judge</b> is a second "
       "model call that grades an answer against a rubric; here, groundedness (every fact must appear "
       "in the tool results or articles). Judging every answer doubles cost, so we judge a "
       "<b>deterministic sample</b> by trace id. Results are recorded as the spec’s "
       + code("gen_ai.evaluation.result") + " event, parented to the answer’s span; thumbs up/down "
       "feedback becomes an event too. A <b>control</b> (a planted answer with a wrong ETA) must be "
       "flagged, or the judge is broken.",
       F(R, "src/shipwatch/quality.py") + F(R, "scripts/judge_online.py") +
       B("uv run python scripts/judge_online.py --phoenix http://127.0.0.1:6006"),
       "the CONTROL row says ungrounded; Phoenix shows the annotations on the spans.")
  + expert(ul("Sample size, not rate, sets precision: ±3 points at 95% confidence on a ~90% pass rate "
              "needs ≈ 384 judged answers per period (exercise 6). At our traffic that is a 6.7% rate "
              "and about $0.19/day at the measured $0.00048 per judge call.",
              "Judge the judge: keep a labelled set of known-good and known-bad answers and track "
              "judge agreement; a judge that passes the control is worse than no judge.",
              "The evaluation happens after the trace was exported, so it is an event referencing "
              "the span, not an attribute on it; tail samplers cannot use it.",
              "Feedback is sparse and biased (angry users click more); use it to find examples, not "
              "as a KPI by itself.",
              "<b>Interview Q:</b> the judge pass rate drops from 96% to 88% after a prompt change; "
              "what do you do? <b>A:</b> pull the failed traces, read 20, check whether it’s the model, "
              "the retrieval or the judge itself (rerun the control set), then roll back if real."))
  + stuck("Phoenix returned " + code('200 {"data":[]}') + " to our annotation POST, which looked like "
          "a failure; a GET on " + code("/v1/projects/default/span_annotations") + " showed all 6 stored."),
  "<p>Real judge run (Claude Haiku 5.5, rate 0.5; 6 of 10 sampled plus the control):</p>" + B(
      """grounded    0.95  Why is KF20419077 stuck? What do I need to do?
grounded    0.95  KF20421502 is late, what's going on?
grounded    1.00  Is Felixstowe (GBFXT) congested right now?
grounded    0.95  My container KF20423388 was damaged. Please open a ticket.
grounded    1.00  Where is KF20499999?   "accurately reports the tool's tracking_id_not_found error"
grounded    1.00  When will KF20422019 reach Rotterdam, and is NLRTM busy?
CONTROL ungrounded  0.10  Where is my shipment KF20418833?
        "ETA given as 15 December 2026; tool result says 2026-11-29."
events written: 9 (7 evaluation + 2 feedback); judge spend $0.0037 over two sampled runs"""),
  "Hashing the trace id makes the sample reproducible and identical across services. Events carry "
  "the evaluated span’s trace and span id, so any backend can join scores to traces.",
  ul("<b>Langfuse / LangSmith / Phoenix</b>: managed online evaluators and annotation queues.",
     "<b>Datadog / Honeycomb</b>: evaluations as span events or tags; less built-in judging.",
     "<b>Heuristic checks</b> (regex for tracking ids, JSON validity): free, run on 100%."),
  ul("A judge that returns prose breaks parsing; we label it " + code("judge_error") + " and count it."),
  "Feed ungrounded traces into an offline eval set automatically: production quality → regression "
  "tests."))

L.append(lab("l10", "10", "Dashboards: what to put on them",
  "Goal: one on-call dashboard that answers “are we OK, and if not, where?” in ten seconds. ~45 minutes.",
  step("A dashboard is for a decision, not decoration. Top row: the SLOs (burn rate, budget left). "
       "Then the four <b>golden signals</b> (traffic, errors, latency, saturation), LLM-specific "
       "rows (cost per request, tokens per call, model latency by model), agent behaviour (tool error "
       "rate and latency), quality (judge pass rate, thumbs-down share) and a drill-down table of the "
       "slowest and failed traces. The JSON spec lists each panel’s query; the script computes the same "
       "panels from the load run so you can see what they would show.",
       F(R, "dashboards/shipwatch.json") + F(R, "scripts/dashboard.py") +
       B("uv run python scripts/dashboard.py"),
       "the three incidents are visible in the 3-hourly rows below.")
  + expert(ul("Put SLO burn at the top: a 1.2% error rate means nothing without the target; burn 20 "
              "means “act now”.",
              "Show cost per request, not only total cost: traffic growth hides per-request regressions "
              "(a prompt that grew by 1,000 tokens).",
              "The PromQL names in the JSON assume the standard OTLP → Prometheus translation; we did "
              "not run Prometheus here, so check the exact names in your backend.",
              "Our 6 s latency SLO can’t be read from the histogram (buckets at 5 and 10 s): the panel "
              "says so. 92.4% of requests were ≤ 5 s and 99.0% ≤ 10 s; neither is the 6 s number.",
              "<b>Interview Q:</b> what do you remove from a noisy dashboard? <b>A:</b> anything nobody "
              "would act on, per-pod charts on the main page, and averages where percentiles matter."))
  + stuck("an empty sparkline cell is a value below 1/8 of the maximum, not missing data."),
  "<p>Real output (abridged):</p>" + B("""TILES  requests 17174 | error rate 1.23% | p95 5.81s | cost/request $0.000054 | cost 72h $0.92
error %             ▄▃        █
p95 s     ▃▂▂▃▂▂▇▂▂▂▃▃▂▂▂▂▂▂▃▂█▂▂▂
window (UTC)       req   err%  p50 s  p95 s  p99 s   tokens  cost $ tool err%
day 1 18-21h     743   0.27   6.65  11.40  15.24   270676  0.0404      1.90   <- A slow
day 2 06-09h     689   6.10   2.71   5.16  30.02   237751  0.0356      2.36   <- B burn
day 3 12-15h     762  11.02   2.95  12.87  31.33   251610  0.0376      1.84   <- C outage"""),
  "Each panel maps to one question on-call asks, in the order they ask it. Computing panels from the "
  "same spans as the tests keeps the dashboard honest.",
  ul("<b>Grafana</b>: dashboards as JSON in git; the usual open choice.",
     "<b>Langfuse / LangSmith / Phoenix</b>: built-in LLM dashboards (cost, tokens, latency by model) "
     "with little set-up, weaker for SLOs.",
     "<b>Datadog</b>: out-of-the-box LLM Observability dashboards joined to APM."),
  ul("p99 of 30 s in B and C comes from simulated 30 s timeouts: retries and timeouts shape tails."),
  "Add exemplars: link the p99 point on the latency panel to an actual trace id."))

L.append(lab("l11", "11", "Platforms compared, honestly",
  "Goal: pick a backend for your situation, knowing that OTel keeps the choice reversible. ~30 minutes.",
  step("Every platform below accepts OTLP; they differ in what they do with GenAI data, in "
       "evaluation features, in SLO tooling and in hosting. Facts marked (docs) were read directly on "
       "25 Nov 2026; Phoenix was run here; the rest were not run.",
       table(["Platform", "Strength", "Weak spot", "OTel GenAI ingest", "Choose when"], [
           ["Langfuse", "Open source, self-hostable; prompts, datasets, evals, cost inference", "Not an APM; SLOs and infra metrics live elsewhere",
            "OTLP at /api/public/otel; by default keeps gen_ai.* and known LLM spans (docs)", "You want an LLM-specific tool you can self-host"],
           ["Arize Phoenix", "pip install, local UI, OpenInference + gen_ai mapping, evals, annotations", "Single-node by default; scale via Arize AX",
            "Ran here: mapped spans to AGENT/LLM/TOOL/RETRIEVER, flattened AnyValue", "Local dev and evaluation; open source"],
           ["LangSmith", "Tight LangChain/LangGraph integration, eval and annotation workflow", "Commercial; best inside the LangChain ecosystem",
            "OTLP at …/otel with x-api-key (docs)", "You build on LangGraph"],
           ["Datadog", "APM + logs + infra + LLM in one; SLOs, monitors", "Price at volume; vendor lock-in for dashboards",
            "Agent Observability ingests GenAI semconv 1.37+ with dd_llmobs_enabled=true (docs)", "Company already runs on Datadog"],
           ["Honeycomb", "High-cardinality event queries, BubbleUp, SLOs from events, Refinery sampling", "Fewer built-in LLM evaluation features",
            "OTLP; LLM guide is OTel-first (docs)", "Debugging unknown-unknowns in complex systems"],
           ["Grafana (Tempo, Loki, Mimir)", "Open stack, cheap storage, TraceQL, OpenLIT AI dashboards", "You run and wire more pieces",
            "OTel-native; Grafana Cloud AI Observability built on OpenLIT (docs)", "Cost-sensitive or self-hosted infra teams"],
       ]),
       "you can say, for your own employer, which two you would trial and why.")
  + expert(ul("The common production answer is <b>two</b> backends: an APM (Datadog, Grafana, Honeycomb) "
              "for SLOs and incidents, plus an LLM tool (Langfuse, Phoenix, LangSmith) for prompts, "
              "datasets and evals, fed from one Collector.",
              "Check data residency and retention for captured prompts before choosing a SaaS; "
              "content capture turns your trace store into a store of customer data.",
              "Vendors adopt semconv versions at different speeds; Datadog documents 1.37+, while our "
              "names follow the newer v0.1.0 repo. Test each backend with your real spans before "
              "committing.",
              "<b>Interview Q:</b> how do you avoid lock-in? <b>A:</b> instrument with OTel, route through "
              "a Collector, keep dashboards and alerts as code, and own the raw spans (object storage)."))
  + stuck("if a backend shows your spans but no LLM view, it probably needs a flag or conventions it "
          "recognises (Datadog’s resource attribute, Langfuse’s span filter)."),
  "<p>What ran: Phoenix 22.0.1 received 50 spans over OTLP/HTTP and 6 annotations over REST. What "
  "didn’t: every other platform in the table (they need accounts); Jaeger and the Collector (Docker "
  "daemon absent, GitHub releases blocked).</p>",
  "Because the app only speaks OTLP, switching backends is configuration. The differences that matter "
  "are what each does after ingest.",
  ul("<b>Helicone, Portkey, LiteLLM</b>: gateway-based tracing and cost, no code change.",
     "<b>Weights &amp; Biases Weave, Braintrust, MLflow</b>: evaluation-first tools with tracing.",
     "<b>New Relic, Elastic, Dynatrace</b>: APMs with LLM features similar to Datadog’s."),
  ul("Free tiers change often; recheck limits before a pilot."),
  "Run the same demo against a free tier of one hosted tool and compare what it shows with Phoenix."))

# ---------------------------------------------------------------- ledger
ledger = [
  ["Offline test suite", code("uv run pytest -q"), "41 passed in 1.29 s (spans, logs, cost, metrics, SLO, sampling, quality, redaction, propagation)"],
  ["Span attributes via in-memory exporter", "tests/test_spans.py", "tree shape, kinds, gen_ai.* required/recommended attrs, error.type, opt-in content"],
  ["Live demo, real LLM", code("scripts/demo.py") + " (Claude Haiku 5.5 via CLI)", "10 questions, 20 calls, p50 8.8 s / p95 9.4 s, 0 request errors, 1 tool error (bad tracking id)"],
  ["Cost reconciliation", "span sum vs CLI " + code("total_cost_usd"), "$0.008505 = $0.008505; probe $0.000283 reproduced exactly"],
  ["Cache-token finding", "usage breakdown in .cache/llm.json", "34,902 of 34,942 input tokens were 1 h cache writes, 0 reads"],
  ["OTLP export to Phoenix", "Phoenix 22.0.1 + phoenix_check.py", "50 spans / 10 traces; AGENT, LLM, TOOL, RETRIEVER; token counts mapped"],
  ["Content capture + redaction over OTLP", "SPAN_ONLY demo --fake to Phoenix", "[PHONE] in exported query; AnyValue flattened to dotted keys"],
  ["W3C traceparent", "live curl to http_entry + 3 tests", "x-trace-id echoed; 5 spans under caller’s trace id"],
  ["Load run", code("scripts/loadgen.py"), f"{LOAD['requests']} requests, {LOAD['spans']} spans, 72 h simulated in {LOAD['wall_seconds']} s"],
  ["Histogram vs exact percentiles", "OTel metric buckets vs spans", f"p95 {hist['p95']:.2f} s (buckets) vs {LOAD['latency_s']['p95']} s (exact)"],
  ["SLO burn-rate alerts", code("scripts/slo_report.py"), "outage paged in 10 min; slow burn paged via 6 h rule; 24.7% budget used"],
  ["Sampling", code("scripts/sampling_report.py"), "tail keeps 212/212 failures at 9.8% storage; head 10% keeps 14/212"],
  ["Online judge", code("scripts/judge_online.py"), "6/6 sampled grounded; planted control flagged ungrounded (0.10)"],
  ["Phoenix annotations", "REST POST + GET", "6 stored (POST answered 200 with empty data)"],
  ["Dashboard", code("scripts/dashboard.py"), "incidents A, B, C visible in 3-hourly rows"],
  ["Exercise numbers", "python3", "all numeric answers recomputed"],
  ["Total LLM spend", "adapter usage.cost_usd", "$0.0125"],
]
ledger_note = ("Not run: Jaeger and the OpenTelemetry Collector (no Docker daemon in this sandbox; GitHub "
               "release downloads blocked by the egress proxy), Prometheus/Grafana (dashboard queries are "
               "unverified against a real Prometheus), and Langfuse, LangSmith, Datadog, Honeycomb and "
               "Grafana Cloud (accounts needed; their rows rely on their docs). The load run uses a fake "
               "LLM and simulated latencies; only the demo, the judge and the probe used a real model.")

# ---------------------------------------------------------------- exercises
exercises = [
  ex("trade-off", "A provider degrades so 5% of requests fail, steadily. SLO 99.5%. Which rule fires first and when?",
     ["Burn = 0.05 / 0.005 = 10.", "1 h/5 min needs 14.4: never fires.", "6 h/30 min needs 6: after ≈ 6/10 × 6 h."],
     "The 6 h page fires after about <b>3.6 hours</b>, having spent 10 × 3.6 / 720 = <b>5%</b> of the budget. "
     "That is the design: slow burns get a slower page, fast burns a fast one.",
     "Expecting the 1 h rule to catch it; it only catches burns above 14.4."),
  ex("cost", "One million questions a month. What do they cost on our measured CLI pattern, on the API without caching, and with cache reads?",
     ["Measured: $0.008505 / 10 = $0.00085 per question.", "Average 3,494 input + 304 output tokens.",
      "No cache: 3,494 × $0.10/M + 304 × $0.50/M.", "Cache reads: 3,494 × $0.01/M + 304 × $0.50/M."],
     "<b>$850</b> (every call writes the 1 h cache at 2×), <b>$502</b> without caching, <b>$187</b> if the prefix is read "
     "from cache. Token accounting per span is what revealed it.",
     "Pricing cache writes as plain input, which hides the $350 difference."),
  ex("design", "How much memory does a tail sampler need at 20 requests/s, traces up to 30 s, a 30 s decision wait, 5 spans of 2 KB?",
     ["Traces in flight = rate × (duration + wait) = 20 × 60 = 1,200.", "Spans = 1,200 × 5 = 6,000.", "× 2 KB."],
     "About <b>12 MB</b> (11.7 MB) per Collector, before overhead; it scales linearly with traffic and wait.",
     "Forgetting the decision wait, or that every service’s spans must reach the same instance."),
  ex("statistics", "With head sampling at 1%, what is the chance you keep none of the load run’s 212 failed traces?",
     ["Each is kept independently with p = 0.01.", "P(none) = 0.99^212."],
     "<b>11.9%</b>: roughly one incident in eight would leave you with no failed trace to read. At 10% it is 2 × 10⁻¹⁰.",
     "Assuming 1% of 212 ≈ 2 means you will always have two."),
  ex("debug", "Your token dashboard shows exactly twice the provider’s invoice. Cause and fix?",
     ["Which spans carry gen_ai.usage.*?", "The invoke_agent root carries run totals (recommended by the spec).",
      "Our test: naive sum 10,843,660 vs 5,421,830."],
     "You summed over all spans. Filter to inference operations (" + code("chat") + ", " + code("generate_content") +
     " …) or use the " + code("gen_ai.client.inference.usage.*") + " counters, which also aren’t affected by sampling.",
     "Deleting usage from the agent span; it is useful per-run, just don’t add it to its children."),
  ex("design", "How many answers must the judge grade per day to know the groundedness rate within ±3 points (95%), and what does it cost?",
     ["n = 1.96² × p(1−p) / 0.03² with p ≈ 0.9.", "Traffic ≈ 17,174 / 3 ≈ 5,725 a day.",
      "Measured judge cost: $0.0029 / 6 calls."],
     "<b>≈ 384 a day</b>, a <b>6.7%</b> sample, about <b>$0.19/day</b>. Size samples by count, not by percentage.",
     "Using a fixed 1% rate: at 57 judgements a day the interval is ±8 points."),
  ex("metrics", "The latency SLO is “95% under 6 s” but the histogram buckets are 5 and 10 s. What can the metric tell you?",
     ["Cumulative counts: ≤5 s = 15,876, ≤10 s = 17,002 of 17,174."],
     "Only bounds: 92.4% ≤ 5 s and 99.0% ≤ 10 s. Fix: add a 6 s boundary with a View, change the SLO to 5 s, or use "
     "exponential histograms.",
     "Interpolating inside the bucket and calling it the SLI."),
  ex("cardinality", "Someone adds gen_ai.conversation.id to the agent duration histogram. What happens?",
     ["One series per attribute combination.", "17,174 conversations in 3 days.", "≈ 15 series per histogram (13 buckets + count + sum)."],
     "≈ <b>257,610</b> new series in three days, growing forever: memory and bill explode. Conversation ids belong on spans and "
     "logs, never on metrics.",
     "Thinking “it’s only one attribute”."),
]

sources = [
  "<b>Read directly (25 Nov 2026):</b> open-telemetry/semantic-conventions-genai (cloned at 43c136b): docs/gen-ai "
  "client-inference, execute-tool, gen-ai-agent-spans, retrieval, gen-ai-spans (content capture), gen-ai-metrics, "
  "gen-ai-token-metrics, gen-ai-events, anthropic; CHANGELOG v0.1.0 and changelog.d; opentelemetry.io notice that the "
  "GenAI pages moved; opentelemetry.io sampling concepts and Python instrumentation pages.",
  "<b>Read directly:</b> Google SRE Workbook, “Alerting on SLOs” (tables 5-6 and 5-8, multi-window rules).",
  "<b>Read directly (platform docs):</b> Langfuse OpenTelemetry integration and token/cost tracking; LangSmith "
  "trace-with-opentelemetry; Datadog Agent Observability OpenTelemetry instrumentation; Grafana Cloud OpenLIT AI "
  "observability; Honeycomb “Monitor LLM-powered applications”. Phoenix REST API via its live /openapi.json.",
  "<b>Executed locally:</b> Python 3.13, uv 0.11, opentelemetry-api/sdk/exporter-otlp-proto-http 1.45.2, "
  "opentelemetry-semantic-conventions 0.66b2, pytest 9.2.0, Arize Phoenix 22.0.1, Claude Haiku 5.5 via the Claude CLI.",
  "<b>Secondary:</b> Anthropic pricing (Haiku 5.5 $0.10/$0.50 per MTok; cache multipliers) from the Claude API skill, "
  "confirmed by reproducing a real CLI bill.",
]

html = page(title="Observability lab", pen="guided build",
            lede="Instrument a real LLM agent the way production teams do: a shipment-status assistant with "
                 "retrieval, tools and two LLM calls, traced with the current OpenTelemetry GenAI conventions, "
                 "costed per span, exported to a live local backend, then operated with SLOs, burn-rate alerts, "
                 "sampling, PII redaction, online judging and a dashboard. Every step starts in plain English, "
                 "then gives exact commands, then shows how to check; expert notes go deeper.",
            meta="Hands-on lab · LLM observability with OpenTelemetry<br>verified 25 Nov 2026<br>~6–8 hours",
            overview=overview, primer=primer, labs=L, ledger_rows=ledger, exercises=exercises,
            sources=sources, ledger_note=ledger_note)
open(OUT, "w").write(html)
print("wrote", OUT, len(html))
