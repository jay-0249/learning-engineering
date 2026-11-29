---
name: learning-content
description: >-
  Jayadeep's house rules for creating, revising or reviewing learning material in the Learning
  Engineering library: deep notebooks, guided labs, concept animations, deck slides, flash cards,
  portfolio and career guides, explainers, and the landing/hub pages. Use it whenever the task is to
  teach a topic (AI engineering, FDE or any other domain), add or improve notes/labs/animations/slides,
  check content quality, or publish to the site, even if the user doesn't name the skill. It captures
  the audience, the depth model, the evidence standard, the formats, the quality gates, the publishing
  workflow, and the decisions the user has already made, so they never have to repeat them.
---

# Learning content: house rules

These rules come from many sessions of feedback, so the user should never have to restate them.
But they are **defaults and working heuristics, not laws. Take them with a pinch of salt.**

## How to use these rules
- **Fit the content type.** A 60-second concept explainer, a deep notebook, a hands-on lab, an
  interview answer, a career guide and a landing page each need different trade-offs. Apply a rule
  only where it serves *this* piece, and say so when you deliberately depart from one.
- **Judgement over checklists.** If following a rule would make the content worse (more cluttered,
  less clear, less honest), don't. Explain the choice briefly.
- **The conversation wins.** A direct instruction in the current conversation overrides this skill.
- **It's a living document.** When the user's feedback refines, contradicts or adds to a rule, or
  a pilot shows a rule doesn't work, propose a small edit to this skill. Then log it in
  references/changelog.md with the date and the reason. Mark experimental rules "(trial)" until
  they've proven themselves.
- **Defer to stronger evidence.** As the Learning Engine (`engine/`) produces approved patterns, a
  rubric and a playbook, those supersede the matching sections here.

## Who it's for
- **The reader:** a motivated beginner who wants to become a **top 0.01% AI engineer** or AI
  **Forward Deployed Engineer (FDE)**. They may not know what a loss function is. Expert readers
  must still find it rigorous.
- **The user's goal:** build a repeatable system to learn *any* topic deeply, for themselves first,
  publishable later. Aim for content good enough to share, not a "for me only" quality.
- **Framing:** the user is *learning in public*, not posing as an expert. Never imply they are a
  top-0.01% engineer. "Top 0.01%" is the reader's aspiration.

## The non-negotiables
1. **Layered depth.** Make content easy for any level without losing rigour:
   - **Beginner layer:** plain words first, and define every term at first use.
   - **Practitioner layer:** the exact detail.
   - **Expert layer:** the formulas, trade-offs, failure modes, what production teams do, and an
     interview Q&A.

   Layering, never dilution.
2. **No single house style.** Storytelling, analogies and skits are tools, not defaults. Choose
   the explanation pattern that fits the concept type (see references/patterns.md). For important
   pieces, draft 2–3 treatments with different patterns and let the user pick.
3. **Evidence over assertion.**
   - **Sources:** check facts against primary sources (papers, official docs, configs, CVE
     databases).
   - **Vendor claims:** re-check them against independent evidence.
   - **Numbers:** work every one out in python3.
   - **Uncertainty:** label anything unverified as such, and soften it rather than guess.
   - **Dates:** date-stamp time-sensitive facts such as prices, model names and limits.
4. **Real over hypothetical.**
   - **Labs:** run real code on real or realistic data, and report measured results, including
     surprises and "bugs we hit".
   - **Projects:** use real-world problems, not chatbot or namesake-agent demos.
   - **Gaps:** say plainly what was *not* run, such as GPU work, paid platforms or missing
     accounts.
5. **Exercises with thinking shown.** Use diverse industries (healthcare, finance, retail,
   logistics, legal, not just one running example). Every answer has a "how to think" trail.
6. **Honest limits.** Every substantial piece states what it doesn't cover, what was estimated, and
   what may be out of date.
7. **Privacy.** Never send the user's name, email or personal details to outside services. Photos and
   personal info go public only with explicit approval, after discussing them first.

## Workflow for any new or revised piece
1. **Scope:** clarify the topic, the audience level and the format mix (references/formats.md).
   Ask only if the answer is genuinely open.
2. **Research and verify:** primary sources first, with numbers worked out in code. Keep the
   source trail *behind* the content rather than cluttering the main text.
3. **Choose the pattern:** shortlist patterns for the concept type. For flagship pieces, show 2–3
   short treatments before full production.
4. **Produce:** follow the format rules and the visual language (references/visual.md).
5. **Quality gate:** run references/quality.md. This includes rendering it and *looking* at it on
   desktop and phone, in light and dark, with no horizontal overflow and no console errors.
6. **Publish and wire in:** follow references/publishing.md. Add to the hub, the deck, flash cards
   and cross-links, update the README and STATE, then commit and push.
7. **Report:** what was made, the key numbers, what was verified, what wasn't, and what's next.
   Write crisp prose with no hype.

## Writing voice
- **Language:** British spelling, warm and precise, short sentences.
- **Density:** bird's-eye view first, details below; one idea at a time.
- **Avoid:** hype, filler, em-dash overuse, and walls of text. Use about 10 words on screen at a
  time in visual formats.
- **Openings:** open with the need or the problem, not an overview. Show something concrete
  within the first few seconds or lines.
- **Numbers:** prefer exact, odd, real numbers over round illustrative ones. Label anything
  illustrative as illustrative.

## Working style the user expects
- **Delegate heavy work.** Use subagents for analysis, research and bulk writing, to keep the
  main conversation clean. Route by model: cheap models for mechanical work, a strong model for
  judgement and synthesis, and a fable- or opus-class model only where judgement matters (see
  references/models.md).
- **Preview before publishing:**
  - Show screenshots or previews for visual changes, and discuss options before big or personal
    changes.
  - Don't add personal content (photos, credentials) without discussing it.
  - Always confirm destructive git operations.
- **Persist everything.** Keep work in the repository (github.com/jay-0249/learning-engineering)
  and keep `libraries/fde-prep/STATE.md` current. Scratch space is temporary.
- **Ask, don't assume,** when a choice is the user's: names, framing, what to make public.

## References (read the one you need)
- references/formats.md: notebook, lab, animation, deck slide, flash card and portfolio-guide rules.
- references/patterns.md: explanation patterns and how to choose one, plus the rubric.
- references/visual.md: palettes, typography, motion, light/dark and the site design system.
- references/quality.md: the pre-publish checklist and verification commands.
- references/publishing.md: repository layout, build, site, artifacts, deck, hub and flash cards.
- references/models.md: model routing, cost budgets and subagent briefs.
- references/changelog.md: how these rules evolved; append each refinement.
