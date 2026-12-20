# The command check confirms the Ribcage. Only now do the portal effects start.
scoreboard players set #frame hw_state 1
execute unless score #c09 hw_flag matches 1 run function hewatches:line/c-09
scoreboard players set #c09 hw_flag 1
function hewatches:threshold/gen/at_center {f:"hewatches:threshold/complete_fx"}
