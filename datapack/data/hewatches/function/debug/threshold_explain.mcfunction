# Say which cells of the Ribcage are wrong or missing (nothing printed = correct).
function hewatches:threshold/gen/explain
tellraw @s [{text:"[hw] ",color:"dark_aqua"},{text:"frame check done (frame state ",color:"gray"},{score:{name:"#frame",objective:"hw_state"},color:"white"},{text:")",color:"gray"}]
