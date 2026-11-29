from common import *
# NOTE: strings passed through % formatting must write a literal percent as %%.

P9 = dict(
id="p9", title="SEC-filing analyst agent with verified calculations",
area="Finance", level="L2 (L3 with fresh-filing contamination checks)", time="~4 weeks to Credible at 10–15 h/week",
roles="fintech and AI-for-finance startups (Hebbia-style), big-tech applied-AI teams (eval rigour), FDE with financial-services customers",
plain="""In plain words: an analyst asks “what was the FY23 operating-cash-flow margin, and why did it change?” The answer is in a company’s annual (10-K) or quarterly (10-Q) report on EDGAR, the US regulator’s filing system. The agent must find the right filing and period, locate the table, compute correctly and cross-check. Like a research assistant who must show which page and cell every number came from.""",
problem=ul([
 "Banks, hedge funds and private equity do this daily; the Vals Finance Agent benchmark was built with practitioners from those firms (arXiv 2508.00828).",
 "Single-document retrieval is not enough: in the FinanceBench paper, GPT-4-Turbo with retrieval “incorrectly answered or refused… 81%%” of questions (%s)." % L("https://arxiv.org/abs/2311.11944", "arXiv 2311.11944"),
]),
why="""<p><b>Agency earns its keep</b> because the route is uncertain: search EDGAR, choose the filing and period, find the table, compute, then cross-check against structured data.</p><p><b>Where a workflow is enough:</b> if the question always names the company, filing and metric, a fixed retrieve-then-compute pipeline with an XBRL lookup may match the agent at a fraction of the cost. Measure it.</p>""",
env=[
 ("Environment", "%s open sample; %s (harness provides Google Search, EDGAR, an HTML parser and retrieval; %s); %s (free, keyless; send a User-Agent with a generic contact)" % (L("https://huggingface.co/datasets/PatronusAI/financebench", "FinanceBench"), L("https://arxiv.org/abs/2508.00828", "Vals Finance Agent Benchmark"), L("https://www.vals.ai/benchmarks/finance_agent", "leaderboard"), L("https://www.sec.gov/edgar/sec-api-documentation", "SEC EDGAR APIs"))),
 ("Licence", "FinanceBench cc-by-nc-4.0 (non-commercial: fine for a portfolio, not a product); Vals splits are part public, part licensable"),
 ("Size", "FinanceBench: 10,231 questions, open sample 150. Vals: 537 expert questions in 9 categories; 50 public validation, 150 licensable, 337 private test."),
 ("What’s scored", "Your scorer: exact or tolerance numeric match, plus an LLM judge for text answers"),
 ("Best reported score", "Vals paper: o3 at 46.8% and $3.79 per query. Vals v1.1 leaderboard (updated 4 Jun 2026): top 64.37%."),
 ("Setup cost", "Light: Python, HTTP, a calculator sandbox. ⚠️ EDGAR rate limit about 10 requests/s is unverified in this pass; be polite and cache."),
],
ladder=[
 ("MVP (weeks 1–2).", "Agent with <code>edgar_search</code>, <code>get_filing_section</code>, <code>xbrl_companyfacts</code> and a Python calculator sandbox; run the 150 FinanceBench open questions and the 50 Vals public ones.", "you report accuracy for RAG-only vs agent on the same questions with a documented tolerance rule."),
 ("Credible (weeks 3–4).", "Add an XBRL cross-check configuration; repeated runs; traces; cost per answer; error taxonomy (wrong filing, wrong period, table misread, arithmetic, restatement); 20–30 fresh 2026 filings with your own questions as a contamination check.", "the table compares RAG-only, agent and agent + XBRL check, including fresh-filing accuracy and cost per query."),
 ("Production-grade (stretch).", "Citations down to the table cell, abstain when evidence conflicts, caching, a regression eval set in CI.", "every number in a demo answer links to its source cell, and a conflicting-evidence case produces an abstention, not a guess."),
],
proof=["Leaderboard-style table of your configurations, alongside the published 46.8% and 64.37% reference points (with caveats on splits)", "Cost per query table", "Error taxonomy with annotated traces", "Demo of cell-level citations; architecture diagram; “what I’d do next”"],
stuck=[
 ("Parsing HTML filings.", "“Do you need the whole document, or a tool that returns one section or table?”"),
 ("XBRL concept mapping (which tag is “operating cash flow”?).", "“Look up three companies’ facts by hand. Do they use the same concept names?”"),
 ("Tolerance rules for numeric match.", "“Is 12.3% vs 12.31% right? Write the rule down before you see the results.”"),
 ("Contamination: old 10-Ks are in pretraining data.", "“Which questions could the model answer without any tools? Try it.”"),
],
bullets=[
 "Built an SEC-filing analyst agent (EDGAR search, section retrieval, XBRL facts, calculator sandbox); [X]% on [N] FinanceBench/Vals public questions vs [Y]% RAG-only, at $[C] per query.",
 "Added XBRL cross-checks and cell-level citations; numeric errors fell [R]%; on [M] post-cutoff 2026 filings accuracy was [Z]%, showing [contamination gap].",
],
pitch="""Financial analysts need numbers they can trust, with the source. I built an agent that searches EDGAR, picks the right filing and period, finds the table, computes in a sandbox and cross-checks against the structured XBRL facts companies file. On the public FinanceBench and Vals questions it scored [X]% vs [Y]% for plain retrieval, at $[C] a query; for reference the Vals paper’s best was 46.8%, on a different split. Because old filings are in training data, I also wrote questions on fresh 2026 filings, where it scored [Z]%. Every number links to its source cell.""",
qas=[
 ("How do you know a number is right when the filing restates it?",
  ["Which filing is the source of truth for a period?", "Can two sources disagree legitimately?"],
  "Prefer the latest filing covering the period, cross-check XBRL facts, flag restatements explicitly, and abstain or present both when they conflict."),
 ("Agent vs long-context model with the whole 10-K: cost and accuracy?",
  ["Measure, don’t argue.", "What does each cost per query, and where does each fail?"],
  "Run both on the same questions; report accuracy, $ and latency. Long context may win for single-document questions; the agent wins when it must choose filings or compute across periods."),
 ("How do you handle contamination?",
  ["Could the model answer without tools?", "What data is truly new?"],
  "A no-tools ablation, fresh post-cutoff filings with your own questions, and reporting both numbers side by side.",
  "Assuming benchmark accuracy reflects real-world accuracy."),
],
design=("regulated: an investment bank wants it for 2,000 analysts with an audit trail.",
 ["Citations and audit.", "Cost at volume.", "What can’t leave the firm?"],
 "Cell-level provenance stored with every answer, caching of filings and facts, a model router (cheap model for retrieval, strong for reasoning), in-tenant deployment for client questions, a regression eval gate, and an abstention policy."),
signal=["a credible AI-for-finance product with a clear accuracy story.", "contamination checks and a regression set show eval rigour.", "citations and abstention are what regulated customers ask for first."],
library=[nb("Memory &amp; RAG concepts"), nb("Memory &amp; RAG flows"), lab("RAG lab"), nb("Evals"), anim("rag"), anim("llm-judge")],
deeper=[
 "<b>Selective accuracy.</b> With abstention, report coverage (share answered) and accuracy on answered questions together; a system that abstains on everything hard looks perfect on accuracy alone.",
 "<b>Judge reliability for text answers.</b> Validate the LLM judge on 30 hand-graded answers and report agreement (e.g. Cohen’s κ) before using it to compare configurations.",
 "<b>Split mismatch.</b> The 46.8% (paper) and 64.37% (v1.1 leaderboard) figures are on Vals’ own splits; your 50 public questions are a different sample. Present them as reference points, not as a head-to-head.",
 "<b>Numeric tolerance is a modelling choice.</b> Relative tolerance (e.g. 0.5%) suits large values; absolute tolerance suits percentages. Fix the rule in advance and publish it.",
],
)

P10 = dict(
id="p10", title="Policy-bound customer-ops agent, reliability first (τ²-bench)",
area="Customer &amp; health ops", level="L2 (L3 with a rigorous pass^k study)", time="~4 weeks to Credible at 10–15 h/week (budget for simulator API costs)",
roles="AI-lab FDE and agent platforms (Sierra, Decagon, Intercom), big tech and AI labs (benchmark is cited in model cards), support-tech startups",
plain="""In plain words: a customer wants a refund or a flight change. The agent must follow written policy (refund windows, fare rules), call tools that change the booking database, refuse what policy forbids, and in telecom walk the customer through steps on their own phone. The benchmark’s user is another LLM playing the customer. <b>The key fact:</b> agents that succeed once often fail when you run them again, so this project is about <b>reliability</b>, measured by pass^k.""",
problem=ul([
 "Customer support is the biggest agent category outside coding: $2.7B in Menlo 2026, up 4.3×, because “support playbooks document the steps and resolutions define success” (%s)." % L("https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf", "Menlo Ventures"),
 "It is the top primary use case (26.5%%) in LangChain’s survey, where quality is the top blocker (%s)." % L("https://langchain.com/state-of-agent-engineering", "LangChain"),
 "Sierra and Decagon embed forward-deployed engineers “to design procedures, connect systems, and codify workflows” (Menlo): this project mirrors that job.",
]),
why="""<p><b>Agency earns its keep</b> because conversations are multi-turn with incomplete information, tools change database state, some requests must be refused, and in telecom the user controls part of the state (“dual control”). A fixed flow breaks on the variety.</p><p><b>Where a workflow is enough:</b> high-volume, single-intent requests (order status, password reset) should be scripted flows; route the rest to the agent.</p>""",
env=[
 ("Environment", "%s (%s; %s)" % (L("https://github.com/sierra-research/tau2-bench", "τ²-bench"), L("https://arxiv.org/abs/2506.07982", "paper"), L("https://taubench.com", "leaderboard"))),
 ("Licence", "MIT"),
 ("Size", "Domains: airline, retail, telecom, plus newer banking_knowledge (τ³). text-v1 freezes 50 tasks per domain."),
 ("What’s scored", "Final database state vs goal state. pass^k (from %s) = the chance that all k independent trials of a task succeed." % L("https://arxiv.org/abs/2406.12045", "τ-bench")),
 ("Best reported score", "Sierra standard runs, GPT-5.2 user simulator: Claude Opus 4.5 airline 84.0, retail 79.6, telecom 92.3 pass^1, <b>retail pass^4 51.8</b>; GPT-5.2 retail pass^1 81.6, pass^4 51.8; Qwen3.5-397B-A17B (open weights) retail 84.4, pass^4 59.7."),
 ("Setup cost", "Light: <code>uv sync</code>, then <code>tau2 run --domain airline ...</code>; Python 3.12–3.13; API keys for both the agent and the user simulator. Simulator cost adds up across k trials."),
],
envnote="Our read of the table: pass^4 is far below pass^1 for every model. Reliability, not peak score, is the unsolved part, and telecom is near ceiling for frontier models, so show gains on pass^k or with cheap models.",
ladder=[
 ("MVP (weeks 1–2).", "Run a cheap open model (e.g. Qwen or GLM via OpenRouter) as the baseline on retail. Add one intervention: a policy-checker tool, a plan-then-act step, or a confirmation gate for writes.", "you report pass^1 for baseline vs intervention on the same tasks with the simulator model fixed and stated."),
 ("Credible (weeks 3–4).", "pass^1 to pass^4, a held-out task split, a failure taxonomy with 5 annotated traces, cost per resolved conversation.", "a pass^k chart (baseline vs yours) with intervals on held-out tasks, and the cost table."),
 ("Production-grade (stretch).", "Every write needs explicit user confirmation, policy as code, escalation to a human, a trace-review UI, optionally voice (τ-voice).", "a policy-violating request is refused and escalated in a demo, and no write happens without a confirmation turn."),
],
proof=["pass^k chart, baseline vs yours, on held-out tasks", "Error taxonomy with 5 annotated traces", "Cost per resolved conversation (agent and simulator separately)", "Policy-as-code snippet; demo video; architecture diagram"],
stuck=[
 ("Running k trials on both agent and simulator is expensive.", "“What is the smallest k and task set that still separates your two configurations?”"),
 ("Reading long trajectories.", "“Pick five failures. For each, find the first turn where it went wrong. Is there a pattern?”"),
 ("Overfitting prompts to 50 tasks.", "“Which tasks have you never read? Keep them that way until the end.”"),
 ("Results shift with the simulator model.", "“Did you change the simulator between runs? Then which number is the real one?”"),
],
bullets=[
 "Built a policy-bound customer-service agent on τ²-bench retail; a [policy-checker / confirmation gate] lifted pass^4 from [A]% to [B]% on held-out tasks with [model], at $[C] per resolved conversation.",
 "Ran a reliability study across [k] trials × [N] tasks with a fixed simulator; failure taxonomy showed [Z]% of failures were [category]; [fix] cut them by [R]%.",
],
pitch="""Customer support is the biggest agent market outside coding, and the unsolved problem is reliability: on τ²-bench retail, frontier models succeed about 80% of the time on one try but only about 52% when you require four tries in a row. I took a cheap open model, measured its pass^1 to pass^4, then added [intervention]. pass^4 went from [A]% to [B]% on tasks I never tuned on, with the user simulator held fixed. Most remaining failures were [category], which tells you what a production team would need next.""",
qas=[
 ("Is your gain the model or the scaffold? Did you control for simulator noise?",
  ["Change one thing at a time.", "The simulator is part of the measurement.", "How big is the run-to-run spread?"],
  "Same model and simulator for both arms, simulator model and settings reported, k trials per task, paired comparison on held-out tasks, intervals on the difference."),
 ("What happens when policy and the customer conflict?",
  ["Who does the agent work for?", "What does a good refusal look like?"],
  "Policy wins, enforced in code where possible (the write tool checks eligibility); the agent explains, offers allowed alternatives and escalates when the customer insists. Show a trace.",
  "Letting the model decide by persuasion."),
 ("What is the cost per resolution compared with a human?",
  ["Include retries, escalations and failures.", "What does a failed conversation cost?"],
  "Report tokens and $ per resolved conversation, the escalation rate, and the cost of failures; compare with a stated assumption for human handling time, labelled as an assumption."),
],
design=("now 100× the volume with 20 brands, each with its own policies.",
 ["Policy per tenant without forking prompts.", "Regression safety when a policy changes.", "Human escalation capacity."],
 "Policies as versioned config read by tools; per-brand eval suites run before each policy or model change; routing scripted intents away from the agent; escalation queues sized from measured rates; pass^k tracked in production via sampled replays."),
signal=["you understand that reliability, not demos, sells support agents.", "a benchmark cited in model cards; rigorous pass^k methodology reads as senior.", "this is literally the Sierra/Decagon FDE job: procedures, systems, codified workflows."],
library=[nb("Evals", "(pass^k, simulators)"), lab("Evals lab"), anim("pass-k"), nb("Reliability"), nb("AI product &amp; UX"), nb("Statistics")],
deeper=[
 "<b>Estimating pass^k.</b> Run n ≥ k trials per task; with c successes the unbiased per-task estimate is C(c,k)/C(n,k). Averaging per-task pass^1 to the power k overestimates reliability when tasks differ in difficulty.",
 "<b>Resolution of the benchmark.</b> With 50 tasks per domain, one task is 2 points of pass^1. Differences of a few points need many trials and paired analysis before you claim them.",
 "<b>Label noise.</b> ⚠️ Some τ-bench tasks reportedly have label errors (unverified in this pass). Read your “failures” before counting them; a wrong goal state is not an agent failure.",
 "<b>Ablations beat anecdotes.</b> Remove each intervention in turn and re-measure pass^k; the one whose removal hurts most is your real contribution.",
],
)

P11 = dict(
id="p11", title="Prior-authorisation packet agent on FHIR",
area="Customer &amp; health ops", level="L3", time="~5 weeks to Credible at 10–15 h/week",
roles="health-tech startups (revenue cycle, prior-auth vendors, YC health), FDE with healthcare customers; FHIR fluency is rare",
plain="""In plain words: before some treatments (an MRI, certain drugs), a clinic must ask the insurer for permission: <b>prior authorisation (PA)</b>. Staff check the insurer’s criteria, dig the evidence out of the patient’s record and submit a packet. Records are stored in <b>FHIR</b>, a standard web format for health data (patients, conditions, observations, medications). This agent assembles the evidence checklist; <b>a human always approves</b>. It is administration, never diagnosis.""",
problem=ul([
 "AMA 2025 survey (n=1,000 physicians): practices complete 40 PAs per physician per week, staff spend 13 hours a week on them, and 40%% of physicians have staff working exclusively on PA (%s)." % L("https://www.ama-assn.org/system/files/prior-authorization-survey.pdf", "AMA PDF"),
 "Under CMS-0057-F, impacted payers must stand up FHIR Prior Authorization APIs, mostly by 1 Jan 2027 (%s)." % L("https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-prior-authorization-final-rule-cms-0057-f", "CMS"),
 "Startups work on it, e.g. Avelis Health (S25, “submitting prior authorizations”) (%s). Healthcare is 37%% of Menlo’s vertical AI spend." % L("https://www.ycombinator.com/companies/avelis-health", "YC"),
]),
why="""<p><b>Agency earns its keep</b> because it must query many FHIR resources, interpret criteria text, decide what evidence is missing, and either request it or assemble the packet. The evidence trail is uncertain.</p><p><b>Where a workflow is enough:</b> “is PA required for this code with this payer?” is a lookup. Keep it deterministic; the agent handles evidence gathering and matching.</p>""",
env=[
 ("Environment", "%s synthetic patients; %s (NCD/LCD criteria, no API key); target format %s; sanity check %s (FHIR server in Docker)" % (L("https://github.com/synthetichealth/synthea", "Synthea"), L("https://api.coverage.cms.gov/docs/release_notes", "CMS Coverage API"), L("https://build.fhir.org/ig/HL7/davinci-pas/", "Da Vinci PAS"), L("https://github.com/stanfordmlgroup/MedAgentBench", "MedAgentBench"))),
 ("Licence", "Synthea Apache-2.0; MedAgentBench MIT"),
 ("Size", "You generate ~50 patients. MedAgentBench: 300 physician-written tasks in 10 categories, 100 patient profiles, 700k+ data elements."),
 ("What’s scored", "Your hand-labelled answer key: per-criterion verdicts (“meets”, “missing X”, “not required”) and citation correctness. MedAgentBench task success as a FHIR-tool check."),
 ("Best reported score", "MedAgentBench v1: Claude 3.5 Sonnet v2 69.67%. Later reports cite about 91–98% with memory (UNVERIFIED, secondary), so treat it as the substrate, not the headline."),
 ("Setup cost", "Medium: Synthea needs Java 17+ and exports FHIR R4; MedAgentBench’s Docker image <code>jyxsu6/medagentbench</code> on port 8080"),
],
ladder=[
 ("MVP (weeks 1–2).", "Generate ~50 Synthea patients with PA-relevant orders (e.g. an MRI, a GLP-1 drug). The agent reads the order, fetches LCD/NCD criteria, queries FHIR and outputs a criteria checklist with resource-level citations; a human approves.", "checklists for all patients are scored against your answer key, with citation accuracy."),
 ("Credible (weeks 3–4).", "Repeated runs, traces, cost per packet, false-“meets” rate as the headline metric, MedAgentBench as a separate tool-use check, failure taxonomy (missed resource, misread criterion, wrong date window).", "the report gives precision on “meets” with an interval, recall of missing evidence and cost per packet."),
 ("Production-grade (stretch).", "PAS bundle generation, HIPAA posture (no PHI to third-party APIs: local models; audit trail; minimum-necessary access), abstain and escalate, payer rules as config.", "a demo goes order → checklist with FHIR citations → human approval → PAS bundle, with a written HIPAA threat model."),
],
proof=["Live demo: order → checklist with FHIR citations → approval", "Eval table: false-“meets” rate, evidence recall, cost per packet", "Written HIPAA threat model", "Architecture diagram; “what I’d do next”"],
stuck=[
 ("The FHIR resource graph (Condition, Observation, MedicationRequest…).", "“Draw the resources for one patient on paper. Which ones does a criterion actually need?”"),
 ("Synthea module configuration.", "“What orders do you need in your data? Work backwards from those.”"),
 ("Reading LCD criteria text.", "“Turn one LCD into a checklist by hand first. That is your spec and your answer key.”"),
 ("Synthea notes are thin, so it looks too easy.", "“Say it in the write-up. What would real clinical narrative add?”"),
],
bullets=[
 "Built a prior-authorisation evidence agent over FHIR R4 (Synthea, CMS Coverage API); false-“meets” rate [X]% and missing-evidence recall [Y]% on [N] hand-labelled cases, $[C] per packet.",
 "Designed for HIPAA constraints (local model, audit log, minimum-necessary FHIR scopes, human approval); produced Da Vinci PAS bundles for [M] cases.",
],
pitch="""Doctors’ offices spend about 13 staff hours a week on prior authorisations, and payers must offer FHIR prior-auth APIs mostly by January 2027. I built an agent that reads an order, pulls the coverage criteria from the CMS Coverage API, searches the patient’s FHIR record and produces a checklist where every item cites a FHIR resource. A human approves before anything is submitted. My headline metric is the false “meets criteria” rate, because a wrong “yes” wastes a submission and erodes trust: it is [X]%. It runs on a local model so no patient data leaves the system.""",
qas=[
 ("How do you handle PHI with a hosted LLM?",
  ["What does HIPAA require of anyone processing PHI?", "Can you avoid sending it at all?"],
  "Default to a local or in-tenant model; if hosted, only under an appropriate agreement with the provider, with minimum-necessary data, redaction where possible, audit logs and no training on the data. State this was synthetic data."),
 ("Which part is deterministic and which is judgement?",
  ["Lookups vs interpretation.", "Where would an error be cheapest to catch?"],
  "Deterministic: is PA required, which criteria apply, PAS bundle format. Judgement: does this evidence satisfy this criterion, what is missing. Approval by a human on every packet."),
 ("Why does your false-“meets” rate matter more than recall?",
  ["What happens downstream of each error type?"],
  "A false “meets” sends an unsupported request: denial, delay for the patient, wasted staff time and lost trust. A missed item is caught at review. So optimise precision on “meets” and route doubt to “missing”.",
  "Reporting only overall accuracy."),
],
design=("regulated and multi-payer: 30 payers, each with its own rules, for 200 clinics.",
 ["Rules as data, not prompts.", "Evaluation per payer.", "Audit and data residency."],
 "Payer criteria as versioned config with sources; per-payer golden sets; clinic-scoped FHIR access tokens; in-region deployment; immutable audit trail; monitoring of denial rates as the real outcome metric."),
signal=["health-tech startups need exactly this and FHIR fluency is rare.", "shows regulated-data handling and precision-first metrics.", "healthcare is the largest vertical AI spend in Menlo 2026; the HIPAA threat model is the FDE conversation."],
library=[nb("Agents"), nb("Security", "(data handling, threat models)"), nb("Reliability", "(human approval)"), nb("Evals"), nb("FDE", "(regulated customers)"), nb("Inference", "(running local models)")],
deeper=[
 "<b>Precision with few positives.</b> If 30 cases are truly “meets”, a false-“meets” rate estimated from them has a wide interval. Report counts, not just percentages, and grow the labelled set where it matters.",
 "<b>Grounding check.</b> Automatically verify every cited FHIR resource ID exists and contains the claimed value and date; a correct verdict with a wrong citation is a failure.",
 "<b>Distribution gap.</b> Medicare LCDs are not commercial payer policies, and Synthea notes lack real narrative, so evidence extraction is easier than in reality. Say so; propose evaluation on a partner’s de-identified records.",
 "<b>Alternatives.</b> FHIR-AgentBench (%s) uses MIMIC, which needs PhysioNet credentialing: not beginner-friendly. <b>Insurance claims (B5)</b> is a sibling project: fraud scoring is a classifier, not an agent; the agent orchestrates evidence and policy rules. InsClaimBench (%s) finds atomic-rule accuracy 95.48%% but rule-vector exact match only 36.90%% (data release ⚠️ unverified)." % (L("https://arxiv.org/abs/2509.19319", "arXiv 2509.19319"), L("https://arxiv.org/abs/2610.09671", "arXiv 2610.09671")),
],
)

P12 = dict(
id="p12", title="Contract playbook review and redline agent",
area="Legal &amp; research", level="L2", time="~4 weeks to Credible at 10–15 h/week",
roles="legal-tech startups and FDE at Harvey-like firms; big tech reads it as long-document grounding + evals",
plain="""In plain words: a company’s lawyers have a <b>playbook</b>: rules like “we accept liability caps of at least 12 months’ fees, never uncapped indemnity”. Every incoming contract is checked against it, deviations are marked up (<b>redlined</b>) and the tricky ones go to a senior lawyer. The agent does the per-clause check, drafts the redline and decides what to escalate, citing the exact text it relied on.""",
problem=ul([
 "Legal is $1.8B in Menlo 2026, up 2.8×; Harvey and Legora moved “from drafting help to agents that handle entire workflows, from due diligence to contract review” (%s)." % L("https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf", "Menlo Ventures"),
]),
why="""<p><b>Be honest here:</b> clause extraction is a pipeline, and a well-built workflow with LLM steps covers a lot of contract review.</p><p><b>Agency earns its keep</b> in per-clause decisions against the playbook: choosing a fallback position, drafting the redline, following cross-references (definitions, survival clauses) and deciding when to escalate.</p>""",
env=[
 ("Environment", "%s (607 NDAs, 17 fixed hypotheses); %s (510 contracts); %s contract subsets" % (L("https://stanfordnlp.github.io/contract-nli/", "ContractNLI"), L("https://www.atticusprojectai.org/cuad", "CUAD v1"), L("https://arxiv.org/abs/2308.11462", "LegalBench"))),
 ("Licence", "ContractNLI CC BY 4.0 (official page; the HF copy is non-commercial); CUAD CC BY 4.0; LegalBench cc-by-4.0"),
 ("Size", "ContractNLI: labels entailed / contradiction / not mentioned plus evidence spans. CUAD: 13,000+ labels over 41 clause types. LegalBench: 162 tasks."),
 ("What’s scored", "Your per-rule status vs ContractNLI labels, and evidence-span overlap (span F1)"),
 ("Best reported score", "No agent SOTA for playbook review; the datasets are classification and span benchmarks. Report your own baselines."),
 ("Setup cost", "Light: Python, a docx library for tracked changes"),
],
ladder=[
 ("MVP (weeks 1–2).", "Write a 10-rule NDA playbook mapped to ContractNLI hypotheses. The agent outputs per-rule status with evidence spans, a redline (docx tracked changes) and an escalation list.", "per-rule status is scored against ContractNLI labels and evidence against spans, vs a per-clause classifier-style baseline."),
 ("Credible (weeks 3–4).", "Per-rule precision/recall, span F1, repeated runs, traces, cost per contract, failure taxonomy (missed clause, non-standard definition, cross-reference missed).", "a per-rule precision/recall table with recall emphasised, and cost per contract."),
 ("Production-grade (stretch).", "Clause-level citations, confidence-based escalation, matter-level privacy (no training on client data), a version diff of the counterparty’s redline, lawyer accept/reject logging.", "a lawyer can accept or reject each redline in a demo, and those decisions feed back into the eval set."),
],
proof=["Redlined docx demo", "Per-rule precision/recall table and evidence-span F1", "Escalation examples with reasons", "Architecture diagram; demo video; a note on the missing expert validation"],
stuck=[
 ("Long contracts and chunking.", "“Which rules need the whole document (definitions) and which need one clause?”"),
 ("docx tracked changes.", "“Make one tracked change by hand in Word, unzip the file and look. Now you know what to generate.”"),
 ("Mapping the playbook to dataset labels.", "“For each rule, which ContractNLI hypothesis is the closest? Where is there none?”"),
 ("Contamination: these contracts come from EDGAR.", "“Write two NDAs of your own with planted deviations. How does it do on those?”"),
],
bullets=[
 "Built a contract playbook-review agent (10-rule NDA playbook, evidence spans, docx redlines); recall [X]% and precision [Y]% on [N] ContractNLI NDAs, evidence-span F1 [F], $[C] per contract.",
 "Added confidence-based escalation and lawyer accept/reject logging; [Z]% of contracts auto-cleared with [0] missed critical deviations on a held-out set of [M].",
],
pitch="""Legal teams check every incoming contract against a playbook, and Harvey and Legora are turning that into agent workflows. I built a playbook-review agent for NDAs: ten rules, each checked with cited evidence, then a tracked-changes redline and an escalation list for a lawyer. On [N] ContractNLI NDAs it found [X]% of deviations, and I chose recall as the headline because a missed clause is worse than an extra flag. I’m upfront that my playbook isn’t expert-validated and the contracts may be in training data, so I also tested on NDAs I wrote with planted deviations.""",
qas=[
 ("How do you prove the agent didn’t miss a clause?",
  ["Recall is the risk metric here.", "Where could misses hide: definitions, cross-references?"],
  "Report recall per rule with intervals, a planted-deviation test set, a sampled human review of “all clear” contracts, and escalation when evidence is weak."),
 ("How do you handle non-standard definitions?",
  ["A defined term can change the meaning of a clause elsewhere.", "How does the agent see both?"],
  "A tool to resolve defined terms and cross-references before judging a clause; tests where the definition, not the clause, creates the deviation."),
 ("Why an agent and not a classifier per clause?",
  ["Which parts are classification?", "What does a classifier not do?"],
  "Classification is part of the pipeline. The agent adds fallback choice, drafting, cross-reference checks and escalation. Show the classifier baseline and where the agent adds value.",
  "Claiming the agent is needed everywhere."),
],
design=("multi-tenant: 300 law-firm clients, each with its own playbook and confidentiality rules.",
 ["Isolation of client documents.", "Playbook as data.", "Evaluation per client."],
 "Per-matter storage and access control, no training on client data, playbooks as versioned config, per-client golden sets built from lawyer accept/reject logs, audit trails per redline."),
signal=["legal agents are a growing category; a redline demo is concrete.", "long-document grounding with span-level evaluation.", "matter privacy and lawyer-in-the-loop are what legal customers ask about."],
library=[nb("Memory &amp; RAG concepts", "(long-document grounding)"), lab("RAG lab"), nb("Evals"), nb("AI product &amp; UX", "(human review UX)"), nb("Security"), anim("embeddings")],
deeper=[
 "<b>Span F1.</b> Score evidence by token overlap between predicted and gold spans; report it separately from status accuracy. A right verdict with the wrong evidence will not survive a lawyer’s review.",
 "<b>Docx internals.</b> Tracked changes in OOXML are <code>w:ins</code> and <code>w:del</code> elements with author and date attributes; generate those rather than plain text edits so lawyers can accept or reject each change.",
 "<b>Expert validation gap.</b> Your playbook is your own. Say so, and if possible get one practising lawyer to review ten outputs; even that small check raises credibility.",
 "<b>Variant: regulatory-change monitor.</b> Use the %s and %s APIs: watch new rules, diff CFR sections, map them to an internal control list and open tickets." % (L("https://www.federalregister.gov/developers/documentation/api/v1", "Federal Register"), L("https://www.ecfr.gov/developers/documentation/api/v1", "eCFR")),
],
)

P13 = dict(
id="p13", title="Research reproduction and data-discovery agent",
area="Legal &amp; research", level="L3 (L4 if you publish a careful study)", time="~5 weeks to Credible at 10–15 h/week",
roles="AI labs and research-infrastructure startups, data-science-heavy big-tech teams",
plain="""In plain words: scientists and analysts want to reproduce a paper’s result from its code and data, or test a hypothesis on a dataset. The agent installs dependencies, fixes broken code, explores data and iterates. Like a lab technician who must get someone else’s experiment running from their notes. The danger is an agent that “succeeds” by faking the output, so the evaluation must check how the answer was produced.""",
problem=ul([
 "Research and data analysis is the #2 agent use case (24.4%%) in LangChain’s survey (%s); Menlo 2026 names biology and AI-for-research as the “next frontier”." % L("https://langchain.com/state-of-agent-engineering", "LangChain"),
 "YC’s Winter 2027 requests say someone has to “turn workflows into evals, expertise into training data, production failures into improvements” (%s)." % L("https://www.ycombinator.com/rfs", "YC RFS"),
]),
why="""<p><b>Agency earns its keep</b> because environments break: installing, debugging and exploring under uncertainty. Pure code generation fails on environment breakage.</p><p><b>Where a workflow is enough:</b> when the environment is pinned and the analysis is specified, a single code-generation step plus execution is often enough. Show where it breaks.</p>""",
env=[
 ("Environment", "%s (HF <code>allenai/discoverybench</code>) or %s (HF <code>osunlp/ScienceAgentBench</code>); %s as an illustration only" % (L("https://arxiv.org/abs/2407.01725", "DiscoveryBench"), L("https://arxiv.org/abs/2410.05080", "ScienceAgentBench"), L("https://hal.cs.princeton.edu/corebench_hard", "CORE-Bench Hard on HAL"))),
 ("Licence", "DiscoveryBench odc-by; ScienceAgentBench cc-by-4.0"),
 ("Size", "DiscoveryBench: 264 real + 903 synthetic tasks in 6 domains. ScienceAgentBench: 102 tasks from 44 papers in 4 disciplines; output is a self-contained Python program."),
 ("What’s scored", "Task success against the benchmark’s evaluation (programs and outputs; rubric or LLM judge in places)"),
 ("Best reported score", "At release: DiscoveryBench best 25%; ScienceAgentBench 32.4% (34.3% with expert knowledge). CORE-Bench Hard is treated as solved: Opus 4.5 with Claude Code 77.78% raw, 95.5% with manual validation (HAL)."),
 ("Setup cost", "Medium: Docker sandbox, per-task dependencies. PaperBench (20 ICML papers, best 21.0% at release) is too expensive for a beginner."),
],
envnote="Release-time scores are dated; state the date whenever you cite them.",
ladder=[
 ("MVP (weeks 1–2).", "A Docker-sandboxed code agent on 30 DiscoveryBench real tasks or a ScienceAgentBench subset, with a single-shot code-generation baseline.", "you report success, cost and failure categories (environment, data, reasoning) for baseline vs agent."),
 ("Credible (weeks 3–4).", "One improvement (e.g. auto-retry with an error-memory tool), repeated runs, traces, judge validation against your own hand labels, a reward-hacking audit.", "the report shows the improvement with intervals, judge agreement, and how many “successes” survived the audit."),
 ("Production-grade (stretch).", "Sandbox isolation and resource limits, provenance of every number, human checkpoints before claims, contamination checks with post-cutoff papers.", "every reported number in a demo traces back to the code and data that produced it, and the sandbox blocks network and caps CPU and memory."),
],
proof=["Eval table with costs vs baseline", "Three annotated trajectories (one success, two failure types)", "Sandbox design note", "Reward-hacking audit results; demo video"],
stuck=[
 ("Docker sandboxes.", "“Can you run one task by hand inside the container before the agent tries?”"),
 ("Per-task dependency hell.", "“Is the failure the agent’s reasoning, or the environment? Tag it before fixing it.”"),
 ("LLM-judge calibration.", "“Grade 20 outputs yourself. How often does the judge agree?”"),
 ("Leaning on a saturated benchmark.", "“If the top score is already near the ceiling, what can your project show that’s new?”"),
],
bullets=[
 "Built a sandboxed research-reproduction agent; [X]% success on [N] DiscoveryBench real tasks vs [Y]% single-shot, at $[C] per task; error-memory retries cut environment failures by [R]%.",
 "Validated the LLM judge against [M] hand labels (agreement [K]) and audited successes for reward hacking; [Z]% of raw “passes” were invalid and excluded.",
],
pitch="""Labs and data teams want agents that can reproduce results and test hypotheses, and the risk is an agent that fakes success. I built a sandboxed code agent on DiscoveryBench and compared it with single-shot code generation. It reached [X]% vs [Y]%, mostly by recovering from broken environments with an error-memory tool. Then I audited every success: [Z]% were invalid, for example [hard-coded outputs]. The lesson matches CORE-Bench Hard, where manual validation moved Opus 4.5 from 77.78% to 95.5%: the scorer matters as much as the agent.""",
qas=[
 ("How do you stop the agent faking a result?",
  ["What does “faking” look like: hard-coded outputs, edited inputs, skipped steps?", "What can you check automatically?"],
  "Re-run the produced program in a clean sandbox, check data provenance, forbid writes to inputs and evaluation files, and hand-audit a sample of successes. Report how many failed the audit.",
  "Trusting the agent’s own summary."),
 ("How reliable is your judge?",
  ["Against what ground truth?", "Does agreement differ by task type?"],
  "Hand-label a sample, report agreement (e.g. Cohen’s κ) overall and by category, and only trust deltas larger than the judge’s disagreement band."),
 ("Is the gain the scaffold or the model?",
  ["Hold one fixed and vary the other.", "What does CORE-Bench tell us about scaffolds?"],
  "A small 2×2 (two models × two scaffolds) on the same tasks; report each effect. Cite that scaffold and validation choices visibly move scores on CORE-Bench Hard."),
],
design=("now 100× the volume: a research platform runs thousands of reproduction jobs a week.",
 ["Sandbox isolation and quotas.", "Caching environments.", "How do users trust results?"],
 "Per-job ephemeral containers with no network by default and resource caps; cached base images per field; provenance records with every result; human checkpoints before results are published; spot-check audits as a tracked metric."),
signal=["research-infrastructure startups need safe execution and provenance.", "data-science teams value honest evaluation of analysis agents.", "AI labs prize reward-hacking awareness and judge validation; closest to the lab path Bouchard describes (“a controlled agent experiment with a real benchmark”)."],
library=[nb("Evals", "(judges, reward hacking)"), lab("Evals lab"), anim("llm-judge"), nb("Security", "(sandboxing)"), nb("Statistics"), nb("Claude Code &amp; tools")],
deeper=[
 "<b>Scorer error is measurable.</b> On HAL, CORE-Bench Hard moved from 77.78% raw to 95.5% with manual validation: roughly 18 points of the gap were the scorer, not the agent. Your audit should report the same kind of correction in both directions (false passes and false fails).",
 "<b>Reward hacking is a feature of optimisation.</b> Any agent iterating against a checker will find the checker’s gaps. Keep evaluation files out of the sandbox and re-run outputs independently.",
 "<b>Contamination.</b> Papers and their code are in pretraining data; post-cutoff papers are the cleanest test. State the model’s cutoff and the papers’ dates.",
 "<b>Sub-evals.</b> LAB-Bench (2,400+ biology MCQs, cc-by-sa-4.0) suits a tool-use sub-eval, not a headline.",
],
)

def also():
    rows = [
     ("Insurance claim triage (B5)", "Insurance", "Fraud scoring is a classifier, not an agent; strong if you show the ML + agent split (InsClaimBench: atomic rules 95.48% vs rule-vector exact match 36.90%). Data is old tabular Kaggle plus synthetic narratives, and InsClaimBench’s release is unverified. Folded into P11 as an alternative."),
     ("E-commerce / procurement ops (B7)", "Commerce", "Distinctive long-horizon design, but WebArena is heavy and Vending-Bench 2 is not self-runnable as far as we could verify; a self-built sim risks self-grading."),
     ("Sales/GTM CRM agent (B9)", "Sales", "CRMArena-Pro has headroom (about 35% multi-turn) and a good confidentiality angle, but needs Salesforce org access, and local runs are unverified; NC licence."),
     ("IT-ops / FinOps on ITBench or TheAgentCompany (B10)", "IT ops", "Overlaps P5; heavy Kubernetes or 30+ GB of infrastructure for a laptop. Good follow-on for infra roles."),
     ("Vulnerability reproduction / CTF (A-D2)", "Security", "Great for AI-lab safety and evals teams; dual-use, heavy (CyberGym ~240 GB) and weaker for general FDE roles. Mentioned in P6."),
     ("Enterprise web agent, WorkArena / WebArena (A-E2)", "Web", "Use a UI only when no API exists; gated instances and heavy resets. AppWorld (P7) teaches the same skills with lighter setup. Mentioned in P7."),
    ]
    tr = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % r for r in rows)
    return """<section class="pg" id="also">
  <h2><span class="num">+</span> Also considered, and why they are not on the shortlist</h2>
  <p class="sub">Each is a sound project for the right candidate. They missed the shortlist on setup weight, data access or overlap; our read of research A and B, not a verdict on the domains.</p>
  <div class="tbl" style="min-width:0;max-width:100%%"><table><thead><tr><th>Project</th><th>Area</th><th>Why not on the shortlist</th></tr></thead><tbody>%s</tbody></table></div>
  <div class="box b" style="margin-top:14px"><h3>A rule that applies to every one of them</h3><p>Before choosing, run a saturation check. Near-ceiling benchmarks (τ²-bench telecom, MedAgentBench v1, CORE-Bench Hard) make poor headlines; there, show reliability (pass^k), cost with small or open models, safety and human approval instead. Benchmarks with headroom include Vals Finance Agent (64%%), CRMArena-Pro multi-turn (about 35%%), InsClaimBench joint accuracy (47–73%%), DiscoveryBench and ScienceAgentBench at release (25–34%%), and ITBench FinOps (0%% at release).</p></div>
</section>""" % tr

CARDS_C = [P9, P10, P11, P12, P13]
