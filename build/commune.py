"""Build Harrow's Rest (Act 1), one step at a time, from locations.commune.layout.

Style (decided Dec 13): a mix. The Elders' buildings (chapel, elders' hall) are
stone; the homes, school and wall are wood. It quietly shows who holds power.

Run with the game open in hwseed. Every step is idempotent: rerunning it gives
the same result. Back up the world before a step's first run.
    python build/commune.py ground     clear trees, fill the lava pool, fence the pit
    python build/commune.py wall       log palisade, three gates, G-05, G-08, G-16

Steps still to come: chapel, elders_hall, schoolhouse, wren_house,
burned, houses, graveyard, wheat, spawn_ruin, decay, lore.
"""

import argparse
import random
import subprocess
import sys

import hwconfig
import hwgdmc as gd
import lore

CFG = hwconfig.load()
COMMUNE = CFG["locations"]["commune"]
LAYOUT = COMMUNE["layout"]
SEED = COMMUNE["rng_seed"]
BLOCKOUT_SNAPSHOT = hwconfig.REPO / "build" / ".snapshots" / "commune_blockout.json"


def grow(box: dict, by: int) -> tuple[int, int, int, int]:
    (x1, z1), (x2, z2) = box["min"], box["max"]
    return x1 - by, z1 - by, x2 + by, z2 + by


def inside(x: int, z: int, rects) -> bool:
    return any(a <= x <= c and b <= z <= d for a, b, c, d in rects)


def check_world() -> None:
    (x, z) = LAYOUT["square"]["min"]
    if gd.heightmap(x, z, x, z)(x, z) < 60:
        sys.exit("This is not the hwseed world (the square's ground is too low). Open hwseed and retry.")


def remove_blockout() -> None:
    if BLOCKOUT_SNAPSHOT.exists():
        print("Removing the blockout first (restoring its original blocks)...")
        subprocess.run([sys.executable, str(hwconfig.REPO / "build" / "commune_blockout.py"), "--undo"], check=True)


# ---------------------------------------------------------------- ground

def clear_trees(rects: list[tuple[int, int, int, int]], label: str) -> None:
    """Remove every tree whose trunk stands in rects, with its leaves; leave other trees whole."""
    x1 = min(r[0] for r in rects) - 7; z1 = min(r[1] for r in rects) - 7
    x2 = max(r[2] for r in rects) + 7; z2 = max(r[3] for r in rects) + 7
    hm = gd.heightmap(x1, z1, x2, z2)
    ys = [hm(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
    y1, y2 = min(ys) - 3, max(ys) + 32
    blocks = gd.read_blocks(x1, y1, z1, x2, y2, z2)
    logs = {p for p, b in blocks.items() if gd.is_tree(b["id"]) and not b["id"].endswith("leaves")
            and not b["id"].endswith("vine")}
    gone = {p for p in logs if inside(p[0], p[2], rects)}
    kept = logs - gone
    kept_cols = {}
    for x, y, z in kept:
        kept_cols.setdefault((x, z), []).append(y)

    def near_kept(x, y, z, r=4):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                for ky in kept_cols.get((x + dx, z + dz), ()):
                    if abs(ky - y) <= r:
                        return True
        return False

    def near_gone(x, y, z, r=6):
        return any(abs(x - gx) <= r and abs(z - gz) <= r and abs(y - gy) <= r for gx, gy, gz in gone_list)

    gone_list = list(gone)
    for p, b in blocks.items():
        bid = b["id"]
        if bid.endswith("leaves") and b.get("state", {}).get("persistent") != "true":
            if (inside(p[0], p[2], rects) or near_gone(*p)) and not near_kept(*p):
                gone.add(p)
        elif bid.endswith("vine") or bid.endswith("bee_nest"):
            if inside(p[0], p[2], rects):
                gone.add(p)
    gd.put_blocks([{"x": x, "y": y, "z": z, "id": "minecraft:air"} for x, y, z in gone])
    print(f"  {label}: removed {len(gone)} tree blocks ({len(logs & gone)} trunk/wood).")


def fill_lava() -> None:
    (x1, z1), (x2, z2) = LAYOUT["fill_lava"]["min"], LAYOUT["fill_lava"]["max"]
    hm = gd.heightmap(x1 - 3, z1 - 3, x2 + 3, z2 + 3)
    rim = sorted(hm(x, z) for x in range(x1 - 3, x2 + 4) for z in range(z1 - 3, z2 + 4)
                 if not (x1 <= x <= x2 and z1 <= z <= z2))
    top = rim[len(rim) // 2] - 1  # the surrounding ground's top block
    blocks = gd.read_blocks(x1, top - 12, z1, x2, top + 4, z2)
    out = []
    fluid = ("lava", "water", "air", "cave_air", "obsidian", "magma_block")
    for (x, y, z), b in blocks.items():
        name = b["id"].split(":")[-1]
        if y <= top and name in fluid:
            out.append({"x": x, "y": y, "z": z, "id": "minecraft:grass_block" if y == top else
                        ("minecraft:dirt" if y >= top - 3 else "minecraft:stone")})
        elif y > top and name == "lava":
            out.append({"x": x, "y": y, "z": z, "id": "minecraft:air"})
    gd.put_blocks(out)
    left = sum(1 for b in gd.read_blocks(x1, top - 12, z1, x2, top + 4, z2).values() if "lava" in b["id"])
    print(f"  lava pool: filled {len(out)} blocks up to ground level (y {top}); lava left: {left}.")


def fence_pit() -> None:
    (x1, z1), (x2, z2) = LAYOUT["fence_pit"]["min"], LAYOUT["fence_pit"]["max"]
    hm = gd.heightmap(x1 - 4, z1 - 4, x2 + 4, z2 + 4)
    rim = []
    for x in range(x1 - 3, x2 + 4):
        for z in range(z1 - 3, z2 + 4):
            h = hm(x, z)
            drop = min(hm(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if h - drop >= 4:
                rim.append((x, h, z))
    rng = random.Random(SEED + 1)
    fence = [{"x": x, "y": y, "z": z, "id": "minecraft:spruce_fence"} for x, y, z in rim if rng.random() > 0.08]
    gd.put_blocks(fence, updates=True)
    print(f"  pit: spruce fence on {len(fence)} of {len(rim)} rim blocks (a few gaps, it's old).")


def step_ground() -> None:
    remove_blockout()
    wall = grow(LAYOUT["wall"], 3)
    rects = [wall, grow(LAYOUT["wheat"], 2), grow(LAYOUT["graveyard"], 2)]
    clear_trees(rects, "commune, wheat and graveyard")
    clear_trees([grow(LAYOUT["spawn_ruin"], 3)], "spawn ruin")
    fill_lava()
    fence_pit()

# ---------------------------------------------------------------- wall

WALL_MATERIALS = ("spruce_log", "dark_oak_log", "stripped_dark_oak_log", "blackstone",
                  "spruce_wall_sign", "spruce_planks")
NOT_GROUND = WALL_MATERIALS + ("air", "cave_air", "short_grass", "tall_grass", "fern", "large_fern", "bush",
                               "dandelion", "poppy", "azure_bluet", "oxeye_daisy", "cornflower", "red_tulip",
                               "orange_tulip", "white_tulip", "pink_tulip", "lily_of_the_valley", "spruce_fence",
                               "sweet_berry_bush", "firefly_bush", "leaf_litter", "wildflowers")


def wall_ring() -> list[tuple[int, int, str]]:
    """Every wall column as (x, z, side), side = the outward direction."""
    (x1, z1), (x2, z2) = LAYOUT["wall"]["min"], LAYOUT["wall"]["max"]
    ring = []
    for x in range(x1, x2 + 1):
        ring += [(x, z1, "north"), (x, z2, "south")]
    for z in range(z1 + 1, z2):
        ring += [(x1, z, "west"), (x2, z, "east")]
    return ring


def natural_ground(cols) -> tuple[dict, dict]:
    """Ground Y (top ground block) for each wall column, read from its untouched
    neighbours either side, so reruns agree whatever the wall step left there.
    Also returns the blocks read, to repair anything dug in by an earlier run."""
    ring = set(cols)
    xs = [c[0] for c in cols]; zs = [c[1] for c in cols]
    blocks = gd.read_blocks(min(xs) - 1, 70, min(zs) - 1, max(xs) + 1, 125, max(zs) + 1, state=False)
    top = {}
    for (x, y, z), b in blocks.items():
        name = b["id"].split(":")[-1]
        if not name.endswith("leaves") and name not in NOT_GROUND and y > top.get((x, z), -999):
            top[(x, z)] = y
    ground = {}
    for x, z in cols:
        nbrs = [top[n] for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if n not in ring and n in top]
        ground[(x, z)] = max(nbrs)
    return ground, blocks


def wall_sign(doc_id: str, x: int, y: int, z: int, facing: str) -> dict:
    return {"x": x, "y": y, "z": z, "id": "minecraft:spruce_wall_sign", "state": {"facing": facing},
            "data": lore.sign_nbt(lore.load(doc_id))}


def step_wall() -> None:
    rng = random.Random(SEED + 2)
    ring = wall_ring()
    ground, current = natural_ground([(x, z) for x, z, _ in ring])
    top = {}      # (x, z) -> highest wall Y at that column
    plan = {}     # (x, y, z) -> block dict (air included, so reruns clear old work)
    gate_cols = {}
    (wx1, wz1), (wx2, wz2) = LAYOUT["wall"]["min"], LAYOUT["wall"]["max"]
    lintel = {}
    for name, (gx, gz) in LAYOUT["gates"].items():
        along_x = gz in (wz1, wz2)
        cols = [((gx + d, gz) if along_x else (gx, gz + d)) for d in range(-2, 3)]
        lintel[name] = max(ground[c] for c in cols) + 5
        for d, c in zip(range(-2, 3), cols):
            gate_cols[c] = (name, d)

    breach = [(x, z) for x, z, s in ring if s == "north" and -3463 <= x <= -3455]
    scx, scz = LAYOUT["scorch_east_wall"]
    scorch = [(x, z) for x, z, s in ring if s == "east" and abs(z - scz) <= 6]

    for x, z, side in ring:
        g = ground[(x, z)]
        h = 4 + (1 if rng.random() < 0.35 else 0)          # logs above ground
        mat = lambda: "minecraft:spruce_log"
        if (x, z) in breach:                                # the gray came over the north wall
            h = rng.choice([0, 0, 1, 1, 2, 3])
        if (x, z) in scorch:                                # where they burned the gray (G-08)
            h = rng.choice([2, 3, 3, 4])
            mat = lambda: rng.choice(["minecraft:dark_oak_log", "minecraft:stripped_dark_oak_log",
                                      "minecraft:dark_oak_log", "minecraft:blackstone"])
        if (x, z) in gate_cols:
            name, d = gate_cols[(x, z)]
            h = 0 if abs(d) <= 1 else lintel[name] - g      # 3-wide opening, posts up to the lintel
        for y in range(g - 3, g + 1):                       # repair: wall blocks at or below ground
            cur = current.get((x, y, z), {}).get("id", "").split(":")[-1]
            if cur in WALL_MATERIALS or cur in ("air", "cave_air"):
                plan[(x, y, z)] = {"x": x, "y": y, "z": z,
                                   "id": "minecraft:grass_block" if y == g else "minecraft:dirt"}
        for y in range(g + 1, g + 10):                      # the wall stands on the ground (g)
            plan[(x, y, z)] = {"x": x, "y": y, "z": z, "id": mat() if y - g <= h else "minecraft:air"}
        top[(x, z)] = g + h

    signs = []
    for name, (gx, gz) in LAYOUT["gates"].items():          # lintel across each gate
        along_x = gz in (wz1, wz2)
        cols = [((gx + d, gz) if along_x else (gx, gz + d)) for d in range(-2, 3)]
        ly = lintel[name]
        for c in cols:
            plan[(c[0], ly, c[1])] = {"x": c[0], "y": ly, "z": c[1], "id": "minecraft:spruce_log",
                                      "state": {"axis": "x" if along_x else "z"}}
        if name == "south":                                 # G-05 hangs on the outside of the lintel
            signs.append(wall_sign("G-05", gx, ly, gz + 1, "south"))

    gx8 = LAYOUT["scorch_east_wall"][0]
    gz8 = LAYOUT["scorch_east_wall"][1]
    y8 = ground[(gx8, gz8)] + 2
    plan[(gx8, y8, gz8)] = {"x": gx8, "y": y8, "z": gz8, "id": "minecraft:dark_oak_log"}
    plan[(gx8, y8 - 1, gz8)] = {"x": gx8, "y": y8 - 1, "z": gz8, "id": "minecraft:dark_oak_log"}
    signs.append(wall_sign("G-08", gx8 - 1, y8, gz8, "west"))   # inside face, by the scorched logs

    x16, z16 = -3446, wz1                                   # G-16, inside the north wall, by the breach
    y16 = ground[(x16, z16)] + 2
    signs.append(wall_sign("G-16", x16, y16, z16 + 1, "south"))

    for s in signs:                                         # clear stray signs left above or below by earlier runs
        near = gd.read_blocks(s["x"], s["y"] - 6, s["z"], s["x"], s["y"] + 6, s["z"], state=False)
        for (x, y, z), blk in near.items():
            if y != s["y"] and blk["id"].endswith("_sign"):
                plan[(x, y, z)] = {"x": x, "y": y, "z": z, "id": "minecraft:air"}

    errs = gd.put_blocks(list(plan.values()))
    errs += gd.put_blocks(signs)
    print(f"  wall: {len(ring)} columns, gates {', '.join(LAYOUT['gates'])}, breach {len(breach)} columns on the north wall,"
          f" scorched {len(scorch)} on the east wall; signs G-05, G-08, G-16; errors {errs}.")


STEPS = {"ground": step_ground, "wall": step_wall}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=STEPS)
    args = ap.parse_args()
    check_world()
    print(f"Commune step: {args.step}")
    STEPS[args.step]()
    print("Done. Look in-game, then run the next step.")


if __name__ == "__main__":
    main()
