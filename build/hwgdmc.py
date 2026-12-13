"""Small GDMC-HTTP helpers shared by the build scripts (read terrain, read and place blocks)."""

import requests

import hwconfig

HOST = hwconfig.load()["gdmc"]["host"].rstrip("/")


def heightmap(x1: int, z1: int, x2: int, z2: int, kind: str = "MOTION_BLOCKING_NO_PLANTS") -> "Heights":
    """Feet Y (first open block above the ground) for every column in the box."""
    r = requests.get(f"{HOST}/heightmap", params={"type": kind, "x": x1, "z": z1,
                                                   "dx": x2 - x1 + 1, "dz": z2 - z1 + 1}, timeout=300)
    r.raise_for_status()
    return Heights(x1, z1, r.json())


class Heights:
    def __init__(self, x1, z1, grid):
        self.x1, self.z1, self.grid = x1, z1, grid

    def __call__(self, x: int, z: int) -> int:
        return self.grid[x - self.x1][z - self.z1]


def read_blocks(x1, y1, z1, x2, y2, z2, state=True, data=False) -> dict:
    """{(x, y, z): block dict with id, state, data} for the box."""
    r = requests.get(f"{HOST}/blocks", params={"x": x1, "y": y1, "z": z1, "dx": x2 - x1 + 1, "dy": y2 - y1 + 1,
                                                "dz": z2 - z1 + 1, "includeState": str(state).lower(),
                                                "includeData": str(data).lower()}, timeout=600)
    r.raise_for_status()
    return {(b["x"], b["y"], b["z"]): b for b in r.json()}


def put_blocks(blocks: list[dict], updates: bool = False) -> int:
    """Place blocks ({x, y, z, id, state?, data?}). updates=True lets fences connect,
    leaves notice, etc. Returns the number of errors."""
    errors = 0
    for i in range(0, len(blocks), 4000):
        r = requests.put(f"{HOST}/blocks", params={"doBlockUpdates": str(updates).lower(), "spawnDrops": "false"},
                         json=blocks[i:i + 4000], timeout=600)
        r.raise_for_status()
        bad = [x for x in r.json() if x.get("status") not in (0, 1)]
        if bad and not errors:
            print(f"  placement error, first: {bad[0]}")
        errors += len(bad)
    return errors


def command(cmd: str) -> dict:
    r = requests.post(f"{HOST}/commands", data=cmd.encode("utf-8"), timeout=60)
    r.raise_for_status()
    return r.json()[0]


def is_tree(block_id: str) -> bool:
    b = block_id.split(":")[-1]
    return (b.endswith("_log") or b.endswith("_wood") or b.endswith("_leaves") or b == "bee_nest"
            or b == "vine" or b.endswith("_mushroom_block") or b == "mushroom_stem")
