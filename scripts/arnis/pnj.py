"""Ajoute des PNJ (villageois) à l'intérieur des maisons d'un monde (ré-exécutable).

Usage : python scripts/arnis/pnj.py "<dossier du monde>" [--proba 0.15] [--graine 50]

À lancer APRÈS coffres.py : il lit coffres_granville.json et pose un villageois à côté
d'une partie des coffres (donc à l'intérieur d'un bâtiment), au plus un par chunk, sur une
case libre (sol solide, deux blocs d'air). Les villageois sont persistants (ils ne
disparaissent pas) et ont des métiers variés. Écrit dans entities/r.*.mca : travailler
sur une copie du monde.
"""
import argparse
import io
import json
import random
import struct
import sys
import uuid
import zlib
from collections import defaultdict
from pathlib import Path

import nbtlib
from nbtlib.tag import Byte, Compound, Double, Float, Int, IntArray, List, String

sys.path.insert(0, str(Path(__file__).parent))
import coffres  # noqa: E402  (lecture des régions et des blocs)

sys.stdout.reconfigure(encoding="utf-8")
METIERS = (["none"] * 6 + ["fisherman"] * 4 + ["farmer"] * 2 +
           ["librarian", "cleric", "butcher", "cartographer", "armorer", "weaponsmith",
            "toolsmith", "shepherd", "leatherworker", "mason", "fletcher"])
VERSION_DONNEES = 3955  # format écrit par Arnis ; le jeu met à jour tout seul


def villageois(x, y, z, rng):
    u = uuid.UUID(int=rng.getrandbits(128))
    v = u.int
    ints = [((v >> s) & 0xFFFFFFFF) for s in (96, 64, 32, 0)]
    ints = [i - (1 << 32) if i >= (1 << 31) else i for i in ints]
    return Compound({
        "id": String("minecraft:villager"),
        "UUID": IntArray(ints),
        "Pos": List[Double]([Double(x + 0.5), Double(y), Double(z + 0.5)]),
        "Motion": List[Double]([Double(0), Double(0), Double(0)]),
        "Rotation": List[Float]([Float(rng.uniform(0, 360)), Float(0)]),
        "PersistenceRequired": Byte(1),
        "VillagerData": Compound({"level": Int(1), "type": String("minecraft:plains"),
                                  "profession": String("minecraft:" + rng.choice(METIERS))}),
    })


def case_libre(chunk, cx, cz, x, y, z):
    """Cherche autour du coffre une case avec sol solide et 2 blocs d'air."""
    sections = {int(s["Y"]): coffres.decoder(s) for s in chunk["sections"]}

    def nom(bx, by, bz):
        if not (0 <= bx - cx * 16 < 16 and 0 <= bz - cz * 16 < 16):
            return None
        sy, ly = divmod(by, 16)
        if sy not in sections:
            return None
        pal, tab = sections[sy]
        return str(pal[tab[ly, bz - cz * 16, bx - cx * 16]]["Name"])

    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        bx, bz = x + dx, z + dz
        a, b, s = nom(bx, y, bz), nom(bx, y + 1, bz), nom(bx, y - 1, bz)
        if a in coffres.AIR and b in coffres.AIR and s and coffres.solide(s):
            return bx, y, bz
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("monde")
    ap.add_argument("--proba", type=float, default=0.15)
    ap.add_argument("--graine", type=int, default=50)
    a = ap.parse_args()
    monde = Path(a.monde)
    rng = random.Random(a.graine)
    poses = json.loads((monde / "coffres_granville.json").read_text(encoding="utf-8"))

    # Un candidat par chunk au plus
    par_chunk = {}
    for x, y, z in poses:
        par_chunk.setdefault((x >> 4, z >> 4), (x, y, z))
    choisis = [(c, p) for c, p in sorted(par_chunk.items()) if rng.random() < a.proba]

    par_region = defaultdict(list)
    for (cx, cz), p in choisis:
        par_region[(cx >> 5, cz >> 5)].append(((cx, cz), p))

    (monde / "entities").mkdir(exist_ok=True)
    total = 0
    for (rx, rz), liste in sorted(par_region.items()):
        blocs = coffres.lire_region(monde / "region" / f"r.{rx}.{rz}.mca")
        f_ent = monde / "entities" / f"r.{rx}.{rz}.mca"
        ents = coffres.lire_region(f_ent) if f_ent.exists() else {}
        for (cx, cz), (x, y, z) in liste:
            i = (cx & 31) + (cz & 31) * 32
            if i not in blocs:
                continue
            case = case_libre(blocs[i][0], cx, cz, x, y, z)
            if not case:
                continue
            if i not in ents:
                ents[i] = (nbtlib.File({"DataVersion": Int(VERSION_DONNEES),
                                        "Position": IntArray([cx, cz]),
                                        "Entities": List[Compound]()}), blocs[i][1])
            nbt = ents[i][0]
            nbt["Entities"] = List[Compound](list(nbt["Entities"]) + [villageois(*case, rng)])
            total += 1
        if ents:
            coffres.ecrire_region(f_ent, ents)
    print(f"{total} villageois posés dans {len(par_region)} régions")


if __name__ == "__main__":
    main()
