"""Directed network of sageis recorded as having 'entered' another yek (Sagei Salai Apoklon, 2000)."""
import csv, json, numpy as np, networkx as nx, pathlib, collections
R=pathlib.Path(__file__).resolve().parent.parent; rng=np.random.default_rng(7)
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]; ix={s:i for i,s in enumerate(S)}
size=np.zeros(7); 
for r in csv.DictReader(open(R/"data/register_members.csv")): size[ix[r["salai"]]]+=1
seen=set(); M=np.zeros((7,7),int)
for r in csv.DictReader(open(R/"data/register_crossings.csv")):
    k=(r["from_salai"],r["to_salai"],r["sagei"]); 
    if k in seen: continue                                   # one name printed twice in Khuman->Chenglei
    seen.add(k); M[ix[k[0]],ix[k[1]]]+=1
out,inn=M.sum(1),M.sum(0); N=M.sum()
print("matrix rows=from cols=to",S); print(M); print("total",N)
print(f"{'salai':12s}{'size':>5}{'out':>5}{'in':>5}{'net':>5}{'out/size':>9}{'in/size':>9}")
for i,s in enumerate(S): print(f"{s:12s}{size[i]:5.0f}{out[i]:5d}{inn[i]:5d}{out[i]-inn[i]:5d}{out[i]/size[i]:9.2f}{inn[i]/size[i]:9.2f}")
# 1) Direction: is |net flow| bigger than coin-flip direction for every crossing?
off=[(i,j) for i in range(7) for j in range(i+1,7)]
imb=lambda m: sum(abs(m[i,j]-m[j,i]) for i,j in off)
null=[]
for _ in range(20000):
    a=np.zeros((7,7),int)
    for i,j in off: t=M[i,j]+M[j,i]; x=rng.binomial(t,.5); a[i,j]=x; a[j,i]=t-x
    null.append(imb(a))
p_dir=(1+sum(n>=imb(M) for n in null))/20001
print("directional imbalance",imb(M),"null mean",np.mean(null),"p",p_dir)
# 2) SpringRank hierarchy (De Bacco et al. 2018)
A=M.astype(float); L=np.diag(A.sum(0)+A.sum(1))-(A+A.T); d=A.sum(1)-A.sum(0)
sr=np.linalg.lstsq(L,d,rcond=None)[0]; sr-=sr.min()
upset=lambda r: sum(M[i,j] for i in range(7) for j in range(7) if r[i]<r[j])/N
print("SpringRank",{S[i]:round(sr[i],2) for i in np.argsort(-sr)},"share of flow running down-rank",round(1-upset(sr),3))
# 3) gravity null: expected flow given each clan's size only
E=np.outer(size,size)*(1-np.eye(7)); E*=N/E.sum()
print("Observed/expected by size (gravity)"); print(np.round(np.divide(M,E,where=E>0,out=np.zeros((7,7))),2))
# robustness: drop every uncertain reading / drop one clan at a time
M2=np.zeros((7,7),int); seen=set()
for r in csv.DictReader(open(R/"data/register_crossings.csv")):
    k=(r["from_salai"],r["to_salai"],r["sagei"])
    if r["uncertain_reading"]=="True" or k in seen: continue
    seen.add(k); M2[ix[k[0]],ix[k[1]]]+=1
print("net flow without uncertain readings",dict(zip(S,(M2.sum(1)-M2.sum(0)).tolist())),M2.sum())
# multi-crossers
mult=collections.defaultdict(set)
for a,b,x in seen: mult[x]|={a,b}
top=sorted(mult.items(),key=lambda t:-len(t[1]))[:15]; print("widest spread:",[(k,len(v)) for k,v in top])
json.dump(dict(salai=S,size=size.tolist(),M=M.tolist(),springrank=sr.tolist(),p_direction=p_dir,imbalance=int(imb(M)),null_imbalance=float(np.mean(null)),down_rank=1-upset(sr)),open(R/"results/crossings.json","w"),indent=1)
