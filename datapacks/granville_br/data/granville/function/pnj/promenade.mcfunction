execute store result score @s br_hasard run random value 1..6
execute if score @s br_hasard matches 1 run rotate @s ~90 0
execute if score @s br_hasard matches 2 run rotate @s ~-90 0
execute if score @s br_hasard matches 3 run rotate @s ~180 0
# 4 à 6 : avance d'un pas si la case devant est libre et a un sol
execute if score @s br_hasard matches 4..6 positioned ^ ^ ^1 if block ~ ~ ~ #granville:libre if block ~ ~1 ~ #granville:libre unless block ~ ~-1 ~ #granville:libre run tp @s ^ ^ ^-0.5
