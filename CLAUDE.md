# He Watches (Project Azrael)

A story-driven Minecraft horror ARG, built as a birthday gift. The player wakes with no memory in a dead world, follows books and signs through four acts, learns that a sculk organism called Azrael (designation R-1) was created by humans and has remade her as a test subject, and ends it by either building a portal (the Threshold) that releases it, or killing it.

**Deadline: the finished world must be handed off by Jan 12. Birthday is Jan 13.**

## Source of truth

All story, lore and design decisions live in `docs/`. Read them before building anything, and never invent lore that contradicts them.

| File | What it holds |
| --- | --- |
| `docs/01-story-bible.md` | Story, entity, characters, act structure, the Threshold (Ribcage pattern), ambiance, memory bleed, dev pipeline, build tasks, decisions |
| `docs/02-lore-plan.md` | Every book, sign, chat line (C-xx) and memory bleed trigger (B-xx), with IDs, locations and triggers |
| `docs/03-act1-text.md` to `docs/06-act4-text.md` | Final text of every book and sign, split into in-game pages |

If the docs and this file disagree, ask before proceeding.

## Hard constraints

- **Minecraft Java Edition 1.21.11, exactly.** Do not target 26.x. GDMC-HTTP does not support it, and the mannequin entity (needed for the Mimic) requires 1.21.9 or newer.
- **The finished world must run in pure vanilla 1.21.11.** Mods (Fabric, GDMC-HTTP, WorldEdit) are build-time tools only. Every runtime behavior must be a datapack or resource pack feature.
- **Build-time:** Python 3 + `gdpc`, talking to the GDMC-HTTP mod at `http://localhost:9000` while the game runs.
- **Runtime:** one datapack (namespace `hewatches`) and one resource pack, both embedded in the final world.
- **No custom dimension.** Everything is in the Overworld, plus optional vanilla Nether.
- **Survival mode, keepInventory on.**

## Machines and workflow

- **Laptop:** where most code is written. Push to GitHub.
- **Dev machine (the gift computer):** Windows. Game directory `C:\MinecraftDev` (the official launcher's Fabric 1.21.11 installation, with its Game Directory set there): `saves\`, `mods\` (GDMC-HTTP) and `resourcepacks\` live under it. This repo is cloned at `C:\MinecraftDev\HeWatchesRepo`. `C:\MinecraftDev\HeWatches` is an unrelated pre-existing folder: never touch it. Pull, then run build scripts or `/reload` in-game.
- Directory junctions link the packs into the game, so `/reload` picks up datapack edits:
  - `C:\MinecraftDev\saves\<world>\datapacks\hewatches` → `C:\MinecraftDev\HeWatchesRepo\datapack`
  - `C:\MinecraftDev\resourcepacks\hewatches` → `C:\MinecraftDev\HeWatchesRepo\resourcepack`
  - Create with `cmd /c mklink /J <link> <target>` (no admin needed). Remove a junction with `rmdir <link>`, which never deletes the target.
- **Dev machine setup notes:** the Python venv is `.venv\` in the repo (`.\.venv\Scripts\Activate.ps1`; the PowerShell execution policy is set to `RemoteSigned` for the current user). Git uses HTTPS with the GitHub CLI as its credential helper (`gh auth setup-git`), because Git Credential Manager failed with SSL errors there.
- Build scripts can only run on the dev machine. Code written on the laptop is untested until pulled there, so work in small batches: one system or one location at a time.

## Repo layout

```
HeWatches/
├── CLAUDE.md
├── docs/            story bible and lore (source of truth)
├── config/          seed, location coordinates, trigger zones (single source for all coordinates)
├── build/           Python build scripts, one module per location, plus shared helpers
├── lore/            one text file per book and sign, named by ID (W-01.txt, G-14.txt)
├── datapack/        runtime datapack, namespace hewatches
├── resourcepack/    textures, sounds, title screen, the player's skin for the Mimic
└── requirements.txt
```

Gitignore: `.venv/`, `__pycache__/`, world folders, `*.zip` exports.

## Conventions

- **Coordinates come only from `config/`.** Never hardcode a coordinate in a build script or datapack function.
- **Build scripts are idempotent.** Clear the region before building. Seed the random generator per location so decay and clutter come out the same on every run.
- **Lore lives in `lore/` as plain text,** converted to books and signs by a build step. Text must match `docs/` exactly.
  `lore/` is generated: `python build/split_lore.py` splits `docs/03` to `docs/06` into `lore/<ID>.txt` (rerun after any doc edit).
  `build/lore.py` turns a lore file into a book item or sign NBT, fills placeholders from config, and tags books with
  `custom_data {hw_lore:"<ID>"}`; run it directly for a fit check. `build/give_lore.py` gives books / places signs in-game for review.
- **Use the doc IDs everywhere:** books (W, M, X, S), signs (G), chat lines (C), memory bleed (B). Function and file names include the ID when one applies.
- **Story state** is one scoreboard objective for act and beat. All other scoreboard objectives are prefixed `hw_`.
- **Every fire-once trigger has a flag** so it never repeats.
- **Area triggers are generated.** Edit `trigger_zones` in `config/world.yaml`, then run `python build/gen_zones.py` (add `--test` for the flat test world's zones) and `/reload`. Never edit `datapack/.../function/zone/` by hand; trigger content goes in `function/trigger/<id>.mcfunction`.
- **Chat lines, thoughts and dreams are generated from the docs.** `python build/gen_lines.py` reads the C and B tables in `docs/02-lore-plan.md` and writes `function/line/<id>.mcfunction` (never edit by hand). Triggers decide when a line plays and call `function hewatches:line/<id>`.
- **The Mimic's settings and appearance points live in config** (`mimic` in `config/world.yaml`). `python build/gen_mimic.py` (add `--test` for hwtest points) writes `function/mimic/gen/` and `function/mimic/at/<point>`; triggers call `function hewatches:mimic/at/<point>`. It uses a built-in default skin because she plays with one: set `mimic.skin` and `mimic.model` to match hers.
- **The commune is built by `python build/commune.py all`** (steps listed in its docstring). It builds on the ground saved in `build/data/commune_ground.json`; delete that file only to re-read a fresh world.
- **The other locations are built the same way:** `build/lab.py all`, `build/camp.py all`, `build/act4.py all`, `build/arena.py all` (steps in each docstring). Each reads its ground once into `build/data/<site>_ground.json` (committed). Shared helpers are in `build/hwbuild.py`. Scripts that know coordinates also write the datapack functions that need them (`function/<area>/gen/`, never edit by hand); `build/gen_story.py` writes the rest (`story/gen/`, `debug/gen/`, the Loop signs).
- **`python build/build_all.py`** regenerates everything and rebuilds every location in order: use it to reset hwseed for a fresh playthrough (`--gen` runs only the generators).
- **The website is generated:** `python build/gen_site.py` writes static files to `site/` from docs/04 and docs/01 (the Ribcage). The hint guide is `docs/07-hint-guide.md`, also rendered to `site/hints.html`.
- **Every system gets a debug function** to force or reset it (for example `hewatches:debug/mimic_spawn`).
- **Two voices in chat, visually distinct:** Azrael (plain lowercase) and the player's intrusive thoughts (gray italic, no name).
- **Never use em dashes in player-facing text.**
- **Placeholders:** `[PLAYER]` is the player's username and `[DOMAIN]` is the website address. Never commit the real values into lore text; inject them at build time from config.

## Current plan

**Progress and next steps are logged in `docs/devlog.md`.** Read its newest entry at the start of each session, and add an entry at the end.

**Phase 1: Foundation (Dec 12 to 20)**
1. Repo scaffold, `requirements.txt`, `.gitignore`, config schema.
2. Smoke test: a script that places one block next to the player via GDPC.
3. Seed: chosen on Chunkbase (Java 1.21.11) and recorded in config, with coordinates for the commune, lab, camp, Ancient City and three staged ruined portals.
4. Core systems, proven in a flat test world before any location is built:
   - Story flag and area triggers
   - Chat lines and intrusive thoughts
   - The Mimic: a mannequin wearing the player's skin, stays about 30+ blocks away, vanishes when she gets within about 20
   - Mercy detection: detect any damage to the entity (melee, projectiles, lava) during a window of under 10 seconds

**Phase 2: Build the world (Dec 21 to Jan 5)**
5. Act 1 commune, end to end, playtested (target Dec 26).
6. Act 2 lab (keycard door, cipher terminal) and Act 3 camp (broken Ribcage, fallback chest with a netherite pickaxe, marked map).
7. Act 4: three staged ruined portals (about 7 crying obsidian each), Ancient City arena, Threshold block check, Azrael's approach, mercy timer, all endings. Azrael is a retextured Warden.

**Phase 3: Finish and hand off (Jan 6 to 12)**
8. Website: static files generated into `site/` by `build/gen_site.py` (decided Dec 19); hosting is separate.
9. Polish: sounds including Okafor's hummed song, title cards, the player's skin baked into the resource pack. Full playtest on a fresh copy.
10. Package: world with embedded packs, tested in a vanilla 1.21.11 installation. Then clean up the dev machine.

**Cut order if behind:** advancement toasts, the loop ending, extra Mimic appearances, some intrusive thoughts. Never cut the cipher and website, the Ribcage, the mercy choice, or Wren's arc.

## Working with me

- I am an experienced programmer but new to Minecraft. Explain game-specific behavior briefly when it matters.
- Prefer small, testable increments. After each one, tell me exactly what to run or type in-game to test it.
- Flag anything that won't work in vanilla 1.21.11 instead of quietly working around it.
