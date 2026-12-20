# Every time she gets into a bed: the next dream (B-03, B-07, B-11, B-13, B-14), and Okafor's song (B-01, acts 1 to 3).
advancement revoke @s only hewatches:slept
scoreboard players add #dream hw_flag 1
execute if score #dream hw_flag matches 1 run function hewatches:line/b-03
execute if score #dream hw_flag matches 2 run function hewatches:line/b-07
execute if score #dream hw_flag matches 3 run function hewatches:line/b-11
execute if score #dream hw_flag matches 4 run function hewatches:line/b-13
execute if score #dream hw_flag matches 5 run function hewatches:line/b-14
execute if score #act story matches 1..3 run function hewatches:bleed/song
