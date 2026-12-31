"""Stress-test: 'controller' (-lakpam/-rakpam) names concentrate in the royal clan."""
import csv,collections,json,pathlib,numpy as np
from scipy.stats import hypergeom
from rapidfuzz import fuzz
R=pathlib.Path(__file__).resolve().parent.parent
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]
rows=[(r["salai"],r["sagei"],r["uncertain_reading"]=="True") for r in csv.DictReader(open(R/"data/register_members.csv"))]
off=lambda n:n.lower().endswith(("lakpam","rakpam","lokpam","rokpam"))
for s in S: print(s,[n for c,n,_ in rows if c==s and off(n)])
def test(rs,tag):
    N=len(rs);K=sum(off(n) for _,n,_ in rs);m=[r for r in rs if r[0]=="Mangang"];k=sum(off(n) for _,n,_ in m); p=hypergeom.sf(k-1,N,K,len(m))
    print(f"{tag:46s} N={N} office names={K} in Mangang={k} expected={K*len(m)/N:.1f} p={p:.2g} (x7 clans x10 endings = {min(1,p*70):.2g})"); return dict(tag=tag,N=N,K=K,k=k,exp=K*len(m)/N,p=float(p))
o=[test(rows,"all printed entries"),test([r for r in rows if not r[2]],"drop uncertain readings")]
d=[]                                                                  # collapse spelling variants inside a clan
for r in rows:
    if not any(r[0]==q[0] and fuzz.ratio(r[1].lower(),q[1].lower())>=85 for q in d): d.append(r)
o.append(test(d,"collapse look-alike variants within a clan"))
o.append(test([r for r in d if not r[2] and r[0]!="Moirang"],"also excluding Moirang (its own kingdom)"))
strict=lambda n:n.lower().endswith(("llakpam","ilakpam","irakpam","klakpam","mrakpam","drakpam","grakpam"))
json.dump(o,open(R/"results/office_names.json","w"),indent=1)
