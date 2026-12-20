# As and at Azrael, every tick of the approach.
# 1. Harmed? Health below the baseline, or the hurt flash is showing.
execute store result score #hp_now hw_hp run data get entity @s Health 100
execute if score #hp_now hw_hp < @s hw_hp run return run function hewatches:mercy/attacked
execute store result score #hurt hw_hp run data get entity @s HurtTime
execute if score #hurt hw_hp matches 1.. run return run function hewatches:mercy/attacked
# 2. In the finale it walks through the Threshold's opening first (the hw_door marker), then
#    toward her: a straight line at her could clip its head into the frame, and suffocation
#    damage would count as an attack. 1.6 blocks a second (0.08 a tick).
execute if entity @s[tag=!hw_passed] if entity @e[type=minecraft:marker,tag=hw_door,distance=..1.6] run tag @s add hw_passed
execute if entity @s[tag=!hw_passed] if entity @e[type=minecraft:marker,tag=hw_door] facing entity @e[type=minecraft:marker,tag=hw_door,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.08 run tp @s ~ ~ ~ ~ ~
execute if entity @s[tag=!hw_passed] if entity @e[type=minecraft:marker,tag=hw_door] at @s run return run function hewatches:mercy/step
#    Then stop 3 blocks from her.
execute if entity @p[gamemode=!spectator,distance=..3] run return 0
execute facing entity @p[gamemode=!spectator] feet rotated ~ 0 positioned ^ ^ ^0.08 run tp @s ~ ~ ~ ~ ~
execute at @s run function hewatches:mercy/step
