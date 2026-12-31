"""Train the small neural spelling matcher that runs inside the web tool, and export it as int8 weights.
It learns that two romanised spellings are the same yumnak from synthetic misspellings of REGISTER names only;
the Wikipedia names and the real OCR variants used for testing are never seen in training.
Usage: train_matcher.py <Luwang.wikitext> <parity_out.json>"""
import os; os.environ["OMP_NUM_THREADS"]="3"
import re,sys,csv,json,random,pathlib,collections,base64,numpy as np,torch,torch.nn as nn
from rapidfuzz import fuzz
R=pathlib.Path(__file__).resolve().parent.parent; random.seed(0); torch.manual_seed(0); torch.set_num_threads(3)
own=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): own[r["sagei"].lower()].add(r["salai"])
for r in csv.DictReader(open(R/"data/register_crossings.csv")):
    if r["sagei"]!="ILLEGIBLE": own[r["sagei"].lower()]|={r["from_salai"],r["to_salai"]}
reg=sorted(own); al="abcdefghijklmnopqrstuvwxyz"; L=22; H=48; D=48
RULES=[("kh","k"),("sh","s"),("ph","f"),("th","t"),("ou","au"),("ou","ow"),("ei","ai"),("ei","ey"),("ai","ei"),("j","z"),("w","v"),("ee","i"),("i","ee"),("oi","oy"),("ng","n"),("am","um"),("u","oo"),("m","n"),("a","e"),("o","u"),("kw","ko"),("b","r"),("ch","c")]
def noise(w):
    for _ in range(random.choice((1,1,2,3))):
        if random.random()<.6:
            c=[r for r in RULES if r[0] in w]
            if c: a,b=random.choice(c); i=random.choice([m.start() for m in re.finditer(a,w)]); w=w[:i]+b+w[i+len(a):]
        else:
            i=random.randrange(len(w)); w=random.choice((w[:i]+w[i+1:],w[:i]+random.choice("aeiouhnmgrlt")+w[i+1:],w[:i]+w[i]+w[i:]))
    return w
def enc(ws):
    x=np.zeros((len(ws),L),int)
    for i,w in enumerate(ws): x[i,:min(L,len(w))]=[al.find(c)+1 for c in w[:L]]
    return torch.tensor(x)
class M(nn.Module):
    """Two one-direction GRUs written out so padding never leaks into the backward pass (keeps the JS port simple)."""
    def __init__(s): super().__init__(); s.e=nn.Embedding(27,24,padding_idx=0); s.g=nn.GRU(24,H,batch_first=True,bidirectional=True); s.o=nn.Linear(2*H,D)
    def forward(s,x):
        n=(x>0).sum(1).clamp(min=1); p=nn.utils.rnn.pack_padded_sequence(s.e(x),n,batch_first=True,enforce_sorted=False)
        h=nn.utils.rnn.pad_packed_sequence(s.g(p)[0],batch_first=True,total_length=x.shape[1])[0]
        return nn.functional.normalize(s.o(h.sum(1)),dim=1)
net=M(); opt=torch.optim.Adam(net.parameters(),4e-3); STEPS=900; sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,STEPS)
for step in range(STEPS):
    b=random.sample(reg,192); A,B=net(enc([noise(w) for w in b])),net(enc(b)); loss=nn.functional.cross_entropy(A@B.T/.07,torch.arange(192)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
# int8 quantisation, one scale per tensor
W={}; 
for k,v in net.state_dict().items():
    a=v.numpy(); sc=float(np.abs(a).max()/127); q=np.clip(np.round(a/sc),-127,127).astype(np.int8); W[k]=dict(shape=list(a.shape),scale=sc,b64=base64.b64encode(q.tobytes()).decode()); v.copy_(torch.tensor(q*np.float32(sc)))
net.eval()
with torch.no_grad(): Z=net(enc(reg)).numpy()
Zq=np.clip(np.round(Z*127),-127,127).astype(np.int8)
def emb(w):
    with torch.no_grad(): return net(enc([w])).numpy()[0]
def rank(w,mode):
    z=Zq@emb(w)/127; e=np.array([fuzz.ratio(w,r)/100 for r in reg]); return {"edit":e,"neural":z,"both":z+e}[mode]
t=open(sys.argv[1]).read(); t=t[t.index("== Yumnaks of Luwang"):]
wiki=sorted({m[1].lower() for l in t.splitlines() if (m:=re.match(r"\*\s*([A-Za-z]+)\s*((?:\[[^\]]+\]\s*)*)$",l.strip()))})
fa=[(r["variant"].lower(),r["register_form"].lower()) for r in csv.DictReader(open(R/"data/spelling_aliases.csv")) if r["register_form"].lower() in own]
ev=[(w:=random.choice(reg),noise(noise(w))) for _ in range(800)]; res={}
for m in ("edit","neural","both"):
    top=lambda w,k=1:[reg[i] for i in np.argsort(-rank(w,m))[:k]]
    res[m]=dict(wikipedia_luwang_top1=float(np.mean(["Luwang" in own[top(w)[0]] for w in wiki])),ocr_top1=float(np.mean([top(v)[0]==w for v,w in fa])),ocr_top5=float(np.mean([w in top(v,5) for v,w in fa])),
        synthetic_top1=float(np.mean([top(x)[0]==w for w,x in ev])),synthetic_top5=float(np.mean([w in top(x,5) for w,x in ev]))); print(m,{k:round(v,3) for k,v in res[m].items()})
print("params",sum(p.numel() for p in net.parameters()))
json.dump(dict(n_wikipedia=len(wiki),n_ocr=len(fa),n_synthetic=len(ev),scores=res),open(R/"results/matcher_web.json","w"),indent=1)
json.dump(dict(H=H,D=D,L=L,weights=W,names=reg,emb=base64.b64encode(Zq.tobytes()).decode()),open(R/"web/matcher.json","w"))
q=["konsum","laisram","thokchom","ngangbam","yumlembem","khaidem","moirangthem","sorokhaibam"]
json.dump({w:emb(w).tolist() for w in q},open(sys.argv[2],"w"))
