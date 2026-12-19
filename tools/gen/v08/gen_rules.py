"""Luttes vanilla désactivées par défaut quand le mod est actif (0.8.5, point 8 de Malek).

Copie base/game/common/game_rules/00_game_rules.txt sous le même nom (remplace l'original)
en mettant struggle_iberia et struggle_persia à *_toggle_off par défaut.
Relancer après chaque mise à jour du jeu.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "base/game/common/game_rules/00_game_rules.txt"
DST = ROOT / "mod/common/game_rules/00_game_rules.txt"
raw = SRC.read_bytes().decode("utf-8-sig")
res = raw
for k in ("iberia", "persia"):
    a = f"default = struggle_{k}_toggle_on"
    assert res.count(a) == 1, k
    res = res.replace(a, f"default = struggle_{k}_toggle_off # Le Destin de l'Oumma : lutte fusionnée dans la situation")
DST.write_text("\ufeff" + res, encoding="utf-8")
print(DST.relative_to(ROOT))
