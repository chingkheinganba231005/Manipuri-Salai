"""How much inbreeding does each written marriage rule actually prevent? Forward simulation with an exact kinship matrix."""
import numpy as np, json, pathlib, sys, multiprocessing as mp
R=pathlib.Path(__file__).resolve().parent.parent
SZ=np.array([256,105,176,96,100,42,62])/837
BAN=[(3,5),(3,4),(3,1),(1,2),(4,5)]                          # Hodson 1908, index = Mangang,Luwang,Khuman,Angom,Moirang,KhabaNganba,Chenglei
def run(a):
    rules,N,G,seed,k=a; rng=np.random.default_rng(seed); p=SZ if k==7 else np.ones(k)/k
    clan=rng.choice(k,N,p=p); mclan=rng.choice(k,N,p=p); sex=np.arange(N)%2; K=np.eye(N)*.5
    mo=-np.ones(N,int); fa=-np.ones(N,int); mline=np.full((N,5),-1); mline[:,0]=np.arange(N); uid=N
    B=np.zeros((k,k),bool)
    if "ban1908" in rules:
        for i,j in BAN: B[i,j]=B[j,i]=True
    F=[];open_=[];fc=[]
    for g in range(G):
        m=np.where(sex==0)[0]; f=np.where(sex==1)[0]
        bad=((fa[m][:,None]==fa[f][None])&(fa[m][:,None]>=0))|((mo[m][:,None]==mo[f][None])&(mo[m][:,None]>=0))   # siblings never
        if "yek" in rules: bad|=clan[m][:,None]==clan[f][None]
        if "mother" in rules: bad|=(mclan[m][:,None]==clan[f][None])|(clan[m][:,None]==mclan[f][None])
        if "mother_man" in rules: bad|=mclan[m][:,None]==clan[f][None]                             # Hodson's literal wording: only the man's mother counts
        if "ban1908" in rules: bad|=B[clan[m]][:,clan[f]]
        if "mungnaba" in rules:                                                                # shared mother-line ancestress, 5 degrees
            for i in range(1,5):
                x=mline[m][:,i]; 
                for j in range(1,5): bad|=(x[:,None]==mline[f][:,j][None])&(x[:,None]>=0)
        if g>=3: open_.append(1-bad.mean())
        free=~bad; order=rng.permutation(len(m)); av=np.ones(len(f),bool); H=[];Wf=[]
        for i in order:
            c=np.where(free[i]&av)[0]
            if len(c): j=rng.choice(c); av[j]=False; H.append(m[i]); Wf.append(f[j])
        H=np.array(H);Wf=np.array(Wf)
        if g>=3: kin=K[H,Wf]; F.append(kin.mean()); fc.append((kin>=1/16-1e-9).mean())
        c=rng.integers(0,len(H),N); d,q=H[c],Wf[c]                                            # Poisson-like family sizes
        KD=K[d]; KQ=K[q]; half=.5*(KD+KQ); K2=.5*(half[:,d]+half[:,q]); np.fill_diagonal(K2,.5*(1+K[d,q])); K=K2
        nid=np.arange(uid,uid+N); uid+=N
        mline=np.concatenate([nid[:,None],mline[q][:,:4]],1); mclan,clan=clan[q],clan[d]; fa,mo=nid*0+d,nid*0+q; sex=rng.permutation(np.arange(N)%2)
    return np.mean(F),np.mean(open_),np.mean(fc),F[-1]
if __name__=="__main__":
    N,G,reps=400,12,24
    sets=[("no rule (siblings only)",()),("yek",("yek",)),("mungnaba only",("mungnaba",)),("yek + mungnaba",("yek","mungnaba")),("yek + man's mother's clan (Hodson's wording)",("yek","mother_man")),("yek + man's mother's clan + mungnaba",("yek","mother_man","mungnaba")),("yek + either mother's clan",("yek","mother")),("yek + either mother's clan + mungnaba",("yek","mother","mungnaba")),("yek + 1908 clan-pair bans",("yek","ban1908")),("all rules",("yek","mother","mungnaba","ban1908"))]
    out=[]
    with mp.Pool(4) as P:
        for nm,r in sets:
            x=np.array(P.map(run,[(r,N,G,1000+s,7) for s in range(reps)])); mu=x.mean(0); se=x.std(0)/reps**.5; out.append(dict(rule=nm,F=mu[0],F_se=se[0],open=mu[1],first_cousin_or_closer=mu[2],fc_se=se[2])); 
            print(f"{nm:46s} mean F of couples' children {mu[0]*100:5.2f}% ±{se[0]*100:.2f}   close-kin couples(>=1st cousin) {mu[2]*100:5.2f}% ±{se[2]*100:.2f}   partners open {mu[1]*100:5.1f}%",flush=True)
        ks=[]
        for k in (2,3,5,7,10,15,30):
            x=np.array(P.map(run,[(("yek",),N,G,2000+s,k) for s in range(12)])); mu=x.mean(0); ks.append(dict(k=k,F=mu[0],open=mu[1],fc=mu[2])); print(k,"equal clans: close-kin couples",round(mu[2]*100,2),"% open",round(mu[1]*100,1),flush=True)
    json.dump(dict(N=N,G=G,reps=reps,rules=out,clans=ks),open(R/"results/rule_simulation.json","w"),indent=1)
