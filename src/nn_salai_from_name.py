"""Can a neural net tell your salai from the sound of your yumnak? 5-fold CV against honest baselines, plus a label-shuffle control."""
import os, warnings; os.environ["OMP_NUM_THREADS"]="1"; warnings.filterwarnings("ignore")
import csv, collections, numpy as np, torch, torch.nn as nn, json, pathlib, sys, multiprocessing as mp
from sklearn.model_selection import StratifiedKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score as bacc
R=pathlib.Path(__file__).resolve().parent.parent
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]
who=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): who[r["sagei"].lower()].add(r["salai"])
for r in csv.DictReader(open(R/"data/register_crossings.csv")): who[r["sagei"].lower()]|={r["from_salai"],r["to_salai"]}
# names that carry a clan's own name (e.g. Moirangthem) are kept but reported separately
X=np.array([k for k,v in who.items() if len(v)==1 and k!="illegible"]); y=np.array([S.index(next(iter(who[k]))) for k in X])
ch={c:i+1 for i,c in enumerate(sorted(set("".join(X))))}; L=22
enc=np.zeros((len(X),L),int)
for i,x in enumerate(X): t=[ch[c] for c in x if c in ch][:L]; enc[i,:len(t)]=t
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.e=nn.Embedding(len(ch)+1,24,padding_idx=0); s.c=nn.ModuleList(nn.Conv1d(24,48,k,padding=k//2) for k in (2,3,4,5)); s.o=nn.Sequential(nn.Dropout(.5),nn.Linear(192,7))
    def forward(s,x): h=s.e(x).transpose(1,2); return s.o(torch.cat([torch.relu(c(h)).amax(2) for c in s.c],1))
def cv(a):
    seed,shuffle=a; torch.set_num_threads(1); torch.manual_seed(seed); rng=np.random.default_rng(seed); Y=rng.permutation(y) if shuffle else y
    pn=np.zeros(len(Y),int); pl=np.zeros(len(Y),int); w=torch.tensor(len(Y)/(7*np.bincount(Y,minlength=7)),dtype=torch.float32)
    for tr,te in StratifiedKFold(5,shuffle=True,random_state=seed).split(X,Y):
        n=Net(); o=torch.optim.AdamW(n.parameters(),4e-3,weight_decay=1e-2); A=torch.tensor(enc[tr]); B=torch.tensor(Y[tr]); n.train()
        for ep in range(18):
            for b in torch.randperm(len(A)).split(64): o.zero_grad(); nn.functional.cross_entropy(n(A[b]),B[b],weight=w).backward(); o.step()
        n.eval(); pn[te]=n(torch.tensor(enc[te])).argmax(1).numpy()
        v=TfidfVectorizer(analyzer="char_wb",ngram_range=(2,4)); pl[te]=LogisticRegression(max_iter=150,class_weight="balanced").fit(v.fit_transform(X[tr]),Y[tr]).predict(v.transform(X[te]))
    own=np.array([any(t in x for t in ("moirang","angom","khuman","luwang")) for x in X])
    return shuffle,bacc(Y,pn),bacc(Y,pl),(pn==Y).mean(),(pn[own]==Y[own]).mean(),bacc(Y[~own],pn[~own])
if __name__=="__main__":
    with mp.get_context("spawn").Pool(3) as P: res=list(P.imap_unordered(cv,[(s,False) for s in range(4)]+[(s,True) for s in range(8)]))
    r=np.array([x[1:] for x in res if not x[0]]); n=np.array([x[1:] for x in res if x[0]])
    print(len(X),"single-clan names; chance balanced accuracy 0.143; majority raw accuracy",round(np.bincount(y).max()/len(y),3))
    print("char-CNN balanced acc %.3f ±%.3f | logistic n-gram %.3f ±%.3f | raw acc CNN %.3f"%(r[:,0].mean(),r[:,0].std(),r[:,1].mean(),r[:,1].std(),r[:,2].mean()))
    print("shuffled-label control CNN %.3f (max %.3f), LR %.3f (max %.3f)"%(n[:,0].mean(),n[:,0].max(),n[:,1].mean(),n[:,1].max()))
    print("names containing a clan's name: acc %.3f ; all other names balanced acc %.3f"%(r[:,3].mean(),r[:,4].mean()))
    json.dump(dict(n=len(X),cnn_bacc=r[:,0].mean(),lr_bacc=r[:,1].mean(),shuffle_cnn=n[:,0].mean(),shuffle_cnn_max=n[:,0].max(),chance=1/7,cnn_raw=r[:,2].mean(),majority=float(np.bincount(y).max()/len(y)),without_clan_words=r[:,4].mean()),open(R/"results/nn_salai.json","w"),indent=1)
