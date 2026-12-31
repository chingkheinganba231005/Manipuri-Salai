// node web/test.js [parity.json]
const assert = require("assert"), fs = require("fs"), path = require("path"), L = require("./logic.js");
global.window = {}; eval(fs.readFileSync(path.join(__dirname, "data.js"), "utf8")); const Y = window.YEK, C = L.create(Y);
const yek = (n, k = -1, mum) => ({ r: C.look(n), yek: k, mum: mum ? C.look(mum) : null });
if (process.argv[2]) { const p = JSON.parse(fs.readFileSync(process.argv[2])); let worst = 0; for (const w in p) C.embed(w).forEach((v, i) => worst = Math.max(worst, Math.abs(v - p[w][i]))); console.log("largest JS vs PyTorch embedding gap", worst.toExponential(1)); assert(worst < 1e-3); }
assert.equal(Y.names.length, 772); assert.equal(Y.names.filter(n => L.bits(n[1] | n[2]).length > 1).length, 155);
assert.equal(C.look("Konsam").kind, "exact"); assert.equal(L.bits(C.look("konsam").all).length, 5); assert.equal(C.look("Laisram").name, "Laishram");
assert.equal(C.look("Konsam Ibomcha Singh").name, "Konsam"); assert.equal(C.look("Kshetrimayum").kind, "bamon"); assert.equal(C.look("").kind, "empty");
let j = L.judge(yek("Konsam"), yek("Sapam")); assert.equal(j.level, "ask");
j = L.judge(yek("Konsam", 0), yek("Hidam")); assert.equal(j.level, "diff"); assert(j.checks.some(c => c[1] === "Shared surname"));
j = L.judge(yek("Angom", 3), yek("Kiyam", 3)); assert.equal(j.level, "same");
j = L.judge(yek("Kshetrimayum"), yek("Konsam")); assert.equal(j.level, "outside");
j = L.judge(yek("Hijam", 1, "Sapam"), yek("Haobam", 2, "Sapam")); assert(j.checks.some(c => /sources differ/.test(c[1]))); assert(j.checks.some(c => /Both mothers were born Sapam/.test(c[2])));
j = L.judge(yek("Naorem", 0), yek("Konjengbam", 6)); assert(j.checks.some(c => /pee-tinnaba/.test(c[2])));
j = L.judge(yek("Yumlembam", 1), yek("Hidam", 3)); assert(j.checks.some(c => /shairuk group/.test(c[2])));
for (let a = 0; a < 772; a += 7) for (let b = 0; b < 772; b += 11) { const A = { r: C.look(Y.names[a][0]), yek: -1 }, B = { r: C.look(Y.names[b][0]), yek: -1 }, x = L.judge(A, B), y = L.judge(B, A); assert.equal(x.level, y.level); assert.equal(!!x.shared, x.level === "same" || x.level === "ask"); }
console.log("all checks passed");
if (process.argv[3]) for (const n of process.argv[3].split(",")) { const r = C.look(n); console.log(n.padEnd(16), r.kind.padEnd(6), (r.name || "").padEnd(18), L.bits(r.all || 0).map(i => L.YEKS[i]).join("/").padEnd(34), (C.rank(L.clean(n), 3).map(x => x.name + " " + x.score.toFixed(2)).join(", "))); }
