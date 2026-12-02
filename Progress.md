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

- 2026-11-28 to 2026-11-29: Family net replaces pool dilution, Fatal Damage / Knock Out link rules, HP levels mapped,
  Agent Dash sides, tag wording and Support · Save; detail in [Progress_2026-11-28_to_29.md](Progress_2026-11-28_to_29.md).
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

- 2026-11-30 (5): Link and tag fixes (user rulings). Farmer / Frankendude donations = HP Transfer (Siphon, a
  Healing-group tag; rulings kept Healing · Heal). Overheal = a heal reaction that needs an overheal (Ring of
  Shielding links once); a stat feeding through the event it causes links once (Ice Bath); one link per producer output
  when an effect both reacts and scales (1,053 doubles cut, 735 in Damage Dealt); own-kit heal reads link nothing
  outside (Morphine, Clerical Error, Coffee Time, Cleric, Holy Symbol); Healing Received now reads heals on its target.
  Every-Skeledude relics (Flaming Skull, Frenzy Stone, Calcium Pills) take Skeledudes summoned by any unit; Ranch
  revives (Bag of Bones, RTO Mandate) feed knock-out reactions and unconscious counters, not in-battle saves; Incident
  Calendar and Stasis Cube (Andon Cord's block, no link by user) take no knock-out links. HP Level: "stay topped off"
  (Shadow Skin, Therapy, Organ Donor List) fed by top-off heals / equalizing; "dip below safely" (Odin Statue, Blood
  Siphon, Smoke Bomb, Force Field, Rage Bait, Neckbrace) fed by low-only heals (Explorer, Bandage, Chef, Half-Full
  Glass, Hardtack); top-off -> dip pairs recorded as `against` (Draft malus later); saves, knock-out reactions (Living
  Will) and enemy HP are out. Relic code inside Dude routines moved to the relic (extract tools/atoms.py
  RELIC_BLOCK_READ, finder tools/relic_blocks.py): Backboard, Cutlass, Nebulizer, Doubles Alley, Bass Drum, Special
  Sauce, Hammer Belt, Marrow Leech, Morphine; rulings Construction 75/25 Defense · Taunt / Offense, Lich 75/25
  Defense · Mitigation (damage storing, hand atom) / Healing · Heal, Nebulizer Offense · Single. Health: kit relics
  count as partnered with their Dude (measure only); shrinking leaf lists auto-pass. Own value (Function x role need x
  reach) built in the Draft and parked at w 0. Accepted: synergy in build 73.6, Healing leads 40%.
- 2026-11-30 (6): Whose damage a hook reads (user: Mummy linked to Cutlass / Doubles Alley / Overgrip, buffs only
  their own Dude gets). A damage / damage-taken read with no decoded owner counted as "any Dude", so every other
  Dude's self-buff fed it. It now takes the owner from its hook's name (extract tools/atoms.py, code_tags hook_parts:
  on_deal_damage = his own, _<type> = his type, on_dude_ = any Dude): 17 reads (Mummy, Cave, Medic, Overgrip, Fence,
  Lunch Pail, Target Painter, Street Ball, Medical License, Overcharged Battery ...), 1,065 links cut, 12 added
  (Taunt / Intercept into Chestplate, Bloody Grin, Lint Roller). Health within tolerance (synergy in build 73.2).
- 2026-11-30 (7): Stat reads take their owner (user: keep correcting). Hand reads ("closes", extract
  data/atoms_manual.json; new "was" field corrects a misdecoded owner): own DPS for Quantum / Echo / Wave Function,
  Explorer, Frankendude (Brain in a Jar block), Cool Shades, Six Shooter (was "source"), Wind Totem; own Attack Power
  for Chef / Milkshake, Mutant; Cave / Cairn Bunga Crit; own Max HP for Bat Wings, Explosive Innards, Folding Chair
  (was "target": with(source) read, decomp_damage/2a815a0.c); own damage taken for Grudge Bangle, Warlock; Ritual
  Dagger = the Dude who Regenerated. Organ Donor List's "gives HP %" (a v4 duplicate of its save) dropped
  (atoms.py), its HP check = the Frankendude's. Total this session: 1,850 links cut, 37 added. Remaining any-Dude
  readers checked against their text (Blood Bag, Bandoleer, Probe, Venom Gland, Manager ...): correct as is.
- 2026-11-30 (8): Roster order in the Draft (user: Lich's Revenant buffs matched every Dude offer though Trooper
  already held the Thrall seat). 22 effects whose code calls a roster seat helper (next / prior / adjacent / first /
  last / nth) are ruled in extract data/roster_positions.json (a new helper caller fails the build): Lich, Spirit
  Bomb, Soul Chain, Scythe, Bag of Bones (Thrall = below), Unholy Grail, Alien, Brain Implant, Lucky Puck (above),
  Dissection Kit, General, Assistant Coach and Employee Award (below; were read as adjacent), Life Insurance, Laser
  Pointer, Time, Warm Bench, Rizz, Captain's Hat, Caboose, Black Sheep, Lieutenant Sigil; Stopwatch and Team Jersey
  excluded with reasons. 860 links carry a seat; they hold only for the Dude in it and are not chained. The build
  pane lists Dudes in roster order with up / down arrows; a new Dude offer is scored at its best seat (bottom on a
  tie), minus the build's seat links it breaks ("Roster: below X" line), and Take puts him there. Lich > Trooper:
  Tennis 11.8 -> 7.3. Health: synergy in build 70.3 -> 67.3, per pick 2.81 -> 2.69.
- 2026-12-01: Chips are interactions (user: replace the old v4 chips). Every effect card (Dude ability, relic,
  trinket, food), the Team view and the Indirect synergies fold now show interaction leaves instead of v4 facets
  ("Gain Evasion", "On Hit"), in labelled rows (user): Produces (teal edge), Consumes (mustard edge), Other (grey: no
  link runs through it yet); each chip opens its leaf page. Family / Trinket / Food tiles, Common effects and Build effects count leaves. A leaf name in two
  places shows the plain name on the more used one and adds its Family on the other (Attack Power · Enemy Damage Down).
  Channel pages are gone (an old #ch: link opens the leaf). build_data ships a linked flag per interaction row (direct
  links and either end of a two-step one). Links unchanged, health within tolerance.
- 2026-12-01 (2): Draft links on interactions (user). Offer and Team view pair lines show each side's leaf chip
  (mustard = consumes, teal = produces, opens the leaf page; a two-step pair adds "via <middle effect>") instead of the
  facet verbs ("Grant Evasion", "On Hit"). The v4 facets, via / cvia maps and facet names no longer ship (data.js
  1.80 -> 1.71 MB); build_data --links v4 still builds the old link set for comparison. Scores unchanged.
- 2026-12-01 (3): Leaf pages grouped three ways (user): Producer / Consumer (as before), Dude / Family (the Dude
  owning the ability or Dude relic, the relic's Family, Universal / Promoter, Trinket Stash, Food Dude) and Self / Team
  (whose stat or event: extract interactions side self / ally, plus Enemy, Run, Not decoded), each group split into
  Produces / Consumes; the choice holds across leaf pages (localStorage hmd.ixmode). build_data ships every row's
  sides. Open: 332 rows have no decoded side (217 in Abilities & Summons: party = the ability, host, target,
  unresolved), so 64 of 120 leaves show a "Not decoded" group.
- 2026-12-01 (4): Every interaction side decoded (user). Sides come from code by rule or by hand (extract
  tools/interactions.py atom_sides(), data/side_decode_manual.json, each citing its lines; a two-sided HP transfer takes
  the side it benefits). The last five had no receiver in code and are dropped (extract data/atoms_manual.json "drop",
  kept in atoms.json "dropped"): spurious Damage on Gravestone and Bag of Nuts (no damage call), and buffs built but
  never applied, Chore List's Toughness and Saddle Horn's Attack Power / Vulnerability (no links; user: no note in the
  app). No "Not decoded" group left; health within tolerance.

## Open
- [ ] **Move onto the shared synergy-graph scripts** (2026-12-01, rule A-synergy-graph): adapter from
  interactions.json to `skill_vault/synergy-graph` graph_input.json, HMD-only rulings (seat, heal reach, chance gates,
  HP want, KO reads) into tools/graph_rules.py, diff link keys against interaction_links.py before switching
  (`skill_vault/synergy-graph/references/prior-art.md` § Migrating). When next touching the linker.
- [x] **Interaction links: Max HP and Healing over-linking** (user 2026-11-30): done 2026-11-30 (3), see State.
- [x] **Interaction links: two-step chains** (user 2026-11-30): rebuilt 2026-11-30 (3), see State.
- [x] **Decode the missing sides** (user 2026-12-01): done 2026-12-01 (4), see State.
- [ ] **Links follow-ups** (2026-11-30 (5)): Healing-led builds rose 32% -> 40% with the relic moves (unverified
  cause: Crit / Stun off Pirate, Chef, Tennis, Construction?); relics with no partner, one at a time (user). 2026-12-02:
  pure Toughness relics ruled no partner correct (user: nothing reads Toughness; no Taunt pairing, everyone takes
  damage through Cleave and enemy numbers): Belted Greaves, Fossilizer, Imposing Podium, Liquid Courage, Moonshine,
  Steel-Toed Boots, Trench Coat. Power Siphon's read of every Dude's Temporary Health was missing (user; hand atom,
  decomp_heal/28b9bdc.c), so Bear Back, Everburning Torch, Exfiltrate.exe now link (23 -> 20). Laughing Gas's
  overheal read is in the links (Dentist heals Mouthwash / Retainer are top-off, possible overheal); user: fine as is.
  Economy relics ruled no partner correct (user: same pattern as Toughness; nothing reads an Economy output): Coupon,
  Heart Boxers, Loyalty Card, Jobs Ad, Loaded Dice, Mobius Strip, NFT, Vault. Also ruled no partner correct (user):
  Blow Gun, Frog Bottle, Stasis Cube (enemy debuffs nothing reads), Ground Wire (own kit throws him; Run Speed on him
  only), Golden Parachute (saves / Siphon / HP Set unread). No-partner relic review done (20 left, all ruled); White Hat
  has partners (its open targets stay under Tag taxonomy v5);
  tools/relic_blocks.py misses value x relic_owned() and setup flags / buff slots (gap logged); held picks not yet
  re-run on the v5 links.
- [x] **Stat reads with no decoded owner**: done 2026-11-30 (7), see State.
- [ ] **Own value** (user 2026-11-30, parked at OWN.w 0 in app.js): pick a reach option (keep 1 / 1.5 / 2; narrower
  gap; reach per role), then w; decoded sizes are the target state; trinkets / food carry no Function in the site data.
  Toughness gets an intrinsic value here (user 2026-12-02): it diminishes, so worth more at low totals, and every Dude
  takes damage (Cleave, enemy numbers), not only a Taunt target.
- [ ] **Effect magnitudes** (user 2026-12-02): links weigh by how much an effect gives, not only that it gives it.
  **Direction (user 2026-12-02, replaces the leaf-median ratio below):** literal value, not relative counts. An
  effect's value = what it adds to real stats, in one shared unit: damage dealt, damage prevented and HP healed per
  second weigh 1 for 1, so every Category compares on the same scale. Computed on the receiving Dudes' real stats
  (extract data/dude_stats.json, enemy damage from data/enemies.json) with the decoded stacking rules
  (data/stat_combine.json), as the marginal gain over what he already has. So: offensive stats are worth more on a
  Dude with higher damage; stats that work together are measured together (Crit Damage is worth Crit Chance x the
  extra damage per crit; a Toughness boost is worth less on a Dude who already has some); a team relic is worth
  the sum over the Dudes it reaches, not a fixed multiple. Leaf rarity and pool odds stay as they are; size replaces
  the "count 1 per link" part. Effects with no direct damage / prevention / healing path (user rulings 2026-12-02):
  - Run Speed: an efficiency malus on auto attacks (time spent moving instead of attacking cuts auto-attack DPS
    uptime); Run Speed shrinks the malus, and its value is the auto-attack DPS it wins back. Auto attacks only, not
    abilities.
  - Dash: to an enemy, it counts in the same efficiency measure (closes the gap, wins back uptime), plus whatever the
    Dash triggers (on-Dash effects valued in the shared unit as usual); rarely a bare Dash.
  - Taunt: value = the damage moved off a squishy Dude onto the Taunting Dude, prevented in proportion to his
    mitigation (Toughness / Evasion / Block etc.) over the Dude it would otherwise hit.
  - Economy: no match; trial $1 = 1 damage and look at the results before ruling.
  Earlier rulings (same day): size = number x uptime x targets, measured against the leaf's median producer, linear; to build: cap
  stacking effects at a feasible maximum, Dude count and target Dude count, raise effects that scale without limit,
  lower a diminishing stat a Dude already has. Decoded 2026-12-02 and in the hmd glossary (Roster size, Fight shapes,
  Enemies per fight, Stat stacking): roster floor(round x 1.15), 5 types; enemies per normal fight ~24 at round 40
  (extract tools/enemy_counts.py, docs/rounds_enemies.md § 7); stat stacking by style (extract docs/stat_combine.md,
  data/stat_combine.json): chances incl. Toughness diminish 1-(1-a)(1-b), but stacks of one buff add linearly; Max
  HP / Size / Knockout Rounds buffs do nothing (permanent boosts only). Extract tools/effect_size.py ->
  data/effect_sizes.json / effect_sizes_report.txt: 627 of 1,196 outputs sized (reference round 40, ability rates,
  event leaves count events); its rates / uptime / reach carry over, its leaf-median ratio is replaced. Next: per-Dude
  value model in the shared unit (damage dealt / prevented / healed per second) using stat_combine (Max HP buffs 0,
  diminishing vs what he has, Crit Damage x Crit Chance), caps / uncapped scaling, the movement-efficiency malus (Run Speed / Dash), Taunt as moved damage, Economy trial
  at $1 = 1 damage,
  then wire into the Draft and compare on simulated drafts before it goes live.
- [ ] **Draft malus** (user 2026-11-30: later): the `against` pairs in extract data/interaction_links.json (top-off
  heals / equalizing vs "dip below" effects) and other anti-synergies need a weighted minus in the Draft.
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
