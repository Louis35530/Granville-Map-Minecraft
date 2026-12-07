# GRANVILLE MC — règles du projet

Map Minecraft Java à l'échelle 1:1 (1 bloc = 1 m) de **Granville, Donville-les-Bains,
Yquelon et Saint-Pair-sur-Mer** (Manche, 50), générée avec Arnis
(github.com/louis-e/arnis) à partir d'OpenStreetMap et du relief, puis ouverte au public
sur un serveur Paper (Java + Bedrock via Geyser).

Utilisateurs débutants : **tout expliquer en français, simplement.**

## Versions figées

| Élément | Version |
|---|---|
| Minecraft Java (tout le monde) | **26.3** |
| Serveur | Paper 26.3 |
| Java (serveur) | Eclipse Temurin 25 |
| Arnis | v3.5.0 (`outils\arnis.exe`, non versionné) |
| QGIS | 3.44 LTR |

## Règles

1. **Échelle 1:1** : 1 bloc = 1 mètre, toujours.
2. **Une seule version de Minecraft** pour tout le projet (voir tableau). On ne la change
   qu'ensemble, et on met à jour ce fichier et le README.
3. **Le monde vit uniquement sur le serveur.** On ne s'échange jamais de fichiers de monde ;
   GitHub ne contient que scripts, configs et documentation.
4. **Zip de sauvegarde daté dans `04_SAUVEGARDES`** avant toute opération qui modifie le monde.
5. **Ne jamais supprimer** un fichier ou un dossier sans demander d'abord.
6. **Toujours un script ré-exécutable** (dans `scripts\`) plutôt que des manipulations à la main.
7. **Une étape à la fois**, avec sa vérification ; ne jamais faire plus que l'étape demandée.
8. Expliquer en français.

## Les 11 étapes

0. Préparer le PC
1. Créer le projet
2. Définir la zone des 4 communes (`01_QGIS\ZONE_ETUDE.geojson`, `BBOX.txt`)
3. Générer le test Haute-Ville
4. Générer les 4 communes (génération complète)
5. Vérifier et corriger la map
6. Installer le serveur
7. Protéger la map et créer les rôles
8. Ouvrir le serveur au public
9. Faire participer l'ami
10. Faire vivre le serveur

Étape en cours : 4 (génération complète lancée)

## Outils de construction choisis

- **Axiom** (mod Fabric + plugin Paper) : construction à la souris en jeu, surtout pour l'ami.
- **WorldEdit** (plugin Paper) : grosses opérations par commandes.
- **WorldPainter** : peinture du terrain (relief, côtes, baie).
- **Amulet Editor** : édition 3D du monde hors du jeu.

Vérifier la compatibilité avec Minecraft 26.3 avant toute installation. Zip de sauvegarde
avant d'ouvrir le monde dans WorldPainter ou Amulet.

## Arborescence

| Dossier | Contenu | Dans Git ? |
|---|---|---|
| `00_SOURCES` | données téléchargées (BD TOPO, etc.) | non |
| `01_QGIS` | zone d'étude, BBOX.txt | oui |
| `02_ARNIS` | mondes générés | non |
| `03_SERVEUR` | serveur Paper (configs seulement dans Git) | partiel |
| `04_SAUVEGARDES` | zips datés | non |
| `scripts\qgis`, `scripts\arnis`, `scripts\serveur` | scripts ré-exécutables | oui |
| `datapacks` | datapacks du monde | oui |
| `outils` | arnis.exe et autres binaires | non |

## Dépôt GitHub

https://github.com/Louis35530/Granville-Map-Minecraft — branche `main`.
L'ami ne fait rien de technique (pas de Claude, pas de git) : il joue et construit
sur le serveur. Toute la technique est faite par Alan. Garder la section « Pour toi,
le pote » du README ultra simple (zéro commande).
