"""Block plans for the build scripts: collect blocks in memory, then place them in one go.

A Plan maps (x, y, z) to a block. Later sets win, so a step can clear a volume to
air first and then build into it. Frame turns building-local coordinates
(u across the door wall, v from the door wall inward) into world coordinates, so
one furniture layout works whichever way a door faces.
"""

import hwgdmc as gd

DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}
ROTATION = {"south": 0, "west": 4, "north": 8, "east": 12}   # standing sign rotation that faces this way

# Blocks a fence or pane connects to (besides its own kind).
SOLID_SUFFIXES = ("planks", "_log", "_wood", "bricks", "cobblestone", "stone", "blackstone", "deepslate",
                  "andesite", "coal_block", "tuff", "_tiles")


class Plan:
    def __init__(self):
        self.blocks: dict[tuple[int, int, int], dict] = {}

    def set(self, x, y, z, block, state=None, data=None):
        if ":" not in block:
            block = "minecraft:" + block
        b = {"x": x, "y": y, "z": z, "id": block}
        if state:
            b["state"] = {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in state.items()}
        if data:
            b["data"] = data
        self.blocks[(x, y, z)] = b

    def fill(self, x1, y1, z1, x2, y2, z2, block, state=None):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.set(x, y, z, block, state)

    def get(self, x, y, z) -> str:
        b = self.blocks.get((x, y, z))
        return b["id"].split(":")[-1] if b else ""

    def connect(self):
        """Set fence and glass pane arms from their planned neighbours."""
        for (x, y, z), b in self.blocks.items():
            name = b["id"].split(":")[-1]
            fence = name.endswith("_fence")
            pane = name.endswith("glass_pane")
            if not (fence or pane):
                continue
            st = dict(b.get("state", {}))
            for d, (dx, dz) in DIRS.items():
                n = self.get(x + dx, y, z + dz)
                same = n.endswith("_fence") or n.endswith("_fence_gate") if fence else n.endswith("glass_pane")
                st[d] = "true" if same or (n.endswith(SOLID_SUFFIXES) and "stairs" not in n and "slab" not in n) \
                    else "false"
            b["state"] = st

    def place(self) -> int:
        self.connect()
        return gd.put_blocks(list(self.blocks.values()))


class Frame:
    """Local building coordinates. The door wall is v = 0, the back wall v = D - 1;
    u runs left to right as seen from outside the door, looking in."""

    def __init__(self, rect, door: str):
        (self.x1, self.z1), (self.x2, self.z2) = rect["min"], rect["max"]
        self.door = door
        if door in ("north", "south"):
            self.W, self.D = self.x2 - self.x1 + 1, self.z2 - self.z1 + 1
        else:
            self.W, self.D = self.z2 - self.z1 + 1, self.x2 - self.x1 + 1
        self.inward = OPPOSITE[door]
        right = {"south": "east", "north": "west", "east": "north", "west": "south"}[door]
        self.names = {"in": self.inward, "out": door, "right": right, "left": OPPOSITE[right]}

    def xz(self, u, v):
        if self.door == "south":
            return self.x1 + u, self.z2 - v
        if self.door == "north":
            return self.x2 - u, self.z1 + v
        if self.door == "east":
            return self.x2 - v, self.z2 - u
        return self.x1 + v, self.z1 + u                     # west

    def dir(self, local: str) -> str:
        return self.names[local]

    def axis(self, along: str) -> str:
        """World axis ('x' or 'z') of a local axis 'u' or 'v'."""
        d = self.dir("right" if along == "u" else "in")
        return "x" if d in ("east", "west") else "z"


def gable_roof(plan: Plan, rect, y0: int, stairs: str, ridge: str, gable: str, skip=lambda: False):
    """A gable roof with a one-block overhang. The ridge runs along the footprint's
    longer side. skip() returning True leaves a hole (decay)."""
    (x1, z1), (x2, z2) = rect["min"], rect["max"]
    along_x = (x2 - x1) >= (z2 - z1)
    lo, hi = (z1 - 1, z2 + 1) if along_x else (x1 - 1, x2 + 1)
    a1, a2 = (x1 - 1, x2 + 1) if along_x else (z1 - 1, z2 + 1)
    i = 0
    while lo + i < hi - i:
        y = y0 + i
        for a in range(a1, a2 + 1):
            for c, facing in ((lo + i, "south" if along_x else "east"), (hi - i, "north" if along_x else "west")):
                x, z = (a, c) if along_x else (c, a)
                if not skip():
                    plan.set(x, y, z, stairs, {"facing": facing, "half": "bottom", "shape": "straight"})
        for c in range(lo + i + 1, hi - i):                 # gable ends under this layer
            for a in ((x1, x2) if along_x else (z1, z2)):
                x, z = (a, c) if along_x else (c, a)
                plan.set(x, y, z, gable)
        i += 1
    if lo + i == hi - i:
        for a in range(a1, a2 + 1):
            x, z = (a, lo + i) if along_x else (lo + i, a)
            if not skip():
                plan.set(x, y0 + i, z, ridge)
