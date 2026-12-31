"""Is the crossing asymmetry just the order in which the book lists the clans? + internal consistency of the register."""
import csv, pathlib, itertools, numpy as np, collections
from rapidfuzz import fuzz
R=pathlib.Path(__file__).resolve().parent.parent; rng=np.random.default_rng(3)
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]; ix={s:i for i,s in enumerate(S)}
mem=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): mem[r["salai"]].add(r["sagei"])
fl=sorted({(r["from_salai"],r["to_salai"],r["sagei"]) for r in csv.DictReader(open(R/"data/register_crossings.csv")) if r["sagei"]!="ILLEGIBLE"})
def inlist(x,s): return x in mem[s] or max(fuzz.ratio(x,y) for y in mem[s])>=88
a=[inlist(x,f) for f,t,x in fl]; b=[inlist(x,t) for f,t,x in fl]
# baseline: how often would a crossing name match a RANDOM other clan's list?
base=np.mean([inlist(x,s) for f,t,x in fl for s in S if s not in(f,t)])
print(f"crossings listed in source clan's own roll {np.mean(a):.2f}; in destination's roll {np.mean(b):.2f}; in an unrelated clan's roll {base:.2f}  (n={len(fl)})")
both=[(f,t,x) for f,t,x in fl if (t,f,x) in set(fl)]; print("names recorded in both directions for a pair:",len(both)//2,sorted({x for *_,x in both}))
M=np.zeros((7,7),int)
for f,t,_ in fl: M[ix[f],ix[t]]+=1
up=np.triu(M,1).sum(); print("flow in book order",up,"against",M.sum()-up)
# Model: P(i->j | crossing between i,j)=sigmoid(order_bias*sign + r_i-r_j). Does rank add beyond order bias?
P=[(i,j,M[i,j],M[j,i]) for i in range(7) for j in range(i+1,7)]
from scipy.optimize import minimize
def nll(t,rank,order=True):
    b=t[0] if order else 0; r=np.append(t[1:7],0) if rank else np.zeros(7)
    return sum(-(u*-np.logaddexp(0,-(b+r[i]-r[j]))+v*-np.logaddexp(0,(b+r[i]-r[j]))) for i,j,u,v in P)+(0.005*np.sum(r**2))
f=lambda rank,order: minimize(nll,np.zeros(7),args=(rank,order),method="BFGS")
o,ro,ronly=f(False,True),f(True,True),f(True,False); LR=2*(o.fun-ro.fun)
b=o.x[0]; sims=[]
for _ in range(400):                                             # parametric bootstrap under "book order only"
    P0=P; P=[(i,j,(u:=rng.binomial(n+m,1/(1+np.exp(-b)))),n+m-u) for i,j,n,m in P0]
    sims.append(2*(f(False,True).fun-f(True,True).fun)); P=P0
print(f"order-only bias logit {b:.2f}; LR of adding clan ranks {LR:.1f}; bootstrap p={(1+sum(s>=LR for s in sims))/(1+len(sims)):.4f}")
print("order-adjusted rank",dict(sorted(((s,round(v,2)) for s,v in zip(S,np.append(ro.x[1:7],0)-np.append(ro.x[1:7],0).min())),key=lambda t:-t[1])),"residual order bias",round(ro.x[0],2))
# How often is a surname NOT enough to know the clan?
who=collections.defaultdict(set)
for s in S:
    for x in mem[s]: who[x].add(s)
for f_,t,x in fl: who[x]|={f_,t}
k=collections.Counter(len(v) for v in who.values()); print("distinct names",len(who),"by number of clans",dict(sorted(k.items())),"ambiguous share",round(1-k[1]/len(who),3))
