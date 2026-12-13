# Run as the Mimic. Gone without a trace: drop it out of the world first, so the
# death animation and puff happen far below, out of sight.
execute if score #mimic hw_debug matches 1 run tellraw @a [{text:"[hw] ",color:"dark_aqua"},{text:"mimic vanished",color:"gray"}]
tp @s ~ -1000 ~
kill @s
