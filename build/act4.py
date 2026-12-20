"""Build the Act 4 field sites: the three staged ruined portals and Marrow's outpost.

Each portal holds exactly 7 crying obsidian (3 x 7 = 21; the Ribcage needs 18). Crying
obsidian only drops to a diamond or netherite pickaxe: the fallback chest at the camp has one.

Run with the game open in hwseed (rerun-safe; ground cached in build/data/<site>_ground.json):
    python build/act4.py portals   portals 1 and 3 from scratch, portal 2 (natural) restocked
    python build/act4.py outpost   Marrow's outpost with M-06
    python build/act4.py gen       datapack functions: corrupted mobs at each site
    python build/act4.py all
"""

import argparse
import random

import hwconfig
import hwgdmc as gd
import hwbuild as hb
from commune import clear_trees
from plan import Plan

CFG = hwconfig.load()
LOCS = CFG["locations"]
BY = "build/act4.py"
CRYING = 7


def bounds(loc):
    (x1, _, z1), (x2, _, z2) = loc["bounds"]["min"], loc["bounds"]["max"]
    return x1, z1, x2, z2


def ruin_ground(plan, g, rng, ox, oz, r):
    """Netherrack and magma spill around a portal, the way the game's ruined portals look."""
    for x in range(ox - r, ox + r + 1):
        for z in range(oz - r, oz + r + 1):
            d = ((x - ox) ** 2 + (z - oz) ** 2) ** 0.5
            c = random.Random(f"spill {x},{z}")
            if (x, z) in g.t and c.random() < 1.0 - d / (r + 1):
                plan.fill(x, g(x, z) + 1, z, x, g(x, z) + 2, z, "air")
                plan.set(x, g(x, z), z, "magma_block" if c.random() < 0.12 else "netherrack")


def build_new_portal(name: str) -> None:
    loc = LOCS[name]
    ox, _, oz = loc["origin"]
    x1, z1, x2, z2 = bounds(loc)
    clear_trees([(ox - 8, oz - 8, ox + 8, oz + 8)], name)
    g = hb.Ground(name, x1, z1, x2, z2)
    rng = random.Random(loc["rng_seed"])
    plan = Plan()
    ruin_ground(plan, g, rng, ox, oz, 6)
    b = g.median(ox - 2, oz - 1, ox + 3, oz + 1)
    for x in range(ox - 2, ox + 4):                                   # a level base
        for y in range(g(x, oz) + 1, b + 1):
            plan.set(x, y, oz, "netherrack")
    # Frame: 4 wide, 5 tall, in the plane z = oz. Broken: the top right corner fell.
    frame = [(x, y) for x in range(ox - 1, ox + 3) for y in range(b + 1, b + 6)
             if x in (ox - 1, ox + 2) or y in (b + 1, b + 5)]
    fallen = {(ox + 2, b + 5), (ox + 1, b + 5), (ox + 2, b + 4)}
    standing = [p for p in frame if p not in fallen]
    crying = set(rng.sample(standing, 5))
    for x in range(ox - 2, ox + 4):
        plan.fill(x, b + 1, oz, x, b + 7, oz, "air")
    for x, y in standing:
        plan.set(x, y, oz, "crying_obsidian" if (x, y) in crying else "obsidian")
    # Rubble: the fallen corner on the ground, two of it still weeping.
    rubble = [(ox + 3, oz + 1), (ox + 4, oz + 2), (ox + 3, oz + 2), (ox + 2, oz + 3)]
    for i, (x, z) in enumerate(rubble):
        plan.set(x, g(x, z) + 1, z, "crying_obsidian" if i < CRYING - 5 else "obsidian")
    gx, gz = ox - 3, oz + 2
    plan.set(gx, g(gx, gz) + 1, gz, "gold_block")
    cx, cz = ox - 2, oz - 2
    plan.set(cx, g(cx, cz) + 1, cz, "chest", {"facing": "south", "type": "single", "waterlogged": False},
             '{LootTable:"minecraft:chests/ruined_portal",LootTableSeed:%dL}' % loc["rng_seed"])
    errs = plan.place()
    print(f"  {name}: broken portal, {CRYING} crying obsidian (5 in the frame, 2 fallen), loot chest; errors {errs}.")


def restock_portal_2() -> None:
    loc = LOCS["ruined_portal_2"]
    x1, z1, x2, z2 = bounds(loc)
    (_, y1, _), (_, y2, _) = loc["bounds"]["min"], loc["bounds"]["max"]
    blocks = gd.read_blocks(x1, y1, z1, x2, y2, z2, state=False)
    crying = sorted(p for p, b in blocks.items() if b["id"] == "minecraft:crying_obsidian")
    obsidian = sorted(p for p, b in blocks.items() if b["id"] == "minecraft:obsidian")
    need = CRYING - len(crying)
    rng = random.Random(loc["rng_seed"])
    out = []
    if need > 0:
        for x, y, z in rng.sample(obsidian, min(need, len(obsidian))):
            out.append({"x": x, "y": y, "z": z, "id": "minecraft:crying_obsidian"})
        need -= len(out)
        ox, oy, oz = loc["origin"]
        for i in range(max(0, need)):                                 # not enough obsidian: rubble
            x, z = ox + 2 + i, oz + 2
            h = gd.heightmap(x, z, x, z, "MOTION_BLOCKING_NO_LEAVES")(x, z)
            out.append({"x": x, "y": h, "z": z, "id": "minecraft:crying_obsidian"})
    gd.put_blocks(out)
    print(f"  ruined_portal_2: had {len(crying)} crying obsidian, converted {len(out)}; now {len(crying) + len(out)}.")


def step_portals() -> None:
    build_new_portal("ruined_portal_1")
    restock_portal_2()
    build_new_portal("ruined_portal_3")


def step_outpost() -> None:
    loc = LOCS["outpost"]
    ox, _, oz = loc["origin"]
    x1, z1, x2, z2 = bounds(loc)
    clear_trees([(x1, z1, x2, z2)], "outpost")
    g = hb.Ground("outpost", x1, z1, x2, z2)
    rng = random.Random(loc["rng_seed"])
    plan = Plan()
    hx1, hz1, hx2, hz2 = ox - 3, oz - 3, ox + 3, oz + 3
    b = g.median(hx1, hz1, hx2, hz2)
    for x in range(hx1 - 1, hx2 + 2):
        for z in range(hz1 - 1, hz2 + 2):
            plan.fill(x, b + 1, z, x, b + 8, z, "air")
    for x in range(hx1, hx2 + 1):
        for z in range(hz1, hz2 + 1):
            for y in range(g(x, z) + 1, b):
                plan.set(x, y, z, "cobblestone")
            plan.set(x, b, z, "spruce_planks" if rng.random() < 0.8 else "coarse_dirt")
            wall = x in (hx1, hx2) or z in (hz1, hz2)
            corner = x in (hx1, hx2) and z in (hz1, hz2)
            if wall:
                # Burned: the east half of the wall is charred and fallen (they burned what it touched).
                top = 4 if x < ox else rng.choice([1, 2, 2, 3])
                for dy in range(1, top + 1):
                    plan.set(x, b + dy, z, "stripped_spruce_log" if corner else
                             ("cobblestone" if dy == 1 else ("blackstone" if x >= ox else "spruce_planks")))
            if x < ox and rng.random() < 0.7:
                plan.set(x, b + 5, z, "spruce_slab", {"type": "bottom", "waterlogged": False})
    plan.fill(ox, b + 1, hz2, ox, b + 2, hz2, "air")                  # doorway, south
    plan.set(hx1, b + 2, oz, "glass_pane")
    plan.set(hx1 + 1, b + 1, hz1 + 1, "white_bed", {"facing": "north", "part": "head", "occupied": False})
    plan.set(hx1 + 1, b + 1, hz1 + 2, "white_bed", {"facing": "north", "part": "foot", "occupied": False})
    plan.set(ox - 1, b + 1, hz1 + 1, "spruce_slab", {"type": "top", "waterlogged": False})
    plan.set(ox - 1, b + 2, hz1 + 1, "candle", {"candles": 1, "lit": False, "waterlogged": False})
    block, state, data = hb.lectern_block("M-06", "south")
    plan.set(ox, b + 1, hz1 + 1, block, state, data)
    for x, z in ((ox + 1, oz + 1), (ox + 2, oz), (ox + 1, oz - 1)):
        plan.set(x, b, z, "netherrack" if rng.random() < 0.5 else "coal_block")   # old fire
    plan.set(ox + 2, b + 1, hz2 - 1, "campfire", {"lit": False, "signal_fire": False, "facing": "north",
                                                  "waterlogged": False})
    plan.set(hx1 + 1, b + 1, hz2 - 1, "chest", {"facing": "east", "type": "single", "waterlogged": False},
             hb.chest_data([hb.item("bread", 4), hb.item("torch", 12), hb.item("arrow", 16),
                            hb.item("iron_ingot", 4), hb.item("leather", 4)]))
    errs = plan.place()
    print(f"  outpost: burned hut with M-06, bed, cold fire, supply chest; errors {errs}.")


def step_gen() -> None:
    for name, mobs in (("ruined_portal_1", ["zombie", "zombie"]), ("ruined_portal_2", ["zombie", "skeleton", "zombie"]),
                       ("ruined_portal_3", ["skeleton", "zombie", "zombie"]), ("outpost", ["zombie", "skeleton"])):
        ox, oy, oz = LOCS[name]["origin"]
        lines = [f"# Light combat at {name}: corrupted dead rise around the site (fires once, from its zone)."]
        for m in mobs:
            lines.append(f"summon minecraft:{m} {ox} {oy + 1} {oz} {{Tags:[\"hw_corrupt\",\"hw_new\"],"
                         f"PersistenceRequired:1b}}")
        lines.append(f"spreadplayers {ox} {oz} 3 10 false @e[tag=hw_new]")
        lines.append("tag @e[tag=hw_new] remove hw_new")
        hb.write_function(f"act4/gen/mobs_{name}.mcfunction", lines, BY)
    print("  gen: wrote act4/gen/mobs_<site> for the three portals and the outpost.")


STEPS = {"portals": step_portals, "outpost": step_outpost, "gen": step_gen}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=list(STEPS) + ["all"])
    a = ap.parse_args()
    sites = ["ruined_portal_1", "ruined_portal_2", "ruined_portal_3", "outpost"]
    for s in sites:
        x1, z1, x2, z2 = bounds(LOCS[s])
        hb.forceload(x1 - 8, z1 - 8, x2 + 8, z2 + 8)
    try:
        for name in (STEPS if a.step == "all" else [a.step]):
            print(f" {name}")
            STEPS[name]()
    finally:
        for s in sites:
            x1, z1, x2, z2 = bounds(LOCS[s])
            hb.forceload(x1 - 8, z1 - 8, x2 + 8, z2 + 8, on=False)
    print("Done.")


if __name__ == "__main__":
    main()
