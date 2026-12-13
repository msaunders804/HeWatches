"""Turn lore/<ID>.txt into in-game books and signs. Library for build scripts.

    import lore
    book = lore.load("W-05")
    lore.book_item(book)      -> 'minecraft:written_book[...]'  (for /give, chests)
    lore.book_components(book) -> '{...}'  components SNBT (for lectern Book data)
    sign = lore.load("G-06")
    lore.sign_nbt(sign)       -> '{front_text:{...},is_waxed:1b}'  (sign block data)

Placeholders are filled in here, at build time, from config:
    [PLAYER], [DOMAIN]  from `placeholders` (put real values in config/world.local.yaml)
    [X] [Y] [Z]         from the location whose `lore_coords_in` lists this ID
Every book carries custom_data {hw_lore:"W-05"} so the datapack can tell which
book she picked up.

Run directly to check every lore file:
    python build/lore.py           fit report (titles, page length, sign width)
"""

import re
import sys

import hwconfig

LORE = hwconfig.REPO / "lore"
TITLE_MAX = 32          # written_book_content title limit
PAGE_WIDTH_PX = 114     # book page text width
PAGE_LINES = 14         # lines visible on a book page
SIGN_WIDTH_PX = 90      # sign line width

# Default font advance widths in pixels (glyph + 1 spacing). Unlisted: 6.
_W = {**{c: 2 for c in "i!.,:;|'"}, **{c: 3 for c in "l`"}, **{c: 4 for c in 'It[] "()*'},
      **{c: 5 for c in "fk<>{}"}, **{c: 7 for c in "@~"}, "█": 9}


def text_width(s: str) -> int:
    return sum(_W.get(c, 6) for c in s)


def load(doc_id: str) -> dict:
    path = LORE / f"{doc_id}.txt"
    if not path.exists():
        sys.exit(f"No lore file {path.name}. Run python build/split_lore.py first.")
    item = {"id": doc_id, "pages": [], "lines": []}
    section = None
    buf: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("# GENERATED"):
            continue
        if raw.startswith("=== "):
            if section == "page":
                item["pages"].append("\n".join(buf))
            section, buf = ("page" if raw.startswith("=== page") else "lines"), []
            continue
        if section is None:
            key, _, value = raw.partition(": ")
            item[key.strip()] = value.strip()
        else:
            buf.append(raw)
    if section == "page":
        item["pages"].append("\n".join(buf))
    elif section == "lines":
        item["lines"] = buf
    return item


def all_ids() -> list[str]:
    return sorted(p.stem for p in LORE.glob("*.txt"))


def placeholders(doc_id: str) -> dict[str, str]:
    cfg = hwconfig.load()
    values = {f"[{k}]": str(v) for k, v in (cfg.get("placeholders") or {}).items()}
    for loc in (cfg.get("locations") or {}).values():
        if doc_id in (loc.get("lore_coords_in") or []):
            x, y, z = loc["lore_coords"]
            values.update({"[X]": str(x), "[Y]": str(y), "[Z]": str(z)})
    return values


def fill(text: str, doc_id: str) -> str:
    for key, value in placeholders(doc_id).items():
        text = text.replace(key, value)
    left = re.findall(r"\[(?:X|Y|Z|PLAYER|DOMAIN)\]", text)
    if left:
        sys.exit(f"{doc_id}: no value for {', '.join(sorted(set(left)))} in config.")
    return text


def snbt_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def page_component(page: str) -> str:
    """A page as a text component list; *italic* spans become italic."""
    parts = re.split(r"(\*[^*\n]+\*)", page)
    out = ['""']
    for part in parts:
        if not part:
            continue
        if part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"{{text:{snbt_str(part[1:-1])},italic:true}}")
        else:
            out.append(snbt_str(part))
    return "[" + ",".join(out) + "]"


def book_components(book: dict) -> str:
    if book.get("type") != "book":
        sys.exit(f"{book['id']} is not a book.")
    if not book.get("author"):
        sys.exit(f"{book['id']}: no author in the doc ('Signed: ...').")
    pages = ",".join(page_component(fill(p, book["id"])) for p in book["pages"])
    return ("{\"minecraft:written_book_content\":{"
            f"title:{snbt_str(book['title'])},author:{snbt_str(book['author'])},pages:[{pages}]}},"
            f"\"minecraft:custom_data\":{{hw_lore:{snbt_str(book['id'])}}}}}")


def book_item(book: dict) -> str:
    comps = book_components(book)[1:-1].replace('"minecraft:written_book_content":', "minecraft:written_book_content=") \
        .replace(',"minecraft:custom_data":', ",minecraft:custom_data=")
    return f"minecraft:written_book[{comps}]"


def sign_nbt(sign: dict, waxed: bool = True) -> str:
    if sign.get("type") != "sign":
        sys.exit(f"{sign['id']} is not a sign.")
    lines = [fill(l, sign["id"]) for l in sign["lines"]]
    if len(lines) > 4:
        sys.exit(f"{sign['id']}: {len(lines)} lines, a sign holds 4.")
    lines += [""] * (4 - len(lines))
    msgs = ",".join(snbt_str(l) for l in lines)
    return f"{{front_text:{{messages:[{msgs}]}},is_waxed:{'1b' if waxed else '0b'}}}"


def page_lines(page: str) -> int:
    """Lines a page takes in the book, wrapping words at PAGE_WIDTH_PX."""
    total = 0
    for para in page.replace("*", "").split("\n"):
        width, lines = 0, 1
        for word in para.split(" "):
            w = text_width(word)
            if width and width + text_width(" ") + w > PAGE_WIDTH_PX:
                lines, width = lines + 1, w
            else:
                width += (text_width(" ") if width else 0) + w
        total += lines
    return total


def check(item: dict) -> list[str]:
    issues = []
    if item.get("type") == "book":
        if len(item["title"]) > TITLE_MAX:
            issues.append(f"title is {len(item['title'])} characters, the limit is {TITLE_MAX}")
        if not item.get("author"):
            issues.append("no author")
        for i, p in enumerate(item["pages"], 1):
            n = page_lines(p)
            if n > PAGE_LINES:
                issues.append(f"page {i} needs about {n} lines, a page shows {PAGE_LINES}")
    else:
        for line in item["lines"]:
            if "[" not in line and text_width(line) > SIGN_WIDTH_PX:
                issues.append(f"line '{line}' is about {text_width(line)} px wide, a sign fits {SIGN_WIDTH_PX}")
    return issues


def main() -> None:
    ids = all_ids()
    if not ids:
        sys.exit("lore/ is empty. Run python build/split_lore.py first.")
    bad = 0
    for doc_id in ids:
        for issue in check(load(doc_id)):
            print(f"{doc_id}: {issue}")
            bad += 1
    cfg = hwconfig.load().get("placeholders") or {}
    if cfg.get("PLAYER") == "Player" or cfg.get("DOMAIN") == "example.com":
        print("Note: [PLAYER] / [DOMAIN] still use stand-in values. Real ones go in config/world.local.yaml.")
    print(f"Checked {len(ids)} lore files: {bad} issue(s).")


if __name__ == "__main__":
    main()
