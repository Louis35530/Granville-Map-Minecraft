"""Détails de rue pour un monde Arnis (à lancer une fois, sur une copie du monde).

Usage : python scripts/arnis/details.py "<monde>" "<osm.json>" "<ZONE.geojson>"

Ajoute ce qu'OpenStreetMap ne cartographie presque pas :
  - lampadaires (poteau + lanterne) tous les ~28 blocs le long des rues en ville,
    en alternant les trottoirs ;
  - garde-corps (barreaux de fer) au bord des promenades et quais qui surplombent la mer
    ou un dénivelé ;
  - fils électriques entre les poteaux des lignes basse tension ;
  - étals de marché (toile rayée, poteaux, tonneaux) au Cours Jonville et à Saint-Nicolas ;
  - lanterne lumineuse en haut du phare du Cap Lihou ;
  - voies ferrées à l'échelle (ballast, traverses, deux rails) à la place du rail Minecraft.
"""
import json
import math
import sys
from collections import OrderedDict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Point, shape

sys.path.insert(0, str(Path(__file__).parent))
import coffres  # noqa: E402
from eglises import Monde  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
RUES = {"primary": 4, "secondary": 4, "tertiary": 3, "residential": 3, "unclassified": 3,
        "living_street": 2, "primary_link": 3, "secondary_link": 3, "tertiary_link": 3}
SOL_OK = ("concrete", "stone", "andesite", "brick", "gravel", "grass_block", "dirt",
          "terracotta", "planks", "slab", "path", "sand", "diorite", "granite", "tuff",
          "deepslate", "basalt", "mud_bricks", "packed_mud")
TOILES = [("white", "red"), ("white", "blue"), ("white", "green"), ("yellow", "orange"),
          ("white", "purple"), ("white", "cyan")]


class MondeLimite(Monde):
    """Comme Monde, mais garde au plus N régions en mémoire (écrit les autres)."""

    def __init__(self, dossier, n=6):
        super().__init__(dossier)
        self.n = n
        self.ordre = OrderedDict()

    def chunk(self, cx, cz):
        r = (cx >> 5, cz >> 5)
        if r not in self.regions and len(self.regions) >= self.n:
            self.vider(next(iter(self.ordre)))
        self.ordre[r] = True
        self.ordre.move_to_end(r)
        return super().chunk(cx, cz)

    def sommet(self, x, z, ymax=110, ymin=-64):
        return super().sommet(x, z, ymax=ymax, ymin=ymin)

    def vider(self, r):
        rx, rz = r
        for cle in [k for k in self.sections if (k[0] >> 5, k[1] >> 5) == r]:
            sec, pal, tab, modif = self.sections.pop(cle)
            if modif:
                coffres.encoder(sec, pal, tab)
        mod = [(cx, cz) for cx, cz in self.chunks_modifies if (cx >> 5, cz >> 5) == r]
        for cx, cz in mod:
            ch = self.regions[r].get((cx & 31) + (cz & 31) * 32)[0]
            if "Heightmaps" in ch:
                del ch["Heightmaps"]
            self.chunks_modifies.discard((cx, cz))
        if mod:
            coffres.ecrire_region(self.d / f"r.{rx}.{rz}.mca", self.regions[r])
        del self.regions[r]
        del self.ordre[r]

    def enregistrer(self):
        for r in list(self.regions):
            self.vider(r)


def sol_ok(nom):
    return nom and coffres.solide(nom) and any(t in nom for t in SOL_OK)


def libre(m, x, y, z, h):
    return all((m.nom(x, y + k, z) or "x") in coffres.AIR for k in range(h))


def lampadaire(m, x, z, h_rue):
    h = m.sommet(x, z, ymax=h_rue + 6, ymin=h_rue - 4)
    if h is None or abs(h - h_rue) > 1 or not sol_ok(m.nom(x, h, z)) or not libre(m, x, h + 1, z, 6):
        return False
    for k in range(1, 4):
        m.poser(x, h + k, z, "minecraft:polished_blackstone_wall",
                {"east": "none", "west": "none", "north": "none", "south": "none",
                 "up": "true", "waterlogged": "false"})
    m.poser(x, h + 4, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    return True


def main():
    monde_d, osm_f, zone_f = sys.argv[1:4]
    meta = json.loads(Path(monde_d, "metadata.json").read_text(encoding="utf-8"))
    osm = json.loads(Path(osm_f).read_text(encoding="utf-8"))
    zone = shape(json.loads(Path(zone_f).read_text(encoding="utf-8"))["features"][0]["geometry"])
    noeuds = {e["id"]: e for e in osm["elements"] if e["type"] == "node"}

    def mc(lat, lon):
        return ((lon - meta["minGeoLon"]) / (meta["maxGeoLon"] - meta["minGeoLon"]) * meta["maxMcX"],
                (meta["maxGeoLat"] - lat) / (meta["maxGeoLat"] - meta["minGeoLat"]) * meta["maxMcZ"])

    def ligne(w):
        return [mc(noeuds[n]["lat"], noeuds[n]["lon"]) for n in w.get("nodes", []) if n in noeuds]

    voies = [w for w in osm["elements"] if w["type"] == "way"]
    # Ville = au moins 5 bâtiments à moins de 45 blocs
    centres = []
    for w in voies:
        if "building" in w.get("tags", {}):
            p = ligne(w)
            if p:
                centres.append(np.mean(p, axis=0))
    arbre = cKDTree(np.array(centres))
    # Côte (pour ne poser des garde-corps que près de la mer)
    cote_pts = [p for w in voies if w.get("tags", {}).get("natural") == "coastline" for p in ligne(w)]
    arbre_cote = cKDTree(np.array(cote_pts)) if cote_pts else None

    taches = []  # (région, type, données) triées par région pour limiter la mémoire
    for w in voies:
        t = w.get("tags", {})
        pts = ligne(w)
        if len(pts) < 2:
            continue
        if t.get("highway") in RUES:
            taches.append(("rue", RUES[t["highway"]], pts))
        elif (t.get("highway") in ("footway", "pedestrian", "path") or t.get("footway")) and                 arbre_cote is not None and min(arbre_cote.query(pts)[0]) < 40:
            taches.append(("promenade", 0, pts))
        elif t.get("railway") in ("rail", "light_rail") and t.get("service") not in ("yard",):
            taches.append(("rail", 0, pts))
        elif t.get("power") == "minor_line" or t.get("power") == "line":
            poteaux = [noeuds[n] for n in w["nodes"] if n in noeuds and noeuds[n].get("tags", {}).get("power") in ("pole", "tower")]
            if len(poteaux) >= 2:
                taches.append(("fils", 0, [mc(n["lat"], n["lon"]) for n in poteaux]))
    for n in noeuds.values():
        t = n.get("tags", {})
        if t.get("amenity") == "marketplace" and zone.contains(Point(n["lon"], n["lat"])):
            taches.append(("marche", t.get("name", ""), [mc(n["lat"], n["lon"])]))
    for w in voies:
        if w.get("tags", {}).get("man_made") == "lighthouse":
            taches.append(("phare", w["tags"].get("name", ""), ligne(w)))
    taches.sort(key=lambda t: (int(t[2][0][0]) >> 9, int(t[2][0][1]) >> 9))

    m = MondeLimite(monde_d)
    stats = {"rails": 0, "lampadaires": 0, "garde-corps": 0, "fils": 0, "étals": 0, "phare": 0}
    for genre, param, pts in taches:
        if genre == "rue":
            dist = 0.0
            cote = 1
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                seg = math.hypot(bx - ax, bz - az)
                if seg < 1:
                    continue
                ux, uz = (bx - ax) / seg, (bz - az) / seg
                s = (28 - dist % 28) % 28
                while s < seg:
                    cx, cz = ax + ux * s, az + uz * s
                    if len(arbre.query_ball_point((cx, cz), 45)) >= 5 and \
                            zone.contains(Point(meta["minGeoLon"] + cx / meta["maxMcX"] * (meta["maxGeoLon"] - meta["minGeoLon"]),
                                                meta["maxGeoLat"] - cz / meta["maxMcZ"] * (meta["maxGeoLat"] - meta["minGeoLat"]))):
                        h_rue = m.sommet(int(cx), int(cz))
                        if h_rue is not None:
                            for decal in (param + 1, param + 2):
                                lx = int(round(cx - uz * decal * cote))
                                lz = int(round(cz + ux * decal * cote))
                                if lampadaire(m, lx, lz, h_rue):
                                    stats["lampadaires"] += 1
                                    break
                        cote = -cote
                    s += 28
                dist += seg
        elif genre == "promenade":
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                seg = math.hypot(bx - ax, bz - az)
                if seg < 1:
                    continue
                ux, uz = (bx - ax) / seg, (bz - az) / seg
                for s in np.arange(0, seg, 1.0):
                    px, pz = int(ax + ux * s), int(az + uz * s)
                    h = m.sommet(px, pz)
                    if h is None or "water" in (m.nom(px, h, pz) or ""):
                        continue
                    for sens in (1, -1):
                        prec = (px, pz)
                        for k in range(1, 4):
                            qx, qz = int(round(px - uz * k * sens)), int(round(pz + ux * k * sens))
                            hq = m.sommet(qx, qz, ymax=h + 3)
                            if hq is None:
                                break
                            eau = "water" in (m.nom(qx, hq, qz) or "")
                            if hq <= h - 3 or eau:
                                gx, gz = prec
                                hg = m.sommet(gx, gz, ymax=h + 2)
                                if hg is not None and hg >= h - 1 and libre(m, gx, hg + 1, gz, 2) \
                                        and sol_ok(m.nom(gx, hg, gz)):
                                    m.poser(gx, hg + 1, gz, "minecraft:iron_bars",
                                            {"east": "false", "west": "false", "north": "false",
                                             "south": "false", "waterlogged": "false"})
                                    stats["garde-corps"] += 1
                                break
                            if abs(hq - h) > 1:
                                break
                            prec = (qx, qz)
        elif genre == "rail":
            # Voie à l'échelle : ballast 5 de large, traverses 1 bloc sur 2, deux rails
            # (chaînes posées à plat) écartés d'environ 1,5 m, comme une voie normale
            fait = set()
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                seg = math.hypot(bx - ax, bz - az)
                if seg < 1:
                    continue
                ux, uz = (bx - ax) / seg, (bz - az) / seg
                axe = "x" if abs(ux) >= abs(uz) else "z"
                for i, s_ in enumerate(np.arange(0, seg, 1.0)):
                    cx, cz = ax + ux * s_, az + uz * s_
                    h = m.sommet(int(cx), int(cz))
                    if h is None or "water" in (m.nom(int(cx), h, int(cz)) or ""):
                        continue
                    nh = m.nom(int(cx), h, int(cz)) or ""
                    if "rail" in nh:  # le sommet est le rail lui-même
                        h -= 1
                    for d in (-4, -3, 3, 4):  # vieux rails Minecraft à côté : retirés
                        x, z = int(round(cx - uz * d)), int(round(cz + ux * d))
                        for y in (h, h + 1, h + 2):
                            if "rail" in (m.nom(x, y, z) or ""):
                                m.poser(x, y, z, "minecraft:air")
                    for d in (-2, -1, 0, 1, 2):
                        x, z = int(round(cx - uz * d)), int(round(cz + ux * d))
                        if (x, z, d) in fait:
                            continue
                        hx = m.sommet(x, z, ymax=h + 3)
                        if hx is None or abs(hx - h) > 1:
                            continue
                        n_haut = m.nom(x, hx, z) or ""
                        if "rail" in n_haut:
                            m.poser(x, hx, z, "minecraft:air")
                            hx -= 1
                        if not libre(m, x, h + 2, z, 2) and hx > h:
                            continue  # bâtiment ou quai : on ne touche pas
                        fait.add((x, z, d))
                        traverse = abs(d) <= 1 and (int(s_) + int(ax + az)) % 2 == 0
                        m.poser(x, h, z, "minecraft:spruce_planks" if traverse else "minecraft:gravel")
                        for y in range(h + 1, h + 3):
                            if (m.nom(x, y, z) or "") not in coffres.AIR:
                                m.poser(x, y, z, "minecraft:air")
                        if abs(d) == 1:
                            m.poser(x, h + 1, z, "minecraft:chain", {"axis": axe, "waterlogged": "false"})
                    stats["rails"] += 1
        elif genre == "fils":
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                ax_, az_, bx_, bz_ = int(ax), int(az), int(bx), int(bz)
                ha, hb = m.sommet(ax_, az_), m.sommet(bx_, bz_)
                if ha is None or hb is None:
                    continue
                n = max(abs(bx_ - ax_), abs(bz_ - az_))
                if n < 2 or n > 80:
                    continue
                axe = "x" if abs(bx_ - ax_) >= abs(bz_ - az_) else "z"
                for i in range(1, n):
                    f = i / n
                    x = int(round(ax_ + (bx_ - ax_) * f))
                    z = int(round(az_ + (bz_ - az_) * f))
                    y = int(round(ha + (hb - ha) * f - 4 * f * (1 - f)))  # léger affaissement
                    if (m.nom(x, y, z) or "x") in coffres.AIR:
                        m.poser(x, y, z, "minecraft:chain", {"axis": axe, "waterlogged": "false"})
                        stats["fils"] += 1
        elif genre == "marche":
            cx, cz = int(pts[0][0]), int(pts[0][1])
            h0 = m.sommet(cx, cz)
            if h0 is None:
                continue
            k = 0
            for i in range(-2, 2):
                for j in (-1, 1):
                    sx, sz = cx + i * 6, cz + j * 4
                    cases = [(sx + a, sz + b) for a in range(4) for b in range(3)]
                    hs = [m.sommet(a, b, ymax=h0 + 4, ymin=h0 - 4) for a, b in cases]
                    if any(h is None or abs(h - h0) > 1 for h in hs):
                        continue
                    if not all(libre(m, a, h0 + 1, b, 4) for a, b in cases):
                        continue
                    c1, c2 = TOILES[k % len(TOILES)]
                    for a in range(4):
                        for b in range(3):
                            x, z = sx + a, sz + b
                            if a in (0, 3) and b in (0, 2):
                                for y in range(h0 + 1, h0 + 4):
                                    m.poser(x, y, z, "minecraft:oak_fence",
                                            {"east": "false", "west": "false", "north": "false",
                                             "south": "false", "waterlogged": "false"})
                            m.poser(x, h0 + 4, z, f"minecraft:{c1 if a % 2 == 0 else c2}_wool")
                            if b == 1 and a in (1, 2):
                                m.poser(x, h0 + 1, z, "minecraft:barrel",
                                        {"facing": "up", "open": "false"})
                                m.entite_bloc(x, h0 + 1, z, "minecraft:barrel")
                    k += 1
            stats["étals"] += k
        elif genre == "phare":
            xs = [p[0] for p in pts]
            zs = [p[1] for p in pts]
            cx, cz = int(np.mean(xs)), int(np.mean(zs))
            h = m.sommet(cx, cz)
            if h is None:
                continue
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    for dy in range(1, 4):
                        bord = abs(dx) == 1 or abs(dz) == 1
                        if bord and dy in (1, 2):
                            m.poser(cx + dx, h + dy, cz + dz, "minecraft:glass")
                        elif dy == 3:
                            m.poser(cx + dx, h + dy, cz + dz, "minecraft:dark_oak_slab",
                                    {"type": "bottom", "waterlogged": "false"})
                        else:
                            m.poser(cx + dx, h + dy, cz + dz, "minecraft:sea_lantern")
            m.poser(cx, h + 4, cz, "minecraft:lightning_rod",
                    {"facing": "up", "powered": "false", "waterlogged": "false"})
            stats["phare"] += 1
    m.enregistrer()
    print(", ".join(f"{k} : {v}" for k, v in stats.items()))


if __name__ == "__main__":
    main()
