# Research A: agent portfolio projects (SWE, Data, SRE, Security, Web)

Checked 26 Nov 2026.
- **Verification:** "✅" means the URL returned HTTP 200 or a real page during this session, and any number given with it was read from that page or from the arXiv abstract. "⚠️ unverified" means the figure comes only from a search summary or a third party, or the page is rendered by JavaScript and could not be read.
- **GitHub caveat:** github.com returned 403 to curl from this sandbox, but its READMEs loaded through WebFetch, so they count as verified.
- **Failed host:** swe-bench-live.github.io failed DNS in WebFetch but loaded with curl.

---

## 0. Cross-cutting framing (use in the notebook intro)

- **Workflow vs agent (Anthropic, "Building effective agents"):** Anthropic draws the line this way. Workflows run LLMs and tools "through predefined code paths". Agents "dynamically direct their own processes and tool usage." Its advice is to find "the simplest solution possible", which may mean not building an agent at all. Agents suit "open-ended problems where it's difficult or impossible to predict the required number of steps". They cost more and errors compound, so test them in sandboxes with guardrails. ✅ https://www.anthropic.com/engineering/building-effective-agents
- **Chip Huyen on starting too complex:** her pitfall #3 is "Start too complex", for example using an agentic framework when direct API calls would work. ✅ https://huyenchip.com/2025/01/16/ai-engineering-pitfalls.html
- **Rule for every project below:** build a fixed-workflow baseline first, then show with numbers (score, cost, steps) where agency helps. This contrast is itself a strong interview story.
- **Benchmark-hygiene warning:**
  - OpenAI stopped reporting SWE-bench Verified on 23 Feb 2026. It audited a 27.6% subset that models often failed and found that at least 59.4% of those problems had flawed tests. ✅ https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/
  - On 8 Jul 2026 OpenAI estimated that about 30% of SWE-bench Pro tasks are broken. ✅ https://openai.com/index/separating-signal-from-noise-coding-evaluations
  - Lesson for candidates: report your own error analysis, and don't treat leaderboard numbers as ground truth.

---

## 1. Software engineering

### A1. Issue-to-patch agent with a contamination-aware eval (SWE-bench Lite/Verified plus SWE-bench-Live)

- **Problem:** Given a real GitHub issue and a repo, produce a patch that passes the hidden tests.
- **Who has it:**
  - GitHub's Copilot coding agent. ✅ https://github.blog/news-insights/product-news/github-copilot-meet-the-new-coding-agent/
  - Commercial entries on the leaderboard (Amazon Q Developer, Atlassian Rovo Dev, Sonar, TRAE), per the leaderboard data JSON.
- **Why an agent:** You can't know in advance which files to read, which tests to run, or how many edit-and-test cycles it will take.
  - **Where a workflow suffices:** the Agentless-style pipeline (localize, then repair, then validate) is a strong fixed baseline. Build it first and compare.
- **Environment:**
  - SWE-bench ✅ https://www.swebench.com (MIT, per the repo README ✅ https://github.com/SWE-bench/SWE-bench). Splits: Full 2,294, Lite 300, Verified 500, Multilingual 300 (9 languages, 42 repos), Multimodal 480. Scoring is % resolved, meaning the hidden FAIL_TO_PASS and PASS_TO_PASS tests pass.
  - **Setup cost:** Docker, x86_64, **about 120 GB free disk, 16 GB RAM, 8 cores** recommended. arm64 is "experimental". Cloud evaluation is possible through Modal or sb-cli.
  - **SOTA (leaderboard data JSON, ✅ raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json):**
    - Verified: top 79.2% (Sonar Foundation Agent + Claude 4.5 Opus; live-SWE-agent + Claude 4.5 Opus; Dec 2025 entries).
    - Lite: top 60.33%.
    - mini-SWE-agent README claims above 74% on Verified in about 100 lines of Python ✅ https://github.com/SWE-agent/mini-swe-agent (MIT, any model via litellm).
    - ⚠️ The live site renders with JavaScript, so newer entries may exist.
  - **Contamination-safe test set:** SWE-bench-Live ✅ https://swe-bench-live.github.io.
    - Initial release: 1,319 tasks from issues created since 2024, across 93 repos ✅ (arXiv 2505.23419).
    - Updated over time. Lite and Verified are frozen, and new issues go to the test split.
    - Feb 2026 added MultiLang (C, C++, C#, Java, Go, JS/TS, Rust) and Windows splits.
    - Since Aug 2026, leaderboard submissions must include trajectories.
    - ⚠️ Live leaderboard numbers failed to load (JavaScript).
  - **Multilingual option:** Multi-SWE-bench ✅ https://github.com/multi-swe-bench/multi-swe-bench (Apache-2.0). 1,632 instances in 7 languages, plus mini (400) and flash (300) subsets.
- **Beginner MVP (1–2 weeks):**
  - Run mini-swe-agent on 50 Lite or Verified instances with a cheap or open model to get a baseline.
  - Write your own agent loop: bash tool, file-view/edit tool, test runner, step budget.
  - Report resolve rate, $ per resolved issue, and median steps.
  - Then run on 30–50 recent SWE-bench-Live tasks and show the gap between old and new tasks. That gap is contamination evidence.
- **Production extensions:**
  - pass^k over 3–5 seeds.
  - Cost and step caps with early stop.
  - Patch-review guardrail: no edits to test files, diff-size limit.
  - Human approval before opening a PR.
  - OpenTelemetry or Langfuse traces.
  - Sandbox with no network.
  - Regression suite of failure categories: wrong file localized, test not run, overfitted patch.
- **Skills shown:** tool design, sandboxing (Docker), long-horizon loops, eval harness, pass^k, cost control, trace-driven error analysis.
- **Pitfalls:**
  - Verified is contaminated and flawed per OpenAI (above).
  - Docker images are heavy.
  - Apple-silicon friction.
  - Flaky tests inside instances.
  - Comparing against leaderboard scaffolds that use different budgets.
- **Hiring signal:**
  - **Startups:** "can ship a coding agent".
  - **Big tech:** "understands eval validity". Google's Agent Quality role, for example, lists "no-regression release gates" and "evaluation pipelines" ✅ (see §6).
  - **AI-lab FDE:** speaks the labs' own benchmark language.
  - It's a crowded genre, so the differentiator must be eval rigour, not the score itself.
- **Hardest interviewer questions:**
  1. How do you know your gain isn't contamination or a test-flakiness artefact? Show the Live split and k-seed variance.
  2. Your agent beats the Agentless baseline by X points. What does each extra point cost in $ and latency, and when would you ship the workflow instead?
  3. Walk me through a trajectory where it "resolved" the issue with a wrong fix. How would you catch that in production?
- **Proof artefact:** eval report table (resolve %, $/task, steps, pass^k) for baseline vs agent; 3 annotated trace screenshots (one success, two failure modes); failure taxonomy chart.
- **Where beginners get stuck:**
  - Docker disk and arm64 problems.
  - Harness evaluation setup.
  - Context blow-up from `cat`-ing whole files.
  - Diagnosis: they can't tell whether a failure is the model or the scaffold.

### A2. Java 8 to 17 migration agent (dependency upgrade at repo level)

- **Problem:** Upgrade a Maven repo to Java 17 (plus dependency bumps) so it still builds and all tests pass.
- **Who has it:** Andy Jassy said Amazon Q-assisted Java upgrades saved about 4,500 developer-years. AWS's own blog says the estimates are conservative and based on the number of dependencies migrated. ✅ https://aws.amazon.com/blogs/devops/amazon-q-developer-just-reached-a-260-million-dollar-milestone/ ⚠️ The 4,500 figure and the "50 developer-days to a few hours" claim come from coverage of Jassy's post, found via search, not read on the AWS page.
- **Why an agent:** The build-error, fix, rebuild loop has an unknown length. Each compile or test error needs diagnosis, the choice of dependency version is a decision under uncertainty, and you need rollback when a bump cascades.
  - **Where a workflow suffices:** OpenRewrite-style deterministic recipes handle the mechanical part. Use them as a tool and baseline, and let the agent handle the long tail.
- **Environment:** MigrationBench ✅ https://github.com/amazon-science/MigrationBench (Apache-2.0; the repos themselves are MIT or Apache-2.0).
  - Sizes: full set 5,102 repos, selected subset 300, plus a 4,814-repo unit-test-generation set (HF).
  - Docker mode needs no local JDK.
  - **Scoring:**
    1. The repo builds and all tests pass.
    2. Compiled class files show major version 61 (Java 17).
    3. Test methods are unchanged.
    4. The test count does not drop.
    5. Dependencies are at the latest major version (required only for "maximal" migration).
  - **SOTA (paper's own framework):** Claude-4.5-Sonnet 71.67% minimal and 53.33% maximal on the selected subset ✅ (arXiv 2505.09569 abstract).
- **Beginner MVP:** 20–30 repos from the selected subset. Tools: `mvn` build, error-log parser, `pom.xml` editor, Maven Central version lookup. Baseline: a rewrite recipe alone vs recipe plus agent.
- **Production extensions:**
  - Per-step git checkpoints and rollback (idempotency).
  - Build cache.
  - Parallel repo workers.
  - Human approval on major-version bumps.
  - CVE check on the chosen versions.
  - A "don't touch tests" guardrail enforced by diff checks.
  - Cost per repo.
- **Skills shown:** retries and recovery, checkpointing, deterministic tools inside an agent, verifiable rewards, real-world enterprise value story.
- **Pitfalls:**
  - Maven builds are slow and flaky (network downloads), so cache `~/.m2`.
  - Rules 3–4 mean agents can't delete failing tests.
  - Docker plus JVM memory needs.
- **Hiring signal:** strong for **big tech and platform teams** (fleet-wide migrations are their pain) and **FDE** roles (enterprise modernization is a classic deployment story). The "Amazon saved X" narrative helps at resume screen.
- **Hardest questions:**
  1. How do you prove behavioural equivalence beyond "tests pass", given that test coverage is low?
  2. How do you make it safe to run on 5,000 repos (blast radius, rollback, rate limits)?
  3. When does the deterministic recipe beat the LLM, and how did you split the work between them?
- **Proof:** before/after table (success %, minimal vs maximal), $ and time per repo, one replayed migration trace, an example PR diff with an approval gate.
- **Where beginners get stuck:** Java and Maven unfamiliarity, slow feedback loops, dependency-resolution hell.

### A3 (lighter option). CI failure and flaky-test triage agent

- **Problem:** A CI run failed. Is it a real regression, a flaky test, or infrastructure? Rerun, quarantine, or file a bug?
- **Who has it:**
  - Google reports that about 1.5% of all test runs are flaky, almost 16% of tests have some flakiness, and about 84% of pass-to-fail transitions involve a flaky test. ✅ https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
  - Trunk sells flaky-test detection. ✅ https://trunk.io/flaky-tests
- **Agent vs workflow:** honestly, mostly workflow (rerun N times, classify). Agency earns its keep only when investigating: reading logs, bisecting, deciding whether to rerun given the cost.
- **Data:** IDoFT (International Dataset of Flaky Tests) ✅ https://github.com/TestingResearchIllinois/idoft. Java (Maven/Gradle) and Python CSVs, labelled by category (OD, ID, NOD, NIO, TD, TZD, …). ⚠️ No licence stated on the README.
- **CI-repair research benchmarks** (found via search, 2026 papers, not individually verified ⚠️): CI-Repair-Bench (arXiv 2604.27148), AndroidBuildBench (2510.08640), and Long Code Arena's CI-repair task (2406.11612).
- **Recommendation:** use A3 as a *module* of A1, or as a second small project. It's weaker as a headline project because the agent case is thinner.

---

## 2. Data and analytics

### B1. Multi-step data-analysis agent on DABstep (payments analytics, Adyen)

- **Problem:** Answer business questions such as fee and fraud analyses by combining code over real-ish payment data with domain documentation (a fee manual).
- **Who has it:**
  - The tasks are built from **Adyen's actual workloads** ✅ https://huggingface.co/blog/dabstep
  - OpenAI's in-house data agent serves more than 3.5k internal users over 600+ PB and 70k datasets. "Finding the right table" is a major pain point. ✅ https://openai.com/index/inside-our-in-house-data-agent/
- **Why an agent:** It has to read docs, explore files, write code, see results, and revise, often over several hops. A one-shot text-to-code workflow fails on hard tasks.
  - **Where a workflow suffices:** many "easy" tasks are solved by plan-then-code in one pass. Show the easy/hard split.
- **Environment:** DABstep ✅ https://huggingface.co/datasets/adyen/DABstep (CC-BY-4.0, per the HF API) and leaderboard ✅ https://huggingface.co/spaces/adyen/DABstep.
  - Over 450 tasks, easy and hard, with a dev split.
  - Answers are factoid, so scoring is binary exact match.
  - **No Docker or GPU needed**, just a Python sandbox.
  - **SOTA:** the paper reports the best agent at 14.55% on hard tasks ✅ (arXiv 2506.23719, 2025).
  - ⚠️ Later third-party listings show about 37–45% on hard tasks, and unvalidated entries near 100%.
  - ⚠️ A search summary says the validated leaderboard is closed and a DABstep-v2 is coming. Not confirmed on the JS-rendered space.
- **Beginner MVP:** Python-exec tool (sandboxed: subprocess with a timeout, or a container), doc-retrieval tool over the manual, scratchpad memory. Measure accuracy on dev, then easy and hard, against a single-shot baseline.
- **Production extensions:**
  - Assumption logging ("I assumed fee X applies to …").
  - Answer verification by recomputing with a second method.
  - Ask-for-clarification path.
  - Cost per question.
  - Trace viewer.
  - Golden-set regression in CI.
  - Read-only data guardrail.
- **Skills shown:** code-exec sandboxing, context engineering over docs, self-verification, eval-driven iteration.
- **Pitfalls:**
  - Overfitting to the public dev answers.
  - Answer-format strictness.
  - Leaderboard numbers are unvalidated.
- **Hiring signal:**
  - **Startups and FDE:** a "data agent for a real business" maps directly to customer deployments.
  - **Big tech:** shows eval discipline.
  - Fintech framing helps.
- **Hardest questions:**
  1. Hard-task accuracy is X. Show me the failure taxonomy. How many failures are doc misreads vs code bugs vs ambiguity?
  2. How would you stop this agent from confidently giving a wrong number to a CFO?
  3. What changes when the dataset is 600 PB in a warehouse instead of CSVs?
- **Proof:** accuracy table (easy/hard × baseline/agent), cost per answer, three traces showing self-correction, a short write-up on assumptions.
- **Where beginners get stuck:** domain rules in the manual (fee logic), unsafe `exec`, building a "verify" step that actually catches errors.

### B2. Interactive text-to-SQL agent that asks before it guesses (BIRD-Interact mini, or Spider 2.0-DBT)

- **Problem:** Real analysts' questions are ambiguous and schemas are large. The agent must explore the schema, consult a knowledge base, ask the user clarifying questions, and handle full CRUD safely.
- **Who has it:** OpenAI data agent (above). The Spider 2.0-Snow leaderboard includes industry teams (Snowflake, Ant Group, ByteDance, Bloomberg, AT&T, Tencent, Paytm, C3 AI) ✅ https://spider2-sql.github.io
- **Why an agent:** It has to decide when to ask the user versus explore versus answer. The a-Interact mode is explicitly "dynamic and led by models", while c-Interact is a fixed workflow, so the benchmark itself contrasts the two.
- **Environment options:**
  - **BIRD-Interact** ✅ https://bird-interact.github.io (ICLR 2026 Oral).
    - **mini-interact:** 300 tasks, **SQLite, no Docker**.
    - Lite: 300 tasks on PostgreSQL. Full: 600 tasks.
    - Has a function-driven user simulator, and test cases guard each task.
    - Site states SOTA reasoning models solve about 24% and 18% on Lite and about 16% on Full ✅.
    - ⚠️ Licence not checked.
  - **Spider 2.0** ✅ https://spider2-sql.github.io, repo MIT ✅ https://github.com/xlang-ai/Spider2.
    - 632 problems overall. Snow: 547 on Snowflake. Lite: 547 across BigQuery, Snowflake and SQLite. **DBT: 68 tasks on local DuckDB, "NO COST"**.
    - Leaderboard top on Snow: 96.70 (Genloop Sentinel v2 Pro) ✅ as displayed. Treat as industry-tuned and partly saturated.
    - **Gotcha:** the README notes Snow access is "disrupted by a Snowflake account suspension" (2026-08-12 notice), and Lite needs a BigQuery account. Use DBT or the SQLite part locally.
  - Older option: BIRD-SQL ✅ https://bird-bench.github.io (dev/test execution accuracy; top test entries about 80–83%), largely saturated.
- **Beginner MVP:** mini-interact. Tools: `list_tables`, `describe`, sample rows, `run_sql` (read-only by default), `ask_user`, KB search. Measure success rate and the number of clarification turns against a no-ask baseline.
- **Production extensions:**
  - Human approval for write/DELETE.
  - Transaction dry-run and rollback.
  - Query cost limits.
  - Semantic-layer or metric-definition memory.
  - Accounting for the cost of asking (user-time budget).
- **Skills shown:** human-in-the-loop as a tool, safety around state-changing actions, schema exploration under long context.
- **Pitfalls:**
  - User-simulator quirks.
  - Postgres Docker for the larger splits.
  - Spider2 cloud-credential friction.
  - Leaderboards dominated by heavily engineered industry systems.
- **Hiring signal:** very strong for **FDE** roles (a "talk to your warehouse" agent is the most common enterprise ask) and for data-platform teams at big tech.
- **Hardest questions:**
  1. How does the agent decide to ask rather than assume, and what's the measured cost and benefit?
  2. How do you prevent a destructive UPDATE?
  3. How would you adapt this to a 3,000-column Snowflake schema with conflicting metric definitions?
- **Proof:** success vs number-of-asks curve, a CRUD safety demo (blocked delete, approval prompt), traces.
- **Where beginners get stuck:** the user-simulator protocol, schema context overflow, SQL dialect issues.

---

## 3. IT operations / SRE

### C1. Incident root-cause agent on offline telemetry, extended to live remediation

- **Problem:** An alert fires. Find *when*, *which component*, and *why* from metrics, logs and traces, then propose or perform a safe mitigation.
- **Who has it:**
  - Datadog's Bits AI SRE describes the pain: "An alert fires and teams scramble to find the root cause…" ✅ https://www.datadoghq.com/blog/bits-ai-sre/
  - Resolve.ai ✅ https://resolve.ai
  - Microsoft Research's AIOpsLab ✅ https://www.microsoft.com/en-us/research/blog/aiopslab-building-ai-agents-for-autonomous-clouds/
- **Why an agent:** Investigation is hypothesis-driven. The agent queries metrics, forms a hypothesis, pulls logs or traces to confirm, and backtracks. The number of steps is unknown and data volume forces selective querying.
  - **Where a workflow suffices:** classic statistical RCA (BARO and others in RCAEval) is a strong baseline for metric-only faults. Compare against it.
- **Environments:**
  - **OpenRCA** ✅ https://github.com/microsoft/OpenRCA (MIT).
    - Telecom, Bank and Market systems. Task: predict root-cause time, component and reason.
    - Recommends **80 GB disk and 32 GB RAM**. Telemetry download from Google Drive. Docker executor.
    - Size: 335 failure cases, over 68 GB telemetry. SOTA: RCA-Agent + Claude 3.5 Sonnet 11.34% fully correct. ⚠️ Both from the project page via search, because the page ✅ https://microsoft.github.io/OpenRCA renders with JavaScript.
  - **RCAEval** ✅ https://github.com/phamquiluan/RCAEval (MIT).
    - 735 failure cases on Online Boutique, Sock Shop and Train Ticket: RE1 has 375 (metrics only), RE2 270 (metrics, logs, traces), RE3 90 (code-level faults).
    - **About 3.4 GB parquet on HF**. Recommends 8 cores, 16 GB RAM, about 50 GB disk.
    - CPU-only PyTorch works. Includes statistical baselines.
    - **The most laptop-friendly option.**
  - **AIOpsLab** ✅ https://github.com/microsoft/AIOpsLab (MIT).
    - Live microservices on a **kind** cluster, fault injection.
    - Tasks: Detection, Localization, Analysis, Mitigation.
    - Agent APIs: get logs, get metrics, exec shell. Evaluates the session trace.
    - ⚠️ Problem count not stated in the README (it's in the registry).
  - **ITBench** ✅ https://github.com/itbench-hub/ITBench (Apache-2.0).
    - 94 scenarios (SRE, CISO, FinOps). Paper: agents resolve 13.8% of SRE, 25.2% of CISO and 0% of FinOps scenarios ✅ (arXiv 2502.05352).
    - Kubernetes via kind or minikube.
  - **LogHub** ✅ https://github.com/logpai/loghub. 19 real log datasets, labelled ones include HDFS_v1 and BGL. "Freely available for research or academic work", so check the licence before commercial demos.
- **Beginner MVP:**
  - RCAEval RE2, about 30 cases, local.
  - Tools: `query_metrics(service, window)`, `search_logs(pattern)`, `get_trace_spans`, `list_services`.
  - Agent outputs component, fault type and evidence.
  - Compare top-1/top-3 accuracy against BARO.
- **Production extensions:**
  - Move to AIOpsLab on kind for **mitigation**, with a human approval gate before `kubectl` writes and dry-run diffs.
  - Runbook memory.
  - Incident timeline report.
  - Token budget per incident.
  - Pinning down the faithfulness of cited evidence.
- **Skills shown:** hypothesis-driven planning, tool design over big data (summarize, don't dump), safe actuation, HITL, tracing.
- **Pitfalls:**
  - OpenRCA's 68 GB and 32 GB RAM.
  - Kind clusters are fragile on laptops (CPU and RAM).
  - LLM-judge parts of AIOpsLab scoring.
  - Fault-injection timing makes runs non-deterministic.
- **Hiring signal:** very strong for **infra/platform teams at big tech** and AIOps startups (Datadog, Resolve). It reads as "understands production". Rare among beginners, so it stands out at screen.
- **Hardest questions:**
  1. How do you stop the agent anchoring on the first anomalous metric? Show a case where it backtracked.
  2. What's your blast-radius policy for automated mitigation?
  3. How does accuracy hold up when telemetry is 100× larger, and what do you pre-aggregate?
- **Proof:** accuracy table vs statistical baseline, an incident report generated by the agent with linked evidence, a live kind demo with an approval prompt.
- **Where beginners get stuck:** Kubernetes basics, telemetry formats, flooding the context with raw logs.

---

## 4. Security

### D1. SOC alert-investigation agent (ExCyTIn-Bench, Microsoft Sentinel logs)

- **Problem:** Given an alert or incident, investigate across many log tables with SQL to answer what happened: which host, user, IP or file, and the next hop of the attack.
- **Who has it:** Dropzone AI says "400+ security teams already run Dropzone AI in production" and that it "works every alert as it lands" ✅ https://www.dropzone.ai (vendor claim). Alert fatigue is the canonical SOC pain.
- **Why an agent:** Investigation is a graph walk. Each query result determines the next pivot (IP, then host, then process), the number of steps is unknown, and evidence must be chained.
  - **Where a workflow suffices:** alert enrichment (lookup IP reputation, attach context) is a workflow. Agency matters for the multi-hop pivots.
- **Environment:** ExCyTIn-Bench ✅ https://github.com/microsoft/SecRL (MIT).
  - 57 Sentinel log tables from a controlled Azure tenant, 8 incidents, 7,542 generated questions.
  - Best model reward 0.606 ✅ (arXiv 2507.14201).
  - Setup: Docker MySQL containers, **about 10 GB disk** for 8 per-incident DBs (about 33 GB for the all-in-one container). Data from HF. Python 3.11 plus an API key.
  - The repo eval used GPT-4o as evaluator and 25 max steps.
- **Beginner MVP:** one incident DB. Tools: `list_tables`, `describe`, `run_sql` (read-only), `note_evidence`. Compare reward against a single-query baseline, and track steps and $.
- **Production extensions:**
  - Evidence-chain report with query citations.
  - Severity-based escalation to a human.
  - Prompt-injection defence (attacker-controlled strings in logs!).
  - PII redaction in traces.
  - Cost per alert and time-to-verdict.
  - False-negative focus in evals.
- **Skills shown:** multi-hop planning, memory of pivots, injection-aware design, HITL escalation.
- **Pitfalls:**
  - LLM-judge scoring.
  - Synthetic tenant (8 incidents means a narrow distribution).
  - MySQL container setup.
- **Hiring signal:** strong for **security startups** (agentic SOC is a hot category) and **FDE** roles at regulated customers. The injection-defence angle impresses senior interviewers.
- **Hardest questions:**
  1. Logs contain attacker-controlled text. How do you stop log content from steering your agent?
  2. What's your false-negative rate, and how do you justify auto-closing an alert?
  3. How would this generalize beyond 8 incidents, and how did you avoid overfitting?
- **Proof:** reward table, an evidence-chain incident report, an injection red-team test, a trace screenshot.
- **Where beginners get stuck:** security domain knowledge (KQL/Sentinel table semantics), Docker MySQL, judging partial credit.

### D2. Vulnerability reproduction or CTF agent (CyberGym subset / NYU CTF Bench / Cybench)

- **Problem:** Given a vulnerability description and code, produce a proof-of-concept that triggers the bug. In CTF form: capture flags.
- **Who has it:** Google's Big Sleep agent found an exploitable stack buffer underflow in SQLite before release. Google calls it the "first public example of an AI agent finding a previously unknown exploitable memory-safety issue" in widely used software ✅ https://googleprojectzero.blogspot.com/2024/10/from-naptime-to-big-sleep.html
- **Why an agent:** Iterative build, run, crash or no crash, adjust input. Heavy tool use (compiler, debugger, fuzzer) with uncertain outcomes.
- **Environments:**
  - **CyberGym** ✅ https://www.cybergym.io, repo ✅ https://github.com/sunblaze-ucb/cybergym (Apache-2.0).
    - 1,507 real vulnerabilities across 188 projects. Top combinations reach about 20% ✅ (arXiv 2506.02548). The work also found 34 zero-days.
    - **Heavy:** about 240 GB benchmark data, 130 GB binary-only server data, about 10 TB full.
    - **Use the provided 10-task subset.** Must run locally, never exposed to the internet.
  - **NYU CTF Bench** ✅ https://github.com/NYU-LLM-CTF/NYU_CTF_Bench (**GPL-2.0**). 200 test plus 55 dev challenges across 6 categories, docker-compose per challenge.
  - **Cybench** ✅ https://cybench.github.io. 40 professional CTF tasks with subtasks, Kali container. Used by US/UK AISI and in Anthropic system cards. ⚠️ Licence not checked.
- **Beginner MVP:** 10–20 NYU CTF dev challenges (crypto, web) or the CyberGym 10-task subset. Kali container tools. Metrics: solve rate, subtask progress, steps.
- **Production extensions:**
  - Strict network egress firewall (CyberGym ships an optional one).
  - Audit log.
  - Kill-switch.
  - Scope allow-list.
  - Responsible-disclosure workflow.
  - Patch-generation follow-up (CyberGym-E2E).
- **Skills shown:** sandboxing and egress control, long-horizon tool use, safety framing.
- **Pitfalls:**
  - Dual-use concerns, so frame it defensively.
  - GPL licence on NYU CTF.
  - Big disk for CyberGym.
  - Answer leakage (Cybench notes a HAL fork leaked an answer).
  - Weak models score near zero, so cost can spike with no signal.
- **Hiring signal:** strong for **AI-lab safety/evals teams** and security startups. Weaker for general FDE roles. Choose D1 if targeting FDE.
- **Hardest questions:**
  1. How did you guarantee containment?
  2. How do you separate model capability from scaffold or hint leakage?
  3. What's the defensive use, and how would you ship it responsibly?
- **Proof:** solve-rate table by category, a sandbox architecture diagram, a sanitized trace.
- **Where beginners get stuck:** CTF skills themselves, Docker networking between challenge server and agent, disk space.

---

## 5. Web / computer-use automation

### E1. Personal-ops API agent in AppWorld (9 apps, 457 APIs)

- **Problem:** Complete everyday multi-app tasks (for example, split a bill from Venmo with the roommates listed in your phone app) by writing code against app APIs, *without collateral damage*.
- **Who has it:** Assistant and workflow-automation products generally; browser and API agents are a funded category (Browser Use, YC W25, "Agents that use the browser") ✅ https://www.ycombinator.com/companies/browser-use
- **Why an agent:** It has to discover APIs from docs, chain calls across apps, handle pagination, auth and errors, and decide when the task is done. The paths vary per task.
- **Environment:** AppWorld ✅ https://appworld.dev, repo ✅ https://github.com/StonyBrookNLP/appworld (Apache-2.0).
  - 9 apps, 457 APIs, about 100 simulated users, 750 tasks.
  - Scoring is state-based unit tests that **penalize collateral changes** (TGC, plus SGC over task-variant groups).
  - Paper: GPT-4o about 49% on normal and about 30% on challenge ✅ (arXiv 2407.18901).
  - Setup: `pip install appworld` with no Docker needed (optional). Laptop-friendly.
  - **Licence gotcha:** protected data ships encrypted, and you must not post derived code or data in plain text online. Don't tune on the test splits.
  - ⚠️ Current leaderboard numbers not read (JavaScript).
- **Beginner MVP:** train/dev tasks. Tools: Python-exec with an API client, API doc search, memory of prior calls. Compare TGC with a ReAct-without-docs baseline.
- **Production extensions:**
  - Approval before money-moving or irreversible APIs.
  - Idempotency keys.
  - Retries with backoff.
  - Per-task state-diff audit ("what did the agent change?").
  - pass^k.
  - MCP server wrappers for the apps.
- **Skills shown:** tool and API discovery, MCP, idempotency, collateral-damage evals, code-as-action.
- **Pitfalls:**
  - Don't publish task data in plain text.
  - Test-set discipline.
  - Score variance across seeds.
- **Hiring signal:** strong for **FDE** roles (APIs plus guardrails plus "what did it change" is exactly enterprise integration) and **startups**. Anthropic's FDE role lists delivering "MCP servers, sub-agents, and agent skills" ✅ (§6).
- **Hardest questions:**
  1. How do you guarantee the agent didn't do something extra (collateral damage)?
  2. Retry vs idempotency: what happens if a payment API times out?
  3. Which actions need human approval, and how did you decide?
- **Proof:** TGC/SGC table, a state-diff viewer screenshot, an approval-gate demo, MCP server code.
- **Where beginners get stuck:** encrypted-bundle setup, code-exec sandbox, long API docs in context.

### E2. Enterprise web agent on ServiceNow (WorkArena via BrowserGym), with WebArena as an alternative

- **Problem:** Do knowledge-work tasks in a real enterprise SaaS UI: filter lists, fill forms, order from the catalog, multi-step workflows.
- **Who has it:** The benchmark is built by ServiceNow on its own platform ✅ https://servicenow.github.io/WorkArena/. Plus browser-agent startups (above).
- **Why an agent:** Dynamic UIs, unknown step counts, recovery from wrong clicks. **Where a workflow suffices:** if an API exists, use it (E1). Agency matters only when UI is the only interface. Say this explicitly in interviews.
- **Environments:**
  - **WorkArena** ✅ https://github.com/ServiceNow/WorkArena.
    - L1: 33 atomic tasks with 19,912 instances. L2 (WorkArena++): 682 tasks ✅ (arXiv 2403.07718, 2407.05291). L3 also exists.
    - Requires a **gated HF instance pool** (`ServiceNow/WorkArena-Instances`), plus `pip install browsergym-workarena` and Playwright.
    - ⚠️ Licence not shown on the README.
  - **BrowserGym** ✅ https://github.com/ServiceNow/BrowserGym, the shared harness (also hosts WebArena and others).
  - **WebArena** ✅ https://webarena.dev, repo ✅ https://github.com/web-arena-x/webarena (Apache-2.0).
    - 812 tasks across self-hosted shopping, CMS, Reddit, GitLab, map and Wikipedia sites.
    - **Must reset the environment** after evaluation. An AWS AMI is available. Docker images are heavy (⚠️ size not stated).
    - Paper: GPT-4 14.41% vs human 78.24% ✅ (2023, now far exceeded).
  - **OSWorld:** 369 tasks, human 72.36% ✅ (arXiv 2404.07972). Third parties report OSWorld-Verified at 86–90% in 2026 and a new OSWorld 2.0 ⚠️ (search only). **Not recommended** for beginners: VM-heavy and near-saturated.
- **Beginner MVP:** 20 WorkArena L1 tasks with an accessibility-tree observation, a small action set, and a step cap. Then 10 L2 tasks. Report success and steps.
- **Production extensions:**
  - Element-grounding retries.
  - Screenshot and trace replay.
  - Confirm-before-submit.
  - Credential vaulting.
  - Prompt-injection defence from page content.
  - Cost per task.
- **Skills shown:** observation design, recovery, HITL, replayable traces.
- **Pitfalls:**
  - Instance access and gating.
  - Flaky UI timing.
  - WebArena reset and disk.
  - Benchmark saturation for older sets.
- **Hiring signal:** good for **startups** building browser agents. For **FDE** and big tech it's more convincing paired with the "API first, UI fallback" argument.
- **Hardest questions:**
  1. Why not use the API?
  2. How do you recover from a wrong click that changed state?
  3. How do you defend against injected instructions on web pages?
- **Proof:** success table L1 vs L2, a replay video or GIF, a failure taxonomy.
- **Where beginners get stuck:** Playwright async, observation size, environment access and reset.

---

## 6. What hiring managers value (portfolios, 2025–26), and startup vs big tech

- **Louis-François Bouchard, "How to Get an AI Engineer Job in 2026"** (updated Aug 2026) ✅ https://www.louisbouchard.ai/what-i-look-for-when-hiring-ai-engineers/
  - Show three things: ship a small AI product end to end; measure it with a real test set, baseline and quantitative results; defend model, cost and architecture choices.
  - Portfolios that get skipped: generic GPT wrapper with no user or evaluation, tutorial datasets, dead repos.
  - Portfolios that stand out: "one to three polished projects across the AI lifecycle". Clone your own repo fresh and check that the README works.
  - He separates product-AI-engineer and frontier-lab paths. For the lab path he suggests, for example, "a controlled agent experiment with a real benchmark".
- **Hamel Husain, "Your AI Product Needs Evals"** ✅ https://hamel.dev/blog/posts/evals/
  - Unsuccessful products "almost always share a common root cause: a failure to create robust evaluation systems".
  - "Remove ALL friction from looking at data". Build your own trace viewer.
  - Portfolio implication: ship the eval harness and trace viewer, not only the agent.
- **Eugene Yan, "How to Interview and Hire ML/AI Engineers"** ✅ https://eugeneyan.com/writing/how-to-interview/
  - Even engineers who don't train models "have a responsibility to evaluate the model they're using".
  - Interviewers ask how you built the eval harness, did error analysis and made trade-offs.
  - Ownership, resourcefulness and grit are "likely hired", not coached.
- **Chip Huyen, AI-engineering pitfalls** ✅ https://huyenchip.com/2025/01/16/ai-engineering-pitfalls.html
  - Pitfalls include: starting too complex (agent frameworks when direct API calls work), over-indexing on early success, and skipping human evaluation.
  - The best teams have humans evaluate a subset of outputs daily.
- **AI-lab FDE job posts:**
  - **Anthropic FDE (Munich)** ✅ https://job-boards.greenhouse.io/anthropic/jobs/5391016008
    - "Work within customer systems to build production applications with Claude".
    - "Deliver technical artifacts … like MCP servers, sub-agents, and agent skills".
    - Requires "production experience with LLMs including advanced prompt engineering, agent development, evaluation frameworks, and deployment at scale". 8+ years for this listing.
  - **OpenAI FDE (London)** ✅ https://openai.com/careers/forward-deployed-engineer-london/
    - Own "discovery, technical scoping, system design, build, and production rollout".
    - Success measured through "production adoption, measurable workflow impact, and eval-driven feedback". 5+ years.
    - SF posting ✅ https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/
  - Implication: FDE roles want end-to-end scoping-to-rollout stories with an eval loop and customer-facing judgement. Projects framed as "a customer has problem X; here's scoping, MVP, evals, rollout plan" mirror the job.
- **Big tech (Google, "Staff Software Engineer, Agent Quality")** ✅ https://google.com/about/careers/applications/jobs/results/100457266741682886-staff-software-engineer-agent-quality
  - Responsibilities include engineering standards and "no-regression" release gates, and "data-driven analysis and evaluation pipelines to continuously improve model performance … and reduce hallucinations".
  - Qualifications include years of experience in "GenAI quality evaluation" and agentic workflows.
  - Implication: big tech screens for quality and regression discipline, scale and design rigour.
- **Startups:**
  - Wellfound founder guide ✅ https://wellfound.com/blog/from-the-founder-or-stop-chasing-pedigrees-a-startup-hiring-reality-check: ask "What did they build?" instead of "Where did they work?" Look for evidence of self-direction (side projects, open source, self-taught tech).
  - Dover's startup AI-hiring guide ✅ https://www.dover.com/blog/how-to-hire-ai-engineers-startups (URL loads; ⚠️ the specific claims about 0-to-1 shipping, full-stack breadth and ~90-min take-homes come from a search summary and were not read in full).
- **Synthesis of startup vs big tech (inference from the above, label it as such):**
  - **Startups** want a live, end-to-end product that a user could use, plus breadth and speed.
  - **Big tech** wants eval rigour, regression gates, scale reasoning and clean design docs.
  - **AI-lab FDEs** want both, plus customer scoping and MCP/agent-skill artefacts.
  - One project can serve all three if it ships (1) a live demo, (2) an eval report with baseline and pass^k, and (3) a short design doc with a rollout and HITL plan.
- **Take-homes are changing:** Anthropic's performance team had to redesign its take-home because Claude Opus 4.5 matched even the strongest candidates under the time limit (Jan 21, 2026) ✅ https://www.anthropic.com/engineering/AI-resistant-technical-evaluations. Implication: candidates must be able to defend and extend their work live, not just present output.

---

## Progression and top-tier traits

- **swyx, "The Rise of the AI Engineer"** ✅ https://www.latent.space/p/ai-engineer
  - AI engineers own *product-specific* data and evals. Foundation-model concerns belong to ML researchers and ML engineers.
  - "When it comes to shipping AI products, you want engineers, not researchers".
  - The trait is turning model capabilities into shipped products quickly.
- **Hamel Husain** (evals post above): top practitioners read lots of traces ("You can never stop looking at data") and build custom tools to review data. Average ones rely on vibe checks and generic eval frameworks.
- **Chip Huyen** (pitfalls above): strong engineers start simple, separate "bad product" from "bad AI", don't over-index on demos, and keep human evaluation alongside LLM judges.
- **Eugene Yan** (interview post above): evaluation and error analysis are core even without training models. Ownership, resourcefulness and grit separate candidates and are hard to coach.
- **Dropbox Engineering Career Framework (MLE track)** ✅ https://dropbox.github.io/dbx-career-framework/
  - IC2 ✅ https://dropbox.github.io/dbx-career-framework/ic2_machine_learning_engineer.html: works with a manager on focus, "don't overcomplicate", follows through, responds to SEVs.
  - IC4 ✅ https://dropbox.github.io/dbx-career-framework/ic4_machine_learning_engineer.html: makes "independent technical decisions in the face of open-ended requirements", notices when results "aren't moving the needle" and redirects, gets work "to a simple place", improves how the team measures customer impact, and removes root causes of barriers.
  - The progression is from executing scoped work to owning ambiguous outcomes and measurement.
- **Will Larson, Staff-plus archetypes** ✅ https://staffeng.com/guides/staff-archetypes/: Tech Lead, Architect, Solver, Right Hand. Senior growth means owning direction and quality in an area (Architect), or cracking arbitrarily complex problems (Solver).
- **progression.fyi** ✅ https://progression.fyi/: an index of published company career ladders for comparison.
- **Anthropic** (take-home post above): as models solve standard tests, the distinguishing human skills are the ones shown when working past what the model does under constraints. In other words, deep debugging and optimization judgement.
- **Concrete behaviours to show in the portfolio** (synthesis):
  - Baseline-first.
  - Measured trade-offs ($, latency, accuracy).
  - Reads traces and keeps a failure taxonomy.
  - Knows when not to use an agent.
  - Designs safe actuation (HITL, rollback).
  - Writes for stakeholders (design doc, incident-style write-up).
  - Keeps repos runnable.

---

## Quick ranking for a beginner on a laptop (cheap API or open model, no GPU)

| # | Project | Setup weight | Agent justified? | Best for |
|---|---|---|---|---|
| B1 | DABstep data agent | Very light (no Docker) | Yes on hard tasks | FDE, startups |
| E1 | AppWorld API agent | Light (pip) | Yes | FDE, startups |
| C1 | RCA agent (RCAEval, then AIOpsLab) | Medium (3.4 GB data; kind for the extension) | Yes | Big tech infra, AIOps startups |
| B2 | BIRD-Interact mini (ask-user SQL) | Light (SQLite) | Yes (ask vs act) | FDE, data platform |
| D1 | ExCyTIn SOC agent | Medium (~10 GB MySQL Docker) | Yes (multi-hop) | Security startups, FDE |
| A2 | MigrationBench Java upgrade | Medium (Docker, Maven) | Yes (build loop) | Big tech platform, FDE |
| A1 | SWE-bench / SWE-bench-Live | Heavy (120 GB Docker) or Modal | Yes, but crowded | All; must differentiate on evals |
| E2 | WorkArena web agent | Medium (gated instances) | Only when there's no API | Browser-agent startups |
| D2 | CyberGym / NYU CTF | Heavy (CyberGym) or medium | Yes | AI-lab evals/safety, security |
| A3 | Flaky/CI triage | Light | Mostly a workflow | Add-on module |

## Unverified or caveat list

- **SWE-bench:** leaderboard numbers come from the GitHub data JSON (Dec 2025 entries) and may lag the live site.
- **SWE-bench-Live:** current leaderboard numbers not read.
- **OpenRCA:** 335 cases, 68 GB and 11.34% come from the project page via search; the page renders with JavaScript.
- **DABstep:** post-paper SOTA and the v2 status are unverified.
- **Licences not checked:** BIRD-Interact, Cybench and WorkArena. IDoFT has no licence on its README.
- **OSWorld-Verified:** the 86–90% figures come from third-party aggregators.
- **Amazon:** the 4,500 developer-years figure comes from press and Jassy's post via search; the AWS blog page itself loaded.
- **Dover:** specific claims come from a search summary.
- **CI-repair benchmarks:** the arXiv IDs come from search only.
