"""Which name endings go with which salai? + leak-free check of the 'names carry a clan signal' result."""
import os,warnings; os.environ["OMP_NUM_THREADS"]="1"; warnings.filterwarnings("ignore")
import csv,collections,json,pathlib,numpy as np
from rapidfuzz import process,fuzz
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score as bacc
R=pathlib.Path(__file__).resolve().parent.parent; rng=np.random.default_rng(11)
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]
who=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): who[r["sagei"].lower()].add(r["salai"])
home={k:set(v) for k,v in who.items()}
for r in csv.DictReader(open(R/"data/register_crossings.csv")): who[r["sagei"].lower()]|={r["from_salai"],r["to_salai"]}
X=np.array([k for k,v in who.items() if len(v)==1 and k!="illegible"]); y=np.array([S.index(next(iter(who[k]))) for k in X])
sim=process.cdist(X,X,scorer=fuzz.ratio)>=75; g=np.arange(len(X))
for i in range(len(X)):                                                     # single-linkage groups of look-alike names
    for j in np.where(sim[i])[0]: g[g==g[j]]=g[i]
def run(Y,seed):
    p=np.zeros(len(Y),int)
    for tr,te in StratifiedGroupKFold(5,shuffle=True,random_state=seed).split(X,Y,g):
        v=TfidfVectorizer(analyzer="char_wb",ngram_range=(2,4)); p[te]=LogisticRegression(max_iter=150,class_weight="balanced").fit(v.fit_transform(X[tr]),Y[tr]).predict(v.transform(X[te]))
    return bacc(Y,p)
obs=np.mean([run(y,s) for s in range(4)]); nul=[run(rng.permutation(y),s) for s in range(39)]
print(f"{len(X)} names in {len(set(g))} look-alike groups; grouped-CV balanced acc {obs:.3f}; shuffled mean {np.mean(nul):.3f} max {max(nul):.3f}; p={(1+sum(n>=obs for n in nul))/40:.3f}")
def cls(n):
    if n.endswith(("lakpam","rakpam","lokpam","rokpam")): return "-lakpam/-rakpam (keeper/controller of)"
    if n.endswith("mayum"): return "-mayum (his house)"
    if n.endswith("jam"): return "-jam"
    if n.endswith("cham"): return "-cham"
    if n.endswith(("them","them")): return "-them"
    if n.endswith(("khom","kom")): return "-khom"
    if n.endswith("sangbam"): return "-sangbam"
    if n.endswith("bam"): return "-bam"
    if n.endswith("pam"): return "-pam (other)"
    return "other"
names=[(n,s) for n,v in home.items() for s in sorted(v)]; C=sorted({cls(n) for n,_ in names})
T=np.zeros((len(C),7),int)
for n,s in names: T[C.index(cls(n)),S.index(s)]+=1
E=T.sum(1,keepdims=True)*T.sum(0,keepdims=True)/T.sum(); Z=(T-E)/np.sqrt(E*(1-T.sum(1,keepdims=True)/T.sum())*(1-T.sum(0,keepdims=True)/T.sum()))
lab=np.array([S.index(s) for _,s in names]); cc=np.array([C.index(cls(n)) for n,_ in names]); mx=[]
for _ in range(4000):
    t=np.zeros_like(T); np.add.at(t,(cc,rng.permutation(lab)),1); mx.append(np.abs((t-E)/np.sqrt(E*(1-T.sum(1,keepdims=True)/T.sum())*(1-T.sum(0,keepdims=True)/T.sum()))).max())
print("ending".ljust(40),*[s[:7].rjust(8) for s in S])
for i,c in enumerate(C): print(c.ljust(40),*[f"{T[i,j]/T[:,j].sum()*100:7.1f}%" for j in range(7)])
hits=sorted(((abs(Z[i,j]),C[i],S[j],Z[i,j],int(T[i,j]),float(E[i,j])) for i in range(len(C)) for j in range(7)),reverse=True)[:7]
for a,c,s,z,o,e in hits: print(f"{c} in {s}: observed {o}, expected {e:.1f}, z={z:.1f}, family-wise p={np.mean([m>=a for m in mx]):.3f}")
json.dump(dict(grouped_bacc=float(obs),null_max=float(max(nul)),top=[dict(ending=c,salai=s,obs=o,exp=e,z=float(z),p=float(np.mean([m>=a for m in mx]))) for a,c,s,z,o,e in hits]),open(R/"results/name_patterns.json","w"),indent=1)
