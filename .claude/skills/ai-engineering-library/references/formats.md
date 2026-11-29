# Formats

Every topic should be reachable four ways: **read** (notebook), **see** (animation), **build** (lab)
and **recall** (flash cards). The deck gives the overview, and portfolio guides cover getting hired.

## Deep notebook (`libraries/fde-prep/src/notes/<name>.html`)
The current style is hand-drawn, built with fg.css and extra.css and the classes `pg`, `num`, `box`
(y/b/p), `grid g2`, `tbl`, `mono`, `muted`, `lh`, `ladder`, `qa`, `gloss` and `xp`. It is under
review by the Learning Engine, so check `engine/` for newer guidance before restyling.

**Structure, in order:**
1. **0 · Bird's-eye:** a one-screen summary.
2. **◎ Start here primer:** plain-English concept boxes defining every term, with an analogy only
   where it truly helps.
3. **Core sections.** Each one carries:
   - an optional "▶ Watch it move" link to the matching animation;
   - one folded **"Go deeper — for the rigour"** panel (`details.xp`) with 3–5 expert bullets
     plus an interview question and answer.

   The panel must *add* what the section doesn't already say: an exact mechanism or formula, a
   trade-off and when it breaks, a misconception, current production practice, or a citation.
4. **✎ Exercises:** about 8, across varied industries. Each has a "how to think" trail, the
   answer, and the common trap.
5. **✓ Reality check and evidence:** a sources table plus the verification status.
6. **Glossary, cheat sheet, read next.**

**Header:** link to the hub (← FDE Prep Library) and give an "as of" date.

## Guided lab (`libraries/fde-prep/labs/<slug>/` with `notes/<slug>-lab.html`)
**The project:** a realistic project for a fictional but plausible company (freight, health,
retail…) in a real domain.

**Code and environment:**
- Use pinned dependencies with uv and a lockfile, plus a README with one-command setup.
- Include offline tests, and use the shared LLM adapter (`labs/shared/llm_adapter.py`) with a disk
  cache, so reruns cost nothing.

**Budget:** about $1.50 of model spend per lab, and report the actual spend.

**Every step has this structure:**
- **What and why:** in plain words, with terms defined.
- **Commands and code:** shown from the real files, so the page never drifts from the code.
- **Check it worked:** the verify box.
- **If you're stuck:** a hint.
- **Expert notes:** folded, covering production trade-offs and failure modes, plus an interview
  question and answer.

**The page also includes:**
- the primer;
- "Bugs we hit", each kept as a lesson;
- a verification ledger stating what was run and what wasn't;
- exercises with numeric answers checked in Python;
- sources.

**Results:** every number on the page is read from `results/*.json` at build time.

**Shipping:** publish a reference-solution zip, and add a deck slide and a hub entry.

## Concept animation (`libraries/fde-prep/src/concepts/c/<slug>.html`)
- **Player:** use the shared `anim.css` and `anim.js` (Motion.player).
- **Steps:** 5–8 of them. Each step has a short title, a 1–3 sentence body and motion that shows
  cause and effect. Every step must look complete at t=1, which is also what reduced-motion users
  see.
- **Layouts:** design two separate layouts:
  - **desktop:** viewBox 1000×562, text 15–22 px;
  - **phone:** viewBox 360×480, text 12.5–16 px.

  Never just shrink the desktop layout for phones.
- **Below the stage:**
  - "Remember this";
  - "Numbers that matter" (or "Common mistakes");
  - a folded "Go deeper" panel;
  - 4–6 flip cards;
  - links to the deeper notebooks.
- **Content:** prefer the real mechanism at toy scale (with real, verified numbers) over analogy.
  Label illustrative values as illustrative.

## Deck slide (`libraries/fde-prep/src/deck/slides/<id>.html`, order in deck.json)
- **Canvas:** 1920×1080, using deck.css classes (`head`, `eyebrow`, `g3`, `card y/b/o`, `fhead`,
  `bt`, `sm`, `note`, `aside`).
- **Fit:** content must fit, with no element below roughly 925 px. Check with `preview/pv2.js` and
  shorten rather than shrink the font.
- **Lab slides:** YOU BUILD / YOU LEARN / REAL RESULTS, then BUGS WE HIT, then the link. Speaker
  notes in `<aside>` carry the interview line.
- **Overview:** `labs-all` is generated from `deck/labs.json` by `labs_slide.py`.

## Flash cards
- **Concept cards:** built from the animations' flip cards (`build_cards.py` → `cards.js`).
- **Notebook cards:** built from glossaries, expert-panel interview questions and exercises
  (`build_nbcards.py` → `nbcards.js`).
- **Rebuild** both after any change to their sources.
- **Drill:** Leitner boxes 1–3, with "Again" and "Got it"; progress is kept in localStorage.

## Portfolio and career guides
- **Projects must:** be real problems with real data, be genuinely agentic, and say honestly where a
  plain workflow would be enough.
- **Each project carries:**
  - the build ladder (MVP → Credible → Production);
  - a proof pack;
  - coach hints;
  - resume bullets;
  - an interview pack;
  - a signal map (startup, big tech, FDE).
- **Growth path:** levels L0–L5 grounded in published ladders and job postings. Time estimates are
  labelled as estimates.
