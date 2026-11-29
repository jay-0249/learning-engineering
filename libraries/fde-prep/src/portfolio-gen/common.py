# Helpers to render project cards in the house style.
A = "https://claude.ai/artifact/"
NB = {
 "Agents": "NfVPu38VeXnrRnYJ9uU2vC", "Evals": "R5oQ9x1PAxbLHmjwAE25wb",
 "Observability": "KRTG5SroE9Dvr3WdXFvGft", "Reliability": "RD1snww8LCawQDGBLJFMXp",
 "Security": "7928hMpD6fK26e1yCgXkZV", "Claude Code &amp; tools": "XbdD18ch9pfH81wfxxaab2",
 "LangGraph": "TBViyjqt8iqA6L3nWZHKAh", "Memory &amp; RAG concepts": "YDWFWk4p5fETAWGhN7SLSs",
 "Memory &amp; RAG flows": "KYbeA8rKTRqwbC4DeBckP9", "Data engineering": "KuhPibXEmVRaP9kF1Ntzz1",
 "Statistics": "FtR5bJKLDAbH9sLybUFd2j", "Inference": "L8SSZTjkTCQk5YixZYy5FH",
 "FDE": "RcXdq24q8gcq5zFfy1aSsB", "Soft skills": "1LpY4bgJTm6xokF93w5PXx",
 "AI product &amp; UX": "6Wg3FpjBKNwsFGsufY2mh3", "Coding rounds": "N48bfodwWEZC4GoY9d8mza",
 "Orchestration": "DfoaTbn2N6Q2D8pSCSt7ex", "Field guide": "QaY6CKnoxykHY9JGaVEk1Z",
 "Case curriculum": "TLpd6KHarrccYBLx3ht9Nr", "ML→AI": "8LB1ab31D6LRUv2U56NswZ",
 "Fine-tuning": "NumLYKQ2ytnF1Uc4EXALZh",
}
LAB = {
 "Evals lab": "DuGF4qieiQPpVdJMkwncBC", "Observability lab": "7g28Fka2asPHs4bnX6GSTF",
 "AI security lab": "BtCf5d7cGMHNuSuRkRLoGk", "LangGraph agent lab": "E4uZMGATrL5bE1UdcZTugh",
 "Claude Code lab": "UgaHaP6WrL1Bv2mUMP9CAJ", "RAG lab": "Sb1x2Mt7GYieNmQrScs1WV",
}
ANIM = {
 "agent-loop": "The agent loop", "pass-k": "pass@k vs pass^k", "llm-judge": "LLM-as-judge &amp; agreement",
 "prompt-injection": "Prompt injection", "prompt-caching": "Prompt caching", "rag": "Retrieval-augmented generation",
 "embeddings": "Embeddings", "llm-inference": "LLM inference", "sampling": "Sampling", "kv-cache": "The KV cache",
}

def L(url, text):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, text)

def nb(name, why=""):
    s = L(A + NB[name], name + " notebook")
    return s + (" " + why if why else "")

def lab(name, why=""):
    s = L(A + LAB[name], name)
    return s + (" " + why if why else "")

def anim(slug, why=""):
    s = L(A + "WpJKhPEjP1Z9jKAvDf6bJt#c=" + slug, "Concepts in Motion: " + ANIM[slug])
    return s + (" " + why if why else "")

def ul(items):
    return "<ul>" + "".join("<li>%s</li>" % i for i in items) + "</ul>"

def ol(items):
    return "<ol>" + "".join("<li>%s</li>" % i for i in items) + "</ol>"

def card(c):
    o = []
    o.append('<section class="pg" id="%s">' % c["id"])
    o.append('  <h2><span class="num">%s</span> %s</h2>' % (c["id"].upper(), c["title"]))
    o.append('  <p class="sub"><span class="mono">%s</span> · <span class="mono">Level %s</span> · <span class="mono">%s</span><br>Target roles: %s</p>' % (c["area"], c["level"], c["time"], c["roles"]))
    o.append('  <p>%s</p>' % c["plain"])
    o.append('  <div class="grid g2">')
    o.append('    <div class="box y"><h3>The real problem</h3>%s</div>' % c["problem"])
    o.append('    <div class="box"><h3>Why an agent, honestly</h3>%s</div>' % c["why"])
    o.append('  </div>')
    o.append('  <h3 class="lh">Data and environment</h3>')
    rows = "".join("<tr><td><b>%s</b></td><td>%s</td></tr>" % (k, v) for k, v in c["env"])
    o.append('  <div class="tbl" style="min-width:0;max-width:100%%"><table><thead><tr><th>What</th><th>Detail</th></tr></thead><tbody>%s</tbody></table></div>' % rows)
    if c.get("envnote"):
        o.append('  <p class="muted">%s</p>' % c["envnote"])
    o.append('  <h3 class="lh">Build ladder</h3>')
    lis = "".join("<li><b>%s</b> %s<br><b>Done when:</b> %s</li>" % r for r in c["ladder"])
    o.append('  <ol class="ladder">%s</ol>' % lis)
    o.append('  <div class="grid g2">')
    o.append('    <div class="box"><h3>Proof artefacts</h3>%s</div>' % ul(c["proof"]))
    st = ["<b>%s</b><br><span class=\"muted\">Coach’s nudge:</span> %s" % s for s in c["stuck"]]
    o.append('    <div class="box p"><h3>Where people get stuck</h3>%s</div>' % ul(st))
    o.append('  </div>')
    o.append('  <div class="box b"><h3>Resume bullets (fill the [slots] with your real numbers)</h3>%s</div>' % ul(c["bullets"]))
    o.append('  <h3 class="lh">Interview pack</h3>')
    o.append('  <div class="box y"><h3>60-second pitch</h3><p>%s</p></div>' % c["pitch"])
    o.append('  <div class="qa" style="margin-top:12px">')
    for q in c["qas"]:
        body = "<p><b>How to think:</b></p>" + ol(q[1]) + "<p><b>Strong answer:</b> %s</p>" % q[2]
        if len(q) > 3:
            body += "<p><b>Common trap:</b> %s</p>" % q[3]
        o.append('    <details><summary>%s</summary>%s</details>' % (q[0], body))
    d = c["design"]
    o.append('    <details><summary>System-design extension: %s</summary><p><b>How to think:</b></p>%s<p><b>Shape of a good answer:</b> %s</p></details>' % (d[0], ol(d[1]), d[2]))
    o.append('  </div>')
    o.append('  <div class="grid g2" style="margin-top:18px">')
    s = c["signal"]
    o.append('    <div class="box"><h3>Signal map</h3>%s</div>' % ul(["<b>Startup:</b> " + s[0], "<b>Big tech:</b> " + s[1], "<b>AI-lab FDE:</b> " + s[2]]))
    o.append('    <div class="box"><h3>Learn the skills in the library</h3>%s</div>' % ul(c["library"]))
    o.append('  </div>')
    o.append('  <details class="xp"><summary>Go deeper — for the rigour<span class="lvl">Expert</span></summary><div class="xpb">%s</div></details>' % ul(c["deeper"]))
    o.append('</section>')
    return "\n".join(o)
