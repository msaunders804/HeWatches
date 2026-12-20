# Once a second while a player is within 40 blocks of the Threshold (act 3 on).
execute store result score #ok hw_state run function hewatches:threshold/gen/is_complete
execute if score #ok hw_state matches 1 unless score #frame hw_state matches 1 run function hewatches:threshold/on_complete
execute if score #ok hw_state matches 0 if score #frame hw_state matches 1 unless score #finale hw_state matches 1.. run scoreboard players set #frame hw_state 0
# She brings Subject 12's Compass to the finished door: the finale.
execute if score #frame hw_state matches 1 unless score #finale hw_state matches 1.. if function hewatches:threshold/gen/compass_near run function hewatches:finale/begin
