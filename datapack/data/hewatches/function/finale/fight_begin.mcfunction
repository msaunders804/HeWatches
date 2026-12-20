# She struck it: the Cleansing. It fights back as a full boss (mercy/attacked turned its AI on).
execute unless score #finale hw_state matches 2 run return 0
scoreboard players set #finale hw_state 5
bossbar remove hewatches:azrael
bossbar add hewatches:azrael {text:"Azrael"}
bossbar set hewatches:azrael color white
bossbar set hewatches:azrael style notched_10
execute store result bossbar hewatches:azrael max run attribute @e[type=minecraft:warden,tag=hw_azrael,limit=1] minecraft:max_health get
bossbar set hewatches:azrael players @a
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s run playsound minecraft:entity.warden.roar hostile @a ~ ~ ~ 3 0.8
effect give @a minecraft:darkness 4 0 true
