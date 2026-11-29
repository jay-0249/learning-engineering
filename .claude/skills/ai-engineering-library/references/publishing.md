# Publishing and wiring

## Where things live
- **Repo:** github.com/jay-0249/learning-engineering. It is public, and its name stays neutral.
- **Site:** https://jay-0249.github.io/learning-engineering/. It is served by GitHub Pages from
  `main` `/docs`, is a PWA that works offline, and has a light/dark switch.
- **Sources:**
  - `libraries/fde-prep/src/`: notes, concepts, deck, portfolio, scripts.
  - `libraries/fde-prep/labs/`: lab code.
  - `engine/`: the Learning Engine, built in the local Mac session.
  - `research/`: exemplar research. Never commit video frames, full transcripts or other people's
    content.
- **Generated:** `docs/`. Never edit it by hand. Run `python3 tools/build_site.py`, which:
  - renders the hub (`tools/hub.py`) and the landing page (`tools/landing.html` + `tools/site.json`);
  - rewrites claude.ai artifact links to relative paths, using MAP in `build_site.py`, so add new
    pages there;
  - adds the theme switch, the PWA manifest and the service worker.
- **claude.ai artifacts:** the private originals. Their IDs are in STATE.md. Republish to the same
  URL when a source changes, if the user still uses that copy.

## Adding a new piece: checklist
1. Add the source file and rebuild the site.
2. **Hub:** add a card in `tools/hub.py` `SECTIONS` or `LABS`, and update the landing page's counts
   and copy if totals change.
3. **Deck:**
   - Add a slide, inserted after the chapter's answers slide in `deck.json`.
   - For labs, update `deck/labs.json` and run `labs_slide.py`.
4. **Cross-links:**
   - Add "▶ Watch it move" links via `scripts/inject_anim.py`.
   - Add notebook ↔ lab links via `portfolio/add_labs.py` or similar.
   - Add entries to the `build_site.py` MAP.
5. **Flash cards:** regenerate them with `build_cards.py` and `build_nbcards.py`.
6. **READMEs:** update the root README and `libraries/fde-prep/README.md` if the counts or contents
   change.
7. **STATE.md:** append what was made and how to rebuild it.
8. **Commit and push:**
   - Commit with the attribution lines the session provides.
   - Stage only the files you changed when other agents are working in the same tree.
   - Push, then check the live URL.

## Git safety
- Never force-push or rewrite history without the user's explicit approval.
- Back up a branch before rewriting.
- Use `--force-with-lease`.
- Don't commit secrets, `.env` files, large models or caches. `taste-skill` stays git-ignored and is
  installed by `tools/install-skills.sh`.
