import re,sys
INTRO='<p class="sub">Vendors run benchmarks they can win. These verdicts use third-party evidence (academic papers, independent benchmarks, practitioner write-ups, community reports where labelled), checked 25 Nov 2026. <b>Supported</b> · <b>Mixed</b> (true only under conditions) · <b>Disputed</b> (independent evidence contradicts) · <b>Unverified</b> (no independent evidence found).</p>'
def section(rows,pattern):
    tr=''.join(f'<tr><td>{c}</td><td{" class=\"red\"" if v.startswith("Disputed") else ""}>{v}</td><td>{e}</td><td>{t}</td></tr>\n' for c,v,e,t in rows)
    return f'''<!-- independent check -->
<section class="pg" id="indep">
  <h2><span class="num">✓</span> Independent check: how the vendor claims hold up</h2>
  {INTRO}
  <div class="tbl"><table>
    <thead><tr><th>Vendor or self-reported claim</th><th>Verdict</th><th>Independent evidence</th><th>Practical takeaway</th></tr></thead>
    <tbody>
{tr}    </tbody>
  </table></div>
  <p class="sticky">{pattern}</p>
</section>
'''
def apply(fn,rows,pattern,fixes=()):
    s=open(fn).read()
    for a,b in fixes:
        assert a in s,(fn,a[:60]); s=s.replace(a,b)
    sec=section(rows,pattern)
    if 'id="indep"' in s: s=re.sub(r'<!-- independent check -->.*?</section>\n','',s,flags=re.S)
    i=s.rfind('<section class="pg" id="readnext"')
    if i<0 or fn.endswith('-body.html') and 'id="readnext"' not in s: i=s.rfind('<footer')
    s=s[:i]+sec+"\n"+s[i:]
    if '<a href="#indep">' not in s:
        s=s.replace('</nav>','  <a href="#indep">✓ Independent check</a>\n</nav>',1)
    open(fn,'w').write(s); print(fn,'ok')
