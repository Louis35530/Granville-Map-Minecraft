scoreboard players set #partie br_etat 0
schedule clear granville:br/retrecir
worldborder center 0 0
worldborder set 59999968
gamemode creative @a
tellraw @a {"text":"Partie terminée. Pour rejouer : /function granville:br/petite (ou moyenne, grande).","color":"green"}
