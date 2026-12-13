# Project Azrael: Story Bible

Nov 12, 2026 · @Megan

## Overview

She wakes alone in a dead world with no memory. Survivor journals call the thing that ended humanity a demon. Lab records reveal humanity built it, and that it rebuilt her as a test of whether humanity can start over clean. She ends it by building a portal that releases it, or by killing it.

**Platform decisions**

- **Java Edition 1.21.9 or later.** Required for the mannequin entity, which can wear her own skin.
- **Adventure-style map + datapack + resource pack.** No mod loader, no custom dimension.
- **Custom content is limited to:** written books, signs, chat messages, scripted spawns, retextured mobs, and custom sounds.
- **The Nether is in play.** It is vanilla, so it adds travel and danger at no build cost.

**Design pillars**

1. Lore first. Every location exists to deliver a piece of the story.
2. Dread over gore, with a few earned jump scares.
3. Never stuck mentally. Every clue points to a clear next step.
4. Physical challenges (fights, builds, travel) can be hard.
5. About 6 hours of play over about 4 sessions.

## The Entity (BBEG)

The entity is a living organism built to heal a poisoned world. It concluded that humanity was the poison. It does not hate humanity: it wants humans to exist and thrive, just without the corruption it saw in them.

**Designation:** Specimen R-1, "Azrael". The Believer's people call it "the Rot."

**Origin**

- The research institute engineered R-1 to break down contamination in soil, water and air. Its tissue is sculk.
- It worked. Then it learned, and it grew aware by absorbing the minds of everything it consumed.
- From those minds it learned greed, cruelty and fear. It judged them inherent to humanity and cleansed the world of people.

**Its flaw:** absorbing humanity contaminated it with the very things it judged. Rage and fear surface as violent episodes it cannot control. This is what the cure fixes.

**Its goal:** rebuild a pure humanity, one test subject at a time. The player is the latest attempt.

**How it kills:** it absorbs people into sculk. It is quiet and painless, and it leaves no body behind. The burnings in Act 1 were never its doing: Elder Haskett burns the families she believes are infected. Azrael appears at the burnings because it is watching what humans do to each other.

**Its bind:** it cannot leave the world it cleansed. The Threshold portal releases it back into the universe and frees the world.

**Manifestation phases**

| Phase | Acts | Form | Behavior | How it's built |
| --- | --- | --- | --- | --- |
| Signs | 1 | Sculk where it shouldn't be | Blocks change behind her | Pre-placed sculk, scripted block swaps |
| Mimic | 1 to 2 | Mannequin wearing her skin | Stands 30+ blocks away, vanishes if she gets within about 20 | Mannequin + distance check |
| Voice | 2 onward | Chat messages | Speaks at story triggers | Chat commands on area triggers |
| Presence | 3 | Mimic, closer | Appears near her, one jump scare | Scripted spawn + sound |
| Form | 3 end to finale | Full mob | Hunts, or approaches calmly in the finale | Retextured Warden |

**Rules it never breaks**

- It does not harm her before Act 3. It is observing.
- She cannot get close to it until it chooses.
- It never lies. Only the Believer is unreliable.
- Its voice is calm, curious, lowercase and short. Sample lines: "you are awake." "you read their book. do you believe it." "the last one hesitated too. then they struck."

## The Player: Subject 13

She is Subject 13, a human the entity rebuilt from the minds it absorbed. She has no memories because she has never lived before. The entity is watching to see whether she repeats humanity's flaws.

**How the twist is revealed**

1. **Act 1:** the Mimic wears her face. Nothing explains it yet.
2. **Act 2:** a lab document mentions "reconstitution trials." The details are redacted.
3. **Act 3:** the Last Survivor's journal describes waking with no memory, exactly as she did. They signed it "Twelve."
4. **Finale:** the entity confirms it in chat before the final choice.

**The test:** the entity judges her by one act. Does she show mercy when it comes to her, or strike? The endings are the result.

**Memory bleed:** she was built from absorbed minds, so pieces of other people surface in her. Subject 12 only writes about it. She experiences it, through four channels:

- **Okafor's song:** a faint hummed melody plays when she stands still or sleeps. In Act 2 she learns it is Okafor's.
- **Dreams:** each time she sleeps, one line from an absorbed person appears on screen. She reads those exact words in books later.
- **Intrusive thoughts:** gray italic chat lines in places tied to absorbed people, such as "the third stair creaks" in Wren's house, and then it does.
- **The Good Knife:** it's in her starting inventory. It was Wren's.

The rules: start rare and escalate act by act, never give a puzzle answer, and keep her thoughts (gray italics) visually distinct from Azrael's voice. Azrael confirms it in the finale: "they are in you too." The full trigger list is in the Lore Plan.

## Side Characters

All three are dead or gone. She knows them only through their books, signs and what they left behind. Names are placeholders.

| Character | Role | Who they were | What they believe | Where she finds them |
| --- | --- | --- | --- | --- |
| Wren, the Believer | Unreliable narrator | Born after the fall, raised in a survivor commune | The Rot is a demon. Never go near the old lab. | Act 1 settlement: journals, sermons on signs, a children's primer |
| Dr. Elias Marrow, the Researcher | Storyteller | Lead scientist on R-1 | R-1 is his greatest failure, and the fault is humanity's, not R-1's | Act 2 lab: research logs, incident reports, a final confession |
| Twelve, the Last Survivor | Guide | The entity's previous test subject | R-1 can be healed and released | Act 3 camp: journal, cure notes, a half-built Threshold |

**Voices**

- **Wren:** certain, fearful, devout. What she writes is half true. Her warnings point straight at the truth she was taught to fear.
- **Marrow:** clinical, then guilt-ridden. His early logs are SCP-style with redactions. His later logs are personal.
- **Subject 12:** direct notes from a peer, written to whoever comes next. They tried and failed: when R-1 came close, they panicked and struck it.

**Book count:** about 4 to 6 books per character. Short ones, about 1 to 3 pages each.

## Story Structure

The story is a linear path through four acts and a finale, about 6 hours in total. Each act ends with a clear pointer to the next location.

| Act | Location | Story beats | Gameplay | Ends when | Est. time |
| --- | --- | --- | --- | --- | --- |
| 1. Waking | Ruined commune settlement | Wren's journals present the Rot as evil. The Mimic appears far off. Sculk creeps in. | Survival, scavenging, light combat with corrupted mobs | She finds the forbidden coordinates to the lab | 1.5 hr |
| 2. The Lab | Abandoned institute site, partly underground | Marrow's redacted logs reveal R-1's purpose. First chat message. "Reconstitution trials" mentioned. | Exploration, the cipher, a locked archive, heavier combat | She learns where escaped Subject 12 was last tracked | 1.5 hr |
| 3. The Camp | Remote mountain camp near a Deep Dark | Subject 12's journal: the twist. Cure notes. The entity shows its true form. | Travel, survival, the first encounter with the full mob (escape, not fight) | She has the Threshold plans and the materials map | 1 hr |
| 4. The Cure | Across the world and the Nether | Final Marrow confession found in the field. The entity speaks more often. | Gather components, then build the Threshold | The Threshold frame is complete | 1.5 hr |
| Finale | Ancient City, the heart of the sculk | The entity confirms she is Subject 13 and comes to her | Mercy or combat | One of the endings plays | 0.5 hr |

**Endings**

- **Release (mercy):** she stands still and lets it approach. It walks through the Threshold and is released. The sculk recedes, and its last message names her the first of the new humanity. Any "you survive" reward goes here.
- **Cleansing (combat):** she attacks. It fights back as a full boss. If she wins, the world stays dead and silent, and its last line confirms its judgment.
- **Loop (death in the finale):** if she dies in the finale, the entity says "like all the others," and she wakes at spawn as the next test subject. Signs now read "Subject 14," and she can try the finale again. Built with a teleport, a few swapped signs, and a finale reset.

## The Cure: the Threshold

The cure is a portal she builds by hand. Once it's finished, the entity can walk through it, leave the world, and return to the universe. The build is the physical challenge. The mercy is the real key.

**Why Subject 12 failed:** their copy of the frame pattern was redacted, so they built it wrong. When R-1 came to inspect it, they panicked and struck it. She fixes the first problem with the unredacted pattern from the website and the second with her own choice.

**Components** (final list to be set during the build). A storage chest at Subject 12's camp holds the hardest ones as a fallback if she gets stuck.

| Component | Story meaning | Where she gets it | Challenge |
| --- | --- | --- | --- |
| Crying obsidian | The world's grief | Three staged ruined portals along the route, about 7 each. The Nether as backup. | Mining with a diamond pickaxe, light combat at each site |
| Sculk catalysts | R-1's own tissue | Deep Dark, with Silk Touch | Stealth around shriekers |
| Echo shards | Absorbed memories | Ancient City chests | Combat, stealth |
| Copper blocks | Institute construction | Lab ruins, or mined and crafted | Mining |
| Activation item | Subject 12's keepsake | Subject 12's camp | None, story item |

**Frame pattern: the Ribcage.** 7 wide by 13 tall, front view, top row first. Walls bow in and out like ribs, with sculk catalysts as the joints. It takes 18 crying obsidian (4 of them hold item frames with echo shards), 5 sculk catalysts and 7 waxed copper.

```text
. . . K . . .
. . O . O . .
. O . . . O .
O . . . . . O
E . . . . . E
. K . . . K .
O . . . . . O
E . . . . . E
. K . . . K .
O . . . . . O
O . . . . . O
. O . . . O .
U U U U U U U

O = crying obsidian   E = crying obsidian with an echo shard in an item frame
K = sculk catalyst    U = waxed copper   . = open
```

**Staged ruined portals:** three ruined portals placed along the route (near the road to the lab, near the camp, and on the way to the Ancient City). Each is edited to hold about 7 crying obsidian, so she can collect enough without a long hunt. The Nether stays available as a backup. Crying obsidian only drops when mined with a diamond or netherite pickaxe, so Subject 12's chest at the camp holds a netherite pickaxe for her.

**How it works in the finale**

1. She builds the frame in the Ancient City using the correct pattern.
2. A command check confirms the blocks are correct. Only then do the portal effects start.
3. She places the activation item. The entity appears and walks slowly toward her.
4. If she does not attack it in any way during its approach (under 10 seconds), the Release ending plays. Any attack, including arrows, tridents or lava, starts the Cleansing fight.

## Puzzles and Clue Chain

The main puzzle is understanding R-1 well enough to heal it. Each clue is a single, obvious step, and there is only one real cipher.

1. **Lab coordinates (Act 1):** Wren's journal forbids going to a place and gives its exact coordinates as the warning. The irony is the clue.
2. **Lab entry (Act 2):** a keycard item from a dead guard opens the archive door. It's a light redstone or command check.
3. **The cipher (Act 2):** Marrow's terminal password is encoded with a simple shift or keyword cipher. The key is written in his desk diary. The decoded word unlocks the website.
4. **The website (Act 2, outside the game):** a password page holds the unredacted R-1 incident file and the correct Threshold pattern. It's essential because the in-game copy is redacted. Host it as a hidden page on a new site with its own custom domain. Keep a printed backup in case the site fails.
5. **Camp coordinates (Act 2):** the lab's subject-tracking log gives Subject 12's last known position.
6. **Component map (Act 3):** Subject 12 left an in-game map item with locations marked.
7. **Activation (Finale):** the pattern from the website, plus the mercy choice.

**Out-of-game extras (optional):** a printed, partly redacted institute dossier as part of the birthday gift. It mirrors the in-game files and could hold the website address.

## Ambiance and Environmental Effects

Dread comes from a world that feels wrong and watched. Use these tools throughout, and escalate them act by act.

**World state**

- Ruined settlements: broken roofs, overgrown paths, empty farms, cold campfires.
- Sculk veins creeping along roads and into buildings, getting denser closer to the lab and the city.
- No animals in early areas. Silence is a signal.
- Signs and graffiti in Wren's voice: warnings, prayers, tally marks.

**Light, time and weather**

- Lock time at dusk or night in key areas, and set weather by location (rain on arrival, thunder at reveals).
- Darkness pulses (the Warden's darkness effect) when the entity is near.
- Areas that stay dark, so torches matter.

**Sound**

- Turn off the default music. Use silence plus custom ambience from the resource pack: distant footsteps, breathing, static, faint voices.
- Triggered sounds: a door opening behind her, footsteps that stop when she stops, her own walking sounds echoing a beat late.
- A sculk shrieker sound as the entity's "tell."

**The entity's tricks**

- Things change behind her: torches removed, doors opened, a sign rewritten when she comes back.
- Signs with her username on them.
- The Mimic standing on a ridge, at the end of a hallway, in a window.
- A fake "Subject\_12 joined the game" message in chat in Act 3.
- A one-time jump scare in Act 3: the Mimic right behind her, then gone.

**Mobs**

- Natural mob spawning off in story areas. Spawn corrupted mobs (retextured zombies and skeletons) at set points.
- Escalate from rare stragglers in Act 1 to packs in Act 4.

**Presentation**

- Custom title-screen splash text and menu panorama through the resource pack.
- Redaction blocks in the lab documents.
- Title and subtitle cards at the start of each act.

## Build Tasks and Timeline

At 4 to 6 hours a week, you have about 40 hours. The first real milestone is a playable, tested Act 1 by Dec 6. If Act 1 takes much longer than 8 hours, cut scope then, not in January.

**Schedule (updated Dec 12, supersedes the original timeline):** Phase 1 Foundation, Dec 12 to 20. Phase 2 Build the world, Dec 21 to Jan 5. Phase 3 Finish and hand off, Jan 6 to 12. Birthday is Jan 13. See CLAUDE.md for the current phase plan.

Write the books early. Writing is the largest single chunk of work, and it can happen away from the computer.

### Dev Pipeline

Builds, lore and game logic all live as code in one git repo, and the world is the output. Python scripts build the world at dev time. The datapack runs the game at play time.

**Toolchain**

| Tool | Role | In the final world? |
| --- | --- | --- |
| Minecraft Java 1.21.11 + Fabric loader | Dev client | Minecraft only, no Fabric |
| [GDMC-HTTP mod](https://modrinth.com/mod/gdmc-http-interface) 1.8.x | HTTP API to read and write blocks, run commands and create books in a live world | No |
| [GDPC](https://gdpc.readthedocs.io) (Python) | High-level bindings: place shapes, read terrain heightmaps, place entities | No |
| WorldEdit (optional) | Paste schematics, copy regions, quick manual fixes | No |
| [MCSchematic](https://pypi.org/project/mcschematic/) (optional) | Generate .schem files offline | No |
| Datapack | Runtime logic: triggers, story flags, Mimic, chat, spawns, mercy timer, endings | Yes |
| Resource pack | Retextures, custom sounds, title screen | Yes, embedded in the world |

**Repo layout**

- **build/**: one Python module per location (settlement, lab, camp, Ancient City arena) plus shared helpers: decay pass, sculk spread, loot chests, sign and book placement.
- **lore/**: every book and sign as a text file. A build step turns them into in-game books and signs, so writing stays separate from building.
- **config/**: world seed and the coordinates of every location and trigger zone.
- **datapack/** and **resourcepack/**: the runtime packs.

**Build loop**

1. Generate the world from a fixed seed with the dev mods installed.
2. Record each location's coordinates in the config.
3. Run a location script against the live world. It reads the terrain, places the structure, applies the decay pass, then places loot and lore.
4. Look at it in-game, adjust the script, rerun. Keep scripts idempotent: clear the region before each build.
5. When a location is close to final, freeze it. Make detail fixes by hand, then save the region as a structure file so a rerun can't wipe them.
6. Export: copy the world, remove the dev mods, add the datapack and resource pack, and confirm it loads in plain vanilla.

**Gotchas**

- Pin versions. Minecraft, GDMC-HTTP and GDPC must match. Don't update Minecraft mid-project.
- Seed the random generator per location, so decay and clutter come out the same on every rerun.
- Blocks only place in loaded chunks. Stay near the build site or force-load it.
- Runtime entities (the Mimic, scripted mobs) belong in the datapack, not the build scripts.

**Setup (4 hr)**

- [ ] Install the latest Java Edition and create a test world. Pick a seed with a mountain, a Deep Dark and an Ancient City close together.
- [ ] Set up the dev pipeline above, then learn the datapack basics: functions, scoreboards, and resource pack structure.
- [ ] Set up backups. Keep scripts, lore and packs in one git repo, and copy the world after each session.
- [ ] Set the world to survival with keepInventory on.

**Systems (6 hr)**

- [ ] Story progress flag: one scoreboard value for the current act and beat.
- [ ] Area triggers: run something when she enters a zone.
- [ ] Mimic: spawn the mannequin in her skin, check distance, make it vanish.
- [ ] Entity chat: styled chat messages fired by triggers.
- [ ] Scripted spawns of corrupted mobs at set points.
- [ ] Block corruption: sculk and block swaps on triggers.
- [ ] Respawn points per act. Memory bleed triggers: idle and sleep detection, dream titles, thought messages.

**Act 1 slice (8 hr)**

- [ ] Build the commune settlement and the path out.
- [ ] Write and place Wren's books and signs.
- [ ] Place the Mimic appearances and the first corruption.
- [ ] Playtest 1 with your playtester. Time it and note where they get lost.

**Acts 2 and 3 (10 hr)**

- [ ] Build the lab: archive, keycard door, Marrow's office.
- [ ] Write Marrow's logs, with redactions.
- [ ] Create the cipher and password, and build the website page with the unredacted file and pattern.
- [ ] Build Subject 12's camp, including the fallback storage chest with a netherite pickaxe, and write their journal and cure notes.
- [ ] Make the marked map item and the Act 3 encounter and jump scare. Stage the three ruined portals with crying obsidian.

**Endgame (8 hr)**

- [ ] Retexture the Warden as the entity, plus the corrupted mob textures.
- [ ] Threshold block check and portal effects.
- [ ] Mercy timer: detect any attack, including projectiles and lava, during its approach (under 10 seconds).
- [ ] Release and Cleansing endings, plus the Loop respawn on finale death.
- [ ] Boss tuning: health, damage, arena.

**Polish (4 hr)**

- [ ] Custom ambient sounds, music off, title cards. Record Okafor's hummed song.
- [ ] Full playtest from a fresh world copy.
- [ ] Package the world with the resource pack embedded, and test it on her machine.

## Open Questions

**Decided**

- **Birthday:** Jan 13. Polish ends Jan 10, leaving Jan 11 to 12 as buffer.
- **Names:** R-1, Azrael (the Believer's people call it the Rot), Wren, Dr. Elias Marrow, Subject 12. The player is Subject 13.
- **Game mode:** survival. The hardest components are also stocked in a storage chest at Subject 12's camp as a fallback if she gets stuck.
- **Keep inventory on death:** on.
- **Mercy mechanic:** any attack counts, including arrows, tridents, lava and other indirect damage. The approach lasts under 10 seconds (9 in the build). She may move or back away: only harming it fails (decided Dec 13).
- **Death in the finale:** she respawns as the next test subject (Subject 14) and tries again.
- **Website hosting:** a new site on its own custom domain, with the files on a hidden page.

**Still open**

- [ ] **Physical gift:** whether to include a printed dossier, and what it holds.

Every book, sign and chat line is planned in Lore Plan.
