execute store result bossbar hewatches:azrael value run data get entity @e[type=minecraft:warden,tag=hw_azrael,limit=1] Health
execute unless entity @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:finale/cleansed
