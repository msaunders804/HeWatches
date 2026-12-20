# Act 3 begins at Subject 12's camp. The optional fake join message from the lore plan.
execute if score #act story matches 3.. run return 0
function hewatches:story/set {act:3,beat:0}
function hewatches:story/act_title {n:"III",name:"The Camp"}
function hewatches:story/gen/respawn_camp
tellraw @a {translate:"multiplayer.player.joined",with:["Subject_12"],color:"yellow"}
