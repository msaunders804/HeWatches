# As and at a player, once a second: count the seconds she has not moved (B-01 at 30).
execute store result score #x hw_px run data get entity @s Pos[0] 10
execute store result score #z hw_pz run data get entity @s Pos[2] 10
execute if score #x hw_px = @s hw_px if score #z hw_pz = @s hw_pz run scoreboard players add @s hw_still 1
execute unless score #x hw_px = @s hw_px run scoreboard players set @s hw_still 0
execute unless score #z hw_pz = @s hw_pz run scoreboard players set @s hw_still 0
scoreboard players operation @s hw_px = #x hw_px
scoreboard players operation @s hw_pz = #z hw_pz
execute if score @s hw_still matches 30 if score #act story matches 1..3 run function hewatches:bleed/song_once
