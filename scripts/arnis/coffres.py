"""Pose des coffres à butin à l'intérieur des bâtiments d'un monde Arnis (ré-exécutable).

Usage : python scripts/arnis/coffres.py "<dossier du monde>" [--proba 0.5] [--graine 35]

Le script modifie les fichiers region/*.mca du monde donné : travaille toujours sur une
copie (le zip de sauvegarde d'abord). Un coffre est posé là où il y a :
  - un sol solide « construit » (pas d'herbe, de terre, de sable ni d'eau),
  - deux blocs d'air (le coffre + de quoi l'ouvrir),
  - un plafond solide 2 à 12 blocs au-dessus (donc à l'intérieur d'un bâtiment),
  - un mur juste à côté (le coffre est posé contre le mur, face à la pièce).
Les coffres et tonneaux déjà posés par Arnis (intérieurs) sont remplis avec la probabilité
--proba ; dans les chunks construits sans aucun contenant, un coffre est ajouté (même
probabilité, au plus un par chunk de 16 x 16 blocs).
Les coffres utilisent la table de butin granville:coffre (datapack granville_br),
remplie au moment où un joueur ouvre le coffre.
"""
import argparse
import io
import json
import random
import struct
import sys
import time
import zlib
from pathlib import Path

import nbtlib
import numpy as np
from nbtlib.tag import Compound, Int, List, Long, LongArray, String, Byte

sys.stdout.reconfigure(encoding="utf-8")
LOOT = "granville:coffre"

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
NON_SOLIDE = ("carpet", "door", "_bed", "sign", "flower", "grass", "fern", "torch", "rail",
              "pressure_plate", "button", "banner", "pane", "fence", "water", "lava",
              "leaves", "sapling", "vine", "snow", "chest", "lantern", "candle", "pot",
              "bush", "kelp", "seagrass", "lily", "tulip", "dandelion", "poppy", "orchid",
              "allium", "bluet", "daisy", "rose", "peony", "lilac", "sunflower", "ladder",
              "slab", "stairs", "trapdoor", "head", "skull", "scaffolding", "chain",
              "bars", "web", "dead_", "glow_lichen", "moss_carpet", "light", "air",
              "cobweb", "button", "lever", "tripwire", "redstone", "repeater", "comparator")
SOL_NATUREL = ("grass_block", "dirt", "sand", "gravel", "podzol", "farmland", "mud",
               "mycelium", "clay", "snow", "water", "ice", "bedrock", "stone",
               "deepslate", "andesite", "diorite", "granite", "tuff", "rooted_dirt",
               "moss_block", "dirt_path")
# Orientation du coffre : il regarde à l'opposé du mur
FACES = [((0, -1), "south"), ((0, 1), "north"), ((-1, 0), "east"), ((1, 0), "west")]


def solide(nom):
    return nom not in AIR and not any(t in nom for t in NON_SOLIDE)


def sol_construit(nom):
    return solide(nom) and not any(nom.endswith(t) for t in SOL_NATUREL)


def bits_pour(n):
    return max(4, (n - 1).bit_length())


def decoder(section):
    """Renvoie (palette, tableau 16x16x16 d'indices [y, z, x])."""
    bs = section["block_states"]
    palette = list(bs["palette"])
    if len(palette) == 1 or "data" not in bs:
        return palette, np.zeros((16, 16, 16), dtype=np.int32)
    bits = bits_pour(len(palette))
    par_long = 64 // bits
    longs = np.array([int(v) & 0xFFFFFFFFFFFFFFFF for v in bs["data"]], dtype=np.uint64)
    masque = np.uint64((1 << bits) - 1)
    idx = np.empty(4096, dtype=np.int32)
    for i in range(par_long):
        part = (longs >> np.uint64(i * bits)) & masque
        idx[i::par_long] = part[: len(idx[i::par_long])].astype(np.int32)
    return palette, idx.reshape(16, 16, 16)


def encoder(section, palette, tab):
    bs = section["block_states"]
    bs["palette"] = List[Compound](palette)
    if len(palette) == 1:
        if "data" in bs:
            del bs["data"]
        return
    bits = bits_pour(len(palette))
    par_long = 64 // bits
    flat = tab.reshape(-1).astype(np.uint64)
    n = (4096 + par_long - 1) // par_long
    longs = np.zeros(n, dtype=np.uint64)
    for i in range(par_long):
        part = flat[i::par_long]
        longs[: len(part)] |= part << np.uint64(i * bits)
    bs["data"] = LongArray([Long(int(v) - (1 << 64) if v >= (1 << 63) else int(v))
                            for v in longs])


CONTENANTS = {"minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest"}


def remplir_existants(chunk, rng, proba):
    """Donne la table de butin aux coffres/tonneaux déjà posés par Arnis (intérieurs)."""
    poses, trouves = [], 0
    for b in chunk.get("block_entities", []):
        if str(b["id"]) in CONTENANTS and "LootTable" not in b and "Items" not in b:
            trouves += 1
            if rng.random() <= proba:
                b["LootTable"] = String(LOOT)
                poses.append((int(b["x"]), int(b["y"]), int(b["z"])))
    return poses, trouves


def traiter_chunk(chunk, rng, proba):
    """Ajoute un coffre dans un chunk construit qui n'a aucun contenant."""
    sections = sorted(chunk["sections"], key=lambda s: int(s["Y"]))
    if not sections or rng.random() > proba:
        return 0
    ymin = int(sections[0]["Y"]) * 16
    decodes = [decoder(s) for s in sections]
    noms = []
    blocs = []
    for pal, tab in decodes:
        n = [str(p["Name"]) for p in pal]
        noms.append(n)
        blocs.append(tab)
    hauteur = 16 * len(sections)
    sol = np.zeros((hauteur, 16, 16), bool)
    air = np.zeros((hauteur, 16, 16), bool)
    plein = np.zeros((hauteur, 16, 16), bool)
    for k, (n, tab) in enumerate(zip(noms, blocs)):
        s_air = np.array([x in AIR for x in n])
        s_plein = np.array([solide(x) for x in n])
        s_sol = np.array([sol_construit(x) for x in n])
        air[k * 16:(k + 1) * 16] = s_air[tab]
        plein[k * 16:(k + 1) * 16] = s_plein[tab]
        sol[k * 16:(k + 1) * 16] = s_sol[tab]

    candidats = []
    for y in range(1, hauteur - 13):
        ok = sol[y - 1] & air[y] & air[y + 1]
        if not ok.any():
            continue
        plafond = np.zeros((16, 16), bool)
        for d in range(2, 13):
            plafond |= plein[y + d]
        ok &= plafond
        for z, x in zip(*np.nonzero(ok)):
            for (dx, dz), face in FACES:
                xx, zz = x + dx, z + dz
                if 0 <= xx < 16 and 0 <= zz < 16 and plein[y, zz, xx] and plein[y + 1, zz, xx]:
                    candidats.append((y, int(z), int(x), face))
                    break
    if not candidats:
        return 0
    y, z, x, face = rng.choice(candidats)
    k, ly = divmod(y, 16)
    pal = list(sections[k]["block_states"]["palette"])
    coffre = Compound({"Name": String("minecraft:chest"),
                       "Properties": Compound({"facing": String(face),
                                               "type": String("single"),
                                               "waterlogged": String("false")})})
    pal.append(coffre)
    tab = blocs[k].copy()
    tab[ly, z, x] = len(pal) - 1
    encoder(sections[k], pal, tab)
    cx, cz = int(chunk["xPos"]), int(chunk["zPos"])
    wx, wy, wz = cx * 16 + x, ymin + y, cz * 16 + z
    anciens = list(chunk.get("block_entities", []))
    chunk["block_entities"] = List[Compound](anciens + [Compound({
        "id": String("minecraft:chest"), "x": Int(wx), "y": Int(wy), "z": Int(wz),
        "keepPacked": Byte(0), "LootTable": String(LOOT)})])
    return (wx, wy, wz)


def lire_region(chemin):
    data = chemin.read_bytes()
    chunks = {}
    for i in range(1024):
        off = struct.unpack(">I", data[i * 4:i * 4 + 4])[0]
        if not off:
            continue
        o = (off >> 8) * 4096
        lg = struct.unpack(">I", data[o:o + 4])[0]
        if data[o + 4] != 2:
            raise ValueError(f"{chemin.name} : compression {data[o + 4]} non gérée")
        ts = struct.unpack(">I", data[4096 + i * 4:4096 + i * 4 + 4])[0]
        nbt = nbtlib.File.parse(io.BytesIO(zlib.decompress(data[o + 5:o + 4 + lg])))
        chunks[i] = (nbt, ts)
    return chunks


def ecrire_region(chemin, chunks):
    entete = bytearray(8192)
    corps = bytearray()
    secteur = 2
    for i in sorted(chunks):
        nbt, ts = chunks[i]
        buf = io.BytesIO()
        nbt.write(buf)
        comp = zlib.compress(buf.getvalue())
        bloc = struct.pack(">IB", len(comp) + 1, 2) + comp
        bloc += b"\0" * (-len(bloc) % 4096)
        n = len(bloc) // 4096
        struct.pack_into(">I", entete, i * 4, (secteur << 8) | n)
        struct.pack_into(">I", entete, 4096 + i * 4, ts)
        corps += bloc
        secteur += n
    tmp = chemin.with_suffix(".tmp")
    tmp.write_bytes(bytes(entete) + bytes(corps))
    tmp.replace(chemin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("monde")
    ap.add_argument("--proba", type=float, default=0.5,
                    help="chance qu'un coffre existant soit rempli / qu'un coffre soit ajouté")
    ap.add_argument("--graine", type=int, default=35)
    a = ap.parse_args()
    monde = Path(a.monde)
    rng = random.Random(a.graine)
    poses = []
    debut = time.time()
    fichiers = sorted((monde / "region").glob("r.*.mca"))
    for n, f in enumerate(fichiers, 1):
        chunks = lire_region(f)
        avant = len(poses)
        for i, (nbt, ts) in chunks.items():
            remplis, trouves = remplir_existants(nbt, rng, a.proba)
            poses += remplis
            if trouves:
                continue
            p = traiter_chunk(nbt, rng, a.proba)
            if p:
                poses.append(p)
        if len(poses) > avant:
            ecrire_region(f, chunks)
        print(f"[{n}/{len(fichiers)}] {f.name} : +{len(poses) - avant} coffres", flush=True)
    (monde / "coffres_granville.json").write_text(json.dumps(poses), encoding="utf-8")
    print(f"{len(poses)} coffres posés en {time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
