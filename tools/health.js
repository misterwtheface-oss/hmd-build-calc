/*
  health.js — taxonomy / link health controls (user 2026-11-30: track the spread as part of every taxonomy update and
  validate it after each change). Measures the shipped build (data.js + app.js as live) and compares it with the
  accepted baseline (tools/health_baseline.json):
    Draft (200 simulated drafts, same seeds, app.js WEIGHT / ROLE as shipped; tools/sim_core.js): what leads builds,
      synergy in build, synergy per pick, top-3 channels' share, relics left with no partner in the build, Act 1 roles
    Data: relics / Dude abilities / trinkets / food with no link partner at all, trinkets and food on no Dude's top 4
      (held picks), interaction leaves with no producer, no consumer, or both sides but no link
  A number outside its tolerance or any list change is flagged (except a leaf list that only shrinks: auto-pass);
  the run then exits 1 until the change is accepted.
  Usage: node tools/health.js                 check: writes tools/health_report.md, exit 1 on flags
         node tools/health.js --accept "why"  take this state as the baseline, add a row to tools/health_history.md
*/
const fs = require("fs"), path = require("path");
const core = require("./sim_core");
const { A, simulate, measure, avg } = core;
const H = A.H;
const DIR = __dirname, BASE = path.join(DIR, "health_baseline.json"), HIST = path.join(DIR, "health_history.md");
const RUNS = 200;
const AUTO_PASS_SHRINK = new Set(["leavesNoConsumer", "leavesNoProducer", "leavesUnlinked"]);
// tolerances: rel = share of the baseline value, pts = percentage points
const TOL = { synergy: { rel: 0.03 }, perPick: { rel: 0.03 }, top3: { pts: 2 }, deadInBuild: { pts: 2 }, act1Cover: { pts: 3 },
  leadShare: { pts: 5 } };
const pct = (x) => Math.round(100 * x);
const norm = (c) => (c === "Temp Health" ? "Temporary Health" : c);   // build_data CH_SHORT

function draftMetrics() {
  const ms = [];
  for (let s = 1; s <= RUNS; s++) ms.push(measure(simulate(s)));
  const lead = {};
  for (const m of ms) if (m.topCh[0]) lead[m.topCh[0]] = (lead[m.topCh[0]] || 0) + 1;
  return {
    runs: RUNS, synergy: +avg(ms.map((m) => m.mass)).toFixed(1), perPick: +avg(ms.map((m) => m.perPick)).toFixed(2),
    top3: pct(avg(ms.map((m) => m.top3))), deadInBuild: pct(avg(ms.map((m) => m.dead))),
    act1Cover: pct(avg(ms.map((m) => m.cover))),
    lead: Object.fromEntries(Object.entries(lead).sort((a, b) => b[1] - a[1]).map(([c, n]) => [c, pct(n / RUNS)])),
  };
}

function dataMetrics() {
  const name = (k) => A.itemOf(k)?.name || k;
  const noPartner = (keys) => keys.filter((k) => !(A.PAIR[k] || []).length).map(name).sort();
  const picks = { tr: new Set(), fd: new Set() };
  for (const d of H.dudes) for (const kind of ["tr", "fd"]) for (const id of d.picks?.[kind] || []) picks[kind].add(id);
  // leaves: which are produced / consumed (ix tree) and which carry a link (pairs, direct or two-step)
  const { names, p, p2 = [] } = H.pairs;
  const linked = new Set([...p.map((x) => norm(names[x[2]])), ...p2.map((x) => norm(names[x[2]]))]);
  const prod = new Set(), cons = new Set();
  for (const [cat, fams] of H.ix.tree)
    for (const [fam, ps, cs] of fams) {
      for (const l of ps) prod.add(`${cat} > ${fam} > ${norm(l)}`);
      for (const l of cs) cons.add(`${cat} > ${fam} > ${norm(l)}`);
    }
  const leaf = (k) => k.split(" > ")[2];
  return {
    relicsNoPartner: noPartner(H.relics.map((r) => "relic:" + r.id).filter((k) => !core.KIT[k])),   // kit: own Dude
    dudesNoPartner: noPartner(H.dudes.filter((d) => d.name && !d.sum).map((d) => "dude:" + d.t)),
    trinketsNoPartner: noPartner(H.trinkets.map((t) => "trinket:" + t.id)),
    foodNoPartner: noPartner(H.food.map((f) => "food:" + f.id)),
    trinketsNoTop4: H.trinkets.filter((t) => !picks.tr.has(t.id)).map((t) => t.name).sort(),
    foodNoTop4: H.food.filter((f) => !picks.fd.has(f.id)).map((f) => f.name).sort(),
    leavesNoConsumer: [...prod].filter((k) => !cons.has(k)).sort(),
    leavesNoProducer: [...cons].filter((k) => !prod.has(k)).sort(),
    leavesUnlinked: [...prod].filter((k) => cons.has(k) && !linked.has(leaf(k))).sort(),
  };
}

const LABEL = { synergy: "Synergy in build", perPick: "Synergy per pick", top3: "Top 3 channels' share (%)",
  deadInBuild: "Relics with no partner in the build (%)", act1Cover: "Act 1 all 4 roles covered (%)",
  relicsNoPartner: "Relics with no link partner", dudesNoPartner: "Dudes (ability) with no link partner",
  trinketsNoPartner: "Trinkets with no link partner", foodNoPartner: "Food with no link partner",
  trinketsNoTop4: "Trinkets on no Dude's top 4", foodNoTop4: "Food on no Dude's top 4",
  leavesNoConsumer: "Leaves with no consumer", leavesNoProducer: "Leaves with no producer",
  leavesUnlinked: "Leaves with both sides but no link" };

function compare(cur, base) {
  const flags = [], rows = [];
  for (const k of ["synergy", "perPick", "top3", "deadInBuild", "act1Cover"]) {
    const a = base?.draft[k], b = cur.draft[k], t = TOL[k];
    const off = a !== undefined && (t.rel ? Math.abs(b - a) > t.rel * Math.abs(a) : Math.abs(b - a) > t.pts);
    rows.push(`| ${LABEL[k]} | ${a ?? "-"} | ${b} | ${off ? "**moved**" : ""} |`);
    if (off) flags.push(`${LABEL[k]}: ${a} -> ${b}`);
  }
  const lb = base?.draft.lead || {}, lc = cur.draft.lead;
  const top = (l) => Object.keys(l)[0];
  if (base && top(lb) !== top(lc)) flags.push(`Lead channel: ${top(lb)} -> ${top(lc)}`);
  for (const c of new Set([...Object.keys(lb), ...Object.keys(lc)])) {
    const a = lb[c] || 0, b = lc[c] || 0;
    if (base && Math.abs(b - a) > TOL.leadShare.pts) flags.push(`Builds led by ${c}: ${a}% -> ${b}%`);
  }
  const lists = [];
  for (const [k, v] of Object.entries(cur.data)) {
    const was = new Set(base?.data[k] || []), now = new Set(v);
    const added = v.filter((x) => !was.has(x)), gone = [...was].filter((x) => !now.has(x));
    rows.push(`| ${LABEL[k]} | ${base ? was.size : "-"} | ${now.size} | ${base && (added.length || gone.length) ? "**changed**" : ""} |`);
    if (base && (added.length || gone.length)) {
      // fewer solitary leaves (only removals) is an improvement: auto-pass, still listed (user 2026-11-30)
      if (!(AUTO_PASS_SHRINK.has(k) && !added.length)) flags.push(`${LABEL[k]}: ${was.size} -> ${now.size}`);
      lists.push(`- ${LABEL[k]}: ` + [added.length ? "new: " + added.join(", ") : "", gone.length ? "no longer: " + gone.join(", ") : ""].filter(Boolean).join("; "));
    }
  }
  return { flags, rows, lists };
}

const leadText = (l) => Object.entries(l).slice(0, 5).map(([c, n]) => `${c} ${n}%`).join(", ");

function main() {
  const acc = process.argv.indexOf("--accept");
  const reason = acc > 0 ? process.argv[acc + 1] : null;
  if (acc > 0 && !reason) { console.error('--accept needs a reason: node tools/health.js --accept "why"'); process.exit(2); }
  const cur = { date: new Date().toISOString().slice(0, 10), draft: draftMetrics(), data: dataMetrics() };
  const base = fs.existsSync(BASE) ? JSON.parse(fs.readFileSync(BASE, "utf8")) : null;
  const { flags, rows, lists } = compare(cur, base);
  const L = ["# Taxonomy / link health (tools/health.js)", "",
    `Measured ${cur.date}; baseline ${base ? base.date + " (" + base.reason + ")" : "none"}. Draft: ${RUNS} simulated drafts, live weights.`, "",
    "| Control | Baseline | Now | |", "|---|---|---|---|", ...rows, "",
    `Lead channel of a finished build: now ${leadText(cur.draft.lead)}` + (base ? `; baseline ${leadText(base.draft.lead)}` : ""), ""];
  if (lists.length) L.push("## List changes", "", ...lists, "");
  L.push(flags.length ? "## Flags (accept with a reason once reviewed)\n\n" + flags.map((f) => "- " + f).join("\n") : "No flags: within tolerance of the baseline.", "");
  L.push("## Current lists", "");
  for (const [k, v] of Object.entries(cur.data)) L.push(`- ${LABEL[k]} (${v.length}): ${v.join(", ") || "none"}`);
  fs.writeFileSync(path.join(DIR, "health_report.md"), L.join("\n") + "\n");
  if (reason) {
    fs.writeFileSync(BASE, JSON.stringify({ ...cur, reason }, null, 1) + "\n");
    if (!fs.existsSync(HIST)) fs.writeFileSync(HIST, "# Health history (accepted baselines, tools/health.js)\n\n| Date | Why | Lead (top 3) | Synergy | Per pick | Top 3 % | No partner in build % | Relics no partner | Trinkets no top 4 | Food no top 4 | Leaves no consumer / producer / unlinked |\n|---|---|---|---|---|---|---|---|---|---|---|\n");
    const d = cur.data, r = cur.draft;
    fs.appendFileSync(HIST, `| ${cur.date} | ${reason} | ${Object.entries(r.lead).slice(0, 3).map(([c, n]) => `${c} ${n}%`).join(", ")} | ${r.synergy} | ${r.perPick} | ${r.top3} | ${r.deadInBuild} | ${d.relicsNoPartner.length} | ${d.trinketsNoTop4.length} | ${d.foodNoTop4.length} | ${d.leavesNoConsumer.length} / ${d.leavesNoProducer.length} / ${d.leavesUnlinked.length} |\n`);
    console.log(`health: baseline accepted (${flags.length} change(s)): ${reason}`);
    return;
  }
  console.log(flags.length ? `health: ${flags.length} flag(s) vs baseline ${base?.date}; review tools/health_report.md, then --accept "why"\n  ` + flags.join("\n  ")
    : base ? "health: within tolerance of the baseline" : "health: no baseline yet; run with --accept \"why\"");
  process.exit(flags.length || !base ? 1 : 0);
}
main();
