"""Armes « à feu » 100 % vanilla (aucun mod ni plugin requis), ré-exécutable.
Arbalètes/arcs enchantés et renommés, chacun avec ses munitions.
Usage : python scripts/datapack/armes_vanilla.py
"""
import json
import shutil
from pathlib import Path

DP = Path(__file__).resolve().parents[2] / "datapacks/granville_br/data/granville"


def nom(t, c="gold"):
    return {"function": "minecraft:set_name", "target": "item_name",
            "name": {"text": t, "color": c, "italic": False}}


def ench(**e):
    return {"function": "minecraft:set_enchantments",
            "enchantments": {f"minecraft:{k}": v for k, v in e.items()}}


def nb(a, b):
    return {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": a, "max": b}}


def balles(a, b):
    return {"type": "minecraft:item", "name": "minecraft:arrow", "functions": [nom("Balles", "gray"), nb(a, b)]}


def arme(item, titre, poids, fonctions, munitions):
    return {"type": "minecraft:group", "weight": poids, "children": [
        {"type": "minecraft:item", "name": item, "functions": [nom(titre)] + fonctions}, munitions]}


ROQUETTE = {"type": "minecraft:item", "name": "minecraft:firework_rocket", "functions": [
    nom("Roquettes", "red"), nb(2, 4),
    {"function": "minecraft:set_components", "components": {"minecraft:fireworks": {
        "flight_duration": 1, "explosions": [
            {"shape": "large_ball", "colors": [16711680, 16753920]},
            {"shape": "burst", "colors": [16776960]}]}}}]}

ARMES = [
    arme("minecraft:crossbow", "Pistolet", 14, [ench(quick_charge=3)], balles(12, 24)),
    arme("minecraft:crossbow", "Revolver", 10, [ench(quick_charge=2, power=1) if False else ench(quick_charge=2)], balles(10, 20)),
    arme("minecraft:crossbow", "Fusil à pompe", 9, [ench(multishot=1, quick_charge=2)], balles(12, 24)),
    arme("minecraft:crossbow", "Fusil d'assaut", 8, [ench(quick_charge=3, piercing=2)], balles(24, 48)),
    arme("minecraft:crossbow", "Mitraillette", 6, [ench(quick_charge=3, multishot=1)], balles(32, 64)),
    arme("minecraft:bow", "Fusil de chasse", 7, [ench(power=3, punch=1)], balles(10, 20)),
    arme("minecraft:bow", "Sniper", 3, [ench(power=5, punch=2, infinity=1)], balles(1, 1)),
    arme("minecraft:crossbow", "Lance-roquettes", 1, [ench(quick_charge=1)], ROQUETTE),
]
GRENADES = [
    {"type": "minecraft:item", "name": "minecraft:splash_potion", "weight": 4, "functions": [
        nom("Grenade", "red"), {"function": "minecraft:set_potion", "id": "minecraft:strong_harming"}, nb(1, 2)]},
    {"type": "minecraft:item", "name": "minecraft:lingering_potion", "weight": 2, "functions": [
        nom("Gaz", "dark_green"), {"function": "minecraft:set_potion", "id": "minecraft:strong_poison"}]},
    {"type": "minecraft:item", "name": "minecraft:splash_potion", "weight": 2, "functions": [
        nom("Fumigène", "gray"), {"function": "minecraft:set_potion", "id": "minecraft:invisibility"}]},
    {"type": "minecraft:empty", "weight": 10},
]
table = {"type": "minecraft:chest", "pools": [
    {"rolls": 1, "entries": ARMES},
    {"rolls": {"type": "minecraft:uniform", "min": 0, "max": 1}, "entries": [dict(balles(8, 16), weight=1)]},
    {"rolls": 1, "entries": GRENADES},
]}
(DP / "loot_table/armes_feu.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")
# Plus de dépendance à Guns++ : on retire les tickets et leur conversion
shutil.rmtree(DP / "function/arme", ignore_errors=True)
t = DP / "function/tick.mcfunction"
s = t.read_text(encoding="utf-8")
s = s.replace("# Tickets d'armes -> vraies armes Guns++ (toujours actif)\nexecute as @a run function granville:arme/convertir\n", "")
t.write_text(s, encoding="utf-8")
print("armes vanilla écrites")
