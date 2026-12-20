execute if score #encounter hw_flag matches 1 run return 0
scoreboard players set #encounter hw_flag 1
schedule function hewatches:camp/encounter_begin 10s replace
