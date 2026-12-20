"""Build Harrow's Rest (Act 1), one step at a time, from locations.commune.layout.

Style (decided Dec 13): a mix. The Elders' buildings (chapel, elders' hall) are
stone; the homes, school and wall are wood. It quietly shows who holds power.

Run with the game open in hwseed. Every step is idempotent: rerunning it gives
the same result. Back up the world before a step's first run.
    python build/commune.py ground     clear trees, fill the lava pool, fence the pit
    python build/commune.py wall       log palisade, three gates, G-05, G-08, G-16
    python build/commune.py all        everything below, in order (rerun this after any change)
      buildings   chapel, elders' hall, schoolhouse, Wren's house, 4 houses, 3 burned; W-01..W-05, signs
      square      paving, well, G-06 board, paths (gates, doors, graveyard, wheat, spawn, north road), W-06
      road        G-17 to G-19 along the road north
      graveyard   fenced, 24 graves, the Mollers' row and G-14, one open grave
      wheat       untended wheat field and a scarecrow
      spawn_ruin  where she wakes, on the hilltop: bed, G-01 to G-04 (also clears the old ruin and the hill's trees)
      decay       sculk creeping in over the north breach; removes animals
      late        writes function commune/late_signs (G-13, G-15) for after the first Mimic sighting

Buildings and paths stand on the ground as it was read once, before they were built
(build/data/commune_ground.json, committed). Each building clears its own footprint
plus one block first, so run `all` rather than one step when several are touched.
"""

import argparse
import json
import random
import subprocess
import sys

import hwbuild as hb
import hwconfig
import hwgdmc as gd
import lore
from plan import Frame, Plan, ROTATION, gable_roof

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
    clear_trees([grow(LAYOUT["spawn_hill"], 0)], "spawn hill")
    fill_lava()
    fence_pit()

# ---------------------------------------------------------------- wall

WALL_MATERIALS = ("spruce_log", "dark_oak_log", "stripped_dark_oak_log", "blackstone",
                  "spruce_wall_sign", "spruce_planks")
NOT_GROUND = WALL_MATERIALS + ("air", "cave_air", "short_grass", "tall_grass", "fern", "large_fern", "bush",
                               "dandelion", "poppy", "azure_bluet", "oxeye_daisy", "cornflower", "red_tulip",
                               "orange_tulip", "white_tulip", "pink_tulip", "lily_of_the_valley", "spruce_fence",
                               "sweet_berry_bush", "firefly_bush", "leaf_litter", "wildflowers",
                               "sculk_vein", "cobweb", "dead_bush", "wheat")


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
    if GROUND_CACHE.exists():                               # once saved, the ground never moves
        ground = {c: tops()[c] for c in ground}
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


# ---------------------------------------------------------------- shared ground

GROUND_CACHE = hwconfig.REPO / "build" / "data" / "commune_ground.json"
GROUNDISH = ("grass_block", "dirt", "coarse_dirt", "podzol", "dirt_path", "rooted_dirt", "gravel", "sculk",
             "farmland", "mud", "moss_block", "stone", "andesite", "diorite", "granite", "sand",
             "cobblestone", "mossy_cobblestone")
_tops: dict = {}
_surface: dict = {}


def natural_top(x: int, z: int) -> int:
    """Top ground block in one column, ignoring trees, plants and our own blocks."""
    col = gd.read_blocks(x, 50, z, x, 160, z, state=False)
    ys = [y for (_, y, _), b in col.items() if b["id"].split(":")[-1] not in NOT_GROUND
          and not gd.is_tree(b["id"]) and not b["id"].endswith(("_sign", "lectern"))]
    return max(ys)


def area() -> tuple[int, int, int, int]:
    rects = [r for r in LAYOUT.values() if isinstance(r, dict) and "min" in r]
    rects += list(LAYOUT["burned"].values()) + list(LAYOUT["houses"].values())
    xs = [c for r in rects for c in (r["min"][0], r["max"][0])]
    zs = [c for r in rects for c in (r["min"][1], r["max"][1])]
    return min(xs) - 4, min(zs) - 4, max(xs) + 4, max(zs) + 4


def tops() -> dict:
    """Top ground block Y for every column of the commune, read once (after ground
    prep and the wall, before any building) and kept in build/data/commune_ground.json
    (committed). Every later step builds on these, so reruns always agree."""
    if _tops:
        return _tops
    if GROUND_CACHE.exists():
        raw = json.loads(GROUND_CACHE.read_text(encoding="utf-8"))
        _tops.update({tuple(int(n) for n in k.split(",")): v for k, v in raw.items()})
        extend_tops(grow(LAYOUT["spawn_ruin"], 4))
        return _tops
    print("  reading the ground once (saved to build/data/commune_ground.json)...")
    x1, z1, x2, z2 = area()
    hm = gd.heightmap(x1, z1, x2, z2)
    t = {(x, z): hm(x, z) - 1 for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}
    g, _ = natural_ground([(x, z) for x, z, _ in wall_ring()])     # the heightmap sees the wall, not the ground
    t.update(g)
    for x, z in LAYOUT["road_signs"].values():
        t[(x, z)] = natural_top(x, z)
    GROUND_CACHE.parent.mkdir(parents=True, exist_ok=True)
    GROUND_CACHE.write_text(json.dumps({f"{x},{z}": y for (x, z), y in sorted(t.items())}, separators=(",", ":")),
                            encoding="utf-8")
    _tops.update(t)
    return _tops


def extend_tops(rect: tuple[int, int, int, int]) -> None:
    """Add a region the cache does not cover yet (the spawn ruin moved to the hilltop, Dec 20):
    read its natural ground once, ignoring trees and plants, and save it with the rest."""
    x1, z1, x2, z2 = rect
    if all((x, z) in _tops for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)):
        return
    print(f"  reading the ground at {x1},{z1} to {x2},{z2} once (added to build/data/commune_ground.json)...")
    hm = gd.heightmap(x1, z1, x2, z2, "MOTION_BLOCKING_NO_LEAVES")
    hs = [hm(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
    new: dict = {}
    for (x, y, z), b in gd.read_blocks(x1, min(hs) - 12, z1, x2, max(hs) + 1, z2, state=False).items():
        if hb.is_ground(b["id"]) and y > new.get((x, z), -999):
            new[(x, z)] = y
    for c, y in new.items():
        _tops.setdefault(c, y)
    GROUND_CACHE.write_text(json.dumps({f"{x},{z}": y for (x, z), y in sorted(_tops.items())},
                                       separators=(",", ":")), encoding="utf-8")


def surface(x: int, z: int) -> str:
    """The block currently at the cached ground Y of a column (read in one go per run)."""
    if not _surface:
        t = tops()
        x1, z1, x2, z2 = area()
        ys = sorted(y for (x_, z_), y in t.items() if x1 <= x_ <= x2 and z1 <= z_ <= z2)
        lo, hi = ys[len(ys) // 20], ys[-1]                           # skip the pit floor
        blocks = gd.read_blocks(x1, lo, z1, x2, hi, z2, state=False)
        for (bx, by, bz), b in blocks.items():
            if t.get((bx, bz)) == by:
                _surface[(bx, bz)] = b["id"].split(":")[-1]
    return _surface.get((x, z), "")


def cols(rect):
    if isinstance(rect, dict):
        (x1, z1), (x2, z2) = rect["min"], rect["max"]
    else:
        x1, z1, x2, z2 = rect
    return [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]


def base_of(rect) -> int:
    t = tops()
    ys = sorted(t[c] for c in cols(rect))
    return ys[len(ys) // 2]


def footprints() -> list[tuple[int, int, int, int]]:
    rects = [LAYOUT[k] for k in ("chapel", "elders_hall", "schoolhouse", "wren_house")]
    rects += list(LAYOUT["burned"].values()) + list(LAYOUT["houses"].values())
    return [(r["min"][0], r["min"][1], r["max"][0], r["max"][1]) for r in rects]


def pick(rng, table):
    total = sum(w for _, w in table)
    r = rng.random() * total
    for item, w in table:
        r -= w
        if r < 0:
            return item
    return table[-1][0]


def lectern(doc_id: str, facing: str) -> tuple[str, dict, str]:
    comps = lore.book_components(lore.load(doc_id))
    return ("lectern", {"facing": facing, "has_book": True, "powered": False},
            f'{{Book:{{id:"minecraft:written_book",count:1,components:{comps}}},Page:0}}')


def chest_loot(rng) -> str:
    table = [("bread", 1, 4), ("apple", 1, 3), ("torch", 4, 12), ("coal", 2, 6), ("iron_ingot", 1, 2),
             ("string", 1, 3), ("stick", 2, 6), ("wheat_seeds", 2, 8), ("leather", 1, 2), ("cooked_mutton", 1, 2),
             ("candle", 1, 2), ("arrow", 3, 9)]
    items = rng.sample(table, rng.randint(2, 4))
    slots = rng.sample(range(27), len(items))
    out = ",".join(f'{{Slot:{s}b,id:"minecraft:{i}",count:{rng.randint(a, b)}}}' for s, (i, a, b) in zip(slots, items))
    return f"{{Items:[{out}]}}"


# ---------------------------------------------------------------- buildings

STYLES = {
    "wood": {"wall": [("spruce_planks", 92), ("stripped_spruce_log", 8)], "corner": "spruce_log",
             "floor": [("spruce_planks", 85), ("dark_oak_planks", 15)], "stairs": "dark_oak_stairs",
             "ridge": "dark_oak_planks", "gable": "spruce_planks", "found": "cobblestone"},
    "stone": {"wall": [("stone_bricks", 60), ("mossy_stone_bricks", 14), ("cracked_stone_bricks", 14),
                       ("cobblestone", 12)], "corner": "polished_andesite",
              "floor": [("stone_bricks", 50), ("polished_andesite", 30), ("cobblestone", 20)],
              "stairs": "deepslate_tile_stairs", "ridge": "deepslate_tiles", "gable": "stone_bricks",
              "found": "cobblestone"},
}


class Building:
    """A walled, roofed shell on the cached ground, plus helpers to furnish it in local coordinates."""

    def __init__(self, plan: Plan, rect, door: str, style: str, height: int, rng, roof_holes=0.0,
                 broken_windows=0.0, door_open=False, windows=(), window_rows=(2,), roof=True, doorway=True):
        self.p, self.f, self.rng = plan, Frame(rect, door), rng
        s = STYLES[style]
        b = self.b = base_of(rect)
        t = tops()
        gx1, gz1, gx2, gz2 = grow(rect, 1)
        plan.fill(gx1, b + 1, gz1, gx2, b + 18, gz2, "air")          # clear (reruns rebuild from scratch)
        for x, z in cols(rect):
            for y in range(t[(x, z)] + 1, b):
                plan.set(x, y, z, s["found"])
            plan.set(x, b, z, pick(rng, s["floor"]))
        f = self.f
        W, D = f.W, f.D
        for u in range(W):
            for v in range(D):
                if u not in (0, W - 1) and v not in (0, D - 1):
                    continue
                corner = u in (0, W - 1) and v in (0, D - 1)
                for dy in range(1, height + 1):
                    self.at(u, v, dy, s["corner"] if corner else pick(rng, s["wall"]))
        for u, v in windows:                                         # windows (u, v on the wall line)
            for dy in window_rows:
                self.at(u, v, dy, "air" if rng.random() < broken_windows else "glass_pane")
        if doorway:
            du = W // 2
            for dy, half in ((1, "lower"), (2, "upper")):
                self.at(du, 0, dy, "spruce_door", {"facing": f.dir("in"), "half": half, "hinge": "left",
                                                   "open": door_open, "powered": False})
            ox, oz = f.xz(du, -1)                                    # a step up to the door if the ground is low
            if t[(ox, oz)] < b:
                plan.set(ox, b, oz, "cobblestone_stairs", {"facing": f.dir("in"), "half": "bottom", "shape": "straight"})
                for y in range(t[(ox, oz)] + 1, b):
                    plan.set(ox, y, oz, s["found"])
        if roof:
            gable_roof(plan, rect, b + height + 1, s["stairs"], s["ridge"], s["gable"],
                       skip=lambda: rng.random() < roof_holes)

    def at(self, u, v, dy, block, state=None, data=None):
        x, z = self.f.xz(u, v)
        self.p.set(x, self.b + dy, z, block, state, data)

    def d(self, local):
        return self.f.dir(local)

    def bed(self, u, v, dy, toward, color="white"):
        du, dv = {"in": (0, 1), "out": (0, -1), "right": (1, 0), "left": (-1, 0)}[toward]
        self.at(u, v, dy, f"{color}_bed", {"facing": self.d(toward), "part": "foot", "occupied": False})
        self.at(u + du, v + dv, dy, f"{color}_bed", {"facing": self.d(toward), "part": "head", "occupied": False})

    def lectern(self, u, v, dy, facing, doc_id):
        block, state, data = lectern(doc_id, self.d(facing))
        self.at(u, v, dy, block, state, data)

    def chest(self, u, v, dy, facing, loot=True):
        self.at(u, v, dy, "chest", {"facing": self.d(facing), "type": "single", "waterlogged": False},
                chest_loot(self.rng) if loot else None)

    def facing_block(self, u, v, dy, block, facing):
        self.at(u, v, dy, block, {"facing": self.d(facing)})

    def stair(self, u, v, dy, block, facing):
        self.at(u, v, dy, block, {"facing": self.d(facing), "half": "bottom", "shape": "straight"})

    def sign(self, u, v, dy, facing, doc_id):
        self.at(u, v, dy, "spruce_wall_sign", {"facing": self.d(facing)}, lore.sign_nbt(lore.load(doc_id)))

    def cobwebs(self, n, dy):
        W, D = self.f.W, self.f.D
        for u, v in self.rng.sample([(1, 1), (W - 2, 1), (1, D - 2), (W - 2, D - 2)], n):
            self.at(u, v, dy, "cobweb")


def door_toward_square(rect) -> str:
    (x1, z1), (x2, z2) = rect["min"], rect["max"]
    (sx1, sz1), (sx2, sz2) = LAYOUT["square"]["min"], LAYOUT["square"]["max"]
    dx = (sx1 + sx2) / 2 - (x1 + x2) / 2
    dz = (sz1 + sz2) / 2 - (z1 + z2) / 2
    if abs(dx) >= abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def build_chapel(plan, rng):
    rect = LAYOUT["chapel"]
    fr = Frame(rect, "south")
    W, D = fr.W, fr.D
    side = [(0, v) for v in (3, 6, 9, 12)] + [(W - 1, v) for v in (3, 6, 9, 12)]
    c = Building(plan, rect, "south", "stone", 6, rng, roof_holes=0.03, broken_windows=0.25,
                 windows=side, window_rows=(2, 3, 4))
    mid = W // 2
    for v in range(1, D - 3):                                        # a worn red aisle
        if rng.random() > 0.3:
            c.at(mid, v, 1, "red_carpet")
    for v in (3, 5, 7, 9):                                           # pews face the altar
        for u in list(range(1, mid)) + list(range(mid + 1, W - 1)):
            c.stair(u, v, 1, "spruce_stairs", "out")
    for u in (mid - 1, mid + 1):                                     # altar with cold candles
        c.at(u, D - 3, 1, "polished_andesite")
        c.at(u, D - 3, 2, "candle", {"candles": 3, "lit": False, "waterlogged": False})
    c.lectern(mid, D - 3, 1, "out", "W-03")
    c.sign(mid, D - 2, 3, "out", "G-12")                             # prayer behind the altar
    c.sign(mid, -1, 3, "out", "G-10")                                # label over the door
    c.cobwebs(3, 5)


def build_elders_hall(plan, rng):
    rect = LAYOUT["elders_hall"]
    fr = Frame(rect, "east")
    side = [(0, v) for v in (3, 7)] + [(fr.W - 1, v) for v in (3, 7)]
    h = Building(plan, rect, "east", "stone", 5, rng, roof_holes=0.02, broken_windows=0.15,
                 windows=side, window_rows=(2, 3))
    mid = fr.W // 2
    for v in range(2, 7):                                            # the long table
        h.at(mid, v, 1, "dark_oak_slab", {"type": "top", "waterlogged": False})
        h.stair(mid - 1, v, 1, "spruce_stairs", "left")
        h.stair(mid + 1, v, 1, "spruce_stairs", "right")
    h.at(mid, 4, 2, "candle", {"candles": 2, "lit": False, "waterlogged": False})
    h.lectern(mid, 8, 1, "out", "W-05")                              # the ledger, at the head of the table
    for u in (1, 2, fr.W - 3, fr.W - 2):
        for dy in (1, 2):
            h.at(u, fr.D - 2, dy, "bookshelf")
    h.sign(mid, -1, 3, "out", "G-11")
    h.cobwebs(2, 4)


def build_schoolhouse(plan, rng):
    rect = LAYOUT["schoolhouse"]
    fr = Frame(rect, "west")
    side = [(0, v) for v in (2, 5)] + [(fr.W - 1, v) for v in (2, 5)]
    s = Building(plan, rect, "west", "wood", 4, rng, roof_holes=0.06, broken_windows=0.3, windows=side)
    mid = fr.W // 2
    for v in (2, 4):                                                 # small desks, facing the teacher
        for u in (1, 2, fr.W - 3, fr.W - 2):
            s.stair(u, v, 1, "spruce_stairs", "out")
            s.at(u, v + 1, 1, "spruce_slab", {"type": "top", "waterlogged": False})
    s.lectern(mid, fr.D - 2, 1, "out", "W-01")
    s.sign(mid, -1, 3, "out", "G-09")
    s.cobwebs(2, 4)


def build_wren_house(plan, rng):
    rect = LAYOUT["wren_house"]
    fr = Frame(rect, door_toward_square(rect))
    W, D = fr.W, fr.D
    side = [(0, 2), (W - 1, 2)]
    w = Building(plan, rect, fr.door, "wood", 8, rng, roof_holes=0.04, broken_windows=0.2,
                 windows=side, window_rows=(2, 6))
    for u in range(1, W - 1):                                        # upper floor, open over the stairs
        for v in range(1, D - 1):
            if not (v == D - 2 and u >= 2):
                w.at(u, v, 5, "spruce_planks")
    for k, u in enumerate(range(W - 2, 1, -1), start=1):             # the stairs; the third one creaks (B-04)
        w.stair(u, D - 2, k, "spruce_stairs", "left")
    for u in range(2, W - 1):
        w.at(u, D - 3, 6, "spruce_fence")
    w.lectern(1, 3, 1, "right", "W-02")                              # downstairs: W-02
    w.facing_block(W - 2, 1, 1, "furnace", "left")
    w.at(W - 2, 2, 1, "crafting_table")
    w.chest(W - 2, 3, 1, "left")
    w.bed(1, 2, 6, "out", "light_gray")                              # upstairs: her bed, W-04
    w.lectern(3, 1, 6, "in", "W-04")
    w.chest(W - 2, 1, 6, "in")
    w.at(W - 2, 3, 8, "cobweb")


def build_houses(plan, rng):
    for key, rect in LAYOUT["houses"].items():
        fr = Frame(rect, door_toward_square(rect))
        side = [(0, 3), (fr.W - 1, 3), (fr.W // 2, fr.D - 1)]
        h = Building(plan, rect, fr.door, "wood", 4, rng, roof_holes=0.1, broken_windows=0.4,
                     door_open=rng.random() < 0.4, windows=side)
        h.bed(1, fr.D - 3, 1, "in", rng.choice(["white", "brown", "light_gray"]))
        h.chest(fr.W - 2, fr.D - 2, 1, "left")
        h.facing_block(fr.W - 2, 1, 1, "furnace", "left")
        h.at(fr.W - 2, 2, 1, "crafting_table")
        h.at(1, 1, 1, "barrel", {"facing": "up", "open": False})
        h.cobwebs(rng.randint(1, 3), 4)
        if key == "a":
            h.sign(fr.W // 2 + 2, -1, 2, "out", "G-07")              # graffiti by the door


def build_burned(plan, rng):
    char = [("dark_oak_planks", 30), ("stripped_dark_oak_log", 15), ("blackstone", 20), ("coal_block", 10),
            ("cobbled_deepslate", 10), ("air", 15)]
    floor = [("coarse_dirt", 35), ("gravel", 20), ("coal_block", 10), ("black_concrete_powder", 10),
             ("dark_oak_planks", 15), ("tuff", 10)]
    for rect in LAYOUT["burned"].values():
        fr = Frame(rect, door_toward_square(rect))
        h = Building(plan, rect, fr.door, "wood", 0, rng, roof=False, doorway=False)
        for x, z in cols(rect):
            plan.set(x, h.b, z, pick(rng, floor))
        W, D = fr.W, fr.D
        for u in range(W):
            for v in range(D):
                if u not in (0, W - 1) and v not in (0, D - 1):
                    continue
                corner = u in (0, W - 1) and v in (0, D - 1)
                hgt = rng.choice([2, 3, 4]) if corner else rng.choice([0, 0, 1, 1, 1, 2, 3])
                for dy in range(1, hgt + 1):
                    h.at(u, v, dy, "dark_oak_log" if corner else pick(rng, char))
        for _ in range(rng.randint(1, 2)):                           # fallen roof beams
            v = rng.randint(1, D - 2)
            for u in range(1, W - 1):
                if rng.random() < 0.75:
                    h.at(u, v, 1, "dark_oak_log", {"axis": fr.axis("u")})
        h.at(rng.randint(1, W - 2), rng.randint(1, D - 2), 1, "cobweb")


def step_buildings() -> None:
    rng = random.Random(SEED + 3)
    plan = Plan()
    build_chapel(plan, rng)
    build_elders_hall(plan, rng)
    build_schoolhouse(plan, rng)
    build_wren_house(plan, rng)
    build_houses(plan, rng)
    build_burned(plan, rng)
    errs = plan.place()
    print(f"  buildings: chapel, elders' hall, schoolhouse, Wren's house, 4 houses, 3 burned houses;"
          f" books W-01 to W-05; signs G-07, G-09 to G-12; {len(plan.blocks)} blocks, errors {errs}.")


# ---------------------------------------------------------------- square, paths, road

def path_cells(a, b, width, avoid) -> list[tuple[int, int]]:
    """An L-shaped path from a to b (x first or z first, whichever crosses less), width wide."""
    (ax, az), (bx, bz) = a, b

    def route(xfirst):
        if xfirst:
            pts = [(x, az) for x in range(min(ax, bx), max(ax, bx) + 1)] + \
                  [(bx, z) for z in range(min(az, bz), max(az, bz) + 1)]
        else:
            pts = [(ax, z) for z in range(min(az, bz), max(az, bz) + 1)] + \
                  [(x, bz) for x in range(min(ax, bx), max(ax, bx) + 1)]
        r = width // 2
        return {(x + dx, z + dz) for x, z in pts for dx in range(-r, width - r) for dz in range(-r, width - r)}

    best = min((route(True), route(False)), key=lambda cells: sum(1 for c in cells if inside(c[0], c[1], avoid)))
    return sorted(c for c in best if not inside(c[0], c[1], avoid))


def door_out(rect, door) -> tuple[int, int]:
    fr = Frame(rect, door)
    return fr.xz(fr.W // 2, -1)


def gate_openings() -> set:
    (wx1, wz1), (wx2, wz2) = LAYOUT["wall"]["min"], LAYOUT["wall"]["max"]
    out = set()
    for gx, gz in LAYOUT["gates"].values():
        along_x = gz in (wz1, wz2)
        out |= {((gx + d, gz) if along_x else (gx, gz + d)) for d in (-1, 0, 1)}
    return out


def step_square() -> None:
    rng = random.Random(SEED + 4)
    plan = Plan()
    t = tops()
    sq = LAYOUT["square"]
    (sx1, sz1), (sx2, sz2) = sq["min"], sq["max"]
    cx, cz = (sx1 + sx2) // 2, (sz1 + sz2) // 2
    ring = {(x, z) for x, z, _ in wall_ring()}
    avoid = footprints() + [(x, z, x, z) for x, z in ring - gate_openings()]

    paving = [("gravel", 30), ("cobblestone", 20), ("coarse_dirt", 20), ("dirt_path", 25), ("mossy_cobblestone", 5)]
    for x, z in cols(sq):                                            # the square
        if surface(x, z) in GROUNDISH:
            plan.set(x, t[(x, z)], z, pick(random.Random(f"square {x},{z}"), paving))
            plan.fill(x, t[(x, z)] + 1, z, x, t[(x, z)] + 2, z, "air")

    wy = t[(cx, cz)]                                                 # the well
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            x, z = cx + dx, cz + dz
            if (dx, dz) == (0, 0):
                plan.fill(x, wy - 2, z, x, wy, z, "water")
                plan.fill(x, wy + 1, z, x, wy + 3, z, "air")
            else:
                plan.fill(x, wy - 2, z, x, wy + 1, z, rng.choice(["cobblestone", "cobblestone", "mossy_cobblestone"]))
                if dx and dz:
                    plan.fill(x, wy + 2, z, x, wy + 3, z, "spruce_fence")
                else:
                    plan.fill(x, wy + 2, z, x, wy + 3, z, "air")
            plan.set(x, wy + 4, z, "spruce_slab", {"type": "bottom", "waterlogged": False})

    bx, bz = sx1 + 1, sz2                                            # the rules board, G-06, facing the south gate
    by = max(t[(bx, bz)], t[(bx + 1, bz)])
    for x in (bx, bx + 1):
        plan.set(x, by + 1, bz, "spruce_fence")
        plan.fill(x, by + 2, bz, x, by + 3, bz, "spruce_planks")
        plan.set(x, by + 4, bz, "spruce_slab", {"type": "bottom", "waterlogged": False})
    plan.set(bx, by + 2, bz + 1, "spruce_wall_sign", {"facing": "south"}, lore.sign_nbt(lore.load("G-06")))
    board = (bx, bz, bx + 1, bz + 1)
    plan.set(cx + 3, t[(cx + 3, cz - 3)] + 1, cz - 3, "campfire",    # a cold campfire
             {"lit": False, "signal_fire": False, "facing": "south", "waterlogged": False})

    cells = set()
    center = (cx, cz)
    av = avoid + [(sx1, sz1, sx2, sz2), board]
    for name, (gx, gz) in LAYOUT["gates"].items():                   # gates to the square, 3 wide
        d = {"south": (0, 1), "north": (0, -1), "west": (-1, 0)}[name]
        cells |= set(path_cells((gx + d[0], gz + d[1]), center, 3, av))
    doors = [(LAYOUT["chapel"], "south"), (LAYOUT["elders_hall"], "east"), (LAYOUT["schoolhouse"], "west"),
             (LAYOUT["wren_house"], door_toward_square(LAYOUT["wren_house"]))]
    doors += [(r, door_toward_square(r)) for r in LAYOUT["houses"].values()]
    for rect, door in doors:
        cells |= set(path_cells(door_out(rect, door), center, 1, av))
    gx, gz = LAYOUT["gates"]["north"]                                # out of the north gate, past W-06, to G-17
    rx, rz = LAYOUT["road_signs"]["G-17"]
    cells |= set(path_cells((gx, gz - 1), (rx, rz + 1), 3, av))
    gx, gz = LAYOUT["gates"]["west"]                                 # west gate to the graveyard and the wheat
    (gyx1, gyz1), (gyx2, gyz2) = LAYOUT["graveyard"]["min"], LAYOUT["graveyard"]["max"]
    cells |= set(path_cells((gx - 1, gz), (gyx2 + 1, (gyz1 + gyz2) // 2), 1, av))
    wh = LAYOUT["wheat"]
    cells |= set(path_cells((gx - 1, gz), (wh["max"][0] + 1, (wh["min"][1] + wh["max"][1]) // 2), 1, av))
    gx, gz = LAYOUT["gates"]["south"]                                # south gate to the foot of the spawn hill
    cells |= set(path_cells((gx, gz + 1), tuple(LAYOUT["spawn_trail_end"]), 2, av))
    n = 0
    for x, z in sorted(cells):
        if (x, z) not in t or surface(x, z) not in GROUNDISH:
            continue
        r = random.Random(f"path {x},{z}")                           # same choice whatever the order
        if r.random() < 0.18:
            continue                                                 # overgrown
        plan.set(x, t[(x, z)], z, "coarse_dirt" if r.random() < 0.15 else "dirt_path")
        plan.set(x, t[(x, z)] + 1, z, "air")
        n += 1

    px, pz = LAYOUT["path_out"]                                      # W-06 on the path out
    block, state, data = lectern("W-06", "south")
    plan.set(px, t[(px, pz)] + 1, pz, block, state, data)
    errs = plan.place()
    print(f"  square: paving, well, rules board G-06; {n} path blocks; W-06 at the path out; errors {errs}.")


def step_road() -> None:
    plan = Plan()
    t = tops()
    for doc_id, (x, z) in LAYOUT["road_signs"].items():
        y = t[(x, z)]
        sign = lore.sign_nbt(lore.load(doc_id))
        plan.set(x, y + 1, z, "spruce_fence")
        if doc_id == "G-19":                                         # the broken mile marker: snapped, sign fallen
            plan.set(x + 1, y + 1, z, "spruce_sign", {"rotation": 1, "waterlogged": False}, sign)
            plan.set(x, y + 2, z, "air")
        else:
            plan.set(x, y + 2, z, "spruce_sign", {"rotation": 0, "waterlogged": False}, sign)
    errs = plan.place()
    print(f"  road: signs {', '.join(LAYOUT['road_signs'])}; errors {errs}.")


# ---------------------------------------------------------------- outside the wall

def step_graveyard() -> None:
    rng = random.Random(SEED + 5)
    plan = Plan()
    t = tops()
    gy = LAYOUT["graveyard"]
    (x1, z1), (x2, z2) = gy["min"], gy["max"]
    for x, z in cols(gy):                                            # clear the grass
        plan.fill(x, t[(x, z)] + 1, z, x, t[(x, z)] + 3, z, "air")
    gate_z = (z1 + z2) // 2
    for x, z in cols(gy):                                            # low fence, gate toward the commune
        if x in (x1, x2) or z in (z1, z2):
            if x == x2 and z == gate_z:
                plan.set(x, t[(x, z)] + 1, z, "spruce_fence_gate",
                         {"facing": "east", "open": False, "in_wall": False, "powered": False})
            elif rng.random() > 0.1:
                plan.set(x, t[(x, z)] + 1, z, "spruce_fence")
    slots = [(x, z) for z in range(z1 + 2, z2 - 3, 4) for x in range(x1 + 2, x2 - 1, 2)]
    moller_row = slots[-8:][:6]
    for i, (x, z) in enumerate(slots):
        y = t[(x, z)]
        last = i == len(slots) - 1
        old = (x, z) not in moller_row and rng.random() < 0.15
        if old:
            plan.set(x, y + 1, z, "mossy_cobblestone_wall",
                     {"up": True, "north": "none", "south": "none", "east": "none", "west": "none",
                      "waterlogged": False})
        else:
            plan.set(x, y + 1, z, "spruce_fence")
        for dz in (1, 2):
            yy = t[(x, z + dz)]
            if last:                                                 # one dug and waiting (B-05)
                plan.fill(x, yy - 1, z + dz, x, yy, z + dz, "air")
            else:
                plan.set(x, yy, z + dz, pick(rng, [("coarse_dirt", 50), ("rooted_dirt", 30), ("podzol", 10),
                                                   ("grass_block", 10 if old else 0)]))
    mx, mz = moller_row[0]
    plan.set(mx - 1, t[(mx - 1, mz)] + 1, mz, "spruce_sign", {"rotation": ROTATION["east"], "waterlogged": False},
             lore.sign_nbt(lore.load("G-14")))
    errs = plan.place()
    print(f"  graveyard: {len(slots)} graves (the Mollers' six in one row by G-14, one open grave); errors {errs}.")


def step_wheat() -> None:
    rng = random.Random(SEED + 6)
    plan = Plan()
    t = tops()
    wh = LAYOUT["wheat"]
    (x1, z1), (x2, z2) = wh["min"], wh["max"]
    n = 0
    for x, z in cols(wh):
        y = t[(x, z)]
        if surface(x, z) not in GROUNDISH:
            continue
        rng = random.Random(f"wheat {x},{z}")
        plan.fill(x, y + 1, z, x, y + 3, z, "air")
        if rng.random() < 0.14:                                      # gone to weeds
            plan.set(x, y, z, "grass_block", {"snowy": False})
            if rng.random() < 0.6:
                plan.set(x, y + 1, z, "short_grass")
            continue
        plan.set(x, y, z, "farmland", {"moisture": 0})
        plan.set(x, y + 1, z, "wheat", {"age": rng.choice([3, 4, 5, 6, 7, 7, 7])})
        n += 1
    sx, sz = (x1 + x2) // 2, (z1 + z2) // 2                          # a scarecrow
    y = t[(sx, sz)]
    plan.set(sx, y, sz, "coarse_dirt")
    plan.fill(sx, y + 1, sz, sx, y + 2, sz, "spruce_fence")
    plan.set(sx, y + 3, sz, "carved_pumpkin", {"facing": "east"})
    errs = plan.place()
    print(f"  wheat: {n} plants, untended; errors {errs}.")


def spawn_sign_spots(t: dict) -> dict:
    """Where the spawn ruin's signs hang: doc ID -> (x, y, z, facing). Shared with gen_story (the Loop signs).
    She wakes facing south, so G-01 on the south wall is the first thing she sees. G-03 hangs inside the
    north wall beside the way out, facing south: away from the Mimic's first spot on the brow to the north."""
    (x1, z1), (x2, z2) = LAYOUT["spawn_ruin"]["min"], LAYOUT["spawn_ruin"]["max"]
    cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
    return {"G-01": (cx, t[(cx, z2)] + 2, z2 - 1, "north"),
            "G-02": (x2 - 1, t[(x2, cz)] + 2, cz, "west"),
            "G-03": (cx - 3, t[(cx - 3, z1)] + 2, z1 + 1, "south"),
            "G-39": (x2 - 1, t[(x2, cz + 1)] + 2, cz + 1, "west")}   # the Loop only: beside G-38 on the tally wall


def clear_old_spawn_ruin(plan: Plan, t: dict) -> None:
    """The first spawn ruin (until Dec 20) goes back to a grassy patch: walls, signs, campfire gone."""
    old = LAYOUT["spawn_ruin_old"]
    (x1, z1), (x2, z2) = old["min"], old["max"]
    for x, z in cols({"min": [x1 - 3, z1 - 3], "max": [x2 + 3, z2 + 3]}):
        if (x, z) not in t:
            continue
        plan.fill(x, t[(x, z)] + 1, z, x, t[(x, z)] + 5, z, "air")
        if x1 <= x <= x2 and z1 <= z <= z2:
            plan.set(x, t[(x, z)], z, "grass_block", {"snowy": False})


def step_spawn_ruin() -> None:
    clear_trees([grow(LAYOUT["spawn_hill"], 0)], "spawn hill")
    rng = random.Random(SEED + 7)
    plan = Plan()
    t = tops()
    clear_old_spawn_ruin(plan, t)
    sr = LAYOUT["spawn_ruin"]
    (x1, z1), (x2, z2) = sr["min"], sr["max"]
    cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
    spots = spawn_sign_spots(t)
    stone = [("cobblestone", 45), ("mossy_cobblestone", 35), ("stone", 10), ("andesite", 10)]
    for x, z in cols(sr):
        plan.fill(x, t[(x, z)] + 1, z, x, t[(x, z)] + 5, z, "air")
        if x not in (x1, x2) and z not in (z1, z2) and rng.random() < 0.35 and (x, z) != (cx, cz):
            plan.set(x, t[(x, z)], z, rng.choice(["cobblestone", "gravel", "mossy_cobblestone"]))
    must = {(cx, z2): 3, (cx - 1, z2): 2, (cx + 1, z2): 2,          # G-01, the first thing she sees (she wakes facing south)
            (x2, cz): 3, (x2, cz - 1): 2, (x2, cz + 1): 2,          # G-02, tally marks
            (cx - 3, z1): 3, (cx - 4, z1): 2, (cx - 2, z1): 2}      # G-03, inside the north wall by the way out
    for x, z in cols(sr):
        if x not in (x1, x2) and z not in (z1, z2):
            continue
        h = rng.choice([0, 1, 1, 2, 2, 3])
        if z == z1 and abs(x - cx) <= 1:
            h = 0                                                    # the way out, north
        h = max(h, must.get((x, z), 0))
        for dy in range(1, h + 1):
            plan.set(x, t[(x, z)] + dy, z, pick(rng, stone))
    for doc_id in ("G-01", "G-02", "G-03"):
        sx, sy, sz, facing = spots[doc_id]
        plan.set(sx, sy, sz, "spruce_wall_sign", {"facing": facing, "waterlogged": False},
                 lore.sign_nbt(lore.load(doc_id)))
    bx = cx - 1                                                      # the bed she wakes beside, head north
    plan.set(bx, t[(bx, cz)] + 1, cz, "brown_bed", {"facing": "north", "part": "head", "occupied": False})
    plan.set(bx, t[(bx, cz + 1)] + 1, cz + 1, "brown_bed", {"facing": "north", "part": "foot", "occupied": False})
    plan.set(cx + 2, t[(cx + 2, cz + 2)] + 1, cz + 2, "campfire",
             {"lit": False, "signal_fire": False, "facing": "north", "waterlogged": False})
    plan.set(x1 + 1, t[(x1 + 1, z2 - 1)] + 1, z2 - 1, "cobweb")
    px, pz = cx - 2, z1 - 3                                          # G-04, pointing north to the commune
    plan.set(px, t[(px, pz)] + 1, pz, "spruce_fence")
    plan.set(px, t[(px, pz)] + 2, pz, "spruce_sign", {"rotation": ROTATION["east"], "waterlogged": False},
             lore.sign_nbt(lore.load("G-04")))
    errs = plan.place()
    sx, sy, sz = CFG["world"]["spawn"]
    if (sx, sz) != (cx, cz) or sy != t[(cx, cz)] + 1:
        print(f"  NOTE: world.spawn in config should be [{cx}, {t[(cx, cz)] + 1}, {cz}] (beside the bed).")
    print(f"  spawn ruin: old ruin cleared; hilltop ruin with a bed, cold campfire, signs G-01 to G-04;"
          f" errors {errs}.")


# ---------------------------------------------------------------- decay and late signs

def step_decay() -> None:
    rng = random.Random(SEED + 8)
    plan = Plan()
    t = tops()
    ring = {(x, z) for x, z, _ in wall_ring()}
    sq = LAYOUT["square"]
    blocked = footprints() + [(sq["min"][0], sq["min"][1], sq["max"][0], sq["max"][1])]
    (wx1, wz1), (wx2, wz2) = LAYOUT["wall"]["min"], LAYOUT["wall"]["max"]
    bx1 = min(r["min"][0] for r in LAYOUT["burned"].values())        # the gray came over the north wall
    bx2 = max(r["max"][0] for r in LAYOUT["burned"].values() if r["max"][0] < (wx1 + wx2) // 2)
    seeds = [(rng.randint(bx1, bx2), rng.randint(wz1 + 1, wz1 + 12)) for _ in range(9)]
    seeds += [(rng.randint(wx1 + 2, wx2 - 2), rng.randint(wz1 + 2, wz2 - 2)) for _ in range(4)]
    n = 0
    vein = {"down": True, "north": False, "south": False, "east": False, "west": False, "up": False,
            "waterlogged": False}
    for sx, sz in seeds:
        r = rng.randint(1, 3)
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                x, z = sx + dx, sz + dz
                if (x, z) in ring or inside(x, z, blocked) or (x, z) not in t or surface(x, z) not in GROUNDISH:
                    continue
                dist = max(abs(dx), abs(dz))
                cell = random.Random(f"sculk {sx},{sz} {x},{z}")
                if dist <= r and cell.random() < 0.85 - 0.15 * dist:
                    plan.set(x, t[(x, z)], z, "sculk")
                    plan.set(x, t[(x, z)] + 1, z, "air")
                    n += 1
                elif cell.random() < 0.35:
                    plan.set(x, t[(x, z)] + 1, z, "sculk_vein", vein)
    errs = plan.place()
    x1, z1, x2, z2 = area()
    for mob in ("cow", "sheep", "pig", "chicken", "horse", "donkey", "rabbit", "llama", "goat"):
        gd.command(f"kill @e[type={mob},x={x1},y=60,z={z1},dx={x2 - x1},dy=80,dz={z2 - z1}]")
    print(f"  decay: {n} sculk blocks in {len(seeds)} patches, thickest by the north breach; animals removed;"
          f" errors {errs}.")


LATE_SIGNS = hwconfig.REPO / "datapack" / "data" / "hewatches" / "function" / "commune" / "late_signs.mcfunction"


def step_late() -> None:
    """Write function commune/late_signs: G-13 and G-15 appear after the first Mimic sighting.
    G-15 is her username as a selector, which the game fills in when the sign is placed,
    so the real name never sits in the repo."""
    ground = tops()
    wx, wz = LAYOUT["gates"]["west"]
    nx, nz = LAYOUT["gates"]["north"]
    y13 = ground[(wx, wz - 2)] + 2
    y15 = ground[(nx + 2, nz)] + 2
    g13 = lore.sign_nbt(lore.load("G-13"))
    g15 = '{front_text:{messages:["",{selector:"@p"},"",""]},is_waxed:1b}'
    LATE_SIGNS.parent.mkdir(parents=True, exist_ok=True)
    LATE_SIGNS.write_text(
        "# GENERATED by build/commune.py late. Signs that appear after the first Mimic sighting.\n"
        "# G-13 inside the west gate, G-15 (her username) inside the north gate.\n"
        f"setblock {wx + 1} {y13} {wz - 2} minecraft:spruce_wall_sign[facing=east]{g13} replace\n"
        f"setblock {nx + 2} {y15} {nz + 1} minecraft:spruce_wall_sign[facing=south]{g15} replace\n",
        encoding="utf-8", newline="\n")
    LATE_SIGNS.with_name("late_signs_remove.mcfunction").write_text(
        "# GENERATED by build/commune.py late. Takes the late signs away again (debug).\n"
        f"setblock {wx + 1} {y13} {wz - 2} minecraft:air replace\n"
        f"setblock {nx + 2} {y15} {nz + 1} minecraft:air replace\n", encoding="utf-8", newline="\n")
    print("  late signs: wrote functions commune/late_signs and late_signs_remove (G-13, G-15)."
          " Not wired to a trigger yet.")


def step_all() -> None:
    for name in ("wall", "buildings", "square", "road", "graveyard", "wheat", "spawn_ruin", "decay", "late"):
        print(f" {name}")
        STEPS[name]()


STEPS = {"ground": step_ground, "wall": step_wall, "buildings": step_buildings, "square": step_square,
         "road": step_road, "graveyard": step_graveyard, "wheat": step_wheat, "spawn_ruin": step_spawn_ruin,
         "decay": step_decay, "late": step_late, "all": step_all}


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
