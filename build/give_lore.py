"""Review lore in-game: give books to the player, or set signs out in a row.

Needs the game running with GDMC-HTTP and a world open.
    python build/give_lore.py W-01 M-04      give these books
    python build/give_lore.py --books        give every book that passes its checks
    python build/give_lore.py --signs        place every sign in a row east of you
                                             (places blocks: use in the hwtest world)
"""

import argparse
import re
import sys

import requests

import hwconfig
import lore


def run(host: str, commands: list[str]) -> list[dict]:
    resp = requests.post(f"{host}/commands", data="\n".join(commands).encode("utf-8"), timeout=30)
    resp.raise_for_status()
    return resp.json()


def player_pos(host: str) -> tuple[int, int, int]:
    text = run(host, ["data get entity @p Pos"])[0].get("message", "")
    nums = re.findall(r"(-?\d+(?:\.\d+)?)d", text)
    if len(nums) < 3:
        sys.exit(f"Could not read the player's position: {text!r}")
    return tuple(int(float(n) // 1) for n in nums[:3])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ids", nargs="*", help="book IDs such as W-01")
    ap.add_argument("--books", action="store_true", help="every book")
    ap.add_argument("--signs", action="store_true", help="place every sign near you")
    args = ap.parse_args()
    host = hwconfig.load()["gdmc"]["host"].rstrip("/")

    books = [i for i in lore.all_ids() if i[0] in "WMXS"] if args.books else [i.upper() for i in args.ids]
    for doc_id in books:
        item = lore.load(doc_id)
        issues = lore.check(item)
        if any("title" in i or "author" in i for i in issues):
            print(f"{doc_id}: skipped ({'; '.join(issues)})")
            continue
        result = run(host, [f"give @p {lore.book_item(item)}"])[0]
        ok = result.get("status") == 1
        print(f"{doc_id}: {'given' if ok else 'FAILED: ' + result.get('message', '')}")

    if args.signs:
        signs = [i for i in lore.all_ids() if i.startswith("G-")]
        x, y, z = player_pos(host)
        cmds = []
        for n, doc_id in enumerate(signs):
            sx, sz = x + 3 + (n % 10) * 2, z + (n // 10) * 3
            cmds.append(f"setblock {sx} {y} {sz} minecraft:oak_sign[rotation=4]{lore.sign_nbt(lore.load(doc_id))} replace")
        results = run(host, cmds)
        for doc_id, r in zip(signs, results):
            if r.get("status") != 1:
                print(f"{doc_id}: FAILED: {r.get('message', '')}")
        print(f"Placed {sum(r.get('status') == 1 for r in results)} of {len(signs)} signs east of you, "
              "10 per row, G-01 nearest. They face west, toward you.")


if __name__ == "__main__":
    main()
