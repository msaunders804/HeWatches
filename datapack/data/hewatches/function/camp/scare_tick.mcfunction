scoreboard players remove #scare hw_timer 1
execute as @e[type=minecraft:mannequin,tag=hw_scare] at @s facing entity @p eyes run tp @s ~ ~ ~ ~ 0
# She turned around and is looking at it.
execute unless score #scare hw_state matches 1 as @a[gamemode=!spectator] at @s anchored eyes positioned ^ ^ ^1.6 if entity @e[type=minecraft:mannequin,tag=hw_scare,distance=..2] run function hewatches:camp/scare_seen
execute if score #scare hw_timer matches ..0 as @e[type=minecraft:mannequin,tag=hw_scare] run function hewatches:mimic/vanish
