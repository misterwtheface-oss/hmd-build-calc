/*
  sim_core.js — the Draft simulation shared by tools/weight_preview.js and tools/health.js: loads data.js + app.js in a
  vm, then simulate(seed) drafts one run (a random first Dude, then Dude offers and relic offers alternate, 3 options
  each from the real pool, always taking the top score) and measure(build) scores the finished build.
*/
const fs = require("fs"), vm = require("vm"), path = require("path");
const APP = process.env.HMD_APP || path.join(__dirname, "..");   // HMD_APP: measure another checkout (an earlier commit)
const store = {};
const el = () => ({ innerHTML: "", dataset: {}, classList: { add() {}, remove() {}, contains() { return true; } }, setAttribute() {}, style: {}, closest() { return null; } });
const ctx = { window: {}, console, localStorage: { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; } }, location: { hash: "" },
  history: { replaceState() {}, back() {} }, scrollY: 0, scrollTo() {}, addEventListener() {}, encodeURIComponent, decodeURIComponent,
  document: { querySelector: () => el(), addEventListener() {}, body: { style: {} } } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(APP, "data.js"), "utf8"), ctx);
const app = fs.readFileSync(path.join(APP, "app.js"), "utf8").replace('"use strict";', "");
vm.runInContext(app + "\n;globalThis.__app = { H, WEIGHT, ROLE, roleNeed, overlap, itemOf, keyOf, PAIR, GATE, CH, unitOf, relicsOfDude, relicsOfFamilyPool, relicsOfSource, buildFams, DUDE, OWN, draft, SEAT, seatOk, rosterOrder, overlapAt };", ctx);
const A = ctx.__app;


const DUDE_OFFERS = 10, RELIC_OFFERS = 14;
const rng = (seed) => () => ((seed = (seed + 0x6d2b79f5) | 0), (((seed ^ (seed >>> 15)) * (1 | seed)) >>> 0) / 4294967296);
const dudes = A.H.dudes.filter((d) => d.name && !d.sum).map((d) => "dude:" + d.t);   // summons are never offered
const pick = (r, arr, n) => { const a = arr.slice(), out = []; while (out.length < n && a.length) out.push(a.splice(Math.floor(r() * a.length), 1)[0]); return out; };
function pool(build) {
  const team = [...new Set(build.filter((k) => k.startsWith("dude:")))].map(A.itemOf);
  const rs = [...A.relicsOfSource("universal"), ...A.buildFams(team).flatMap(A.relicsOfFamilyPool), ...team.flatMap((d) => A.relicsOfDude(d.t))];
  return rs.map((r) => "relic:" + r.id).filter((k) => !build.includes(k));
}
// FLIP[n]: Dude picks where role fill changed the choice (vs synergy alone), by Dude number n (2nd .. 5th);
// a caller resets it with core.FLIP = {}
const choose = (build, opts) => {
  const sc = opts.map((k) => { const o = A.overlap(A.itemOf(k), build); return [k, o.score, o.score - o.role, o.order]; });
  const best = sc.slice().sort((a, b) => b[1] - a[1])[0], top = best[0];
  if (top.startsWith("dude:")) A.draft.order = best[3];   // a new Dude Type sits where he scored (roster order)
  if (opts[0].startsWith("dude:")) {
    const n = new Set(build.filter((k) => k.startsWith("dude:"))).size + 1, f = (core.FLIP[n] ||= [0, 0]);
    f[1]++; if (top !== sc.slice().sort((a, b) => b[2] - a[2])[0][0]) f[0]++;
  }
  return top;
};

// one draft from a seed with the weights as set (app.js WEIGHT / ROLE unless the caller changed them)
function simulate(seed, stopAt) {
  const r = rng(seed);
  const build = [pick(r, dudes, 1)[0]];
  A.draft.order = [];
  for (let i = 0; i < DUDE_OFFERS + RELIC_OFFERS; i++) {
    if (stopAt !== undefined && i === stopAt) return build;
    const opts = i % 2 === 0 && i / 2 < DUDE_OFFERS ? pick(r, dudes, 3) : pick(r, pool(build), 3);
    if (opts.length) build.push(choose(build, opts));
  }
  return build;
}
// the finished build: synergy pairs among what it actually holds (Dude abilities, picked relics), each once,
// times the copies on each side (a second Mummy Dude fires his ability again)
function measure(build, shallow) {
  const have = new Set(build);
  const n = {};
  for (const k of build) n[k] = (n[k] || 0) + 1;
  const team = [...new Set(build.filter((k) => k.startsWith("dude:")))].map(A.itemOf);
  const chMass = {};
  let mass = 0;
  const live = new Set();
  A.SEAT.order = A.rosterOrder(build);   // seat-bound pairs hold on the roster the draft built (A.draft.order)
  for (const e of have)
    for (const l of A.PAIR[e] || []) {
      if (l.give || !have.has(l.o) || A.unitOf(A.itemOf(e)) === A.unitOf(A.itemOf(l.o)) || !A.seatOk(l, e, l.o)) continue;
      // a gated facet counts only if the build holds something that opens each of its gates
      if (![[e, l.g], [l.o, l.og]].every(([x, gs]) => (gs || []).every((g) => (A.GATE[x]?.[g] || []).some((s) => s !== x && have.has(s))))) continue;
      const w = (A.CH[l.ch]?.r || 0) * n[e] * n[l.o];
      mass += w; chMass[l.ch] = (chMass[l.ch] || 0) + w;
      live.add(e); live.add(l.o);
    }
  // a Dude-pool relic that upgrades its own Dude's ability is partnered with that Dude (user 2026-11-30: health
  // measure only, the Draft's weighting does not use it)
  for (const k of have) if (KIT[k] && have.has(KIT[k])) live.add(k);
  const relics = [...have].filter((k) => k.startsWith("relic:"));
  const top = Object.entries(chMass).sort((a, b) => b[1] - a[1]);
  // Act 1 team: the first ROLE.act1 Dude types drafted; roles = how many of the four it fills (a secondary = half)
  const act1 = [...new Set(build.filter((k) => k.startsWith("dude:")).map((k) => k.slice(5)))].slice(0, A.ROLE.act1);
  // early: synergy among the first five picks (3 Dudes, 2 relics), the focus the build has formed by then
  const m3 = shallow ? 0 : measure(build.slice(0, 5), true).mass;
  return { roles: A.ROLE.roles.length - A.roleNeed(act1), allRoles: A.roleNeed(act1) === 0 ? 1 : 0, cover: A.roleNeed(act1, 0.5) === 0 ? 1 : 0, early: m3, types: team.length, fams: A.buildFams(team).length, relics: relics.length, mass,
    perPick: mass / build.length, top3: mass ? top.slice(0, 3).reduce((a, c) => a + c[1], 0) / mass : 0,
    dead: relics.length ? relics.filter((k) => !live.has(k)).length / relics.length : 0, topCh: top.slice(0, 3).map((c) => c[0]) };
}
// Dude-pool relics that upgrade their own Dude's ability (an Abilities output on that ability) -> "dude:<type>"
const KIT = {};
for (const r of A.H.relics) {
  const ab = r.pool === "dude" && A.H.dudes.find((d) => d.t === r.dude)?.ab;
  if (ab && (A.H.ix.fx["relic:" + r.id] || []).some((x) => x[0] === 0 && x[1] === "Abilities & Summons" &&
      (x[3] === ab || String(x[4]).startsWith("ability:")))) KIT["relic:" + r.id] = "dude:" + r.dude;
}
const avg = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
const core = module.exports = { A, KIT, FLIP: {}, DUDE_OFFERS, RELIC_OFFERS, dudes, pool, pick, simulate, measure, avg };
