"""Met le butin Granville (avec arme à feu garantie) dans TOUS les coffres et tonneaux du monde,
y compris ceux qu'Arnis avait remplis avec du butin vanilla.
Usage : python scripts/arnis/tous_coffres.py "<monde>" """
import sys
from pathlib import Path
from nbtlib import String
sys.path.insert(0, str(Path(__file__).parent))
import coffres  # noqa: E402

total = 0
for f in sorted(Path(sys.argv[1], "region").glob("r.*.mca")):
    reg = coffres.lire_region(f)
    n = 0
    for i, (nbt, ts) in reg.items():
        for b in nbt.get("block_entities", []):
            if str(b["id"]) in ("minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest"):
                if "Items" in b:
                    del b["Items"]
                b["LootTable"] = String("granville:coffre")
                n += 1
    if n:
        coffres.ecrire_region(f, reg)
    total += n
print(f"{total} coffres/tonneaux avec le butin Granville")
