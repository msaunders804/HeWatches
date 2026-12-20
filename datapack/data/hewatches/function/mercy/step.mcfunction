# Run as and at Azrael while the datapack walks it: step up onto a block (the Threshold's copper row), drop down after.
execute unless block ~ ~ ~ #hewatches:open run tp @s ~ ~1 ~
execute if block ~ ~-1 ~ #hewatches:open run tp @s ~ ~-1 ~
