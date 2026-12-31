"""Exact tests: do lineage crossings agree with (a) the oral 3-origin tradition, (b) the marriage bans Hodson recorded in 1908?"""
import json, itertools, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parent.parent
d=json.load(open(R/"results/crossings.json")); S=d["salai"]; M=np.array(d["M"],float); size=np.array(d["size"]); n=7
pairs=list(itertools.combinations(range(n),2)); W=M+M.T
def aff_from(E): return {p:np.log((W[p]+.5)/(E[p]+E[p[::-1]]+.5)) for p in pairs}
E1=np.outer(size,size)*(1-np.eye(n)); E1*=M.sum()/E1.sum()                              # null A: clan size only
E2=np.outer(M.sum(1),M.sum(0))*(1-np.eye(n)).astype(float)                               # null B: each clan's own in/out totals (IPF)
for _ in range(500):
    E2*=(M.sum(1)/E2.sum(1))[:,None]; E2*=(M.sum(0)/E2.sum(0))[None]
out={}
for nm,E in (("size-only null",E1),("in/out-degree null",E2)):
    A=aff_from(E); print("==",nm); print("  strongest affinities:",[(S[a],S[b],round(np.exp(v),2)) for (a,b),v in sorted(A.items(),key=lambda t:-t[1])[:6]])
    within=lambda P: np.mean([A[p] for g in P for p in itertools.combinations(sorted(g),2)])
    ix={s:i for i,s in enumerate(S)}
    trad=[{ix["Mangang"],ix["Angom"],ix["Moirang"]},{ix["Luwang"],ix["KhabaNganba"],ix["Chenglei"]},{ix["Khuman"]}]
    allp={frozenset((frozenset(a),frozenset(b),frozenset(set(range(n))-set(a)-set(b)))) for a in itertools.combinations(range(n),3) for b in itertools.combinations(sorted(set(range(n))-set(a)),3)}
    sc=sorted(((within(P),P) for P in allp),key=lambda t:-t[0]); t=within(trad); rank=1+sum(s>t+1e-12 for s,_ in sc)
    print(f"  tradition 3+3+1: within-group affinity x{np.exp(t):.2f}, rank {rank} of {len(sc)} possible groupings, exact p={rank/len(sc):.3f}")
    print("  best grouping:",[[S[i] for i in g] for g in sorted(sc[0][1],key=len)])
    ban=[tuple(sorted((ix[a],ix[b]))) for a,b in [("Angom","KhabaNganba"),("Angom","Moirang"),("Angom","Luwang"),("Luwang","Khuman"),("Moirang","KhabaNganba")]]
    v=np.array([A[p] for p in pairs]); bi=[pairs.index(b) for b in ban]; obs=v[bi].mean()
    ge=tot=0
    for c in itertools.combinations(range(21),5): tot+=1; ge+= v[list(c)].mean()>=obs-1e-12
    print(f"  Hodson-1908 banned pairs: affinity x{np.exp(obs):.2f} vs allowed x{np.exp(np.delete(v,bi).mean()):.2f}, exact p={ge/tot:.3f}")
    out[nm]=dict(tradition_affinity=float(np.exp(t)),rank=int(rank),n_partitions=len(sc),p_tradition=float(rank/len(sc)),ban_affinity=float(np.exp(obs)),p_ban=float(ge/tot), best=[[S[i] for i in g] for g in sorted(sc[0][1],key=len)])
json.dump(out,open(R/"results/tradition_tests.json","w"),indent=1)
