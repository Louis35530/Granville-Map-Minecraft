# Habitants (granville.pnj) et passants d'Arnis (arnis.walker) proches d'un joueur
execute as @a at @s as @e[type=minecraft:mannequin,distance=..32] if entity @s[tag=granville.pnj] run function granville:vie/afficher
execute as @a at @s as @e[type=minecraft:mannequin,distance=..32] if entity @s[tag=arnis.walker] run function granville:vie/afficher
schedule function granville:vie/boucle 10t replace
