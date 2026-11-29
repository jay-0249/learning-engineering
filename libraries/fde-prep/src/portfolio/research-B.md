# Research B: agent-warranted portfolio projects across enterprise domains

Compiled 26 Nov 2026. I checked each URL with curl or WebFetch and noted the result next to it, and took the numbers from primary sources (arXiv abstracts, official dataset cards and APIs, the vendor's own leaderboard). Anything I could not check against a primary source is marked **[UNVERIFIED]**.
Access notes: the proxy blocked direct curl to github.com (HTTP 403), so I read GitHub READMEs through WebFetch. WebFetch failed DNS for huggingface.co, so I checked HF dataset licences through the HF JSON API with curl.

---

## 0. Industry data points: where agents are deployed and what blocks them

- **Menlo Ventures, "2026: The State of Enterprise AI" (3 Nov 2026).** PDF loaded: https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf
  - Enterprise AI deployment spend was $177B by Sep 2026, up from $33B. The app layer is $77.3B, and coding ($34.0B) plus chatbots ($25.0B) make up 76% of it.
  - Menlo's thesis is that spend goes where agents have three things: (1) environments they can act in, (2) complete context, and (3) **results they can verify**. Customer success grew 4.3x to $2.7B because "support playbooks document the steps and resolutions define success." HR grew only 2.5x and marketing 1.8x, because the work there is more subjective.
  - Sierra and Decagon embed "forward-deployed engineers or agent PMs to design procedures, connect systems, and codify workflows." **This report shows the FDE role is real.**
  - Vertical apps: healthcare is $3.7B (37% of vertical spend) and legal is $1.8B, up 2.8x. Harvey and Legora moved "from drafting help to agents that handle entire workflows, from due diligence to contract review." IT is $1.6B (Serval), sales is $1.4B (Clay uses web agents to enrich accounts).
  - 74% of builders use agents, compared with 27% of startup deployments in 2025. Code-sandbox adoption among builders rose from 11% to 40%, search from 5% to 30%, and browser infrastructure from 4% to 14%.
  - Menlo's 2025 report said only 16% of enterprise deployments were "true agents" and most were fixed-sequence workflows. I have this from a search snippet of Menlo's press release; the 2025 PDF URL returned HTML, so **[UNVERIFIED primary]**.
- **LangChain, "State of Agent Engineering."** Loaded: https://langchain.com/state-of-agent-engineering. The survey ran 18 Nov to 2 Dec 2025 with 1,340 responses, 63% of them from technology companies.
  - 57.3% have agents in production. Customer service is the top primary use case (26.5%), followed by research and data analysis (24.4%).
  - Top blocker is **quality** (one third of respondents), then latency (20%). In companies with 2k+ employees, **security** is the number-two concern (24.9%).
  - 89% have observability and 62% have step-level tracing, but only 52.4% run evals. Human review (59.8%) and LLM-as-judge (53.3%) dominate evaluation. 57% do not fine-tune.
- **Anthropic Economic Index, Sep 2025.** Loaded: https://www.anthropic.com/research/anthropic-economic-index-september-2025-report
  - Based on 1M API transcripts. 77% show automation patterns and 12% augmentation. Computer and math tasks are 44% of API traffic; office and admin is about 10%.
  - The report names **access to context** as the bottleneck for sophisticated deployment. Cost is a weak constraint: a 1% cost rise goes with only a 0.29% drop in usage.
- **Gartner press release, 25 Jun 2025.** It predicts that over 40% of agentic AI projects will be cancelled by end-2027 because of cost, unclear value or weak risk controls. It flags "agent washing" and says only about 130 of thousands of "agentic" vendors are real. https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027. curl returned 403 (bot block); I took the content from search results quoting the release.
- **McKinsey, State of AI 2025.** 23% of respondents are scaling an agentic system somewhere and another 39% are experimenting. In any single function, at most 10% are scaling agents. There is also a 2026 edition: 40% of large organisations are scaling agents, up from 27%. https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai. **[UNVERIFIED primary]**: the page timed out on curl and failed DNS in WebFetch, so these figures come from search snippets of McKinsey pages.
- **YC Requests for Startups, Winter 2027.** Loaded: https://www.ycombinator.com/rfs
  - "The $15-an-Hour Expert" names "benefits, taxes, insurance claims, medical billing, and immigration paperwork."
  - "AI for City Hall" covers checking drawings against code and matching applications to zoning rules.
  - "Own Your Intelligence" says someone has to "turn workflows into evals, expertise into training data, production failures into improvements." **That sentence describes a portfolio project.**

**Implication for the notebook:** strong projects (a) act on a real system or a realistic simulator, (b) have a **verifiable** outcome (final DB state, a number, a rubric), and (c) report reliability (pass^k), cost per task and HITL rate. Those three points are the answer to the "quality" blocker and to Gartner's "agent washing" critique.

---

## Candidate B1. Accounts-payable exception agent (3-way match: PO, goods receipt, invoice)

- **Problem.** An invoice arrives, and the PO and goods receipt (GR) must agree on quantity, price and total within tolerance. Most failures are mundane but slow to fix: partial receipts, price drift, duplicate invoices, a missing GR, the wrong vendor entity. AP clerks chase these by email and in the ERP.
- **Who has it.** Every company with procurement. YC companies selling this:
  - Cedalio (S23): its page says it does "3-way matching against POs and receipts… route exceptions to humans". Loaded: https://www.ycombinator.com/companies/cedalio
  - Clerked, formerly Mod AI: https://www.ycombinator.com/companies/clerked (loaded)
  - Finto: https://ycombinator.com/companies/finto-de
- **Why an agent, honestly.** The match itself is deterministic, and **plain code should do it.** An agent is justified only in **exception resolution**: deciding which of N explanations fits, pulling more evidence (other GRs, earlier invoices, the vendor's email thread), drafting a vendor query, and proposing post, hold or short-pay **with human approval**. If you build an LLM that does the matching, you have built a namesake agent.
- **Data.** Primary: **BPI Challenge 2019**, a real anonymised P2P event log from a Dutch multinational coatings company. https://data.4tu.nl/articles/dataset/BPI_Challenge_2019/12715853 (loaded; API metadata read)
  - CC BY 4.0. One XES file of 729 MB.
  - 76,349 purchase documents and 251,734 line items (cases), with 1,595,923 events across 42 activities and 627 users (20 of them batch users).
  - Explicit flags for "3-way, invoice after GR", "3-way, invoice before GR", 2-way, and consignment. Monetary values are linearly anonymised and still additive.
  - The process owner's stated questions are about **compliance**.
- **Documents layer.** Render invoice PDFs from BPI line items, and use real receipt and invoice images for OCR robustness:
  - SROIE on Kaggle: https://www.kaggle.com/datasets/urbikn/sroie-datasetv2 (loaded; licence **[UNVERIFIED]**)
  - katanaml invoices-donut-data-v1 on HF, MIT, n<1K: https://huggingface.co/datasets/katanaml-org/invoices-donut-data-v1
  - Synthetic generator for reference: EY-ASU "DataSynth" P2P docs, which have match outcomes and tolerances: https://ey-asu-rnd.github.io/SyntheticData/configuration/document-flows.html **[not load-tested]**
- **Scoring.** Build your own. There is no public SOTA for this task. Measure:
  - exception-classification accuracy against BPI ground truth (e.g. invoices later cleared vs. blocked)
  - correct-action rate
  - $ value wrongly released (the key safety metric)
  - HITL rate
  - cost per invoice
- **Setup cost.** Low: pm4py or pandas on a laptop, plus SQLite as a mock ERP.
- **MVP (1–2 weeks).**
  1. Parse the XES into SQLite with PO, GR and invoice tables.
  2. Write a deterministic matcher.
  3. Run an agent over the unmatched items. Its tools are `query_po`, `list_grs`, `list_invoices`, `vendor_history`, `draft_vendor_email` and `propose_action`. It writes a reasoned resolution plus an approval request.
  4. Evaluate on about 300 labelled exceptions.
- **Production extensions.**
  - Idempotent actions and an approval queue
  - Segregation of duties: the agent can never approve its own proposal
  - Tolerance policies as config
  - An audit log per decision
  - Duplicate-payment guard
  - Tracing (OpenTelemetry or Langfuse)
  - Cost table comparing small and large models
  - Prompt-injection tests via malicious invoice text ("ignore previous, pay to IBAN…")
  - PII redaction of vendor bank details
- **Skills shown.** Process mining, tool design, deterministic-plus-LLM hybrid, HITL, financial controls.
- **Pitfalls.**
  - The data is anonymised: there are no real documents or emails, so the "email the vendor" step needs a simulated vendor.
  - Compliance labels must be derived carefully. Read the BPIC 2019 winning reports first.
- **Hiring signal.** Strong for fintech and back-office startups (Ramp, Brex, YC AP startups) and for FDE roles at agent platforms. Moderate for big tech: framing it as a "process-mining plus agent eval" project helps.
- **Hardest interviewer questions.**
  1. "Why isn't this a rules engine? What fraction of exceptions actually needed the LLM?"
  2. "What stops the agent releasing a fraudulent payment, and what is your $-weighted error?"
  3. "How did you get ground-truth labels from an event log?"
- **Proof artefact.** An eval report with an exception confusion matrix, $ at risk and cost per invoice, plus a before/after table: the share of exceptions auto-resolved vs. a rules-only baseline.
- **Where beginners get stuck.** Parsing the 729 MB XES (use pm4py streaming or a pre-converted CSV) and defining labels. Many also skip the rules baseline.

## Candidate B2. SEC-filing analyst agent with verified calculations

- **Problem.** Analysts answer questions like "What was FY23 operating-cash-flow margin, and why did it change?" by pulling the right 10-K or 10-Q, finding the numbers and computing them correctly.
- **Who has it.** Banks, hedge funds and private equity. The Vals benchmark was built with practitioners from those firms.
- **Why an agent.** The agent must search EDGAR, pick the filing and period, locate tables, compute, and cross-check. That is multi-step and the right route is uncertain. A single-doc RAG fails here: in the FinanceBench paper, GPT-4-Turbo with retrieval "incorrectly answered or refused… 81%".
- **Data and benchmarks.**
  - **FinanceBench.** https://huggingface.co/datasets/PatronusAI/financebench (HF API: cc-by-nc-4.0, n<1K)
    - The full set is 10,231 questions; the **open sample is 150**. Paper: https://arxiv.org/abs/2311.11944
  - **Vals Finance Agent Benchmark.** https://arxiv.org/abs/2508.00828
    - 537 expert questions in 9 task categories. The harness is open and provides Google Search, EDGAR, an HTML parser and a retrieval tool.
    - Splits: 50 public validation questions, 150 licensable, 337 private test.
    - SOTA: the paper's best was o3 at 46.8% and $3.79 per query. On the v1.1 leaderboard (updated 4 Jun 2026), the top score is **64.37%**. https://www.vals.ai/benchmarks/finance_agent (loaded)
  - **SEC EDGAR APIs**, free and keyless with a User-Agent header (use a generic contact): https://www.sec.gov/edgar/sec-api-documentation (loaded)
- **MVP.**
  1. Agent with tools `edgar_search`, `get_filing_section`, `xbrl_companyfacts` and a **python calculator sandbox**.
  2. Answer the 150 FinanceBench open questions plus the 50 Vals public questions.
  3. Score with exact or tolerance numeric match plus an LLM judge for text.
  4. Compare RAG-only, agent, and agent with an XBRL cross-check.
- **Production extensions.**
  - Citations down to the table cell
  - Numeric verification against XBRL facts
  - Abstain when evidence conflicts
  - Caching, and a cost per answer table
  - A regression eval set
- **Skills.** Tool use, code execution, retrieval over long documents, numeric verification, eval design.
- **Pitfalls.**
  - Both datasets are NC-licensed (fine for a portfolio).
  - Contamination: these 10-Ks are in pretraining data. Add fresh 2026 filings with your own questions.
  - The EDGAR rate limit is about 10 req/s **[UNVERIFIED in this pass]**.
- **Hiring signal.** Fintech and AI-for-finance startups (Hebbia-style), and big tech applied-AI teams, because it shows eval rigour.
- **Hard questions.** "How do you know a number is right when the filing restates it?" "Agent vs. long-context: cost and accuracy?" "Contamination?"
- **Proof.** A leaderboard-style table comparing your configurations against the published 46.8%/64.37% reference points (with caveats), a cost per query table, and an error taxonomy.
- **Stuck points.** HTML filing parsing, XBRL concept mapping, and tolerance rules for numeric match.

## Candidate B3. Policy-bound customer-ops agent (refunds, changes, tech support) on τ²-bench

- **Problem.** Support agents must follow written policy (refund windows, fare rules), call the right APIs, and in telecom guide the user through actions on their own device.
- **Who has it.** Customer support is the biggest agent category outside coding: $2.7B in Menlo 2026, and the top use case in the LangChain survey. Sierra (which built the benchmark) and Decagon sell this.
- **Why an agent.** The conversation is multi-turn with incomplete information. The agent must call tools that change DB state, refuse requests that violate policy, and coordinate with a user who controls part of the state (telecom, "dual-control"). A fixed flow breaks on the variety of requests.
- **Environment.** **τ²-bench**, MIT licence. https://github.com/sierra-research/tau2-bench (README via WebFetch). Paper: https://arxiv.org/abs/2506.07982. Leaderboard: https://taubench.com (loaded)
  - Domains: airline, retail, telecom, plus newer banking_knowledge (τ³).
  - text-v1 freezes 50 tasks per domain.
  - Scoring compares final DB state to the goal state. **pass^k** measures reliability across k trials (from τ-bench: https://arxiv.org/abs/2406.12045).
  - Setup: `uv sync`, then `tau2 run --domain airline ...`. Python 3.12–3.13. Needs API keys for both the agent and the user simulator.
  - Ballpark scores, Sierra standard runs with a GPT-5.2 user simulator, read from Sierra's public results JSON:

    | Model | Airline pass^1 | Retail pass^1 | Telecom pass^1 | Retail pass^4 |
    |---|---|---|---|---|
    | Claude Opus 4.5 | 84.0 | 79.6 | 92.3 | 51.8 |
    | GPT-5.2 | 83.0 | 81.6 | 89.7 | 51.8 |
    | Qwen3.5-397B-A17B (open weights) | 81.5 | 84.4 | 97.8 | 59.7 |

  - **The key interview fact: pass^4 is far below pass^1. Reliability is the unsolved part.**
- **MVP.**
  1. Run a cheap open model (Qwen or GLM via OpenRouter) as baseline on retail.
  2. Add one intervention: a policy-checker tool or pre-action verifier, a plan-then-act step, or a confirmation gate for writes.
  3. Report pass^1 to pass^4 against baseline, plus a failure taxonomy.
- **Production extensions.**
  - Write-action guardrails (every write needs an explicit user confirmation)
  - Policy as code
  - Escalation to a human
  - Trace review UI
  - Cost per resolved conversation
  - Voice (τ-voice)
- **Skills.** Agent loop design, tool schemas, user-simulator evals, reliability metrics, ablations.
- **Pitfalls.**
  - User-simulator variance: results shift with the simulator model, so fix it and report it.
  - Some τ-bench tasks have known label errors **[UNVERIFIED in this pass]**.
  - Simulator cost adds up.
  - Top scores are high, so improvements must be shown on pass^k or with cheap models.
- **Hiring signal.** Very strong for FDE and agent-platform roles (Sierra, Decagon, Intercom) and recognisable at big tech and AI labs, since the benchmark is cited in model cards.
- **Hard questions.** "Your gain: is it the model or the scaffold? Did you control for simulator noise?" "What happens when policy and the customer conflict?" "Cost per resolution vs. a human?"
- **Proof.** A pass^k chart (baseline vs. yours), an error taxonomy with 5 annotated traces, and a cost table.
- **Stuck points.** API cost of running k trials on both agent and simulator, reading trajectories, and overfitting prompts to 50 tasks (keep a held-out split).

## Candidate B4. Prior-authorisation packet agent on FHIR (healthcare admin, not diagnosis)

- **Problem.** Before a service is delivered, clinic staff must check whether the payer requires prior authorisation (PA), gather evidence from the chart, match it to coverage criteria, and submit.
  - AMA 2025 survey (n=1,000 physicians): practices complete **40 PAs per physician per week**, staff spend **13 hours per week** on them, and 40% of physicians have staff who work exclusively on PA. PDF loaded: https://www.ama-assn.org/system/files/prior-authorization-survey.pdf
  - Under CMS-0057-F, impacted payers must stand up FHIR **Prior Authorization APIs mostly by 1 Jan 2027**. Loaded: https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-prior-authorization-final-rule-cms-0057-f
  - YC companies working on this: Avelis Health (S25, "submitting prior authorizations"): https://www.ycombinator.com/companies/avelis-health (loaded). Splendor and Saffron are **[batch UNVERIFIED]**.
- **Why an agent.** It has to query a FHIR EHR across many resources, interpret coverage criteria text, decide what evidence is missing, and either request it or assemble the packet. It is multi-step with an uncertain evidence trail, and HITL is mandatory.
- **Environment and data.**
  - **MedAgentBench.** https://github.com/stanfordmlgroup/MedAgentBench (MIT; README via WebFetch). Paper: https://arxiv.org/abs/2501.14654; NEJM AI version: https://ai.nejm.org/doi/full/10.1056/AIdbp2500144
    - 300 physician-written tasks in 10 categories, 100 patient profiles with over 700k data elements, and a FHIR server in Docker (`jyxsu6/medagentbench`, port 8080).
    - Best v1 score: Claude 3.5 Sonnet v2 at 69.67%. Later reports cite about 91–98% with memory **[UNVERIFIED, secondary]**, so the benchmark is near saturation and should be the substrate, not the headline.
  - **Synthea** synthetic patients. Apache-2.0, Java 17+, exports FHIR R4, C-CDA, CSV and CPCDS (claims). https://github.com/synthetichealth/synthea and https://synthetichealth.github.io/synthea/ (loaded)
  - **CMS Coverage API** (NCD/LCD coverage criteria), no API key required. https://api.coverage.cms.gov/docs/release_notes (loaded; v1.5 Jun 2025 added LCD routes)
  - **Da Vinci PAS** FHIR implementation guide (the target submission format): https://build.fhir.org/ig/HL7/davinci-pas/ (loaded)
- **MVP.**
  1. Generate about 50 Synthea patients with PA-relevant orders (e.g. MRI, a GLP-1 drug).
  2. Agent reads the order, fetches the LCD/NCD criteria, queries FHIR for evidence, and outputs a criteria checklist with resource-level citations. Verdicts are "meets", "missing X" or "not required".
  3. A human approves.
  4. Evaluate against a hand-labelled answer key, and separately run MedAgentBench as a FHIR-tool sanity check.
- **Production extensions.**
  - PAS bundle generation
  - HIPAA posture: no PHI to third-party APIs (local models), audit trail, minimum-necessary access
  - Abstain and escalate
  - Payer-specific rules as config
- **Skills.** FHIR/REST tool use, policy-to-checklist reasoning, citation grounding, regulated-data handling.
- **Pitfalls.**
  - Synthea notes are thin. Real clinical narrative is missing, so evidence extraction is easier than in reality.
  - Medicare LCDs are not commercial payer policies.
  - Never present it as clinical decision-making.
  - FHIR-AgentBench (https://arxiv.org/abs/2509.19319) uses MIMIC, which requires PhysioNet credentialing, so it is not beginner-friendly.
- **Hiring signal.** Excellent for health-tech startups (rev-cycle and PA vendors, YC health) and for FDE roles with healthcare customers. FHIR fluency is rare.
- **Hard questions.** "How do you handle PHI with a hosted LLM?" "Which part is deterministic (coverage lookup) vs. judgment?" "What is your false 'meets criteria' rate, and why does it matter more than recall?"
- **Proof.** A live demo: order, then checklist with FHIR citations, then approval. Plus an eval table and a written HIPAA threat model.
- **Stuck points.** The FHIR resource graph (Condition, Observation, MedicationRequest), Synthea module config, and reading LCD text.

## Candidate B5. Insurance claim triage and adjudication agent (FNOL to decision with fraud signals)

- **Problem.** At first notice of loss (FNOL) the claim has to be triaged for coverage, severity and fraud flags, missing documents requested, and simple claims paid fast. Adjusters do this by hand.
- **Who has it.** YC RFS W27 names insurance claims explicitly. YC claims companies:
  - Solva (S25): https://www.ycombinator.com/companies/solva (loaded)
  - Avallon (claims-ops agents): https://www.ycombinator.com/companies/avallon-ai (loaded)
  - Hesper AI (P&C claims investigation end to end): https://www.ycombinator.com/companies/hesper-ai (loaded)
- **Why an agent.** Fraud scoring is an **ML classifier, not an agent**. Say so. The agent is justified for:
  - orchestrating evidence collection (asking the claimant for missing items)
  - applying policy rules across coverage, deductible and limits
  - calling the fraud model as a tool
  - routing to a human with a rationale

  InsClaimBench shows the hard part is composing the decision chain: atomic-rule accuracy reaches 95.48%, but rule-vector exact match peaks at 36.90%.
- **Data.**
  - **Vehicle insurance claim fraud** (Kaggle "fraud_oracle"): https://www.kaggle.com/datasets/shivamb/vehicle-claim-fraud-detection (loaded)
    - From an HF mirror I verified **15,420 rows, 33 columns, target `FraudFound_P`, 5.99% fraud**. Kaggle licence **[UNVERIFIED]**.
  - **InsClaimBench** (arXiv, 7 Oct 2026): https://arxiv.org/abs/2610.09671
    - 3,780 cases in 375 families across auto, property and health, with 86,656 atomic rule judgments.
    - Payout-decision accuracy is 74–80%, and joint decision-plus-amount accuracy is 47.5–73.2%.
    - Data release and licence are **[UNVERIFIED]**; check the paper's link.
  - Underwriting alternative: UNDERWRITE (https://arxiv.org/abs/2602.00456), a multi-turn, tool-augmented benchmark with noisy tools and imperfect users, where pass^k drops 20%. Availability **[UNVERIFIED]**.
- **MVP.**
  1. Train a gradient-boosted fraud model on fraud_oracle and report PR-AUC; it is imbalanced.
  2. Write about 10 policy wordings.
  3. Generate FNOL narratives from rows.
  4. Agent extracts facts, checks coverage, calls the fraud tool, requests missing documents from a simulated claimant, and outputs pay, deny or refer with reasons.
  5. Evaluate decision accuracy, plus the fraud-referral precision and recall trade-off.
- **Production extensions.**
  - Fairness audit (age, sex features)
  - Explanation logs for regulators
  - Adjuster review UI
  - Calibrated thresholds by $ exposure
  - Prompt-injection in claimant narratives
- **Skills.** ML plus LLM hybrid, decision chains, imbalanced eval, explainability.
- **Pitfalls.**
  - fraud_oracle is old and tabular, with no documents, so the narratives are synthetic.
  - Protected attributes need care.
- **Hiring signal.** Insurtech and claims startups, and FDE roles at vertical-AI firms. Shows you know when not to use an LLM.
- **Hard questions.** "Why not just the classifier?" "How do you avoid unfair denials?" "What is your referral rate, and what does it cost an adjuster team?"
- **Proof.** A decision-chain eval (per-step vs. end-to-end accuracy, mirroring InsClaimBench), a cost-and-referral table, and a fairness slice table.
- **Stuck points.** Writing realistic policy rules, and the class imbalance.

## Candidate B6. Contract playbook review and redline agent, plus a regulatory-change monitor

- **Problem.** Legal and procurement teams check incoming contracts against a playbook ("we accept liability caps ≥12 months' fees, never uncapped indemnity…"), redline deviations, and escalate.
- **Who has it.** Legal is $1.8B in Menlo 2026 (Harvey, Legora move to "agents that handle entire workflows… contract review").
- **Why an agent.** Clause extraction is a **pipeline**. The agent part is per-clause decisions against the playbook: choosing a fallback position, drafting the redline, checking cross-references (definitions, survival), and deciding when to escalate. Be honest that a well-built workflow plus LLM steps covers a lot of this.
- **Data.**
  - **CUAD v1.** https://www.atticusprojectai.org/cuad (loaded)
    - 510 commercial contracts, 13,000+ labels, 41 clause types, CC BY 4.0. HF: `theatticusproject/cuad` (cc-by-4.0). Paper: https://arxiv.org/abs/2103.06268
  - **ContractNLI.** https://stanfordnlp.github.io/contract-nli/ (loaded)
    - 607 NDAs, 17 fixed hypotheses; labels are entailed, contradiction or not mentioned, plus evidence spans. CC BY 4.0. Paper: https://arxiv.org/abs/2110.01799
  - **LegalBench:** 162 tasks; HF `nguha/legalbench` (cc-by-4.0). Paper: https://arxiv.org/abs/2308.11462. Use the contract subsets.
  - **Regulatory-change variant.** Federal Register API (https://www.federalregister.gov/developers/documentation/api/v1, loaded) and eCFR API (https://www.ecfr.gov/developers/documentation/api/v1, loaded). The agent watches new rules, diffs CFR sections, maps them to an internal control list, and opens tickets.
- **MVP.**
  1. Write a 10-rule NDA playbook mapped to the ContractNLI hypotheses.
  2. Agent reviews an NDA and outputs per-rule status with evidence spans, plus a redline (docx tracked changes) and an escalation list.
  3. Score status against the ContractNLI labels and evidence against the spans.
- **Production extensions.**
  - Clause-level citations
  - Confidence-based escalation
  - Matter-level privacy (no training on client data)
  - A version-diff of the counterparty's redline
  - Lawyer-in-the-loop accept/reject logging
- **Skills.** Long-document grounding, structured outputs, docx manipulation, eval on span-level evidence.
- **Pitfalls.**
  - CUAD and ContractNLI contracts come from EDGAR and are in pretraining data, so contamination is likely.
  - The playbook is yours, so expert validation is missing. Say so.
- **Hiring signal.** Legal-tech startups and FDE roles at Harvey-like firms. Big tech reads it as a "long-doc grounding plus eval" project.
- **Hard questions.** "How do you prove the agent didn't miss a clause (recall)?" "How do you handle non-standard definitions?" "Why an agent and not a classifier per clause?"
- **Proof.** A redlined docx demo, a per-rule precision/recall table, and an evidence-span F1.
- **Stuck points.** Long-context chunking, docx tracked changes, and mapping the playbook to labels.

## Candidate B7. E-commerce and procurement ops agent (store admin, supplier sourcing and negotiation)

- **Problem.** Ops staff update catalogues, fix orders and refunds in the store admin, source products, negotiate with suppliers by email, and keep inventory in stock.
- **Who has it.** YC procurement agents:
  - Waybill (sourcing, negotiation and logistics with human oversight): https://www.ycombinator.com/companies/waybill (loaded)
  - Tesora (S25, supplier discovery and communications over voice and email): https://www.ycombinator.com/companies/tesora (loaded)
  - Pollinate, Lumari **[UNVERIFIED pages]**
- **Why an agent.** The work is long-horizon, with partial observability, adversarial counterparties, delayed deliveries and state across days. This is exactly what a fixed workflow cannot handle.
- **Environments.**
  - **WebArena.** https://github.com/web-arena-x/webarena (Apache-2.0; README via WebFetch). Site: https://webarena.dev (loaded)
    - 812 tasks in total, on real self-hosted sites including **shopping admin** (an e-commerce CMS).
    - The original best GPT-4 agent scored 14.41% (https://arxiv.org/abs/2307.13854). Current SOTA is much higher **[not verified in this pass]**.
    - Setup is heavy: Docker images or an AWS AMI.
  - **Vending-Bench 2** (Andon Labs). https://andonlabs.com/evals/vending-bench-2 (loaded)
    - Run a simulated vending business for a year from $500. Suppliers are found via search and contacted by email, and they can be adversarial (bait-and-switch). Deliveries get delayed. Score is the final bank balance.
    - The current top average is about $16.8k; Andon estimates a "good" strategy at about $63k.
    - **Not self-runnable as far as I can verify.** Use it as the design pattern. Original paper: https://arxiv.org/abs/2502.15840
  - **Inventory data** for your own sim: DataCo Smart Supply Chain (Kaggle): https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis (loaded; licence and size **[UNVERIFIED]**)
- **MVP (choose one).**
  - (a) WebArena shopping-admin subset of about 50 tasks, comparing a browser agent with an API-tool agent.
  - (b) A mini "procurement sim": demand drawn from DataCo, 3 LLM suppliers with hidden reservation prices (one adversarial), 60 simulated days. The agent places POs, negotiates and handles a stock-out. Score profit and stock-outs over 5 seeds.
- **Production extensions.**
  - Spend limits and approval thresholds
  - Supplier-message injection defence
  - Memory and notes for long horizons
  - Run-to-run variance reporting
  - Cost per simulated day
- **Skills.** Long-horizon state and memory, simulation design, negotiation, variance-aware evals.
- **Pitfalls.**
  - You built the sim, so you set the difficulty (risk of self-grading). Publish the sim and seeds.
  - The WebArena setup is heavy on a laptop.
- **Hiring signal.** Commerce and procurement startups; AI labs like long-horizon evals. Distinctive.
- **Hard questions.** "How do you know the sim is realistic?" "Variance across seeds?" "What stops the agent overpaying an adversarial supplier?"
- **Proof.** Balance-over-time plots across seeds, a spend-guard incident log, and an open-sourced sim.
- **Stuck points.** Sim design scope creep, and Docker resources for WebArena.

## Candidate B8. Research reproduction and data-driven discovery agent

- **Problem.** Scientists and analysts need to reproduce a paper's result from its code and data, or test a hypothesis on a dataset.
- **Evidence it's paid for.** Menlo 2026 names biology and AI-for-research as the "next frontier". Research and data analysis is the #2 use case in the LangChain survey (24.4%).
- **Why an agent.** It installs dependencies, debugs failing code, explores data, and iterates under uncertainty. Pure code generation fails on environment breakage.
- **Benchmarks.**
  - **ScienceAgentBench.** https://arxiv.org/abs/2410.05080; HF `osunlp/ScienceAgentBench` (cc-by-4.0, n<1K)
    - 102 tasks from 44 papers in 4 disciplines. Output is a self-contained Python program.
    - The best agent at release solved 32.4%, or 34.3% with expert knowledge.
  - **DiscoveryBench.** https://arxiv.org/abs/2407.01725; HF `allenai/discoverybench` (odc-by)
    - 264 real tasks plus 903 synthetic tasks in 6 domains. The best system scored 25% at release.
  - **CORE-Bench.** https://arxiv.org/abs/2409.11363
    - 270 tasks from 90 papers. **CORE-Bench Hard is treated as "solved"**: on HAL (https://hal.cs.princeton.edu/corebench_hard, loaded) Opus 4.5 with Claude Code scores 77.78% raw, and 95.5% with manual validation.
    - Don't make it the headline; use it to illustrate that the scaffold matters.
  - **PaperBench.** https://arxiv.org/abs/2504.01848 (20 ICML papers, 8,316 rubric items, best 21.0% at release). Too expensive for a beginner.
  - **LAB-Bench:** 2,400+ biology MCQs, HF cc-by-sa-4.0 (https://arxiv.org/abs/2407.10362). Good for a tool-use sub-eval only.
- **MVP.**
  1. A sandboxed (Docker) code agent on 30 DiscoveryBench real tasks, or on a ScienceAgentBench subset.
  2. Report success, cost and failure categories (environment, data, reasoning).
  3. Add one improvement, such as an auto-retry with an error-memory tool.
- **Production extensions.**
  - Sandbox isolation and resource limits
  - Provenance of every number
  - Human checkpoints before claims
  - Contamination checks (post-cutoff papers)
- **Skills.** Sandboxed execution, iterative debugging loops, eval with rubric and LLM judges.
- **Pitfalls.**
  - Saturation (CORE-Bench) and contamination.
  - Release-time SOTA numbers are dated, so state the date.
- **Hiring signal.** AI labs and research-infrastructure startups; data-science-heavy big tech teams.
- **Hard questions.** "How do you stop the agent faking a result (reward hacking)?" "Judge reliability?" "Is the gain the scaffold or the model?"
- **Proof.** An eval table with costs, 3 annotated trajectories, and a sandbox design note.
- **Stuck points.** Docker sandboxes, per-task dependency hell, and LLM-judge calibration.

## Candidate B9. Sales/GTM CRM agent (lead qualification, quotes, case routing) on CRMArena-Pro

- **Problem.** Reps and ops staff qualify leads, route cases, build quotes (CPQ) and answer pipeline questions inside Salesforce. Data entry and lookups eat their time.
- **Who has it.** Menlo 2026: the sales category is $1.4B (Clay uses web agents to enrich accounts; Monaco is a self-updating CRM). Salesforce Research built the benchmark.
- **Why an agent.** It must run multi-object queries (SOQL/SOSL) across linked records, handle multi-turn clarification with personas, and respect **confidentiality**: agents show "near-zero inherent confidentiality awareness".
- **Benchmark.** **CRMArena-Pro.** Paper: https://arxiv.org/abs/2505.18878. HF: https://huggingface.co/datasets/Salesforce/CRMArenaPro (cc-by-nc-4.0, 1K–10K rows). Code: https://github.com/SalesforceAIResearch/CRMArena (CC BY-NC 4.0; README via WebFetch)
  - 19 expert-validated tasks across sales, service and CPQ, in B2B and B2C variants.
  - Top agents score about 58% single-turn and about 35% multi-turn. Workflow-execution tasks exceed 83%.
  - Original CRMArena (https://arxiv.org/abs/2411.02305) is 9 service tasks, with under 55% success even with function calling.
  - **Setup caveat:** it runs against Salesforce orgs, with credentials in `.env.example`. GUI access is "no longer publicly available". Whether you can run it fully locally is **[UNVERIFIED]**.
- **Recruiting and interview-scheduling ops:** I found **no real public dataset or environment**, so I do not recommend it as a project. A τ-bench-style simulator you write yourself would be self-graded.
- **MVP.**
  1. Run 3 task types (lead qualification, case routing, a policy-violation check) single- and multi-turn with a cheap model.
  2. Add a confidentiality guard (a field-level access policy tool).
  3. Report success, leak rate and the trade-off between them.
- **Production extensions.**
  - RBAC-aware tools
  - Audit logs
  - Write approvals
  - CRM-hygiene metrics
- **Skills.** SQL-like tool use over enterprise schemas, multi-turn evals, privacy guardrails.
- **Pitfalls.** NC licence, a dependency on Salesforce org access, and synthetic CRM data.
- **Hiring signal.** GTM-tech startups and Salesforce-ecosystem FDE roles. The confidentiality angle impresses enterprise-minded interviewers.
- **Hard questions.** "How does the agent know what a user is allowed to see?" "Multi-turn drop: why, and what fixed it?"
- **Proof.** A success vs. leak-rate chart before and after the guard.
- **Stuck points.** Salesforce org access and SOQL.

## Candidate B10 (domain 9). IT-ops / SRE / FinOps agent on ITBench, or a digital-worker agent on TheAgentCompany

- **Problem.**
  - IT help desk work: access requests, provisioning, incident triage.
  - SRE work: diagnosing Kubernetes incidents.
  - FinOps work: cost anomalies.
  - Menlo 2026 puts IT at $1.6B (Serval); ServiceNow holds 91% of the IT category.
- **Why an agent.** Diagnosis means many observability tool calls, forming hypotheses, and actions that carry risk (needing approval).
- **Environments.**
  - **ITBench** (IBM). https://arxiv.org/abs/2502.05352
    - 94 scenarios. At release agents resolved 13.8% SRE, 25.2% CISO and 0% FinOps scenarios.
    - Needs Kubernetes (kind) locally. Repo licence and current numbers **[UNVERIFIED: GitHub not checked]**.
  - **TheAgentCompany.** https://the-agent-company.com (loaded). Code: https://github.com/TheAgentCompany/TheAgentCompany (MIT; README via WebFetch)
    - 175 tasks in a simulated software company (GitLab, Plane, ownCloud, RocketChat). Needs 30+ GB disk.
    - Best agent at release completed 30% (https://arxiv.org/abs/2412.14161).
- **MVP.** A FinOps or CISO subset of ITBench, or about 20 TheAgentCompany admin and finance tasks. Use read-only tools first, then gated writes, and report resolution rate, unsafe-action count and time to diagnosis.
- **Production extensions.** Change-management approval, blast-radius limits, runbook retrieval, on-call handoff summaries.
- **Pitfalls.** Heavy infrastructure for a laptop, and the scenarios are simulated.
- **Hiring signal.** Big tech infra and SRE teams, and IT-automation startups.
- **Hard questions.** "How do you prevent a destructive remediation?" "How do you evaluate the root-cause hypothesis, not just the fix?"
- **Proof.** An incident replay demo, plus a table of resolution rate and unsafe actions blocked.
- **Stuck points.** Docker/Kubernetes resources and environment resets.

---

## Cross-cutting notes for the notebook

- **Saturation check before choosing.** τ²-bench telecom (about 90–98% pass^1), MedAgentBench v1 (about 90%+ reported with memory **[UNVERIFIED]**) and CORE-Bench Hard ("solved") are near ceiling for frontier models.
  - The portfolio angle should be **reliability (pass^k), cost with small or open models, safety and HITL**, not raw score.
  - Benchmarks with headroom: Vals Finance Agent (64%), CRMArena-Pro multi-turn (about 35%), InsClaimBench joint accuracy (47–73%), DiscoveryBench and ScienceAgentBench at release (25–34%), ITBench FinOps (0% at release).
- **Licences.** These are non-commercial (fine for a portfolio, not for a product): FinanceBench, CRMArena-Pro, and the HF copy of ContractNLI (`kiddothe2b/contract-nli`; the official ContractNLI page says CC BY 4.0).
  - Fully permissive: BPI 2019, CUAD, LegalBench, Synthea, MedAgentBench code, τ²-bench, WebArena, TheAgentCompany.
- **"Workflow suffices" honesty.** In B1, B5 and B6 the core is deterministic or classical ML. The agent belongs only in exception and judgment handling. Saying this in an interview is itself a signal, and it answers Gartner's agent-washing critique and Menlo's finding that only 16% of 2025 deployments were true agents.
- **Universal proof package.** For every project:
  - an eval table (success, pass^k, $ per task, p95 latency, HITL rate)
  - a failure taxonomy with annotated traces
  - a threat model (prompt injection via documents or emails)
  - a 3-minute demo video
  - a one-page write-up giving the business metric each eval metric stands in for

  This mirrors what LangChain's survey says production teams lack: only 52% run evals, though 89% have observability.
