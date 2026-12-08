# Armes des coffres -> vraies armes Guns++ (toujours actif)
execute as @a run function granville:arme/convertir
# Seulement pendant une partie
execute unless score #partie br_etat matches 1 run return 0
# Un joueur mort devient spectateur
execute as @a[scores={br_morts=1..}] run gamemode spectator @s
scoreboard players reset @a[scores={br_morts=1..}] br_morts
# Dernier survivant : victoire
execute store result score #n br_vivants if entity @a[gamemode=adventure]
execute if score #n br_vivants matches ..1 run function granville:br/victoire
