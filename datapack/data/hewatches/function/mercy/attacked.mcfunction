# She harmed it during the approach: the Cleansing. Works with or without an
# executing entity (also called when Azrael disappears).
scoreboard players set #mercy hw_state 3
execute if score #mercy hw_debug matches 1 run tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"ATTACKED: cleansing",color:"red"}]
# It fights back: AI on, angry at the nearest player. (The full boss fight and
# the ending come with the endings system.)
execute as @e[type=minecraft:warden,tag=hw_azrael] run data merge entity @s {NoAI:0b}
# Never burrow away mid-fight (see mercy/begin).
execute as @e[type=minecraft:warden,tag=hw_azrael] run data modify entity @s Brain.memories."minecraft:dig_cooldown" set value {value:{},ttl:2000000000L}
# A suspect needs its uuid when written, so build it in storage first.
data modify storage hewatches:tmp anger set value {suspects:[{anger:150}]}
data modify storage hewatches:tmp anger.suspects[0].uuid set from entity @p[gamemode=!spectator] UUID
execute as @e[type=minecraft:warden,tag=hw_azrael] run data modify entity @s anger set from storage hewatches:tmp anger
data remove storage hewatches:tmp anger
function hewatches:mercy/on_attack
