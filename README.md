# Granville Map Minecraft

Une map **Minecraft Java à taille réelle** (1 bloc = 1 m) de **Granville, Donville-les-Bains,
Yquelon et Saint-Pair-sur-Mer** (Manche), générée avec [Arnis](https://github.com/louis-e/arnis)
à partir d'OpenStreetMap et du relief, sur un serveur Paper privé, entre potes.

> État : **map battle royale finale** (zip de 312 Mo, 2026-12-08) : 4 communes + mer et plages,
> intérieurs, ~10 500 portes ouvertes, 14 292 coffres (armes, armes à feu Guns++), ~1 400 habitants
> mannequins, passants, 11 églises surélevées avec clocher et vitraux, ~4 000 lampadaires,
> garde-corps en bord de mer, fils électriques, étals de marché, voies ferrées à l'échelle.
> Recette complète : `generer.ps1 -Zone br`, `coffres.py`, `pnj.py`, puis `finir_br.sh`.

## Outils et versions

| Outil | Version | Où le trouver |
|---|---|---|
| Minecraft Java | **26.3** (tout le monde joue dans cette version) | launcher officiel ou TLauncher |
| Git for Windows | récent | git-scm.com |
| Java (pour le serveur) | Eclipse Temurin 25 | adoptium.net |
| QGIS | 3.44 LTR | qgis.org |
| Arnis | v3.5.0 | **uniquement** [GitHub releases](https://github.com/louis-e/arnis/releases) (des copies piégées circulent ailleurs) |
| Claude Code | — | `irm https://claude.ai/install.ps1 \| iex` |

Tout est gratuit, sauf Minecraft Java (une licence par joueur).

## Outils de construction choisis

| Outil | Sert à | Qui | Où le trouver |
|---|---|---|---|
| **WorldEdit** | remplir, copier, remplacer de grandes zones par commandes | le pote | plugin du serveur Aternos |
| **Axiom** | construire à la souris dans le jeu | le pote, plus tard | Modrinth (mod Fabric) ; en multijoueur, autorisation à demander sur le Discord d'Axiom |
| **WorldPainter** | peindre le terrain : relief, plages, côtes, baie | Alan | worldpainter.net |
| **Amulet Editor** | éditeur 3D du monde hors du jeu, pour déplacer ou corriger des morceaux | Alan | amulet-editor.com |

Ces quatre outils sont gratuits. Avant de les installer, vérifier qu'ils sont compatibles avec
Minecraft 26.3 ; sinon, attendre leur mise à jour. Les retouches se font sur une copie
sauvegardée du monde (zip dans `04_SAUVEGARDES` d'abord).


## Pour toi, le pote : c'est toi qui construis la map

👉 **Tout est dans [GUIDE_POTE.md](GUIDE_POTE.md)**, et la liste des quartiers dans
[SECTEURS.md](SECTEURS.md).

En résumé : Minecraft Java 26.3 avec un compte officiel, un compte gratuit sur aternos.org,
tu démarres le serveur depuis le site et tu construis. Aucune commande Windows, pas de Claude.

<details>
<summary>Seulement si Alan te le demande : récupérer les fichiers du projet</summary>

1. En haut de cette page, bouton vert **Code** → **Download ZIP**.
2. Clic droit sur le ZIP téléchargé → **Extraire tout…** → choisis `C:\` et renomme le
   dossier `GRANVILLE_MC`.
3. Double-clique sur **`INSTALLER.bat`** dans ce dossier, et clique **Oui** si Windows
   demande une autorisation. Il installe tout seul Java 25, QGIS et Arnis.
</details>

### Règles pour travailler à deux

- **Le monde vit uniquement sur le serveur** : on ne s'échange jamais de fichiers de monde.
  GitHub ne sert qu'aux scripts, aux configs et à la documentation.
- Le pote construit tous les secteurs ; Alan ne fait que la technique.
- Prévenir le pote avant toute régénération Arnis d'un quartier (elle efface les retouches).

## Organisation des dossiers

| Dossier | Contenu | Dans Git ? |
|---|---|---|
| `00_SOURCES` | données téléchargées (limites communales BD TOPO…) | non |
| `01_QGIS` | zone d'étude (`ZONE_ETUDE.geojson`) et `BBOX.txt` | oui |
| `02_ARNIS` | mondes générés par Arnis | non (trop lourds) |
| `03_SERVEUR` | serveur Paper : configs seulement | partiel |
| `04_SAUVEGARDES` | zips datés du monde | non |
| `scripts\` | scripts ré-exécutables (`qgis`, `arnis`, `serveur`) | oui |
| `datapacks` | datapack `granville_br` : butin des coffres et parties battle royale | oui |
| `outils` | `arnis.exe` | non (installé par `installer_pc.ps1`) |

## Régénérer la map

Disponible à partir de l'étape 3 :
```powershell
scripts\arnis\generer.ps1 -Zone test      # ~1 km² autour de la Haute-Ville
scripts\arnis\generer.ps1 -Zone complet   # les 4 communes
```

## Se connecter au serveur

Serveur hébergé sur Aternos (voir [HEBERGEMENT.md](HEBERGEMENT.md)). Adresse : à venir.

## Les 11 étapes

| # | Étape | État |
|---|---|---|
| 0 | Préparer le PC | ✅ |
| 1 | Créer le projet | ✅ |
| 2 | Définir la zone des 4 communes | ✅ |
| 3 | Générer le test Haute-Ville | ✅ |
| 4 | Générer les 4 communes | ✅ |
| 5 | Vérifier et corriger la map (le pote) | ⏳ |
| 6 | Installer le serveur (Aternos) | ⏳ |
| 7 | Protéger la map et créer les rôles | abandonné (serveur privé) |
| 8 | Ouvrir le serveur au public | abandonné (serveur privé) |
| 9 | Faire participer l'ami | |
| 10 | Faire vivre le serveur | |

## Crédits

Données cartographiques © contributeurs [OpenStreetMap](https://www.openstreetmap.org/copyright).
Génération : [Arnis](https://github.com/louis-e/arnis).
