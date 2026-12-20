"""Build the finale: the way down to the Ancient City, the deck, and the Threshold check.

Run with the game open in hwseed (rerun-safe):
    python build/arena.py shaft    Meridian survey shaft: a spiral stair from the surface to deck level
    python build/arena.py deck     bridge, deck with the marked Threshold footprint, supports, signs
                                   G-33 to G-36, echo shard chest, nearby shriekers made harmless
    python build/arena.py gen      datapack functions: the Threshold check (from the Ribcage in
                                   docs/01-story-bible.md), positions, the sculk recede
    python build/arena.py all
    python build/arena.py test_frame   debug: build a correct Ribcage on the footprint (creative test)
    python build/arena.py clear_frame  debug: remove it again
"""

import argparse
import random
import re

import hwconfig
import hwgdmc as gd
import hwbuild as hb
from plan import Plan, ROTATION

CFG = hwconfig.load()
AC = CFG["locations"]["ancient_city"]
SEED = AC["rng_seed"]
BY = "build/arena.py"
DECK_Y = AC["platform"]["box"]["min"][1]                             # top surface of the deck (-36)
TCX, TBY, TZ = AC["threshold"]["base_center"]                        # bottom-centre of the Ribcage


# ---------------------------------------------------------------- the Ribcage, from the bible

def ribcage() -> list[str]:
    """The 13 rows of the frame pattern, top row first, from the story bible's code block."""
    text = (hwconfig.REPO / "docs" / "01-story-bible.md").read_text(encoding="utf-8")
    block = re.search(r"\*\*Frame pattern: the Ribcage\.\*\*.*?```text\n(.*?)```", text, re.S).group(1)
    rows = [r.replace(" ", "") for r in block.splitlines() if r.strip() and set(r.replace(" ", "")) <= set(".OEKU")]
    if len(rows) != 13 or any(len(r) != 7 for r in rows):
        raise SystemExit("The Ribcage in the story bible is not 13 rows of 7.")
    return rows


def cells():
    """(x, y, z, kind) for every frame cell; kind is O, E, K, U, or '.' for the opening inside."""
    out = []
    for r, row in enumerate(ribcage()):
        y = TBY + 12 - r
        solid = [c for c, ch in enumerate(row) if ch != "."]
        for c, ch in enumerate(row):
            x = TCX - 3 + c
            if ch != ".":
                out.append((x, y, TZ, ch))
            elif len(solid) >= 2 and solid[0] < c < solid[-1]:
                out.append((x, y, TZ, "."))
    return out


BLOCK = {"O": "minecraft:crying_obsidian", "E": "minecraft:crying_obsidian", "K": "minecraft:sculk_catalyst",
         "U": "#hewatches:threshold_copper", ".": "#hewatches:open"}
NAME = {"O": "crying obsidian", "E": "crying obsidian + echo shard in a frame", "K": "sculk catalyst",
        "U": "copper block", ".": "open (air)"}


def frame_sel(x, y, z) -> str:
    return (f"@e[type=#hewatches:frames,x={x},y={y},z={z - 1},dx=0,dy=0,dz=2,"
            f"nbt={{Item:{{id:\"minecraft:echo_shard\"}}}},limit=1]")


# ---------------------------------------------------------------- shaft

def ring16(cx, cz):
    out = []
    perim = [(cx + dx, cz + 2) for dx in (0, -1, -2)] + [(cx - 2, cz + dz) for dz in (1, 0, -1, -2)] \
        + [(cx + dx, cz - 2) for dx in (-1, 0, 1, 2)] + [(cx + 2, cz + dz) for dz in (-1, 0, 1, 2)] \
        + [(cx + 1, cz + 2)]
    for p in perim:
        if p not in out:
            out.append(p)
    return out                                                       # 16 cells


DIRV = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}


def shaft_top() -> int:
    cx, cz = AC["shaft"]["center"]
    g = hb.Ground("shaft", cx - 6, cz - 6, cx + 6, cz + 6, ylo=90, yhi=140)
    return g.median(cx - 3, cz - 3, cx + 3, cz + 3)


def shaft_exit():
    """Where she leaves the landing: an east-side ring cell she can stand in (the steps above it
    are 3+ blocks up), and the wall cell east of it that opens toward the deck."""
    cx, cz = AC["shaft"]["center"]
    rg = ring16(cx, cz)
    n = shaft_top() - DECK_Y                                         # the last step lands on the deck level
    for z in (cz, cz - 1, cz + 1, cz - 2, cz + 2):
        k = (rg.index((cx + 2, z)) - n) % 16
        if 1 <= k <= 13:
            return (cx + 2, z), (cx + 3, z), (1, 0)
    raise SystemExit("No east-side exit with headroom (should not happen).")


def shaft_door():
    """((x, z) of the south-side ring cell, step y) where a door meets the ground outside."""
    cx, cz = AC["shaft"]["center"]
    rg = ring16(cx, cz)
    top = shaft_top()
    g = hb.Ground("shaft", cx - 6, cz - 6, cx + 6, cz + 6, ylo=90, yhi=140)
    outside = g.median(cx - 2, cz + 4, cx + 2, cz + 5)
    best = None
    for i in range(0, top - DECK_Y):
        x, z = rg[i % 16]
        if z == cz + 2 and abs((top - i) - outside) <= 1 and (best is None or abs(top - i - outside) <
                                                                abs(top - best[1] - outside)):
            best = ((x, z), i)
    return ((best[0]), top - best[1]) if best else None


def step_shaft() -> None:
    cx, cz = AC["shaft"]["center"]
    top = shaft_top()
    rg = ring16(cx, cz)
    rng = random.Random(SEED + 1)
    plan = Plan()
    walls = [(x, z) for x in range(cx - 3, cx + 4) for z in range(cz - 3, cz + 4)
             if max(abs(x - cx), abs(z - cz)) == 3]
    core = [(x, z) for x in range(cx - 1, cx + 2) for z in range(cz - 1, cz + 2)]
    for y in range(DECK_Y, top + 4):
        for x, z in walls:
            if y <= top:
                plan.set(x, y, z, "deepslate_bricks" if rng.random() < 0.8 else "cracked_deepslate_bricks")
            elif y <= top + 1:
                plan.set(x, y, z, "deepslate_brick_wall" if rng.random() < 0.7 else "air")
            else:
                plan.set(x, y, z, "air")
        for x, z in rg:
            plan.set(x, y, z, "air")
        for x, z in core:
            plan.set(x, y, z, "polished_deepslate" if y <= top + 1 else "air")
            if y <= top and (top - y) % 12 == 6 and (x, z) != (cx, cz):
                plan.set(x, y, z, "verdant_froglight", {"axis": "y"})
    for x, z in rg:                                                  # the landing at the bottom
        plan.set(x, DECK_Y, z, "polished_deepslate")
    n = top - DECK_Y
    for i in range(n + 1):
        x, z = rg[i % 16]
        y = top - i
        if i == 0 or i == n:
            plan.set(x, y, z, "polished_deepslate")
            continue
        px, pz = rg[(i - 1) % 16]
        plan.set(x, y, z, "deepslate_tile_stairs", {"facing": DIRV[(px - x, pz - z)], "half": "bottom",
                                                    "shape": "straight", "waterlogged": False})
    # Way in: a door in the south wall, at the step level with the ground outside (the shaft
    # stands at the foot of a hill, so its top is well above the trail). A copper headframe on top.
    door = shaft_door()
    if door:
        (dx, dz), dy = door
        plan.set(dx, dy, dz + 1, "polished_deepslate")
        plan.fill(dx, dy + 1, dz + 1, dx, dy + 3, dz + 1, "air")
        plan.set(dx, dy, dz + 2, "polished_deepslate")
        plan.fill(dx, dy + 1, dz + 2, dx, dy + 3, dz + 2, "air")
        plan.set(dx - 1, dy + 3, dz + 2, "lantern", {"hanging": False, "waterlogged": False})
        plan.set(dx - 1, dy + 2, dz + 2, "waxed_oxidized_cut_copper")
        plan.fill(dx - 1, dy + 1, dz + 2, dx - 1, dy + 1, dz + 2, "waxed_oxidized_cut_copper")
    sx, sz = rg[0]
    for x, z in ((cx - 3, cz - 3), (cx + 3, cz - 3), (cx - 3, cz + 3), (cx + 3, cz + 3)):
        plan.fill(x, top + 1, z, x, top + 4, z, "waxed_oxidized_cut_copper")
    for x in range(cx - 3, cx + 4):
        plan.set(x, top + 5, cz - 3, "waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": False})
        plan.set(x, top + 5, cz + 3, "waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": False})
    # Way out at the bottom.
    _, (ex, ez), _ = shaft_exit()
    plan.fill(ex, DECK_Y + 1, ez, ex, DECK_Y + 2, ez, "air")
    plan.set(ex, DECK_Y, ez, "polished_deepslate")
    errs = plan.place()
    print(f"  shaft: {n} steps from y {top} down to {DECK_Y + 1}, exit at {ex} {ez}; errors {errs}.")


# ---------------------------------------------------------------- deck

def column_floor(x, z, below) -> int:
    col = gd.read_blocks(x, -64, z, x, below, z, state=False)
    ys = [y for (_, y, _), b in col.items() if b["id"] not in ("minecraft:air", "minecraft:cave_air")]
    return max(ys) if ys else -64


def step_deck() -> None:
    rng = random.Random(SEED + 2)
    plan = Plan()
    (dx1, _, dz1), (dx2, _, dz2) = AC["platform"]["box"]["min"], AC["platform"]["box"]["max"]
    _, (ex, ez), (ox, oz) = shaft_exit()
    # Bridge: from the shaft's exit to the deck's north-west corner, 3 wide.
    path = []
    x, z = ex + ox, ez + oz
    tx, tz = dx1 - 1, min(max(ez, dz1 + 1), dz2 - 1)
    while (x, z) != (tx, tz):
        path.append((x, z))
        if x != tx:
            x += 1 if tx > x else -1
        else:
            z += 1 if tz > z else -1
    path.append((tx, tz))
    for i, (x, z) in enumerate(path):
        for ax in (-1, 0, 1):
            for az in (-1, 0, 1):
                bx, bz = x + ax, z + az
                plan.fill(bx, DECK_Y + 1, bz, bx, DECK_Y + 3, bz, "air")
                if plan.get(bx, DECK_Y, bz) == "":
                    plan.set(bx, DECK_Y, bz, "deepslate_tiles" if rng.random() < 0.7 else "cracked_deepslate_tiles")
        if i % 6 == 3:                                               # supports
            for y in range(column_floor(x, z, DECK_Y - 1) + 1, DECK_Y):
                plan.set(x, y, z, "deepslate_brick_wall")
    # Deck: new floor level with the frame's base, sculk creeping onto it.
    for x in range(dx1, dx2 + 1):
        for z in range(dz1, dz2 + 1):
            c = random.Random(f"deck {x},{z}")
            plan.fill(x, DECK_Y + 1, z, x, DECK_Y + 3, z, "air")
            plan.set(x, DECK_Y, z, "sculk" if c.random() < 0.18 else
                     ("polished_deepslate" if c.random() < 0.6 else "deepslate_tiles"))
            if (x in (dx1, dx2) or z == dz2) and c.random() < 0.55:
                plan.set(x, DECK_Y + 1, z, "deepslate_tile_wall")
    for x, z in ((dx1, dz1), (dx2, dz1), (dx1, dz2), (dx2, dz2), ((dx1 + dx2) // 2, dz2), (dx1, (dz1 + dz2) // 2),
                 (dx2, (dz1 + dz2) // 2), ((dx1 + dx2) // 2, (dz1 + dz2) // 2)):
        for y in range(column_floor(x, z, DECK_Y - 1) + 1, DECK_Y):
            plan.set(x, y, z, "deepslate_bricks")
    # The opening in the deck rail where the bridge arrives.
    for az in (-1, 0, 1):
        plan.set(dx1, DECK_Y + 1, tz + az, "air")
    # The footprint: where the copper row stands, the deck is chiseled copper.
    for x in range(TCX - 3, TCX + 4):
        plan.set(x, DECK_Y, TZ, "waxed_oxidized_chiseled_copper")
    # Signs.
    sign = lambda doc, x, z, rot: plan.set(x, DECK_Y + 1, z, "dark_oak_sign",
                                           {"rotation": ROTATION[rot], "waterlogged": False}, hb.sign_data(doc))
    sx, sz = path[1]
    sign("G-33", sx, sz - 1, "south")                               # beside the bridge, at the city's edge
    for doc, (x, z) in AC["signs"].items():
        if doc == "G-34":
            x, z = path[len(path) // 2]
            z -= 1
        sign(doc, x, z, "south")
    # Echo shards in a chest on the frame ledge.
    cx, cy, cz = AC["echo_chest"]
    plan.set(cx, cy, cz, "chest", {"facing": "south", "type": "single", "waterlogged": False},
             hb.chest_data([hb.item("echo_shard", 3), hb.item("candle", 2), hb.item("sculk", 6),
                            hb.item("amethyst_shard", 4)]))
    errs = plan.place()
    # Shriekers near the Threshold become plain sculk, so no stray Warden can break the finale.
    r = AC["shrieker_clear_radius"]
    blocks = gd.read_blocks(TCX - r, -60, TZ - r, TCX + r, -15, TZ + r, state=False)
    gone = [{"x": x, "y": y, "z": z, "id": "minecraft:sculk"} for (x, y, z), b in blocks.items()
            if b["id"] == "minecraft:sculk_shrieker" and (x - TCX) ** 2 + (z - TZ) ** 2 <= r * r]
    gd.put_blocks(gone)
    print(f"  deck: bridge of {len(path)} steps, deck with the copper footprint, signs G-33 to G-36, echo chest;"
          f" {len(gone)} shriekers made harmless; errors {errs}.")


# ---------------------------------------------------------------- datapack

def step_gen() -> None:
    cs = cells()
    conds = []
    for x, y, z, k in cs:
        conds.append(f"if block {x} {y} {z} {BLOCK[k]}")
        if k == "E":
            conds.append(f"if entity {frame_sel(x, y, z)}")
    hb.write_function("threshold/gen/is_complete.mcfunction", [
        "# Returns 1 when the Ribcage stands correctly on the footprint (pattern from docs/01-story-bible.md).",
        f"execute in minecraft:overworld {' '.join(conds)} run return 1",
        "return 0"], BY)
    explain = ["# Lists every cell of the Ribcage that is wrong (debug, and the hint guide's last resort)."]
    for x, y, z, k in cs:
        row = TBY + 12 - y + 1
        col = x - (TCX - 3) + 1
        msg = (f'tellraw @s [{{text:"[hw] ",color:"dark_aqua"}},{{text:"row {row} from the top, column {col}: '
               f'needs {NAME[k]} at {x} {y} {z}",color:"gray"}}]')
        explain.append(f"execute in minecraft:overworld unless block {x} {y} {z} {BLOCK[k]} run {msg}")
        if k == "E":
            explain.append(f"execute in minecraft:overworld unless entity {frame_sel(x, y, z)} run {msg}")
    hb.write_function("threshold/gen/explain.mcfunction", explain, BY)
    # A correct frame, for testing (debug/threshold_build) and its removal.
    build, clear = ["# Debug: build a correct Ribcage on the footprint."], ["# Debug: remove the test Ribcage."]
    for x, y, z, k in cs:
        b = {"O": "crying_obsidian", "E": "crying_obsidian", "K": "sculk_catalyst", "U": "waxed_copper_block",
             ".": "air"}[k]
        build.append(f"setblock {x} {y} {z} minecraft:{b}")
        clear.append(f"setblock {x} {y} {z} minecraft:air")
        if k == "E":
            build.append(f"summon minecraft:item_frame {x}.5 {y}.5 {z + 1}.03125 {{Facing:3b,Item:{{id:\"minecraft:echo_shard\",count:1}},Tags:[\"hw_test_frame\"]}}")
    clear.append("kill @e[type=minecraft:item_frame,tag=hw_test_frame]")
    hb.write_function("threshold/gen/test_build.mcfunction", build, BY)
    hb.write_function("threshold/gen/test_clear.mcfunction", clear, BY)
    # Positions used by the finale.
    sx, sy, sz = AC["azrael_start"]
    rx, ry, rz = AC["respawn"]
    inner = [(x, y, z) for x, y, z, k in cs if k == "."]
    ys = [y for _, y, _ in inner]
    hb.write_function("threshold/gen/at_center.mcfunction", [
        "# Run a function at the middle of the Threshold's opening. Macro: {f:\"...\"}",
        f"$execute in minecraft:overworld positioned {TCX}.5 {(min(ys) + max(ys)) // 2} {TZ}.5 run function $(f)"], BY)
    hb.write_function("threshold/gen/at_start.mcfunction", [
        "# Run a function where Azrael steps out of the ancient frame. Macro: {f:\"...\"}",
        f"$execute in minecraft:overworld positioned {sx}.5 {sy} {sz}.5 run function $(f)"], BY)
    hb.write_function("threshold/gen/effects.mcfunction", [
        "# Portal effects in the opening while the frame is complete (every 10 ticks).",
        f"particle minecraft:sculk_soul {TCX}.5 {(min(ys) + max(ys)) / 2 + 0.5} {TZ}.5 1.2 3.5 0.1 0.01 6 force",
        f"particle minecraft:reverse_portal {TCX}.5 {(min(ys) + max(ys)) / 2 + 0.5} {TZ}.5 1.2 3.5 0.1 0.02 12 force"],
        BY)
    hb.write_function("threshold/gen/near.mcfunction", [
        "# 1 when the running player is within 40 blocks of the Threshold (cheap gate for the checks).",
        f"execute in minecraft:overworld positioned {TCX} {TBY} {TZ} if entity @s[distance=..40] run return 1",
        "return 0"], BY)
    hb.write_function("threshold/gen/compass_near.mcfunction", [
        "# 1 when Subject 12's Compass is brought to the door: held within 5 blocks,",
        "# or set in an item frame / dropped within 4 blocks of the opening.",
        f"execute in minecraft:overworld positioned {TCX}.5 {TBY + 6} {TZ}.5 as @a[distance=..7] "
        "if items entity @s weapon.* minecraft:recovery_compass[minecraft:custom_data~{hw_compass:1b}] run return 1",
        f"execute in minecraft:overworld positioned {TCX}.5 {TBY + 6} {TZ}.5 "
        "if entity @a[gamemode=!spectator,distance=..12] if entity @e[type=#hewatches:frames,distance=..7,nbt={Item:{components:{\"minecraft:custom_data\":{hw_compass:1b}}}}] run return 1",
        f"execute in minecraft:overworld positioned {TCX}.5 {TBY + 6} {TZ}.5 "
        "if entity @a[gamemode=!spectator,distance=..12] if entity @e[type=minecraft:item,distance=..7,nbt={Item:{components:{\"minecraft:custom_data\":{hw_compass:1b}}}}] run return 1",
        "return 0"], BY)
    hb.write_function("story/gen/respawn_city.mcfunction", [
        f"spawnpoint @a {rx} {ry} {rz}"], BY)
    hb.write_function("story/gen/deck_zone.mcfunction", [
        "# 1 when the running player stands on the deck or the bridge's end.",
        f"execute in minecraft:overworld if entity @s[x={AC['platform']['box']['min'][0]},y={DECK_Y},"
        f"z={AC['platform']['box']['min'][2]},dx={AC['platform']['box']['max'][0] - AC['platform']['box']['min'][0]},"
        f"dy=8,dz={AC['platform']['box']['max'][2] - AC['platform']['box']['min'][2]}] run return 1",
        "return 0"], BY)
    # The Release: the sculk recedes from the city in rings, centre outward.
    R = AC["recede_radius"]
    steps = []
    for i, r in enumerate(range(8, R + 1, 8)):
        lines = [f"# Sculk recede, ring {i + 1} (radius {r})."]
        for x0 in range(TCX - r, TCX + r + 1, 16):
            for z0 in range(TZ - r, TZ + r + 1, 16):
                x1, z1 = min(x0 + 15, TCX + r), min(z0 + 15, TZ + r)
                lines.append(f"fill {x0} -58 {z0} {x1} -20 {z1} minecraft:deepslate replace minecraft:sculk")
                lines.append(f"fill {x0} -58 {z0} {x1} -20 {z1} minecraft:air replace minecraft:sculk_vein")
        steps.append(lines)
        hb.write_function(f"finale/gen/recede_{i + 1}.mcfunction", lines, BY)
    hb.write_function("finale/gen/recede.mcfunction", [
        "# The Release: schedule the rings, one a second."] +
        [f"schedule function hewatches:finale/gen/recede_{i + 1} {i + 1}s" for i in range(len(steps))], BY)
    print(f"  gen: Threshold check of {len(cs)} cells ({sum(k == 'E' for *_, k in cs)} echo frames),"
          f" explain, test build, positions, {len(steps)} recede rings.")


def run_function_file(name):
    for line in (hb.FUNC_DIR / name).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            gd.command(line)


STEPS = {"shaft": step_shaft, "deck": step_deck, "gen": step_gen}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=list(STEPS) + ["all", "test_frame", "clear_frame"])
    a = ap.parse_args()
    cx, cz = AC["shaft"]["center"]
    hb.forceload(cx - 8, cz - 8, -3420, -330)
    try:
        if a.step == "test_frame":
            run_function_file("threshold/gen/test_build.mcfunction")
        elif a.step == "clear_frame":
            run_function_file("threshold/gen/test_clear.mcfunction")
        else:
            for name in (STEPS if a.step == "all" else [a.step]):
                print(f" {name}")
                STEPS[name]()
    finally:
        hb.forceload(cx - 8, cz - 8, -3420, -330, on=False)
    print("Done.")


if __name__ == "__main__":
    main()
