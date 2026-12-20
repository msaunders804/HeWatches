"""Shared helpers for the location build scripts (lab, camp, act 4 sites, arena).

    ground = Ground("lab", x1, z1, x2, z2)   top ground block Y per column, read once and cached in
                                             build/data/<name>_ground.json (committed), so reruns agree
    lectern_block(doc_id, facing)            (block, state, data) for a lectern holding a lore book
    sign_data(doc_id)                        sign block data for a lore sign
    item(id, count, **components)            item SNBT for chest contents
    chest_data(items, name=None)             chest block data
    write_function(rel_path, lines, by)      write a GENERATED datapack function
"""

import json

import hwconfig
import hwgdmc as gd
import lore

FUNC_DIR = hwconfig.REPO / "datapack" / "data" / "hewatches" / "function"
DATA_DIR = hwconfig.REPO / "build" / "data"

# Blocks that are not ground: plants, snow, our own furniture.
NOT_GROUND_SUFFIX = ("_sign", "lectern", "_carpet", "_flower", "_sapling", "_button", "torch", "lantern")
NOT_GROUND = {"air", "cave_air", "short_grass", "tall_grass", "fern", "large_fern", "dandelion", "poppy",
              "blue_orchid", "allium", "azure_bluet", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip",
              "oxeye_daisy", "cornflower", "lily_of_the_valley", "sweet_berry_bush", "snow", "dead_bush",
              "wildflowers", "leaf_litter", "bush", "firefly_bush", "short_dry_grass", "tall_dry_grass",
              "pink_petals", "brown_mushroom", "red_mushroom", "water", "lava", "vine", "glow_lichen",
              "pumpkin", "melon", "sugar_cane", "cactus", "bamboo", "moss_carpet", "cobweb", "fire"}


def is_ground(block_id: str) -> bool:
    b = block_id.split(":")[-1]
    return not (b in NOT_GROUND or b.endswith(NOT_GROUND_SUFFIX) or gd.is_tree(block_id))


class Ground:
    """Top ground block Y for every column in a box, ignoring trees and plants.
    Read once (before the site is built) and kept in build/data/<name>_ground.json."""

    def __init__(self, name: str, x1: int, z1: int, x2: int, z2: int, ylo: int = 60, yhi: int = 160):
        self.path = DATA_DIR / f"{name}_ground.json"
        self.t: dict[tuple[int, int], int] = {}
        if self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self.t = {tuple(int(n) for n in k.split(",")): v for k, v in raw.items()}
            if all((x, z) in self.t for x in (x1, x2) for z in (z1, z2)):
                return
        print(f"  reading the ground once (saved to build/data/{self.path.name})...")
        hm = gd.heightmap(x1, z1, x2, z2, "MOTION_BLOCKING_NO_LEAVES")
        hi = min(yhi, max(hm(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)) + 1)
        lo = max(ylo, min(hm(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)) - 12)
        tops: dict[tuple[int, int], int] = {}
        for sx in range(x1, x2 + 1, 32):                         # in slabs, to keep each read small
            ex = min(x2, sx + 31)
            blocks = gd.read_blocks(sx, lo, z1, ex, hi, z2, state=False)
            for (x, y, z), b in blocks.items():
                if is_ground(b["id"]) and y > tops.get((x, z), -999):
                    tops[(x, z)] = y
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                self.t.setdefault((x, z), tops.get((x, z), hm(x, z) - 1))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({f"{x},{z}": y for (x, z), y in sorted(self.t.items())},
                                        separators=(",", ":")), encoding="utf-8")

    def __call__(self, x: int, z: int) -> int:
        return self.t[(x, z)]

    def median(self, x1, z1, x2, z2) -> int:
        ys = sorted(self.t[(x, z)] for x in range(x1, x2 + 1) for z in range(z1, z2 + 1))
        return ys[len(ys) // 2]


def snbt(s: str) -> str:
    return lore.snbt_str(s)


def lectern_block(doc_id: str, facing: str) -> tuple[str, dict, str]:
    comps = lore.book_components(lore.load(doc_id))
    return ("lectern", {"facing": facing, "has_book": True, "powered": False},
            f'{{Book:{{id:"minecraft:written_book",count:1,components:{comps}}},Page:0}}')


def sign_data(doc_id: str) -> str:
    return lore.sign_nbt(lore.load(doc_id))


def book_entry(doc_id: str, slot: int) -> str:
    comps = lore.book_components(lore.load(doc_id))
    return f'{{Slot:{slot}b,id:"minecraft:written_book",count:1,components:{comps}}}'


def item(item_id: str, count: int = 1, components: str = "") -> dict:
    """An item for chest_data: components is the SNBT body inside {...}, e.g.
    '"minecraft:item_name":"Keycard"'."""
    return {"id": item_id if ":" in item_id else "minecraft:" + item_id, "count": count, "components": components}


def chest_data(items: list, name: str | None = None, books: dict | None = None) -> str:
    """Chest block data. items: list of item() dicts, slot = index unless 'slot' is set.
    books: {slot: doc_id} lore books."""
    parts = []
    for i, it in enumerate(items):
        slot = it.get("slot", i)
        comp = f",components:{{{it['components']}}}" if it.get("components") else ""
        parts.append(f'{{Slot:{slot}b,id:"{it["id"]}",count:{it["count"]}{comp}}}')
    for slot, doc_id in (books or {}).items():
        parts.append(book_entry(doc_id, slot))
    name_part = f",CustomName:{snbt(name)}" if name else ""
    return f"{{Items:[{','.join(parts)}]{name_part}}}"


def write_function(rel_path: str, lines: list[str], by: str) -> None:
    path = FUNC_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"# GENERATED by {by} from config/. Do not edit: edit config and rerun.\n" + "\n".join(lines) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def forceload(x1, z1, x2, z2, on: bool = True) -> None:
    """Keep a site's chunks loaded while it is built (blocks only place in loaded chunks)."""
    gd.command(f"forceload {'add' if on else 'remove'} {x1} {z1} {x2} {z2}")


def vein(**faces) -> dict:
    st = {d: False for d in ("down", "up", "north", "south", "east", "west")}
    st.update(faces)
    st["waterlogged"] = False
    return st


def give_form(components: str) -> str:
    """Turn container-style components ('"minecraft:a":1,"minecraft:b":{...}') into the
    item-stack argument form used by /give ('minecraft:a=1,minecraft:b={...}'), top level only."""
    out, depth, i, s = [], 0, 0, components
    while i < len(s):
        c = s[i]
        if c == '"' and depth == 0 and s.startswith('"minecraft:', i):
            j = s.index('"', i + 1)
            if s[j + 1:j + 2] == ":":
                out.append(s[i + 1:j] + "=")
                i = j + 2
                continue
        if c == '"':                                                   # copy a whole string
            j = i + 1
            while s[j] != '"':
                j += 2 if s[j] == "\\" else 1
            out.append(s[i:j + 1])
            i = j + 1
            continue
        depth += c in "{[" 
        depth -= c in "}]"
        out.append(c)
        i += 1
    return "".join(out)
