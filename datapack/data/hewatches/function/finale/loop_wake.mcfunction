# Run as her, alive again after the Loop: a black screen, then the spawn ruin.
tag @s remove hw_loop_pending
function hewatches:story/gen/to_spawn
function hewatches:story/gen/respawn_city
effect give @s minecraft:blindness 4 0 true
title @s times 10 80 30
title @s subtitle {text:"Again.",color:"gray"}
title @s title {text:"SUBJECT 14",color:"white"}
