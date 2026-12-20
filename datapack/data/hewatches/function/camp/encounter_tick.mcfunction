scoreboard players remove #encounter hw_timer 1
execute if score #encounter hw_timer matches ..0 run return run function hewatches:camp/encounter_end
execute unless entity @e[type=minecraft:warden,tag=hw_hunt] run return run function hewatches:camp/encounter_end
execute as @e[type=minecraft:warden,tag=hw_hunt] at @s unless entity @a[gamemode=!spectator,distance=..48] run function hewatches:camp/encounter_end
