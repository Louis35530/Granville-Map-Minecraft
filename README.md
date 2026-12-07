# Granville Map Minecraft

Une map **Minecraft Java à taille réelle** (1 bloc = 1 m) de **Granville, Donville-les-Bains,
Yquelon et Saint-Pair-sur-Mer** (Manche), générée avec [Arnis](https://github.com/louis-e/arnis)
à partir d'OpenStreetMap et du relief, puis ouverte à tous sur un serveur Paper
(Java et Bedrock).

> État : **étape 1 terminée** (projet créé). Prochaine étape : 2 — définir la zone des 4 communes.

## Outils et versions

| Outil | Version | Où le trouver |
|---|---|---|
| Minecraft Java | **26.3** (tout le monde joue dans cette version) | launcher officiel |
| Git for Windows | récent | git-scm.com |
| Java (pour le serveur) | Eclipse Temurin 25 | adoptium.net |
| QGIS | 3.44 LTR | qgis.org |
| Arnis | v3.5.0 | **uniquement** [GitHub releases](https://github.com/louis-e/arnis/releases) (des copies piégées circulent ailleurs) |
| Claude Code | — | `irm https://claude.ai/install.ps1 \| iex` |

Tout est gratuit, sauf Minecraft Java (une licence par joueur).

## Outils de construction choisis

| Outil | Sert à | Qui | Où le trouver |
|---|---|---|---|
| **Axiom** | construire à la souris dans le jeu (pinceaux, formes, copier-coller) | surtout le pote | Modrinth (mod Fabric) |
| **WorldEdit** | remplir, copier, remplacer de grandes zones par commandes | Alan | enginehub.org (plugin du serveur) |
| **WorldPainter** | peindre le terrain : relief, plages, côtes, baie | Alan | worldpainter.net |
| **Amulet Editor** | éditeur 3D du monde hors du jeu, pour déplacer ou corriger des morceaux | Alan | amulet-editor.com |

Ces quatre outils sont gratuits. Avant de les installer, vérifier qu'ils sont compatibles avec
Minecraft 26.3 ; sinon, attendre leur mise à jour. Les retouches se font sur une copie
sauvegardée du monde (zip dans `04_SAUVEGARDES` d'abord).

Sur le serveur, Axiom a aussi besoin de son plugin Paper pour qu'on puisse l'utiliser à
plusieurs (installé à l'étape 6/7).

## Pour toi, le pote : ce que tu as à faire

Tu n'as besoin d'aucun logiciel spécial, ni de Claude, ni de taper des commandes.
**Alan s'occupe de toute la technique** (génération de la map, serveur).

**Maintenant : une seule chose.**

1. Ouvre ton launcher Minecraft.
2. Installe et lance une fois **Minecraft Java 26.3** (c'est la version de tout le projet).

C'est tout pour le moment.

**Plus tard (quand le serveur sera ouvert, étape 8) :**

1. Lance Minecraft Java 26.3 → **Multijoueur** → **Ajouter un serveur**.
2. Colle l'adresse qu'Alan te donnera (elle sera aussi écrite ici, rubrique
   « Se connecter au serveur »).
3. Rejoins : tu construis directement sur le serveur.

**Pour construire à la souris avec Axiom (quand Alan te le dira) :**

1. Installe l'**application Modrinth** (modrinth.com/app), le seul logiciel à installer.
2. Dans l'app : **Créer une instance** → Minecraft **26.3** → chargeur **Fabric**.
3. Dans cette instance, cherche **Axiom** et clique **Installer**.
4. Lance l'instance, rejoins le serveur, et ouvre les outils d'Axiom (la touche est indiquée dans Options → Commandes, rubrique Axiom).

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
- Une branche par tâche, puis une Pull Request. Pas de push direct sur `main`.
- Prévenir l'autre avant toute régénération Arnis.

## Organisation des dossiers

| Dossier | Contenu | Dans Git ? |
|---|---|---|
| `00_SOURCES` | données téléchargées (limites communales BD TOPO…) | non |
| `01_QGIS` | zone d'étude (`ZONE_ETUDE.geojson`) et `BBOX.txt` | oui |
| `02_ARNIS` | mondes générés par Arnis | non (trop lourds) |
| `03_SERVEUR` | serveur Paper : configs seulement | partiel |
| `04_SAUVEGARDES` | zips datés du monde | non |
| `scripts\` | scripts ré-exécutables (`qgis`, `arnis`, `serveur`) | oui |
| `datapacks` | datapacks du monde | oui |
| `outils` | `arnis.exe` | non (installé par `installer_pc.ps1`) |

## Régénérer la map

Disponible à partir de l'étape 3 :
```powershell
scripts\arnis\generer.ps1 -Zone test      # ~1 km² autour de la Haute-Ville
scripts\arnis\generer.ps1 -Zone complet   # les 4 communes
```

## Se connecter au serveur

Disponible à partir de l'étape 8 (adresses Java et Bedrock playit.gg).

## Les 11 étapes

| # | Étape | État |
|---|---|---|
| 0 | Préparer le PC | ✅ |
| 1 | Créer le projet | ✅ |
| 2 | Définir la zone des 4 communes | ⏳ |
| 3 | Générer le test Haute-Ville | |
| 4 | Générer les 4 communes | |
| 5 | Vérifier et corriger la map | |
| 6 | Installer le serveur | |
| 7 | Protéger la map et créer les rôles | |
| 8 | Ouvrir le serveur au public | |
| 9 | Faire participer l'ami | |
| 10 | Faire vivre le serveur | |

## Crédits

Données cartographiques © contributeurs [OpenStreetMap](https://www.openstreetmap.org/copyright).
Génération : [Arnis](https://github.com/louis-e/arnis).
