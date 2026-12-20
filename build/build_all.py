"""Rebuild every location and regenerate every datapack function, in order.

Use it to reset hwseed for a fresh playthrough (every lectern gets its book back, every chest
its contents), after any config or doc change, and before packaging.
Run with the game open in hwseed, then /reload and /function hewatches:debug/new_game.

    python build/build_all.py            everything
    python build/build_all.py --gen      only the generators (no game needed except arena/gen_story caches)
"""

import argparse
import subprocess
import sys

import hwconfig

PY = sys.executable
B = hwconfig.REPO / "build"
GEN = [["split_lore.py"], ["gen_lines.py"], ["gen_zones.py"], ["gen_mimic.py"], ["lab.py", "gen"],
       ["camp.py", "gen"], ["act4.py", "gen"], ["arena.py", "gen"], ["gen_story.py"], ["gen_site.py"]]
WORLD = [["commune.py", "all"], ["lab.py", "road"], ["lab.py", "site"], ["lab.py", "facility"], ["camp.py", "camp"],
         ["act4.py", "portals"], ["act4.py", "outpost"], ["arena.py", "shaft"], ["arena.py", "deck"]]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gen", action="store_true", help="generators only")
    a = ap.parse_args()
    for step in GEN + ([] if a.gen else WORLD):
        print(f"== {' '.join(step)}")
        subprocess.run([PY, str(B / step[0]), *step[1:]], check=True)
    if not a.gen:
        print("== Subject 12's map file is not rewritten here (the game keeps its own copy once seen).")
        print("   To reset it: close the world, delete saves/hwseed/data/map_1313.dat, then python build/camp.py map.")
    print("All done. In-game: /reload, then /function hewatches:debug/new_game")


if __name__ == "__main__":
    main()
