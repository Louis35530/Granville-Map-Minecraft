# Près d'un joueur (8 blocs) : l'habitant le regarde
execute as @a at @s as @e[type=minecraft:mannequin,tag=granville.pnj,distance=..8] at @s run rotate @s facing entity @p eyes
# Un peu plus loin (8 à 48 blocs) : il se promène dans la maison
execute as @a at @s as @e[type=minecraft:mannequin,tag=granville.pnj,distance=8..48] at @s run function granville:pnj/promenade
schedule function granville:pnj/boucle 20t replace
