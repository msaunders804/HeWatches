# The Release ending (C-11, then the RELEASED card). The sculk recedes and the sky clears to day.
function hewatches:line/c-11
title @a times 20 140 40
title @a subtitle {text:"The world is yours, Subject 13.",color:"gray"}
title @a title {text:"RELEASED",color:"white"}
function hewatches:finale/gen/recede
time set day
weather clear
function hewatches:story/set {act:5,beat:1}
