# Positioned at the treeline north of the camp.
summon minecraft:warden ~ ~ ~ {Tags:["hw_hunt","hw_new"],PersistenceRequired:1b,Invulnerable:1b,attributes:[{id:"minecraft:attack_damage",base:10d},{id:"minecraft:movement_speed",base:0.25d}],Brain:{memories:{"minecraft:dig_cooldown":{value:{},ttl:2000000000L}}}}
playsound minecraft:entity.warden.emerge hostile @a ~ ~ ~ 3 1
particle minecraft:sculk_soul ~ ~1 ~ 0.6 1 0.6 0.02 40 force
data modify storage hewatches:tmp anger set value {suspects:[{anger:150}]}
data modify storage hewatches:tmp anger.suspects[0].uuid set from entity @p[gamemode=!spectator] UUID
execute as @e[type=minecraft:warden,tag=hw_new] run data modify entity @s anger set from storage hewatches:tmp anger
data remove storage hewatches:tmp anger
tag @e[type=minecraft:warden,tag=hw_new] remove hw_new
effect give @a minecraft:darkness 15 0 true
