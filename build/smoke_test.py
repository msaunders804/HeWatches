"""Smoke test: place one gold block next to the player via GDMC-HTTP + GDPC.

Run from the repo root with the game open in a world:
    python build/smoke_test.py

It reads the player's position by running `data get entity @p Pos` through
GDMC-HTTP, then places a gold block 2 blocks east (+X) of the player's feet
using GDPC. Run it again and the block moves with you.
"""

import re
import sys

import requests
from gdpc import Block, Editor

import hwconfig


def player_position(host: str) -> tuple[int, int, int]:
    resp = requests.post(f"{host}/commands", data="data get entity @p Pos", timeout=10)
    resp.raise_for_status()
    # GDMC-HTTP returns a JSON list of {status, message}; fall back to raw text.
    try:
        body = resp.json()
        text = " ".join(str(item.get("message", "")) for item in body)
    except ValueError:
        text = resp.text
    # Message looks like: "Steve has the following entity data: [12.5d, 64.0d, -3.2d]"
    nums = re.findall(r"(-?\d+(?:\.\d+)?)d", text)
    if len(nums) < 3:
        sys.exit(f"Could not read player position. Is a player in the world?\nServer said: {text!r}")
    x, y, z = (int(float(n) // 1) for n in nums[:3])
    return x, y, z


def main() -> None:
    cfg = hwconfig.load()
    host = cfg["gdmc"]["host"].rstrip("/")

    try:
        requests.get(f"{host}/version", timeout=5)
    except requests.ConnectionError:
        sys.exit(f"Cannot reach GDMC-HTTP at {host}. Is the game running with the mod, and a world open?")

    x, y, z = player_position(host)
    target = (x + 2, y, z)
    print(f"Player at {x} {y} {z}; placing gold_block at {target[0]} {target[1]} {target[2]}")

    editor = Editor(host=host, buffering=True)
    editor.placeBlock(target, Block("minecraft:gold_block"))
    editor.flushBuffer()
    print("Done. Look 2 blocks east (+X) of where you were standing.")


if __name__ == "__main__":
    main()
