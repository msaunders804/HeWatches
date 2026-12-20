# Dev log

Newest entry first. Each entry records where things stand and what to do next, so a new session can pick up without rereading the chat.


## Dec 20 (later): spawn moved to the hilltop, wake beside a bed

- The spawn ruin moved from just outside the south gate (z 360) to the flat top of the hill ~100 blocks south of the gate (`layout.spawn_ruin`, `world.spawn` = [-3469, 122, 419]). `commune.py spawn_ruin` clears the hill's trees (`layout.spawn_hill`) so the commune is visible from the top, clears the old ruin back to grass (`layout.spawn_ruin_old`), and builds the new one. The trail from the south gate still ends at the foot of the hill (`layout.spawn_trail_end`).
- A brown bed in the ruin; she spawns standing beside it. Vanilla has no command to put a player in bed, so "waking in a bed" means standing up next to one. She can sleep in it (it is also a dream trigger, like any bed).
- G-03 now hangs inside the north wall, by the way out, facing south (away from the Mimic). The Mimic's first spot (`spawn_watch`) is on the hill's brow at [-3469, 121, 404], seen when she looks back from the `spawn_leave` zone at the foot of the hill. Sign spots are shared by commune.py and gen_story.py (`spawn_sign_spots`).
- `debug/new_game` now switches to survival so first_join teleports to the spawn (it skips the teleport in creative).
- Ground for the new ruin was added to build/data/commune_ground.json (`extend_tops`).

## Dec 19 to 20 (dev machine): the whole game, top to bottom

Goal: everything needed for a full playthrough. All locations are built in hwseed through GDMC-HTTP (0 placement errors), and every datapack function loads without errors. **Nothing at runtime has been tested yet**: the game sat on its pause menu the whole session (game time frozen), so functions never ticked. Parse-checked only. Tomorrow's playthrough is the first real test.

### Found and fixed
- **hwseed had lost the commune's buildings** (wall only, no lecterns or signs): it had been rolled back to the pre-build backup. Rebuilt with `python build/commune.py all` from the committed ground cache.
- **1.21.11 renamed gamerules to snake_case** (`keep_inventory`, `spawn_phantoms`...). keepInventory was OFF in hwseed; `story/setup_world` now sets it.
- **`setworldspawn` and `spawnpoint` take two rotation numbers** in 1.21.11 (`x y z yaw pitch`).
- **The cave entrance does not reach the city**: solid rock from y 114 to -12. Built a survey shaft instead (below). It stands at the foot of a hill, so its door is on the south side at trail level (y 115), not at the top (y 130).

### Built (new scripts, all rerun-safe, ground cached in build/data/*_ground.json)
- `build/hwbuild.py`: shared helpers (cached ground, lecterns, chests, items, generated functions).
- `build/lab.py` (Act 2): worn trail from the commune's north gate to the lab with G-20; fence and gate (G-21); guardhouse with Reyes' remains and chest (X-01, Security Keycard); one-floor facility, half in the mountain: lobby (M-01, G-22), corridor (G-23, sculk thickening north), security (X-04, G-27), Marrow's office (M-05, G-26), keycard archive (M-04, X-02, X-03 terminal, G-25), lab bench (M-03, 21 waxed copper blocks to mine), containment wing (M-02, G-24), Containment B (G-28), the collapsed corner (W-07, Wren's pack, the gray where she sat). Layout in `locations.lab.layout`.
- `build/camp.py` (Act 3): tent (S-02, S-03, G-31 struck through), S-01 and G-29 at the entrance, G-30, Subject 12's broken guess at the frame (S-04, S-05), fallback chest (S-06, Silk Touch netherite pickaxe, 5 catalysts, 4 echo shards, 4 item frames, Subject 12's Map, Subject 12's Compass) with G-32, a trail up to the shaft. Chest contents in `camp.fallback`.
  - **Subject 12's Map** is a real map file written into the save (`camp.py map` writes `saves/hwseed/data/map_1313.dat`): blank, fills in as she explores, 7 marks (3 portals, outpost, lab copper, the way down, camp) with a legend in its tooltip. The game accepted it (no errors when given), but nobody has looked at it yet.
- `build/act4.py`: portals 1 and 3 built from scratch, portal 2 restocked: exactly 7 crying obsidian each (verified). Marrow's burned outpost (M-06).
- `build/arena.py` (finale): the shaft (166 steps, 7 x 7, a 3 x 3 core with froglights every 12 steps, copper headframe), a bridge to the deck, the deck with a strip of chiseled copper marking the Ribcage's bottom row, signs G-33 to G-36, a chest of echo shards on the frame ledge, the 4 shriekers within 34 blocks turned to sculk. Generates the Threshold check **from the Ribcage in the story bible** (73 cells, 4 echo frames).
- `build/gen_story.py`: spawn, per-act respawns, distance checks, the Loop signs, `debug/gen/goto_*`.
- `build/gen_site.py`: the website as static files in `site/` (see below).
- `build/build_all.py`: every generator, then every location, in order. `--gen` for generators only.
- `gen_zones.py` now also accepts story trigger names (`act2_start`, `mimic_ridge`...) besides doc IDs. Zones added: spawn_leave, wheat, lab_hall, portal_1/2/3 (Act 4), outpost, city_deck; lab zones moved to the real rooms.

### Story flow (datapack)
- **New game:** any player without the `hw_joined` tag: gamerules, world spawn, wake at the spawn ruin facing south (skipped in creative), The Good Knife (B-02), "ACT I / Waking".
- **Act 1:** Mimic behind her as she leaves the spawn ruin; on the ridge when she reaches the wheat or the graveyard, then G-13 and G-15 appear 10 s later; B-04, B-05, B-06 toast.
- **Act 2** (lab gate): title, respawn at the lab, rain. B-08, C-01, the Mimic at the end of the corridor, B-09. Keycard: stand at the archive door carrying it and it opens (plus 2 zombies and a skeleton in the stacks). C-02 60 s after taking M-02, C-03 on W-07, B-10 toast on M-04, C-04 when 70+ blocks from the lab with X-04.
- **Act 3** (camp): title, respawn, fake "Subject_12 joined the game", C-05. C-06 60 s after S-01 (thunder). The jump scare 30 s after S-02 (the Mimic right behind her, gone with a shriek when she turns). Taking S-04 or S-05 brings the first true-form encounter 10 s later: an invulnerable Warden that hunts her (C-07, darkness) for 30 s or until she is 48 blocks away. Then Act 4. Safety net: Act 4 also starts if she goes 150+ blocks from the camp in Act 3.
- **Act 4:** title, C-08 on the first component, corrupted mobs at each portal and the outpost, respawn on the deck once she reaches it.
- **Finale:** the frame is checked once a second when she is within 40 blocks. Complete: C-09, portal particles. Subject 12's Compass held within 5 blocks (or set in a frame / dropped there while she is within 12): C-13, then C-10 and Azrael steps out of the ancient frame, walks through the Threshold's opening, then toward her (so it never clips into the frame). 9 s without harm: it walks back through the door and is gone, C-11, RELEASED, the sculk recedes in rings, day. Any harm: the boss fight (200 health, 15 damage, boss bar); win: C-12a, CLEANSED, endless night. Death in the finale: C-12b, the Loop signs G-37 to G-40, she wakes at the spawn ruin with SUBJECT 14 / Again; the frame stays built and she can try again.
- **Memory bleed:** a dream each time she gets into bed (B-03, B-07, B-11, B-13, B-14), Okafor's song on sleep and after 30 s standing still (once per act, acts 1 to 3).
- **Debug:** `/function hewatches:debug/help` lists everything: `new_game`, `kit`, `gen/goto_<site>`, `threshold_build/clear/explain`, `finale_ready`, `encounter`, `scare`, `dream`, `song`, `loop_signs`.

### Resource pack
Default music off (every music event replaced with nothing), title splashes from the docs, sound event `hewatches:okafor_song` (**a placeholder vanilla cave sound** until the hum is recorded: put `okafor_song.ogg` in `assets/hewatches/sounds/` and point `sounds.json` at `hewatches:okafor_song`).

### Website (`site/`, static, no server code)
`python build/gen_site.py` writes it from docs/04 (text exactly as written) and docs/01 (the Ribcage, drawn block by block with a legend, plus a text copy for print). `index.html` is the Meridian records terminal; the password STILLWATER (any case, spaces ignored) leads to `r/<sha256>.html`, so the password is not in the page source. The SHA-256 is plain JavaScript (checked against Python), so it works over HTTP too. A PRINT button and print styles give the paper backup. `hints.html` is the hint guide (unlinked). Host the folder as is, **with directory listing off**.

### Hint guide
`docs/07-hint-guide.md`: 21 stuck points, each with nudge / hint / answer, plus host rescue commands. `site/hints.html` is the same, tap to reveal.

### Decisions made this session (change freely)
- Act title cards use the act names from the bible's structure table ("ACT II / The Lab").
- Activation: holding Subject 12's Compass at the door (S-04: "Bring it to the door"), or framing/dropping it there.
- The fallback chest holds the full count of catalysts and echo shards (the bible: "holds the hardest ones").
- The camp's encounter Warden is invulnerable: Act 3 is "escape, not fight".
- Any copper block counts for the Ribcage, waxed or not.
- X-05 (Nether note) is not placed: cut for now.

### Before the playthrough (tomorrow)
1. In-game, close the pause menu (the game must be running for anything to happen), then `/reload`.
2. Put the real website address in `config/world.local.yaml` (`placeholders: {DOMAIN: "..."}`), then `python build/lab.py facility` (rewrites X-03) and `python build/gen_site.py`. Upload `site/`.
3. For a clean run: `python build/build_all.py` (puts every book and chest back), `/reload`, `/function hewatches:debug/new_game`, `/gamemode survival`. Copy the world first if you want to keep this state (`saves\hwseed_backup_dec19` is from the start of this session, before the lab).
4. Quick smoke tests in creative before playing: `/function hewatches:debug/finale_ready` (walk to the door with the compass: the finale should start); `debug/threshold_explain` should print nothing with the test frame up; `debug/gen/goto_camp` then `debug/encounter`; `debug/scare` (turn around); give yourself the map with `/function hewatches:camp/gen/give_map` and look at it.

### Known gaps
- Untested at runtime (see top). Expect small fixes tomorrow.
- No custom textures yet: Azrael is a plain Warden, the corrupted mobs plain zombies and skeletons. The hummed song is a placeholder.
- Mimic skin is still Steve (`mimic.skin`). Her default skin still needs confirming.
- Before packaging: `gen_zones.py` and `gen_mimic.py` are already run without `--test`.

## Dec 13 (dev machine)

### Done
- **Phase 1 steps 1 and 2 confirmed.** Junctions exist for `hwseed`, `hwtest` and the resource pack; `/reload` prints `[hewatches] datapack loaded`; the smoke test places its gold block.
- **Phase 1 step 3 done: the whole route is chosen and recorded** in `config/world.yaml`, each site surveyed through GDMC-HTTP:

  | Site | Coordinates | Notes |
  | --- | --- | --- |
  | Commune (start, spawn) | -3439 97 293 | Plains plateau. A deep pit to the NW and a surface lava pool to the S to handle in the build |
  | Ruined portal 1 | -3417 123 121 | Built from scratch on a hilltop beside the commune-to-lab path |
  | Lab | -3328 108 -25 | Built into the mountain: surface buildings on the slope, archive and Containment B carved in to the north |
  | Camp | -3466 96 -255 | Flat shelf in old-growth birch forest below the ridge with the cave entrance |
  | Cave entrance | -3469 116 -292 | Leads 151 blocks down to the city: the descent must be made walkable |
  | Ancient City heart | -3446 -35 -320 | A second, closer city. Frame faces south. Proposed deck and Threshold at -3440 -35 -309 |
  | Ruined portal 2 | -3491 97 -603 | Natural surface portal, about 350 north of the camp; restock with crying obsidian |
  | Outpost (M-06) | -3686 119 -187 | Meadow about 230 west of the camp |
  | Ruined portal 3 | -3659 126 -142 | Built from scratch in the meadow near the outpost |

  Act 4 runs out from the camp in three directions: north (portal 2), west (outpost and portal 3), south-east (lab copper), then down the cave to the finale. Distances: commune to lab about 340, lab to camp about 270.
  The first Ancient City (-3344 -528) and a buried ruined portal (-3049 -12 -537) were rejected. The camp is in birch forest on a hillside rather than on a mountain, a small change from the story bible.
- **Core system 1 built and tested in `hwtest`: story flag and area triggers.**
  - Story state: objective `story`, fake players `#act` and `#beat`; set with `function hewatches:story/set {act:N,beat:N}`.
  - `build/gen_zones.py` turns `trigger_zones` in config into `datapack/.../function/zone/` (generated, do not edit). Zones fire once (flags in `hw_flag`), can require `min_act`, and ignore spectators. Each doc ID a zone fires gets a hand-written `trigger/<id>.mcfunction`; missing ones get a stub that prints "<ID> fired (stub)".
  - `--test` adds the zones in `config/test.yaml` (near `hwtest` spawn). **Run without `--test` before packaging.**
  - Debug: `debug/story_show`, `debug/story_set {act:N,beat:N}`, `debug/story_reset`, `debug/zones_on|off|reset`, `debug/coords_on|off` (coordinates and yaw above the hotbar).
- GDMC-HTTP notes: `/heightmap?type=...&x=&z=&dx=&dz=` works and is fast for site searches. Its `/commands` endpoint cannot run `function` (throws "This function should not run"): test functions by typing in chat.

- **Core system 2 built and tested in `hwtest`: chat lines, thoughts and dreams.**
  - `build/gen_lines.py` generates `function/line/<id>` for all 24 lines straight from `docs/02-lore-plan.md` (C-01 to C-13, with C-12 split into `c-12a` win and `c-12b` death; B thoughts and dreams). It refuses em dashes and placeholders.
  - Azrael: plain white, no name, plus a faint low sculk shriek (the entity's tell). Thoughts: gray italic chat. Dreams: gray italic subtitle on screen (hooked to sleep later).
  - Zone triggers wired: C-01, C-05, B-04 (plus a creak 2 s later, placeholder vanilla sound), B-05, B-08, B-09, B-12. B-06 toast is still a stub.
  - Debug: `debug/line {id:"c-05"}` plays one line; `debug/lines_all` previews every chat line, 3 s apart.
  - Tip: parse-check commands through GDMC-HTTP without running them by prefixing `execute if entity @e[tag=hw_never_exists] run`.

- **Core system 3 built and tested: the Mimic.** `build/gen_mimic.py` generates it from `mimic` in config: a mannequin using a built-in default skin (she plays with a default skin; Steve is the stand-in until hers is confirmed with F5), appears only beyond 30 blocks and when none exists, turns to face her, vanishes within 20 blocks or after 60 s (dropped out of the world, no death puff). Points in `mimic.points` become `mimic/at/<id>`; test point `test_far` in `config/test.yaml`. Debug: `debug/mimic_spawn`, `debug/mimic_kill`.
- **Core system 4 built and tested: mercy detection.** `mercy/begin` (run positioned at the start spot) summons Azrael, a NoAI Warden, walked toward the nearest player by tp at 1.6 blocks/s, stopping at 3. Every tick it checks health below baseline or HurtTime > 0: any harm (melee, arrows, lava, fire...) or its disappearance is an attack. 9 s window. Release calls `mercy/on_release` (plays C-11 for now); an attack turns its AI on, angers it at the player and calls `mercy/on_attack`. Debug: `debug/mercy_test`, `debug/mercy_reset`.
  - Gotchas found: a Warden anger suspect must be written with its uuid in one go (built in storage first); a Warden with no valid target burrows away, so Azrael gets a near-permanent `dig_cooldown` brain memory. Wardens never target Creative players.
  - Legs animate while the datapack moves it.
  - **Decided:** she may move or back away during the approach; only harming it fails. Story bible updated.
  - Not built yet (endings system): walking through the Threshold, the boss fight tuning, title cards, the Loop.
- **All four Phase 1 core systems are done (Dec 13), a week ahead of the Dec 20 target.**
- **Lore build step done.** `build/split_lore.py` splits docs/03 to 06 into `lore/` (24 books, 40 signs; generated, rerun after doc edits). `build/lore.py` builds book items / sign NBT, fills placeholders from config at build time (W-05 and X-04 coordinates via `lore_coords_in`), tags books with `custom_data {hw_lore:"<ID>"}` for pickup detection, and fit-checks titles (32 max), pages (14 lines) and sign lines (90 px). `build/give_lore.py` gives books (`--books`) or places all signs (`--signs`) for review. All 62 commands parse; 0 fit issues.
  - **Decided:** M-02 title is now "Containment Procedures, R-1" (the old one was 35 characters). X-03 is a one-page book on a lectern, signed "Archive Terminal". Docs updated.
  - Not yet: G-31 strikethrough on the sign; an in-game read-through of the books and signs (`give_lore.py --books`, `--signs` in hwtest).

- **Commune layout approved and blocked out in `hwseed`.** Layout lives in `locations.commune.layout` (wall with south/north/west gates, square, chapel on the mound, elders' hall, schoolhouse, Wren's house, three burned houses by the north wall, four empty houses, wheat and graveyard outside the west gate, spawn ruin about 60 blocks south, lava pool to fill, pit to fence, W-06 and road signs G-17 to G-19 north). Mimic points `ridge` (-3544 99 332, seen from wheat and graveyard at ~56 blocks) and `spawn_watch` (-3463 114 401, behind spawn). World spawn moved to the spawn ruin (-3445 93 360). Commune zones now match the layout.
  - Mimic sightlines are kept within 60 blocks: a player-sized entity stops rendering at about 64 blocks at default settings.
  - `build/commune_blockout.py` places colored outlines and labelled posts from config and snapshots every replaced block to `build/.snapshots/` (gitignored); `--undo` restores them. **The blockout is still in hwseed**: undo it before the real build places anything in the same spots.
  - World backup: `saves\hwseed_backup_dec13` (copied while the game was open; singleplayer has no save-all, the game saves when paused).

- **Commune style decided: a mix.** Stone for the Elders' buildings (chapel, elders' hall), wood for homes, school and wall.
- **Commune ground prep done in hwseed** (`python build/commune.py ground`): blockout removed, 553 tree blocks cleared (68 trunks) in the wall area, wheat, graveyard and spawn ruin (whole trees only; overhanging branches from trees outside are kept), lava pool filled to ground level (y 92), 67 spruce fence posts on the pit rim. Shared GDMC helpers now in `build/hwgdmc.py`.
- **Commune wall and gates built in hwseed** (`python build/commune.py wall`), reviewed in-game: spruce log palisade 4 to 5 high following the terrain, 3-wide south, north and west gates under log lintels, a 9-column breach in the north wall, 13 scorched columns (dark oak, blackstone) on the east wall. Signs G-05 (south lintel), G-08 (inside the scorch), G-16 (inside the north wall by the breach).
  - Rerun-safe: ground height is read from the untouched blocks beside each wall column, so a rerun changes 0 blocks. It also repairs logs an older run sank into the ground and clears stray signs above or below each sign spot (an earlier run had left G-08 and G-16 doubled).

- **Whole commune built in hwseed** (`python build/commune.py all`, 0 errors, a rerun changes 0 of 389,070 blocks). Backup first: `saves\hwseed_backup_dec13_wall`.
  - Buildings: stone chapel (pews, altar, W-03 lectern, G-10, G-12) and elders' hall (long table, W-05 lectern, G-11); wood schoolhouse (desks, W-01, G-09); Wren's two-floor house (W-02 below, W-04 and her bed upstairs, the stairs with the creaking third step); 4 empty houses (beds, chests with a little loot, G-07 on house a); 3 burned houses by the north wall. Roof holes, broken windows, cobwebs.
  - Square (paving, well, G-06 board, cold campfire), dirt paths gate to gate, door to square, to the graveyard, wheat, spawn ruin and north to G-17; W-06 on a lectern at the path out. Road signs G-17 to G-19 (G-19 fallen).
  - Graveyard: fenced, 24 graves, the Mollers' row of six with G-14, one open grave. Wheat: untended field and scarecrow. Spawn ruin: broken walls, G-01 (faces her as she wakes), G-02, G-03 (only seen looking back), G-04 pointing north.
  - Decay: sculk patches thickest by the north breach; animals in the area removed.
  - Ground is read once and saved in `build/data/commune_ground.json` (committed); every step builds on it, which keeps reruns identical. Random choices that depend on the current block are seeded per column.
  - G-13 and G-15 are placed late by `function hewatches:commune/late_signs` (debug: `debug/late_signs`, `debug/late_signs_remove`). G-15 is a `@p` selector the game resolves when placed (tested), so her name never enters the repo. **Not wired yet:** call it from the first Mimic sighting.

### Next session
1. **Playtest Act 1 in hwseed** and fix what the walk-through finds; wire the Mimic appearances (ridge, spawn_watch) and `commune/late_signs` to triggers; decide the road from G-17 to the lab.
2. Confirm her default skin (F5) and set `mimic.skin` / `mimic.model`.
3. Before packaging: regenerate zones and Mimic points without `--test`.

### Superseded next steps
1. Core system 3: the Mimic (mannequin with her skin from the resource pack). Prove the skin works offline early.
3. Core system 4: mercy detection. Aim to reach the Mimic and mercy by Dec 16 to 17; Phase 1 ends Dec 20.
4. Open: should Azrael step out of the ancient frame in the finale? Physical gift dossier still open.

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
