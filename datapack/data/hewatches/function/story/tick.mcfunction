# The story's per-tick work. Heavier checks run once a second (story/second).
# A player who has never been set up: a new game.
execute as @a[tag=!hw_joined] at @s run function hewatches:story/first_join
# Deaths (hw_deaths counts them; @a also sees dead players).
execute as @a[scores={hw_deaths=1..}] run function hewatches:story/on_death
# Back from the dead after the Loop (@e never selects a dead player).
execute as @e[type=minecraft:player,tag=hw_loop_pending] at @s run function hewatches:finale/loop_wake
execute if entity @e[type=minecraft:mannequin,tag=hw_scare,limit=1] run function hewatches:camp/scare_tick
execute if score #encounter hw_state matches 1 run function hewatches:camp/encounter_tick
execute if score #finale hw_state matches 3 run function hewatches:finale/leave_tick
execute if score #finale hw_state matches 5 run function hewatches:finale/fight_tick
scoreboard players add #clock hw_clock 1
execute if score #clock hw_clock matches 10 if score #frame hw_state matches 1 unless score #finale hw_state matches 4.. run function hewatches:threshold/gen/effects
execute if score #clock hw_clock matches 20.. run function hewatches:story/second
