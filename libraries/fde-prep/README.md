# AI Engineering & FDE Prep Library

**Learn AI engineering from first principles to production, and prepare for AI engineer and Forward Deployed Engineer (FDE) interviews.** It's written for a motivated beginner aiming for the top 0.01%. It starts from zero (what a loss function is), goes as deep as KV-cache maths, prompt-injection defences and eval statistics, and finishes with real projects you build and talk about in interviews.

**Open the site:** https://jay-0249.github.io/learning-engineering/fde-prep/. It's installable as an app and works offline.

---

## The bird's-eye view

| What | How many | What it's for |
|---|---|---|
| 📓 **Deep notebooks** | 26 | Understanding: every topic from a plain-English primer to expert depth, with exercises and answers |
| 🛠️ **Guided labs** | 8 | Doing: real projects you build step by step, with tested reference code and real measured results |
| 🎞️ **Concepts in Motion** | 23 animations | Seeing: step-through animations of the ideas that are hard to picture |
| 🃏 **Flash revision** | ~2,400 cards | Remembering: spaced-repetition drills for concepts, terms, interview questions and exercises |
| 🖼️ **The deck** | 105 slides | Overview: the one-week crash course, chapter by chapter, with exercises |
| 🧭 **Portfolio & growth path** | 13 projects, L0–L5 | Getting hired: agent projects worth showing, a coach's playbook, and a novice → top-0.01% path |

**The idea in one line:** each topic is taught four ways. **Read** it, **see** it, **build** it, **recall** it. Use whichever you need today.

---

## What's covered

### 1 · AI engineering foundations
- **From ML to AI:** the learning loop, loss, gradient descent and backprop, overfitting, metrics that don't lie, and how deep learning became generative AI.
- **Language models & transformers:** tokenisation, embeddings, attention worked by hand, the transformer block, counting parameters, mixture of experts, scaling laws and post-training.
- **LLM inference:**
  - **mechanics:** prefill vs decode, KV-cache sizing, batching and PagedAttention;
  - **speed tricks:** speculative decoding, quantisation;
  - **operations:** hardware and serving engines.
- **Foundations & cost:** models, pricing, hosting, self-hosting economics, napkin maths and FinOps.
- **Statistics & experiments:** error bars on evals, power, paired tests, pass@k vs pass^k, A/B tests.
- **Fine-tuning in practice:**
  - **when to tune:** and when not to;
  - **methods:** LoRA, QLoRA, DPO and RL;
  - **data and memory maths;**
  - **evaluation and serving.**

### 2 · Building agents
- **Building agents:** loops, tools, harnesses, patterns, and when *not* to build an agent.
- **Orchestration:** topologies, failure modes, state, and how to pick a framework.
- **LangGraph, LangChain, Google ADK:** each framework component by component, checked against current versions.

### 3 · Memory, RAG and context
- **Memory & RAG concepts:** chunking, embeddings, retrieval, reranking, memory types, context engineering.
- **Memory & RAG flows:** eleven production flows with components, numbers, options and trade-offs.

### 4 · Production quality
- **Evals:** eval sets, graders, LLM judges, agent evals and tooling.
- **Observability:** tracing, the OpenTelemetry GenAI conventions, metrics and SLOs.
- **Reliability:** retries, fallbacks, capacity, incidents and safe rollout.
- **Security:** prompt injection, the lethal trifecta, guardrails and governance.

### 5 · Shipping and tools
- **Claude Code & AI coding tools:**
  - **Claude Code** from setup to expert: skills, subagents, hooks, MCP, plugins, CI.
  - **The other tools:** Codex, Cursor, Copilot and open-source agents.
  - **Any-model setups and cost control.**
- **Coding rounds:** current interview formats, LLM-app Python, algorithms, take-homes and debugging.
- **Data engineering for AI:**
  - **pipelines and quality:** contracts, lineage;
  - **documents and privacy:** document parsing, PII, permission-aware retrieval;
  - **labelling.**
- **AI product & UX:** designing for errors, human review, trust, pricing and metrics.

### 6 · The FDE role
- **FDE interview notes:** the role, the interview loops, every round with a framework, and a two-week plan.
- **FDE soft skills:** discovery, trust, stakeholders, scoping, negotiation and executive writing.
- **Field guide:** product archetypes (voice, image, video, code, support) and how each is evaluated.
- **Case-study curriculum:** real deployments, re-checked against independent evidence.

---

## How it's built

- **Layered depth.** Every notebook opens with **◎ Start here**, a plain-English primer that defines every term. Expert detail sits in folded **"Go deeper"** panels: exact formulas, real trade-offs, misconceptions, and an interview question with an answer.
- **Exercises across industries.** Every notebook ends with **✎ Exercises** set in healthcare, finance, retail, logistics and more, each with a "how to think" trail as well as the answer.
- **Checked, not guessed.** Numbers are worked out in Python. Claims are checked against primary sources: papers, official docs, model configs, vulnerability databases. Vendor claims are re-checked against independent evidence, and anything unconfirmed is labelled as such.
- **Labs with real runs.** Every lab result came from actually running the code: the costs, latencies, scores and bugs hit along the way. Things that couldn't be run, such as GPU training or paid platforms, are stated plainly.
- **Linked together.** Notebook sections link to the matching animation ("▶ Watch it move"), the hub links everything, and each lab has a slide in the deck.

---

## The labs

Each lab is a real project with step-by-step instructions:
- **What and why:** what you're about to do and why it matters.
- **The commands.**
- **How to check it worked.**
- **Expert notes and "if you're stuck" hints.**

The reference code is in [`labs/`](labs/).

| Lab | You build | A result worth quoting |
|---|---|---|
| [Claude Code](labs/triagedesk/) | A triage service with hooks, skills, subagents, MCP, a team plugin and CI | A reviewer subagent caught a planted bug in a real headless run |
| [LangGraph agent](labs/agent/) | A parcel-exception agent with human approval and crash-safe writes | pass@1 0.98 but pass^5 0.91: consistency is the real test |
| [RAG](labs/rag/) | Help-centre RAG over 49 messy documents with traps | Hybrid search + rerank: right passage first 88% of the time; query rewriting made things *worse* |
| [Evals](labs/evals/) | An eval suite for a GP-practice inbox triage feature | Prompt v1 → v2: 19% → 93%; the judge, validated against human labels, reached κ 0.75 |
| [Observability](labs/obs/) | Tracing, cost tracking and SLO alerts for a freight assistant | Tail sampling kept all 212 failures; 10% head sampling kept 14 |
| [AI security](labs/sec/) | Red-teaming an email and docs agent with 50 injection attacks | Defences stacked cut attack success from 44% to 4% against a worst-case model |
| [Inference serving](labs/inf/) | Load testing and capacity planning for a local model | Temperature 0 gave 3 different answers to 6 identical concurrent requests |
| [Fine-tuning](labs/ft/) | LoRA on a 135M model on a laptop CPU for strict JSON | F1 0.51 → 0.92, but the API was still cheaper below ~708k messages/month |

The labs run on a laptop, on a budget of cents. A shared adapter ([`labs/shared/llm_adapter.py`](labs/shared/llm_adapter.py)) talks to the Claude CLI, the Anthropic API or any OpenAI-compatible endpoint, including local open-weight models.

---

## How to use it

**New to AI?** Start with **From ML to AI** → **Transformers** → **Inference**. Watch the matching animations as you go, then do the **RAG lab** and the **Claude Code lab**.

**Interview in a week?** Follow **the deck** day by day. Do each chapter's exercises before reading the answers. Drill **flash revision** for 15 minutes a day, then read the **FDE interview notes** and do a mock round from **Coding rounds**.

**Aiming for FDE roles?**
1. Read the **FDE notes** and **FDE soft skills**.
2. Pick 2 projects from **Portfolio projects** and build them to the "Credible" rung.
3. Practise each project's 60-second pitch and its 3 hardest questions.

**Revising?** Use the **flash revision** decks:
- **Concepts:** 128 cards from the animations.
- **Notebooks:** ~2,300 cards of terms, interview questions and exercises.

Missed cards come back sooner, and progress is saved on your device.

**Want depth on one topic?** Open the notebook and read the primer, then the sections. Open "Go deeper" where it matters, then do the exercises cold.

---

## Portfolio projects & growth path

**13 agent projects on real problems with real data,** chosen because an agent is genuinely warranted:
- **Engineering work:** fixing GitHub issues, Java migrations, incident root cause, security-alert triage.
- **Business workflows:** invoice matching, SEC filings, healthcare prior authorisation, contract review, research reproduction.

Each project comes with:
- **the plan:** a build ladder (MVP → Credible → Production);
- **evidence for reviewers:** a proof pack;
- **for your CV:** resume bullets;
- **for interviews:** an interview pack.

Alongside the projects:
- a coach's playbook;
- an **L0 → L5 growth path** with a skills matrix;
- a self-assessment;
- a research note on what each level looks like in real career ladders and job postings.

---

## Honest limits

- **Dates.** Written and checked in November 2026. This field changes monthly, so re-check prices, model names and plan limits before quoting them.
- **No GPU.** GPU, QLoRA and managed fine-tuning are documented in the labs but weren't run, because there was no GPU.
- **Content and style.** The content is thorough, but its *explanation* style is being reworked by the [Learning Engine](../../engine/), which learns from the best explainers. Expect pages to get crisper, more visual and less text-heavy over time.

---

## Repo map

```
libraries/fde-prep/
  src/notes/       notebooks, labs and hub pages (source of the site)
  src/concepts/    Concepts in Motion: animations, flash drills, card builders
  src/deck/        the 105-slide deck
  src/portfolio*/  portfolio notebook sources and generators
  src/scripts/     build and injection scripts
  labs/            reference code for the 8 labs
  STATE.md         how everything was made, and what's next
```

Rebuild the site with `python3 tools/build_site.py` from the repo root.
