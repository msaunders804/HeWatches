# The Loop: she died in the finale (C-12b). Reset the finale; she wakes at spawn as Subject 14.
function hewatches:line/c-12b
execute as @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/remove
bossbar remove hewatches:azrael
scoreboard players reset #mercy hw_state
scoreboard players set #finale hw_state 0
kill @e[type=minecraft:marker,tag=hw_door]
schedule clear hewatches:finale/approach
function hewatches:commune/loop_signs
function hewatches:story/set {act:4,beat:9}
tag @s add hw_loop_pending
