"""Check our transcription against Wikipedia's Luwang list (romanised by other people; it may itself draw on the same book,
so this tests our reading of the scan, not the book). Usage: crosscheck_wikipedia.py <Luwang.wikitext>"""
import re,sys,csv,json,pathlib,collections,numpy as np
from rapidfuzz import process,fuzz
R=pathlib.Path(__file__).resolve().parent.parent
own=collections.defaultdict(set)
for r in csv.DictReader(open(R/"data/register_members.csv")): own[r["sagei"].lower()].add(r["salai"])
reg=sorted(own); t=open(sys.argv[1]).read(); t=t[t.index("== Yumnaks of Luwang"):]
wiki=sorted({m[1].lower() for l in t.splitlines() if (m:=re.match(r"\*\s*([A-Za-z]+)\s*((?:\[[^\]]+\]\s*)*)$",l.strip()))})
lu=[k for k,v in own.items() if "Luwang" in v]; base=len(lu)/len(reg)
strict=np.array([process.extractOne(w,lu,scorer=fuzz.ratio)[1] for w in wiki]); land=np.mean(["Luwang" in own[process.extractOne(w,reg,scorer=fuzz.ratio)[0]] for w in wiki])
print(f"{len(wiki)} Wikipedia Luwang names: {np.mean(strict>=85):.0%} have a >=85% spelling match in our Luwang roll; {land:.0%} land there when matched against the whole register (chance {base:.1%})")
print("no close match:",[w for w,s in zip(wiki,strict) if s<85])
json.dump(dict(n=len(wiki),chance=base,strict=float(np.mean(strict>=85)),best_match_in_luwang=float(land)),open(R/"results/crosscheck.json","w"),indent=1)
