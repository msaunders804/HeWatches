# Runs on world load and on every /reload (via #minecraft:load).
# On world load no player is online yet, so this message only shows after /reload.
tellraw @a [{text:"[hewatches] ",color:"dark_aqua"},{text:"datapack loaded",color:"gray"}]
