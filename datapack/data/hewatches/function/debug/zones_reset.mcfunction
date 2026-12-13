# Let every zone fire again (keeps the story state).
function hewatches:zone/reset
tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"zone flags reset",color:"gray"}]
