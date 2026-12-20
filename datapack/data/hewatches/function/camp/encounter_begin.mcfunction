# Act 3: Azrael's true form, the first encounter. It hunts her; she has to escape (it cannot be hurt).
# It ends after 30 seconds, when she is 48+ blocks away, or if she dies. Then Act 4 begins.
execute if score #encounter hw_state matches 1.. run return 0
scoreboard players set #encounter hw_state 1
scoreboard players set #encounter hw_timer 600
function hewatches:line/c-07
function hewatches:camp/gen/encounter_at {f:"hewatches:camp/encounter_summon"}
