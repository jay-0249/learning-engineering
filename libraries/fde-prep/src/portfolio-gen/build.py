import sys
from common import card
from cards_a import CARDS_A
from cards_b import CARDS_B
from cards_c import CARDS_C, also
T = {"p1":("L3","5–7 weeks","heavy setup"),"p2":("L3","4–6 weeks",""),"p3":("L2","3–4 weeks","very light setup"),
"p4":("L2","3–4 weeks","SQLite, no Docker"),"p5":("L3 (live-remediation stretch reaches L4)","5–8 weeks",""),
"p6":("L3","4–6 weeks",""),"p7":("L2","3–4 weeks","pip install, laptop-friendly"),"p8":("L2","3–5 weeks","laptop, SQLite"),
"p9":("L2","3–5 weeks",""),"p10":("L2","3–4 weeks","budget for simulator API costs"),"p11":("L3","5–7 weeks",""),
"p12":("L2","3–5 weeks",""),"p13":("L3–L4","4–6 weeks","")}
out=[]
for c in CARDS_A+CARDS_B+CARDS_C:
    lv,t,n=T[c["id"]]
    c["level"]=lv
    c["time"]="~%s to Credible at 10–15 h/week%s" % (t, " (%s)"%n if n else "")
    out.append(card(c))
out.append(also())
h="\n\n".join(out)+"\n"
assert "%%" not in h
open(sys.argv[1],"w").write(h)
