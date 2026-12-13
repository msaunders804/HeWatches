# The window ran out and she never harmed it: the Release.
scoreboard players set #mercy hw_state 2
execute if score #mercy hw_debug matches 1 run tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"MERCY: release",color:"green"}]
function hewatches:mercy/on_release
