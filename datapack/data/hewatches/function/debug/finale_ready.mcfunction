# Act 4 with a finished Threshold, standing on the deck with the compass. Walk to the door holding it.
function hewatches:story/set {act:4,beat:0}
scoreboard players reset #finale hw_state
scoreboard players reset #frame hw_state
function hewatches:threshold/gen/test_build
function hewatches:debug/gen/goto_deck
function hewatches:camp/gen/give_compass
