scoreboard players remove #leave hw_timer 1
execute if score #leave hw_timer matches ..0 run return run function hewatches:finale/through
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s if entity @e[type=minecraft:marker,tag=hw_door,distance=..1.6] run return run function hewatches:finale/through
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s facing entity @e[type=minecraft:marker,tag=hw_door,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.08 run tp @s ~ ~ ~ ~ ~
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s run function hewatches:mercy/step
