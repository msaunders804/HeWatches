# The Cleansing, won (C-12a, then the CLEANSED card). The world stays dark and silent.
scoreboard players set #finale hw_state 6
bossbar remove hewatches:azrael
function hewatches:line/c-12a
title @a times 20 140 40
title @a subtitle {text:"You are as they were.",color:"gray"}
title @a title {text:"CLEANSED",color:"white"}
time set midnight
gamerule advance_time false
weather clear
kill @e[type=minecraft:marker,tag=hw_door]
function hewatches:story/set {act:5,beat:2}
