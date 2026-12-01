"""How Many Dudes Codex data build.

Reads ../_hmd_extract (local only, never shipped): data/entities.json (tools/build_entities.py there) and the sprite
PNGs. Writes data.js (window.HMD), assets/icons/<sprite>.webp (96 px, Lanczos downscale of the game art; only sprites
the app uses), precache-list.json; then stamps the cache-bust tokens (../tools/app/stamp_cache.py, rule A-cache-bust).

Every icon carries its provenance from entities.json (game sprite_names.json key, or "convention" for the family and
promoter icons named here). A missing sprite is an error; --strict turns warnings into a failed build too.

  python tools/build_data.py [--strict]
"""
import hashlib
import json
import os
import subprocess
from collections import Counter
import sys

from PIL import Image

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X = os.path.join(os.path.dirname(APP), "_hmd_extract")
SPR = os.path.join(X, "assets", "sprites")
OUT_ICONS = os.path.join(APP, "assets", "icons")
STRICT = "--strict" in sys.argv
# which links feed the Draft, Synergy lists and channel pages: "v5" = interactions (extract tools/interaction_links.py,
# user 2026-11-30), "v4" = facets (extract tools/effect_tags.py); "--links v4" builds the old set for comparison
LINKS = sys.argv[sys.argv.index("--links") + 1] if "--links" in sys.argv else "v5"
SIZE = 96
GLOBAL = "global"

errors, warnings, used = [], [], {}


def icon(sprite, owner, provenance):
    """Sprite frame 0 -> assets/icons/<sprite>.webp?v=<hash>. Missing art is an error (no silent fallback)."""
    if not sprite:
        errors.append("%s: no sprite (%s)" % (owner, provenance))
        return None
    src = os.path.join(SPR, sprite + "_0.png")
    if not os.path.exists(src):
        errors.append("%s: sprite file missing %s" % (owner, src))
        return None
    if sprite not in used:
        dst = os.path.join(OUT_ICONS, sprite + ".webp")
        im = Image.open(src).convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.thumbnail((SIZE, SIZE), Image.LANCZOS)
        canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        canvas.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
        canvas.save(dst, "WEBP", quality=88, method=6)
        h = hashlib.md5(open(dst, "rb").read()).hexdigest()[:8]
        used[sprite] = "assets/icons/%s.webp?v=%s" % (sprite, h)
    return used[sprite]


def app_icons():
    """Installability (PWA tier 2): the game's Spell Book relic sprite (sp_relic_spell_book, not the game's own
    launcher icon, user choice) on the crimson header field -> assets/app/*.png + manifest.webmanifest. Plain icons
    fill ~78% of the tile; the maskable one keeps the art inside the 80% safe circle. Non-AI resize only (Lanczos).
    A missing sprite is an error."""
    src = os.path.join(SPR, "sp_relic_spell_book_0.png")
    if not os.path.exists(src):
        errors.append("app icon: sprite file missing %s" % src)
        return
    art = Image.open(src).convert("RGBA")
    art = art.crop(art.getbbox())
    out = os.path.join(APP, "assets", "app")
    os.makedirs(out, exist_ok=True)
    ver = {}
    for fn, fill, px in (("icon-192.png", 0.78, 192), ("icon-512.png", 0.78, 512),
                         ("icon-512-maskable.png", 0.56, 512), ("apple-touch-icon.png", 0.72, 180)):
        p = os.path.join(out, fn)
        tile = Image.new("RGBA", (px, px), (0x4f, 0x0e, 0x21, 255))
        s = fill * px / max(art.size)
        a = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
        tile.alpha_composite(a, ((px - a.width) // 2, (px - a.height) // 2))
        tile.convert("RGB").save(p, "PNG", optimize=True)
        ver[fn] = "assets/app/%s?v=%s" % (fn, hashlib.md5(open(p, "rb").read()).hexdigest()[:8])
    man = {
        "name": "How Many Dudes? Codex", "short_name": "HMD Codex",
        "description": "Every Dude, Relic and Family of How Many Dudes?, with their synergies.",
        "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
        "background_color": "#171516", "theme_color": "#4f0e21",
        "icons": [
            {"src": ver["icon-192.png"], "sizes": "192x192", "type": "image/png"},
            {"src": ver["icon-512.png"], "sizes": "512x512", "type": "image/png"},
            {"src": ver["icon-512-maskable.png"], "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    with open(os.path.join(APP, "manifest.webmanifest"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(man, f, indent=2)
        f.write("\n")


# chip names shortened for the codex (user 2026-11-29): the channel keeps its extract name; the game's glossary keyword
# and the tooltip text are untouched (only facet channels and synergy links are renamed)
CH_SHORT = {"Temporary Health": "Temp Health"}


def use_interaction_links(E):
    """swap the v4 links, gates, rarity and unit edges for the interaction links (extract data/interaction_links.json).
    Two-step chains (links2) come from the same tool (A feeds what triggers B, B emits what C reacts to). Unit edges
    score as in effect_tags: the summed rarity of the distinct channels joining the two units"""
    IL = json.load(open(os.path.join(X, "data", "interaction_links.json"), encoding="utf-8"))
    syn = E["synergy"]
    syn.update({"links": IL["links"], "rarity": IL["rarity"], "gate_src": IL["gate_src"], "links2": IL["links2"]})
    unit = {"dude:" + d["type"]: "dude:" + d["type"] for d in E["dudes"]}
    unit.update({"relic:" + r["id"]: ("dude:" + r["dude"] if r["pool"] == "dude" and r["dude"] else "relic:" + r["id"])
                 for r in E["relics"]})
    for kind, pool in (("trinket", "trinkets"), ("food", "food"), ("foodstat", "foodstats")):
        unit.update({kind + ":" + t["id"]: kind + ":" + t["id"] for t in E.get(pool, [])})
    pair = {}
    for l in IL["links"]:
        k = tuple(sorted((unit[l["from"]], unit[l["to"]])))
        pair.setdefault(k, set()).add(l["ch"])
    E["edges"] = [e for e in E["edges"] if e["kind"] != "synergy"] + [
        {"kind": "synergy", "a": a, "b": b, "channels": {c: 1 for c in chs},
         "score": round(sum(IL["rarity"][c] for c in chs), 2)} for (a, b), chs in pair.items()]


def short_channels(E):
    rn = lambda c: CH_SHORT.get(c, c)

    def facets(x):
        for f in x.get("facets", []):
            for k in ("ch", "of"):
                if k in f:
                    f[k] = rn(f[k])
            if "gate" in f:
                f["gate"] = [rn(g) for g in f["gate"]]
    for k in ("dudes", "relics", "trinkets", "food", "foodstats"):
        for x in E.get(k, []):
            facets(x)
    syn = E["synergy"]
    for l in syn["links"] + syn.get("links2", []):
        for k in ("ch", "via", "cvia"):
            if k in l:
                l[k] = rn(l[k])
        for k in ("pg", "cg"):
            if k in l:
                l[k] = [rn(g) for g in l[k]]
    syn["gate_src"] = {e: {rn(g): xs for g, xs in gs.items()} for e, gs in syn.get("gate_src", {}).items()}
    syn["rarity"] = {rn(c): v for c, v in syn.get("rarity", {}).items()}
    for e in E.get("edges", []):
        if "channels" in e:
            e["channels"] = {rn(c): n for c, n in e["channels"].items()}


def main():
    os.makedirs(OUT_ICONS, exist_ok=True)
    app_icons()
    E = json.load(open(os.path.join(X, "data", "entities.json"), encoding="utf-8"))
    if LINKS == "v5":
        use_interaction_links(E)
    short_channels(E)

    fams = []
    for f in E["families"]:
        fams.append({"id": f["id"], "name": f["name"], "full": f["full_name"], "desc": f["desc"],
                     "icon": icon("sp_famicon_" + f["id"], "family " + f["id"], "convention")})
    # Global: the app's own grouping (user, 2026-11-14) for everything outside a game Family:
    # Dudes with no Family and universal / Promoter relics. Icon = the game's planet icon.
    fams.append({"id": GLOBAL, "name": "Global", "full": "Global", "desc": "",
                 "icon": icon("sp_icon_planet", "family global", "convention")})
    pools = {"universal": {"name": "Universal", "icon": None},
             "promoter": {"name": "Promoter", "icon": icon("sp_ui_promoter_portrait", "pool promoter", "convention")},
             "trinket": {"name": "Trinket", "icon": icon("sp_ui_icon_trinket", "pool trinket", "convention")},
             "food": {"name": "Food", "icon": icon(E.get("food_icon"), "pool food", "food.json")}}

    # synergy v2 (extract tools/effect_tags.py): facets per effect, unit edges, effect-level links
    syn = E["synergy"]
    fx = lambda x: [[f["facet"], f["ch"], f["scope"]] for f in x.get("facets", []) if not f.get("implicit")]
    # Role = the game's own (DudeType.roles, extract tools/game_roles.py); Function / Focus = our per-effect
    # category, derived from code (extract tools/code_tags.py, rule A-tags-from-code). Surfaced separately.
    GR = json.load(open(os.path.join(X, "data", "game_roles.json"), encoding="utf-8"))
    roles = {t: [GR["role_names"][r] for r in v["roles"]] for t, v in GR["dudes"].items()}
    # Effect role (extract tools/effect_roles.py, user 2026-11-25): [primary, secondary or null] for Draft role fill
    ER = json.load(open(os.path.join(X, "data", "effect_roles.json"), encoding="utf-8"))["dudes"]
    # summons (DudeType.temporary, extract data/dude_temporary.json) are never offered as a new Dude type
    TEMP = json.load(open(os.path.join(X, "data", "dude_temporary.json"), encoding="utf-8"))["temporary"]
    # Function / Focus per effect: tag taxonomy v5 (extract tools/taxonomy.py -> data/taxonomy.json, user rulings in
    # data/taxonomy_rulings.json); fn = the leading set, fs = both sets with their weights when there is a secondary
    # (75 / 25, or 50 / 50 by ruling)
    TX = json.load(open(os.path.join(X, "data", "taxonomy.json"), encoding="utf-8"))["effects"]
    fn = lambda k: [TX[k]["function"], TX[k]["focus"]] if TX.get(k, {}).get("function") else None
    fs = lambda k: {"fs": TX[k]["sets"]} if len(TX.get(k, {}).get("sets") or []) > 1 else {}
    # rc: reach of the main output (one / type / many, extract tools/taxonomy.py reach): the Draft's own value
    rc = lambda k: {"rc": TX[k]["reach"]} if TX.get(k, {}).get("reach") else {}

    # in-game glossary popup (extract tools/glossary_map.py): gl = the ids the game's popup lists for this thing;
    # gloss = each term / stat / consumable: [name, segments, its own list]; a Dude type id = that Dude's ability
    GL = E.get("glossary", {})
    gtypes = {d["type"] for d in E["dudes"]}
    gloss = {k: [g["name"], g["segments"], g["glossary"]] for k, g in GL.items()}

    def gl(x):
        ids = x.get("glossary") or []
        bad = [i for i in ids if i not in GL and i not in gtypes]
        if bad:
            errors.append("glossary of %s names unknown ids %s" % (x.get("id") or x.get("type"), bad))
        return {"gl": ids} if ids else {}
    for k, g in GL.items():
        bad = [i for i in g["glossary"] if i not in GL and i not in gtypes]
        if bad:
            errors.append("glossary term %s names unknown ids %s" % (k, bad))

    dudes = []
    for d in E["dudes"]:
        if not d["name"]:
            warnings.append("dude %s has no name" % d["type"])
        a = d["art"]
        dudes.append({"t": d["type"], "name": d["name"], "fam": d["families"] or [GLOBAL],
                      "ab": d["ability"]["name"], "seg": d["segments"], "fx": fx(d),
                      "roles": roles.get(d["type"], []), "fn": fn("dude:" + d["type"]), **fs("dude:" + d["type"]),
                      **({"er": [ER[d["type"]]["primary"], ER[d["type"]]["secondary"]]}
                         if ER.get(d["type"], {}).get("primary") else {}),
                      **({"sum": 1} if d["type"] in TEMP else {}),
                      # base stats (extract tools/dude_stats_map.py), in the game's own format
                      "stats": [[s["name"], s["text"]] for s in d.get("stats", [])], **gl(d),
                      "icon": icon(a["sprite"], "dude " + d["type"], a["provenance"])})

    # top held picks per Dude (extract data/held_picks.json): 4 trinkets + 4 food, first = best; ids must exist
    HP = json.load(open(os.path.join(X, "data", "held_picks.json"), encoding="utf-8"))["dudes"]
    tids = {t["id"] for t in E.get("trinkets", [])}
    fids = {m["id"] for m in E.get("food", [])}
    for d in dudes:
        p = HP.get(d["t"])
        if not p:
            continue
        bad = [i for i in p["trinkets"] if i not in tids] + [i for i in p["food"] if i not in fids]
        if bad:
            warnings.append("held picks for %s name unknown ids %s" % (d["t"], bad))
        d["picks"] = {"tr": [i for i in p["trinkets"] if i in tids], "fd": [i for i in p["food"] if i in fids]}

    # relic priority per Dude (Dude audit, user analysis): rank 1 = first; unranked relics keep A-Z after the ranked
    PR = json.load(open(os.path.join(X, "data", "relic_priority.json"), encoding="utf-8"))["dudes"]
    rank = {rid: i + 1 for ids in PR.values() for i, rid in enumerate(ids)}
    relics = []
    for r in E["relics"]:
        a = r["art"]
        if not r["desc"]:
            warnings.append("relic %s has no description" % r["id"])
        relics.append({"id": r["id"], "name": r["name"], "seg": r["segments"], "fx": fx(r), "fn": fn("relic:" + r["id"]), **fs("relic:" + r["id"]), **rc("relic:" + r["id"]),
                       "pool": r["pool"],
                       "fam": r["family"] or (GLOBAL if r["pool"] in ("universal", "promoter") else None), "dude": r["dude"],
                       **({"pr": rank[r["id"]]} if r["id"] in rank else {}), **gl(r),
                       "icon": icon(a["sprite"], "relic " + r["id"], a["provenance"])})

    # trinkets (Trinket Stash; extract tools/trinkets_map.py): bound to one Dude Type (the Wielder) for the run
    trinkets = []
    for t in E.get("trinkets", []):
        a = t["art"]
        if not t["desc"]:
            warnings.append("trinket %s has no description" % t["id"])
        trinkets.append({"id": t["id"], "name": t["name"], "pool": "trinket", "seg": t["segments"], "fx": fx(t), **gl(t),
                         "icon": icon(a["sprite"], "trinket " + t["id"], a["provenance"])})

    # food (Food Dude; extract tools/food_map.py): a meal = its main stat for one Dude Type, plus one extra stat
    # (foodstats: any stat at its secondary value, rolled with the offer)
    food = [{"id": m["id"], "name": m["name"], "pool": "food", "stat": m["main_stat"], "seg": m["segments"], "fx": fx(m),
             "icon": icon(m["art"]["sprite"], "food " + m["id"], m["art"]["provenance"])} for m in E.get("food", [])]
    foodstats = [{"id": s_["id"], "name": s_["name"], "pool": "foodstat", "seg": s_["segments"], "fx": fx(s_)}
                 for s_ in E.get("foodstats", [])]

    # enemies (extract tools/enemies_map.py; stats already in the game's format) and their traits
    traits = [{"id": t["id"], "name": t["name"], "seg": t["segments"], **gl(t),
               "icon": icon(t["art"]["sprite"], "trait " + t["id"], t["art"]["provenance"])} for t in E.get("traits", [])]
    tids = {t["id"] for t in traits}
    enemies = []
    for e in E.get("enemies", []):
        for t in e["traits"]:
            if t not in tids:
                errors.append("enemy %s: unknown trait %s" % (e["id"], t))
        enemies.append({"id": e["id"], "name": e["name"], "plural": e["plural"], "from": e["first_round"],
                        "fromc": e["first_round_challenge"], "to": e["last_round"], "tiers": e["tiers"],
                        "fly": "flying" in e["flags"], "traits": e["traits"],
                        "stats": [[s["name"], s["text"]] for s in e["stats"]],
                        "bosses": [[b["week"], b["tiers"], b["enemies"]] for b in e["bosses"]],
                        "icon": icon(e["art"]["sprite"], "enemy " + e["id"], e["art"]["provenance"])})

    refs = [{"a": e["a"], "b": e["b"], "basis": e["basis"]} for e in E["edges"] if e["kind"] == "reference"]
    # unit = a Dude with his own relics, or one Family / universal / Promoter relic
    unit = {"dude:" + d["type"]: "dude:" + d["type"] for d in E["dudes"]}
    unit.update({"relic:" + r["id"]: ("dude:" + r["dude"] if r["pool"] == "dude" and r["dude"] else "relic:" + r["id"])
                 for r in E["relics"]})
    for kind, pool in (("trinket", "trinkets"), ("food", "food"), ("foodstat", "foodstats")):
        unit.update({kind + ":" + t["id"]: kind + ":" + t["id"] for t in E.get(pool, [])})
    rar = syn["rarity"]
    edges = sorted(([e["a"], e["b"], e["score"], sorted(e["channels"], key=lambda c: (-rar.get(c, 0), c))]
                    for e in E["edges"] if e["kind"] == "synergy"), key=lambda e: -e[2])
    # channel pages: who provides it, who uses it (exactly the effects the edge rules joined)
    chans = {}
    part = {}
    for l in syn["links"]:
        c = chans.setdefault(l["ch"], {"id": l["ch"], "r": rar.get(l["ch"], 0), "stat": False, "prov": set(), "use": set()})
        c["prov"].add(l["from"])
        c["use"].add(l["to"])
        c["stat"] = c["stat"] or l["kind"] == "stat"
        if unit[l["from"]] != unit[l["to"]]:
            for me, other in ((l["from"], unit[l["to"]]), (l["to"], unit[l["from"]])):
                part.setdefault(me, {}).setdefault(other, set()).add(l["ch"])
    # a channel only counts as a synergy when it joins two or more units (Pact = Warlock + his own relics: dropped)
    chans = sorted(({**c, "prov": sorted(c["prov"]), "use": sorted(c["use"])} for c in chans.values()
                    if len({unit[k] for k in c["prov"] | c["use"]}) > 1), key=lambda c: c["id"])
    links_of = {k: sorted(([u, round(sum(rar.get(c, 0) for c in cs), 2), sorted(cs, key=lambda c: (-rar.get(c, 0), c))]
                           for u, cs in v.items()), key=lambda x: -x[1])[:12] for k, v in part.items()}
    # effect-to-effect pairs across units, so the draft can say which ability / relic holds what:
    # [provider, consumer, channel, provider's channel, provider facet, consumer facet, wield] as indexes into keys /
    # names; wield = 1: a trinket link that holds only when the trinket is bound to that Dude
    kept = {c["id"] for c in chans}
    # a stat that links only through the event it causes (Deflection -> Deflect, Evasion -> Evade): its chip opens that
    # event's channel; the most-linked one when a stat causes several
    via_n = {}
    for l in syn["links"]:
        if l["ch"] in kept and l["via"] not in kept:
            via_n.setdefault(l["via"], Counter())[l["ch"]] += 1
    via = {v: n.most_common(1)[0][0] for v, n in sorted(via_n.items())}
    # a shown stat whose value comes from another channel (Crit Damage <- Crit Chance): its chip receives through it
    cvia_n = {}
    for l in syn["links"]:
        if l["ch"] in kept and l.get("cvia") and l["cvia"] not in kept:
            cvia_n.setdefault(l["cvia"], Counter())[l["ch"]] += 1
    cvia = {v: n.most_common(1)[0][0] for v, n in sorted(cvia_n.items())}
    # an effect's facet with no link of its own (Glass Cannon's self Vulnerability) is marked dead: fx[3] = 0, grey chip
    live = {}
    for l in syn["links"]:
        if l["ch"] in kept:
            live.setdefault(l["from"], set()).add((l["pf"], l["via"]))
            # through a derived facet the shown one is the stat it stands for (gives Crit Damage / Lifesteal)
            live.setdefault(l["to"], set()).add(("gives", l["cvia"]) if l.get("cvia") else (l["cf"], l["ch"]))
    for kind, items, key in (("dude", dudes, "t"), ("relic", relics, "id"), ("trinket", trinkets, "id"),
                             ("food", food, "id"), ("foodstat", foodstats, "id")):
        for x in items:
            for f in x["fx"]:
                # v5 links name leaves, not facet channels: no facet is marked dead until the facets move to v5
                if LINKS == "v4" and (f[0], f[1]) not in live.get(kind + ":" + x[key], ()):
                    f.append(0)
    keys, names, fac = [], [], ["gives", "scales", "emits", "reacts", "boosts"]
    ki, ni = {}, {}

    def idx(m, l, v):
        if v not in m:
            m[v] = len(l)
            l.append(v)
        return m[v]
    pairs = sorted({(idx(ki, keys, l["from"]), idx(ki, keys, l["to"]), idx(ni, names, l["ch"]), idx(ni, names, l["via"]),
                     fac.index(l["pf"]), fac.index(l["cf"]), int(bool(l.get("wield"))),
                     # gates of the provider / consumer facet (extract effect_tags: "When X, ..." clauses)
                     tuple(idx(ni, names, g) for g in l.get("pg", [])), tuple(idx(ni, names, g) for g in l.get("cg", [])),
                     # heal reach: Dudes a picked heal lands on (extract interaction_links pick; 0 = everyone it can)
                     l.get("pick", 0),
                     # roster seat (extract data/roster_positions.json): "from:next" etc., -1 = any seat
                     idx(ni, names, l["pos"]) if l.get("pos") else -1)
                    for l in syn["links"] if l["ch"] in kept and unit[l["from"]] != unit[l["to"]]})
    # what opens each gate: [effect, gate channel, [effects linked to its reacts facet on it, own unit included]]
    gsrc = [[idx(ki, keys, e), idx(ni, names, g), [idx(ki, keys, x) for x in xs]]
            for e, gs in sorted(syn.get("gate_src", {}).items()) for g, xs in gs.items()]
    # two-step pairs (extract effect_tags.secondary): A feeds what triggers the middle effect, which causes the channel C
    # reacts to: [provider, consumer, channel, provider's channel, middle effect, provider facet]; the draft weighs them
    # half a direct pair while the middle effect is in the build
    pairs2 = sorted({(idx(ki, keys, l["from"]), idx(ki, keys, l["to"]), idx(ni, names, l["ch"]), idx(ni, names, l["via"]),
                      idx(ki, keys, l["mid"]), fac.index(l["pf"]), l.get("pick", 0))
                     for l in syn.get("links2", []) if l["ch"] in kept})

    if errors or (STRICT and warnings):
        for m in errors + warnings:
            print(("ERROR " if m in errors else "WARN ") + m)
        print("build failed: %d errors, %d warnings (strict=%s); data.js left as it was" % (len(errors), len(warnings), STRICT))
        sys.exit(1)
    for w in warnings:
        print("WARN " + w)

    # game fonts (Maiden Orange: Apache 2.0; PT Sans Narrow: SIL OFL 1.1), shipped with their licenses;
    # fonts.css carries the ?v= hashes (rule A-cache-bust) and is itself stamped in index.html
    fsrc, fdst = os.path.join(X, "assets", "fonts"), os.path.join(APP, "assets", "fonts")
    os.makedirs(fdst, exist_ok=True)
    faces = []
    for fam_name, fn in (("HMD Title", "maidenorange-regular.ttf"), ("HMD Narrow", "ptsansnarrow-bold.ttf")):
        src = os.path.join(fsrc, fn)
        if not os.path.exists(src):
            errors.append("font missing " + src)
            continue
        buf = open(src, "rb").read()
        open(os.path.join(fdst, fn), "wb").write(buf)
        faces.append('@font-face { font-family: "%s"; src: url("assets/fonts/%s?v=%s") format("truetype"); '
                     'font-display: swap; }' % (fam_name, fn, hashlib.md5(buf).hexdigest()[:8]))
    for lic in ("maidenorange-license.txt", "ptsansnarrow-license.txt"):
        src = os.path.join(fsrc, lic)
        if os.path.exists(src):
            open(os.path.join(fdst, lic), "wb").write(open(src, "rb").read())
        else:
            errors.append("font license missing " + src)
    # interactions (extract tools/interactions.py, user 2026-11-30): what each effect produces / consumes, placed in
    # Category > Family > leaf. tree = [[category, [[family, [produced leaves], [consumed leaves]], ...]], ...];
    # fx = effect key -> [[0 produces | 1 consumes, category, family, leaf, party, linked, [sides]], ...], one row per
    # direction and leaf (the first row's party; sides = every row's side: self / ally / enemy / run / none); linked = 1 when a shipped link (direct, or either end of a two-step one) runs through that leaf of this effect
    IX = json.load(open(os.path.join(X, "data", "interactions.json"), encoding="utf-8"))
    shipped = {"dude:" + d["t"] for d in dudes} | {"relic:" + r["id"] for r in relics} | \
              {p + ":" + x["id"] for p, xs in (("trinket", trinkets), ("food", food), ("foodstat", foodstats)) for x in xs}
    ix_live = set()
    for l in syn["links"]:
        if l["ch"] in kept and unit[l["from"]] != unit[l["to"]]:
            ix_live |= {(l["from"], 0, l["via"]), (l["to"], 1, l["ch"])}
    for l in syn.get("links2", []):
        if l["ch"] in kept:
            ix_live |= {(l["from"], 0, l["via"]), (l["mid"], 0, l["ch"]), (l["to"], 1, l["ch"])}
    ix_fx = {}
    for k, rows in IX["effects"].items():
        if k not in shipped:
            continue
        seen = {}
        for r in rows:
            d = int(r["dir"] == "consumes")
            leaf = CH_SHORT.get(r["leaf"], r["leaf"])   # codex short names, as on the links (Temp Health)
            row = seen.setdefault((d, r["category"], r["family"], leaf), [r["party"], int((k, d, leaf) in ix_live), []])
            if (r["side"] or "none") not in row[2]:
                row[2].append(r["side"] or "none")
        if seen:
            ix_fx[k] = [[*key, *v] for key, v in seen.items()]
    short = lambda ls: [CH_SHORT.get(l, l) for l in ls]
    ix = {"tree": [[c["category"], [[f["family"], short(f["produces"]), short(f["consumes"])] for f in c["families"]]]
                   for c in IX["tree"]], "fx": ix_fx}
    if errors:
        print("\n".join("ERROR " + m for m in errors))
        sys.exit(1)
    with open(os.path.join(APP, "fonts.css"), "w", encoding="utf-8", newline="\n") as f:
        f.write("/* generated by tools/build_data.py: game fonts, licenses in assets/fonts */\n" + "\n".join(faces) + "\n")

    # the v4 facets (fx), their via / cvia channel maps, facet names and channel member lists stay build-side only:
    # the codex shows and links interactions (user 2026-12-01); chans ship their rarity
    for xs in (dudes, relics, trinkets, food, foodstats):
        for x in xs:
            x.pop("fx", None)
    chans = [{k: v for k, v in c.items() if k not in ("prov", "use")} for c in chans]
    data = {"families": fams, "pools": pools, "dudes": dudes, "relics": relics, "trinkets": trinkets, "food": food, "foodstats": foodstats, "enemies": enemies, "traits": traits, "gloss": gloss, "refs": refs, "syn": edges,
            "chans": chans, "ix": ix, "links": links_of, "pairs": {"keys": keys, "names": names, "p": [[*p[:7], list(p[7]), list(p[8])] + ([p[9], p[10]] if p[10] >= 0 else [p[9]] if p[9] else []) for p in pairs], "p2": [list(p[:6]) + ([p[6]] if p[6] else []) for p in pairs2], "gsrc": gsrc}}
    with open(os.path.join(APP, "data.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.HMD = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")

    # drop icons no longer used
    keep = {s + ".webp" for s in used}
    for fn in os.listdir(OUT_ICONS):
        if fn not in keep:
            os.remove(os.path.join(OUT_ICONS, fn))
    urls = sorted(used.values())
    with open(os.path.join(APP, "precache-list.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"v": hashlib.md5("".join(urls).encode()).hexdigest()[:8], "urls": urls}, f, indent=0)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(APP), "tools", "app", "stamp_cache.py"), APP], check=True)
    print("built: %d dudes, %d relics, %d families, %d icons (%d KB)" % (
        len(dudes), len(relics), len(fams), len(used),
        sum(os.path.getsize(os.path.join(OUT_ICONS, s + ".webp")) for s in used) // 1024))


if __name__ == "__main__":
    main()
