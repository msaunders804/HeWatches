Paste this as your first message to Claude Code in VS Code, with the HeWatches repo open.

---

Read CLAUDE.md and everything in docs/ before doing anything. Then do Phase 1, steps 1 and 2 only:

1. Scaffold the repo per the layout in CLAUDE.md: folders, .gitignore, requirements.txt (gdpc), a minimal datapack skeleton for Minecraft Java 1.21.11 with namespace hewatches (pack.mcmeta plus a load function that prints a confirmation message in chat on /reload), and an empty resource pack skeleton for 1.21.11.
2. Propose a config file format (YAML or JSON) for the seed, location coordinates and trigger zones, with placeholder values.
3. Write a smoke test script in build/ that connects to GDMC-HTTP on localhost:9000 and places one block next to the player's current position.

Then stop and tell me exactly how to test each piece on the dev machine: the venv setup, how to run the smoke test, how to create the directory junctions for the datapack and resource pack, and what I should see in-game.

Do not start the core systems yet. We'll do those one at a time after the smoke test passes.
