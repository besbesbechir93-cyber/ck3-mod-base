"""Démarrage : cycle avant le lobby, luttes vanilla retirées de l'histoire (0.8.6).

Copie base/game/common/game_rules/00_game_rules.txt sous le même nom (remplace l'original)
en mettant struggle_iberia et struggle_persia à *_toggle_off par défaut.
Relancer après chaque mise à jour du jeu.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "base/game/common/game_rules/00_game_rules.txt"
DST = ROOT / "mod/common/game_rules/00_game_rules.txt"
# 0.8.6b : plus de copie des règles vanilla ; les luttes ne démarrent plus dans l'histoire (voir plus bas).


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

# Front de la capitale du joueur retenu dès le début, pour que la fenêtre s'ouvre dessus
# (le scripted gui de la fenêtre s'exécute un tick trop tard pour la première ouverture)
on_game_start_after_lobby = { on_actions = { oumma_v08_my_front_start } }

oumma_v08_my_front_start = {
	effect = {
		every_player = {
			save_scope_as = oumma_me
			if = {
				limit = { exists = capital_county }
				situation:oumma_situation ?= {
					random_situation_sub_region = {
						limit = { has_variable = oumma_awake situation_sub_region_has_county = scope:oumma_me.capital_county }
						scope:oumma_me = { set_variable = { name = oumma_my_front value = prev } }
					}
				}
			}
		}
	}
}
""", encoding="utf-8")
(HIST / "situations").mkdir(parents=True, exist_ok=True)
(HIST / "situations/oumma_situation_history.txt").write_text("""\ufeff# Le Destin de l'Oumma 0.8.6 : le cycle démarre pendant le chargement, avant le choix du personnage
# (comme la Grande Steppe vanilla). Les règles sont appliquées après le lobby (oumma_game_start_effect).
1.1.1 = {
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
