---
name: learn-anything
description: >-
  A general method for learning any topic deeply and turning it into material you can revise and
  share: frame the goal, map the domain, find and vet sources, learn from the best explainers, plan a
  path, explain each concept with a fitting pattern, practise on real problems, check understanding,
  refine (fact-checks, case studies, glossary, critic review), and prove it. Use it when the user wants to learn, master or get up to speed on a subject
  (technical or not), build a study or research plan, evaluate learning resources, or design how to
  explain a topic, even if they don't call it a "learning plan". For the Learning Engineering
  library's own formats and site, also use the ai-engineering-library skill.
---

# Learn anything

This is a method distilled from how the Learning Engineering library was built. The steps are
defaults, not a ritual: scale them to the stakes and the time available, skip what doesn't serve
the goal, and refine the method as you go (references/changelog.md). Take it with a pinch of salt.

## 1 · Frame: what does "learned" mean here?
Settle these before collecting anything. Ask only for what you can't infer.
- **Goal:** pass an interview, ship a project, teach it, make decisions, or simply be curious?
- **Starting level and time:** for example, a beginner with 10 hours a week for 6 weeks.
- **Proof:** what would show it's learned? Concrete artefacts, such as "explain X to a novice in 2
  minutes", "build Y that passes Z", or "score ≥ N on a real benchmark or exam".
- **Audience:** just me, or shareable later? Shareable raises the bar on sourcing and polish.

## 2 · Map the domain
Build the territory before diving in (references/mapping.md).
- **Concept graph:** the core ideas, their prerequisites, and what builds on what.
- **Level ladder:** what novice, practitioner and expert look like here, grounded in real
  curricula, career ladders, exams or job descriptions.
- **Question bank:**
  - the questions practitioners actually ask;
  - common misconceptions;
  - where experts disagree;
  - what changes fast and must be date-stamped.

## 3 · Source: find, vet, triangulate
See references/sourcing.md.
- **Tiers:** primary sources (papers, specs, official docs, data, standards) → practitioners who
  ship → the best explainers → community discussion.
- **Vetting:** check every claim that matters against a primary source, and check vendor or
  interested claims against independent evidence. Recompute numbers yourself, and record what
  couldn't be verified.
- **Search widely:** official sites, papers, engineering blogs, standards bodies, courses, forums,
  video channels, datasets and benchmarks.
- **Respect limits:** where a site blocks automated access, work around it legitimately, or ask the
  user to fetch it from their own machine. Never bypass protections.

## 4 · Learn from exemplars
Find the people and resources that explain this domain best, and study *how* they do it, not just
what they say (references/explaining.md → "Studying exemplars"). Extract patterns and a rubric, and
let the user's taste set the bar.

## 5 · Plan the path
See references/templates.md → learning plan.
- **Ordering:** follow the concept graph, starting where the learner is.
- **Interleave modes:** read → see → build → recall, for each chunk.
- **Milestones:** each one ends in a proof artefact, not "finished chapter 3".
- **Size the plan:** time-box it, and plan revision with spaced repetition from day one.

## 6 · Explain each concept with a fitting pattern
- **Choose by concept type:** mechanism, trade-off, failure, decision, number or landscape. Don't
  use one style for everything (references/explaining.md).
- **Layered depth:** plain words and a concrete example first, then the exact detail, then the
  expert layer (formulas, edge cases, what practitioners actually do).
- **Open with the need:** start with the problem, and be concrete within seconds. Use real numbers
  at toy scale, and keep one idea on screen at a time.

## 7 · Practise for real
See references/practice.md.
- **Build or do the real thing:** a project, a lab, a worked problem, a real case.
- **Exercises across contexts:** use different industries or settings, with the reasoning shown, so
  the transfer goes beyond the first example.
- **Retrieval and spacing:** use flash cards and self-testing, and revisit on a schedule.

## 8 · Check understanding
- **Teach it back:** explain it cold to a novice. If you can't, find the gap.
- **Predict, then check:** before looking up an answer or running the experiment, predict the
  outcome.
- **Compare with the exemplar:** write your own explanation first, then compare it with the best one
  you found.
- **Score against the rubric:** ask what's missing, what's wrong and what's unclear.

## 9 · Refine
Run separate passes, each with one job (references/refining.md):
- **Fact-check:** list every claim, verify it, and correct, soften or remove what fails.
- **Case studies:** use real cases, with the evidence graded (Supported / Mixed / Disputed /
  Unverified).
- **Glossary:** every term defined, with one name per idea.
- **Clarity and crispness:** cut what doesn't help understanding.
- **Depth:** make sure every level is served.
- **Critic review:** beginner, expert and fact-checker reviewers, before the user sees it.
- **Currency:** date-stamp fast-moving facts and plan when to re-check them.

## 10 · Prove, share, iterate
- **Produce the proof artefacts** from step 1. Write up what you learned, including surprises and
  mistakes. Learning in public is honest and compounding.
- **Collect feedback,** update the materials, and log changes to the method itself in
  references/changelog.md.

## Working style
- **Delegate:** hand bulk research and analysis to subagents with clear briefs, and keep the
  synthesis close. Use the cheapest model that does each job well.
- **Persist:** keep everything in a versioned place (git), not in temporary session storage.
- **Be honest:** separate observed from inferred, and verified from unverified, every time.
