# Force the story state. Usage: /function hewatches:debug/story_set {act:2,beat:0}
$function hewatches:story/set {act:$(act),beat:$(beat)}
# story/set already prints the state while zone debug is on.
execute unless score #zones hw_debug matches 1 run function hewatches:debug/story_show
