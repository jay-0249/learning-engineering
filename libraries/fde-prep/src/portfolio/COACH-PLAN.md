# Portfolio projects notebook: coaching design (for the writer)

Goal: the candidate gets shortlisted (resume screen) by startups and big tech, and performs well in technical interviews and hiring-manager calls. Phase 1 picks great projects (research-A.md, research-B.md). Phase 2 coaches the candidate through building and presenting them.

## Per-project card (one section per project)
1. **The real problem:** who has it, with evidence, and why it matters (money, time or risk).
2. **Why an agent:** where a plain workflow is enough, and where agency earns its keep. Be honest.
3. **Data / environment:** links, licence, setup cost, and what gets scored.
4. **Build ladder:** each rung is a checkpoint, with a "done when" test:
   - **MVP (week 1–2):** a narrow slice, end to end.
   - **Credible (week 3–4):** evals with numbers, pass^k, tracing, a cost table, failure analysis.
   - **Production-grade (stretch):** human approval, guardrails, idempotent writes, security review, monitoring, CI eval gate.
5. **Proof artefacts:** README with an architecture diagram, an eval report, trace screenshots, a cost/latency table, a 3-minute demo video, and a "what I'd do next" note.
6. **Where people get stuck:** each stuck point with a coach's nudge, a hint rather than the answer.
7. **Resume bullets:** two templates with metric slots, e.g. "Built X that did Y; measured Z on N cases; cut cost by C".
8. **Interview pack:**
   - a 60-second pitch;
   - the 3 hardest hiring-manager or senior-engineer questions, each with a "how to think" answer;
   - a system-design extension question ("now 100× the volume / multi-tenant / regulated").
9. **Signal map:** what it says to a startup, to big tech, and to an AI-lab FDE role.

## Cross-cutting coaching sections
- **Choosing your 2–3 projects:** a portfolio-mix matrix covering one depth project, one domain project and one breadth or "shipped to real users" project. Pick by target role (startup, big tech, FDE), background, and time per week.
- **The coach's operating rhythm:**
  - **Weekly check-ins:** show the trace, the eval number and the cost; what broke; next experiment.
  - **Stage gates:** scoping doc → MVP demo → eval review → write-up review → mock interview.
  - **Templates:** a one-page scoping doc, a weekly update, and a review rubric scored 1–4 on problem framing, agent design, evals, reliability, cost, communication.
- **Red flags reviewers spot:**
  - a chatbot wrapper, or "agent" in name only;
  - no evals or vanity metrics;
  - a demo that only works on one cherry-picked input;
  - leaked keys, unbounded loops, or no cost numbers.
- **From project to story:** STAR plus the trade-offs told as decisions; handling "why not just a workflow?"; and talking about failures honestly.
- **What startups vs big tech want:** use the research.
- **Exercises:** coach-style scenarios, e.g. "the candidate's eval shows 95% but the demo fails — what do you ask?", each answered with a "how to think" trail.

## Growth path: novice → top 0.01% (user request, ties the whole library together)
- **Levels L0–L5**, each with competencies, typical behaviours, what to study (exact notebooks, animations and labs in the library, with links), which portfolio projects fit, the proof that you're at this level, and rough time at ~10–15 h/week:
  - **L0 Novice:** Python, APIs, git; what an LLM is.
  - **L1 Builder:** prompts, structured output, simple tool calls, a basic RAG; runs the labs.
  - **L2 Engineer:** evals with real statistics, tracing, cost; reliable agents with retries and human approval; first credible portfolio project.
  - **L3 Senior:** system design for agents at scale, security (the lethal trifecta), inference economics, fine-tuning decisions; 2 deep projects with real users or real benchmarks; can lead a customer engagement (FDE).
  - **L4 Staff:** sets eval strategy and architecture for a team, writes publicly, reads papers weekly and reproduces results, contributes to open source.
  - **L5 Top 0.01%:** original contributions (benchmarks, widely used OSS, published findings), taste and judgement under ambiguity, teaches others, known for shipped impact. Be honest that this takes years and rests on deliberate practice and output, not courses.
- **Competency matrix:** rows are the skills (fundamentals, model internals, prompting and context, RAG and data, agents and orchestration, evals and statistics, observability and reliability, security, inference and cost, fine-tuning, product and UX, customer and FDE skills, communication and writing, research literacy); columns are L1–L5, with observable behaviours in each cell. Add a self-assessment with a printable or tickable checklist.
- **Deliberate-practice loops:** weekly paper reproduction, a public write-up per project, code reading of top OSS, mock interviews, teaching. Keep a log.
- **Coach view:** how a coach diagnoses a candidate's level in one session (questions to ask, artefacts to look at) and sets the next 6-week plan.
- **Sources:** what distinguishes exceptional AI engineers, according to credible practitioners and labs. Cite them; no invented quotes.
