# As and at Azrael, every tick of the approach.
# 1. Harmed? Health below the baseline, or the hurt flash is showing.
execute store result score #hp_now hw_hp run data get entity @s Health 100
execute if score #hp_now hw_hp < @s hw_hp run return run function hewatches:mercy/attacked
execute store result score #hurt hw_hp run data get entity @s HurtTime
execute if score #hurt hw_hp matches 1.. run return run function hewatches:mercy/attacked
# 2. Walk toward the nearest player at 1.6 blocks a second (0.08 a tick),
#    stopping 3 blocks from her. It keeps its height: the finale deck is flat.
execute if entity @p[gamemode=!spectator,distance=..3] run return 0
execute facing entity @p[gamemode=!spectator] feet rotated ~ 0 positioned ^ ^ ^0.08 run tp @s ~ ~ ~ ~ ~
