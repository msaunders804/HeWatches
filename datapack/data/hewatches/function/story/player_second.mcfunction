# As and at each player, once a second.
# Book pickups. Minecraft cannot tell when a book is read, so lines tied to a book fire when
# she takes it (from a lectern: Take Book), some after a delay (lore plan, Azrael Chat Script).
execute unless score #got.M-02 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"M-02"}] run function hewatches:story/got/m-02
execute unless score #got.W-07 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"W-07"}] run function hewatches:story/got/w-07
execute unless score #got.M-04 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"M-04"}] run function hewatches:story/got/m-04
execute unless score #got.X-04 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"X-04"}] run function hewatches:story/got/x-04
execute unless score #got.S-01 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"S-01"}] run function hewatches:story/got/s-01
execute unless score #got.S-02 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"S-02"}] run function hewatches:story/got/s-02
execute unless score #got.S-04 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"S-04"}] run function hewatches:story/got/s-04
execute unless score #got.S-05 hw_flag matches 1 if items entity @s container.* minecraft:written_book[minecraft:custom_data~{hw_lore:"S-05"}] run function hewatches:story/got/s-05
# C-04: she leaves the lab with X-04.
execute if score #got.X-04 hw_flag matches 1 unless score #c04 hw_flag matches 1 if function hewatches:story/gen/away_from_lab run function hewatches:story/c_04
# C-08: the first component, in Act 4.
execute if score #act story matches 4 unless score #c08 hw_flag matches 1 if items entity @s container.* #hewatches:components run function hewatches:story/c_08
# Act 4 safety net: she left the camp without taking S-04 or S-05, so the encounter never came.
execute if score #act story matches 3 unless score #encounter hw_state matches 1.. if function hewatches:story/gen/away_from_camp run function hewatches:story/act4_start
# B-01: Okafor's song when she stands still.
function hewatches:bleed/still
