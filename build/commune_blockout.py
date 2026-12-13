"""Blockout of the commune layout: colored outlines and posts on top of the ground.

A preview, not the build. Everything comes from `locations.commune.layout` and
`mimic.points` in config. Before placing anything it records every block it is
about to replace in build/.snapshots/, so --undo restores the world exactly.

Run with the game open in hwseed (Spectator mode is easiest to look around):
    python build/commune_blockout.py          place the blockout
    python build/commune_blockout.py --undo   put every original block back

Key (height above ground):
    wall       gray concrete, 2       gates      gold block posts, 4
    chapel     white concrete, 5      elders'    blue concrete, 4
    school     yellow concrete, 3     Wren       light blue concrete, 6 (two floors)
    burned     black concrete, 2      houses     brown concrete, 3
    square     smooth stone, flat     wheat      lime carpet outline
    graveyard  dark gray concrete, 1  spawn ruin mossy cobblestone, 2
    lava pool  orange outline (fill)  pit        red outline (fence)
    Mimic      red wool pillar, 3     signs/path oak fence post, 2
Every feature gets a label sign on top.
"""

import argparse
import json
import sys

import requests

import hwconfig

SNAP = hwconfig.REPO / "build" / ".snapshots" / "commune_blockout.json"


def heightmap(host, x1, z1, x2, z2):
    r = requests.get(f"{host}/heightmap", params={"type": "MOTION_BLOCKING_NO_PLANTS", "x": x1, "z": z1,
                                                   "dx": x2 - x1 + 1, "dz": z2 - z1 + 1}, timeout=120)
    r.raise_for_status()
    return r.json()  # [dx][dz], feet Y (first open block above ground)


def read_blocks(host, x1, y1, z1, x2, y2, z2):
    r = requests.get(f"{host}/blocks", params={"x": x1, "y": y1, "z": z1, "dx": x2 - x1 + 1, "dy": y2 - y1 + 1,
                                                "dz": z2 - z1 + 1, "includeState": "true", "includeData": "true"},
                     timeout=300)
    r.raise_for_status()
    return r.json()


def put_blocks(host, blocks):
    for i in range(0, len(blocks), 4000):
        r = requests.put(f"{host}/blocks", params={"doBlockUpdates": "false", "spawnDrops": "false"},
                         json=blocks[i:i + 4000], timeout=300)
        r.raise_for_status()
        bad = [x for x in r.json() if x.get("status") not in (0, 1)]
        if bad:
            print(f"  {len(bad)} placement error(s), first: {bad[0]}")


def plan(layout, points, ground):
    """List of (x, y, z, block id, extra) for the whole blockout."""
    out = []

    def g(x, z):
        return ground(x, z)

    def outline(b, block, h):
        (x1, z1), (x2, z2) = b["min"], b["max"]
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    for dy in range(h):
                        out.append((x, g(x, z) + dy, z, block))

    def flat(b, block):
        (x1, z1), (x2, z2) = b["min"], b["max"]
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                out.append((x, g(x, z) - 1, z, block))  # replaces the top ground block

    def post(x, z, block, h):
        for dy in range(h):
            out.append((x, g(x, z) + dy, z, block))
        return g(x, z) + h

    def label(x, z, y, *lines):
        msgs = ",".join(f'"{l}"' for l in (list(lines) + ["", "", "", ""])[:4])
        out.append((x, y, z, "minecraft:oak_sign", {"rotation": "0"}, f"{{front_text:{{messages:[{msgs}]}},is_waxed:1b}}"))

    def boxlabel(b, h, *lines):
        (x1, z1), (x2, z2) = b["min"], b["max"]
        x, z = (x1 + x2) // 2, z2
        label(x, z, g(x, z) + h, *lines)

    outline(layout["wall"], "minecraft:gray_concrete", 2)
    for name, (x, z) in layout["gates"].items():
        top = post(x, z, "minecraft:gold_block", 4)
        label(x, z, top, f"{name.upper()} GATE")
    for key, block, h, lines in [
        ("chapel", "minecraft:white_concrete", 5, ("CHAPEL", "W-03")),
        ("elders_hall", "minecraft:blue_concrete", 4, ("ELDERS' HALL", "W-05")),
        ("schoolhouse", "minecraft:yellow_concrete", 3, ("SCHOOLHOUSE", "W-01")),
        ("wren_house", "minecraft:light_blue_concrete", 6, ("WREN'S HOUSE", "W-02 W-04")),
        ("graveyard", "minecraft:gray_concrete", 1, ("GRAVEYARD", "G-14")),
        ("spawn_ruin", "minecraft:mossy_cobblestone", 2, ("SPAWN RUIN", "G-01 to G-04")),
    ]:
        outline(layout[key], block, h)
        boxlabel(layout[key], h, *lines)
    for name, b in layout["burned"].items():
        outline(b, "minecraft:black_concrete", 2)
        boxlabel(b, 2, "BURNED", name.upper())
    for name, b in layout["houses"].items():
        outline(b, "minecraft:brown_concrete", 3)
        boxlabel(b, 3, "HOUSE", name.upper())
    flat(layout["square"], "minecraft:smooth_stone")
    boxlabel(layout["square"], 0, "SQUARE", "G-06")
    outline(layout["wheat"], "minecraft:lime_carpet", 1)
    boxlabel(layout["wheat"], 1, "WHEAT")
    outline(layout["fill_lava"], "minecraft:orange_concrete", 1)
    boxlabel(layout["fill_lava"], 1, "LAVA POOL", "TO FILL")
    outline(layout["fence_pit"], "minecraft:red_concrete", 1)
    boxlabel(layout["fence_pit"], 1, "THE PIT", "TO FENCE")
    x, z = layout["scorch_east_wall"]
    label(x - 1, z, post(x - 1, z, "minecraft:oak_fence", 2), "SCORCH", "G-08")
    x, z = layout["path_out"]
    label(x, z, post(x, z, "minecraft:oak_fence", 2), "W-06", "PATH OUT")
    for sid, (x, z) in layout["road_signs"].items():
        label(x, z, post(x, z, "minecraft:oak_fence", 2), sid)
    for p in points:
        x, _, z = p["pos"]
        label(x, z, post(x, z, "minecraft:red_wool", 3), "MIMIC", p["id"].upper())
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--undo", action="store_true", help="restore the original blocks")
    args = ap.parse_args()
    cfg = hwconfig.load()
    host = cfg["gdmc"]["host"].rstrip("/")

    if args.undo:
        if not SNAP.exists():
            sys.exit("No blockout snapshot: nothing to undo.")
        blocks = json.loads(SNAP.read_text(encoding="utf-8"))
        put_blocks(host, blocks)
        SNAP.unlink()
        print(f"Restored {len(blocks)} original blocks. Blockout removed.")
        return

    if SNAP.exists():
        sys.exit("A blockout is already placed. Run with --undo first, then place again.")
    layout = cfg["locations"]["commune"]["layout"]
    points = [p for p in cfg["mimic"]["points"]]

    # Ground heights for the whole area in one request.
    xs = [cfg["locations"]["commune"]["bounds"]["min"][0], cfg["locations"]["commune"]["bounds"]["max"][0]]
    zs = [cfg["locations"]["commune"]["bounds"]["min"][2], cfg["locations"]["commune"]["bounds"]["max"][2]]
    for p in points:
        xs.append(p["pos"][0]); zs.append(p["pos"][2])
    for b in (layout["spawn_ruin"],):
        xs += [b["min"][0], b["max"][0]]; zs += [b["min"][1], b["max"][1]]
    for x, z in list(layout["road_signs"].values()) + [layout["path_out"]]:
        xs.append(x); zs.append(z)
    X1, X2, Z1, Z2 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1
    hm = heightmap(host, X1, Z1, X2, Z2)
    probe = hm[layout["square"]["min"][0] - X1][layout["square"]["min"][1] - Z1]
    if probe < 60:
        sys.exit(f"Ground at the square is Y {probe}: this is not the hwseed world. Open hwseed and retry.")

    def ground(x, z):
        return hm[x - X1][z - Z1]

    items = plan(layout, points, ground)
    # Snapshot exactly the positions we will change.
    positions = {(i[0], i[1], i[2]) for i in items}
    snap = []
    by_col = {}
    for x, y, z in positions:
        by_col.setdefault((x // 16, z // 16), []).append((x, y, z))
    for cols in by_col.values():
        x1, x2 = min(p[0] for p in cols), max(p[0] for p in cols)
        y1, y2 = min(p[1] for p in cols), max(p[1] for p in cols)
        z1, z2 = min(p[2] for p in cols), max(p[2] for p in cols)
        for b in read_blocks(host, x1, y1, z1, x2, y2, z2):
            if (b["x"], b["y"], b["z"]) in positions:
                snap.append(b)
    if len(snap) != len(positions):
        sys.exit(f"Snapshot incomplete ({len(snap)} of {len(positions)}): nothing placed.")
    SNAP.parent.mkdir(parents=True, exist_ok=True)
    SNAP.write_text(json.dumps(snap), encoding="utf-8")

    blocks = []
    for it in items:
        x, y, z, block = it[:4]
        b = {"x": x, "y": y, "z": z, "id": block}
        if len(it) > 4:
            b["state"], b["data"] = it[4], it[5]
        blocks.append(b)
    put_blocks(host, blocks)
    print(f"Placed {len(blocks)} blockout blocks (originals saved; undo with --undo).")
    sx, sy, sz = cfg["world"]["spawn"]
    print(f"Look from above: /gamemode spectator then /tp @s -3440 150 300 facing -3440 95 301")


if __name__ == "__main__":
    main()
