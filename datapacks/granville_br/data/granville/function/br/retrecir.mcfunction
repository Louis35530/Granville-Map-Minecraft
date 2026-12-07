execute unless score #partie br_etat matches 1 run return 0
function granville:br/retrecir_m with storage granville:br partie
tellraw @a {"text":"La zone rétrécit ! Reste à l'intérieur de la bordure.","color":"red","bold":true}
