# Remove every Mimic and stop the debug announcements.
execute as @e[type=minecraft:mannequin,tag=hw_mimic] run function hewatches:mimic/vanish
scoreboard players reset #mimic hw_debug
