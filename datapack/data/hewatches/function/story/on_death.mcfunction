# Run as a player who just died.
scoreboard players set @s hw_deaths 0
execute if score #encounter hw_state matches 1 run function hewatches:camp/encounter_end
execute if score #finale hw_state matches 1..3 run function hewatches:finale/loop_die
execute if score #finale hw_state matches 5 run function hewatches:finale/loop_die
