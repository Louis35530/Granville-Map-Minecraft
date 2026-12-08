"""Version robuste du butin armes à feu (ré-exécutable).

Les coffres donnent un « ticket » (papier nommé) ; dès qu'il est dans l'inventaire d'un joueur,
la fonction granville:arme/convertir l'échange contre l'arme ET ses munitions en appelant
les fonctions /give de Guns++ elles-mêmes (thepa:give/<arme>). Aucune copie des composants
de Guns++ : si Guns++ est chargé sur le serveur, les armes sont exactement les siennes.

Usage : python scripts/datapack/armes_tickets.py 00_SOURCES/guns_pp
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from armes_guns_pp import ARMES, GRENADES, MUNITIONS, lire_give, munition_de  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
RACINE = Path(__file__).resolve().parents[2]
DP = RACINE / "datapacks/granville_br/data/granville"


def joli(n):
    return n.replace("_", " ").upper().replace("44 ", ".44 ").replace("50 CAL AMMO", "MUNITIONS .50")


GIVE = None


def ticket(n, poids):
    """Objet avec le modèle 3D de l'arme (visible tel quel dans le coffre)."""
    _, comps, _, _ = lire_give(GIVE / f"{n}.mcfunction")
    modele = comps.get("minecraft:item_model")
    fn = [{"function": "minecraft:set_components", "components": {"minecraft:item_model": modele}}] if modele else []
    return {"type": "minecraft:item", "name": "minecraft:paper", "weight": poids, "functions": fn + [
        {"function": "minecraft:set_custom_data", "tag": '{granville_arme:"%s"}' % n},
        {"function": "minecraft:set_name", "target": "item_name",
         "name": {"text": joli(n), "color": "gold", "italic": False}}]}


def main():
    dp = Path(sys.argv[1])
    give = dp / "data/thepa/function/give"
    global GIVE
    GIVE = give
    types = {}
    for n in MUNITIONS:
        bt = re.search(r'"bullet_type":(\d+)', (give / f"{n}.mcfunction").read_text(encoding="utf-8"))
        types[int(bt.group(1))] = n
    fdir = DP / "function/arme"
    fdir.mkdir(parents=True, exist_ok=True)
    for f in fdir.glob("*.mcfunction"):
        f.unlink()
    conv = ["# Échange chaque ticket d'arme de l'inventaire contre la vraie arme Guns++"]
    for n in list(ARMES) + list(MUNITIONS) + list(GRENADES):
        sel = 'minecraft:paper[minecraft:custom_data~{granville_arme:"%s"}]' % n
        lignes = [f"clear @s {sel} 1", f"function thepa:give/{n}"]
        if n in ARMES:
            mu = munition_de(dp, give, n, types)
            if mu:
                lignes += [f"function thepa:give/{mu}"] * 2
        (fdir / f"{n}.mcfunction").write_text("\n".join(lignes) + "\n", encoding="utf-8")
        conv.append(f"execute if items entity @s container.* {sel} run function granville:arme/{n}")
    (fdir / "convertir.mcfunction").write_text("\n".join(conv) + "\n", encoding="utf-8")
    table = {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": [ticket(n, w) for n, w in ARMES.items()]},
        {"rolls": {"type": "minecraft:uniform", "min": 0, "max": 1},
         "entries": [ticket(n, w) for n, (w, a, b) in MUNITIONS.items()]},
        {"rolls": 1, "entries": [ticket(n, w) for n, w in GRENADES.items()]
         + [{"type": "minecraft:empty", "weight": 30}]},
    ]}
    (DP / "loot_table/armes_feu.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(ARMES)} armes en tickets, fonctions dans {fdir}")


if __name__ == "__main__":
    main()
