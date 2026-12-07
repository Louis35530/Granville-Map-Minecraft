"""Étape 2 — Zone d'étude des 4 communes et bbox pour Arnis (ré-exécutable).

Source : contours officiels des communes (geo.api.gouv.fr, IGN Admin Express).
Usage : python scripts/qgis/zone.py
Sorties : 01_QGIS/ZONE_ETUDE.geojson et 01_QGIS/BBOX.txt
"""
import json
import math
import warnings
import sys
import urllib.request
from pathlib import Path

from shapely.geometry import MultiPolygon, mapping, shape, box
from shapely.ops import transform, unary_union

RACINE = Path(__file__).resolve().parents[2]
SOURCES = RACINE / "00_SOURCES"
SORTIE = RACINE / "01_QGIS"
COMMUNES = {"50218": "Granville", "50165": "Donville-les-Bains",
            "50647": "Yquelon", "50532": "Saint-Pair-sur-Mer"}
TAMPON_M = 300
# Église Notre-Dame du Cap Lihou (Haute-Ville), d'après OpenStreetMap
CENTRE_TEST = (48.836733, -1.605021)
DEMI_TEST_M = 500  # bbox de test d'environ 1 km de côté
# Les îles Chausey (commune de Granville, ~15 km au large) sont exclues
LON_MIN_CONTINENT = -1.70
MER_OUEST_DEG = 0.025   # ~1,8 km de mer à l'ouest de la Pointe du Roc
MARGE_DEG = 0.004       # ~300-450 m autour
warnings.filterwarnings("ignore", category=DeprecationWarning)
sys.stdout.reconfigure(encoding="utf-8")

# Projection locale en mètres (équirectangulaire, suffisante à l'échelle de 15 km)
LAT0 = 48.82
M_PAR_DEG_LAT = 111_320.0
M_PAR_DEG_LON = 111_320.0 * math.cos(math.radians(LAT0))
vers_m = lambda lon, lat, z=None: (lon * M_PAR_DEG_LON, lat * M_PAR_DEG_LAT)
vers_deg = lambda x, y, z=None: (x / M_PAR_DEG_LON, y / M_PAR_DEG_LAT)


def charger(code):
    f = SOURCES / f"commune_{code}.geojson"
    if not f.exists():
        SOURCES.mkdir(exist_ok=True)
        url = (f"https://geo.api.gouv.fr/communes/{code}"
               "?format=geojson&geometry=contour&fields=nom,code")
        urllib.request.urlretrieve(url, f)
    return json.loads(f.read_text(encoding="utf-8"))


def fmt(b):
    lon_min, lat_min, lon_max, lat_max = b
    return f"{lat_min:.6f},{lon_min:.6f},{lat_max:.6f},{lon_max:.6f}"


def taille_km(b):
    lon_min, lat_min, lon_max, lat_max = b
    return ((lon_max - lon_min) * M_PAR_DEG_LON / 1000,
            (lat_max - lat_min) * M_PAR_DEG_LAT / 1000)


def main():
    feats = [charger(c) for c in COMMUNES]
    noms = sorted(f["properties"]["nom"] for f in feats)
    print("Communes trouvées :", ", ".join(noms))
    if noms != sorted(COMMUNES.values()):
        sys.exit("ERREUR : il faut exactement les 4 communes attendues.")

    union = unary_union([shape(f["geometry"]) for f in feats])
    if isinstance(union, MultiPolygon):
        union = MultiPolygon([g for g in union.geoms
                              if g.bounds[0] > LON_MIN_CONTINENT])
        union = unary_union(union)
    zone = transform(vers_deg, transform(vers_m, union).buffer(TAMPON_M))

    SORTIE.mkdir(exist_ok=True)
    # Contour exact des 4 communes, sans tampon (pas de bouts des communes voisines)
    (SORTIE / "ZONE_4C_EXACTE.geojson").write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{"type": "Feature", "properties": {"nom": "4 communes, contour exact"},
                      "geometry": mapping(union)}]}), encoding="utf-8")
    (SORTIE / "ZONE_ETUDE.geojson").write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{"type": "Feature",
                      "properties": {"nom": "Zone d'étude 4 communes",
                                     "tampon_m": TAMPON_M},
                      "geometry": mapping(zone)}]}), encoding="utf-8")

    # Zone battle royale : rectangle autour des 4 communes, étendu vers la mer (ouest),
    # moins les terres des communes voisines -> on garde la mer, l'estran et les plages.
    voisins_f = SOURCES / "communes_50.geojson"
    if not voisins_f.exists():
        urllib.request.urlretrieve("https://geo.api.gouv.fr/departements/50/communes"
                                   "?format=geojson&geometry=contour&fields=nom,code", voisins_f)
    lon0, lat0, lon1, lat1 = union.bounds
    rect = box(lon0 - MER_OUEST_DEG, lat0 - MARGE_DEG, lon1 + MARGE_DEG, lat1 + MARGE_DEG)
    voisins = [shape(f["geometry"]) for f in
               json.loads(voisins_f.read_text(encoding="utf-8"))["features"]
               if f["properties"]["code"] not in COMMUNES]
    voisins = unary_union([v for v in voisins if v.intersects(rect)])
    zone_mer = rect.difference(voisins)
    if zone_mer.geom_type == "MultiPolygon":  # on garde le morceau principal
        zone_mer = max(zone_mer.geoms, key=lambda g: g.area)
    (SORTIE / "ZONE_MER.geojson").write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{"type": "Feature", "properties": {"nom": "4 communes + mer"},
                      "geometry": mapping(zone_mer)}]}), encoding="utf-8")

    b_complet = zone.bounds
    cx, cy = vers_m(CENTRE_TEST[1], CENTRE_TEST[0])
    b_test = transform(vers_deg, box(cx - DEMI_TEST_M, cy - DEMI_TEST_M,
                                     cx + DEMI_TEST_M, cy + DEMI_TEST_M)).bounds

    lignes = ["# Bbox au format Arnis : lat_min,lon_min,lat_max,lon_max",
              f"complet={fmt(b_complet)}",
              f"test={fmt(b_test)}",
              "",
              "# Tailles (est-ouest x nord-sud)",
              "complet_km={:.1f} x {:.1f}".format(*taille_km(b_complet)),
              "test_km={:.1f} x {:.1f}".format(*taille_km(b_test))]
    (SORTIE / "BBOX.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
