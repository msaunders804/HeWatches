# Once a second.
scoreboard players set #clock hw_clock 0
execute as @a[gamemode=!spectator] at @s run function hewatches:story/player_second
execute unless score #lab.door hw_flag matches 1 run function hewatches:lab/gen/door_check
# The Threshold is only checked while someone is near it.
scoreboard players set #near hw_state 0
execute as @a[gamemode=!spectator] if function hewatches:threshold/gen/near run scoreboard players set #near hw_state 1
execute if score #near hw_state matches 1 if score #act story matches 3.. run function hewatches:threshold/second
execute if score #frame hw_state matches 1 unless score #finale hw_state matches 4.. run function hewatches:threshold/gen/effects
