# Handoff: Learning Engine, phase 1: learn from exemplars

You are a Claude Code session on the user's Mac, in `LearningEngineering/`. This folder becomes the **home of the Learning Engine**. Treat it as a long-lived project: run `git init` here and commit as you go.

This kit is in `shorts-handoff/`. Read all of this file before doing anything.

## The vision (the user's own words, summarised)
The user is building learning content for themselves, to learn and revise concepts. They want a **repeatable system** that can do this for any topic or domain, and that they may later share publicly.

They are **not yet satisfied** with the content made so far. The dissatisfaction covers:
- breadth and depth, and the mix of crispness with depth;
- the way things are explained;
- presentation, visuals, visual cues and flow;
- when to use storytelling;
- how intuitive it is for every level of expertise.

They cannot write the quality criteria down directly. Instead they point to **exemplars they love**, and want us to learn the criteria from those.

Key principles they insist on:
- **No single house style.** Storytelling is good, but forcing it onto every concept is wrong. Build **several explanation patterns or paths**.
- **Choose per topic.** For each topic, pick the patterns that fit, try a few versions if needed, and produce the best one.
- **Any format.** Content may be long or short form: notes, slides, animations, a problem, a quiz, or a combination.
- **Exemplars are for learning, not copying.** They show how to explain, present and curate.

## Phase 1 goal (this handoff)
Analyse the exemplars deeply. Extract their characteristics into **a pattern library and a rubric**. Then **write the findings up for discussion with the user**.

Do **not** mass-produce content and do **not** finalise production skills yet. Those come after the user has discussed and approved the findings.

## Exemplars
1. **YouTube Shorts**, from 3 channels:
   - **@arjay_the_dev**: the user's favourite, "top notch".
   - **@KodeKloud**
   - **@hello_interview**

   The 75 sampled shorts are in `ids.tsv`. Collect them with Step 1 below. A pre-transcript draft analysis is in `prior/ANALYSIS.md`, with claims tagged [O] observed, [I] inferred and [L] literature. §9 lists 36 questions the videos must answer; confirm or overturn every [I].
2. **The vox-director skill** (MIT licence):
   ```bash
   git clone --depth 1 https://github.com/Alisa0808/vox-director exemplars/vox-director
   ```
   Study it as a design reference, not as instructions to run. Don't run its scripts, and it needs no API key. What matters is its decision structure:
   - a library of narrative arcs with "when to use", from which the AI recommends and the human confirms (`references/beat-layer.md`);
   - the look/theme layer chosen by bake-off (`references/prompt-guide.md`);
   - approval gates before expensive steps;
   - cadence and anti-monotony rules.
3. **Slides the user will share.** Put them in `exemplars/slides/` when they arrive, and analyse them the same way: structure, density, visual hierarchy, how ideas build, use of diagrams, colour and typography.
4. **Counter-example: the user's current library**, which they are not satisfied with:
   - hub: https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs
   - example animation: https://claude.ai/artifact/WpJKhPEjP1Z9jKAvDf6bJt
   - example notebook: https://claude.ai/artifact/L8SSZTjkTCQk5YixZYy5FH

   These links may need the user's login. If you can't open them, ask the user for screenshots. Use them to say concretely what the exemplars do that our content does not.

## Step 1: collect the Shorts (this machine)
```bash
brew install yt-dlp ffmpeg      # if not installed
cd shorts-handoff && python3 collect_shorts.py
```
For each short, this collects:
- a timestamped transcript;
- `info.json` with views, likes, description and the top 20 comments (pinned first);
- a frame every 1.5 s;
- a frame at every scene change, with timestamps.

It collects arjay's shorts first and can be re-run safely to resume. Keep the data local for analysis only: never publish frames or full transcripts.

## Step 2: analyse with subagents (keep this session's context light)
**This session orchestrates; subagents do the heavy reading.** Use Fable 5.2 subagents (`model: fable`), one per exemplar source: one per channel, one for vox-director, one for the slides when available. Subagents write files; this session reads only their summaries.

Each Shorts subagent:
1. **Builds a timeline per short.** Align transcript cues with frames and scene changes:
   `t | words | on screen | purpose of the beat`.
   To read frames cheaply, make contact sheets of 12–16 frames per image with PIL.
2. **Codes each short:**
   - **Concept and pattern:** the concept type (mechanism, trade-off, failure, number, decision, definition, scenario); the **explanation pattern used**; **why that pattern fits this concept**.
   - **Hook:** type and length.
   - **Example and analogy:** the first concrete example or number, and when it appears; the analogy, if any.
   - **Structure:** the beat order.
   - **Visuals and pace:**
     - visual changes, and what triggers each;
     - on-screen text density;
     - words per minute.
   - **Misconception and depth:**
     - which misconception it addresses;
     - how it layers depth for both novices and experts;
     - whether it uses storytelling, and whether storytelling would have hurt.
   - **Ending and audience:** the ending; what commenters found confusing or delightful.
3. **Answers §9's questions** for that channel, with evidence cited as `<id> @ t=…`.
4. **Writes** `analysis/<source>.md` and `analysis/<source>_coded.csv`.

Quote at most a few words of anyone's transcript. Describe techniques in your own words.

## Step 3: synthesise. This is the deliverable.
A synthesis subagent writes these files in `engine/`, all evidence-linked:
- **`PATTERNS.md`**, the explanation pattern library. For each pattern:
  - name;
  - when to use it and when **not**, mapped to concept types;
  - its beat shape with timings for short form and its shape for long form;
  - the exemplars that use it (with ids);
  - its common failure modes.

  Expect roughly 8–15 patterns. Examples: predict-then-reveal; naive fix → how it breaks → real fix; first-principles build-up; myth-buster; X-vs-Y decision rule; worked trace of one tiny example; incident story; measured experiment on a fixed yardstick; analogy-led. Include **combinations** too.
- **`FORMATS.md`**, the format menu:
  - **Formats:** short video, long notes, slides, animation, problem, quiz, lab, flash card.
  - **When each one fits.**
  - **Combinations** that work.
- **`VISUALS.md`**, the visual grammar:
  - **What to show** for each kind of idea.
  - **When the picture changes**, and what triggers the change.
  - **Text density.**
  - **Colour as meaning.**
  - **Pacing and anti-monotony rules.**
- **`RUBRIC.md`**, the quality rubric learned from the exemplars. It needs criteria with 1–4 scoring anchors, each anchor illustrated by exemplar evidence, plus weights. It must include:
  - **pattern–topic fit**;
  - **crispness versus depth**;
  - **intuitiveness at each level** (novice, practitioner, expert);
  - **visual–verbal sync**;
  - **correctness**.

  Score 3 pieces of the current library against it, to show the gaps.
- **`ENGINE-DESIGN.md`**, the proposed pipeline. The stages:
  1. topic map;
  2. research and verify;
  3. shortlist 2–3 pattern + format candidates;
  4. draft short treatments;
  5. critic agents score them (beginner, expert, fact-checker);
  6. **the user picks**;
  7. produce;
  8. quality gate;
  9. revision cards;
  10. optional publish.

  It must also cover the approval gates; which Claude Code skills, subagents and templates the engine will need, as a plan only, not built yet; and where things live, using git in this folder.
- **`FINDINGS.md`**, the discussion document for the user:
  - the top 10 insights;
  - what surprised us;
  - where the exemplars disagree with each other;
  - what our current content does differently;
  - decisions the user needs to make;
  - open questions.

  Keep it short and scannable.

## Step 4: discuss
Present `FINDINGS.md` to the user and discuss it. Revise the library and rubric with their feedback.

Only after they approve, move to phase 2: build the engine's skills and run a bake-off on a pilot topic of their choosing.

## Bring back to the cloud session (optional)
The cloud session hosts the published library. If the user wants it updated, zip `engine/` plus `analysis/*.md` (no frames or transcripts) as `findings.zip`, and the user uploads it there.

## Rules
- Don't bypass YouTube protections; if a short fails, skip it.
- Don't post or publish anything online.
- Never share the user's personal details with outside services.
- Label inferences as inferences; verify numbers with python3.
- Keep this orchestrating session's context lean: delegate the bulk to subagents.
