# FDE prep library: state and resume plan (as of 25 Nov 2026, ~20:00 UTC)

If you're resuming in a new session: read this file first, then continue from "Yet to do".
Scratchpad root (all sources live here): `/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad`
(If the container was reclaimed, the scratchpad is gone. The published artifacts below remain, and each can be read back with the Artifact tool's `read` action.)

## Published (all private to the owner)
| What | URL |
|---|---|
| Hub (start here) | https://claude.ai/artifact/T32Y4NdsVLy3E9WVeX4vfs |
| Deck (105 slides) | https://claude.ai/artifact/HXQUWBeJZvk8TszcfeirmC |
| Concepts in Motion (23 animations + flash drill) | https://claude.ai/artifact/WpJKhPEjP1Z9jKAvDf6bJt |
| Claude Code lab | https://claude.ai/artifact/UgaHaP6WrL1Bv2mUMP9CAJ |
| LangGraph agent lab | https://claude.ai/artifact/E4uZMGATrL5bE1UdcZTugh |
| Observability lab | https://claude.ai/artifact/7g28Fka2asPHs4bnX6GSTF |
| AI security lab | https://claude.ai/artifact/BtCf5d7cGMHNuSuRkRLoGk |
| Evals lab | https://claude.ai/artifact/DuGF4qieiQPpVdJMkwncBC |
| RAG lab | https://claude.ai/artifact/Sb1x2Mt7GYieNmQrScs1WV |
| Inference serving lab | https://claude.ai/artifact/MUGt8khegakcFx22KiUvZt |
| Fine-tuning lab | https://claude.ai/artifact/SNnpETmCJp2sTG7dXUV7BT |
| Portfolio Projects & Growth Path notebook | https://claude.ai/artifact/7sv68C3KWak4bSxo2QsmLD |

25 notebooks (all have a primer, exercises and the folded "Go deeper" expert panels):

| Notebook | Artifact ID | File |
|---|---|---|
| FDE | RcXdq24q8gcq5zFfy1aSsB | fde-deep |
| Soft skills | 1LpY4bgJTm6xokF93w5PXx | softskills-deep |
| ML→AI | 8LB1ab31D6LRUv2U56NswZ | ml-deep |
| Transformers | Ghh5VQVFdTbfKffmQJPU3t | tf-deep |
| Inference | L8SSZTjkTCQk5YixZYy5FH | inf-deep |
| Fine-tuning | NumLYKQ2ytnF1Uc4EXALZh | ft-deep |
| Statistics | FtR5bJKLDAbH9sLybUFd2j | st-deep |
| Data engineering | KuhPibXEmVRaP9kF1Ntzz1 | de-deep |
| AI product & UX | 6Wg3FpjBKNwsFGsufY2mh3 | ux-deep |
| Coding rounds | N48bfodwWEZC4GoY9d8mza | cr-deep |
| Claude Code & tools | XbdD18ch9pfH81wfxxaab2 | cc-deep |
| Foundations | YNymCgcEuvktntEMUSgBbp | foundations-deep |
| Agents | NfVPu38VeXnrRnYJ9uU2vC | agents-deep |
| Orchestration | DfoaTbn2N6Q2D8pSCSt7ex | orchestration-deep |
| LangGraph | TBViyjqt8iqA6L3nWZHKAh | langgraph-deep |
| LangChain | C4zPWPFNZCHtUTj13vTWxY | langchain-deep |
| ADK | VwsyVXf79KL3wqNRD5w5CE | adk-deep |
| Memory & RAG concepts | YDWFWk4p5fETAWGhN7SLSs | memrag-concepts |
| Memory & RAG flows | KYbeA8rKTRqwbC4DeBckP9 | memrag-flows |
| Evals | R5oQ9x1PAxbLHmjwAE25wb | evals-notebook |
| Observability | KRTG5SroE9Dvr3WdXFvGft | observability-deep |
| Reliability | RD1snww8LCawQDGBLJFMXp | reliability-deep |
| Security | 7928hMpD6fK26e1yCgXkZV | security-deep |
| Field guide | QaY6CKnoxykHY9JGaVEk1Z | field-guide |
| Case curriculum | TLpd6KHarrccYBLx3ht9Nr | case-curriculum |

All notebook links are https://claude.ai/artifact/<ID>. Their source files are `scratchpad/notes/<file>.html`.

## Standing requirements (from the user)
- Audience: a beginner aiming for top 0.01% AI engineer / AI FDE interviews.
- "Layered depth": easy for any level, with full rigour kept. Plain words first, then the practitioner layer, then a folded expert layer. Never dilute.
- Rigorous, current and credibly sourced. Verify vendor claims against independent and primary sources. Preview everything (desktop 1280 + phone 390, no horizontal scroll, no JS errors) before publishing.
- Exercises use diverse industries with "how to think" answers.
- Animations use the Anthropic palette (clay/sky/olive, Poppins/Lora). Fable 5.2 agents may be used for them.
- Never share the user's email or personal details with external services.

## Yet to do (in order)
1. ~~Labs~~ **DONE**: all 8 guided labs published (26 Nov), each with hub entry, zip, deck slide; overview slide shows 8 of 8. Deck now 105 slides.
2. **For each lab as it finishes:**
   - Preview it with `node /tmp/xpcheck.js file://<page>`.
   - Publish `notes/<slug>-lab.html` with an icon.
   - Add a box before `<!--labs-->` in `notes/hub.html` and republish the hub.
   - Send `scratchpad/<slug>-lab.zip` to the user.
   - Write the deck slide `deck/project/slides/lab-<slug>.html`, copying `lab-obs.html` and using real results. Insert it in `deck.json` order after the chapter's answers slide: rag → after `mm-ans` (CH 3); evals → after `ev-ans` (CH 4); ft and inf → after `fd-ans` (CH 1).
   - Check slide fit with `cd scratchpad/preview && node pv2.js ../deck lab-<slug>`. It must print no "OVER" line, and you should look at the PNG.
   - Update `scratchpad/deck/labs.json`: add `"url"`, replace the placeholder `desc` with the real one, then run `python3 scratchpad/labs_slide.py scratchpad/deck/project` to regenerate the overview slide `labs-all`.
   - Publish the deck with url=HXQUWBeJZvk8TszcfeirmC, root=`scratchpad/deck`, file_path=`deck/project/deck.json` and files={"project/slides/<id>.html": ...}.
3. ~~Concepts in Motion fact-check~~ **DONE**: all 23 pages checked against primary sources, 9 fixes on 7 pages, republished (version 2).
4. **Optional follow-ups:**
   - Restore the network allowlist if the user asks; the backup is `scratchpad/allowlist-backup.txt`.

## Progress log (this session)
- Built "Concepts in Motion": 23 animated pages (model internals 6, how models learn 6, inference 6, building AI systems 5), each with "Remember this", "Numbers that matter", a "Go deeper" expert panel and flip cards. Added the index page and a Leitner flash drill (128 cards). Published and linked from the hub's "Start here".
- Added 169 "Go deeper — for the rigour" expert panels across all 25 notebooks and republished them all. The injector is `scratchpad/inject_xp.py` and the content is in `notes/xp/<name>.json`.
- Re-checked four doubtful facts:
  - Claude Code hooks: the notebook said they "can deny but not approve". That was wrong and is fixed; a PreToolUse hook can return allow/ask/deny/defer.
  - EU AI Act Omnibus dates: confirmed via the European Commission; Annex III starts 2 Dec 2027, Annex I starts 2 Aug 2028.
  - Claude image-token formula: confirmed.
  - PDF page-image cap: confirmed.
- Published four labs (Observability, LangGraph agent, AI security, plus the earlier Claude Code lab). Sent their zips, added deck slides for each and added the "Hands-on labs" overview slide (98th of 99).

- 26 Nov: resumed labs after limit reset; Evals lab published + deck slide; "Watch it move" animation links added to 37 sections in 15 notebooks (script `scratchpad/inject_anim.py`, links use `#c=<slug>`; the Concepts in Motion index has a router that jumps to that page).
- 26 Nov: Notebook flash revision added inside Concepts in Motion (`anim/nbflash.html` + `anim/nbcards.js`, 2,260 cards built by `python3 anim/build_nbcards.py` from glossaries, expert-panel interview Qs and exercises; re-run it after any notebook edit, then republish the collection with files nbflash.html + nbcards.js). Hub links it via `#go=notebooks`.
- 26 Nov: Inference serving lab published + deck slide (after fd-ans) + hub; overview slide now 7 of 8.
- 26 Nov: **Portfolio Projects & Growth Path notebook published** (`notes/portfolio-deep.html`, assembled by `python3 portfolio/assemble.py` from `portfolio/coach-body.html` [src: portfolio/src + build_coach.py] and `portfolio/projects-body.html` [src: portfolio-gen/cards_*.py + build.py]). 13 projects, coaching playbook, L0–L5 path, matrix, self-assessment. Added to hub Start here, to notebook flash cards (now 2,300), and deck slides `portfolio` + `growth` before `deeper` (deck 104 slides).
- 26 Nov: Research note "what each level looks like" (section 5b, id `levels`) added to the Portfolio notebook from `portfolio/levels-research.html` (assemble.py includes it after `path`); growth slide links to it.
- 26 Nov: Fine-tuning lab published (FreightParse, LoRA on SmolLM2-135M, CPU); deck slide after lab-inf; hub; overview 8/8. 
- 26 Nov: Portfolio notebook now links the Inference and Fine-tuning labs (cards p1, p2, p6, p8, p9, p11, p12; L3 study list; sources) via `portfolio/add_labs.py`, applied inside assemble.py.
- 26 Nov: **Shorts → explanation skills (in progress).** YouTube blocks this cloud IP (bot check) for video/transcripts; titles, view counts and 4 thumbnail frames work. Pre-transcript analysis done by a Fable 5.2 agent: `scratchpad/shorts/ANALYSIS.md` (+ title_stats.md, topic_stats.md, 36 questions for transcripts in §9). Skills NOT yet written (paused at user's request until real transcripts/frames). Next: user shares a folder via Remote Control (or uploads `shorts_data.zip` produced by `/home/user/shorts-collect/collect_shorts.py` for the 75 sampled shorts in ids.tsv); then a Fable 5.2 agent analyses transcripts + frames every 1.5 s + scene changes, and builds/tests 3 Claude Code skills: concept-short, scenario-design-short, interview-answer-short (each with output targets, rubric, 3 examples incl. 2 AI/FDE + 1 non-AI), then package skills.zip and publish a page.
- 27 Nov: Shorts work moved to a LOCAL session on the user's Mac (folder `LearningEngineering/`), because YouTube blocks this cloud IP. Handoff kit `/home/user/shorts-handoff.zip` (HANDOFF.md brief + collector + prior analysis) sent to the user. Expect `results.zip` back (analysis/FINAL.md, channel analyses, coded CSVs, skills/, test outputs). On arrival: review, publish an "Explaining like the best Shorts" page, add skills zip + hub entry, and consider using the skills across the library. User has a "bigger vision" to share next.
- 27 Nov: **Greater vision**: a repeatable Learning Engine for any topic (for the user first, shareable later). No single house style: a pattern library + rubric learned from exemplars (Shorts channels, vox-director skill, user's slides), choose patterns per topic, bake-off 2–3 treatments, critic scoring, user picks. Phase 1 (exemplar analysis → engine/PATTERNS, FORMATS, VISUALS, RUBRIC, ENGINE-DESIGN, FINDINGS) runs in the LOCAL Mac session in `LearningEngineering/` (the engine's home, git). Revised HANDOFF.md sent in shorts-handoff.zip. This cloud session keeps the published library; it may receive findings.zip later.
- 27 Nov: **Phase 1 findings received** (from the local session in LearningEngineering/, files in engine/ there). Pattern library of 10 (toy worked trace, break-and-fix ladder, real-event causal chain, measured experiment on a fixed yardstick, result-first teardown, same-task comparison → decision rule, map/catalogue, predict-then-reveal, objection-driven Q&A, one model → derived consequences). Draft rubric (fit 14, correct/sourced 14, concreteness 12, crispness-vs-depth 12, picture-words sync 12, need-first opening 8, visual economy 7, novice 6, practitioner 5, expert 5, close/recall 5). Library scored: security lab 71, KV-cache animation 60, inference notebook 55 (strong arjay short 91). Key gaps: overview-first openings, analogies (18/23 animation pages), 40–90 words per step, stacked depth folds, no diagrams in notebooks/labs. Keep library strengths: sources/caveats, recall cards. 8 decisions pending with the user; slides analysis still running; findings.zip to come after slides are folded in.
- 29 Nov: **Git repo prepared** at `/home/user/learning-engineering` (2 commits, not yet pushed): libraries/fde-prep (src, labs, STATE.md), research/, engine/ (placeholder), tools/build_site.py (builds docs/ GitHub Pages site, rewrites claude.ai links to relative paths, static deck viewer, PWA with offline service worker). Waiting for the user to create empty public repo `jay-0249/learning-engineering` and connect the Claude GitHub App to it; then add_repo(push), `git remote add origin`, push, enable Pages from main /docs. The local Mac session's LearningEngineering/ should then become a clone of this repo.
