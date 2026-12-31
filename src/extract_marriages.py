"""Mine surname->surname marriage links from public documents.
A married Meitei woman's formal name is "<natal yumnak> Ningol <marital yumnak> Ongbi <given name>".
PRIVACY: given names are held in memory only, to de-duplicate reprints, and never written. Output = counts per surname pair."""
import re, sys, csv, pathlib, collections, unicodedata
SUR = r"([A-Z][A-Za-z]{2,}(?:[mn]|mayum|mcha|kumari|kumar))"
NIN = r"(?:\(?\s*[Nn][il1]ng[oa][li1]\s*\)?|\(\s*[NM]\s*\))"
ONG = r"(?:\(?\s*[Oo0]ng?b[ie]e?\s*\)?|\(\s*[O0oQ]\s*\))"
PAIR = re.compile(SUR + r"[\s,.:;|_-]*" + NIN + r"[\s,.:;|_-]*" + SUR + r"[\s,.:;|_-]*" + ONG + r"[\s,.:;|_-]*([A-Z][a-z]+)?")
def norm(t):
    t = unicodedata.normalize("NFKD", t).replace("ı","i")
    return re.sub(r"-\s*\n\s*", "", t)                      # undo hyphenated line breaks
def pairs(text):
    for m in PAIR.finditer(norm(text)): yield m.group(1), m.group(2), (m.group(3) or "")
if __name__ == "__main__":
    from difflib import SequenceMatcher as SM
    alias={r["variant"].lower():r["register_form"].lower() for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent/"data/spelling_aliases.csv"))}
    can=lambda x: alias.get(x.lower(),x.lower()); sim=lambda a,b: SM(None,a,b).ratio()
    d = pathlib.Path(sys.argv[1]); seen=[]; C=collections.Counter(); docs=0; raw=0
    for p in sorted(d.glob("*.txt")):
        y = re.search(r"(19|20)\d\d", p.name); hit=False
        for a,b,g in pairs(p.read_text(errors="ignore")):
            raw+=1; k=(can(a),can(b),g.lower())
            # same couple re-printed / re-scanned: surnames match closely and given name matches loosely (or is unreadable)
            if any(sim(k[0],q[0])>=.85 and sim(k[1],q[1])>=.85 and (not k[2] or not q[2] or sim(k[2],q[2])>=.65) for q in seen): continue
            seen.append(k); hit=True; C[(a,b)]+=1
        docs+=hit
    print("docs with links",docs,"raw",raw,"dedup",sum(C.values()),"distinct raw pairs",len(C))
    with open(sys.argv[2],"w",newline="") as f:
        w=csv.writer(f); w.writerow(["natal_raw","marital_raw","n"]); w.writerows([a,b,n] for (a,b),n in C.most_common())
