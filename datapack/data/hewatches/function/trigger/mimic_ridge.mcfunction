# "It stood on the ridge past the wheat" (W-02). G-13 and G-15 appear after this sighting.
execute if score #ridge hw_flag matches 1 run return 0
scoreboard players set #ridge hw_flag 1
function hewatches:mimic/at/ridge
schedule function hewatches:commune/late_signs 10s replace
