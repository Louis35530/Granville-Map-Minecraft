"""Crée la table de butin des armes à feu à partir du datapack Guns++ (ré-exécutable).

Usage : python scripts/datapack/armes_guns_pp.py "<dossier du datapack Guns++ décompressé>"
Sortie : datapacks/granville_br/data/granville/loot_table/armes_feu.json

Guns++ (ThePatriotsCommandXS, Modrinth « guns_plus_plus ») donne ses armes par des commandes
/give (data/thepa/function/give/*.mcfunction). On relit ces commandes et on les convertit en
entrées de table de butin (set_components + set_custom_data), pour les mettre dans les coffres.
Guns++ doit être installé sur le serveur : c'est lui qui fait tirer les armes.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "datapacks/granville_br/data/granville/loot_table/armes_feu.json"

# Armes retenues pour un battle royale (poids = rareté). Les armes « délire »
# (BFG, rayon rétrécissant, tourelle, minigun laser…) sont exclues.
ARMES = {
    "glock": 12, "revolver": 10, "machine_pistol": 8, "pump_shotgun": 8,
    "sawed_off_shotgun": 8, "44_magnum": 6, "dualies": 6, "musket": 6,
    "hunting_rifle": 6, "tommy_gun": 6, "ak_47": 5, "ar_15": 5, "m1_garand": 5,
    "p90": 5, "tactical_ar": 4, "steyr_aug": 4, "scoped_revolver": 4,
    "combat_shotgun": 4, "tactical_shotgun": 4, "ranger_shotgun": 4,
    "deagle": 3, "judge_revolver": 3, "longarm_enforcer": 3, "flare_gun": 3,
    "light_machine_gun": 2, "auto_sniper": 2, "awp": 2, "sgg08": 2,
    "ramp_up_rifle": 2, "grenade_launcher": 1, "rocket_launcher": 1,
}
# Munitions : (poids, nombre min, nombre max)
MUNITIONS = {
    "bullets": (14, 8, 24), "light_round": (10, 8, 24), "medium_round": (14, 8, 24),
    "shells": (12, 4, 12), "heavy_rounds": (6, 3, 8), "50_cal_ammo": (4, 3, 8),
    "musket_ball": (5, 4, 10), "flares": (3, 2, 6), "rockets": (1, 1, 3),
}
GRENADES = {"frag_grenade": 4, "smoke_grenade": 3, "flashbang": 3, "molotov": 3}


class SNBT:
    """Petit lecteur SNBT (format des composants dans /give)."""

    def __init__(self, s):
        self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t\n":
            self.i += 1

    def valeur(self):
        self.ws()
        c = self.s[self.i]
        if c == "{":
            return self.compound()
        if c == "[":
            return self.liste()
        if c in "\"'":
            return self.chaine()
        return self.nu()

    def chaine(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        while self.s[self.i] != q:
            if self.s[self.i] == "\\":
                self.i += 1
            out.append(self.s[self.i])
            self.i += 1
        self.i += 1
        return "".join(out)

    def nu(self):
        m = re.compile(r"[A-Za-z0-9_.+\-:]+").match(self.s, self.i)
        tok = m.group(0)
        self.i = m.end()
        if tok in ("true", "false"):
            return tok == "true"
        m2 = re.fullmatch(r"(-?\d+(?:\.\d+)?)([bslfdBSLFD]?)", tok)
        if m2:
            n, suf = m2.groups()
            return float(n) if ("." in n or suf.lower() in "fd" and suf) else int(n)
        return tok

    def cle(self, avec_ns=False):
        self.ws()
        if self.s[self.i] in "\"'":
            return self.chaine()
        motif = r"[A-Za-z0-9_.+\-:]+" if avec_ns else r"[A-Za-z0-9_.+\-]+"
        m = re.compile(motif).match(self.s, self.i)
        self.i = m.end()
        return m.group(0)

    def compound(self):
        self.i += 1
        d = {}
        self.ws()
        while self.s[self.i] != "}":
            k = self.cle()
            self.ws()
            self.i += 1  # ':'
            d[k] = self.valeur()
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1
            self.ws()
        self.i += 1
        return d

    def liste(self):
        self.i += 1
        out = []
        self.ws()
        while self.s[self.i] != "]":
            out.append(self.valeur())
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1
            self.ws()
        self.i += 1
        return out


def lire_give(fichier):
    ligne = next(l for l in fichier.read_text(encoding="utf-8").splitlines()
                 if l.startswith("give "))
    m = re.match(r"give @s ([a-z0-9_:]+)(\[.*\])?\s*(\d+)?\s*$", ligne)
    item, comps, nb = m.group(1), m.group(2), m.group(3)
    composants, custom_raw = {}, None
    if comps:
        p = SNBT(comps)
        p.i = 1
        while p.s[p.i] != "]":
            k = p.cle(avec_ns=True)
            p.ws()
            p.i += 1  # '='
            p.ws()
            d = p.i
            v = p.valeur()
            k = k if ":" in k else "minecraft:" + k
            if k == "minecraft:custom_data":
                custom_raw = p.s[d:p.i]
            else:
                composants[k] = v
            p.ws()
            if p.s[p.i] == ",":
                p.i += 1
            p.ws()
    return item, composants, custom_raw, int(nb or 1)


def entree(dossier_give, nom, poids, nombre=None):
    item, comps, custom, _ = lire_give(dossier_give / f"{nom}.mcfunction")
    fonctions = []
    if comps:
        fonctions.append({"function": "minecraft:set_components", "components": comps})
    if custom:
        fonctions.append({"function": "minecraft:set_custom_data", "tag": custom})
    if nombre:
        fonctions.append({"function": "minecraft:set_count",
                          "count": {"type": "minecraft:uniform", "min": nombre[0], "max": nombre[1]}})
    return {"type": "minecraft:item", "name": item, "weight": poids, "functions": fonctions}


def munition_de(dp, give, nom, types):
    """Nom de la munition qui recharge l'arme `nom` (via reload/bullets/bullet_<id>)."""
    _, _, custom, _ = lire_give(give / f"{nom}.mcfunction")
    gid = re.search(r'"id"\s*:\s*(\d+)', custom or "")
    if not gid:
        return None
    sel = (dp / "data/thepa/function/reload/bullets/select.mcfunction").read_text(encoding="utf-8")
    m = re.search(rf"gz_id matches {gid.group(1)} run function thepa:reload/bullets/(\w+)", sel)
    f = dp / f"data/thepa/function/reload/bullets/{m.group(1) if m else 'bullet_' + gid.group(1)}.mcfunction"
    if not f.exists():
        return None
    bt = re.search(r"bullet_type:(\d+)", f.read_text(encoding="utf-8"))
    return types.get(int(bt.group(1))) if bt else None


def main():
    dp = Path(sys.argv[1])
    give = dp / "data/thepa/function/give"
    types = {}
    for n in MUNITIONS:
        bt = re.search(r'"bullet_type":(\d+)', (give / f"{n}.mcfunction").read_text(encoding="utf-8"))
        types[int(bt.group(1))] = n
    armes = []
    for n, w in ARMES.items():
        mu = munition_de(dp, give, n, types)
        e = entree(give, n, w)
        if mu:
            _, a, b = MUNITIONS[mu]
            del e["weight"]
            m = entree(give, mu, 1, (a * 2, b * 2))
            del m["weight"]
            e = {"type": "minecraft:group", "weight": w, "children": [e, m]}
            print(f"  {n} -> {mu}")
        else:
            print(f"  {n} -> munition introuvable")
        armes.append(e)
    table = {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": armes},
        {"rolls": {"type": "minecraft:uniform", "min": 0, "max": 1},
         "entries": [entree(give, n, w, (a, b)) for n, (w, a, b) in MUNITIONS.items()]},
        {"rolls": 1, "entries": [entree(give, n, w) for n, w in GRENADES.items()]
         + [{"type": "minecraft:empty", "weight": 30}]},
    ]}
    SORTIE.write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(ARMES)} armes, {len(MUNITIONS)} munitions, {len(GRENADES)} grenades -> {SORTIE}")


if __name__ == "__main__":
    main()
