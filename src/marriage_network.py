"""Do marriages found in public documents respect yek exogamy? Aggregate surname pairs only."""
import csv,collections,json,sys,pathlib,numpy as np
R=pathlib.Path(__file__).resolve().parent.parent; rng=np.random.default_rng(17)
S=["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]; ix={s:i for i,s in enumerate(S)}
own=collections.defaultdict(set); ext=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): own[r["sagei"].lower()].add(ix[r["salai"]])
for r in csv.DictReader(open(R/"data/register_crossings.csv")): ext[r["sagei"].lower()]|={ix[r["from_salai"]],ix[r["to_salai"]]}
al={r["variant"].lower():r["register_form"].lower() for r in csv.DictReader(open(R/"data/spelling_aliases.csv"))}
NOYEK={"kshetrimayum","laimayum","hanjabam","gurumayum","adhikarimayum","brahmacharimayum","bachaspatimayum","dhyandasmayum","hazarimayum","samurailatpam","sanglakpam","gotimayum","aritam","aribam","syagurumayum","beishamayum","pechimayum","phurailatpam","sharma","guruaribam","brajamayum","khetrimayum","leihaothabam"}
ROYAL={"rajkumar","rajkumari","ningthemcha","wningthemcha"}
def look(n):
    n=n.lower(); n=al.get(n,n)
    if n in ROYAL: return "Rajkumar",frozenset({0})
    if n in NOYEK: return n.title(),"noyek"
    s=own.get(n,set())|ext.get(n,set())
    return (n.title(),frozenset(s)) if s else (n.title(),None)
P=[]
for r in csv.DictReader(open(sys.argv[1])):
    a,b=look(r["natal_raw"]),look(r["marital_raw"]); P+=[(a,b)]*int(r["n"])
tot=len(P); yy=[(a,b) for a,b in P if isinstance(a[1],frozenset) and isinstance(b[1],frozenset)]
nb=sum(a[1]=="noyek" and b[1]=="noyek" for a,b in P); mix=sum((a[1]=="noyek")!=(b[1]=="noyek") and None not in(a[1],b[1]) for a,b in P)
print(f"unique marriage links {tot}; both surnames in register {len(yy)}; both no-yek (Brahmin etc.) {nb}; mixed {mix}; unmapped {tot-len(yy)-nb-mix}")
A=[a[1] for a,_ in yy]; B=[b[1] for _,b in yy]
def stats(A,B):
    one=[(a,b) for a,b in zip(A,B) if len(a)==len(b)==1]
    return sum(a==b for a,b in one),len(one),sum(bool(a&b) for a,b in zip(A,B)),len(A)
o=stats(A,B); nul=[]
for _ in range(20000): p=rng.permutation(len(B)); nul.append(stats(A,[B[i] for i in p])[::2])
nul=np.array(nul,float)
print(f"single-yek surnames: SAME yek in {o[0]} of {o[1]} marriages; expected if spouses were random {nul[:,0].mean():.1f}; p={(1+(nul[:,0]<=o[0]).sum())/20001:.2g}")
print(f"any shared yek (incl. multi-yek surnames): {o[2]} of {o[3]}; expected {nul[:,1].mean():.1f}; p={(1+(nul[:,1]<=o[2]).sum())/20001:.2g}")
print("same surname pairs:",sum(a[0]==b[0] for a,b in yy))
M=np.zeros((7,7),int)
for a,b in zip(A,B):
    if len(a)==len(b)==1: M[next(iter(a)),next(iter(b))]+=1
print("bride's yek (rows) -> husband's yek (cols)",S); print(M)
ban=[(3,5),(3,4),(3,1),(1,2),(4,5)]; bo=sum(M[i,j]+M[j,i] for i,j in ban); 
off=[(next(iter(a)),next(iter(b))) for a,b in zip(A,B) if len(a)==len(b)==1]; hb=np.array([b for _,b in off]); ha=np.array([a for a,_ in off]); bs={(i,j) for p in ban for i,j in (p,p[::-1])}; bn=[]
for _ in range(20000): q=rng.permutation(hb); bn.append(sum((i,j) in bs for i,j in zip(ha,q)))
print(f"marriages across Hodson's 1908 banned clan pairs: {bo}; expected at random {np.mean(bn):.1f}; two-sided p={min(1,2*min(np.mean(np.array(bn)<=bo),np.mean(np.array(bn)>=bo))):.2f}")
# Surname-level pairs are deliberately NOT written out: only clan-level totals leave this script.
json.dump(dict(total=tot,mapped=len(yy),same_yek=o[0],n_single=o[1],expected_same=float(nul[:,0].mean()),p=float((1+(nul[:,0]<=o[0]).sum())/20001),shared_any=o[2],n_any=o[3],expected_any=float(nul[:,1].mean()),p_any=float((1+(nul[:,1]<=o[2]).sum())/20001),M=M.tolist(),ban_obs=int(bo),ban_exp=float(np.mean(bn)),noyek_both=nb,noyek_mixed=mix),open(R/"results/marriages.json","w"),indent=1)
