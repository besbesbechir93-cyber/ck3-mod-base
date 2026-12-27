"""Table unique des régions du cycle du Destin de l'Oumma (« front » dans le code).

Tous les générateurs (situation, régions, effets, événements, textes, tests) lisent cette table.
Ajouter un front = ajouter une ligne ici puis relancer les générateurs : aucun autre code à écrire.

Champs d'un front :
  coa       titre dont le blason illustre le front dans la fenêtre
  key       clé courte (sous-région oumma_front_<key>, flag:<key>, région oumma_region_<key>)
  fr, en    nom affiché
  dfr, den  description courte
  kingdoms  royaumes de jure qui composent le front (les régions ne doivent pas se chevaucher)
  core      True : région de départ. False : empire hors du cycle, qui le rejoint par la bannière
  color     couleur sur la carte (0-255)
  steppe    front exposé aux invasions des steppes
  raids     fenêtres d'invasions historiques : (début, fin, multiplicateur)
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

DATA = json.loads((HERE / "empires.json").read_text(encoding="utf-8"))

# Cinq régions de départ, une par empire de droit (cycle unique, docs/dev/CYCLE_CONCEPTION.md).
_CORE = [
    dict(key="persia", coa="e_persia", color=(40, 110, 210), steppe=True,
         raids=[(1030, 1060, 3), (1215, 1260, 4)]),
    dict(key="arabia", coa="e_arabia", color=(60, 170, 80), steppe=False, raids=[]),
    dict(key="turan", coa="e_turan", color=(30, 190, 190), steppe=True,
         raids=[(1030, 1060, 3), (1215, 1260, 4)]),
    dict(key="maghreb", coa="e_maghreb", color=(240, 210, 60), steppe=False, raids=[]),
    dict(key="spain", coa="e_spain", color=(230, 120, 30), steppe=False, raids=[]),
]
STEPPE_EMPIRES = {"e_caspian-pontic_steppe", "e_volga-ural", "e_tartaria", "e_rajastan", "e_russia", "e_carpathia",
                  "e_byzantium"}
RAIDS = {"e_byzantium": [(1060, 1100, 3)]}
NAME_FIX = {"e_brunei": ("Brunei", "Brunei"), "e_maghreb": ("Maghreb", "Maghreb")}
KINGDOM_FIX = {"k_jazira": "Djézireh"}


def _empire(e):
    v = DATA[e]
    fr, en = NAME_FIX.get(e, (v["name"], v["en"]))
    return dict(coa=e, fr=fr, en=en,
                dfr="Empire de jure : " + ", ".join(KINGDOM_FIX.get(k, n) for k, n in v["k"]),
                den="De jure empire: " + ", ".join(n for _, n in v["k_en"]),
                kingdoms=[k for k, _ in v["k"]])


CORE = [dict(_empire(f["coa"]), **f) for f in _CORE]


def _dormant():
    core = {f["coa"] for f in _CORE}
    out = [dict(_empire(e), key=e[2:].replace("-", "_"), steppe=e in STEPPE_EMPIRES, raids=RAIDS.get(e, []))
           for e in DATA if e not in core]
    for i, f in enumerate(out):
        # Gris neutre presque uniforme : hors du cycle, le reste du monde ne doit pas ressembler à des régions
        g = 78 if i % 2 else 70
        f.update(core=False, color=(g, g, g))
    return out


FRONTS = [dict(f, core=True) for f in CORE] + _dormant()


def check():
    seen = {}
    for f in FRONTS:
        for k in f["kingdoms"]:
            assert k not in seen, f"{k} dans {seen[k]} et {f['key']}"
            seen[k] = f["key"]
    keys = [f["key"] for f in FRONTS]
    assert len(keys) == len(set(keys))
    assert len(FRONTS) <= 255
    return len(FRONTS)


if __name__ == "__main__":
    print(check(), "fronts dont", sum(f["core"] for f in FRONTS), "de base")
