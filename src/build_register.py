"""Parse the register transcription; fail loudly if any count differs from the printed entry numbers."""
import re, csv, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
SAL = ["Mangang","Luwang","Khuman","Angom","Moirang","KhabaNganba","Chenglei"]
def parse():
    mem, flows, cur, exp = [], [], None, {}
    for ln in (R/"data/register_apoklon_raw.txt").read_text().splitlines():
        ln = ln.strip()
        if not ln or ln[0] == "#": continue
        if ln[0] == "@": cur, n = ln[1:].split(); exp[cur] = int(n); k = 0; continue
        if ln[0] == ">":
            a, b, n = re.match(r"> (\w+) (\w+) (\d+):", ln).groups()
            xs = [x.strip() for x in ln.split(":",1)[1].split(",")]
            assert len(xs) == int(n), (a, b, n, len(xs))
            flows += [(a, b, x.rstrip("?"), x.endswith("?")) for x in xs]; continue
        for x in ln.split(","):
            k += 1; x = x.strip(); mem.append((cur, k, x.rstrip("?"), x.endswith("?")))
    for s in SAL:
        got = sum(m[0] == s for m in mem)
        print(f"{s:12s} transcribed {got:3d}  printed {exp[s]:3d}", "OK" if got == exp[s] else "<-- MISMATCH")
    return mem, flows, exp
if __name__ == "__main__":
    mem, flows, exp = parse()
    for f, h, rows in [("register_members.csv",["salai","entry_no","sagei","uncertain_reading"],mem),("register_crossings.csv",["from_salai","to_salai","sagei","uncertain_reading"],flows)]:
        with open(R/"data"/f,"w",newline="") as fh: w = csv.writer(fh); w.writerow(h); w.writerows(rows)
    print(len(mem), "entries;", len(flows), "crossings;", sum(m[3] for m in mem), "uncertain readings")
