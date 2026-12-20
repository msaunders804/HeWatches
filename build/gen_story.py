"""Generate the story's config-dependent datapack functions (story/gen/, debug/gen/, commune/loop_*).

No game needed, except that the spawn-ruin sign positions come from the commune's
cached ground (build/data/commune_ground.json, committed).

    python build/gen_story.py        then /reload

Writes:
  story/gen/setup_spawn     world spawn and her spawn point at the spawn ruin
  story/gen/to_spawn        teleport the running player to the spawn ruin, facing south (the Loop)
  story/gen/respawn_lab, respawn_camp (respawn_city comes from arena.py)
  story/gen/away_from_lab   returns 1 when the running player is 70+ blocks from the lab (C-04)
  debug/gen/goto_<site>     teleport there, for testing
  commune/loop_signs        the Loop: G-37 to G-40 replace G-01 to G-03 at spawn
  commune/loop_signs_remove put G-01 to G-03 back (new game)
"""

import hwconfig
import hwbuild as hb
import lore
from commune import LAYOUT, tops

CFG = hwconfig.load()
LOCS = CFG["locations"]
BY = "build/gen_story.py"


def main() -> None:
    sx, sy, sz = CFG["world"]["spawn"]
    hb.write_function("story/gen/setup_spawn.mcfunction", [
        f"setworldspawn {sx} {sy} {sz} 0 0",
        f"spawnpoint @a {sx} {sy} {sz} 0 0"], BY)
    hb.write_function("story/gen/to_spawn.mcfunction", [
        "# The Loop: she wakes where she first woke, facing south (G-01 is the first thing she sees).",
        f"execute in minecraft:overworld positioned {sx}.5 200 {sz}.5 positioned over motion_blocking_no_leaves "
        "run tp @s ~ ~ ~ 0 0",
        f"spawnpoint @s {sx} {sy} {sz} 0 0"], BY)
    for site in ("lab", "camp"):
        x, y, z = LOCS[site]["respawn"]
        hb.write_function(f"story/gen/respawn_{site}.mcfunction", [f"spawnpoint @a {x} {y} {z}"], BY)
    lx, ly, lz = LOCS["lab"]["origin"]
    hb.write_function("story/gen/away_from_lab.mcfunction", [
        f"execute in minecraft:overworld positioned {lx} {ly} {lz} unless entity @s[distance=..70] run return 1",
        "return 0"], BY)

    cx, cy, cz = LOCS["camp"]["origin"]
    hb.write_function("story/gen/away_from_camp.mcfunction", [
        f"execute in minecraft:overworld positioned {cx} {cy} {cz} unless entity @s[distance=..150] run return 1",
        "return 0"], BY)

    goto = {"spawn": (sx, sy + 1, sz), "commune": tuple(LOCS["commune"]["origin"]),
            "lab": tuple(LOCS["lab"]["respawn"]), "archive_door": (LAYOUT_LAB_DOOR()),
            "camp": tuple(LOCS["camp"]["respawn"]), "portal_1": tuple(LOCS["ruined_portal_1"]["origin"]),
            "portal_2": tuple(LOCS["ruined_portal_2"]["origin"]), "portal_3": tuple(LOCS["ruined_portal_3"]["origin"]),
            "outpost": tuple(LOCS["outpost"]["origin"]), "shaft": shaft_top_door(),
            "deck": tuple(LOCS["ancient_city"]["respawn"])}
    for name, (x, y, z) in goto.items():
        hb.write_function(f"debug/gen/goto_{name}.mcfunction", [
            f"# Debug: teleport to {name}.",
            f"execute in minecraft:overworld positioned {x} 320 {z} positioned over motion_blocking_no_leaves "
            f"run tp @s ~ ~ ~" if name in ("portal_1", "portal_2", "portal_3", "outpost", "commune") else
            f"execute in minecraft:overworld run tp @s {x} {y} {z}"], BY)

    # The Loop signs, at the spawn ruin's sign spots (see commune.py step_spawn_ruin).
    t = tops()
    (x1, z1), (x2, z2) = LAYOUT["spawn_ruin"]["min"], LAYOUT["spawn_ruin"]["max"]
    cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
    spots = {"G-01": (cx, t[(cx, z2)] + 2, z2 - 1, "north"), "G-02": (x2 - 1, t[(x2, cz)] + 2, cz, "west"),
             "G-03": (cx - 3, t[(cx - 3, z1)] + 2, z1 - 1, "north")}
    extra = (x2 - 1, t[(x2, cz + 1)] + 2, cz + 1, "west")              # G-39, beside G-38 on the tally wall
    sign = lambda doc, x, y, z, f: (f"setblock {x} {y} {z} minecraft:spruce_wall_sign[facing={f}]"
                                    f"{lore.sign_nbt(lore.load(doc))} replace")
    loop = ["# The Loop: the spawn signs now speak to Subject 14."]
    for new, old in (("G-37", "G-01"), ("G-38", "G-02"), ("G-40", "G-03")):
        loop.append(sign(new, *spots[old]))
    loop.append(sign("G-39", *extra))
    hb.write_function("commune/loop_signs.mcfunction", loop, BY)
    restore = ["# New game: the original spawn signs G-01 to G-03."]
    restore += [sign(doc, *p) for doc, p in spots.items()]
    restore.append(f"setblock {extra[0]} {extra[1]} {extra[2]} minecraft:air replace")
    hb.write_function("commune/loop_signs_remove.mcfunction", restore, BY)
    print(f"Wrote story/gen (spawn, respawns, lab distance), {len(goto)} debug/gen/goto_* and the loop signs.")


def LAYOUT_LAB_DOOR():
    L = LOCS["lab"]["layout"]
    x, z = L["archive_door"]
    return (x + 1, L["floor_y"] + 1, z)


def shaft_top_door():
    import arena
    (x, z), y = arena.shaft_door()
    return (x, y + 1, z + 2)


if __name__ == "__main__":
    main()
