#!/usr/bin/env bash
# Termine la map battle royale (après coffres.py et pnj.py) et fait le zip pour Aternos.
# Usage : bash scripts/arnis/finir_br.sh
set -euo pipefail
cd "$(dirname "$0")/../.."
MONDE="02_ARNIS/GRANVILLE_BR2/Granville BR"
DATE=$(date +%Y-%m-%d)

if [ "${SANS_PORTES:-0}" != "1" ]; then
  echo "== 1. Portes : chaque maison accessible à pied (3 passes)"
  for i in 1 2 3; do python scripts/arnis/portes.py "$MONDE" | tail -1; done
fi

echo "== 1b. Églises (toit surélevé, vitraux, clocher) et détails de rue"
python scripts/arnis/eglises.py "$MONDE" 00_SOURCES/osm_zone_mer.json 01_QGIS/ZONE_MER.geojson
python scripts/arnis/details.py "$MONDE" 00_SOURCES/osm_zone_mer.json 01_QGIS/ZONE_MER.geojson

echo "== 2. Passants d'Arnis : plus invincibles"
find "$MONDE/datapacks/arnis_extras" -name body.mcfunction -exec sed -i 's/Invulnerable:1b,//' {} +
grep -rc "Invulnerable:1b" "$MONDE/datapacks/arnis_extras" --include=body.mcfunction || true

echo "== 3. Datapacks : granville_br + Guns++"
rm -rf "$MONDE/datapacks/granville_br"
cp -r datapacks/granville_br "$MONDE/datapacks/"
cp /c/Users/User/Downloads/guns26-3v0.zip "$MONDE/datapacks/guns_plus_plus.zip"

echo "== 4. level.dat : nom, commandes, datapacks activés"
python - "$MONDE" <<'EOF'
import sys, nbtlib
from pathlib import Path
from nbtlib.tag import Byte, String, List
f = nbtlib.load(Path(sys.argv[1]) / "level.dat"); d = f["Data"]
d["LevelName"] = String("Granville BR"); d["allowCommands"] = Byte(1)
en = [str(x) for x in d["DataPacks"]["Enabled"]]
for p in ("file/granville_br", "file/guns_plus_plus.zip"):
    if p not in en: en.append(p)
d["DataPacks"]["Enabled"] = List[String]([String(x) for x in en])
f.save(); print("datapacks activés :", en)
EOF

echo "== 5. Zip (sauvegarde + bureau)"
rm -f "04_SAUVEGARDES/GRANVILLE_BR_FINAL_$DATE.zip"
python -c "import shutil,sys; shutil.make_archive(sys.argv[1],'zip',sys.argv[2],'Granville BR')" \
  "04_SAUVEGARDES/GRANVILLE_BR_FINAL_$DATE" "02_ARNIS/GRANVILLE_BR2"
rm -f /c/Users/User/Desktop/GRANVILLE_BR_a_envoyer_sur_Aternos.zip
cp "04_SAUVEGARDES/GRANVILLE_BR_FINAL_$DATE.zip" /c/Users/User/Desktop/GRANVILLE_BR_a_envoyer_sur_Aternos.zip
ls -lh /c/Users/User/Desktop/GRANVILLE_BR_a_envoyer_sur_Aternos.zip

echo "== 6. Copie en Solo"
rm -rf /c/Users/User/AppData/Roaming/.minecraft/saves/GRANVILLE_BR
cp -r "$MONDE" /c/Users/User/AppData/Roaming/.minecraft/saves/GRANVILLE_BR
echo "TERMINÉ"
