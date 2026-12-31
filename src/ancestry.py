"""Going back g generations, how many of the 7 salais are among your ancestors? (exogamous vs. random mating)
Clan passes father->child; every couple must differ in clan. Monte-Carlo over ancestor trees (no pedigree collapse needed for clan counting)."""
import numpy as np, json, pathlib
R=pathlib.Path(__file__).resolve().parent.parent; rng=np.random.default_rng(5)
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]
def tree(p,T,G,exo):
    cur=rng.choice(7,(T,1),p=p); seen=np.zeros((T,7),bool); np.put_along_axis(seen,cur,True,1); res=[seen.sum(1).mean()]; full=[seen.all(1).mean()]
    Q=np.tile(p,(7,1)); 
    if exo: np.fill_diagonal(Q,0); Q/=Q.sum(1,keepdims=True)
    C=Q.cumsum(1)
    for g in range(G):
        u=rng.random(cur.shape); wife=(u[...,None]>C[cur]).sum(-1).clip(0,6)     # father has child's clan; mother is from another clan
        cur=np.concatenate([cur,wife],1)
        for k in range(7): seen[:,k]|=(cur==k).any(1)
        res.append(seen.sum(1).mean()); full.append(seen.all(1).mean())
    return res,full
out={}
for nm,p in (("register sizes",np.array([256,105,176,96,100,42,62])/837),("equal clans",np.ones(7)/7)):
    for exo in (True,False):
        r,f=tree(p,8000,8,exo); out[f"{nm}|{'exogamy' if exo else 'random'}"]=dict(mean=r,all7=f)
        print(f"{nm:15s} {'yek rule' if exo else 'random  '} mean salais by generation:",[round(x,2) for x in r]); print(" "*24,"P(all seven):",[round(x,3) for x in f])
json.dump(out,open(R/"results/ancestry.json","w"),indent=1)
