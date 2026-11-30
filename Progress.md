# Progress

## State
- 2026-11-14 to 2026-11-18: first build through the Draft's trinkets, food and landscape layout; detail in
  [Progress_2026-11-14_to_18.md](Progress_2026-11-14_to_18.md).

- 2026-11-19 to 2026-11-23: magnitude n, channels (DPS, Crit, Damage Dealt), Enemies tab, Draft offer box / Team
  view, Dude base stats, pool-odds weighting, first Dude audits; detail in
  [Progress_2026-11-19_to_23.md](Progress_2026-11-19_to_23.md).

- 2026-11-24: Dude page reorder + base stat bars, Top trinkets / food and Recommended on (held picks from a
  function over code tags), Distance Traveled channel, Back keeps your place, Draft weighting grow / rare 2; detail in
  [Progress_2026-11-24.md](Progress_2026-11-24.md).

- 2026-11-25: Draft role fill (Effect role per Dude), Pocket Dice, offer draws decoded, reroll advice on the typical
  result, Necrodude check, A and B on, in-game glossary tooltips, held picks weigh sizes; detail in
  [Progress_2026-11-25.md](Progress_2026-11-25.md).

- 2026-11-26: Draft role fill staged by pick, Draft roles = our Functions, Top trinkets cap / lower bound, debuffs
  split by what they do; detail in [Progress_2026-11-26.md](Progress_2026-11-26.md).

- 2026-11-28: Draft pool dilution reworked (user: dilution sank most Dude offers below zero, and sometimes no offer
  was proposed). Fix: the top offer is highlighted whatever its sign; a negative score draws an empty bar, not a full one.
  New Family net (app.js WEIGHT.famNet, famK 1.5, user pick): a new Dude's own relics are no minus; each new Family
  scores what its relics add to the build's pool value minus 1.5 x what the rest of the pool loses to them, so a Family
  must fit somewhat better than the build's average pool relic to break even. Promoter relics were already outside the
  pool. 200 simulated runs in game order (tools/dilute_probe.js): Dude offers below zero 6-29% -> 0-4%; 60% of new
  Families score zero or more; the top pick changes vs the old dilution on 9-29% of Dude offers. Strictness 1 / 2 / 3
  kept as options (80% / 43% / 22% of new Families at zero or more).
- 2026-11-28 (2): Fatal Damage and Knock Out decoded (extract docs/fatal_damage.md). User rulings: two On Fatal
  Damage effects never link, and two On Knock Out effects never link; only a cause links to them. 127 save -> Fatal
  Damage links dropped. New link: Flaming Skull -> Bone Axe and Calcium Pills (its burn's last tick is always Fatal
  Damage). Knock Out links come only from Explosive Innards and Warp Deck. Six more Fatal Damage saves tagged from
  code (Bat Wings, Stopwatch, Bite Stick, Schrodinger's Box, White Hat, Jaw Implant); held picks updated.
- 2026-11-29: HP levels mapped from code for the 30 HP-percent effects (user: later link effects that need an HP level
  to the heals that allow it; no links for now, comes up in audits). Lines found: Explorer <=30%, Chef / Deadline <=50%,
  Organ Donor List donor >=30%, Therapy 70% / 20%, Mutant 95%, Ghost / Possessed Urn at full HP; the rest scale with HP,
  need "hurt" only, or just pick the most-injured Dude. Extract docs/hp_levels.md, tools/hp_levels.py. No app change.
- 2026-11-29 (2): Agent revisit on the code tags. User: prior rulings are not relitigated; Dash links use the Dash
  target from code. GET DOWN! and Earpiece act only on a Dash onto an ally, so enemy-bound Dashes (ADHD, Tractor Beam,
  Dissection Kit, Blitz) and Deflated Ball (the hook skips the ball by object) no longer feed them; Cool Shades / Cuffed Briefcase take every Agent Dash
  (extract tools/dash_target.py sides, data/dash_target_manual.json ally_only). 10 links dropped; ADHD on Agent 60.2 ->
  17.5 (the 11-25 value); no held pick moved. Piano Wire's "any past Asset" finding corrected: Asset held now.
- 2026-11-29 (3): Tag wording (user). Chip "Temporary Health" shows as "Temp Health" (build_data CH_SHORT; game
  glossary keyword unchanged). Verbs without s: Trigger, Scale, Boost; Gives split by receiver: Gain (himself), Grant
  (anyone else: team, summons, enemies; " · team" suffix dropped). Channel page sections Give / Trigger / Scale with
  it / React to it. New Focus Support · Save: an effect that saves another Dude from a Knock Out (team-scope Prevent
  Knock Out; extract effect_tags.functions -> synergy.fn, read by build_data and effect_roles): Organ Donor List,
  Bulletproof Suit, Dissection Kit, Emergency Ring, OH DANG!, Stopwatch, Bite Stick, Schrodinger's Box, White Hat.
  "Save" is the game's word (round-end scoreboard stat Saves). Code roles moved: Quantum Support / Healing -> Support,
  Cowboy (western) Offense -> Offense / Support.
- 2026-11-30: Edges are now Interactions (user). Each effect produces and / or consumes an event, a stat or an
  ability, placed in Category > Family > leaf (extract tools/interactions.py -> data/interactions.json, buckets v2 in
  extract docs/tag_taxonomy_plan.md): Damage Dealt, Damage Taken (Defense merged in; Max HP, Temporary Health, Fatal
  Damage, self saves), Healing (ally saves, HP Transfer), Movement, Abilities & Summons, Economy. The Synergies tab is
  now Interactions (the tree, search opens matches, each leaf a page of its producers and consumers); a Dude's "Effect
  edges" is now "Interactions" (bar per Category, fold per Family). Links, per-effect qualifiers ("I'm Fine") and
  overheal labels come next; Draft and Synergy lists still use the v4 channels.
- 2026-11-30 (2): Draft, Synergy lists and channel pages now run on the interaction links (user: push and see how it
  affects drafting). Regeneration / Lifesteal are one leaf each (no effect reads the stat alone). Links test each
  consumer's requirements ("I'm Fine" takes only heals credited to another Dude, not Coffee Time; Overhealing only
  heals likely to overheal; ally-only Dash reactions; no Fatal Damage / Knock Out reaction pairs). Sim vs the old
  links: Healing leads 46% of builds (was 27%), synergy in build 88 (was 101; two-step chains not yet rebuilt). Old
  set: build_data.py --links v4. Extract docs/tag_taxonomy_plan.md § Status 2026-11-30 (2).
- 2026-11-30 (3): Link review (user rulings). Max HP: only effects that turn Max HP into another output link to Max HP
  givers (Bandoleer, Folding Chair, Explosive Innards, Bat Wings); heals, Temp Health and HP sets sized as a share of
  Max HP, and Chestplate's threshold, keep the read but no link (4,044 -> 245 links). Healing weighs by reach (census
  from code, extract data/heal_reach.json): a heal on one picked Dude (most injured, random, the one hit) counts toward
  "when he is healed" effects as a share of the team's Dude types; a heal for one Dude type only no longer links to
  other types. Two-step chains are back (8,352; B must run on the trigger A feeds). Sim: Healing leads 40% of builds
  (was 46%), Attack Power 20% (16%), synergy in build 85.6 (88.4), relics with no partner 16% (11%). Extract
  docs/tag_taxonomy_plan.md § Status 2026-11-30 (3).
- 2026-11-30 (4): Health controls (user: track the spread with every taxonomy update, validate after each change).
  node tools/health.js measures the shipped build against an accepted baseline: what leads builds, synergy in build
  and per pick, top-3 share, relics with no partner in builds and at all, Dudes / trinkets / food with no partner,
  trinkets and food on no Dude's top 4, interaction leaves with no producer / consumer / link. A move outside
  tolerance or any list change is flagged and post-flight fails until accepted with a reason (history table
  tools/health_history.md; rule HMD-health). The Draft simulation is now shared (tools/sim_core.js).

## Open
- [x] **Interaction links: Max HP and Healing over-linking** (user 2026-11-30): done 2026-11-30 (3), see State.
- [x] **Interaction links: two-step chains** (user 2026-11-30): rebuilt 2026-11-30 (3), see State.
- [ ] **Links follow-ups** (2026-11-30 (3)): Farmer and Frankendude (Blood Pump) move HP and call no heal(): retag
  their Healing as HP Transfer (Farmer keeps Coffee Time's heal); user check whether Healing at 40% of lead channels
  is right (any-Dude heal readers take every heal at full weight); relics with no partner rose to 16% (now tracked by
  tools/health.js; new with no partner at all: Bear Back, Everburning Torch, Exfiltrate.exe, Golden Parachute); held
  picks (top-4 trinkets / food) are not yet re-run on the v5 links.
- [ ] **Tag taxonomy v5** (user 2026-11-29: whole tag structure open to overhaul): every effect as code atoms -> tag table -> Function / Focus (four Functions: Offense, Defense, Support, Healing; Primary / Secondary 75/25, Dual 50/50 by ruling). Steps 1-5 built, every tie and no-Function effect ruled by the user (extract data/taxonomy_rulings.json); history and rulings: extract docs/tag_taxonomy_plan.md § User rulings, tie review. Codex shows the v5 Function / Focus since 2026-11-30 (user, ahead of the pilot): build_data reads extract data/taxonomy.json, a secondary set shows as a second tag, dimmed when 75/25, both stacked in the card's top right; Effect functions sums the set weights (single 1, 75/25, 50/50: ×1.25, ×2.5): one bar per Function in its colour (share of his largest), highest first, Focus chips beneath. Next: White Hat's open targets, step 6 (links, reframed 2026-11-30 as Interactions: produces / consumes an event or stat, per-effect `requires` qualifiers, Category > Family hierarchy; proposal in extract docs/tag_taxonomy_plan.md § Step 6 reframed; user 2026-11-30: Crit folds into Damage Dealt, buckets fine for now (condense later), Focus parked: a later session lists each Function with its current Focus groups), step 7 pilot. Dude and held picks audits pause until the pilot.
- [x] **Every codex tag from code** (user 2026-11-29): done and live 2026-11-29. Every effect's tags come from decoded code, every tooltip lead closed (extract docs/code_facets_plan.md status, findings docs/code_findings.md); held picks re-assigned on the new tags (47 of 49 Dudes moved; previous copy _scratch_hmd/held_picks.json).
- [ ] Open gaps from the code-tag switch (user 2026-11-29: trinkets looked at during the audit; previously completed items revisited):
  - Missing HP has no feeders. User 2026-11-29: later, link effects that need an HP level to the heals that allow it; for now only mapped from code, no links (extract docs/hp_levels.md, tools/hp_levels.py); comes up in each effect's audit. Open there: Frankendude (no HP read found).
  - Held picks audit: revisit the done trinkets (ADHD .. Ear Gauges) on the new tags; Therapy, Shovel, Face Tattoo lost links.
  - Dude audit: Agent revisited 2026-11-29 (relic priority + Effect role still to record). User 2026-11-29: next session general work on the tag structure first, then back to Agent; then Alien, then Cave Dude. Farmer Dude taken out of order 2026-11-30: code side done ("I'm Fine" gates, every heal that triggers it and who it is credited to via extract tools/heal_sources.py, all 7 relics; Chore List never applies its 95% Toughness); user analysis, relic priority and Effect role still to come (extract docs/dude_audit.md § Farmer Dude). User 2026-11-30: next session back to general Function / Focus and edge work.
  - Findings marked *check in game* in extract docs/code_findings.md (Shadow Skin HP check, White Hat once per Hacker, Fuzzy Socks while thrown).
  - No relic-to-relic channel: Stasis Cube lengthens Andon Cord's buff (a finding only, no link).
  - Derived unit roles (synergy.roles, audit file only) lost their tooltip-text cues (ROLE_TEXT dropped); rebuild from code if the audit file is still used.
- [ ] Mixed debuffs (both sides): Veneers, Psychic Hood, Saddle Horn stay Offense (user 2026-11-26) until each one's Dude audit (Football, Psionic, Cowboy); extract tools/code_tags.py debuff_side.
- [ ] Held picks audit (user 2026-11-24): one trinket per session, alphabetical, then food, from each trinket's
  Recommended on section; extract docs/held_picks_audit.md (rule HMD-picks-pace). ADHD, Airhorn done (2026-11-25: Regular Dude excluded like summons; AoE gap
multiplier for AoE-giving held items); Bad Credit done 2026-11-25 (Damage Taken consumer fed by Taunt and
Intercept Damage, less own Evade / Deflect / Block; self vs ally damage stores); Bag of Nuts done 2026-11-25
(Direct hit reactions sorted per hit / per damage / once by tools/hit_kind.py; On Direct Crit / On Lifesteal fed by hit rate
gated by the chance; own-roll outputs weighed by uptime); Baseball Bat, Black Belt, Bongos done 2026-11-25 (every
Direct hit source weighed in hits per second, held_picks.py --rates; Bongos floor 1); Crazy Straw done 2026-11-25 (own-roll uptime also for a self-given chance stat, plus the Dude's own
Lifesteal; Tennis out; thin holders Cave / Football / Cowboy revisit at audit end); Cutoff Jorts done 2026-11-25 (Dash target kind
from code, extract tools/dash_target.py: farthest / far ally x1.5, nearest x0.5 on distance links); Diss Track done 2026-11-25 (damage sources + sizes in one unit, extract data/scoring_config.json); Ear Gauges 2026-11-26 (Tank trinket like Bad Credit: Damage Taken + own-save detractor; knockout full heals x0.1 as Healing; Knock Out saves tagged from code, extract tools/ko_saves.py; done, Farmer source check / per-source boosts / 12 s heal rate left as is); next: Face Tattoo. Bounds 0-10 Dudes per trinket (lower removed 2026-11-26, upper "for now").
- [ ] User check on a real phone: the keyboard stays up between Draft offer picks (tested headless only).
- [ ] Flyer rerolls: does a reroll leave out the Dudes / trinkets just shown? (extract docs/offer_draws.md, Open)
- [ ] Draft weighting: gentler curve (WEIGHT.exp 1.25) kept as an option, not live; report extract
  docs/weight_scenarios_2026-11-25.md.
- [ ] Backlog (user 2026-11-28, dropped for now): count a drafted Dude's own relics as near-certain instead of at pool odds.
- [ ] Backlog (user 2026-11-25, later): a "discovered Dudes" setting so the Dude reroll advice weighs undiscovered Dude
  Types 3:1 as the game does (extract docs/offer_draws.md).
- [ ] Trinkets: Function / Focus now decoded from code (2026-11-29); user review of trinket tags during the held picks audit.
- [ ] User audit of Function / Focus tags (extract data/code_tags_audit.md) and synergy edges; refactor as needed.
  In progress as the Dude audit (alphabetical, one Dude at a time, user analysis + code answers only, no Claude
  opinion): extract docs/dude_audit.md. Agent Dude done 2026-11-23 (incl. relic blurbs); Alien Dude done 2026-11-23 (incl. relic blurbs).
