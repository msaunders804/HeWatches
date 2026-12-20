# Runs every tick (20 times a second) via #minecraft:tick.
function hewatches:zone/check_all
execute if score #coords hw_debug matches 1 as @a run function hewatches:debug/coords_show
execute if entity @e[type=minecraft:mannequin,tag=hw_mimic,limit=1] run function hewatches:mimic/gen/tick
execute if score #mercy hw_state matches 1 run function hewatches:mercy/tick
function hewatches:story/tick
