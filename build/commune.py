"""Build Harrow's Rest (Act 1), one step at a time, from locations.commune.layout.

Style (decided Dec 13): a mix. The Elders' buildings (chapel, elders' hall) are
stone; the homes, school and wall are wood. It quietly shows who holds power.

Run with the game open in hwseed. Every step is idempotent: rerunning it gives
the same result. Back up the world before a step's first run.
    python build/commune.py ground     clear trees, fill the lava pool, fence the pit

Steps still to come: wall, chapel, elders_hall, schoolhouse, wren_house,
burned, houses, graveyard, wheat, spawn_ruin, decay, lore.
"""

import argparse
import random
import subprocess
import sys

import hwconfig
import hwgdmc as gd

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


STEPS = {"ground": step_ground}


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
