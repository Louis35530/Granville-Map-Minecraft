# Pas en Paisible : sinon les roquettes/grenades de Guns++ (creepers) n'explosent pas
difficulty normal
scoreboard objectives add br_morts deathCount
scoreboard objectives add br_etat dummy
scoreboard objectives add br_vivants dummy
# Barre de vie des joueurs : cœurs sous le pseudo et dans la liste (Tab)
scoreboard objectives add br_vie health {"text":"❤","color":"red"}
scoreboard objectives modify br_vie rendertype hearts
scoreboard objectives setdisplay below_name br_vie
scoreboard objectives setdisplay list br_vie
# Barre de vie des habitants et des passants, mise à jour 2 fois par seconde
schedule function granville:vie/boucle 10t replace
# Mouvements des habitants, toutes les secondes
scoreboard objectives add br_hasard dummy
schedule function granville:pnj/boucle 20t replace
