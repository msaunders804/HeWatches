# Hint Guide

For when she gets stuck. Every stuck point has three tiers: a **nudge**, a **hint**, and the **answer**. Read only as far as you need. `build/gen_site.py` turns the player sections into `site/hints.html` (tap to reveal each tier) and fills `{LAB}`, `{CAMP}` and `{DOMAIN}` from config.

Rules this guide keeps (from the bible): every clue in the game points to one clear next step, and the game itself never hands over a puzzle answer. This guide is the only place that does, and only in the third tier.

## Before you start

### How do I see my coordinates?
- **Nudge:** Minecraft can show where you are standing, as three numbers.
- **Hint:** Press F3 (on some keyboards Fn+F3). Look for the line that starts with XYZ.
- **Answer:** The first number is X (east and west), the second is Y (height), the third is Z (north and south). Walk until your X and Z match the numbers you were given. Y does not matter much on the surface.

### I died. Did I lose everything?
- **Nudge:** You keep what you carry.
- **Hint:** Keep Inventory is on. You wake at the last place the story brought you.
- **Answer:** Nothing is lost. You respawn at the spawn ruin in Act 1, the lab gate in Act 2, the camp in Acts 3 and 4, and the city once you have reached its heart.

## Act 1: Waking

### I woke up in a ruin. Where do I go?
- **Nudge:** Read the signs around you, all of them.
- **Hint:** One of the signs points the way.
- **Answer:** The sign that says HARROW'S REST points north to the commune. Walk north, down the hill: you can see its wall from the top, and a trail at the bottom leads to the south gate.

### What am I supposed to do in the commune?
- **Nudge:** The people who lived here wrote things down.
- **Hint:** Look for lecterns with books in the buildings: the schoolhouse, the chapel, the Elders' hall and Wren's house (both floors).
- **Answer:** Read every book. You can take them with "Take Book". The one that matters most is the Ledger of the Elders, in the Elders' hall, west of the square.

### Where is the Gray Place?
- **Nudge:** The Elders wrote down where never to go.
- **Hint:** The Ledger of the Elders gives exact numbers for the Gray Place. Wren's last entry, on a lectern just outside the north gate, says she went there.
- **Answer:** The Gray Place is at {LAB}. Leave by the north gate and follow the worn trail and the road signs north.

## Act 2: The Lab

### The archive door will not open.
- **Nudge:** Someone at the gate wanted you to get in.
- **Hint:** Search the small guardhouse just inside the gate. Read what is in the chest.
- **Answer:** Take the Security Keycard from Officer Reyes' chest in the guardhouse. Carry it to the iron door beside the ARCHIVE / KEYCARD REQUIRED sign in the corridor and stand right at the door. It opens by itself.

### The archive terminal shows a strange word.
- **Nudge:** The password was set by Marrow. Find his office.
- **Hint:** Marrow's desk diary explains how he makes his passwords, and the first page tells you the number he uses.
- **Answer:** Marrow moves every letter forward by Ellie's age, and Ellie is seven. To decode, move every letter of ZAPSSDHALY back seven places (Z becomes S, A becomes T, and so on, wrapping around the alphabet). The password is STILLWATER, the lake from his research log.

### I have the password. Where do I use it?
- **Nudge:** The terminal says the records are kept offsite.
- **Hint:** Look at the bottom of the terminal page. That is a website address.
- **Answer:** Open {DOMAIN} in a web browser, outside the game, and enter STILLWATER. Read both documents. Save or print the frame pattern: you will need it later.

### Where do I go after the lab?
- **Nudge:** Someone walked out of here alive.
- **Hint:** Find the security room. It tracked who left.
- **Answer:** The tracking printout in the security room gives Subject 12's last known position: {CAMP}. It is north-west of the lab, over the ridge.

## Act 3: The Camp

### I found the camp. Now what?
- **Nudge:** Subject 12 left everything for whoever came next.
- **Hint:** Read every book at the camp: at the entrance, in the tent, and by the broken frame. Then open the chest beside the tent.
- **Answer:** The chest holds a netherite pickaxe with Silk Touch, Subject 12's Map, Subject 12's Compass and several of the hardest materials. Take all of it. Threshold Notes (by the broken frame) is the shopping list.

### Something huge is chasing me.
- **Nudge:** Subject 12's notes and its own words tell you what to do.
- **Hint:** You cannot fight it now. Get away.
- **Answer:** Run. It gives up after about 30 seconds, or once you are far enough away. If it catches you, you wake at the camp with everything you had.

## Act 4: The Cure

### What do I need to build?
- **Nudge:** Subject 12 wrote a list, and the website has the shape.
- **Hint:** Threshold Notes lists the materials. The website's Appendix C shows how many of each and where they go.
- **Answer:** 18 crying obsidian, 5 sculk catalysts, 4 echo shards (each in an item frame, so 4 item frames), and 7 copper blocks.

### Where do I get crying obsidian?
- **Nudge:** Look at Subject 12's Map.
- **Hint:** The red X marks are broken portals that weep. You need a diamond or netherite pickaxe.
- **Answer:** There are three broken portals with 7 crying obsidian each: one on a hill beside the road from the commune to the lab, one far north of the camp, and one in a meadow far west of the camp (next to an old outpost). Mine it with the netherite pickaxe from the camp chest.

### Where do I get sculk catalysts and echo shards?
- **Nudge:** The Deep Dark, and the city at its heart.
- **Hint:** Catalysts only drop with Silk Touch. Echo shards are in the Ancient City's chests.
- **Answer:** The camp chest already has 5 sculk catalysts and 4 echo shards. More catalysts grow all over the Ancient City (mine them with the Silk Touch pickaxe), and there is a chest of echo shards on the ledge by the great frame in the city's heart.

### Where do I get copper?
- **Nudge:** Subject 12 said the lab is full of it.
- **Hint:** Look at the tanks and pipes in the lab's research room.
- **Answer:** Mine the copper tanks in the lab bench room (east of the corridor, first door). Any pickaxe works. You can also craft a copper block from 9 copper ingots. Waxed or not, any copper block counts.

### How do I get down to the city?
- **Nudge:** The map marks the way down.
- **Hint:** It is just north of the camp, at the foot of the ridge.
- **Answer:** Follow the trail north from the camp to the stone shaft with a copper frame on top. Its door is on the south side. The stairs go all the way down; a bridge at the bottom leads to the deck in the city's heart. Go quietly: the city wakes things that hear you.

### Where do I build the Threshold?
- **Nudge:** Where the sculk is thickest. Someone left a mark.
- **Hint:** Find Marrow's last sign on the deck in the heart of the city.
- **Answer:** On the deck, a strip of 7 copper-colored floor blocks marks the bottom row. Stand the frame on that strip, beside the I'M SORRY / E.M. sign, facing the great stone frame.

### I built it and nothing happens.
- **Nudge:** Check the shape against the website, block by block.
- **Hint:** The echo shards go in item frames on the four E blocks, and the inside must be completely empty (no torches, no stray blocks).
- **Answer:** Bottom row: 7 copper on the marked strip. Then, from the bottom up: crying obsidian at the 2nd and 6th position; crying obsidian at both ends for 2 rows; catalysts at the 2nd and 6th position; crying obsidian with an echo shard frame at both ends; crying obsidian at both ends; catalysts at the 2nd and 6th; echo shard frames on crying obsidian at both ends; crying obsidian at both ends; crying obsidian at the 2nd and 6th; crying obsidian at the 3rd and 5th; a catalyst in the middle at the top. When it is right, the opening fills with light and a voice speaks.

### The frame glows. What now?
- **Nudge:** Subject 12 told you what to bring.
- **Hint:** "Bring it to the door."
- **Answer:** Hold Subject 12's Compass in your hand and walk up to the Threshold (or put it in an item frame on it).

## The Finale

### It is coming toward me. What do I do?
- **Nudge:** Read Subject 12's Last Entry again.
- **Hint:** It told you itself: be still.
- **Answer:** Do not hurt it in any way: no sword, no arrows, no lava, nothing. You may step back if you need to. Let it come to you and pass.

### I died, and woke up as Subject 14.
- **Nudge:** Read the signs where you woke.
- **Hint:** The Threshold is still standing. You can try again.
- **Answer:** Go back to the city's heart with the compass and bring it to the door again. And this time, don't strike it.

## For the host

Not for the player. Commands for rescuing a stuck game (type them in chat; cheats must be on):

| Problem | Command |
| --- | --- |
| See every debug tool | `/function hewatches:debug/help` |
| Which Threshold blocks are wrong | `/function hewatches:debug/threshold_explain` (stand near the Threshold) |
| A lost story item | `/function hewatches:debug/kit` gives the knife, keycard, map, compass, pickaxe and a full set of materials |
| Lost far away | `/function hewatches:debug/gen/goto_camp` (also `_lab`, `_shaft`, `_deck`, `_portal_1`, `_portal_2`, `_portal_3`, `_outpost`) |
| Where the story thinks she is | `/function hewatches:debug/story_show` |
| The archive door stayed shut | `/function hewatches:lab/gen/door_open` |
