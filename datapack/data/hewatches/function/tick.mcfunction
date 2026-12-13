# Runs every tick (20 times a second) via #minecraft:tick.
function hewatches:zone/check_all
execute if score #coords hw_debug matches 1 as @a run function hewatches:debug/coords_show
