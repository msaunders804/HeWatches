# Start Azrael's approach from the current position (run with execute positioned ...).
# Azrael is a Warden with its AI off: this datapack walks it toward the nearest
# player, and mercy/check watches for ANY harm (melee, arrows, tridents, lava,
# fire, explosions, potions) by comparing its health every tick.
# Tuning: window in this file (hw_timer, ticks), speed and reach in mercy/check.
execute if score #mercy hw_state matches 1 run return 0
execute as @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/remove
# dig_cooldown: a Warden with no target burrows into the ground and is gone.
# A cooldown of about 3 years keeps Azrael from ever doing that.
# Boss tuning (the Cleansing fight): 200 health (a vanilla Warden has 500), 15 melee damage.
summon minecraft:warden ~ ~ ~ {Tags:["hw_azrael","hw_new"],NoAI:1b,PersistenceRequired:1b,attributes:[{id:"minecraft:max_health",base:200d},{id:"minecraft:attack_damage",base:15d}],Health:200f,Brain:{memories:{"minecraft:dig_cooldown":{value:{},ttl:2000000000L}}}}
execute as @e[type=minecraft:warden,tag=hw_new] at @s facing entity @p[gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
# Health baseline (x100). Any drop below it is an attack.
execute as @e[type=minecraft:warden,tag=hw_new] store result score @s hw_hp run data get entity @s Health 100
tag @e[type=minecraft:warden,tag=hw_new] remove hw_new
scoreboard players set #mercy hw_state 1
# The mercy window: 9 seconds (180 ticks), under the 10 in the story bible.
scoreboard players set #mercy hw_timer 180
execute if score #mercy hw_debug matches 1 run tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"approach begins: 9 s window",color:"gray"}]
