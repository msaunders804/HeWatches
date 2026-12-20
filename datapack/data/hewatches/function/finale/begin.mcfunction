# The compass is at the door. Azrael confirms what she is (C-13), then comes to her (C-10).
scoreboard players set #finale hw_state 1
function hewatches:story/set {act:5,beat:0}
function hewatches:threshold/gen/at_center {f:"hewatches:finale/place_door"}
function hewatches:line/c-13
effect give @a minecraft:darkness 5 0 true
function hewatches:threshold/gen/at_start {f:"hewatches:finale/stir"}
schedule function hewatches:finale/approach 5s replace
