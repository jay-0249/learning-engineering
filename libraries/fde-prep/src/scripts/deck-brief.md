# Brief: beginner primer + exercise slides for the deck "AI Engineering in a Week"

Deck folder: /tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/deck/project
- Slides are HTML fragments in `slides/<id>.html`, each exactly one `<section id="<id>">…</section>` (optionally with a class such as `notebook` or `divider`), rendered at 1920×1080 with `deck.css`. Speaker notes go in a final `<aside>…</aside>` inside the section.
- Read `deck.css` and study these existing slides as templates for layout and tone: `facts.html` (row table), `m-hygiene.html` (lbar list), `x-found.html` (card grid g3), `a-recap.html` (notebook sticky notes), `a-loop.html`, `e-graders.html`. Use ONLY classes that exist in deck.css (plus inline style for gap/width/font-size tweaks like the existing slides do). No new CSS files, no scripts.
- DO NOT edit deck.json or any existing slide. Only create the new slide files listed in your task.

Reader: a motivated BEGINNER who wants to become a top 0.01% AI engineer and pass AI Forward Deployed Engineer interviews. They may not know basic terms.

For each chapter you are given, create THREE slides:
1. `<chap>-start.html` — "Start here" primer. Eyebrow like `<p class="eyebrow">CHAPTER N · START HERE · PLAIN ENGLISH</p>`, an h2 title, then 5–6 core ideas of that chapter explained from zero (each: the idea in one plain sentence + a tiny concrete example or analogy, ~25–40 words). Use a g3/g2 grid of cards or lbar rows. Speaker-notes `<aside>` with a slightly longer explanation and a suggested 10-minute hands-on.
2. `<chap>-ex.html` — "Exercises": three problems from three DIFFERENT industries (never insurance/Harbor Mutual; pick from healthcare, retail, banking, logistics, education, legal, manufacturing, energy, media, SaaS support, government, travel, telecom, agriculture, gaming), difficulty: one warm-up, one applied (with numbers), one interview-level. Each shows [Industry · Level] and the question concisely. Add a small note: "Try first — answers on the next slide."
3. `<chap>-ans.html` — "Answers & how to think": for each of the three: 2–4 terse "how to think" steps, the answer (with arithmetic if numeric), and the common trap. Must fit on one slide: be concise (use ~24–28px text via inline style if needed, like existing dense slides).
All numbers must be correct: compute with python3 and double-check. Mark illustrative numbers as such. Don't contradict existing slides in the chapter (read them first). British spelling.

## Fit check (mandatory)
Render only your slides with:
  cd /tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/preview && NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node pv2.js ../deck <id1> <id2> ...
It prints `OVER <id> | <bottom px> | …` for any slide whose content bottom exceeds 925 px, then screenshots each id to `<id>.png` in that folder. Fix every OVER (trim text, reduce font size modestly, tighten gaps) and LOOK at each PNG with the Read tool to confirm nothing overlaps, clips or is unreadable. Repeat until clean.

Report: files written, the chapter ids, the exercises (industry, level, one-line), numbers verified, and confirmation that pv2 shows no OVER and you inspected every PNG.
