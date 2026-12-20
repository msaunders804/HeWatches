# It sinks back into the ground. Act 4 begins.
execute unless score #encounter hw_state matches 1 run return 0
scoreboard players set #encounter hw_state 2
execute as @e[type=minecraft:warden,tag=hw_hunt] at @s run particle minecraft:sculk_soul ~ ~1 ~ 0.6 1 0.6 0.02 30 force
execute as @e[type=minecraft:warden,tag=hw_hunt] at @s run playsound minecraft:entity.warden.dig hostile @a ~ ~ ~ 2 1
execute as @e[type=minecraft:warden,tag=hw_hunt] run function hewatches:mercy/remove
effect clear @a minecraft:darkness
schedule function hewatches:story/act4_start 3s replace
