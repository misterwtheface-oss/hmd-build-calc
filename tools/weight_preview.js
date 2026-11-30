/*
  weight_preview.js — compare Draft weighting modes (app.js WEIGHT) on simulated drafts before choosing one.
  Each run: a random first Dude, then Dude offers and relic offers alternate (3 options each, from the real pool:
  universal + each Family with a member + each drafted Dude's relics, relics not yet taken); every variant always
  takes its highest-scored option. Same seeds for every variant. Reports what the finished builds look like, plus
  one mid-run snapshot of how each variant ranks every option.
  Usage: node tools/weight_preview.js [runs=200] [> report.md]   (ends with per-build top offers for each variant)
*/
const core = require("./sim_core");
const { A, dudes, pool, simulate, measure, avg, DUDE_OFFERS, RELIC_OFFERS } = core;

const RUNS = +process.argv[2] || 200;
// live = app.js WEIGHT as shipped; the others change one option each (user 2026-11-25: keep A / B handy, see them
// on other builds). A = dedupe2, B = growOn "build", exp = the grow curve's power
const LIVE = { mode: "grow", seen: 25, rare: 2, role: 40, stage: [0, 3, 3, 40, 100], exp: 1.5, dedupe2: true, growOn: "build" };
const VARIANTS = [
  { name: "Live: staged role fill 0/3/3/40/100 (user 2026-11-26)", ...LIVE },
  { name: "Staged 0/6/6/30/60", ...LIVE, stage: [0, 6, 6, 30, 60] },
  { name: "Before: flat role fill w 40 x urgency", ...LIVE, stage: null },
  { name: "No role fill", ...LIVE, stage: [0, 0, 0, 0, 0] },
  { name: "Staged softer 0/3/3/20/40", ...LIVE, stage: [0, 3, 3, 20, 40] },
  { name: "Soft early, very hard late 0/3/3/80/200", ...LIVE, stage: [0, 3, 3, 80, 200] },
  { name: "Staged harder 0/10/10/40/100", ...LIVE, stage: [0, 10, 10, 40, 100] },
];
const setV = (v) => { Object.assign(A.WEIGHT, { mode: v.mode, seen: v.seen, rare: v.rare ?? 1, exp: v.exp ?? 1.5, dedupe2: !!v.dedupe2, growOn: v.growOn || "pairs" }); A.ROLE.w = v.role ?? 40; A.ROLE.stage = v.stage === undefined ? LIVE.stage : v.stage; };
const f1 = (x) => x.toFixed(1), pct = (x) => Math.round(100 * x) + "%";

const lines = [`# Draft weighting preview (${RUNS} simulated drafts per variant, ${DUDE_OFFERS} Dude + ${RELIC_OFFERS} relic offers, always taking the top score)`, ""];
lines.push("| Variant | Act 1 all 4 roles covered (a secondary counts) | Act 1 all 4 by primary | Act 1 roles filled | Synergy after 5 picks | Dude types | Families | Synergy in build | Synergy per pick | Top 3 channels' share | Relics with no partner |", "|---|---|---|---|---|---|---|---|---|---|---|");
const results = {};
for (const v of VARIANTS) {
  const ms = [];
  core.FLIP = {};
  for (let s = 1; s <= RUNS; s++) { setV(v); ms.push(measure(simulate(s))); };
  v.flip = [2, 3, 4, 5].map((n) => (core.FLIP[n] ? pct(core.FLIP[n][0] / core.FLIP[n][1]) : "-")).join(" / ");
  results[v.name] = ms;
  lines.push(`| ${v.name} | ${pct(avg(ms.map((m) => m.cover)))} | ${pct(avg(ms.map((m) => m.allRoles)))} | ${f1(avg(ms.map((m) => m.roles)))} | ${f1(avg(ms.map((m) => m.early)))} | ${f1(avg(ms.map((m) => m.types)))} | ${f1(avg(ms.map((m) => m.fams)))} | ${f1(avg(ms.map((m) => m.mass)))} | ${f1(avg(ms.map((m) => m.perPick)))} | ${pct(avg(ms.map((m) => m.top3)))} | ${pct(avg(ms.map((m) => m.dead)))} |`);
}
lines.push("", "Dude picks where role fill overruled synergy (2nd / 3rd / 4th / 5th Dude):", "");
for (const v of VARIANTS) lines.push(`- ${v.name}: ${v.flip}`);
// what each variant's builds focus on (most common top channel)
lines.push("", "Most common lead channel of a finished build:", "");
for (const v of VARIANTS) {
  const c = {};
  for (const m of results[v.name]) if (m.topCh[0]) c[m.topCh[0]] = (c[m.topCh[0]] || 0) + 1;
  lines.push(`- ${v.name}: ` + Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, n]) => `${k} ${pct(n / RUNS)}`).join(", "));
}
// scenarios: the user's build (2026-11-25: Viking, Psionic, General + Valkyrie Amulet, Ancient Sword, Padded Helmet) and
// four simulated mid-run builds (live weighting, runs 1-4, after 8 offers); each variant's top Dude and relic offers
const name = (k) => A.itemOf(k).name;
const rid = (n) => "relic:" + A.H.relics.find((r) => r.name === n).id;
const SCEN = [["Your build", ["dude:viking", "dude:psionic", "dude:general", rid("Valkyrie Amulet"), rid("Ancient Sword"), rid("Padded Helmet")]],
  ...[1, 2, 3, 4].map((s) => ["Simulated run " + s, (setV(VARIANTS[0]), simulate(s, 8))])];
for (const [title, b] of SCEN) {
  lines.push("", `## ${title}: ${b.map(name).join(", ")}`, "");
  const types = new Set(b.filter((k) => k.startsWith("dude:")));
  for (const [kind, opts] of [["Dude", dudes.filter((k) => !types.has(k) && !A.itemOf(k).sum)], ["Relic", pool(b)]]) {
    lines.push(`| ${kind} offers | top 6 |`, "|---|---|");
    for (const v of VARIANTS) {
      setV(v);
      const ranked = opts.map((k) => [k, A.overlap(A.itemOf(k), b).score]).sort((x, y) => y[1] - x[1]).slice(0, 6);
      lines.push(`| ${v.name} | ` + ranked.map(([k, sc]) => `${name(k)} ${f1(sc)}`).join(" · ") + " |");
    }
    lines.push("");
  }
}
console.log(lines.join("\n"));
