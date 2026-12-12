# Dev log

Newest entry first. Each entry records where things stand and what to do next, so a new session can pick up without rereading the chat.

## Dec 12 (session 2, dev machine)

### Done
- **Reviewed the repo against the plan.** Phase 1 steps 1 and 2 (scaffold, config schema, smoke test script, pack skeletons) are written and pushed, but not yet tested in-game.
- **Seed chosen:** `-237052265226582530` (Chunkbase, Java 1.21.11). Recorded in `config/world.yaml`.
- **New world created** from that seed on the dev machine.
- **Ancient City confirmed.** `/locate structure minecraft:ancient_city` gave `-3344 ~ -528`. Chunkbase said `-3336, -520`. Chunkbase matches this world, so it can be trusted for the rest of the route.
- **Heart surveyed** by reading blocks through GDMC-HTTP (read-only, nothing changed):
  - Reinforced deepslate frame: the plane x=-3344, z -539 to -518, y -35 to -28. The frame faces east (+X).
  - Frame base ledge, walkable at feet Y -35 (top block y -36): x -3346 to -3342, z -544 to -514. Only about 5 blocks deep.
  - East of the ledge the heart steps down in terraces (y -44 to -47) to the city floor (feet about Y -50). The floor is uneven: not a good Threshold site.
  - Headroom of 15+ blocks above y -36 runs east to about x -3325. The cave roof drops past about x -3312.
- **Finale layout decided (proposed, not built):** a new deck level with the frame base, extending east, with the Threshold standing on it. It is recorded in `config/world.yaml` under `locations.ancient_city`:
  - Deck: top surface y -36, x -3341 to -3320, z -540 to -517.
  - Threshold: bottom-centre at `[-3332, -35, -529]`, in the plane x=-3332, spanning z -532 to -526, top row at y -23.
  - Azrael approaches from the frame side (west), walks through the Threshold toward the player (east). About a 10-block walk, which fits the mercy window of under 10 seconds.
  - Supports and stairs below the deck are added, never cleared.
  - Bounds narrowed to the deck plus the air above it (`min [-3341, -36, -540]`, `max [-3320, -21, -517]`), so a clearing build cannot damage the city.

### Not done yet (carry over)
- **Directory junctions** are not created. `saves\<world>\datapacks\` and `resourcepacks\` are empty. Make them for the new seed world (name it in the command):
  ```powershell
  cmd /c mklink /J C:\MinecraftDev\saves\<world>\datapacks\hewatches C:\MinecraftDev\HeWatchesRepo\datapack
  cmd /c mklink /J C:\MinecraftDev\resourcepacks\hewatches C:\MinecraftDev\HeWatchesRepo\resourcepack
  ```
  Then `/reload` should print `[hewatches] datapack loaded`, and "He Watches" should appear under Options, Resource Packs.
- **Smoke test** not confirmed. Run `.\.venv\Scripts\Activate.ps1`, then `python build/smoke_test.py`: a gold block should appear 2 blocks east of the player. GDMC-HTTP itself is confirmed reachable (`/version` returns `1.21.11`). `requirements.txt` has already been pinned with `pip freeze` (converted from UTF-16 to UTF-8, since Windows PowerShell 5.1 writes UTF-16 and git then treats the file as binary). Next time, pin with `pip freeze | Out-File -Encoding ascii requirements.txt`.
- **`lore/`** is still empty. The text exists in `docs/03` to `docs/06` but is not yet split into one file per ID.

### Open decisions
- **Does the deck layout look right in-game?** Check with `/tp @s -3332 -35 -529`, facing east: that is roughly where the Threshold would stand.
- **Should Azrael step out of the ancient frame itself?** It fits the layout. The docs only say "the entity appears and walks slowly toward her," so this is a design choice.

### Notes for later
- **Sculk shriekers** in the city can summon a real vanilla Warden. The arena build must remove or disable shriekers near the arena so a stray Warden cannot break the mercy sequence.
- **Scouting commands** (F3 needs Fn+F3 on this keyboard): `/data get entity @s Pos` for position, `/data get entity @s Rotation` for facing (first number: 0 south, 90 west, 180 north, -90 east). In the dark use `/effect give @s minecraft:night_vision infinite 0 true` and `/gamemode spectator`.
- Block coordinates round down: -528.27 is block -529.

### Next session
1. Create the junctions and run the smoke test (above).
2. **Route back from the Ancient City** on Chunkbase, then confirm each spot in-game and record it in `config/world.yaml`. The old placeholder coordinates for these are still in the file and do not match this seed.
   - Camp: on a mountain with a Deep Dark nearby, 300 to 600 blocks from the city.
   - Lab: fairly flat or a hillside, 500 to 800 blocks back from the camp.
   - Commune: flat land (plains, meadow, forest edge), 500 to 800 blocks back from the lab. It becomes the start; the datapack can move world spawn there.
   - Three ruined portals on dry land: between commune and lab, near the camp, between camp and city.
   - Avoid villages near any stop, big oceans between stops, and monuments, mansions or trial chambers next to a stop.
   - Skip the Nether note (X-05) for now.
3. Then Phase 1 step 4: core systems in a flat test world (story flag and triggers, chat, the Mimic, mercy detection). Phase 1 ends Dec 20.
