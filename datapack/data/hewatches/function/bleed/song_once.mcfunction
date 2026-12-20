# B-01, at most once per act: rare, as the bible asks.
execute if score #song hw_flag = #act story run return 0
scoreboard players operation #song hw_flag = #act story
function hewatches:bleed/song
