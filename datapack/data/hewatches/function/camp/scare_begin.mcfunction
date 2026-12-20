# The Mimic right behind her (Act 3's one jump scare). Gone when she turns to it, or after 15 seconds.
execute if entity @e[type=minecraft:mannequin,tag=hw_scare] run return 0
scoreboard players set #scare hw_state 0
scoreboard players set #scare hw_timer 300
execute as @a[gamemode=!spectator,limit=1] at @s run function hewatches:mimic/gen/scare_summon
execute as @a at @s run playsound minecraft:block.grass.step player @s ^ ^ ^-1.5 0.9 0.8
