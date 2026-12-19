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


# 0.8.6 : le cycle de l'Oumma démarre avant le choix du personnage (on_game_start) et les luttes
# vanilla n'y démarrent plus. Si la règle « garder les luttes » est choisie, elles sont lancées
# après le lobby par oumma_game_start_effect (patch_054).
HIST = ROOT / "mod/history"
ON = ROOT / "mod/common/on_action/oumma_v08_start_on_actions.txt"
ON.write_text("""\ufeff# Le Destin de l'Oumma 0.8.6 : le cycle démarre avant le choix du personnage (on_game_start).
# Les règles ne sont pas encore choisies : oumma_game_start_effect (après le lobby) les applique.
on_game_start = { on_actions = { oumma_v08_pre_lobby_start } }

oumma_v08_pre_lobby_start = {
	effect = {
		if = {
			limit = { NOT = { exists = situation:oumma_situation } }
			start_situation = {
				type = oumma_situation
				start_phase = oumma_phase_fragmentation
			}
		}
	}
}
""", encoding="utf-8")
(HIST / "struggles").mkdir(parents=True, exist_ok=True)
for name in ("iberian_struggle_history.txt", "persian_struggle_history.txt"):
    (HIST / "struggles" / name).write_text(
        "\ufeff# Le Destin de l'Oumma : lutte fusionnée dans le cycle, elle ne démarre plus dans l'histoire.\n"
        "# Avec la règle « garder les luttes », oumma_game_start_effect la lance après le lobby.\n",
        encoding="utf-8")
print("history ok")
