"""Build Subject 12's camp (Act 3) and their marked map.

Run with the game open in hwseed (rerun-safe; ground read once into build/data/camp_ground.json):
    python build/camp.py camp    tent (S-02, S-03, G-31), S-01 and G-29 at the entrance, G-30,
                                 the broken frame with S-04 and S-05, the fallback chest (S-06,
                                 pickaxe, map, compass) and G-32, a trail toward the way down
    python build/camp.py map     writes Subject 12's map into the world save (data/map_<id>.dat)
    python build/camp.py gen     datapack functions: give the map / compass (debug), encounter spot
    python build/camp.py all     map, camp, gen

The map file is only read by the game the first time the map is seen, so write it before
the map item is ever looked at (or after deleting the old file with the world closed).
"""

import argparse
import gzip
import random
from pathlib import Path

from nbt import nbt

import hwconfig
import hwgdmc as gd
import hwbuild as hb
from commune import clear_trees
from plan import Plan, ROTATION

CFG = hwconfig.load()
CAMP = CFG["locations"]["camp"]
L = CAMP["layout"]
SEED = CAMP["rng_seed"]
SAVE = Path("C:/MinecraftDev/saves/hwseed")
BY = "build/camp.py"
DATA_VERSION = 4671          # Minecraft 1.21.11


def ground() -> hb.Ground:
    (x1, _, z1), (x2, _, z2) = CAMP["bounds"]["min"], CAMP["bounds"]["max"]
    return hb.Ground("camp", x1 - 2, z1 - 30, x2 + 2, z2 + 2)


# ---------------------------------------------------------------- items

def map_item() -> str:
    m = CAMP["map"]
    decos = ",".join(f'"s12_{i}":{{type:"minecraft:{t}",x:{x}.5d,z:{z}.5d,rotation:180.0f}}'
                     for i, (x, z, t, _) in enumerate(m["marks"]))
    legend = ",".join(f'{{text:{hb.snbt(label)},italic:true,color:"gray"}}'
                      for label in dict.fromkeys(mk[3] for mk in m["marks"]))
    return (f'"minecraft:map_id":{m["id"]},"minecraft:map_decorations":{{{decos}}},'
            f'"minecraft:item_name":"Subject 12\'s Map","minecraft:lore":[{legend}],'
            f'"minecraft:custom_data":{{hw_s12_map:1b}}')


COMPASS = ('"minecraft:item_name":"Subject 12\'s Compass",'
           '"minecraft:lore":[{text:"It always points back to where I fell.",italic:true,color:"gray"}],'
           '"minecraft:custom_data":{hw_compass:1b},"minecraft:enchantment_glint_override":true')


def fallback_items() -> list[dict]:
    out = []
    for it in CAMP["fallback"]:
        comp = ""
        if it.get("enchant"):
            comp = '"minecraft:enchantments":{' + ",".join(
                f'"minecraft:{k}":{v}' for k, v in it["enchant"].items()) + "}"
        out.append(hb.item(it["id"], it["count"], comp))
    return out


# ---------------------------------------------------------------- camp

def step_camp() -> None:
    (bx1, _, bz1), (bx2, _, bz2) = CAMP["bounds"]["min"], CAMP["bounds"]["max"]
    clear_trees([(bx1, bz1, bx2, bz2)], "camp")
    g = ground()
    rng = random.Random(SEED)
    plan = Plan()
    for x in range(bx1, bx2 + 1):                                     # clear plants on the shelf
        for z in range(bz1, bz2 + 1):
            plan.fill(x, g(x, z) + 1, z, x, g(x, z) + 2, z, "air")

    # The tent: an A-frame of wool, opening east, ridge pole along x.
    (tx1, tz1), (tx2, tz2) = L["tent"]["min"], L["tent"]["max"]
    tb = g.median(tx1, tz1, tx2, tz2)
    mid = (tz1 + tz2) // 2
    for x in range(tx1, tx2 + 1):
        for z in range(tz1, tz2 + 1):
            for y in range(g(x, z) + 1, tb + 1):
                plan.set(x, y, z, "coarse_dirt")
            plan.set(x, tb, z, "coarse_dirt" if rng.random() < 0.5 else "podzol")
            plan.fill(x, tb + 1, z, x, tb + 5, z, "air")
            d = abs(z - mid)
            y = tb + 4 - d                                            # the canvas slope
            if d == 0:
                plan.set(x, tb + 4, z, "spruce_fence")
            elif y > tb:
                plan.set(x, y, z, "light_gray_wool" if (x + z) % 5 else "gray_wool")
            if x == tx1 and d < 3:                                    # closed back end
                for yy in range(tb + 1, tb + 4 - d):
                    plan.set(x, yy, z, "light_gray_wool")
    plan.set(tx1 + 1, tb + 1, tz1 + 1, "white_bed", {"facing": "west", "part": "head", "occupied": False})
    plan.set(tx1 + 2, tb + 1, tz1 + 1, "white_bed", {"facing": "west", "part": "foot", "occupied": False})
    for doc_id, x, z in (("S-02", tx1 + 2, tz2 - 1), ("S-03", tx1 + 1, mid)):
        block, state, data = hb.lectern_block(doc_id, "east")
        plan.set(x, tb + 1, z, block, state, data)
    plan.set(tx1 + 1, tb + 1, mid + 1, "barrel", {"facing": "up", "open": False})
    plan.set(tx1 + 1, tb + 2, mid + 1, "candle", {"candles": 3, "lit": False, "waterlogged": False})
    g31 = ('{front_text:{messages:[{text:"IT IS NOT",strikethrough:true},{text:"EVIL",strikethrough:true},"",""]},'
           'is_waxed:1b}')
    plan.set(tx1 + 1, tb + 2, mid, "spruce_wall_sign", {"facing": "east", "waterlogged": False}, g31)

    # Campfire, cold.
    cx, cz = L["campfire"]
    plan.set(cx, g(cx, cz) + 1, cz, "campfire", {"lit": False, "signal_fire": False, "facing": "north",
                                                 "waterlogged": False})
    for dx, dz in ((2, 0), (-2, 0), (0, 2)):
        plan.set(cx + dx, g(cx + dx, cz + dz) + 1, cz + dz, "spruce_log", {"axis": "x" if dz else "z"})

    # Entrance: S-01 on a lectern, G-29 on a post.
    ex, ez = L["entrance"]
    block, state, data = hb.lectern_block("S-01", "south")
    plan.set(ex, g(ex, ez) + 1, ez, block, state, data)
    plan.set(ex + 2, g(ex + 2, ez) + 1, ez, "spruce_fence")
    plan.set(ex + 2, g(ex + 2, ez) + 2, ez, "spruce_sign", {"rotation": ROTATION["south"], "waterlogged": False},
             hb.sign_data("G-29"))
    ax, az = L["arrow"]
    plan.set(ax, g(ax, az) + 1, az, "spruce_fence")
    plan.set(ax, g(ax, az) + 2, az, "spruce_sign", {"rotation": ROTATION["south"], "waterlogged": False},
             hb.sign_data("G-30"))

    # The fallback chest and G-32.
    kx, kz = L["chest"]
    items = fallback_items()
    items.append(hb.item("filled_map", 1, map_item()) | {"slot": 21})
    items.append(hb.item("recovery_compass", 1, COMPASS) | {"slot": 23})
    plan.set(kx, g(kx, kz) + 1, kz, "chest", {"facing": "east", "type": "single", "waterlogged": False},
             hb.chest_data(items, name="Subject 12", books={13: "S-06"}))
    plan.set(kx, g(kx, kz - 1) + 1, kz - 1, "spruce_sign", {"rotation": ROTATION["east"], "waterlogged": False},
             hb.sign_data("G-32"))

    # Subject 12's guess at the frame: a plain rectangle, cracked, half fallen. Sculk drains toward it.
    (fx1, fz), (fx2, _) = L["frame"]["min"], L["frame"]["max"]
    fb = g.median(fx1, fz, fx2, fz)
    for x in range(fx1 - 1, fx2 + 2):
        for y in range(fb + 1, fb + 9):
            plan.set(x, y, fz, "air")
    for x in range(fx1, fx2 + 1):
        for i, y in enumerate(range(fb + 1, fb + 8)):
            edge = x in (fx1, fx2) or y in (fb + 1, fb + 7)
            if not edge:
                continue
            c = random.Random(f"frame {x},{y}")
            if y > fb + 4 and x == fx2 and c.random() < 0.8:
                continue                                              # the cracked corner fell
            plan.set(x, y, fz, "crying_obsidian" if c.random() < 0.15 else
                     ("cracked_deepslate_bricks" if c.random() < 0.3 else "obsidian"))
    for x, y in ((fx2 + 1, fb + 1), (fx2 + 2, fb + 1), (fx2 + 1, fb + 2)):
        plan.set(x, y, fz + 1, rng.choice(["obsidian", "cracked_deepslate_bricks", "cobbled_deepslate"]))
    for x in range(fx1 - 4, fx2 + 5):
        for z in range(fz - 4, fz + 5):
            c = random.Random(f"drain {x},{z}")
            d = max(abs(x - (fx1 + fx2) // 2), abs(z - fz))
            if c.random() < 0.75 - 0.13 * d:
                plan.set(x, g(x, z), z, "sculk")
    wx, wz = L["workbench"]
    plan.set(wx - 1, g(wx - 1, wz) + 1, wz, "crafting_table")
    for doc_id, (x, z) in (("S-04", (wx, wz)), ("S-05", tuple(L["last_entry"]))):
        block, state, data = hb.lectern_block(doc_id, "south")
        plan.set(x, g(x, z) + 1, z, block, state, data)

    # A worn trail north, up the ridge, toward the way down.
    pts = L["trail_to_city"]
    cells = []
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1))
        cells += [(round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n)) for i in range(n + 1)]
    for x, z in cells:
        if (x, z) in g.t:
            plan.fill(x, g(x, z) + 1, z, x, g(x, z) + 3, z, "air")
            plan.set(x, g(x, z), z, "dirt_path" if random.Random(f"t {x},{z}").random() < 0.8 else "coarse_dirt")
    errs = plan.place()
    print(f"  camp: tent (S-02, S-03, G-31), entrance (S-01, G-29), G-30, broken frame (S-04, S-05),"
          f" fallback chest (S-06, map, compass) and G-32, trail north; errors {errs}.")


# ---------------------------------------------------------------- map

def step_map() -> None:
    m = CAMP["map"]
    root = nbt.NBTFile()
    root.name = ""
    data = nbt.TAG_Compound(name="data")
    data.tags.append(nbt.TAG_String(name="dimension", value="minecraft:overworld"))
    data.tags.append(nbt.TAG_Int(name="xCenter", value=m["center"][0]))
    data.tags.append(nbt.TAG_Int(name="zCenter", value=m["center"][1]))
    data.tags.append(nbt.TAG_Byte(name="scale", value=m["scale"]))
    data.tags.append(nbt.TAG_Byte(name="locked", value=0))
    data.tags.append(nbt.TAG_Byte(name="trackingPosition", value=1))
    data.tags.append(nbt.TAG_Byte(name="unlimitedTracking", value=1))
    colors = nbt.TAG_Byte_Array(name="colors")
    colors.value = bytearray(16384)
    data.tags.append(colors)
    data.tags.append(nbt.TAG_List(name="banners", type=nbt.TAG_Compound))
    data.tags.append(nbt.TAG_List(name="frames", type=nbt.TAG_Compound))
    root.tags.append(data)
    root.tags.append(nbt.TAG_Int(name="DataVersion", value=DATA_VERSION))
    out = SAVE / "data" / f"map_{m['id']}.dat"
    with gzip.open(out, "wb") as f:
        root.write_file(fileobj=f)
    print(f"  map: wrote {out} (centre {m['center']}, scale {m['scale']}, {len(m['marks'])} marks).")


# ---------------------------------------------------------------- datapack

def step_gen() -> None:
    ex, ez = L["encounter"]
    hb.write_function("camp/gen/give_map.mcfunction", [
        "# Subject 12's map and compass (debug: the real ones are in the fallback chest).",
        f"give @s minecraft:filled_map[{hb.give_form(map_item())}]",
        "function hewatches:camp/give_compass"], BY)
    hb.write_function("camp/gen/give_compass.mcfunction", [
        "# Subject 12's Compass, the activation item.",
        f"give @s minecraft:recovery_compass[{hb.give_form(COMPASS)}]"], BY)
    hb.write_function("camp/gen/encounter_at.mcfunction", [
        "# Run a function at the treeline north of the camp, on the ground. Macro: {f:\"...\"}",
        f"$execute in minecraft:overworld positioned {ex} 200 {ez} positioned over motion_blocking_no_leaves "
        f"run function $(f)"], BY)
    print("  gen: wrote camp/gen/give_map, give_compass, encounter_at.")


STEPS = {"map": step_map, "camp": step_camp, "gen": step_gen}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=list(STEPS) + ["all"])
    a = ap.parse_args()
    (x1, _, z1), (x2, _, z2) = CAMP["bounds"]["min"], CAMP["bounds"]["max"]
    hb.forceload(x1 - 5, z1 - 40, x2 + 5, z2 + 5)
    try:
        for name in (STEPS if a.step == "all" else [a.step]):
            print(f" {name}")
            STEPS[name]()
    finally:
        hb.forceload(x1 - 5, z1 - 40, x2 + 5, z2 + 5, on=False)
    print("Done.")


if __name__ == "__main__":
    main()
