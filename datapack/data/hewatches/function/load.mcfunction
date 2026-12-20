# Runs on world load and on every /reload (via #minecraft:load).
# On world load no player is online yet, so this message only shows after /reload.

# Story state: one objective. Fake players #act and #beat hold the current act and beat.
scoreboard objectives add story dummy
# Fire-once flags (1 = already fired). Holders are named like #zone.<id>.
scoreboard objectives add hw_flag dummy
# Debug toggles, e.g. #zones (1 = show zone names and corners).
scoreboard objectives add hw_debug dummy
# Mercy: #mercy hw_state (1 approaching, 2 released, 3 attacked), #mercy hw_timer
# (ticks left), hw_hp (Azrael's health x100 baseline, and scratch values).
scoreboard objectives add hw_state dummy
scoreboard objectives add hw_timer dummy
scoreboard objectives add hw_hp dummy
# Mimic lifetime in ticks, counts down to 0 (then it vanishes).
scoreboard objectives add hw_life dummy
# Debug coordinate readout (debug/coords_on).
scoreboard objectives add hw_x dummy
scoreboard objectives add hw_y dummy
scoreboard objectives add hw_z dummy
scoreboard objectives add hw_yaw dummy
# Story systems (Dec 19): deaths (the Loop, the encounter), the once-a-second clock,
# standing still (B-01: hw_still seconds, hw_px/hw_pz last position x10).
scoreboard objectives add hw_deaths deathCount
scoreboard objectives add hw_clock dummy
scoreboard objectives add hw_still dummy
scoreboard objectives add hw_px dummy
scoreboard objectives add hw_pz dummy

# A brand-new world starts at act 1, beat 0. Existing progress is kept on /reload.
execute unless score #act story matches 1.. run function hewatches:story/set {act:1,beat:0}

tellraw @a [{text:"[hewatches] ",color:"dark_aqua"},{text:"datapack loaded",color:"gray"}]
