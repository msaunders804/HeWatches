scoreboard players set #finale hw_state 4
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s run particle minecraft:sculk_soul ~ ~1.5 ~ 0.8 1.5 0.8 0.05 150 force
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s run playsound minecraft:block.portal.travel ambient @a ~ ~ ~ 0.4 1.2
execute as @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/remove
kill @e[type=minecraft:marker,tag=hw_door]
schedule function hewatches:finale/release_end 2s replace
