# Mettre la map sur Aternos (Alan, une seule fois, ~15 min)

Aternos est un hébergeur Minecraft gratuit : le serveur tourne sur Internet, et le pote le
démarre lui-même depuis le site, même quand ton PC est éteint.

Limites d'Aternos : envoi d'un monde de 1 Go maximum, 4 Go de stockage par serveur.
Notre zip fait 148 Mo, ça passe.

Le fichier à envoyer : `C:\GRANVILLE_MC\04_SAUVEGARDES\GRANVILLE_4C_2026-12-07.zip`

## Étapes

1. **aternos.org** → S'inscrire → **Créer un serveur**, nomme-le `Granville`.
2. **Logiciel** → **Paper** → version **26.3**. (Si 26.3 n'est pas proposée, prends la plus
   proche et préviens Claude pour mettre à jour la version du projet.)
3. **Mondes** → **Télécharger** (upload) → choisis le zip ci-dessus → active ce monde.
4. **Options** :
   - Mode de jeu : **Créatif**
   - Optimiser (page Mondes) : **désactivé** (sinon Aternos efface les zones jamais visitées)
   - Liste blanche (whitelist) : **activée**
   - Protection du spawn : **0**
   - Monstres : désactivés, PvP : désactivé
   - Mode cracké : **activé** (pour que TLauncher puisse rejoindre)
5. **Plugins** → installe **WorldEdit** et **CoreProtect** (pour réparer les dégâts).
6. **Joueurs** :
   - **Liste blanche** : ton pseudo Minecraft et celui du pote
   - **Opérateurs** : vous deux (pour `/tp` et WorldEdit)
7. **Accès** → ajoute le **pseudo Aternos** du pote, et coche au minimum : démarrer /
   arrêter, console, joueurs, sauvegardes.
8. Démarre une fois pour vérifier, puis envoie au pote l'adresse (`….aternos.me`).

## Ensuite

C'est le pote qui démarre le serveur et construit (voir [GUIDE_POTE.md](GUIDE_POTE.md)).
Ta seule tâche : régénérer un quartier s'il le demande (avec Claude Code, étape 5).

Le serveur reste **privé, entre potes** : pas d'ouverture au public. Ne partage l'adresse
qu'avec les potes du projet (en mode cracké, quelqu'un qui connaît l'adresse et vos pseudos
pourrait entrer). Fais une sauvegarde Aternos de temps en temps.

## Axiom

Axiom en multijoueur demande une licence commerciale ou une demande d'autorisation sur le
Discord d'Axiom, et il faut vérifier que son plugin Paper existe en 26.3 et qu'Aternos le
propose. En attendant, le pote utilise WorldEdit (fiche dans GUIDE_POTE.md).
