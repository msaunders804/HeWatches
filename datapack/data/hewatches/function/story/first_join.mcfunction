# A new game, for a player never set up before (no hw_joined tag). Run as and at her.
tag @s add hw_joined
function hewatches:story/setup_world
function hewatches:story/gen/setup_spawn
# Wake at the spawn ruin, facing south (not in creative: that is the builder at work).
execute if entity @s[gamemode=!creative,gamemode=!spectator] run function hewatches:story/gen/to_spawn
# B-02: The Good Knife. It was Wren's.
give @s minecraft:iron_sword[minecraft:item_name="The Good Knife",minecraft:custom_data={hw_knife:1b}]
function hewatches:story/act_title {n:"I",name:"Waking"}
