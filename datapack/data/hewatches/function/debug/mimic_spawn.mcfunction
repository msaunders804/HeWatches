# Make the Mimic appear 35 blocks ahead of you, on the ground, and announce
# appear/vanish in chat. Still obeys the rules: nothing happens if a Mimic
# already exists or a player is too close to that spot.
scoreboard players set #mimic hw_debug 1
execute at @s rotated ~ 0 positioned ^ ^ ^35 positioned over motion_blocking_no_leaves run function hewatches:mimic/gen/summon
