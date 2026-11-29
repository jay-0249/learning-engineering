# Brief: expert "Go deeper" panels for the notebooks
User request: the library must be easy for ANY level while keeping top-0.01% AI-engineer rigour ("layered depth").
The notebooks already have a beginner primer (◎ Start here) and detailed sections. Your job: add a folded expert layer.

For each assigned notebook (in /tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/notes/<name>.html):
1. Read the whole notebook. Pick the 4–8 CORE technical/content sections where real depth matters (skip primer, bird,
   exercises, indep, gloss, cheat, readnext, interview, qa, related, prep, harbor and similar wrapper sections).
2. For each, write an expert panel that ADDS what the section doesn't already say (never repeat it):
   3–5 tight <li> bullets — exact formula/complexity or mechanism; the real trade-off and when it breaks; a subtle misconception
   that catches strong engineers; what frontier labs / production teams actually do (as of Nov 2026); cite a paper/doc by name
   where a claim depends on it. Then one <div class="iq"><b>Interview question:</b> “…”<br><b>Answer:</b> 1–3 lines</div>.
   Soft-skills/FDE/product notebooks: rigour = frameworks, negotiation/discovery mechanics, failure modes, senior judgement.
3. Correctness over flourish: verify numbers (python3) and check uncertain/recent facts on the web (network is open);
   if you can't verify a specific number, phrase it without the number. British spelling, plain precise prose,
   <b>, <code>, <i> allowed; no other markup, no inline styles, no em-dash overuse.
4. Write notes/xp/<name>.json = {"<section id>": "<ul>…</ul><div class=\"iq\">…</div>", …} (valid JSON, section ids exactly as in the file).
5. Run: cd <scratchpad> && python3 inject_xp.py notes/<name>.html   (idempotent; re-run after edits).
6. Check: NODE_DISABLE_COMPILE_CACHE=1 node /tmp/xpcheck.js file://<abs path> — prints desktop/phone scrollWidth vs width and
   JS errors with all panels opened; must be sw==w and no errors. Look at the screenshot it writes (/tmp/xp-<name>-phone.png) once.
Do not touch anything else in the files. Report: per notebook, the sections given panels and any facts you corrected or softened.
