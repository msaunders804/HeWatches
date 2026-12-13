# Set the story state. Macro: function hewatches:story/set {act:2,beat:0}
$scoreboard players set #act story $(act)
$scoreboard players set #beat story $(beat)
execute if score #zones hw_debug matches 1 run function hewatches:debug/story_show
