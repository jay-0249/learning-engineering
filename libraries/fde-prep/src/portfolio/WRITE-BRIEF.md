# Writing brief: "Portfolio Projects & Growth Path" notebook

Today is 26 Nov 2026. Audience: a beginner aiming to become a top 0.01% AI engineer or AI forward-deployed engineer (FDE), and the coach who guides them.

The goal is projects where an agent is genuinely warranted, that get the candidate shortlisted by startups and big tech, and that let them shine in interviews and hiring-manager calls.

Read first, in full:
- `portfolio/COACH-PLAN.md`: the design. Follow it.
- `portfolio/research-A.md` and `portfolio/research-B.md`: the only source of facts, numbers and links. Use them; never invent. Keep their ⚠️ and [UNVERIFIED] caveats.
- `STATE.md` (in the scratchpad): the library URLs, for linking notebooks, labs and Concepts in Motion.
- `notes/cc-body.html`: the house HTML style. Copy its markup patterns exactly, using only these classes:
  `pg`, `num`, `box` (variants `y`, `b`, `p`), `grid g2`, `tbl`, `mono`, `muted`, `sub`, `lh`, `ladder`, `qa` (details/summary), `gloss`, and `details class="xp"` for "Go deeper" panels.

Scratchpad root: `/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad`

## House rules
- **Layered depth:** plain words first, every term defined at first use, and an everyday analogy where it helps. Then the practitioner detail. Then a folded expert layer: `<details class="xp"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="xpb">…</div></details>`. Rigour is never diluted.
- **Writing:** British spelling, warm and precise, no hype, no em-dash overuse. Tables must wrap on phones (no wide fixed widths); long inline code should be breakable.
- **Links:** every external link uses `target="_blank" rel="noopener"`.
- **Labelling:** label synthesis as synthesis, e.g. "our read of these sources".

## Shortlist: 13 projects, 6 areas (ids p1–p13)

| Area | Id | Project | Research ref |
|---|---|---|---|
| Software engineering | p1 | Issue-to-patch agent with rigorous evals | A1 |
| | p2 | Java 8→17 migration agent | A2 (fold A3 CI/flaky triage in as an extension) |
| Data | p3 | Data-analysis agent on payments data (DABstep) | B1 in research-A |
| | p4 | Text-to-SQL agent that asks before it guesses | B2 in research-A |
| IT ops & security | p5 | Incident root-cause agent, RCAEval → AIOpsLab remediation with an approval gate | C1 |
| | p6 | Security-alert investigation agent (ExCyTIn-Bench) | D1 (mention D2 CTF/CyberGym as an alternative) |
| Multi-app / web | p7 | Multi-app API agent (AppWorld) | E1 (mention E2 WorkArena/WebArena) |
| Finance | p8 | Accounts-payable 3-way-match exception agent | research-B B1 |
| | p9 | SEC-filing analyst agent | B-B2 |
| Customer & health ops | p10 | Policy-bound customer-ops agent, reliability first (τ²-bench) | B-B3 |
| | p11 | Prior-authorisation packet agent on FHIR | B-B4 (mention B5 insurance claims as an alternative) |
| Legal & research | p12 | Contract playbook review and redline agent | B-B6 |
| | p13 | Research reproduction / data-discovery agent | B-B8 |

"Also considered" table: B5, B7, B9, B10 and A-D2, A-E2, each with a one-line reason.

---

## Writer P: project cards
**Output:** `portfolio/projects-body.html`. This is a sequence of `<section class="pg" id="pN">` blocks, p1–p13, plus `id="also"`.

Each card follows COACH-PLAN's per-project card, all 9 parts, in this order:
1. **Header:** project name, area tag, a difficulty/level tag (L2/L3/L4), time estimate, and a target-role line (startup / big tech / FDE).
2. **The real problem:** who has it, with evidence links.
3. **Why an agent:** honest about where a workflow is enough.
4. **Data / environment:** a small `tbl` with link, licence, size, what's scored, best reported score, and setup cost.
5. **Build ladder:** a `ladder` with MVP → Credible → Production-grade, each with a "done when" test.
6. **Proof artefacts.**
7. **Where people get stuck:** each stuck point with a coach's nudge, a hint rather than the answer.
8. **Resume bullets:** 2 templates with [metric] slots.
9. **Interview pack:**
   - a 60-second pitch;
   - the 3 hardest questions, each as a `qa` with a "how to think" answer;
   - one system-design extension.
10. **Signal map:** startup / big tech / FDE.
11. **Library links:** notebooks, labs and animations that teach the skills.
12. **One "Go deeper" panel.**

Keep each card dense but readable (roughly 900–1,400 words).

## Writer C: coaching, growth path, framing
**Output:** `portfolio/coach-body.html`. These are `<section class="pg">` blocks with the ids below.

- **`bird`: Bird's-eye view.** What this notebook gives, how to use it as a candidate and as a coach, and the 13 projects at a glance in a table (area, level, time, best for). Link to the project sections as `#p1` etc.
- **`primer`: ◎ Start here.** What makes an agent project credible versus "agent-washing" (Gartner's term; cite as reported). Cover workflow vs agent, what evals, pass^k, traces and cost mean, and the industry data points from the research (Menlo, LangChain, Anthropic Economic Index), with caveats.
- **`hire`: What hiring managers value.** Startup vs big tech vs AI-lab FDE, from research-A, with the synthesis labelled. Cover the resume screen, the hiring-manager call, the technical deep-dive, and the red flags.
- **`choose`: Choosing your 2–3 projects.** A portfolio-mix matrix by target role, background and hours per week, plus 3 worked example portfolios.
- **`coach`: The coach's playbook.** Weekly check-in agenda; stage gates; a one-page scoping doc template; a weekly update template; a review rubric (1–4 × 6 dimensions, with descriptors); how to give hints without doing the work; mock-interview script.
- **`story`: From project to story.** STAR with decisions and trade-offs; answering "why not just a workflow?"; talking about failures; the 60-second pitch formula; README and write-up structure; demo-video script.
- **`path`: Growth path, novice → top 0.01%.**
  - L0–L5 per COACH-PLAN, each with competencies, behaviours, what to study (real library links), which of p1–p13 fit, proof of level, and rough time.
  - Be honest that L5 takes years.
  - Use research-A's "Progression and top-tier traits", with citations.
- **`matrix`: Competency matrix.** 14 skill rows × L1–L5 observable behaviours.
- **`self`: Self-assessment.** A checklist per level using checkboxes. Optional: save the state in `localStorage`, wrapped in try/catch. If you do, put the small `<script>` at the end of this section.
- **`diagnose`: How a coach diagnoses level in one session.** Questions to ask, artefacts to inspect, and how to set a 6-week plan, with one worked example.
- **`exercises`: ✎ Exercises.** 8 coach-scenario exercises across industries as `qa` with "how to think" trails, e.g. "eval says 95% but demo fails"; "candidate wants to build a chatbot"; "startup HM asks about cost".
- **`gloss`: Glossary.**
- **`sources`: Sources.** All links used, grouped.

Add "Go deeper" panels in `primer`, `hire`, `path` and `coach`.

---

## Both writers
- Output body fragments only: no `<html>`, `<head>` or `<style>`. The coordinator assembles the page with the house head and checks it.
- Before finishing, validate the HTML is well formed: run `python3 -c` with html.parser and count tags.
- Report the section ids written and any facts you softened.
