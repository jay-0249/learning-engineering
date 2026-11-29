# Brief: animated concept explainers ("Concepts in Motion")

Goal: for important AI-engineering concepts, build beautiful step-through animations that anyone (a motivated beginner)
can follow, and that double as flash revision. Think of a great teacher at a whiteboard: one idea per step, motion that
shows cause and effect, real numbers, no fluff. Today is 25 Nov 2026.

Folder: /tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/anim
- Shared framework (do NOT edit): anim.css (Anthropic palette tokens + components, light/dark), anim.js (Motion.player step player,
  Motion.el/clear/lerp/ease/seg/wide/flips helpers). Read both fully.
- Gold-standard exemplar: c/kv-cache.html. COPY ITS STRUCTURE EXACTLY for every page you make: head (fonts, ../anim.css),
  crumb back to ../index.html, h1, lede, .stagecard (svg stage + caption + controls), .grid2 with "Remember this" (class remember)
  and "Numbers that matter" (or "Common mistakes" if the concept has no numbers), "Flash revision" with 4–6 .flip cards,
  .foot with links to the deeper notebooks, then <script src="../anim.js"></script> and your inline script.
- Each page is a complete standalone HTML document saved as c/<slug>.html (lowercase-hyphen slug).

## Drawing rules (learned the hard way on the exemplar)
- Draw in units ≈ CSS pixels: desktop viewBox "0 0 1000 562" (16:9), phone viewBox "0 0 360 480" (3:4, the stage switches
  aspect at ≤640px). Choose with Motion.wide(). Design a separate compact layout for phone — never just shrink the desktop one.
- Text sizes: desktop 15–22, phone 12.5–16 (anything smaller is unreadable). Headline inside the stage: desktop 22, phone 16.
- Colours ONLY via tokens in style attributes: style="fill:var(--clay)" etc., and text classes t-ink / t-muted
  (never literal hex; never fill="var(..)" presentation attributes). Palette: --clay (accent, the "active/new" thing),
  --sky (keys/inputs/info), --olive (values/outputs/success), --amber (warnings), --mid/--line (neutral). Soft variants for fills.
- Fill the stage: content should use most of the drawing area; avoid tiny drawings in a corner, overlapping labels, lines that
  cross boxes. Every step's draw(svg,t,M) redraws the whole frame from scratch and must look complete at t=1 (the page renders
  step 1 at t=1 at rest, and reduced-motion users only see t=1).
- 5–8 steps per concept. Each step: a short title, a 1–3 sentence body (HTML allowed: <b>), and motion that shows the idea
  (things moving, growing, lighting up, counters ticking). Use M.seg(t,a,b) to stage sub-animations within a step.
- Use real, correct numbers and formulas; worked examples small enough to verify. Verify every number with python3.
  Use the same facts as the library notebooks; where you cite a specific model's config or a paper's number, it must be right.
- Writing: plain English for a beginner, British spelling, define jargon at first use, warm and precise, no hype.

## Check your work (mandatory, for every page)
A static server is running: http://localhost:8765/ serves this folder (if not, run: cd <folder> && python3 -m http.server 8765 &).
Screenshot script: NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node /tmp/animshot.js http://localhost:8765/c/<slug>.html /tmp/<slug> <N>
  (clicks Next N times, then screenshots desktop light + phone dark, prints scroll width and JS errors).
For each page: run it for several N values (e.g. 0, 2, last), LOOK at /tmp/<slug>-desk.png and /tmp/<slug>-phone.png with Read,
fix overlaps/clipping/tiny text/empty areas/errors, and repeat until clean. sw must equal w (1280 / 390) and errors must be [].

## Deliver
Only your assigned c/<slug>.html files (don't touch others). Report: slugs + titles, step titles per page, numbers verified,
and confirmation of clean screenshots (desk+phone) with no JS errors.

## Notebook links for the .foot (use the relevant ones; open in new tab)
Transformers https://claude.ai/artifact/Ghh5VQVFdTbfKffmQJPU3t · Inference https://claude.ai/artifact/L8SSZTjkTCQk5YixZYy5FH ·
ML→AI https://claude.ai/artifact/8LB1ab31D6LRUv2U56NswZ · Fine-tuning https://claude.ai/artifact/NumLYKQ2ytnF1Uc4EXALZh ·
Statistics https://claude.ai/artifact/FtR5bJKLDAbH9sLybUFd2j · Memory & RAG https://claude.ai/artifact/YDWFWk4p5fETAWGhN7SLSs ·
Agents https://claude.ai/artifact/NfVPu38VeXnrRnYJ9uU2vC · Evals https://claude.ai/artifact/R5oQ9x1PAxbLHmjwAE25wb ·
Security https://claude.ai/artifact/7928hMpD6fK26e1yCgXkZV · Reliability https://claude.ai/artifact/RD1snww8LCawQDGBLJFMXp ·
Hub https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs

## ADDENDUM (user request): easy for ANY level, without losing top-0.01% rigour — "layered depth"
Every page must work at three levels at once:
1. Newcomer: the step bodies use plain words and an everyday analogy where it helps; no unexplained symbol or acronym.
   The stage shows the idea visually so it lands even if the text is skimmed.
2. Practitioner: "Remember this" + "Numbers that matter" + flash cards (as before).
3. Expert (top 0.01%): add a third panel below the grid: <section class="panel deeper"><h2>Go deeper</h2>…</section>
   (wrap it in <details><summary>Go deeper — for the rigour</summary>…</details> so beginners aren't overwhelmed).
   4–6 tight bullets: the exact formula/complexity, the real trade-off and when it breaks, a subtle misconception that
   catches strong engineers, what frontier labs/production systems actually do (2025–26), and one interview-grade question
   with a 1–2 line answer. Precise and correct; cite a paper/doc by name where a claim depends on it.
SHARED MARKUP for the expert panel (styles are now in anim.css — use exactly this, no inline styles; see c/kv-cache.html):
<details class="deeper"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="body"><ul><li>…</li></ul>
<div class="iq"><b>Interview question:</b> “…”<br><b>Answer:</b> …</div></div></details>
Place it between the .grid2 panels and the "Flash revision" heading.
