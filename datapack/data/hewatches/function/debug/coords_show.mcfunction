# Runs every tick as each player while #coords hw_debug is 1. data get rounds down,
# so these are block coordinates. Yaw: 0 south, 90 west, 180/-180 north, -90 east.
execute store result score @s hw_x run data get entity @s Pos[0]
execute store result score @s hw_y run data get entity @s Pos[1]
execute store result score @s hw_z run data get entity @s Pos[2]
execute store result score @s hw_yaw run data get entity @s Rotation[0]
title @s actionbar [{text:"X ",color:"gray"},{score:{name:"@s",objective:"hw_x"},color:"white"},{text:"  Y ",color:"gray"},{score:{name:"@s",objective:"hw_y"},color:"white"},{text:"  Z ",color:"gray"},{score:{name:"@s",objective:"hw_z"},color:"white"},{text:"  yaw ",color:"gray"},{score:{name:"@s",objective:"hw_yaw"},color:"white"}]
