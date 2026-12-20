# Reset every story system to a fresh start. Books taken from lecterns and chest contents are
# NOT restored by this: rerun the build scripts for that (python build/build_all.py).
function hewatches:story/set {act:1,beat:0}
scoreboard players reset * hw_flag
scoreboard players reset #frame hw_state
scoreboard players reset #finale hw_state
scoreboard players reset #encounter hw_state
scoreboard players reset #scare hw_state
scoreboard players reset #mercy hw_state
execute as @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/remove
execute as @e[type=minecraft:warden,tag=hw_hunt] run function hewatches:mercy/remove
execute as @e[type=minecraft:mannequin] run function hewatches:mimic/vanish
kill @e[type=minecraft:marker,tag=hw_door]
bossbar remove hewatches:azrael
schedule clear hewatches:line/c-02
schedule clear hewatches:line/c-05
schedule clear hewatches:line/c-06
schedule clear hewatches:camp/scare_begin
schedule clear hewatches:camp/encounter_begin
schedule clear hewatches:story/act4_start
schedule clear hewatches:finale/approach
schedule clear hewatches:finale/release_end
schedule clear hewatches:commune/late_signs
function hewatches:lab/gen/door_close
function hewatches:commune/late_signs_remove
function hewatches:commune/loop_signs_remove
advancement revoke @a from hewatches:root
tag @a remove hw_joined
tag @a remove hw_loop_pending
gamerule advance_time true
time set 1000
weather clear
tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"new game: story reset. The next tick sets you up as she would start (in survival: at the spawn ruin).",color:"gray"}]
