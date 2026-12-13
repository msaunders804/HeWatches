# Back to a fresh start: act 1 beat 0, and every zone can fire again.
function hewatches:story/set {act:1,beat:0}
function hewatches:zone/reset
tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"story and zone flags reset",color:"gray"}]
# story/set already prints the state while zone debug is on.
execute unless score #zones hw_debug matches 1 run function hewatches:debug/story_show
