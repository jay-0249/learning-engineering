"""Render the FDE prep hub (docs/fde-prep/index.html) in the landing-page design.

Data lives in SECTIONS below; animation cross-links come from the notebook → animation map
in libraries/fde-prep/src/scripts/inject_anim.py, and concept titles from cards.js.
"""
import html, json, os, re

KINDS = {  # kind: (label, colour var, soft var, text colour var)
    "notebook": ("Notebook", "var(--sky)", "var(--sky-soft)", "var(--sky-ink)"),
    "lab": ("Lab", "var(--olive)", "var(--olive-soft)", "var(--olive-ink)"),
    "anim": ("Animations", "var(--clay)", "var(--clay-soft)", "var(--clay-ink)"),
    "drill": ("Revision", "var(--amber)", "var(--amber-soft)", "var(--amber-ink)"),
    "deck": ("Deck", "var(--ink)", "var(--line)", "var(--ink)"),
    "guide": ("Guide", "var(--clay)", "var(--clay-soft)", "var(--clay-ink)"),
}

ICONS = {
    "notebook": '<svg viewBox="0 0 24 24"><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9 8h6M9 12h6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "lab": '<svg viewBox="0 0 24 24"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.8"/></svg>',
    "anim": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 8.5v7l6-3.5z" fill="currentColor"/></svg>',
    "drill": '<svg viewBox="0 0 24 24"><rect x="4" y="6" width="13" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 3h10a2 2 0 0 1 2 2v12" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "deck": '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 17v3M8 21h8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "guide": '<svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
}

SECTIONS = [
    ("start", "Start here", "The fastest way in: the overview, the visual explainers, revision, and what to build for your portfolio.", [
        ("One-week deck", "deck/index.html", "deck", "105 slides, day by day: primers, exercises with answers, a slide per lab, and the growth path."),
        ("Concepts in Motion", "concepts/index.html", "anim", "23 step-through animations, from tokens and attention to KV cache, LoRA, RAG and prompt injection."),
        ("Concept flash revision", "concepts/flash.html", "drill", "128 cards from the animations. Again / Got it, spaced repetition, progress kept on your device."),
        ("Notebook flash revision", "concepts/nbflash.html", "drill", "~2,300 cards from every notebook: terms, interview questions and exercises. Filter by type."),
        ("Portfolio projects & growth path", "notes/portfolio-deep.html", "guide", "13 agent projects on real problems and data, a coach's playbook, and the L0 → L5 path with a self-assessment."),
    ]),
    ("foundations", "AI engineering foundations", "How models learn, how they run, what they cost, and how to measure them honestly.", [
        ("From ML to AI", "notes/ml-deep.html", "notebook", "The learning loop, loss, gradient descent and backprop, generalisation, honest metrics, the road to generative AI."),
        ("Language models & transformers", "notes/tf-deep.html", "notebook", "Tokenisation, attention by hand, parameter counting, MoE, scaling laws, training cost and post-training."),
        ("LLM inference", "notes/inf-deep.html", "notebook", "Prefill vs decode, KV-cache sizing, batching, speculative decoding, quantisation, hardware and serving engines."),
        ("Foundations & cost", "notes/foundations-deep.html", "notebook", "Models, pricing, hosting, self-hosting economics, adaptation levers, FinOps and napkin maths."),
        ("Statistics & experiments", "notes/st-deep.html", "notebook", "Error bars on evals, power, paired and clustered tests, pass@k vs pass^k, A/B tests and ROI."),
        ("Fine-tuning in practice", "notes/ft-deep.html", "notebook", "When to tune and when not to, LoRA / QLoRA / DPO / RL, data, memory maths, evaluation and serving."),
    ]),
    ("agents", "Agents and frameworks", "Loops, tools and orchestration, and the three frameworks you are most likely to meet.", [
        ("Building agents", "notes/agents-deep.html", "notebook", "Loops, tools, harnesses, patterns, cost, evals, and when not to build an agent."),
        ("Orchestration", "notes/orchestration-deep.html", "notebook", "Topologies, failure modes, state, protocols, frameworks in the wild, and how to pick."),
        ("LangGraph", "notes/langgraph-deep.html", "notebook", "Component by component: graphs, persistence, human-in-the-loop, streaming, deployment."),
        ("LangChain", "notes/langchain-deep.html", "notebook", "create_agent, middleware, tools, structured output, RAG and memory."),
        ("Google ADK", "notes/adk-deep.html", "notebook", "Runner, sessions, events, workflows, callbacks, plugins and evaluation."),
    ]),
    ("rag", "Memory, RAG and data", "Context that stays correct: retrieval, memory, and the data plumbing underneath.", [
        ("Memory & RAG concepts", "notes/memrag-concepts.html", "notebook", "Chunking, embeddings, retrieval, reranking, memory types and context engineering."),
        ("Memory & RAG flows", "notes/memrag-flows.html", "notebook", "Eleven production flows with components, numbers, options and trade-offs."),
        ("Data engineering for AI", "notes/de-deep.html", "notebook", "Pipelines, contracts, quality, document parsing, PII, permission-aware retrieval, labelling."),
    ]),
    ("quality", "Production quality", "Measure it, watch it, keep it up, keep it safe.", [
        ("Evals", "notes/evals-notebook.html", "notebook", "Eval sets, graders, LLM judges, agent evals and tooling."),
        ("Observability", "notes/observability-deep.html", "notebook", "Tracing, the OpenTelemetry GenAI conventions, metrics, SLOs and tools."),
        ("Reliability", "notes/reliability-deep.html", "notebook", "Retries, fallbacks, capacity, incidents and safe rollout."),
        ("Security", "notes/security-deep.html", "notebook", "Prompt injection, the lethal trifecta, guardrails, MCP risks and governance."),
    ]),
    ("shipping", "Shipping and tools", "How the work actually gets done, and how it gets tested in interviews.", [
        ("Claude Code & AI coding tools", "notes/cc-deep.html", "notebook", "Claude Code from setup to expert, then Codex, Cursor, Copilot, open-source agents, any-model setups and cost."),
        ("Coding rounds", "notes/cr-deep.html", "notebook", "Current interview formats and AI rules, LLM-app Python, algorithms, take-homes and debugging."),
        ("AI product & UX", "notes/ux-deep.html", "notebook", "Designing for errors, human review, trust research, pricing, metrics and the productivity evidence."),
    ]),
    ("fde", "The FDE role", "Customers, judgement and careers: the half of the job that isn't code.", [
        ("FDE interview notes", "notes/fde-deep.html", "notebook", "The role, interview loops, every round with a framework, a playbook and a two-week plan."),
        ("FDE soft skills", "notes/softskills-deep.html", "notebook", "Discovery, trust, stakeholders, scoping, negotiation, executive writing and incidents."),
        ("Field guide", "notes/field-guide.html", "notebook", "Product archetypes (voice, image, video, code, support) and how each is evaluated."),
        ("Case-study curriculum", "notes/case-curriculum.html", "notebook", "Real deployments, re-checked against independent evidence."),
    ]),
]

LABS = [
    ("RAG", "notes/rag-lab.html", "Help-centre RAG over 49 messy documents with traps.", "Hybrid search + rerank put the right passage first 88% of the time. Query rewriting made it worse."),
    ("LangGraph agent", "notes/agent-lab.html", "A parcel agent with human approval and crash-safe writes.", "pass@1 was 0.98, but pass^5 was 0.91. Consistency is the real test."),
    ("Evals", "notes/evals-lab.html", "An eval suite for a GP-practice inbox, with a CI gate.", "Prompt v1 → v2: 19% → 93% pass. The judge agreed with humans at κ 0.75."),
    ("AI security", "notes/sec-lab.html", "50 prompt-injection attacks against 8 defences.", "Stacked defences cut attack success from 44% to 4% against a worst-case model."),
    ("Observability", "notes/obs-lab.html", "Tracing, cost and SLO alerts for a freight assistant.", "Tail sampling kept all 212 failures. 10% head sampling kept 14."),
    ("Inference serving", "notes/inf-lab.html", "Load-test and capacity-plan a local model.", "Temperature 0 gave 3 different answers to 6 identical concurrent requests."),
    ("Fine-tuning", "notes/ft-lab.html", "LoRA on a 135M model on a laptop CPU.", "F1 0.51 → 0.92, yet the API stayed cheaper below ~708k messages a month."),
    ("Claude Code", "notes/cc-lab.html", "A pro setup: hooks, skills, subagents, MCP, a team plugin, CI.", "A reviewer subagent caught a planted bug in a real headless run."),
]

PATHS = [
    ("🌱 New to AI", "Build the mental model first, then make it real.", [("From ML to AI", "notes/ml-deep.html"), ("Transformers", "notes/tf-deep.html"), ("Inference", "notes/inf-deep.html"), ("RAG lab", "notes/rag-lab.html")]),
    ("⏱️ Interview in a week", "The deck day by day, exercises before answers, 15 minutes of recall daily.", [("The deck", "deck/index.html"), ("Flash revision", "concepts/nbflash.html"), ("FDE notes", "notes/fde-deep.html"), ("Mock coding round", "notes/cr-deep.html")]),
    ("🧭 Aiming for FDE roles", "Show judgement with customers and systems, not just code.", [("FDE notes", "notes/fde-deep.html"), ("Soft skills", "notes/softskills-deep.html"), ("2 portfolio projects", "notes/portfolio-deep.html"), ("Practise the pitch", "notes/portfolio-deep.html#story")]),
    ("🔁 Night before", "Recap, not new material.", [("Deck recap slides", "deck/index.html"), ("Concept cards", "concepts/flash.html"), ("Notebook cheat sheets", "notes/foundations-deep.html#cheat")]),
]

# ---------- Shared site kit (landing page + hub) ----------
# Design tokens. The *-ink variants are the accent colours to use for TEXT (WCAG AA >= 4.5:1 on
# --bg, --surface and the matching -soft fill in both themes); the bright accents stay for fills,
# borders and graphics. --clay-fill / --olive-fill carry white text (>= 4.5:1) in both themes.
TOKENS = """
:root{--bg:#faf9f5;--surface:#fff;--ink:#141413;--muted:#5e5d59;--line:#e8e6dc;--mid:#b0aea5;
--clay:#d97757;--clay-soft:#f6e3da;--sky:#6a9bcc;--sky-soft:#e1ebf5;--olive:#788c5d;--olive-soft:#e7ecdf;
--amber:#c9a227;--amber-soft:#f6edcf;--shadow:0 1px 2px #1414130d,0 8px 24px #1414130f;
--clay-ink:#a54e32;--clay-display:#c15f3c;--sky-ink:#3f6c99;--olive-ink:#606e4e;--amber-ink:#7f6822;--clay-fill:#bd5636;--olive-fill:#66774f;
color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141413;--surface:#1f1e1c;--ink:#f0eee6;--muted:#b0aea5;--line:#33322e;--mid:#6b6a64;
--clay:#e08a6c;--clay-soft:#3a2a23;--sky:#8fb4dc;--sky-soft:#1f2a36;--olive:#9fb381;--olive-soft:#262d1f;--amber:#e0c25a;--amber-soft:#34301d;--shadow:0 1px 2px #0006,0 8px 24px #0005;
--clay-ink:#e08a6c;--clay-display:#e08a6c;--sky-ink:#8fb4dc;--olive-ink:#9fb381;--amber-ink:#e0c25a;
color-scheme:dark}}
::selection{background:var(--clay-soft);color:var(--ink)}
:focus-visible{outline:2px solid var(--clay-ink);outline-offset:2px}
[hidden]{display:none!important}
"""

# Top navigation. Markup: <header class="nav nav-lg|nav-md"> ... <nav aria-label="Main">
#   <button class="navmenu" aria-expanded aria-controls="navlinks"> <div class="navlinks" id="navlinks">links</div>
#   <button id="le-theme" class="navtheme"> <a class="cta-s"> </nav>
# nav-lg collapses the section links into the Menu button at <= 900px, nav-md at <= 700px.
NAV_CSS = """
.nav{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 85%,transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;align-items:center;gap:16px;height:58px}
.brand{display:flex;align-items:center;gap:10px;font:600 16px/1 Poppins,sans-serif;text-decoration:none;white-space:nowrap}
.brand i{width:28px;height:28px;border-radius:50%;background:var(--clay);display:grid;place-items:center;color:#fff;font:700 12px/1 Poppins,sans-serif;font-style:normal}
.nav nav{margin-left:auto;display:flex;align-items:center;gap:12px;font:500 14px/1 Poppins,sans-serif}
.navlinks{display:flex;align-items:center;gap:4px}
.navlinks a{display:inline-flex;align-items:center;height:40px;padding:0 9px;border-radius:10px;text-decoration:none;color:var(--muted);white-space:nowrap}
.navlinks a:hover{color:var(--ink);background:color-mix(in srgb,var(--surface) 70%,transparent)}
.navtheme,.navmenu{flex:none;height:40px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.navtheme{width:40px;padding:0;border-radius:50%;font:17px/1 system-ui;display:grid;place-items:center}
.navmenu{display:none;align-items:center;gap:7px;padding:0 13px 0 11px;border-radius:999px;font:500 14px/1 Poppins,sans-serif}
.navmenu svg{width:16px;height:16px}
.navmenu:hover,.navtheme:hover{border-color:var(--mid)}
.cta-s{display:inline-flex;align-items:center;height:40px;padding:0 16px;border-radius:999px;background:var(--ink);color:var(--bg)!important;text-decoration:none;white-space:nowrap;flex:none}
.nav .cta-s:focus-visible,.navtheme:focus-visible,.navmenu:focus-visible{outline-offset:3px}
@media (max-width:900px){
 .nav-lg .navmenu{display:inline-flex}
 .nav-lg .navlinks{display:none;position:absolute;top:calc(100% + 6px);right:max(16px,calc((100% - 1120px) / 2 + 20px));min-width:220px;flex-direction:column;align-items:stretch;gap:2px;padding:6px;
  background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);animation:navin .16s ease-out}
 .nav-lg.open .navlinks{display:flex}
 .nav-lg .navlinks a{height:44px;padding:0 14px;color:var(--ink);font-size:15px}
 .nav-lg .navlinks a:hover{background:var(--bg)}
 .nav-lg .navlinks a:focus-visible{outline-offset:-2px}
}
@media (max-width:700px){
 .nav-md .navmenu{display:inline-flex}
 .nav-md .navlinks{display:none;position:absolute;top:calc(100% + 6px);right:16px;min-width:220px;flex-direction:column;align-items:stretch;gap:2px;padding:6px;
  background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);animation:navin .16s ease-out}
 .nav-md.open .navlinks{display:flex}
 .nav-md .navlinks a{height:44px;padding:0 14px;color:var(--ink);font-size:15px}
 .nav-md .navlinks a:hover{background:var(--bg)}
 .nav-md .navlinks a:focus-visible{outline-offset:-2px}
}
@keyframes navin{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
@media (max-width:480px){.brand .bt{display:none}.nav .wrap{gap:10px}.nav nav{gap:8px}.cta-s{padding:0 14px}}
@media (max-width:359px){.navmenu{padding:0 10px}.cta-s{padding:0 11px}}
@media (prefers-reduced-motion:reduce){.navlinks{animation:none!important}}
"""

NAV_JS = """<script>(function(){
// A deep link (#about, #labs, ...) is scrolled to before the web fonts arrive and reflow the page; re-align once they have.
var id=location.hash.slice(1);if(id&&document.fonts&&document.getElementById(id)){document.fonts.ready.then(function(){var t=document.getElementById(id);if(t&&location.hash.slice(1)===id)t.scrollIntoView({behavior:'auto'});});}
var h=document.querySelector('header.nav'),b=h&&h.querySelector('.navmenu'),m=document.getElementById('navlinks');if(!b||!m)return;
function set(o){h.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false');}
b.addEventListener('click',function(){set(!h.classList.contains('open'));});
m.addEventListener('click',function(e){if(e.target.closest('a'))set(false);});
m.addEventListener('focusout',function(e){var t=e.relatedTarget;if(t&&!m.contains(t)&&t!==b)set(false);});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&h.classList.contains('open')){set(false);b.focus();}});
document.addEventListener('click',function(e){if(!h.contains(e.target))set(false);});
addEventListener('resize',function(){if(getComputedStyle(b).display==='none')set(false);});
})();</script>"""

NAV_MENU_BTN = ('<button class="navmenu" type="button" aria-expanded="false" aria-controls="navlinks">'
                '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
                '<path d="M4 7h16M4 12h16M4 17h16"/></svg>Menu</button>')

CSS = TOKENS + NAV_CSS + """
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:150px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Lora,Georgia,serif;overflow-x:hidden}
h1,h2,h3{font-family:Poppins,system-ui,sans-serif;letter-spacing:-.01em}a{color:inherit}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.eyebrow{font:600 12px/1 Poppins,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--clay-ink)}
.hero{padding:48px 0 18px}
.hero h1{font-size:clamp(34px,6vw,58px);line-height:1.05;margin:12px 0 14px}
.hero h1 em{font-style:normal;color:var(--clay-display)}
.lede{font-size:clamp(16px,2vw,19px);color:var(--muted);max-width:720px;margin:0}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.kchip{display:inline-flex;align-items:center;gap:6px;font:500 13px Poppins,sans-serif;padding:6px 12px;min-height:40px;box-sizing:border-box;border-radius:999px;border:1px solid var(--line);background:var(--surface);cursor:pointer;color:var(--ink)}
.kchip[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.kchip b{width:9px;height:9px;border-radius:50%;background:var(--k)}
.tools{position:sticky;top:58px;z-index:15;background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(8px);padding:12px 0;border-bottom:1px solid var(--line)}
.tools .wrap{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.search{flex:1 1 260px;display:flex;align-items:center;gap:8px;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:9px 12px;color:var(--muted)}
.search:focus-within{border-color:var(--sky);box-shadow:0 0 0 3px var(--sky-soft)}
.search input::placeholder{color:var(--muted);opacity:1}
.search input{border:0;outline:0;background:transparent;color:var(--ink);font:15px Poppins,sans-serif;width:100%}
.jump{display:flex;gap:6px;overflow-x:auto;max-width:100%;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 40px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 40px),transparent)}.jump::-webkit-scrollbar{display:none}.jump.atend{-webkit-mask-image:none;mask-image:none}
.jump a{font:500 13px Poppins,sans-serif;text-decoration:none;color:var(--muted);padding:6px 10px;border-radius:10px;white-space:nowrap}
.jump a:hover{background:var(--surface);color:var(--ink)}
section.block{padding:44px 0 8px}
section.block h2{font-size:clamp(24px,3.6vw,32px);margin:6px 0 4px}
.sdesc{color:var(--muted);margin:0 0 18px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media (max-width:960px){.grid{grid-template-columns:repeat(2,1fr)}}@media (max-width:600px){.grid{grid-template-columns:1fr}}
.card{position:relative;display:flex;flex-direction:column;gap:6px;background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px 16px 14px;box-shadow:var(--shadow);transition:transform .2s,border-color .2s}
.card:hover{transform:translateY(-3px);border-color:var(--k)}
.card .top{display:flex;align-items:center;gap:10px}
.card .ic{width:36px;height:36px;border-radius:10px;background:var(--ks);color:var(--kt);display:grid;place-items:center;flex:none}
.card .ic svg{width:20px;height:20px}
.card .kind{font:600 11px Poppins,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--kt)}
.card h3{margin:2px 0 0;font-size:17px;line-height:1.3}
.card h3 a{text-decoration:none}.card h3 a::after{content:"";position:absolute;inset:0;border-radius:18px}
.card p{margin:0;color:var(--muted);font-size:14.5px;line-height:1.5}
.watch{position:relative;z-index:2;display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.watch a{font:500 12px Poppins,sans-serif;text-decoration:none;padding:4px 9px;border-radius:999px;background:var(--clay-soft);color:var(--ink)}
.watch a:hover{outline:1px solid var(--clay)}
.watch span{font:500 12px Poppins,sans-serif;color:var(--muted);padding:4px 2px}
.labq{margin-top:auto;padding:9px 11px;border-radius:12px;background:var(--olive-soft);font:500 13px/1.45 Poppins,sans-serif;color:var(--ink)}
.paths{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}@media (max-width:760px){.paths{grid-template-columns:1fr}}
.path{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px}
.path h3{margin:0 0 4px;font-size:17px}.path p{margin:0 0 10px;color:var(--muted);font-size:14.5px}
.steps{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.steps a{font:500 13px Poppins,sans-serif;text-decoration:none;padding:6px 11px;border-radius:10px;background:var(--sky-soft)}
.steps i{color:var(--mid);font-style:normal}
.how{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}@media (max-width:860px){.how{grid-template-columns:1fr}}
.how div{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:16px;font-size:15px;color:var(--muted)}
.how b{display:block;color:var(--ink);font:600 15px Poppins,sans-serif;margin-bottom:4px}
.empty{display:none;color:var(--muted);padding:30px 0;text-align:center}
.hidden{display:none!important}
footer{border-top:1px solid var(--line);margin-top:50px;padding:28px 0 60px;color:var(--muted);font-size:14px}
footer .wrap{display:flex;flex-wrap:wrap;gap:14px;justify-content:space-between}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""


def esc(s):
    return html.escape(s, quote=True)


def anim_links(src_root):
    """notebook file -> ordered unique [(slug, title)] from inject_anim.MAP and cards.js titles."""
    try:
        txt = open(os.path.join(src_root, "scripts", "inject_anim.py")).read()
        mp = eval(re.search(r"MAP=(\{.*?\n\})", txt, re.S).group(1))
        cj = open(os.path.join(src_root, "concepts", "cards.js")).read()
        titles = {k: v["title"] for k, v in json.loads(re.search(r"window\.CONCEPTS=(\{.*?\});", cj, re.S).group(1)).items()}
    except Exception:
        return {}
    out = {}
    for nb, secs in mp.items():
        seen = []
        for slugs in secs.values():
            for s in slugs:
                if s not in seen:
                    seen.append(s)
        out[nb] = [(s, titles.get(s, s)) for s in seen]
    return out


def card(title, href, kind, desc, anims=None, quote=None):
    label, k, ks, kt = KINDS[kind]
    words = " ".join([title, desc, label] + [t for _, t in (anims or [])]).lower()
    h = (f'<article class="card" data-kind="{kind}" data-q="{esc(words)}" style="--k:{k};--ks:{ks};--kt:{kt}">'
         f'<div class="top"><span class="ic">{ICONS[kind]}</span><span class="kind">{label}</span></div>'
         f'<h3><a href="{esc(href)}">{esc(title)}</a></h3><p>{esc(desc)}</p>')
    if anims:
        h += '<div class="watch"><span>▶ Watch:</span>' + "".join(
            f'<a href="concepts/c/{s}.html">{esc(t)}</a>' for s, t in anims[:4]) + "</div>"
    if quote:
        h += f'<div class="labq">{esc(quote)}</div>'
    return h + "</article>"


def render(src_root, repo):
    anims = anim_links(src_root)
    n_nb = sum(1 for _, _, _, items in SECTIONS for it in items if it[2] in ("notebook", "guide"))
    blocks = []
    for sid, title, desc, items in SECTIONS:
        cards = "".join(card(t, h, k, d, anims.get(os.path.basename(h)[:-5]) if k == "notebook" else None) for t, h, k, d in items)
        blocks.append(f'<section class="block" id="{sid}"><div class="wrap"><h2>{esc(title)}</h2><p class="sdesc">{esc(desc)}</p><div class="grid">{cards}</div></div></section>')
    labs = "".join(card(t + " lab", h, "lab", d, quote=q) for t, h, d, q in LABS)
    blocks.append(f'<section class="block" id="labs"><div class="wrap"><h2>Hands-on labs</h2><p class="sdesc">Real code you run yourself, for cents. Each step: what and why → commands → check it worked → expert notes. Reference code is <a href="{repo}/tree/main/libraries/fde-prep/labs">on GitHub</a>.</p><div class="grid">{labs}</div></div></section>')
    paths = "".join(
        f'<div class="path"><h3>{esc(t)}</h3><p>{esc(d)}</p><div class="steps">' +
        "<i>→</i>".join(f'<a href="{esc(h)}">{esc(x)}</a>' for x, h in steps) + "</div></div>" for t, d, steps in PATHS)
    how = ('<div class="how"><div><b>◎ Start here first</b>Every notebook opens with a plain-English primer that defines every term. Read it before the sections.</div>'
           '<div><b>✎ Exercises, cold</b>Each notebook ends with exercises across industries. Try them before reading the "how to think" answers.</div>'
           '<div><b>✓ Read the evidence</b>Numbers are checked against primary sources; anything unconfirmed is labelled. Re-check prices and model names before quoting them.</div></div>')
    blocks.append(f'<section class="block" id="paths"><div class="wrap"><h2>How to use it</h2><p class="sdesc">Pick the route that matches where you are.</p><div class="paths">{paths}</div>{how}</div></section>')
    legend = "".join(
        f'<button class="kchip" type="button" data-k="{k}" aria-pressed="false" style="--k:{KINDS[k][1]}"><b></b>{KINDS[k][0]}</button>'
        for k in ["notebook", "lab", "anim", "drill", "deck", "guide"])
    jump = "".join(f'<a href="#{sid}">{esc(t)}</a>' for sid, t, _, _ in SECTIONS) + '<a href="#labs">Labs</a><a href="#paths">How to use</a>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Engineering &amp; FDE Prep Library</title>
<meta name="description" content="Notebooks, labs, concept animations and flash revision for AI engineering and forward-deployed engineer prep.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Lora:wght@400;500&display=swap">
<style>{CSS}</style></head><body>
<header class="nav nav-md"><div class="wrap"><a class="brand" href="../index.html"><i>LE</i><span class="bt">Learning Engineering</span></a>
<nav aria-label="Main">{NAV_MENU_BTN}<div class="navlinks" id="navlinks"><a href="#start">Start</a><a href="#labs">Labs</a><a href="#paths">How to use</a></div>
<button id="le-theme" class="navtheme" type="button"></button><a class="cta-s" href="concepts/index.html">▶ Concepts</a></nav></div></header>
<div class="hero"><div class="wrap">
<span class="eyebrow">Library · AI engineering &amp; FDE prep</span>
<h1>Everything in one place, <em>ready when you are</em>.</h1>
<p class="lede">{n_nb} notebooks, 8 hands-on labs, 23 animations, two flash-revision decks and the one-week deck. Filter by what you want to do right now: read, build, watch or revise.</p>
<div class="legend" id="legend">{legend}</div>
</div></div>
<div class="tools"><div class="wrap">
<label class="search"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><input id="q" type="search" placeholder="Filter: e.g. KV cache, evals, LangGraph, interview" aria-label="Filter the library"></label>
<div class="jump">{jump}</div><script>(function(){{var j=document.querySelector(".jump");if(!j)return;function f(){{j.classList.toggle("atend",j.scrollLeft+j.clientWidth>=j.scrollWidth-2)}}j.addEventListener("scroll",f,{{passive:true}});addEventListener("resize",f);f()}})()</script>
</div></div>
{"".join(blocks)}
<p class="empty wrap" id="empty">Nothing matches that filter. Try a broader word, or clear the type filter.</p>
<footer><div class="wrap"><span>Curated by <a href="../index.html#about">Jayadeep Nukala</a>. Checked against primary sources, Nov 2026.</span>
<span><a href="../index.html">Home</a> · <a href="{repo}">Source on GitHub</a></span></div></footer>
<script>
(function(){{
  var q=document.getElementById('q'),chips=[].slice.call(document.querySelectorAll('.kchip')),cards=[].slice.call(document.querySelectorAll('.card')),
      secs=[].slice.call(document.querySelectorAll('section.block')),empty=document.getElementById('empty'),kinds=new Set();
  function run(){{var t=q.value.trim().toLowerCase(),any=false;
    cards.forEach(function(c){{var ok=(!t||c.dataset.q.indexOf(t)>=0)&&(!kinds.size||kinds.has(c.dataset.kind));c.classList.toggle('hidden',!ok);if(ok)any=true;}});
    secs.forEach(function(s){{var g=s.querySelector('.grid');if(!g)return;s.classList.toggle('hidden',!g.querySelector('.card:not(.hidden)'));}});
    var paths=document.getElementById('paths');if(paths)paths.classList.toggle('hidden',!!(t||kinds.size));
    empty.style.display=any?'none':'block';}}
  q.addEventListener('input',run);
  chips.forEach(function(b){{b.addEventListener('click',function(){{var k=b.dataset.k;if(kinds.has(k))kinds.delete(k);else kinds.add(k);b.setAttribute('aria-pressed',kinds.has(k));run();}});}});
  var m=location.hash.match(/^#q=(.+)$/);if(m){{q.value=decodeURIComponent(m[1]);run();}}
}})();
</script>
{NAV_JS}
</body></html>"""
