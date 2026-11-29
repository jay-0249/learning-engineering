# Learning Engineering

A system for learning any topic deeply, and the libraries it produces. It's built for my own
learning and revision first, and shared in case it helps others.

**Site:** https://jay-0249.github.io/learning-engineering/ (GitHub Pages, served from `docs/`)

## What's here
| Folder | What it is |
|---|---|
| [`libraries/fde-prep/`](libraries/fde-prep/) ([README](libraries/fde-prep/README.md)) | The AI engineering & forward-deployed engineer (FDE) prep library: 26 deep notebooks, 8 guided labs (with full reference code in `labs/`), 23 concept animations with two flash-card decks, a 105-slide deck, and portfolio projects with a novice → top-0.01% growth path. `src/` holds the page sources and build scripts. `STATE.md` records how everything was made and what's next. |
| `engine/` | **The Learning Engine** (in progress): a pattern library, formats, visual grammar, a rubric and a playbook, learned from explainers I admire. Phase 1 runs in a local Claude Code session. |
| `research/` | Exemplar research: the Shorts analysis (titles, stats, draft findings) and the handoff brief for the local engine session. No video frames or full transcripts are stored. |
| `tools/build_site.py` | Builds the GitHub Pages site into `docs/` from the library sources, rewriting links so pages work outside claude.ai. |
| `docs/` | Generated site. Don't edit it by hand; run `python3 tools/build_site.py`. |

## Labs
Each folder in `libraries/fde-prep/labs/` is a self-contained project. Models, virtual
environments, caches and large generated files are not committed; each lab's README explains
how to set up and run it. The labs call models through a shared adapter
(`labs/shared/llm_adapter.py`) that works with the Claude CLI, the Anthropic API, or any
OpenAI-compatible endpoint, including local models.

## Install it as an app (works offline)
The site is a Progressive Web App. Open it in Chrome, Edge or Safari, then choose **Install** (desktop) or **Add to Home Screen** (phone). Every page is cached on first visit, so notebooks, animations, the deck and flash revision work offline, and flash-card progress stays on the device. After each rebuild, the new version replaces the cached one automatically.

## Rebuild the site
```bash
python3 tools/build_site.py
```

## Notes
- Facts were checked against primary sources when the pages were written (Nov 2026). This field
  moves fast, so re-check prices, model names and limits before relying on them.
- Exemplar channels and creators are credited in the research files. Their content isn't
  reproduced here.
