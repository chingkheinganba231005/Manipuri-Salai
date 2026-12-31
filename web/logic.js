// Lookup + rule logic for Yek Check. No DOM here, so it can be tested with node (see web/test.js).
(function (root) {
  const YEKS = ["Mangang", "Luwang", "Khuman", "Angom", "Moirang", "Khaba-Nganba", "Chenglei"];
  const MAYEK = ["ꯃꯉꯥꯡ", "ꯂꯨꯋꯥꯡ", "ꯈꯨꯃꯟ", "ꯑꯉꯣꯝ", "ꯃꯣꯏꯔꯥꯡ", "ꯈꯥ ꯉꯥꯟꯄ", "ꯁꯂꯥꯡ ꯂꯩꯁꯥꯡꯊꯦꯝ"];
  // Yumnaks of the Meitei Bamon (Manipuri Brahmins), who stand outside the seven yeks.
  const BAMON = "adhikarimayum anoubam aribam bachaspatimayum brahmacharimayum choudhurymayum gotimayum gurumayum hanjabam hajarimayum hazarimayum hidangmayum kakchingtabam guruaribam kongbrailatpam kshetrimayum khetrimayum laimayum leihaothabam loubuktongbam phurailatpam samurailatpam shamurailatpam sanglakpam shijagurumayum sijagurumayum takhelchangbam".split(" ");
  const ROYAL = ["rajkumar", "rajkumari", "ningthemcha"];
  const bits = m => YEKS.map((_, i) => i).filter(i => m >> i & 1);
  const clean = s => (s || "").toLowerCase().replace(/[^a-z]/g, "");

  function b64(s) {
    const t = root.atob ? root.atob(s) : Buffer.from(s, "base64").toString("binary"), a = new Int8Array(t.length);
    for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i);
    return a;
  }
  // A 26,616-parameter bidirectional GRU, run in plain JavaScript.
  function makeMatcher(m) {
    const T = {}; for (const k in m.weights) { const w = m.weights[k], q = b64(w.b64), f = new Float32Array(q.length); for (let i = 0; i < q.length; i++) f[i] = q[i] * w.scale; T[k] = f; }
    const { H, D, L } = m, E = 24, Z = b64(m.emb), sg = x => 1 / (1 + Math.exp(-x));
    function gru(xs, suf) {
      const wi = T["g.weight_ih_l0" + suf], wh = T["g.weight_hh_l0" + suf], bi = T["g.bias_ih_l0" + suf], bh = T["g.bias_hh_l0" + suf];
      let h = new Float32Array(H); const sum = new Float32Array(H);
      const lin = (W, b, off, v, n) => { let s = b[off]; for (let j = 0; j < n; j++) s += W[off * n + j] * v[j]; return s; };
      for (const x of xs) {
        const r = new Float32Array(H), z = new Float32Array(H), g = new Float32Array(H);
        for (let i = 0; i < H; i++) {
          r[i] = sg(lin(wi, bi, i, x, E) + lin(wh, bh, i, h, H));
          z[i] = sg(lin(wi, bi, H + i, x, E) + lin(wh, bh, H + i, h, H));
        }
        for (let i = 0; i < H; i++) {
          const n = Math.tanh(lin(wi, bi, 2 * H + i, x, E) + r[i] * lin(wh, bh, 2 * H + i, h, H));
          g[i] = (1 - z[i]) * n + z[i] * h[i];
        }
        h = g; for (let i = 0; i < H; i++) sum[i] += h[i];
      }
      return sum;
    }
    function embed(w) {
      const xs = [...w.slice(0, L)].map(c => { const k = c.charCodeAt(0) - 96; return T["e.weight"].subarray(k * E, k * E + E); });
      const s = [...gru(xs, ""), ...gru(xs.slice().reverse(), "_reverse")], o = new Float32Array(D); let n = 0;
      for (let i = 0; i < D; i++) { let v = T["o.bias"][i]; for (let j = 0; j < 2 * H; j++) v += T["o.weight"][i * 2 * H + j] * s[j]; o[i] = v; n += v * v; }
      n = Math.sqrt(n) || 1; return o.map(v => v / n);
    }
    const sim = (e, i) => { let s = 0; for (let j = 0; j < D; j++) s += e[j] * Z[i * D + j]; return s / 127; };
    return { embed, sim };
  }
  function ratio(a, b) { // 2*LCS/(len a + len b)
    let p = new Uint8Array(b.length + 1);
    for (let i = 0; i < a.length; i++) { const c = new Uint8Array(b.length + 1); for (let j = 0; j < b.length; j++) c[j + 1] = a[i] === b[j] ? p[j] + 1 : Math.max(p[j + 1], c[j]); p = c; }
    return 2 * p[b.length] / (a.length + b.length || 1);
  }
  function create(Y) {
    const low = Y.names.map(n => clean(n[0])), at = new Map(low.map((n, i) => [n, i])), M = makeMatcher(Y.matcher);
    const rec = i => ({ name: Y.names[i][0], own: Y.names[i][1], cross: Y.names[i][2], all: Y.names[i][1] | Y.names[i][2], unsure: !!Y.names[i][3] });
    function rank(q, k = 5) {
      const e = M.embed(q);
      return low.map((n, i) => ({ i, s: M.sim(e, i) + ratio(q, n) })).sort((a, b) => b.s - a.s).slice(0, k).map(r => ({ ...rec(r.i), score: r.s }));
    }
    // kind: exact | alias | close (best guess, shown as a guess) | bamon | royal | none
    function look(raw) {
      const first = clean((raw || "").trim().split(/\s+/)[0]); let q = clean(raw);
      if (q.length < 3) return { kind: "empty", near: [] };
      for (const t of [q, first]) {
        if (at.has(t)) return { kind: "exact", ...rec(at.get(t)), near: [] };
        if (Y.alias[t]) return { kind: "alias", typed: raw.trim(), ...rec(at.get(clean(Y.alias[t]))), near: rank(t).slice(0, 4) };
        if (BAMON.includes(t)) return { kind: "bamon", name: raw.trim(), all: 0, near: [] };
        if (ROYAL.includes(t)) return { kind: "royal", name: raw.trim(), own: 1, cross: 0, all: 1, near: [] };
      }
      if (/\s/.test((raw || "").trim()) && first.length > 4) q = first;
      const near = rank(q);
      if (near[0].score >= SURE) return { kind: "close", typed: raw.trim(), ...near[0], near: near.slice(1, 5) };
      return { kind: "none", name: raw.trim(), all: 0, near: near.slice(0, 4) };
    }
    // other register names spelled almost the same but listed under yeks this name is not
    const twins = r => r.all ? low.map((n, i) => ({ i, s: ratio(clean(r.name), n) })).filter(t => t.s >= .9 && t.s < 1 && (rec(t.i).all & ~r.all)).sort((a, b) => b.s - a.s).slice(0, 3).map(t => rec(t.i)) : [];
    return { look, twins, embed: M.embed, rank };
  }
  const SURE = 1.72;

  const HODSON = "Hodson 1908", LAW = "Meetei Law and Usage", REG = "Sagei Salai Apoklon 2000", J = "JNEIC 2019";
  const pair = (a, b) => (1 << a) | (1 << b);
  const PAIRS = {
    [pair(1, 2)]: ["Luwang and Khuman", "Hodson (1908) recorded that these two do not intermarry, and a 2019 study still says so. The 2000 register seems to list the pair as allowed.", [HODSON, J, REG]],
    [pair(3, 4)]: ["Angom and Moirang", "Hodson (1908) recorded a ban, and Meetei Law and Usage links Moirang Anouba with Angom by an old pact. The 2000 register seems to list the pair as allowed.", [HODSON, LAW, REG]],
    [pair(3, 5)]: ["Angom and Khaba-Nganba", "Hodson (1908) recorded that these two did not intermarry. Newer sources read for this project do not repeat it.", [HODSON]],
    [pair(1, 3)]: ["Angom and Luwang", "Hodson (1908) recorded that these two did not intermarry. Newer sources read for this project do not repeat it.", [HODSON]],
    [pair(4, 5)]: ["Moirang and Khaba-Nganba", "Hodson (1908) recorded a ban, and Meetei Law and Usage puts Khaba-Nganba and an old Moirang line in one pact group.", [HODSON, LAW]],
    [pair(5, 6)]: ["Khaba-Nganba and Chenglei", "Meetei Law and Usage puts Khaba-Nganba and Sarang Leishangthem in one pact group (shairuk).", [LAW]],
    [pair(4, 6)]: ["Moirang and Chenglei", "Meetei Law and Usage says the old Moirang and old Chenglei lines share a shairuk and do not intermarry.", [LAW]]
  };
  const GROUPS = [["mungyamcham", "lairenjam", "kanghujam"], ["achom", "yumlembam", "hidam", "langmaithem"]];
  // Meanings as explained by Yumnam Aboy Singh, "Compounding in Meetei Surnames" (Language in India, 2013)
  const MEANING = { keithellakpam: "controlled the market (keithel)", khundrakpam: "controlled a village (khun)", khwairakpam: "controlled the king’s people", khuraijam: "guarded a place", thongbam: "worked as a cook", khaidem: "skilled at cutting and levelling", kangjam: "made chariots (kang)", kanghujam: "made hockey sticks (kangjei)", kolom: "knew how to graft plants", koijam: "made ponds", kongkham: "settled quarrels", khongbantabam: "lived on the bank of a ditch", khundongbam: "lived on the high side of the village", kangabam: "lived where geese gathered (kanga)", keisam: "lived where a tiger disappeared (kei)", laishram: "lived by a deity’s shrine (lai)", ngangbam: "spoke for the king", laipubam: "carried the deity’s image (lai)", aheibam: "moulded utensils", lairenjam: "caught pythons (lairen)" };
  const list = m => { const n = bits(m).map(i => YEKS[i]); return n.length < 2 ? n.join("") : n.slice(0, -1).join(", ") + " and " + n[n.length - 1]; };

  /* a, b: {r: look() result, yek: -1 or the yek index the family is sure of, mum: look() result for the mother's birth yumnak} */
  function judge(a, b) {
    const set = p => p.yek >= 0 ? 1 << p.yek : (p.r.all || 0), A = set(a), B = set(b), n1 = m => bits(m).length === 1, nm = p => p.r.name || "this family";
    const out = { A, B, shared: A & B, checks: [], ask: [] }, out7 = p => p.r.kind === "bamon" && p.yek < 0;
    if (out7(a) || out7(b)) { out.level = "outside"; out.title = "Outside the seven yeks"; out.text = `${nm(out7(a) ? a : b)} is usually a Meitei Bamon yumnak. Bamon families stand outside the seven yeks, so the yek rule cannot be read from the surname. Their own family rules apply.`; }
    else if (!A || !B) { out.level = "unknown"; out.title = "Not enough to go on"; out.text = `${!A ? nm(a) : nm(b)} was not found in the register. Check the spelling, or pick the yek if the family knows it.`; }
    else if (A === B && n1(A)) { out.level = "same"; out.title = `Same yek: ${list(A)}`; out.text = "Under yek-thoknaba, people of one yek do not marry each other. Meetei Law and Usage notes that some authorities allow it after seven generations, between different sageis."; }
    else if (A & B) { out.level = "ask"; out.title = "The surnames can’t settle this"; out.text = `Both could be ${bits(A & B).map(i => YEKS[i]).join(" or ")}. Ask each family which yek it belongs to, then pick it in the form.`; }
    else { out.level = "diff"; out.title = "No shared yek found"; out.text = `The yek rule does not stop this pair. The mother’s side still needs checking.`; }

    // shared-surname (shairuk) reading: the surname itself is also listed under the other person's yek
    const RA = a.r.all || 0, RB = b.r.all || 0;
    if (out.level === "diff" && ((RA & B) || (RB & A))) {
      const w = (RA & B) ? [a, B] : [b, A];
      out.checks.push(["ask", "Shared surname", `${nm(w[0])} is also listed under ${list((w[0].r.all) & w[1])}. Meetei Law and Usage gives a stricter reading: a surname found in several yeks does not marry into any of them.`, [LAW]]);
    } else if (out.level === "ask") out.checks.push(["ask", "Shared surname", `Meetei Law and Usage gives a stricter reading for surnames found in several yeks: they do not marry into any of those yeks, whichever branch the family is.`, [LAW]]);
    const ga = clean(a.r.name), gb = clean(b.r.name);
    for (const g of GROUPS) if (ga !== gb && g.includes(ga) && g.includes(gb)) out.checks.push(["ask", "Pact between surnames", `${nm(a)} and ${nm(b)} are named in one shairuk group, whose descendants do not marry each other.`, [LAW]]);
    if ((ga === "naorem" && B & 64) || (gb === "naorem" && A & 64)) out.checks.push(["ask", "Shared maternal ancestor", "Naorem and Chenglei are named as pee-tinnaba, so they do not marry each other.", [LAW]]);
    if (n1(A) && n1(B) && PAIRS[A | B] && A !== B) { const p = PAIRS[A | B]; out.checks.push(["note", `${p[0]}: sources differ`, p[1], p[2]]); }

    // mother's side
    const ma = a.mum && a.mum.all ? a.mum : null, mb = b.mum && b.mum.all ? b.mum : null;
    if (ma && mb && ma.name === mb.name) out.checks.push(["ask", "Mungnaba (mother’s side)", `Both mothers were born ${ma.name}. If they are sisters, or share a grandmother, the couple is mungnaba and does not marry.`, [LAW]]);
    else out.checks.push(["todo", "Mungnaba (mother’s side)", ma && mb ? "The mothers have different birth yumnaks, but they can still share a mother or grandmother. Ask both families." : "Do the two share a grandmother or great-grandmother through their mothers? Surnames can’t show this. Ask both families.", [LAW]]);
    for (const [m, who, S] of [[ma, a, B], [mb, b, A]]) if (m && (m.all & S)) out.checks.push(["note", `${nm(who)}: mother’s yek`, `Mother was born ${m.name} (${list(m.all)}), which ${n1(m.all) && n1(S) ? "is" : "may be"} the partner’s yek. Hodson (1908) recorded that a man does not marry into his mother’s yek. Many families no longer keep this.`, [HODSON]]);

    for (const p of [a, b]) if (p.yek < 0 && bits(p.r.all || 0).length > 1) out.ask.push(`Which yek is our ${nm(p)} family? The register lists ${nm(p)} under ${list(p.r.all)}.`);
    for (const p of [a, b]) if (p.yek < 0 && p.r.kind === "none") out.ask.push(`Which yek is the ${nm(p)} family?`);
    out.ask.push("Do the two families share a grandmother or great-grandmother on the mothers’ side (mungnaba)?");
    out.ask.push("Did a grandmother on either side have children from two marriages (pendinnaba)?");
    out.ask.push(`Is there an old pact between the two sageis (shairuk-tinnaba or pee-tinnaba)?`);
    return out;
  }
  const api = { MEANING, YEKS, MAYEK, bits, clean, ratio, create, judge, list };
  if (typeof module !== "undefined") module.exports = api; else root.YekLogic = api;
})(typeof window !== "undefined" ? window : globalThis);
