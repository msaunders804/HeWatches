"""Build the Meridian Institute (Act 2, "the Gray Place") and the road to it.

One floor, built into the mountain (locations.lab.layout): above ground at the
south end, carved into the rock to the north. Rerun-safe: the facility box is
rebuilt from scratch on every run, on ground read once (build/data/lab_ground.json).

Run with the game open in hwseed:
    python build/lab.py road       worn trail from the commune's north gate to the lab gate, G-20
    python build/lab.py site       trees, perimeter fence and gate (G-21), guardhouse (X-01, keycard)
    python build/lab.py facility   the building: rooms, books, signs, copper, decay
    python build/lab.py gen        datapack functions: keycard door, archive mobs
    python build/lab.py all        everything above, in order

The X-03 terminal shows [DOMAIN] from config: set the real one in config/world.local.yaml,
then rerun `facility` (it also puts every book back on its lectern).
"""

import argparse
import random
import sys

import hwconfig
import hwgdmc as gd
import hwbuild as hb
from commune import clear_trees
from plan import Plan, ROTATION

CFG = hwconfig.load()
LAB = CFG["locations"]["lab"]
L = LAB["layout"]
F = L["floor_y"]
SEED = LAB["rng_seed"]
BY = "build/lab.py"


def rect(name):
    (x1, z1), (x2, z2) = L[name]["min"], L[name]["max"]
    return x1, z1, x2, z2


def ground() -> hb.Ground:
    x1, z1, x2, z2 = rect("facility")
    fx1, fx2 = L["fence_x"]
    return hb.Ground("lab", min(x1, fx1) - 2, z1 - 2, max(x2, fx2) + 2, L["fence_z"] + 3)


# ---------------------------------------------------------------- road

def road_cells() -> list[tuple[int, int]]:
    pts = LAB["road"]
    cells = []
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1))
        for i in range(n):
            cells.append((round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n)))
    cells.append(tuple(pts[-1]))
    return cells


def step_road() -> None:
    cells = road_cells()
    rng = random.Random(SEED + 1)
    width = set()
    for i, (x, z) in enumerate(cells):
        width.add((x, z))
        if rng.random() < 0.45:                                       # sometimes two wide
            width.add((x + 1, z) if i % 2 else (x, z + 1))
    xs = [c[0] for c in width]; zs = [c[1] for c in width]
    hm = gd.heightmap(min(xs), min(zs), max(xs), max(zs), "MOTION_BLOCKING_NO_LEAVES")
    plan = Plan()
    trunks = 0
    keep = set()                                                      # the commune's road signs stand on the trail
    for x, z in CFG["locations"]["commune"]["layout"]["road_signs"].values():
        keep |= {(x, z), (x + 1, z)}
    for x, z in sorted(width - keep):
        h = hm(x, z)
        col = gd.read_blocks(x, h - 14, z, x, h + 1, z, state=False)
        top = max((y for (_, y, _), b in col.items() if hb.is_ground(b["id"])), default=h - 1)
        for y in range(top + 1, h + 2):
            if col.get((x, y, z), {}).get("id", "").endswith(("_log", "_wood")):
                trunks += 1
            plan.set(x, y, z, "air")
        plan.fill(x, top + 1, z, x, top + 4, z, "air")
        name = col.get((x, top, z), {}).get("id", "").split(":")[-1]
        if name in ("grass_block", "dirt", "podzol", "coarse_dirt", "rooted_dirt", "mycelium", "dirt_path"):
            cell = random.Random(f"road {x},{z}")
            plan.set(x, top, z, "dirt_path" if cell.random() < 0.8 else "coarse_dirt")
        elif name in ("stone", "andesite", "diorite", "granite", "gravel"):
            plan.set(x, top, z, "gravel")
    # G-20, a breadcrumb from W-06, near the lab.
    sx, sz = L["wren_sign"]
    sh = gd.heightmap(sx, sz, sx, sz, "MOTION_BLOCKING_NO_LEAVES")(sx, sz)
    plan.set(sx, sh, sz, "spruce_fence")
    plan.set(sx, sh + 1, sz, "spruce_sign", {"rotation": ROTATION["south"], "waterlogged": False},
             hb.sign_data("G-20"))
    errs = plan.place()
    print(f"  road: {len(width)} trail blocks over {len(cells)} steps ({trunks} trunk blocks cut); G-20; errors {errs}.")


# ---------------------------------------------------------------- site

def step_site() -> None:
    x1, z1, x2, z2 = rect("facility")
    fx1, fx2 = L["fence_x"]
    clear_trees([(x1 - 3, z1 - 3, x2 + 3, z2 + 3), (fx1, L["fence_z"] - 14, fx2, L["fence_z"] + 3)],
                "lab grounds")
    g = ground()
    rng = random.Random(SEED + 2)
    plan = Plan()
    # Perimeter fence: iron bars on a low wall, broken in places; the gate is an open gap.
    fz = L["fence_z"]
    gx1, _, gx2, _ = rect("gate")
    for x in range(fx1, fx2 + 1):
        y = g(x, fz)
        plan.fill(x, y + 1, fz, x, y + 5, fz, "air")
        if gx1 <= x <= gx2:
            continue
        if x in (gx1 - 1, gx2 + 1):                                   # gate posts
            plan.fill(x, y + 1, fz, x, y + 3, fz, "polished_andesite")
            continue
        if rng.random() < 0.12:
            continue                                                  # a gap
        plan.set(x, y + 1, fz, rng.choice(["stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks"]))
        for dy in (2, 3):
            if rng.random() < 0.85:
                plan.set(x, y + dy, fz, "iron_bars")
    gy = g(gx1 - 1, fz)
    plan.set(gx1 - 1, gy + 2, fz + 1, "oak_wall_sign", {"facing": "south", "waterlogged": False}, hb.sign_data("G-21"))
    # Guardhouse: a stone hut; Reyes' remains, his chest with X-01 and the keycard.
    hx1, hz1, hx2, hz2 = rect("guardhouse")
    b = g.median(hx1, hz1, hx2, hz2)
    plan.fill(hx1 - 1, b + 1, hz1 - 1, hx2 + 1, b + 7, hz2 + 1, "air")
    for x in range(hx1, hx2 + 1):
        for z in range(hz1, hz2 + 1):
            for y in range(g(x, z) + 1, b):
                plan.set(x, y, z, "cobblestone")
            plan.set(x, b, z, "gray_concrete" if rng.random() < 0.7 else "cobblestone")
            wall = x in (hx1, hx2) or z in (hz1, hz2)
            for dy in range(1, 4):
                if wall:
                    plan.set(x, b + dy, z, "stone_bricks" if rng.random() < 0.8 else "cracked_stone_bricks")
            plan.set(x, b + 4, z, "smooth_stone_slab" if rng.random() > 0.1 else "air",
                     {"type": "bottom", "waterlogged": False})
    mz = (hz1 + hz2) // 2
    plan.fill(hx2, b + 1, mz, hx2, b + 2, mz, "air")                  # doorway, east, toward the gate
    for z in (hz1 + 1, hz2 - 1):
        plan.set(hx1, b + 2, z, "air")                                # broken windows
    plan.set(hx2, b + 2, hz1 + 1, "glass_pane")
    plan.set(hx1 + 1, b + 1, hz1 + 1, "chest", {"facing": "south", "type": "single", "waterlogged": False},
             hb.chest_data([hb.item("bread", 2, ), hb.item("torch", 6),
                            hb.item("paper", 1, '"minecraft:item_name":"Security Keycard",'
                                    '"minecraft:lore":[{text:"D. REYES",italic:false,color:"gray"},'
                                    '{text:"SITE SECURITY",italic:false,color:"gray"}],'
                                    '"minecraft:custom_data":{hw_keycard:1b},'
                                    '"minecraft:enchantment_glint_override":true', ) | {"slot": 13}],
                           name="Officer D. Reyes", books={11: "X-01"}))
    plan.set(hx1 + 2, b + 1, hz1 + 1, "skeleton_skull", {"rotation": 6, "powered": False})   # what is left of him
    plan.set(hx1 + 2, b + 1, hz1 + 2, "gray_carpet")
    plan.set(hx1 + 3, b + 1, hz1 + 2, "light_gray_carpet")
    plan.set(hx1 + 1, b + 1, hz2 - 1, "smooth_stone_slab", {"type": "top", "waterlogged": False})   # desk
    plan.set(hx1 + 2, b + 1, hz2 - 1, "smooth_stone_slab", {"type": "top", "waterlogged": False})
    plan.set(hx1 + 1, b + 2, hz2 - 1, "black_stained_glass_pane")
    plan.set(hx1 + 3, b + 3, hz1 + 1, "cobweb")
    errs = plan.place()
    print(f"  site: fence and gate (G-21), guardhouse with Reyes' chest (X-01, keycard); errors {errs}.")


# ---------------------------------------------------------------- facility

WALL = [("light_gray_concrete", 45), ("polished_andesite", 25), ("smooth_stone", 15),
        ("cracked_stone_bricks", 8), ("stone_bricks", 7)]
FLOOR = [("gray_concrete", 55), ("polished_andesite", 20), ("cyan_terracotta", 15), ("gray_concrete_powder", 10)]
COPPER = ["waxed_copper_block", "waxed_exposed_copper", "waxed_weathered_copper", "waxed_oxidized_copper"]


def pick(rng, table):
    r = rng.random() * sum(w for _, w in table)
    for item, w in table:
        r -= w
        if r < 0:
            return item
    return table[-1][0]


def in_rect(x, z, r):
    x1, z1, x2, z2 = r
    return x1 <= x <= x2 and z1 <= z <= z2


def lectern(plan, x, z, facing, doc_id):
    block, state, data = hb.lectern_block(doc_id, facing)
    plan.set(x, F + 1, z, block, state, data)


def wall_sign(plan, x, y, z, facing, doc_id):
    plan.set(x, y, z, "oak_wall_sign", {"facing": facing, "waterlogged": False}, hb.sign_data(doc_id))


def doorway(plan, x, z, h=2):
    plan.fill(x, F + 1, z, x, F + h, z, "air")


def step_facility() -> None:
    g = ground()
    rng = random.Random(SEED + 3)
    plan = Plan()
    fx1, fz1, fx2, fz2 = rect("facility")
    rooms = {k: rect(k) for k in ("lobby", "corridor", "security", "office", "archive", "lab_bench", "wing",
                                  "containment_b")}
    interiors = list(rooms.values())

    # Shell: foundation, floor, walls, ceiling. Everything inside rebuilt each run.
    for x in range(fx1, fx2 + 1):
        for z in range(fz1, fz2 + 1):
            for y in range(g(x, z) + 1, F):
                plan.set(x, y, z, "stone_bricks")
            plan.set(x, F, z, pick(rng, FLOOR))
            inside = any(in_rect(x, z, r) for r in interiors)
            for y in range(F + 1, F + 5):
                plan.set(x, y, z, "air" if inside else pick(rng, WALL))
            plan.set(x, F + 5, z, "smooth_stone" if rng.random() < 0.85 else "polished_andesite")
            if g(x, z) <= F + 5:                                      # exposed roof: clear what was above
                plan.fill(x, F + 6, z, x, F + 8, z, "air")
    # The roof edge on the open south side.
    for x in range(fx1, fx2 + 1):
        if g(x, fz2) <= F + 5:
            plan.set(x, F + 6, fz2, "stone_brick_wall" if rng.random() < 0.8 else "air")

    # Openings
    cx1, _, cx2, _ = rooms["corridor"]
    for x in range(cx1, cx2 + 1):                                     # lobby to corridor, wide open
        plan.fill(x, F + 1, -27, x, F + 3, -27, "air")
    for x in range(-3329, -3326):                                     # main entrance, south
        plan.fill(x, F + 1, fz2, x, F + 3, fz2, "air")
        if g(x, fz2 + 1) < F:
            plan.set(x, F, fz2 + 1, "stone_brick_stairs", {"facing": "north", "half": "bottom", "shape": "straight"})
            for y in range(g(x, fz2 + 1) + 1, F):
                plan.set(x, y, fz2 + 1, "stone_bricks")
    for x in range(fx1 + 3, fx2 - 2, 4):                              # south windows, mostly broken
        if g(x, fz2 + 1) < F + 2 and not -3330 <= x <= -3326:
            for y in (F + 2, F + 3):
                plan.set(x, y, fz2, "glass_pane" if rng.random() < 0.35 else "air")
    sec_door, off_door, lab_door, wing_door = (-3331, -33), (-3331, -45), (-3325, -33), (-3325, -45)
    for x, z in (sec_door, off_door, lab_door, wing_door):
        doorway(plan, x, z)
    ax, az = L["archive_door"]
    plan.set(ax, F + 1, az, "iron_door", {"facing": "east", "half": "lower", "hinge": "left", "open": False,
                                          "powered": False})
    plan.set(ax, F + 2, az, "iron_door", {"facing": "east", "half": "upper", "hinge": "left", "open": False,
                                          "powered": False})
    plan.set(ax + 1, F + 2, az - 1, "polished_blackstone_button", {"face": "wall", "facing": "east", "powered": False})
    # Containment B: a door from the wing, burst open, and an observation window.
    plan.set(-3317, F + 1, -51, "iron_door", {"facing": "south", "half": "lower", "hinge": "left", "open": True,
                                              "powered": False})
    plan.set(-3317, F + 2, -51, "iron_door", {"facing": "south", "half": "upper", "hinge": "left", "open": True,
                                              "powered": False})
    for x in range(-3323, -3319):
        for y in (F + 2, F + 3):
            plan.set(x, y, -51, "glass" if rng.random() < 0.6 else "air")

    # Lobby: reception archive (west), desk, counter board, waiting benches (east).
    for z in range(-26, -14):
        if rng.random() < 0.85:
            plan.fill(-3345, F + 1, z, -3345, F + 3, z, "bookshelf")
    for x in range(-3344, -3339):
        if rng.random() < 0.8:
            plan.fill(x, F + 1, -26, x, F + 3, -26, "bookshelf")
    lectern(plan, -3341, -21, "east", "M-01")
    plan.set(-3341, F + 1, -19, "barrel", {"facing": "up", "open": False})
    for x in range(-3333, -3322):
        if x not in (-3329, -3328, -3327):
            plan.set(x, F + 1, -22, "smooth_quartz_slab", {"type": "top", "waterlogged": False})
            plan.set(x, F + 1, -23, "smooth_quartz_slab", {"type": "top", "waterlogged": False})
    wall_sign(plan, -3334, F + 3, -26, "south", "G-22")
    for x in range(-3320, -3312, 3):
        plan.set(x, F + 1, -16, "spruce_stairs", {"facing": "south", "half": "bottom", "shape": "straight"})
        plan.set(x + 1, F + 1, -16, "spruce_stairs", {"facing": "south", "half": "bottom", "shape": "straight"})
    plan.set(-3312, F + 1, -25, "potted_dead_bush")
    plan.set(-3313, F + 4, -20, "soul_lantern", {"hanging": True, "waterlogged": False})

    # Corridor: G-23 by the gray growth.
    wall_sign(plan, -3326, F + 2, -55, "west", "G-23")

    # Security: monitors, desk, X-04 tracking printout.
    sx1, sz1, sx2, sz2 = rooms["security"]
    for x in range(sx1, sx1 + 7):
        plan.set(x, F + 2, sz1, "black_stained_glass")
        plan.set(x, F + 3, sz1, "black_stained_glass")
        plan.set(x, F + 1, sz1 + 1, "smooth_stone_slab", {"type": "top", "waterlogged": False})
    plan.set(sx1 + 2, F + 1, sz1 + 2, "spruce_stairs", {"facing": "south", "half": "bottom", "shape": "straight"})
    lectern(plan, sx1 + 4, sz1 + 2, "south", "X-04")
    plan.set(sx2, F + 1, sz2, "chest", {"facing": "west", "type": "single", "waterlogged": False},
             hb.chest_data([hb.item("arrow", 12), hb.item("bow"), hb.item("iron_ingot", 3), hb.item("bread", 3)]))
    wall_sign(plan, -3330, F + 3, -31, "east", "G-27")

    # Marrow's office: desk, chair, shelves, bed, M-05.
    ox1, oz1, ox2, oz2 = rooms["office"]
    for x in range(ox1 + 3, ox1 + 7):
        plan.set(x, F + 1, oz1 + 2, "dark_oak_slab", {"type": "top", "waterlogged": False})
    plan.set(ox1 + 4, F + 1, oz1 + 3, "dark_oak_stairs", {"facing": "south", "half": "bottom", "shape": "straight"})
    lectern(plan, ox1 + 5, oz1 + 3, "south", "M-05")
    for z in range(oz1, oz2 + 1):
        if rng.random() < 0.7:
            plan.fill(ox1, F + 1, z, ox1, F + 2, z, "bookshelf")
    plan.set(ox1 + 1, F + 1, oz2, "red_bed", {"facing": "south", "part": "head", "occupied": False})
    plan.set(ox1 + 1, F + 1, oz2 - 1, "red_bed", {"facing": "south", "part": "foot", "occupied": False})
    plan.set(ox1 + 3, F + 2, oz1 + 2, "candle", {"candles": 2, "lit": False, "waterlogged": False})
    plan.set(ox1 + 6, F + 2, oz1 + 2, "flower_pot")
    wall_sign(plan, -3330, F + 3, -43, "east", "G-26")

    # Archive (behind the keycard door): stacks, filing, M-04, X-02, the X-03 terminal.
    ax1, az1, ax2, az2 = rooms["archive"]
    for z in range(az1 + 1, az2, 3):
        for x in range(ax1 + 4, ax2 - 1):
            if rng.random() < 0.85:
                plan.fill(x, F + 1, z, x, F + 3, z, "bookshelf")
    for z in range(az1, az2 + 1):
        plan.set(ax1, F + 1, z, "barrel", {"facing": "east", "open": False})
    lectern(plan, ax1 + 2, -56, "east", "M-04")
    lectern(plan, ax1 + 2, -64, "east", "X-02")
    plan.set(ax1 + 1, F + 1, -60, "black_concrete")                  # the terminal
    plan.set(ax1 + 1, F + 2, -60, "black_stained_glass_pane")
    plan.set(ax1 + 1, F + 3, -60, "observer", {"facing": "east", "powered": False})
    lectern(plan, ax1 + 2, -60, "east", "X-03")
    plan.set(ax1 + 2, F + 4, -60, "soul_lantern", {"hanging": True, "waterlogged": False})
    wall_sign(plan, -3330, F + 2, -58, "east", "G-25")

    # Lab bench: benches, brewing stands, copper tanks (the copper S-04 points to), M-03.
    bx1, bz1, bx2, bz2 = rooms["lab_bench"]
    for x in range(bx1 + 2, bx2 - 1):
        plan.set(x, F + 1, bz1 + 5, "smooth_stone_slab", {"type": "top", "waterlogged": False})
    plan.set(bx1 + 3, F + 2, bz1 + 5, "brewing_stand", {"has_bottle_0": False, "has_bottle_1": False,
                                                       "has_bottle_2": False})
    plan.set(bx1 + 6, F + 2, bz1 + 5, "cauldron")
    lectern(plan, bx1 + 8, bz1 + 6, "south", "M-03")
    tanks = [(bx2, bz1), (bx2, bz1 + 1), (bx2 - 1, bz1), (bx2, bz2), (bx2 - 1, bz2), (bx2, bz2 - 1)]
    for i, (x, z) in enumerate(tanks):
        for dy in (1, 2, 3):
            plan.set(x, F + dy, z, COPPER[(i + dy) % 4])
    for x in range(bx1 + 1, bx2 - 2, 2):                              # pipes under the ceiling
        plan.set(x, F + 4, bz1, "waxed_oxidized_copper")
    plan.set(bx1, F + 1, bz2, "chest", {"facing": "east", "type": "single", "waterlogged": False},
             hb.chest_data([hb.item("honeycomb", 3), hb.item("glass_bottle", 2), hb.item("copper_ingot", 5)]))

    # Containment wing: observation desk, M-02, G-24 by the door to Containment B.
    wx1, wz1, wx2, wz2 = rooms["wing"]
    for x in range(wx1 + 1, wx1 + 6):
        plan.set(x, F + 1, wz1 + 1, "smooth_stone_slab", {"type": "top", "waterlogged": False})
    lectern(plan, wx1 + 3, wz1 + 2, "south", "M-02")
    wall_sign(plan, -3315, F + 3, -50, "south", "G-24")
    for x in range(wx1 + 1, wx2, 3):
        plan.set(x, F + 4, wz2, "waxed_copper_block")

    # Containment B: thick sculk where Okafor knelt; G-28 scrawled on the far wall.
    kx1, kz1, kx2, kz2 = rooms["containment_b"]
    for x in range(kx1, kx2 + 1):
        for z in range(kz1, kz2 + 1):
            c = random.Random(f"cb {x},{z}")
            if c.random() < 0.8:
                plan.set(x, F, z, "sculk")
            elif c.random() < 0.5:
                plan.set(x, F + 1, z, "sculk_vein", hb.vein(down=True))
            if x in (kx1, kx2) and c.random() < 0.5:
                plan.set(x, F + 1 + int(c.random() * 3), z, "sculk_vein",
                         hb.vein(west=x == kx1, east=x == kx2))
    plan.set(-3318, F + 1, -61, "sculk_sensor", {"sculk_sensor_phase": "inactive", "power": 0, "waterlogged": False})
    plan.set(-3313, F + 1, -66, "sculk_sensor", {"sculk_sensor_phase": "inactive", "power": 0, "waterlogged": False})
    wall_sign(plan, -3317, F + 2, kz1, "south", "G-28")

    # Sculk creeping along the corridor, thicker to the north.
    for x in range(cx1, cx2 + 1):
        for z in range(-69, -27):
            c = random.Random(f"corr {x},{z}")
            if c.random() < (-27 - z) / 60:
                plan.set(x, F, z, "sculk")
    for x in range(-3324, -3311):                                     # and into the wing
        for z in range(-50, -46):
            if random.Random(f"wing {x},{z}").random() < 0.4:
                plan.set(x, F, z, "sculk")

    # The collapsed corner: rubble, W-07, Wren's pack and torch. No body: only gray where she sat.
    lx1, lz1, lx2, lz2 = rect("collapsed")
    for x in range(lx1, lx2 + 1):
        for z in range(lz1, lz2 + 1):
            c = random.Random(f"coll {x},{z}")
            if x in (lx1, lx2) or (z < lz1 + 3 and c.random() < 0.3):
                h = 1 + int(c.random() * 4)
                for dy in range(1, h + 1):
                    plan.set(x, F + dy, z, c.choice(["cobblestone", "gravel", "stone", "cracked_stone_bricks"]))
    for x in range(lx1 + 1, lx2):                                     # keep the way in clear
        for z in range(lz1 + 3, lz2 + 1):
            plan.fill(x, F + 1, z, x, F + 4, z, "air")
    for x in range(lx1 + 1, lx2):
        plan.fill(x, F + 1, lz1, x, F + 3, lz1 + 2, "air")
    lectern(plan, -3328, lz2, "south", "W-07")
    plan.set(-3327, F + 1, lz2, "barrel", {"facing": "up", "open": False},
             hb.chest_data([hb.item("torch", 1), hb.item("bread", 1), hb.item("string", 2)], name="Wren's pack"))
    plan.set(-3329, F, lz2 - 1, "sculk")
    plan.set(-3329, F + 1, lz2 - 1, "sculk_vein", hb.vein(down=True))
    plan.set(-3329, F + 1, lz2, "sculk_vein", hb.vein(down=True))

    # Cobwebs and a few dead lights everywhere.
    for x in range(fx1 + 1, fx2):
        for z in range(fz1 + 1, fz2):
            c = random.Random(f"web {x},{z}")
            if any(in_rect(x, z, r) for r in interiors) and c.random() < 0.025 and plan.get(x, F + 4, z) == "air":
                plan.set(x, F + 4, z, "cobweb")
    for x, z in ((-3328, -35), (-3328, -48)):
        plan.set(x, F + 4, z, "redstone_lamp", {"lit": False})
    errs = plan.place()
    print(f"  facility: lobby (M-01, G-22), security (X-04), office (M-05), archive (M-04, X-02, X-03),"
          f" lab bench (M-03, copper), wing (M-02), Containment B, the collapsed corner (W-07); errors {errs}.")


# ---------------------------------------------------------------- datapack

def step_gen() -> None:
    ax, az = L["archive_door"]
    y = F + 1
    door = lambda open_: [
        f"setblock {ax} {y} {az} minecraft:iron_door[facing=east,half=lower,hinge=left,open={open_}] replace",
        f"setblock {ax} {y + 1} {az} minecraft:iron_door[facing=east,half=upper,hinge=left,open={open_}] replace"]
    hb.write_function("lab/gen/door_open.mcfunction", ["# The archive's keycard door swings open."] + door("true") + [
        f"playsound minecraft:block.iron_door.open block @a {ax} {y} {az} 1 0.7",
        f"playsound minecraft:block.note_block.bit block @a {ax} {y + 1} {az} 0.6 1.6"], BY)
    hb.write_function("lab/gen/door_close.mcfunction", ["# Shut the archive door again (debug / new game)."]
                      + door("false"), BY)
    hb.write_function("lab/gen/door_check.mcfunction", [
        "# Every second until it opens: a player carrying Reyes' keycard at the archive door opens it.",
        f"execute positioned {ax + 1}.5 {y} {az}.5 as @a[gamemode=!spectator,distance=..2.5] "
        f"if items entity @s container.* minecraft:paper[minecraft:custom_data~{{hw_keycard:1b}}] "
        f"run return run function hewatches:lab/open_archive",
        f"execute positioned {ax + 1}.5 {y} {az}.5 as @a[gamemode=!spectator,distance=..2.5] "
        f"if items entity @s weapon.offhand minecraft:paper[minecraft:custom_data~{{hw_keycard:1b}}] "
        f"run return run function hewatches:lab/open_archive"], BY)
    ax1, az1, ax2, az2 = rect("archive")
    hb.write_function("lab/gen/archive_mobs.mcfunction", [
        "# Heavier combat: the dead wake in the archive's stacks when the door opens.",
        f"summon minecraft:zombie {ax1 + 5}.5 {y} {az1 + 3}.5 {{Tags:[\"hw_corrupt\"],PersistenceRequired:1b}}",
        f"summon minecraft:zombie {ax2 - 2}.5 {y} {az2 - 2}.5 {{Tags:[\"hw_corrupt\"],PersistenceRequired:1b}}",
        f"summon minecraft:skeleton {ax1 + 6}.5 {y} {az1 + 9}.5 {{Tags:[\"hw_corrupt\"],PersistenceRequired:1b}}"], BY)
    print("  gen: wrote lab/gen/door_open, door_close, door_check, archive_mobs.")


def check_world() -> None:
    x, z = LAB["origin"][0], LAB["origin"][2]
    if gd.heightmap(x, z, x, z)(x, z) < 60:
        sys.exit("This is not the hwseed world. Open hwseed and retry.")


STEPS = {"road": step_road, "site": step_site, "facility": step_facility, "gen": step_gen}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=list(STEPS) + ["all"])
    a = ap.parse_args()
    if a.step != "gen":
        check_world()
    x1, z1, x2, z2 = rect("facility")
    hb.forceload(x1 - 30, z1 - 10, x2 + 30, L["fence_z"] + 40)
    try:
        for name in (STEPS if a.step == "all" else [a.step]):
            print(f" {name}")
            STEPS[name]()
    finally:
        hb.forceload(x1 - 30, z1 - 10, x2 + 30, L["fence_z"] + 40, on=False)
    print("Done.")


if __name__ == "__main__":
    main()
