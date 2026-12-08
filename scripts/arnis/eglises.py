"""Améliore les églises et chapelles d'un monde Arnis (ré-exécutable sur un monde neuf).

Usage : python scripts/arnis/eglises.py "<dossier du monde>" "<osm.json>" "<ZONE.geojson>"

osm.json : données OpenStreetMap de la zone (arnis.exe --save-json-file).
Pour chaque église ou chapelle (building=church/chapel/cathedral ou place_of_worship)
située dans la zone :
  - vitraux colorés à la place des vitres,
  - toit surélevé (intérieur d'environ un quart de la longueur, 10 à 18 blocs) avec
    de grands murs à vitraux ; l'intérieur d'Arnis (bancs, allée) est gardé,
  - autel avec bougies côté est,
  - clocher en pierre côté ouest, avec cloche et flèche.
Modifie les fichiers region : travailler sur une copie du monde.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Chemin
from nbtlib.tag import Compound, Int, List, String
from shapely.geometry import Point, shape

sys.path.insert(0, str(Path(__file__).parent))
import coffres  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
VITRAUX = ["blue", "red", "yellow", "purple", "light_blue", "orange"]


class Monde:
    """Accès bloc par bloc aux régions, avec écriture groupée à la fin."""

    def __init__(self, dossier):
        self.d = Path(dossier) / "region"
        self.regions = {}
        self.sections = {}  # (cx, cz, sy) -> [section_nbt, palette_list, tab, modifiée]
        self.chunks_modifies = set()

    def chunk(self, cx, cz):
        r = (cx >> 5, cz >> 5)
        if r not in self.regions:
            f = self.d / f"r.{r[0]}.{r[1]}.mca"
            self.regions[r] = coffres.lire_region(f) if f.exists() else {}
        e = self.regions[r].get((cx & 31) + (cz & 31) * 32)
        return e[0] if e else None

    def section(self, x, y, z):
        cx, cz, sy = x >> 4, z >> 4, y >> 4
        cle = (cx, cz, sy)
        if cle not in self.sections:
            ch = self.chunk(cx, cz)
            if ch is None:
                return None
            sec = next((s for s in ch["sections"] if int(s["Y"]) == sy), None)
            if sec is None:
                return None
            pal, tab = coffres.decoder(sec)
            self.sections[cle] = [sec, list(sec["block_states"]["palette"]), tab.copy(), False]
        return self.sections[cle]

    def nom(self, x, y, z):
        s = self.section(x, y, z)
        if s is None:
            return None
        return str(s[1][s[2][y & 15, z & 15, x & 15]]["Name"])

    def etat(self, x, y, z):
        s = self.section(x, y, z)
        if s is None:
            return None
        return s[1][s[2][y & 15, z & 15, x & 15]]

    def poser_etat(self, x, y, z, etat):
        props = {str(k): str(v) for k, v in etat["Properties"].items()} if "Properties" in etat else None
        self.poser(x, y, z, str(etat["Name"]), props)

    def poser(self, x, y, z, nom, props=None):
        s = self.section(x, y, z)
        if s is None:
            return
        bloc = Compound({"Name": String(nom)})
        if props:
            bloc["Properties"] = Compound({k: String(v) for k, v in props.items()})
        for i, p in enumerate(s[1]):
            if p == bloc:
                break
        else:
            s[1].append(bloc)
            i = len(s[1]) - 1
        s[2][y & 15, z & 15, x & 15] = i
        s[3] = True
        self.chunks_modifies.add((x >> 4, z >> 4))
        # Un bloc remplacé perd son éventuelle entité (coffre, etc.)
        ch = self.chunk(x >> 4, z >> 4)
        be = [b for b in ch.get("block_entities", [])
              if not (int(b["x"]) == x and int(b["y"]) == y and int(b["z"]) == z)]
        ch["block_entities"] = List[Compound](be)

    def entite_bloc(self, x, y, z, ident):
        ch = self.chunk(x >> 4, z >> 4)
        be = list(ch.get("block_entities", []))
        be.append(Compound({"id": String(ident), "x": Int(x), "y": Int(y), "z": Int(z),
                            "keepPacked": coffres.Byte(0)}))
        ch["block_entities"] = List[Compound](be)

    def sommet(self, x, z, ymax=200, ymin=-64):
        for y in range(ymax, ymin, -1):
            n = self.nom(x, y, z)
            if n and coffres.solide(n) and "leaves" not in n:
                return y
        return None

    def enregistrer(self):
        for (cx, cz, sy), (sec, pal, tab, modif) in self.sections.items():
            if modif:
                coffres.encoder(sec, pal, tab)
        for cx, cz in self.chunks_modifies:
            ch = self.chunk(cx, cz)
            if "Heightmaps" in ch:  # le jeu les recalcule (clocher plus haut)
                del ch["Heightmaps"]
        for (rx, rz), chunks in self.regions.items():
            if any((cx >> 5, cz >> 5) == (rx, rz) for cx, cz in self.chunks_modifies):
                coffres.ecrire_region(self.d / f"r.{rx}.{rz}.mca", chunks)


def eglises(osm, zone):
    els = osm["elements"]
    noeuds = {e["id"]: (e["lat"], e["lon"]) for e in els if e["type"] == "node"}
    for e in els:
        t = e.get("tags", {})
        if e["type"] != "way" or "building" not in t:
            continue
        if not (t["building"] in ("church", "chapel", "cathedral") or t.get("amenity") == "place_of_worship"):
            continue
        pts = [noeuds[n] for n in e.get("nodes", []) if n in noeuds]
        if len(pts) < 4:
            continue
        lat = sum(p[0] for p in pts) / len(pts)
        lon = sum(p[1] for p in pts) / len(pts)
        if zone.contains(Point(lon, lat)):
            yield t.get("name", "Église"), pts


def ameliorer(monde, nom, pts, meta, rng):
    def mc(lat, lon):
        x = (lon - meta["minGeoLon"]) / (meta["maxGeoLon"] - meta["minGeoLon"]) * meta["maxMcX"]
        z = (meta["maxGeoLat"] - lat) / (meta["maxGeoLat"] - meta["minGeoLat"]) * meta["maxMcZ"]
        return x, z

    poly = np.array([mc(la, lo) for la, lo in pts])
    x0, z0 = np.floor(poly.min(0)).astype(int)
    x1, z1 = np.ceil(poly.max(0)).astype(int)
    xs, zs = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    centres = np.c_[xs.ravel() + 0.5, zs.ravel() + 0.5]
    chemin = Chemin(poly)
    dedans = chemin.contains_points(centres).reshape(xs.shape)
    # intérieur = dedans, à au moins 2 blocs du contour (les murs restent)
    from scipy import ndimage
    interieur = ndimage.binary_erosion(dedans, iterations=2)
    if interieur.sum() < 6:
        return False

    # Plancher (première case non solide au-dessus du sol plein) et bas du toit
    planchers, bas_toit, sommets = [], [], []
    for z, x in list(zip(*np.nonzero(interieur)))[::3]:
        bx, bz = int(x0 + x), int(z0 + z)
        for y in range(-63, 200):
            n = monde.nom(bx, y, bz)
            if n is None or not coffres.solide(n):
                planchers.append(y)
                break
        h = monde.sommet(bx, bz)
        if h is None:
            continue
        sommets.append(h)
        y = h
        while monde.nom(bx, y - 1, bz) and coffres.solide(monde.nom(bx, y - 1, bz)):
            y -= 1
        bas_toit.append(y)
    if not planchers or not bas_toit:
        return False
    mode = lambda v: int(np.unique(v, return_counts=True)[0][np.unique(v, return_counts=True)[1].argmax()])
    sol, r = mode(planchers), mode(bas_toit)
    toit = int(max(sommets))
    zi, xi = np.nonzero(interieur)
    long_x = (xi.max() - xi.min()) >= (zi.max() - zi.min())
    longueur = max(xi.max() - xi.min(), zi.max() - zi.min())
    # Surélévation : intérieur d'environ un quart de la longueur (10 à 18 blocs)
    H = int(np.clip(longueur * 0.25, 10, 18)) - (r - sol)
    if H < 3:
        H = 0

    # Matériau des murs (le plus fréquent sur le contour, hors vitres)
    from collections import Counter
    anneau = ndimage.binary_dilation(dedans, iterations=1) & ~ndimage.binary_erosion(dedans, iterations=1)
    mats = Counter()
    for z, x in zip(*np.nonzero(anneau)):
        for y in range(sol, r):
            n = monde.nom(int(x0 + x), y, int(z0 + z))
            if n and coffres.solide(n) and "glass" not in n:
                mats[n] += 1
    mur = mats.most_common(1)[0][0] if mats else "minecraft:stone_bricks"

    # 1. Surélever : tout ce qui est au-dessus de r-1 monte de H, l'espace libéré devient
    #    des murs hauts à grands vitraux (contour) et de l'air (intérieur)
    emprise = ndimage.binary_dilation(dedans, iterations=1)
    if H:
        for z, x in zip(*np.nonzero(emprise)):
            bx, bz = int(x0 + x), int(z0 + z)
            haut = monde.sommet(bx, bz, ymax=toit + 2)
            if haut is None or haut < r - 1:
                continue
            for y in range(haut, r - 2, -1):
                e = monde.etat(bx, y, bz)
                if e is not None:
                    monde.poser_etat(bx, y + H, bz, e)
            contour = anneau[z, x]
            for y in range(r - 1, r - 1 + H):
                if contour:
                    k = y - (r - 1)
                    fenetre = 1 <= k <= H - 2 and (bx + bz) % 4 != 0
                    if fenetre:
                        couleur = VITRAUX[(k // 3 + bx + bz) % len(VITRAUX)]
                        monde.poser(bx, y, bz, f"minecraft:{couleur}_stained_glass")
                    else:
                        monde.poser(bx, y, bz, mur)
                else:
                    monde.poser(bx, y, bz, "minecraft:air")
        toit += H

    # 2. Vitraux à la place des vitres d'origine
    for z, x in zip(*np.nonzero(anneau)):
        bx, bz = int(x0 + x), int(z0 + z)
        for y in range(sol, r):
            n = monde.nom(bx, y, bz)
            if n and "glass" in n and "stained" not in n:
                couleur = VITRAUX[(y - sol + bx + bz) % len(VITRAUX)]
                monde.poser(bx, y, bz, f"minecraft:{couleur}_stained_glass" +
                            ("_pane" if "pane" in n else ""))

    # 3. Autel au bout est (ou sud), sur l'axe
    if long_x:
        axe = int(round(np.median(zi)))
        bout_autel, bout_entree = xi.max(), xi.min()
    else:
        axe = int(round(np.median(xi)))
        bout_autel, bout_entree = zi.max(), zi.min()
    interieur_set = set(zip(xi.tolist(), zi.tolist()))

    def cellule(a, b):  # a = le long de l'axe, b = en travers
        return (a, b) if long_x else (b, a)

    for d in (-1, 0, 1):
        c = cellule(bout_autel - 1, axe + d)
        if c in interieur_set:
            bx, bz = int(x0 + c[0]), int(z0 + c[1])
            monde.poser(bx, sol, bz, "minecraft:quartz_block")
            monde.poser(bx, sol + 1, bz, "minecraft:air")
            if d != 0:
                monde.poser(bx, sol + 1, bz, "minecraft:white_candle",
                            {"candles": "3", "lit": "true", "waterlogged": "false"})
    c = cellule(bout_autel - 1, axe)
    monde.poser(int(x0 + c[0]), sol + 1, int(z0 + c[1]), "minecraft:gold_block")

    # 4. Clocher côté entrée, 5 x 5, plus haut que le toit, avec cloche et flèche
    if len(interieur_set) >= 40:
        c = cellule(bout_entree + 2, axe)
        tx, tz = int(x0 + c[0]), int(z0 + c[1])
        haut_tour = toit + 8
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                bord_tour = abs(dx) == 2 or abs(dz) == 2
                for y in range(sol, haut_tour + 1):
                    chambre = haut_tour - 4 <= y <= haut_tour - 1
                    if bord_tour:
                        ouverture = chambre and (dx == 0 or dz == 0)
                        monde.poser(tx + dx, y, tz + dz,
                                    "minecraft:air" if ouverture else "minecraft:stone_bricks")
                    elif y in (haut_tour - 5, haut_tour):
                        monde.poser(tx + dx, y, tz + dz, "minecraft:stone_bricks")
                    else:
                        monde.poser(tx + dx, y, tz + dz, "minecraft:air")
        monde.poser(tx, haut_tour - 4, tz, "minecraft:bell",
                    {"attachment": "floor", "facing": "north", "powered": "false"})
        monde.entite_bloc(tx, haut_tour - 4, tz, "minecraft:bell")
        y = haut_tour + 1
        for rr in (2, 1, 1, 0, 0):
            for dx in range(-rr, rr + 1):
                for dz in range(-rr, rr + 1):
                    monde.poser(tx + dx, y, tz + dz, "minecraft:deepslate_tiles")
            y += 1
        monde.poser(tx, y, tz, "minecraft:lightning_rod",
                    {"facing": "up", "powered": "false", "waterlogged": "false"})
        # Passage du clocher vers la nef
        pc = cellule(bout_entree + 4, axe)
        for dy in (0, 1):
            monde.poser(int(x0 + pc[0]), sol + dy, int(z0 + pc[1]), "minecraft:air")
    print(f"  {nom} : plancher {sol}, toit {toit} (+{H}), {len(interieur_set)} blocs au sol")
    return True


def main():
    monde_d, osm_f, zone_f = sys.argv[1:4]
    filtre = sys.argv[4] if len(sys.argv) > 4 else ""
    meta = json.loads(Path(monde_d, "metadata.json").read_text(encoding="utf-8"))
    osm = json.loads(Path(osm_f).read_text(encoding="utf-8"))
    zone = shape(json.loads(Path(zone_f).read_text(encoding="utf-8"))["features"][0]["geometry"])
    monde = Monde(monde_d)
    n = 0
    for nom, pts in eglises(osm, zone):
        if filtre and filtre not in nom:
            continue
        try:
            if ameliorer(monde, nom, pts, meta, None):
                n += 1
        except Exception as err:  # une église à problème ne bloque pas les autres
            print(f"  {nom} : ignorée ({type(err).__name__}: {err})")
    monde.enregistrer()
    print(f"{n} églises améliorées")


if __name__ == "__main__":
    main()
