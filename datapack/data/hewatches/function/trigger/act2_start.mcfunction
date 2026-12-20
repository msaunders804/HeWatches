# Act 2 begins at the lab gate.
execute if score #act story matches 2.. run return 0
function hewatches:story/set {act:2,beat:0}
function hewatches:story/act_title {n:"II",name:"The Lab"}
function hewatches:story/gen/respawn_lab
weather rain 6000
