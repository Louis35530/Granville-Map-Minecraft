data modify storage granville:br partie set value {}
$data modify storage granville:br partie set value {fin:$(fin),duree:$(duree)}
$worldborder center $(x) $(z)
$worldborder set $(taille)
worldborder damage amount 1
worldborder warning distance 20
time set day
weather clear
clear @a
effect clear @a
gamemode adventure @a
effect give @a minecraft:instant_health 1 10 true
effect give @a minecraft:saturation 1 20 true
effect give @a minecraft:resistance 20 255 true
$spreadplayers $(x) $(z) 60 $(rayon) false @a
scoreboard players reset @a br_morts
scoreboard players set #partie br_etat 1
title @a title {"text":"GRANVILLE","color":"gold","bold":true}
title @a subtitle {"text":"Battle royale : fouille les maisons !","color":"yellow"}
tellraw @a {"text":"La zone commence à rétrécir dans 60 secondes.","color":"red"}
schedule function granville:br/retrecir 60s
