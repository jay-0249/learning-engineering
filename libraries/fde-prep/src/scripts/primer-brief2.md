# Brief: beginner primer + exercises for a study notebook

Reader: a motivated BEGINNER who knows basic programming and high-school maths, and wants to become a top 0.01% AI engineer (and pass AI Forward Deployed Engineer interviews). They may NOT know what a loss function, gradient, token, embedding, p-value, KV cache etc. is. The existing notebook is dense and expert-level; your job is to add the on-ramp and the practice.

You write TWO new HTML fragment files per notebook (do NOT edit any other file):
1. `<prefix>-primer.html` (prefix = the page file name without .html) : exactly one `<section class="pg" id="primer">` ... `</section>`
2. `<prefix>-ex.html` : exactly one `<section class="pg" id="exercises">` ... `</section>`

Read first: the notebook page `<prefix>.html` (read only the part from `<div class="wrap">` onward; the start is CSS) (to know every concept/term it uses), and skim `fg.css` + `extra.css` in the same folder for available classes. Use ONLY existing classes; no new CSS, no <style>, no scripts.

## Primer ("Start here")
Heading: `<h2><span class="num">◎</span> Start here: the ideas in plain English</h2>` then a one-line `<p class="sub">` saying who it's for and how to use it.
- Build up from zero, in the order a beginner needs. For EACH core concept the notebook relies on (aim 8–14 concepts): what it is in one plain sentence; an everyday analogy; a tiny concrete example with real numbers (worked step by step); "why it matters / what goes wrong if you ignore it". Use `<div class="grid g2">` of `<div class="box">` (use `box y` for the most important ones). Keep each box ~60–140 words.
- Explicitly explain anything the expert text takes for granted (e.g. for ML: what a model/parameter is, what a loss function is and why HOW you measure wrongness changes what the model learns, gradient as "which way is downhill", why we hold out test data, what a metric is vs a loss).
- Include a "how the pieces connect" `<div class="flow">` with `<div class="st"><b>Step</b>short text</div><span class="ar">→</span>` items (last one `st k`), 4–6 steps.
- End with a glossary: `<h3 class="lh">Glossary</h3><div class="gloss">` containing `<p><b>Term</b> plain definition (≤25 words)</p>` for EVERY technical term/acronym used in the notebook (typically 30–60 terms), alphabetical.

## Exercises
Heading: `<h2><span class="num">✎</span> Exercises: think it through</h2>` + `<p class="sub">` explaining: try first, then open the answer; answers show the thinking trail.
- 10–12 exercises. DIVERSE domains — use a different one each time from: healthcare, retail/e-commerce, banking/fintech, logistics, education, legal, manufacturing, energy/utilities, media/streaming, SaaS customer support, government/public sector, travel, telecom, HR/recruiting, gaming, agriculture. Do NOT use Harbor Mutual/insurance (the notebook already has it).
- Mix: 3 warm-ups (concept check), 5 applied (numbers or design decisions), 3–4 interview-level (open-ended trade-offs, as an FDE would face with a client).
- Markup: wrap all in `<div class="qa">`; each exercise is
```
<details><summary>[Domain · Level] The question in one or two sentences, with any numbers needed</summary>
<p><b>How to think:</b></p>
<ol><li>first move (what to notice/clarify)</li><li>...</li></ol>
<p><b>Answer:</b> ... (show the arithmetic if numeric)</p>
<p><b>Common trap:</b> ...</p>
</details>
```
- Every numeric answer MUST be correct: compute it with python3 in Bash and double-check. State assumptions explicitly. Use realistic, clearly-illustrative numbers (say "illustrative").
- Thinking trails should model expert reasoning: clarify the goal/metric, identify the bottleneck or the key quantity, estimate, compare options, decide, name the risk.

## Style
- British spelling to match the notebook (optimise, behaviour, labelled). Plain, warm, precise. Short sentences. Define a term the first time it appears.
- Use HTML entities/curly quotes as plain UTF-8; escape & as &amp; and < > in text as &lt; &gt;.
- Don't contradict the notebook; don't invent sources or quotes. If you cite a fact, it must already be in the notebook body.
- Check: the fragments must be well-formed (balanced tags). Run: `python3 -c "import html.parser,sys;p=html.parser.HTMLParser();p.feed(open(sys.argv[1]).read())" FILE` and also visually sanity-check tag balance with grep counts of <details> vs </details>, <div vs </div>.

When done, report: files written, number of primer concepts, glossary terms, exercises (with domains), and any numbers you verified.

## Extra notes for these older notebooks
- The notebook is already published; you only write the two fragment files. Do NOT edit the page itself.
- Some exercises may be design or code-reading tasks. If you include code, use a plain `<pre>` (no inline background styles) and escape &lt; &gt; &amp;. Keep code short and correct; run Python with python3 to verify where possible.
- If the notebook already has a short glossary or Q&A, don't duplicate it verbatim; the primer is the from-zero on-ramp and the exercises are new, cross-industry practice.
