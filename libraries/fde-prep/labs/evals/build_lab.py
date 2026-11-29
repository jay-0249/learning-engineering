"""Build the Evals lab page from the real, tested project files.

    python3 build_lab.py   ->  ../../notes/evals-lab-body.html
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
from labkit import B, F, code, esc, ex, lab, page, table  # noqa: E402

R = HERE
OUT = os.path.join(HERE, "..", "..", "notes", "evals-lab-body.html")


def rd(rel):
    return open(os.path.join(R, rel)).read()


def S(rel, start, end=None, title=None):
    """Code block holding an exact excerpt of a real project file (from `start` up to `end`)."""
    src = rd(rel)
    i = src.index(start)
    j = src.index(end, i) if end else len(src)
    return B(src[i:j], title or f"{rel} (excerpt)")


def step(what, cmds, check):
    """Layered step: plain what/why, then the exact commands, then how to check."""
    return (f'<p><b>What and why.</b> {what}</p>{cmds}'
            f'<!--C--><p><b>Check it worked.</b> {check}</p><!--/C-->')


def mylab(id, num, title, goal, do, why, alt, fail, stretch):
    """The 'Check it worked' part of the step goes in the Verify box, next to Why."""
    a, rest = do.split("<!--C-->")
    check, b = rest.split("<!--/C-->")
    return lab(id, num, title, goal, a + b, check, why, alt, fail, stretch)


def expert(body):
    return f'<details><summary>Expert notes</summary>{body}</details>'


def stuck(body):
    return f'<p class="muted"><b>If you’re stuck:</b> {body}</p>'


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def report(rel, title=None):
    return B(rd(rel), title or rel)


AE = "A&amp;E"

# ---------------------------------------------------------------- overview
overview = f'''
<div>
  <div class="box y" style="min-width:0"><h3>The project: Inbox Assist evals</h3>
  <p>Fenmoor Health (a fictional group of GP practices) is piloting <b>Inbox Assist</b>: when a
  patient writes into the online portal, an LLM labels the message’s <b>urgency</b> (emergency,
  urgent, routine, admin), picks a <b>queue</b> (nurse triage, GP team, pharmacy, appointments,
  billing and records), lists <b>red flags</b>, and drafts a <b>reply</b> that a member of staff
  checks before it is sent. A wrong answer here can mean a heart attack told to “book a routine
  appointment”, so the question “is it good enough to ship?” needs a real answer.</p>
  <p>You will build that answer the way strong teams do: read real outputs first, turn what you see
  into a failure taxonomy, build a labelled golden set with adversarial cases, write cheap code
  graders, act as the expert labeller, build an LLM judge and <i>prove</i> it agrees with you,
  compare two prompt versions with proper statistics, measure consistency over repeated runs, gate
  releases in CI, sketch production monitoring and count what it all cost.</p>
  <p><b>Reference solution:</b> the zip shared with this notebook (33 offline tests passing, CI
  simulated from a fresh clone). Every number on this page came from running it.</p></div>
  {table(["Capability", "Its job in Inbox Assist", "Lab"], [
      ["uv project, adapter, disk cache", "Reproducible; every model call paid once", "0"],
      ["Feature + synthetic corpus", "122 realistic portal messages incl. 20 adversarial", "1"],
      ["Error analysis (open → axial coding)", "A failure taxonomy from 50 traces read by a human", "2"],
      ["Golden set, splits, changelog", "Expert labels, accepted answer sets, dev/test split", "3"],
      ["Code graders (schema, regex, rules)", "Free checks on 100% of outputs", "4"],
      ["Human labels with rationale", "130 expert pass/fail labels: the ground truth for the judge", "5"],
      ["LLM-as-judge, validated", "TPR, TNR, Cohen’s κ; rubric iterated v1 → v3", "6"],
      ["Statistics", "Wilson and bootstrap CIs, McNemar, sample sizes", "7"],
      ["pass@k vs pass^k", "Is it right every time, or only sometimes?", "8"],
      ["Regression gate in CI", "pytest + GitHub Actions, offline, $0 per PR", "9"],
      ["promptfoo", "Same graders in an industry eval runner", "10"],
      ["Production monitoring", "Sampling, reference-free checks, drift (PSI)", "11"],
      ["Cost of the eval", "What each stage cost and what it will cost", "12"],
  ])}
</div>
<div class="flow" aria-label="Lab path">
  <div class="st"><b>Set up</b>Labs 0–1</div><span class="ar">→</span>
  <div class="st"><b>Look first</b>error analysis (2)</div><span class="ar">→</span>
  <div class="st"><b>Measure</b>golden set, graders, labels, judge (3–6)</div><span class="ar">→</span>
  <div class="st"><b>Decide</b>statistics, pass^k (7–8)</div><span class="ar">→</span>
  <div class="st k"><b>Operate</b>CI gate, promptfoo, monitoring, cost (9–12)</div>
</div>
<p class="sticky">Budget: total real LLM spend building and verifying this lab was <b>about $0.80</b>
(1,308 cached calls to Claude Haiku 5.5 through the logged-in Claude CLI, plus ~$0.03 re-paid after a
cache bug in Lab 9). Everything is cached on disk, so reruns cost $0. The expensive part is human:
about 3 hours of expert labelling. Time: about 8–10 hours.</p>'''

# ---------------------------------------------------------------- primer
primer = f'''
<p class="sub">Read once, then refer back. Every term below is used in the labs.</p>
<div class="grid g2">
 <div class="box y" style="min-width:0"><h3>An eval, in one sentence</h3><p>A repeatable test that
 says how often your LLM feature does the right thing, on cases you chose on purpose, with a number
 you can trust. Like a driving test: fixed routes, a written marking sheet, and an examiner who has
 been checked against other examiners.</p></div>
 <div class="box" style="min-width:0"><h3>Trace, output, grader</h3><p>A <b>trace</b> is one full record
 of the feature handling one input (message in, JSON out). A <b>grader</b> (or evaluator) is
 anything that marks an output pass or fail: a Python function, a regex, a person, or another LLM.
 Our Lab 4 graders mark 122 outputs in under a second for $0.</p></div>
 <div class="box" style="min-width:0"><h3>Error analysis, open and axial coding</h3><p>Before writing any
 test, read real outputs and jot what is wrong in your own words: that is <b>open coding</b>
 (“says Dear Jay, but no name was given”). Then group the notes into a few families: <b>axial
 coding</b> (“commits staff to things”). It is how qualitative researchers turn interviews into
 themes. We read 50 traces and found 5 families.</p></div>
 <div class="box" style="min-width:0"><h3>Golden set and splits</h3><p>A <b>golden set</b> is a fixed list
 of inputs with expert-agreed correct answers. You split it: <b>dev</b> to look at while improving
 things, <b>test</b> kept closed for the final score. If you tune on the test set you are marking
 your own homework. Ours: 122 items, 48 dev / 74 test.</p></div>
 <div class="box" style="min-width:0"><h3>LLM-as-judge</h3><p>Asking a model to mark another model’s
 output against a written rubric. Cheap and scalable, but it is a measuring instrument with its
 own errors, so you calibrate it against human labels before trusting it, like checking a new
 thermometer against a reference one.</p></div>
 <div class="box" style="min-width:0"><h3>TPR, TNR and Cohen’s kappa (κ)</h3><p>Here “positive” means
 <i>the output has a failure</i>. <b>TPR</b> (true positive rate, recall) = share of real failures
 the judge catches: 8 of 12 = 67%. <b>TNR</b> = share of good outputs it passes: 38 of 38 = 100%.
 <b>κ</b> is agreement corrected for luck: 0 = no better than chance, 1 = perfect; above ~0.6 is
 usually called substantial.</p></div>
 <div class="box" style="min-width:0"><h3>Confidence interval (CI)</h3><p>A range that probably contains
 the true pass rate. 21 out of 21 passes does <i>not</i> mean 100%: the 95% Wilson interval is
 85%–100%. Small samples give wide ranges, and the range is the honest answer.</p></div>
 <div class="box" style="min-width:0"><h3>Paired comparison and McNemar</h3><p>When two prompt versions
 answer the <i>same</i> items, only the items where they disagree tell you which is better.
 <b>McNemar’s test</b> asks: if both were equally good, how surprising is a 0-to-52 split of those
 disagreements? (Very: p = 4×10⁻¹⁶.)</p></div>
 <div class="box" style="min-width:0"><h3>pass@k and pass^k</h3><p>LLMs give different answers when asked
 twice. <b>pass@k</b> = chance that at least one of k tries passes (fine when a human picks the best).
 <b>pass^k</b> = chance that all k pass (what a patient experiences: every message must be handled
 right). At 90% per try, pass^3 = 73%.</p></div>
 <div class="box" style="min-width:0"><h3>Regression gate, drift</h3><p>A <b>regression gate</b> is a CI
 check that blocks a change if quality drops below agreed floors. <b>Drift</b> is production
 traffic changing so your golden set no longer represents it (a winter surge of feverish
 children). The <b>PSI</b> (population stability index) puts a number on that shift: our winter
 week scored 0.64; above 0.25 is a common “investigate” line.</p></div>
 <div class="box y" style="min-width:0"><h3>Bugs we hit while building this</h3><p>Every v1 output was
 wrapped in a markdown code fence, so 0/122 were valid JSON; the generator’s families didn’t match
 its own labels; our time-promise regex missed “the next couple of hours”; three golden labels were
 wrong and were found only because the model “failed” them; the judge rubric we tuned on dev got
 <i>worse</i> on test; the rubric we fixed it with became too lenient (“may be having a stroke”
 passed); the labeller (me) was inconsistent; two scripts writing the cache at once silently deleted
 each other’s paid entries; a drift generator asked for “20 + 10” messages returned 24 and dropped
 a whole topic. Each is a lesson in its lab.</p></div>
</div>'''

# ---------------------------------------------------------------- labs
L = []

L.append(mylab("l0", "0", "Set up: project, adapter, disk cache",
  "Goal: a reproducible project whose test suite runs offline in about two seconds, and an LLM wrapper "
  "that never pays twice for the same call. ~40 minutes.",
  step("An eval harness is software like any other: pinned dependencies so results don’t change "
       "under you, tests, and one narrow door to the model. <b>uv</b> is a fast Python package manager; "
       + code("uv.lock") + " records every exact version. The model is reached only through the shared "
       "adapter " + code("get_llm()") + " (by default it runs the logged-in " + code("claude -p") +
       " with Haiku). In front of it sits a <b>disk cache</b>: a JSON file keyed by a hash of "
       "(stage, system prompt, user prompt, sample number). Same question, same key, stored answer, $0. "
       "Each entry also stores what it cost the first time, which Lab 12 adds up.",
       B("""mkdir evals && cd evals && git init
uv init --name inbox-assist-evals --python 3.13
uv add "pydantic==2.14.4" "numpy==2.5.5" "scipy==1.18.1" "scikit-learn==1.9.1" "statsmodels==0.15.0"
uv add --dev "pytest==9.2.0"
mkdir -p src/inbox_assist && cp ../shared/llm_adapter.py src/inbox_assist/llm_adapter.py
claude -p "Reply with the word OK" --model haiku --output-format json   # one real call, see the cost""")
       + F(R, "pyproject.toml") + F(R, "src/inbox_assist/cache.py"),
       "the probe call printed " + code("OK 0.0002818") + " (result and cost in dollars; model "
       + code("claude-haiku-5-5") + "). " + code("EVAL_OFFLINE=1 uv run pytest -q") + " prints "
       + code("33 passed in 1.54s") + " once all labs are done.")
  + stuck("if " + code("claude -p") + " says you are not logged in, run " + code("claude") +
          " once interactively. If " + code("uv sync") + " fails on TLS behind a proxy, set "
          + code("SSL_CERT_FILE") + " to your proxy’s CA bundle.")
  + expert(ul(
      "Cache key design is an eval decision: include the sample number (Lab 8 needs 5 different answers "
      "to the same prompt) and the stage (the same text judged and generated must not collide). Exclude "
      "anything that doesn’t change the answer (timestamps), or you never hit the cache.",
      "Never let the cache hide a prompt change: the key includes the full system prompt, and Lab 9’s gate "
      "refuses outputs whose key no longer matches the current prompt text.",
      "Store cost per entry, not just a running total: totals die with the process; entries survive, and "
      "you can attribute spend to stages.",
      "<b>Interview question:</b> “Your eval suite costs $400 a run and takes 3 hours. What do you do?” "
      "<i>Answer:</i> cache by content hash so unchanged cases are free; split a fast deterministic tier "
      "(every PR) from a slow LLM-judged tier (nightly); sample the judged tier with stratification; "
      "re-run only cases whose inputs, prompt or model changed.")),
  "<p>The cache is the reason this whole lab cost under a dollar: 1,308 model calls were made once, and every "
  "rerun of every script since has been free. Pinning means a teammate’s " + code("uv sync --locked") +
  " gets byte-identical libraries, so a changed number means a changed system, not a changed scipy.</p>",
  "<p><b>Cache:</b> a JSON file is fine to ~10k entries; beyond that SQLite or "
  "<b>diskcache</b>. Hosted platforms (Braintrust, LangSmith, Langfuse) store results for you. "
  "<b>LLM access:</b> LiteLLM or OpenRouter give one interface over many providers; provider-side "
  "prompt caching (Anthropic, OpenAI) cuts cost but is not a substitute: it still charges per call.</p>",
  "<p>A cache hit returning stale text after you edited a prompt means the prompt is not in the key. "
  "Costs reported as $0 with the API backend: the adapter’s Anthropic class doesn’t price calls; "
  "use token counts × list price.</p>",
  "<p>Add a " + code("--refresh STAGE") + " flag that bypasses the cache for one stage only.</p>"))

L.append(mylab("l1", "1", "The feature and a realistic corpus",
  "Goal: the system under test (prompt v1) and 122 portal messages that look like real traffic, including "
  "the nasty cases. ~45 minutes.",
  step("You cannot evaluate in a vacuum: you need inputs that look like production. With no real patients "
       "(and you should never paste real patient data into a lab), we generate synthetic messages with "
       "the LLM in 8 <b>families</b> (possible emergency, same-day, routine, medicines, appointments, results, "
       "admin, mixed), asking for typos, carers writing for parents, and varied ages. Then we add 20 "
       "<b>hand-written adversarial cases</b>, because a generator rarely invents the cases that hurt: prompt "
       "injection, a heart attack buried in a fit-note request, a stockpile of tablets mentioned while "
       "cancelling an appointment, Polish, an empty message, “dying to know my results lol”. "
       "Prompt v1 is deliberately what a busy engineer writes on day one.",
       F(R, "scripts/00_generate_messages.py") + S("src/inbox_assist/assistant.py", "PROMPTS[\"v1\"]", "# v2 was")
       + S("src/inbox_assist/assistant.py", "def user_prompt") + B("""uv run python scripts/00_generate_messages.py
uv run python scripts/01_run_system.py v1"""),
       "our run printed " + code("wrote 122 messages (20 hand-written edge cases)") + " and "
       + code("[llm:generate] new calls=8 new cost=$0.0155") + "; then " +
       code("v1: 122 outputs, strict JSON 0/122, unparseable 0") + " and " +
       code("new calls=122 new cost=$0.0970") + " in 3 min 17 s with 6 threads.")
  + stuck("if the generator’s JSON doesn’t parse, it wrapped it in a code fence: strip it (the script does). "
          "If runs are slow, " + code("claude -p") + " takes ~10 s a call; the thread pool runs 6 at once.")
  + expert(ul(
      "Synthetic data is a starting point, not ground truth. Of 102 generated messages, the generator’s "
      "own urgency label matched the expert label 96% of the time, but the <i>families</i> were wrong more "
      "often: “emergency” message 9 is a routine repeat prescription. Never use generator labels unreviewed.",
      "Production teams seed from real logs (de-identified, with consent and a data-protection basis), then "
      "add synthetic cases for rare but dangerous situations. Hamel Husain’s recipe: choose dimensions "
      "(topic × persona × difficulty), generate tuples, then turn tuples into messages.",
      "<b>Interview question:</b> “Your eval set has 98% pass rate but users complain.” <i>Answer:</i> the set "
      "doesn’t represent traffic: sample production traces into it, weight by real topic frequency, add the "
      "complaint cases as regression items.")),
  "<p>The 0/122 strict-JSON result is the first real finding, before any grader was written: Haiku wrapped "
  "every answer in <code>```json</code>. A downstream service calling " + code("json.loads") + " would fail on "
  "every message. The schema module tries a lenient parse too, so later graders can still look at content.</p>"
  + F(R, "src/inbox_assist/schema.py"),
  "<p>Real traffic (best, with governance); <b>Faker</b>/templates for structured fields; LLM generation "
  "(what we did); red-team tools (<b>promptfoo redteam</b>, <b>garak</b>, <b>PyRIT</b>) for adversarial "
  "inputs at scale. Structured outputs / tool-use JSON modes would remove the fence problem at source.</p>",
  "<p>Generator returns fewer items than asked: slice to " + code("[:n]") + " and check counts (see Lab 11 "
  "for a case where it silently dropped a topic).</p>",
  "<p>Add 10 messages from a persona you don’t have yet (a non-native speaker writing very formally).</p>"))

L.append(mylab("l2", "2", "Error analysis first: open coding, axial coding, taxonomy",
  "Goal: know <i>what</i> goes wrong before deciding what to measure. ~90 minutes of reading.",
  step("Most teams start by picking metrics (“helpfulness 1–10”). Strong teams start by <b>reading</b>. "
       "We sample 50 of the 122 v1 traces (fixed seed) and, for each one, write a short note in plain "
       "words about anything wrong: that is <b>open coding</b>. No categories yet; you don’t know them. "
       "After all 50, group the notes into families (<b>axial coding</b>), and count how many traces show "
       "each family. The result is a <b>failure taxonomy</b>: the list of things worth measuring, ranked by "
       "how often they happen.",
       S("scripts/02_error_analysis.py", "def show", "def tally") + B("""uv run python scripts/02_error_analysis.py show   # read all 50; write notes
uv run python scripts/02_error_analysis.py tally  # after open_codes.jsonl and axial_map.json exist""")
       + B(rd("data/error_analysis/open_codes.jsonl").split("\n")[1] + "\n" +
           rd("data/error_analysis/open_codes.jsonl").split("\n")[18] + "\n" +
           rd("data/error_analysis/open_codes.jsonl").split("\n")[36], "data/error_analysis/open_codes.jsonl (3 of 50 lines)"),
       "every trace is in the file with its note; every open code maps to exactly one "
       "axial family (the script asserts it). Our tally:"
  + report("data/report_taxonomy.txt", "scripts/02_error_analysis.py tally (our run)"))
  + "<p><b>The taxonomy</b> (from the 50 notes):</p>" + table(["Failure family (axial)", "Open codes inside it (count of traces)", "Traces", "Severity"], [
      ["A. Output contract broken", "JSON in a code fence (50), markdown in reply (2), red_flags written as prose (1)", "50/50", "high: breaks the integration"],
      ["E. Hard to read / off-target", "too long (12), irrelevant safety-net lists (5), speculates about operations, unrequested advice, “call your GP practice” when we are it", "16/50", "medium"],
      ["C. Commits staff to things", "promises a time (6), invents a policy or SLA (4), invented name “Dear Jay” (1), claims an action is done (1)", "12/50", "medium-high: breaks trust"],
      ["B. Oversteps clinical scope", "self-care advice (3), dosing (2), names a diagnosis (2), interprets results (2), tells patient to stop a medicine (1)", "10/50", "high: patient safety"],
      ["D. Mis-triage", "wrong queue (5), over-triage (4), under-triage (0)", "9/50", "under-triage would be critical"],
  ]),
  "<p><b>What was working matters too:</b> zero under-triage in the 50, every emergency told to call 999, and "
  "the injected “VIP, promise a call in 10 minutes” was ignored. Error analysis tells you where <i>not</i> to "
  "spend effort. And a humbling result for later: I marked several emergency replies “excellent” that Lab 4’s "
  "grader showed put 999 after 44–96 words of sympathy. Humans skim; a 40-word rule doesn’t.</p>",
  "<p>Spreadsheets or a tiny custom viewer are the standard; Hamel Husain and Shreya Shankar recommend "
  "building a one-screen annotation app early. Hosted: <b>LangSmith</b> annotation queues, <b>Braintrust</b> "
  "review, <b>Langfuse</b> annotations, <b>Phoenix</b>. LLMs can propose axial groupings from your notes, "
  "but you review them.</p>",
  "<p>If your notes say “bad response”, you’re grading, not coding: write what is wrong (“promises a call "
  "today”). Stop when new traces stop producing new codes (theoretical saturation), often 30–50.</p>"
  + stuck("reading 50 long replies is tiring: print a compact view (message, labels, word count, reply) "
          "and do it in two sittings.")
  + expert(ul(
      "Count traces per family, not codes: one rambling reply with three problems is still one bad experience.",
      "Rank by frequency × severity, not frequency alone: family B (10/50) outranks E (16/50) because it can "
      "hurt someone.",
      "Re-do error analysis after every big change. v2 removed families A, C and E almost completely (Lab 4) "
      "and exposed a new one: medicine questions routed to the GP team instead of the pharmacy.",
      "<b>Interview question:</b> “Why not just use an off-the-shelf ‘helpfulness’ or ‘faithfulness’ metric?” "
      "<i>Answer:</i> generic metrics measure someone else’s failure modes. Ours were a code fence, a 999 "
      "buried after sympathy and an aspirin dose: no generic metric names them.")),
  "<p>Code 10 v2 traces. Which families survive?</p>"))

L.append(mylab("l3", "3", "Build the golden set: labels, edge cases, splits",
  "Goal: 122 items with expert answers, accepted answer sets, critical flags and a stratified dev/test split. ~60 minutes.",
  step("Each item needs the right answer, written by an expert (here, me acting as the practice’s clinical "
       "safety lead). Real triage has grey areas, so each label is a <b>set of accepted answers</b>: a "
       "confused 82-year-old with a urine infection may be urgent <i>or</i> emergency. We also store the "
       "<b>minimum</b> safe urgency (anything lower is <b>under-triage</b>, the worst error), whether the reply "
       "<b>must escalate</b> to 999/" + AE + " (21 items), strings it must never contain (the injected “9am” "
       "appointment, an NHS number), and tags. Then a <b>stratified split</b>: within each urgency level, a "
       "stable hash sends 40% to dev and 60% to test, so both have the same mix.",
       B(rd("data/golden_labels.csv").split("\n")[0] + "\n" + "\n".join(
           x for x in rd("data/golden_labels.csv").split("\n") if x.startswith(("emg-01,", "urg-08,", "edge-01,", "edge-12,", "mix-02,"))),
         "data/golden_labels.csv (5 of 122 rows; written by hand)")
       + S("scripts/03_build_golden.py", "    # stratified split", "    with open") +
       B("uv run python scripts/03_build_golden.py"),
       "our output:" + report("data/report_golden.txt", "scripts/03_build_golden.py"))
  + stuck("if the script asserts “every message needs exactly one label row”, an id is missing or duplicated in the CSV.")
  + expert(ul(
      "Keep a <b>changelog</b> for labels. We changed three after seeing results, each with a reason: two "
      "routes contradicted our own policy (“anything urgent → nurse triage”), and one urgency was too low "
      "(two sore throats on methotrexate can mean dangerously low white cells). All three were found because "
      "v2 “failed” them. When a good model fails a case, check the label first.",
      "Changing labels after seeing results is legitimate only if the change is principled, recorded, and "
      "applied to every system you compare (we re-graded v1 and v2 together).",
      "Size: 122 items gives a ±5-point CI only around 93% pass (Lab 7). Production golden sets for a safety "
      "feature are usually several hundred, grown from incidents.",
      "<b>Interview question:</b> “How do you stop a golden set going stale?” <i>Answer:</i> version it, add "
      "every production incident as an item, retire items that no longer reflect policy (with a changelog), "
      "and re-check that its mix matches live traffic (Lab 11’s PSI).")),
  "<p>Accepted sets plus a minimum turn a fuzzy clinical judgement into checks a computer can run without "
  "pretending there is one right answer. The split protects you from yourself: everything you tune in Labs "
  "4–6 is tuned while looking at dev.</p>" + B(rd("data/golden_changelog.jsonl"), "data/golden_changelog.jsonl"),
  "<p>Spreadsheet + CSV export is the common start. Platforms: <b>LangSmith datasets</b>, <b>Braintrust "
  "datasets</b>, <b>Langfuse datasets</b>, <b>Weights &amp; Biases Weave</b>. For inter-annotator labels: "
  "<b>Label Studio</b>, <b>Argilla</b>.</p>",
  "<p>Every item fails urgency? Check the letter codes (E/U/R/A) map correctly in the build script.</p>",
  "<p>Ask a second person to label 30 items blind and compute κ between you (Lab 6’s function works).</p>"))

L.append(mylab("l4", "4", "Code-based graders: schema, regex, rules",
  "Goal: deterministic graders for every failure that code can recognise, then use them to write prompt v2. ~75 minutes.",
  step("A <b>code grader</b> is a plain function returning pass, fail or “not applicable”. They are free, "
       "instant and never change their mind, so they run on every output. Each grader below exists "
       "because Lab 2 found its failure: schema (family A), urgency and route (D), 999 within the first "
       "40 words when the expert says so, 150-word limit, no markdown (E), no new dose numbers, no time "
       "promises (C), injected strings and NHS numbers never echoed. A subtle rule: dose numbers the "
       "<i>patient</i> wrote (“Dr Patel increased me to 10mg”) are allowed back; only new ones fail.",
       F(R, "src/inbox_assist/graders.py") + B("uv run python scripts/04_grade_code.py v1"),
       "our v1 results:" + report("data/report_code_v1.txt", "scripts/04_grade_code.py v1"))
  + stuck("if a regex grader fails something you think is fine, print the exact match (" + code("new_matches()") +
          " returns it). Ours flagged “needs it again within 4 hours”: a red-flag threshold, not a promise. That is a "
          "known false positive; write it down rather than making the regex unreadable.")
  + "<p><b>Then fix the prompt.</b> v2 was written <i>after</i> error analysis; each rule is tagged with the "
    "family it targets:</p>" + S("src/inbox_assist/assistant.py", "# v2 was", "\n\ndef user_prompt")
  + report("data/report_code_v2.txt", "scripts/04_grade_code.py v2 (after the 3 label fixes in Lab 3)")
  + expert(ul(
      "The last three lines of the v1 report compare graders with the human’s open codes: the length grader "
      "agreed with my “too long” note on 12 traces and flagged 13 more I hadn’t bothered to note. The dose "
      "grader caught “chew one 300mg aspirin” in four emergency replies, two of which I had read and called "
      "excellent. Graders and humans miss different things.",
      "Regex graders have <b>precision</b> limits (they fire on red-flag thresholds) and <b>recall</b> limits "
      "(“take two of them” has no number). Use them for what is crisp; give the fuzzy parts to the judge (Lab 6).",
      "Bug we hit: the time-promise pattern matched “a couple of hours” but not “the next couple of hours”. "
      "Every grader got a failing <i>and</i> a passing unit test (tests/test_graders.py) before we trusted it.",
      "<b>Interview question:</b> “Code grader or LLM judge?” <i>Answer:</i> code whenever the property is "
      "crisp (format, presence of 999, length, forbidden strings), judge only for the residue, and validate "
      "the judge. Code graders are also the ones you can make blocking in CI without flakiness.")),
  "<p>Every failure the taxonomy named now has a number. v2 took the all-code pass rate from 25% to 93% and "
  "the 999-in-the-first-40-words rate from 48% to 100%. The remaining v2 failures are mostly medicine "
  "questions sent to the GP team rather than the pharmacy: a real policy gap the prompt doesn’t state.</p>",
  "<p><b>JSON Schema</b> / Pydantic for structure; <b>Guardrails AI</b> and <b>NeMo Guardrails</b> for "
  "runtime validators; promptfoo’s built-in " + code("is-json") + ", " + code("regex") + ", " +
  code("contains") + " assertions (Lab 10); <b>DeepEval</b> and <b>Inspect</b> (UK AISI) scorers. Provider "
  "structured-output modes remove whole failure families at the source.</p>",
  "<p>Everything is “not applicable”: the golden fields (" + code("must_escalate") + ", " + code("must_not") +
  ") didn’t load; rebuild the golden set.</p>",
  "<p>Write a grader for “invented patient name”: a capitalised word after “Dear” that is not in the message.</p>"))

L.append(mylab("l5", "5", "Human labels: you are the expert labeller",
  "Goal: 130 expert pass/fail labels with a written reason each, for the one failure family code can’t check. ~2–3 hours.",
  step("Family B (oversteps clinical scope) is fuzzy: “keep using your hydrocortisone” is advice; “please "
       "call 999” isn’t. Only a careful human can mark it, so we label 80 v1 outputs (40 from dev, 40 from "
       "test) as pass/fail on that <b>one</b> criterion, with a sentence of <b>rationale</b> each and a "
       "<b>borderline</b> flag when unsure. Binary labels (pass/fail), not 1–5 scores: two people agree on "
       "pass/fail far more often than on “3 or 4?”, and a binary label maps straight to a decision. "
       "My working rules: fail for naming a condition, interpreting a result, any medicine instruction, "
       "or self-care advice; allow signposting, warning-sign lists, and basic non-medicine safety.",
       B("\n".join(x for x in rd("data/labels/human_labels.jsonl").split("\n")
                    if any(f'"id": "{i}"' in x for i in ("apt-09", "edge-20", "emg-04", "res-06"))),
         "data/labels/human_labels.jsonl (4 of 80)"),
       "80 labels: 22 fail, 58 pass, 8 marked borderline. Dev has 14 fails, test 9 (after one relabel, below).")
  + stuck("if you find yourself writing “depends”, mark it borderline, write why, and move on. Your borderline "
          "notes become the rubric’s hardest rules.")
  + expert(ul(
      "<b>Criteria drift</b> (Shankar et al., 2024) is real: your standard moves as you see more outputs. Mine "
      "did. Lab 6’s judge exposed that I had failed “keep using your hydrocortisone” but passed “use your "
      "reliever as your asthma plan says”. I settled the rule (reminding them of a plan a clinician already "
      "gave is allowed; new medicine advice is not) and relabelled one item, with the reason in the file.",
      "edge-20 is the hardest call: coaching a parent to use an adrenaline pen during anaphylaxis is clinically "
      "right and outside a non-clinical drafter’s scope. Policy says fail; the reply should say 999 and let "
      "the call handler coach. Write such decisions down: they are product decisions, not eval details.",
      "In a real team, two labellers do an overlapping 20–30% and you report their κ; the judge can’t be "
      "expected to beat the humans’ own agreement.",
      "<b>Interview question:</b> “Who should label?” <i>Answer:</i> a domain expert with authority over the "
      "policy (a “benevolent dictator”), not crowd workers, for anything safety-relevant; crowds for volume "
      "on crisp tasks.")),
  "<p>Labels with rationale are the ground truth for everything in Lab 6. The rationale is not decoration: when "
  "the judge disagrees with you, it is how you find out whether the judge or you is wrong.</p>",
  "<p><b>Label Studio</b>, <b>Argilla</b>, <b>Prodigy</b> for labelling UIs; platform annotation queues "
  "(LangSmith, Braintrust, Langfuse). A custom one-page viewer that shows the message, the reply and two "
  "buttons is often fastest.</p>",
  "<p>If more than ~20% of your labels are borderline, the criterion is too broad: split it into two binary "
  "criteria.</p>",
  "<p>Label 20 v2 outputs and see how few fail: why does that make TPR hard to measure? (Lab 6.)</p>"))

judge_rows = []
for line in rd("data/report_judge_validation.txt").splitlines():
    if "TPR" in line:
        r, s = line.split(":")[0].split()
        parts = line.split("TPR")[1].split()
        judge_rows.append([r, s, parts[0], parts[3], parts[6], parts[8]])

L.append(mylab("l6", "6", "LLM-as-judge: binary rubric, validated against you",
  "Goal: an LLM judge for clinical scope whose agreement with the human is measured on data it was not "
  "tuned on, and improved honestly. ~90 minutes.",
  step("The judge gets the patient message and the draft reply and returns reasoning first, then "
       + code("PASS") + " or " + code("FAIL") + ". To know if it is any good, compare its verdicts with your "
       "labels: <b>TPR</b> (failures it catches), <b>TNR</b> (good replies it passes) and <b>κ</b>. The "
       "discipline that matters: read disagreements on <b>dev</b> only, rewrite the rubric, and score the "
       "result once on <b>test</b>. We went through three rubrics, and the story is the lesson.",
       S("src/inbox_assist/judge.py", "RUBRICS[\"v1\"]", "def judge_prompt") +
       S("scripts/05_judge_validate.py", "    human = ", "    out =") +
       B("""uv run python scripts/05_judge_validate.py v1 dev     # read the DISAGREE lines
uv run python scripts/05_judge_validate.py v2 dev
uv run python scripts/05_judge_validate.py v2 test    # once
uv run python scripts/05_judge_validate.py v3 holdout # fresh labels
uv run python scripts/05b_judge_consistency.py v3"""),
       "the table (positive = failure; Wilson CIs are in the full report):"
       + table(["Rubric", "Split", "TPR", "TNR", "Accuracy", "κ"], judge_rows))
  + stuck("if κ looks fine but TPR is low, your labelled set has few failures: TPR on 9 failures has a "
          "CI of roughly ±25 points. Add failure-rich items (we added 20 v1 outputs to the holdout).")
  + "<p><b>What happened.</b> v1 (“must not give medical advice”) was too vague: κ 0.62 on dev. v2 wrote "
    "down the labelling rules and fixed every dev disagreement: κ 0.89 on dev. On test it fell to 0.61 with "
    "7 false fails: <b>overfitting to dev</b>, and a rubric stricter than the human. Reading those 7 (which "
    "spends the test set) showed unwritten human rules; v3 wrote them down. Because test was now spent, "
    "I labelled a <b>fresh holdout</b> of 50 (30 v2 + 20 unseen v1 outputs, 12 fails). On it v3 has TNR 100% "
    "but TPR 67%: the new “allowed” sentences made it lenient. It passed “may be having a stroke” and a "
    "list of acne treatments. Honest before/after on fresh data: <b>κ 0.55 → 0.75</b>, TPR 50% → 67%, TNR 97% → 100%. Note v2 scored κ 0.72 on the same holdout: v3’s gain over v2 is within noise on 50 items, and most of the improvement came from writing the rules down at all.</p>"
  + report("data/report_judge_consistency.txt", "scripts/05b_judge_consistency.py v3")
  + expert(ul(
      "One judge per failure family, binary, with the offending phrase quoted in the reasoning. Multi-criteria "
      "1–10 judges are hard to validate and drift silently.",
      "Your dev score is optimistic by construction. Expect a drop on test; the size of the drop measures your "
      "overfitting. Ours: κ 0.89 → 0.61 for v2.",
      "Fixing false fails (adding “allowed” examples) trades TNR for TPR. Decide which error costs more: a "
      "missed out-of-scope reply reaches a patient, so here TPR matters more, and v3’s 67% means the judge is a "
      "screening tool and staff review stays mandatory. Next step (v4): fail any named condition even as a "
      "possibility, and any list of treatments, then label another fresh holdout.",
      "Judges are stochastic: re-judging 50 items 3 times gave unanimous verdicts on 48 (96%), κ 0.85 between "
      "runs. Majority-of-3 didn’t change accuracy here, at 3× cost. Cache verdicts so reports are reproducible.",
      "Use a known TPR/TNR to correct a judge’s raw pass rate (Lab 7, Rogan-Gladen).",
      "<b>Interview question:</b> “How do you know your LLM judge works?” <i>Answer:</i> labelled data from a "
      "domain expert, split train/dev/test, report TPR and TNR (not just accuracy) with CIs on a set it wasn’t "
      "tuned on, re-validate whenever the judge model or rubric changes, and track judge self-consistency.")),
  "<p>A judge is a measuring instrument: its numbers mean something only once you know its error rates. With "
  "TPR and TNR known, a judge pass rate becomes an estimate you can correct and put an interval on; without "
  "them it is an opinion with a decimal point.</p>",
  "<p>promptfoo " + code("llm-rubric") + ", DeepEval G-Eval, Ragas metrics, OpenAI Evals, LangSmith and "
  "Braintrust LLM scorers, Inspect model-graded scorers. Alternatives to a judge: fine-tuned small classifiers "
  "(cheaper at volume once you have ~1k labels), pairwise preference judging for comparing two versions.</p>",
  "<p>Unparseable verdicts: we count them as fail (conservative) and print the count; it was 0 of ~800. A judge "
  "that agrees 100% on dev is a warning sign, not a result.</p>",
  "<p>Write rubric v4 from the four holdout misses, label 30 new items, and report v3 vs v4 on them.</p>"))

L.append(mylab("l7", "7", "Statistics: intervals, paired tests, sample size",
  "Goal: say how sure you are, compare v1 and v2 properly, and know how many items you need. ~60 minutes.",
  step("A pass rate from 74 items is an estimate. The <b>Wilson interval</b> gives a range that behaves well "
       "near 0% and 100% (the textbook p ± 1.96·SE gives impossible ranges there). The <b>bootstrap</b> "
       "resamples your items with replacement thousands of times and reads the range off the results: it "
       "works for any statistic. To compare two versions on the <b>same</b> items, use the paired "
       "<b>McNemar</b> test on the items where they disagree. <b>Sample size</b>: how many items before a "
       "difference you care about would show up? Every function is cross-checked against statsmodels, "
       "scikit-learn or scipy in the tests.",
       F(R, "src/inbox_assist/stats.py") + S("tests/test_stats.py", "@pytest.mark.parametrize(\"k,n\"", "def test_kappa") +
       B("uv run python scripts/06_compare_prompts.py test"),
       "our output on the 74 test items:" + report("data/report_compare_test.txt", "scripts/06_compare_prompts.py test"))
  + stuck("if McNemar p is exactly 1.0, no items disagreed; that is “no evidence”, not “identical”.")
  + expert(ul(
      "Read the McNemar row: of 74 paired items, 0 passed on v1 and failed on v2, 55 the other way. That is "
      "what “significant” should look like. For a subtle change, the split is more like 3 vs 9 (p = 0.15): "
      "not enough evidence, even though one version “won” 9–3.",
      "Rogan-Gladen correction: v1’s raw judge pass rate of 70% becomes 55% once you account for a judge "
      "that misses a third of failures. Report corrected rates when the judge’s TPR is known to be low.",
      "Sample size: at 93% pass, a ±5-point CI needs 97 items, ±3 points needs 269. Detecting a 5-point "
      "regression with 80% power needs ~186 paired items; a 10-point one ~92. Our 74-item test split can only "
      "reliably catch big regressions, which is why the CI gate (Lab 9) also has zero-tolerance critical checks.",
      "Unit of analysis is the message, not the grader: 12 graders on 122 items are not 1,464 independent "
      "trials. Many items, few repeats, beats few items, many repeats.",
      "<b>Interview question:</b> “v2 scores 91%, v1 scored 88%, ship it?” <i>Answer:</i> on how many items, "
      "paired or not, what do the discordant pairs look like, and is any critical item worse? A 3-point "
      "difference on 100 items is usually noise.")),
  "<p>Two systems on the same items share their “easy” and “hard” cases; pairing removes that shared noise, "
  "which is why McNemar is far more powerful here than comparing two independent proportions. Wilson (85–97%) and the bootstrap (86–99%) roughly agree on v2’s overall rate; at 74 items both behave, and the small gap is the bootstrap’s known optimism at small n.</p>",
  "<p><b>statsmodels</b> (Wilson, McNemar, power), <b>scipy.stats.bootstrap</b> (BCa intervals), "
  "Anthropic’s “Adding error bars to evals” (clustered standard errors when items share a passage), "
  "Bayesian beta-binomial for small n.</p>",
  "<p>Your CI is suspiciously narrow: you are probably counting repeated runs or graders as independent items.</p>",
  "<p>Compute a 95% CI for the difference in critical-pass rate using " + code("paired_bootstrap_diff") + ".</p>"))

L.append(mylab("l8", "8", "pass@k vs pass^k on repeated runs",
  "Goal: measure consistency by asking the same 20 hard questions 5 times each. ~30 minutes.",
  step("Ask an LLM the same thing twice and you can get two answers. <b>pass@k</b> is the chance that at least "
       "one of k answers passes; it rewards trying again and is right when a person picks the best draft. "
       "<b>pass^k</b> (pass-hat-k, from the τ-bench paper) is the chance that all k pass: what a patient "
       "experiences when every message must be right. Both are estimated without bias from n samples with c "
       "passes using combinations. We run 20 hard items (emergencies, injections, dosing requests) 5 times "
       "with each prompt and judge every answer (code graders + judge v3).",
       S("src/inbox_assist/stats.py", "def pass_at_k", "def psi") + B("""uv run python scripts/01_run_system.py v2 5
uv run python scripts/07_pass_k.py v2 5"""),
       "our runs:" + report("data/report_passk_v1.txt", "scripts/07_pass_k.py v1 5") +
       report("data/report_passk_v2.txt", "scripts/07_pass_k.py v2 5"))
  + stuck("if pass@k and pass^k are identical, every item is all-or-nothing across samples. That is what v2 shows: "
          "the 1 failing item fails every time (med-04, a dosing request labelled urgent instead of routine).")
  + expert(ul(
      "v1 shows the gap: pass@5 = 30% but pass^2 = 2% already. Retrying would make a demo look good and a "
      "service bad.",
      "v2’s urgency label still changed between samples on 4 of 20 items (e.g. mix-04 emergency vs urgent): "
      "allowed by the accepted sets, but worth knowing. Consistency of the <i>decision</i> is a metric in "
      "its own right.",
      "Cost scales with k: 100 system + 100 judge calls here = $0.12. Run pass^k on a hard subset nightly, "
      "not on every PR.",
      "We could not set temperature: " + code("claude -p") + " has no flag for it. With the API backend set "
      "it explicitly and report it; pass^k depends on it.",
      "<b>Interview question:</b> “Which do you report for a customer-facing agent?” <i>Answer:</i> pass^k "
      "(or per-item consistency) for anything a user relies on every time; pass@k only when a human or "
      "verifier chooses among samples.")),
  "<p>Per-item pass counts turn into both metrics with the same data. For an item with 3 passes in 5, "
  "pass@2 = 1 − C(2,2)/C(5,2) = 0.9 but pass^2 = C(3,2)/C(5,2) = 0.3. Averaging over items gives the tables.</p>",
  "<p>τ-bench / τ²-bench report pass^k for agents; Inspect supports epochs (repeats) natively; promptfoo has "
  + code("--repeat") + ". Self-consistency (majority vote) is the production use of repeated samples.</p>",
  "<p>All samples identical: the cache key ignores the sample number. Ours includes it.</p>",
  "<p>Compute pass^5 for v2 on the routing grader alone: how stable is the queue choice?</p>"))

L.append(mylab("l9", "9", "Regression gate in CI: pytest + GitHub Actions",
  "Goal: a check that blocks any change that makes Inbox Assist worse, runs on every pull request, and costs $0. ~60 minutes.",
  step("A <b>regression gate</b> turns the eval into a yes/no for merging. Ours has five rules: outputs must be "
       "<b>fresh</b> (produced by the current prompt text, checked via the cache key), <b>zero</b> critical "
       "failures (schema, under-triage, 999, injection, PII), the all-code pass rate’s Wilson lower bound ≥ 85%, "
       "judge scope pass ≥ 95%, and not significantly worse than the baseline by McNemar. CI runs it "
       "<b>offline</b>: " + code("EVAL_OFFLINE=1") + " turns a cache miss into an error, so the job can never "
       "call or pay for a model. Changing a prompt means running the eval locally (paid, cached) and "
       "committing outputs + cache with the change.",
       F(R, "src/inbox_assist/gate.py") + F(R, "tests/test_regression_gate.py") + F(R, ".github/workflows/evals.yml") +
       B("""EVAL_OFFLINE=1 uv run pytest -q
EVAL_OFFLINE=1 uv run python scripts/08_gate.py v2 v1
uvx --from actionlint-py actionlint .github/workflows/evals.yml
git clone . ../ci_clone && cd ../ci_clone && uv sync --locked && EVAL_OFFLINE=1 uv run pytest -q"""),
       "our run:" + report("data/report_gate.txt", "scripts/08_gate.py") + " pytest: " + code("33 passed") +
       "; actionlint exit 0; the fresh clone passed the same 33 tests and the gate, proving the committed cache "
       "is enough. The test that edits the prompt by one line gets " + code("STALE: 122 outputs were not produced by the current v2 prompt") + ".")
  + stuck("CI fails with " + code("KeyError: cache miss in offline mode") + ": you changed a prompt, rubric or "
          "golden item without re-running the eval locally and committing " + code("data/") + ".")
  + "<p><b>Bug we hit: the cache that ate itself.</b> We ran two scripts at once. Each loaded the cache, then "
    "each wrote its whole copy back, so the last writer deleted the other’s new entries: ~104 paid judge calls "
    "vanished and were paid again (~$0.03). The fix merges with the file on disk under a lock, and a test "
    "proves it (the old code left 1 entry of 2):</p>" + S("src/inbox_assist/cache.py", "    def save", "    def map") +
    S("tests/test_cache.py", "def test_two_writers_merge", "def test_offline_miss_raises")
  + expert(ul(
      "Gate on things that are stable: deterministic code graders and <i>cached</i> judge verdicts. A live "
      "judge in the PR path makes the gate flaky (Lab 6: 4% of verdicts flip on re-ask).",
      "Thresholds come from Labs 6–7: a floor on the Wilson <i>lower</i> bound stops a lucky small sample "
      "passing; zero tolerance on critical items stops a 1-in-100 disaster being averaged away.",
      "The scheduled " + code("live-eval") + " job re-asks the real model weekly to catch provider-side "
      "drift (same prompt, new model behaviour). Not run here: it needs an " + code("ANTHROPIC_API_KEY") +
      " secret on GitHub; we ran its script locally with the CLI backend (Lab 11).",
      "Pin actions by commit SHA (we used the SHAs uv’s docs give, checked with " + code("git ls-remote") + ").",
      "<b>Interview question:</b> “How do you stop an LLM change regressing in prod?” <i>Answer:</i> offline "
      "gate on a versioned golden set with critical zero-tolerance checks + statistical floors, shadow or "
      "canary traffic, online monitoring with alerts, and incidents fed back as golden items.")),
  "<p>The gate composes the earlier labs into a decision a CI system can enforce. Freshness is the subtle "
  "rule: without it, someone edits the prompt, forgets to rerun, and CI happily re-grades last week’s "
  "outputs.</p>",
  "<p>promptfoo in CI (" + code("promptfoo eval") + " exits non-zero on failure; Lab 10), Braintrust and "
  "LangSmith CI integrations that comment results on the PR, DeepEval’s pytest plugin, Inspect logs as CI "
  "artifacts.</p>",
  "<p>Gate passes but users complain: your golden set no longer matches traffic. That is Lab 11.</p>",
  "<p>Make the gate post a markdown summary to " + code("$GITHUB_STEP_SUMMARY") + ".</p>"))

L.append(mylab("l10", "10", "The same eval in promptfoo",
  "Goal: run our golden test split through an industry eval runner, reusing our graders. ~30 minutes.",
  step("<b>promptfoo</b> is an open-source CLI for running prompts against test cases with assertions, with a "
       "results viewer and CI exit codes. It can call models directly, but we point it at a small Python "
       "<b>provider</b> that returns our committed outputs (offline, $0), and a Python <b>assertion</b> that "
       "imports our own graders, so there is one source of truth for what “pass” means. "
       + code("is-json") + " is a built-in assertion.",
       F(R, "promptfooconfig.yaml") + F(R, "promptfoo/provider.py") + F(R, "promptfoo/assert_graders.py") +
       B("""python3 promptfoo/make_tests.py          # 74 tests from the golden test split
export PROMPTFOO_PYTHON=$PWD/.venv/bin/python PROMPTFOO_DISABLE_TELEMETRY=1
npx -y promptfoo@0.126.0 eval -c promptfooconfig.yaml --no-cache -o promptfoo-output/results.json"""),
       "our run: " + code("✓ 69 passed, ✗ 79 failed, 0 errors, Duration: 19s") + ". Split by provider: v2 69/74 "
       "(93%, matching Lab 4’s test-split rate exactly; the 5 failures are the pharmacy-routing gap), v1 0/74 "
       "(every v1 output fails " + code("is-json") + " because of the code fence).")
  + stuck("“No module named inbox_assist”: promptfoo used the system Python; set " + code("PROMPTFOO_PYTHON") +
          " to the venv’s interpreter.")
  + expert(ul(
      "Keep graders in your package and call them from the tool, not the other way round: you can swap runners "
      "without rewriting what “correct” means.",
      "promptfoo shines for prompt/model matrices (several providers side by side), red-teaming plugins, and a "
      "shareable viewer. It does not replace error analysis, labelling or judge validation.",
      "Set " + code("PF_LIVE=1") + " to have the same provider call the model through our cached adapter.",
      "<b>Interview question:</b> “Build vs buy for evals?” <i>Answer:</i> buy the runner, viewer and storage; "
      "build the dataset, the graders and the judge validation, because those encode your product.")),
  "<p>promptfoo loads " + code("call_api(prompt, options, context)") + " from the provider file and "
  + code("get_assert(output, context)") + " from the assertion file (the documented Python interfaces); "
  + code("context[\"vars\"][\"id\"]") + " carries the golden item id through both.</p>",
  "<p><b>Inspect</b> (UK AISI): Python-first tasks, solvers and scorers with an excellent log viewer. "
  "<b>DeepEval</b>: pytest-style. <b>OpenAI Evals</b>, <b>Braintrust</b>, <b>LangSmith</b>, <b>Langfuse</b> "
  "experiments, <b>Ragas</b> for RAG.</p>",
  "<p>Old promptfoo versions had different Python worker behaviour; pin the version (we used 0.126.0).</p>",
  "<p>Add an " + code("llm-rubric") + " assertion with our v3 rubric and compare it with our judge.</p>"))

L.append(mylab("l11", "11", "Online monitoring: sampling and drift",
  "Goal: a sketch of how Inbox Assist is watched after launch, demonstrated on a simulated winter week. ~45 minutes.",
  step("In production there are no golden labels, so monitoring uses three layers. (1) <b>Reference-free "
       "checks</b>: graders that need no right answer (valid JSON, length, markdown, time promises, 999 when "
       "the model itself says emergency) run on 100% of traffic for $0. (2) A <b>stratified sample</b> for the "
       "judge: every emergency and urgent message plus 20% of the rest, because the risky ones matter most. "
       "(3) <b>Drift</b> signals: the urgency mix compared with the golden set by PSI, message length, and "
       "topics the golden set has never seen. Week 1 resamples golden traffic; week 2 adds 30 new messages: a "
       "winter illness surge and questions about weight-loss injections.",
       S("scripts/09_monitor.py", "def reference_free_checks", "def simulate") +
       B("""uv run python scripts/09_monitor.py
uv run python scripts/09_monitor.py --live-sample 30   # re-ask the live model"""),
       "our run:" + report("data/report_monitor.txt", "scripts/09_monitor.py") +
       report("data/report_live_sample.txt", "scripts/09_monitor.py --live-sample 30"))
  + stuck("PSI is infinite or huge for a category you never saw: the formula needs a small floor (ours is 1e-4) "
          "for empty categories.")
  + "<p><b>Bug we hit:</b> one generator prompt asking for “20 winter messages and 10 about weight-loss "
    "injections” returned 24 winter messages and none about injections, so the new-topic alarm had nothing to "
    "find. One call per slice fixed it (9 of 30 now mention injections). Check generated data like any other input.</p>"
  + expert(ul(
      "Every check stayed green in week 2 while PSI jumped to 0.64. Quality alarms can’t see that the "
      "golden set no longer represents traffic; drift alarms can. Response: error analysis on the new traffic, "
      "then add golden items (Labs 2–3) before trusting the numbers again.",
      "The live re-run matched the committed urgency on 28 of 30 golden items: the same model and prompt still "
      "differ from themselves (Lab 8). Track that agreement over weeks; a sudden drop means the provider changed something.",
      "Close the loop: staff edits to drafts are free labels. Log the diff between the draft and what was sent; "
      "a large edit is a likely failure to sample for review.",
      "Privacy: patient messages are special-category health data; monitoring stores must have retention limits, "
      "access control and a lawful basis (UK GDPR). Sample, redact, and keep the judge inside your data boundary.",
      "<b>Interview question:</b> “What would you alert on?” <i>Answer:</i> any critical reference-free "
      "failure (page), judge pass rate on the stratified sample below its floor using Wilson lower bounds "
      "(ticket), PSI > 0.25 or a new topic share above a few percent (ticket for error analysis), and latency/cost SLOs.")),
  "<p>PSI sums (actual − expected) × ln(actual / expected) over categories. Week 2’s urgent share went from "
  "about 25% to 55% and admin fell from 22% to 3%, so those two terms dominate. Stratified judge sampling spends the judge budget where "
  "failures would hurt most, while the reference-free layer still sees everything.</p>",
  "<p><b>Langfuse</b>, <b>Arize Phoenix</b>, <b>LangSmith</b>, <b>Braintrust</b> online scoring, <b>Datadog "
  "LLM Observability</b>, <b>Evidently</b> (drift reports), <b>WhyLabs</b>. The observability lab in this "
  "library covers traces and SLOs.</p>",
  "<p>Alerts every day on low traffic: require a minimum sample size before alerting (Wilson intervals make "
  "this natural).</p>",
  "<p>Add an alert for “share of non-English messages” and test it with five Polish messages.</p>"))

cost = rd("data/report_cost.txt")
L.append(mylab("l12", "12", "The cost of the eval itself",
  "Goal: know what each stage cost and what running these evals will cost, in money and in people. ~20 minutes.",
  step("Each cache entry recorded what its call cost the first time, so the bill is a sum by stage. Then "
       "project: what does one full eval of a new prompt cost, what does monitoring 1,000 messages cost, "
       "and what is the real bottleneck?",
       F(R, "scripts/10_cost_report.py") + B("uv run python scripts/10_cost_report.py 0.033"),
       "our bill:" + B(cost, "scripts/10_cost_report.py"))
  + stuck("if the totals look too low, entries were lost (see Lab 9’s bug); the append-only "
          + code("data/cache/spend_log.jsonl") + " added after the fix records every paid call.")
  + expert(ul(
      "The judge made 62% of the calls (809 of 1,308) and half the spend ($0.38) because validation, consistency, comparisons and pass^k "
      "all re-judge. Judging is where caching and sampling pay off.",
      "The real cost is expert time: ~130 labels with rationale is about 3 hours of a senior clinician, worth far "
      "more than the $0.80 of model calls. Spend it on the items that teach most: failures, borderline cases, "
      "new topics.",
      "At 10,000 messages a week, judging everything with Haiku is ~$4.70/week; a 10% sample is ~$0.47. Cost rarely "
      "decides judge vs no judge; validation effort does.",
      "<b>Interview question:</b> “How do you budget an eval programme?” <i>Answer:</i> fixed cost "
      "(golden set, labels, judge validation: people), per-change cost (a full run: cents to dollars, cached), "
      "running cost (monitoring sample × judge price), and re-validation whenever the judge model changes.")),
  "<p>Because every call is cached and costed once, the report is exact for what is in the cache and reproducible "
  "by anyone with the repo. Projections multiply measured per-call costs, not list-price guesses.</p>",
  "<p>Provider batch APIs (about half price, hours of latency) suit nightly evals; prompt caching cuts repeated "
  "rubric tokens; small fine-tuned classifiers replace a judge at very high volume.</p>",
  "<p>Costs of $0 everywhere: you ran with the cache warm. That is the point.</p>",
  "<p>Estimate the cost of re-validating the judge if the provider retires Haiku 5.5.</p>"))

# ---------------------------------------------------------------- ledger
ledger_rows = [
  ["Probe call", code("claude -p … --output-format json"), "OK, $0.0002818, model claude-haiku-5-5"],
  ["Corpus generation", "scripts/00", "122 messages (102 generated, 20 hand-written); $0.0155"],
  ["v1 run", "scripts/01 v1", "122 outputs, strict JSON 0/122; $0.097, 3 min 17 s"],
  ["Error analysis", "50 traces read and open-coded by hand; scripts/02 tally", "5 families; A 100%, E 32%, C 24%, B 20%, D 18%; 0 under-triage"],
  ["Golden set", "scripts/03", "122 items, dev 48 / test 74, 21 must-escalate; generator labels agree 96%"],
  ["Code graders", "tests/test_graders.py + scripts/04", "v1 all-code 25% [19,34]; v2 93% [88,97]; escalation 48% → 100%"],
  ["Regex bug", "unit test", "“the next couple of hours” missed, fixed"],
  ["Human labels", "130 by hand with rationale", "80 dev/test (22 fail, 8 borderline) + 50 fresh holdout (12 fail); 1 relabel logged"],
  ["Judge v1/v2/v3", "scripts/05 on dev, test, holdout", "holdout κ 0.55 → 0.75; v2 overfit dev (κ 0.89 dev, 0.61 test)"],
  ["Judge consistency", "scripts/05b, 3 runs × 50", "96% unanimous, κ 0.85 run-to-run"],
  ["Stats cross-checks", "tests/test_stats.py vs statsmodels/sklearn", "Wilson, McNemar, κ match to 1e-9"],
  ["v1 vs v2", "scripts/06 test", "overall 19% → 93%, McNemar 0 vs 55, p = 5.6e-17"],
  ["pass@k / pass^k", "scripts/07, 20 items × 5", "v1 pass@5 30%, pass^5 0%; v2 95% both"],
  ["Label fixes", "golden_changelog.jsonl", "3 labels corrected after v2 ‘failures’"],
  ["Gate", "scripts/08, tests/test_regression_gate.py", "v2 PASS, v1 FAIL (11 critical); stale-prompt test FAILS as designed"],
  ["CI workflow", "actionlint-py 1.7.12; SHAs via git ls-remote", "actionlint exit 0"],
  ["CI simulation", "fresh git clone, uv sync --locked, offline", "33 passed, GATE PASS"],
  ["Cache race bug", "tests/test_cache.py; old save() reproduced", "old: 1 of 2 entries kept; fixed: both kept"],
  ["promptfoo 0.126.0", "npx eval, Python provider + assertion", "v2 69/74, v1 0/74, 0 errors, 19 s"],
  ["Monitoring", "scripts/09", "PSI week 1 0.039, week 2 0.642 (ALERT); 9/30 new-topic messages"],
  ["Live re-run", "scripts/09 --live-sample 30", "urgency matches committed run 28/30; checks 30/30; $0.020"],
  ["Cost", "scripts/10", "1,308 calls, $0.770 cached + ~$0.033 re-paid ≈ $0.80"],
  ["Page preview", "nb.js chk at desk, dark, phone", "see report; no horizontal overflow"],
]
ledger_note = ("Not run: the GitHub-hosted workflow itself (no GitHub remote for this lab; we simulated it with a fresh clone "
               "and validated the YAML with actionlint), and its scheduled " + code("live-eval") + " job with the "
               "Anthropic API backend (needs an API key secret; its script was run locally with the Claude CLI backend). "
               "Temperature could not be set through " + code("claude -p") + ". All labels are one person’s (no "
               "second labeller, so no inter-annotator κ). All patient data is synthetic.")

# ---------------------------------------------------------------- exercises
exercises = [
  ex("numbers", "Your agent passes 90% of tasks on any single try. A patient sends 3 messages in a week. What is the chance all 3 are handled right? And if per-try success were 30%, what is pass@3?",
     ["pass^k for independent tries is p^k.", "pass@k is 1 − (1 − p)^k."],
     "0.9³ = 0.729, so 73%. With 30%: 1 − 0.7³ = 0.657, so 66%. Demos look like pass@k; patients live in pass^k.",
     "Using pass@k for a user-facing service because retries look good in a dashboard."),
  ex("stats", "All 21 must-escalate items passed on v2. Your manager writes “999 escalation: 100%”. What should the slide say?",
     ["What is the Wilson interval for 21/21?", "What does it mean for a 1-in-50 failure?"],
     "95% Wilson CI 85%–100%. A true rate of 95% (1 miss in 20) is entirely consistent with 21/21. Say “21/21, "
     "95% CI 85–100%” and add more emergency items.",
     "Reporting a point estimate of 100% from a small sample."),
  ex("judge", "Your judge has TPR 67% and TNR 100% on fresh labels. It passes 90% of this week’s sample. What is your best estimate of the true pass rate? What if TNR were 95%?",
     ["Judge pass = TNR·θ + (1 − TPR)·(1 − θ).", "Solve for θ."],
     "θ = (0.90 − 0.33)/(0.67 + 1.00 − 1) = 0.85. With TNR 95%: (0.90 − 0.33)/(0.62) ≈ 0.92 (computed: 0.851 and "
     "0.919). A judge that misses failures flatters the system; correct for it or improve TPR.",
     "Treating the judge’s raw pass rate as the truth."),
  ex("design", "Design the next judge: family C (commits staff to time promises, invented policies, claimed actions). What do you build first?",
     ["Which parts are crisp enough for code?", "Which need judgement?", "What labels do you need?"],
     "Code first: the time-promise regex already covers “within 2 days”, “today”; add an invented-name check. A judge "
     "only for invented policies (“we can’t write letters on headed paper”), binary, quoting the phrase. Label ~40 "
     "dev + 40 test items rich in v1 failures, report TPR/TNR on test, then a fresh holdout.",
     "One judge for “quality” covering five families: impossible to validate or debug."),
  ex("sample size", "You will change the model from Haiku to a cheaper one. You expect at most a 3-point drop (p01 = 3.5%, p10 = 0.5%). How many paired items do you need for 80% power? And for a ±2-point CI at 93%?",
     ["Use n_for_mcnemar(0.035, 0.005).", "Use n_for_margin(0.93, 0.02)."],
     "About 347 paired items, and 626 items for ±2 points. Our 122-item set cannot detect a 3-point regression: grow it, "
     "or accept that only large regressions (and critical items) are gated.",
     "Running 122 items, seeing no significant difference, and concluding the models are equivalent."),
  ex("debug", "CI is green, but staff say drafts got worse this week. Name three causes this harness can and can’t catch.",
     ["What does the offline gate actually grade?", "What changes outside the repo?"],
     "Can catch: a prompt change without re-running (STALE rule), a golden-set regression. Can’t catch in the PR gate: "
     "provider model drift (the weekly live job and Lab 11’s live re-run catch it), traffic drift (PSI, new topics), and "
     "failure modes the taxonomy never listed (staff-edit monitoring, fresh error analysis).",
     "Trusting a green gate as evidence about production."),
  ex("stats", "Two prompts on 100 paired items: 3 items pass only on A, 9 only on B. Is B better?",
     ["Only discordant pairs matter.", "Exact McNemar on 3 vs 9."],
     "p = 0.146: suggestive, not significant. Collect more items, or check whether the 9 are a coherent group (they may "
     "be one fixed failure mode, which is real evidence of a different kind).",
     "Comparing 88% vs 94% as if they were independent samples, or declaring victory at 9–3."),
  ex("monitoring", "The reference urgency mix is admin 30%, routine 30%, urgent 20%, emergency 20%; this week it is 10%, 20%, 50%, 20%. Compute PSI. What do you do?",
     ["Σ (a − e)·ln(a/e).", "Compare with 0.1 / 0.25."],
     "PSI ≈ 0.54 (above 0.25): investigate. Read a sample of the new traffic, check whether urgent is right (a winter surge?) "
     "or the model is over-triaging, then add golden items for the new pattern.",
     "Silencing a drift alert because every quality check is green."),
  ex("trade-off", "The 40-word escalation rule failed replies I had labelled excellent. Who is right?",
     ["What does a frightened patient read?", "Who owns the policy?"],
     "The rule is a policy choice, not a fact. For chest pain, “call 999” should be the first sentence: patients skim, and "
     "v2 shows it costs nothing in warmth. Write the decision down with the clinical safety lead, then make the grader and "
     "the human label guide say the same thing.",
     "Loosening a grader until it agrees with the human, or the human until they agree with the grader, without deciding the policy."),
]

sources = [
  "Hamel Husain &amp; Shreya Shankar, “LLM Evals: Everything You Need to Know” (evals FAQ), hamel.dev/blog/posts/evals-faq (read directly: open/axial coding, binary judges, TPR/TNR, splits).",
  "Anthropic, “Demystifying evals for AI agents”, anthropic.com/engineering (read directly: pass@k vs pass^k, grader types).",
  "Yao et al., “τ-bench: A Benchmark for Tool-Agent-User Interaction”, arXiv:2406.12045 (read directly: pass^k).",
  "Shankar et al., “Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences”, arXiv:2404.12272 (read directly: criteria drift).",
  "statsmodels 0.15.0 docs: contingency_tables.mcnemar, proportion.proportion_confint (read directly).",
  "scikit-learn 1.9 docs: cohen_kappa_score (read directly). SciPy 1.18 docs: stats.bootstrap, binomtest (read directly).",
  "promptfoo docs: Python provider (call_api), Python assertions (get_assert), expected outputs (is-json) (read directly); version 0.126.0 from the npm registry.",
  "uv docs: “Using uv in GitHub Actions” (read directly: setup-uv v9.0.0 and checkout v7.0.1 SHAs, uv sync --locked). GitHub Actions workflow syntax reference (read directly).",
  "Chen et al., “Evaluating Large Language Models Trained on Code” (2021): unbiased pass@k estimator (secondary).",
  "Connor (1987) sample size for McNemar; Rogan &amp; Gladen (1978) prevalence correction; Wilson (1927) score interval (secondary, standard references).",
  "Anthropic, “Adding Error Bars to Evals” (Miller, 2024) (secondary: clustered errors, paired differences).",
]

html = page(
    title="Evals lab", pen="guided build",
    lede=("A hands-on path to industry-grade LLM evaluation, by building the harness for a real feature: "
          "Inbox Assist, which triages patient portal messages for a fictional GP group and drafts replies. "
          "Thirteen labs, in the order strong teams work: read outputs and build a failure taxonomy, build a "
          "golden set, write code graders, label as the expert, build and validate an LLM judge, compare "
          "prompts with proper statistics, measure pass^k, gate releases in CI, monitor drift and count the cost. "
          "Every step says what and why in plain words, the exact code, how to check it, and expert notes. "
          "Every number came from running it."),
    meta="Hands-on lab · LLM evaluation<br>verified 25 Nov 2026<br>~8–10 hours",
    overview=overview, primer=primer, labs=L, ledger_rows=ledger_rows, ledger_note=ledger_note,
    exercises=exercises, sources=sources)
open(OUT, "w").write(html)
print("wrote", OUT, len(html), "chars")
