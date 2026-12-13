# Azrael appears 14 blocks ahead of you, says C-10 and walks toward you.
# Do nothing for 9 seconds: MERCY. Hit it in any way: ATTACKED.
scoreboard players set #mercy hw_debug 1
scoreboard players reset #mercy hw_state
execute at @s rotated ~ 0 positioned ^ ^ ^14 positioned over motion_blocking_no_leaves run function hewatches:mercy/begin
function hewatches:line/c-10
