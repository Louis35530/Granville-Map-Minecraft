# Guide du pote : c'est toi qui construis Granville

La map est **déjà générée** : rues, bâtiments, relief et mer sont en place, à taille réelle
(1 bloc = 1 mètre). Ton travail : **parcourir la ville et l'améliorer**, quartier par quartier,
en comparant avec Google Maps. Tu n'as rien de technique à faire : pas de Claude, pas de
commandes Windows, pas de fichiers.

## 1. Ce qu'il te faut (une seule fois)

1. **Minecraft Java 26.3** (le launcher officiel ou TLauncher, les deux marchent).
2. Un **compte gratuit sur aternos.org** (bouton « S'inscrire »). Envoie ton pseudo Aternos
   et ton pseudo Minecraft à Alan : il te donne l'accès au serveur.

## 2. Allumer le serveur et le rejoindre (à chaque fois)

Le serveur est gratuit, il s'éteint tout seul quand personne n'est dessus. Pour jouer :

1. Va sur **aternos.org**, connecte-toi, clique sur le serveur **Granville**.
2. Clique sur le gros bouton vert **Démarrer**. Attends qu'il affiche **En ligne**
   (parfois une file d'attente de quelques minutes : laisse la page ouverte).
3. Lance Minecraft 26.3 → **Multijoueur** → **Ajouter un serveur** → colle l'adresse
   affichée sur Aternos (elle finit par `.aternos.me`). La première fois seulement.
4. Rejoins. Tu es en **mode créatif** : double-appui sur espace pour voler.

## 3. Se repérer

Appuie sur **F3** : la ligne « XYZ » donne ta position. Pour te téléporter au sol :
`/spreadplayers X Z 0 1 false @s` (remplace X et Z par les nombres du tableau).

| Lieu | X | Z |
|---|---|---|
| Église Notre-Dame (Haute-Ville) | 2513 | 3267 |
| Rue du Port (port de Granville) | 2727 | 3259 |
| Phare de la Pointe du Roc | 1927 | 3513 |
| Casino / plage du Plat Gousset | 2962 | 2985 |
| Mairie de Donville-les-Bains | 4306 | 2146 |
| Plage d'Hacqueville | 4055 | 4097 |
| Mairie d'Yquelon | 5895 | 2254 |
| Église de Saint-Pair-sur-Mer | 5013 | 5593 |

Le nord est vers les Z négatifs (le haut de la carte), l'est vers les X positifs.
Coordonnées approximatives : à 20-30 blocs près.

## 4. Comment travailler

Dans l'ordre de [SECTEURS.md](SECTEURS.md), un quartier par session :

1. Ouvre Google Maps (vue satellite et Street View) sur le quartier, à côté du jeu.
2. Promène-toi dans le jeu et compare : bâtiments, toits, façades, places, plages.
3. Corrige et embellis à la main (créatif) : façades, toits, monuments, détails.
4. Pour les grandes surfaces, utilise **WorldEdit** (fiche ci-dessous).
5. Quand un quartier est fini, envoie un message à Alan : « Haute-Ville finie ».

**Avant un gros changement** (raser une rue, refaire un monument) : sur aternos.org →
**Sauvegardes** → **Créer une sauvegarde**. Si tu casses tout, Alan pourra revenir en arrière.

## 5. WorldEdit : la fiche de survie

Tu tapes ces commandes dans le chat du jeu (touche `T`).

| Je veux… | Je tape |
|---|---|
| Prendre la hache de sélection | `//wand` |
| Choisir le 1er coin | clic **gauche** sur un bloc avec la hache |
| Choisir le 2e coin | clic **droit** sur un bloc avec la hache |
| Remplir la zone de pierre | `//set stone` |
| Vider la zone (de l'air) | `//set air` |
| Remplacer la terre par de l'herbe | `//replace dirt grass_block` |
| Copier la zone (place-toi devant) | `//copy` |
| Coller là où je suis | `//paste` |
| **Annuler ma dernière action** | `//undo` |
| Refaire ce que j'ai annulé | `//redo` |

Les noms de blocs sont en anglais : appuie sur **Tab** pendant que tu tapes, Minecraft te
propose la suite. **`//undo` répare presque toutes les erreurs** : n'aie pas peur d'essayer.

## 6. Les règles (courtes)

- On construit **uniquement sur le serveur**. Pas de copie solo à fusionner après.
- Le serveur est privé : ne donne l'adresse à personne d'autre sans en parler à Alan.
- On ne rase pas un quartier entier sans prévenir Alan.
- Si quelque chose manque complètement dans un quartier (rue, bâtiment), dis-le à Alan :
  il peut le régénérer depuis OpenStreetMap. **Une régénération efface les retouches faites
  dans ce quartier**, donc on la fait avant de le décorer.

## 7. Battle royale

La map contient environ 14 000 coffres à butin dans les maisons : armes de base, armes à feu
(Guns++ : pistolets, fusils, fusils à pompe, snipers, munitions, grenades), armures,
nourriture, potions. Ils se remplissent quand on les ouvre. Environ 1 400 habitants vivent dans
les maisons et des passants marchent dans les rues ; ils ne sont pas invincibles. Les cœurs
au-dessus des joueurs et des habitants montrent leur vie.

**Avant chaque partie** : sur aternos.org → **Sauvegardes** → **Créer une sauvegarde**.
Après la partie, restaure-la : les coffres redeviennent pleins.

Pour lancer (à au moins 2 joueurs), un opérateur tape :

| Partie | Commande | Zone |
|---|---|---|
| Petite | `/function granville:br/petite` | Haute-Ville, port, centre (1 200 blocs, 15 min) |
| Moyenne | `/function granville:br/moyenne` | Granville, Hacqueville, Donville (3 000 blocs, 25 min) |
| Grande | `/function granville:br/grande` | les 4 communes (9 500 blocs, 45 min) |
| Arrêter | `/function granville:br/fin` | remet tout le monde en créatif |

Les joueurs sont dispersés dans la zone en mode aventure (on ne peut rien casser),
la bordure rétrécit au bout de 60 secondes, un mort devient spectateur, le dernier
en vie gagne.
