# Remove Azrael and reset the approach.
execute as @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/remove
scoreboard players reset #mercy hw_state
scoreboard players reset #mercy hw_timer
scoreboard players reset #mercy hw_debug
tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"mercy reset",color:"gray"}]
