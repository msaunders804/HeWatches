# Every tick while the approach is running (#mercy hw_state 1).
execute as @e[type=minecraft:warden,tag=hw_azrael] at @s run function hewatches:mercy/check
# Gone without being seen to take damage (an instant kill, or something removed it): still an attack.
execute if score #mercy hw_state matches 1 unless entity @e[type=minecraft:warden,tag=hw_azrael] run function hewatches:mercy/attacked
scoreboard players remove #mercy hw_timer 1
execute if score #mercy hw_state matches 1 if score #mercy hw_timer matches ..0 run function hewatches:mercy/released
