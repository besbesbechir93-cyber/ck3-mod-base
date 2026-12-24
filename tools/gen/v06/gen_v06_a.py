"""Chantier A (0.6.0) : règle « l'un ou l'autre », partisans et détracteurs du calife.

Écrit : mod/common/scripted_effects/oumma_v06_struggle_effects.txt, mod/common/on_action/oumma_v06_on_actions.txt
et les textes (loc.py).
"""
import pathlib

from loc import Loc, write_loc

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_v06_a.py : ne pas modifier à la main.\n"
VANILLA_FRONTS = ["spain", "persia"]  # fronts laissés aux luttes vanilla avec la règle « luttes du jeu de base »

L = Loc()


def effects():
    sr = lambda k: f"situation_sub_region:oumma_front_{k}"
    o = [HEAD, "\n# root = situation, au démarrage, juste après oumma_init_fronts_effect.\n",
         "# Règle « Luttes du jeu de base » : les régions d'Hispanie et de Perse restent aux luttes vanilla.\n",
         "oumma_v06_struggle_rule_effect = {\n\tif = {\n\t\tlimit = { has_game_rule = oumma_struggles_kept }\n"]
    for k in VANILLA_FRONTS:
        o.append(f"\t\t{sr(k)} ?= {{\n\t\t\tset_variable = {{ name = oumma_vanilla_struggle value = yes }}\n"
                 "\t\t\tif = { limit = { has_variable = oumma_awake } remove_variable = oumma_awake }\n"
                 "\t\t\tif = { limit = { has_variable = oumma_core } remove_variable = oumma_core }\n\t\t}\n")
    o.append("\t}\n}\n\n")
    o.append("""# scope = souverain musulman. Une seule relation avec le calife (0.10) : on le reconnaît ou non.
# Le trait de partisan ou de détracteur du jeu de base la montre ; il suit la reconnaissance
# (accord, Dar, vassal du calife) et n'est jamais choisi à part.
oumma_v06_alignment_effect = {
	if = {
		limit = {
			OR = {
				oumma_l03_caliphal_ruler_trigger = yes
				top_liege = { oumma_l03_caliphal_ruler_trigger = yes }
			}
		}
		if = {
			limit = { has_trait = fp3_struggle_detractor }
			remove_trait = fp3_struggle_detractor
		}
		if = {
			limit = { NOT = { has_trait = fp3_struggle_supporter } }
			add_trait = fp3_struggle_supporter
			if = {
				limit = { is_ai = no NOT = { faith.religious_head ?= this } }
				send_interface_toast = { title = oumma_v06_alignment_supporter_toast left_icon = this }
			}
		}
	}
	else = {
		if = {
			limit = { has_trait = fp3_struggle_supporter }
			remove_trait = fp3_struggle_supporter
		}
		if = {
			limit = { NOT = { has_trait = fp3_struggle_detractor } }
			add_trait = fp3_struggle_detractor
			if = {
				limit = { is_ai = no }
				send_interface_toast = { title = oumma_v06_alignment_detractor_toast left_icon = this }
			}
		}
	}
}

# Chaque année : les souverains musulmans suivent leur reconnaissance du calife.
oumma_v06_yearly_effect = {
	if = {
		limit = {
			has_game_rule = oumma_struggles_merged
			exists = situation:oumma_situation
		}
		every_ruler = {
			limit = {
				highest_held_title_tier >= tier_county
				oumma_is_muslim_trigger = yes
			}
			oumma_v06_alignment_effect = yes
		}
	}
}
""")
    return "".join(o)


def on_actions():
    return HEAD + """
yearly_global_pulse = {
	on_actions = { oumma_v06_yearly_global }
}

oumma_v06_yearly_global = {
	effect = {
		oumma_v06_yearly_effect = yes
	}
}
"""


def main():
    (MOD / "common/scripted_effects/oumma_v06_struggle_effects.txt").write_text("\ufeff" + effects(), encoding="utf-8")
    (MOD / "common/on_action/oumma_v06_on_actions.txt").write_text("\ufeff" + on_actions(), encoding="utf-8")
    L.add("oumma_v06_alignment_supporter_toast", "Vous reconnaissez le calife", "You recognise the Caliph")
    L.add("oumma_v06_alignment_detractor_toast", "Vous ne reconnaissez pas le calife", "You do not recognise the Caliph")
    write_loc(L, "oumma_v06_a")


if __name__ == "__main__":
    main()
