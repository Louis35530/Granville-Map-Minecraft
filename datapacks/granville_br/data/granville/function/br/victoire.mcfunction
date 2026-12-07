title @a title {"text":"VICTOIRE","color":"gold","bold":true}
title @a subtitle [{"selector":"@a[gamemode=adventure]","color":"yellow"},{"text":" a gagné !","color":"yellow"}]
tellraw @a [{"selector":"@a[gamemode=adventure]","color":"gold"},{"text":" remporte la partie !","color":"gold"}]
function granville:br/fin
