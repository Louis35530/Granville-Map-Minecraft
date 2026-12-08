"""Rend chaque maison accessible à pied : ouvre une porte dans les pièces fermées.

Usage : python scripts/arnis/portes.py "<dossier du monde>" [--analyse]

Pour chaque fichier région, le script repère les cases où l'on peut marcher (sol solide +
2 blocs libres), les regroupe en espaces reliés entre eux, et cherche les espaces
« fermés » : entièrement sous un toit, sans aucun passage vers un autre espace. Pour
chacun, il perce une porte en bois (2 blocs de haut) dans un mur d'un bloc d'épaisseur
qui donne sur un autre espace (la rue ou une autre pièce). Relancer le script ouvre les
pièces qui seraient encore fermées. --analyse compte sans rien modifier.
Travailler sur une copie du monde (zip de sauvegarde d'abord).
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import coffres  # noqa: E402
from nbtlib.tag import Compound, String  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
PASSABLE_EN_PLUS = ("door", "carpet", "pressure_plate", "button", "torch", "flower",
                    "short_grass", "fern", "rail", "sign", "banner", "snow")
FACES = {(0, 1): "north", (0, -1): "south", (1, 0): "west", (-1, 0): "east"}


def passable(nom):
    return nom in coffres.AIR or any(t in nom for t in PASSABLE_EN_PLUS) or \
        not coffres.solide(nom)


def charger(chunks):
    """Assemble la région en tableaux [y, z, x] de 512 x 512."""
    ymins = [int(s["Y"]) for nbt, _ in chunks.values() for s in nbt["sections"]]
    smin, smax = min(ymins), max(ymins)
    h = (smax - smin + 1) * 16
    solide = np.zeros((h, 512, 512), bool)
    libre = np.ones((h, 512, 512), bool)
    for i, (nbt, _) in chunks.items():
        cx, cz = (i % 32) * 16, (i // 32) * 16
        for s in nbt["sections"]:
            pal, tab = coffres.decoder(s)
            noms = [str(p["Name"]) for p in pal]
            k = (int(s["Y"]) - smin) * 16
            solide[k:k + 16, cz:cz + 16, cx:cx + 16] = np.array([coffres.solide(n) for n in noms])[tab]
            libre[k:k + 16, cz:cz + 16, cx:cx + 16] = np.array([passable(n) for n in noms])[tab]
    return solide, libre, smin * 16


def analyser(solide, libre):
    h = solide.shape[0]
    marche = np.zeros_like(solide)
    marche[1:h - 1] = solide[:h - 2] & libre[1:h - 1] & libre[2:h]
    # Toit : un bloc solide entre 2 et 12 blocs au-dessus
    toit = np.zeros_like(solide)
    for d in range(2, 13):
        toit[:h - d] |= solide[d:]
    # Voisins à pied : 4 directions, en montant/descendant d'un bloc
    st = np.zeros((3, 3, 3), bool)
    st[:, 1, 0] = st[:, 1, 2] = st[:, 0, 1] = st[:, 2, 1] = True
    st[1, 1, 1] = True
    etiq, n = ndimage.label(marche, structure=st)
    if n == 0:
        return etiq, [], marche
    idx = np.arange(1, n + 1)
    taille = ndimage.sum_labels(marche, etiq, idx)
    sous_toit = ndimage.sum_labels(marche & toit, etiq, idx)
    # Touche le bord de la région : on ne sait pas, on considère ouvert
    bord = np.zeros(n + 1, bool)
    for tranche in (etiq[:, 0, :], etiq[:, -1, :], etiq[:, :, 0], etiq[:, :, -1]):
        bord[np.unique(tranche)] = True
    fermes = [int(i) for i, t, s in zip(idx, taille, sous_toit)
              if t >= 4 and s == t and not bord[i]]
    return etiq, fermes, marche


def percer(etiq, solide, fermes, marche):
    """Pour chaque espace fermé, trouve un mur fin donnant sur un autre espace."""
    portes = []
    zs = {}
    objets = ndimage.find_objects(etiq)
    for lab in fermes:
        sl = objets[lab - 1]
        ys, zz, xx = np.nonzero(etiq[sl] == lab)
        ys += sl[0].start
        zz += sl[1].start
        xx += sl[2].start
        trouve = None
        for epaisseur in (1, 2):  # d'abord les murs fins, sinon les murs de 2 blocs
            for y, z, x in zip(ys, zz, xx):
                for (dx, dz), face in FACES.items():
                    oz, ox = z + (epaisseur + 1) * dz, x + (epaisseur + 1) * dx
                    if not (0 <= oz < 512 and 0 <= ox < 512) or y + 1 >= solide.shape[0]:
                        continue
                    murs = [(z + k * dz, x + k * dx) for k in range(1, epaisseur + 1)]
                    if not all(solide[y, a, b] and solide[y + 1, a, b] and solide[y - 1, a, b]
                               for a, b in murs):
                        continue
                    autre = etiq[y, oz, ox]
                    if autre and autre != lab:
                        trouve = (y, murs, face)
                        break
                if trouve:
                    break
            if trouve:
                break
        if trouve and trouve[1][0] not in zs:
            zs[trouve[1][0]] = True
            portes.append(trouve)
    return portes


def poser_bloc(chunks, ymin, y, z, x, nom):
    nbt = chunks[(z // 16) * 32 + (x // 16)][0]
    wy = ymin + y
    sec = next(s for s in nbt["sections"] if int(s["Y"]) == wy >> 4)
    pal, tab = coffres.decoder(sec)
    pal = list(sec["block_states"]["palette"]) + [Compound({"Name": String(nom)})]
    tab = tab.copy()
    tab[wy & 15, z % 16, x % 16] = len(pal) - 1
    coffres.encoder(sec, pal, tab)


def poser_porte(chunks, ymin, y, z, x, face):
    i = (z // 16) * 32 + (x // 16)
    nbt = chunks[i][0]
    for dy, moitie in ((0, "lower"), (1, "upper")):
        wy = ymin + y + dy
        sec = next(s for s in nbt["sections"] if int(s["Y"]) == wy >> 4)
        pal, tab = coffres.decoder(sec)
        pal = list(sec["block_states"]["palette"])
        pal.append(Compound({"Name": String("minecraft:spruce_door"),
                             "Properties": Compound({"facing": String(face), "half": String(moitie),
                                                     "hinge": String("left"), "open": String("false"),
                                                     "powered": String("false")})}))
        tab = tab.copy()
        tab[wy & 15, z % 16, x % 16] = len(pal) - 1
        coffres.encoder(sec, pal, tab)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("monde")
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    debut = time.time()
    total_fermes = total_portes = 0
    fichiers = sorted(Path(a.monde, "region").glob("r.*.mca"))
    for n, f in enumerate(fichiers, 1):
        chunks = coffres.lire_region(f)
        if not chunks:
            continue
        solide, libre, ymin = charger(chunks)
        etiq, fermes, marche = analyser(solide, libre)
        total_fermes += len(fermes)
        if a.analyse or not fermes:
            print(f"[{n}/{len(fichiers)}] {f.name} : {len(fermes)} espaces fermés", flush=True)
            continue
        portes = percer(etiq, solide, fermes, marche)
        for y, murs, face in portes:
            poser_porte(chunks, ymin, y, *murs[0], face)
            for z, x in murs[1:]:  # mur épais : la suite du passage en air
                poser_bloc(chunks, ymin, y, z, x, "minecraft:air")
                poser_bloc(chunks, ymin, y + 1, z, x, "minecraft:air")
        if portes:
            coffres.ecrire_region(f, chunks)
        total_portes += len(portes)
        print(f"[{n}/{len(fichiers)}] {f.name} : {len(fermes)} fermés, {len(portes)} portes", flush=True)
    print(f"Total : {total_fermes} espaces fermés, {total_portes} portes percées "
          f"en {time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
