"""Chantier A (0.6.0) : règle « l'un ou l'autre », partisans et détracteurs du calife, fins de lutte devenues fins de front.

Écrit : mod/common/scripted_effects/oumma_v06_struggle_effects.txt, mod/common/decisions/oumma_v06_ending_decisions.txt,
mod/common/on_action/oumma_v06_on_actions.txt et les textes (loc.py).
"""
import pathlib

from loc import Loc, write_loc

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_v06_a.py : ne pas modifier à la main.\n"
VANILLA_FRONTS = ["iberia", "iran"]  # fronts laissés aux luttes vanilla avec la règle « luttes du jeu de base »

L = Loc()


def effects():
    sr = lambda k: f"situation_sub_region:oumma_front_{k}"
    o = [HEAD, "\n# root = situation, au démarrage, juste après oumma_init_fronts_effect.\n",
         "# Règle « Luttes du jeu de base » : les fronts Al-Andalus et Iran restent aux luttes vanilla.\n",
         "oumma_v06_struggle_rule_effect = {\n\tif = {\n\t\tlimit = { has_game_rule = oumma_struggles_kept }\n"]
    for k in VANILLA_FRONTS:
        o.append(f"\t\t{sr(k)} ?= {{\n\t\t\tset_variable = {{ name = oumma_vanilla_struggle value = yes }}\n"
                 "\t\t\tif = { limit = { has_variable = oumma_awake } remove_variable = oumma_awake }\n"
                 "\t\t\tif = { limit = { has_variable = oumma_core } remove_variable = oumma_core }\n\t\t}\n")
    o.append("\t}\n}\n\n")
    o.append("""# scope = personnage. Alignement sur le calife, repris de la lutte perse (on_join), pour tout souverain
# musulman d'un front éveillé. Les traits sont ceux du jeu de base, sans DLC.
oumma_v06_alignment_effect = {
	if = {
		limit = {
			NOR = {
				has_trait = fp3_struggle_supporter
				has_trait = fp3_struggle_detractor
			}
			trigger_if = {
				limit = {
					NOR = { has_trait = zealous has_trait = humble has_trait = loyal ai_zeal >= 75 }
				}
				NOR = { has_trait = cynical has_trait = arrogant has_trait = vengeful has_trait = ambitious }
			}
			OR = {
				oumma_is_caliph_trigger = yes
				AND = {
					exists = liege
					liege = { oumma_is_caliph_trigger = yes }
				}
				AND = {
					exists = title:d_sunni.holder
					rite = { rite_has_doctrine = muhammad_succession_sunni_doctrine }
					opinion = { target = title:d_sunni.holder value >= medium_negative_opinion }
				}
			}
		}
		add_trait = fp3_struggle_supporter
		if = {
			limit = { is_ai = no }
			send_interface_toast = { title = oumma_v06_alignment_supporter_toast left_icon = root }
		}
	}
	else_if = {
		limit = {
			NOR = {
				has_trait = fp3_struggle_supporter
				has_trait = fp3_struggle_detractor
			}
		}
		add_trait = fp3_struggle_detractor
		if = {
			limit = { is_ai = no }
			send_interface_toast = { title = oumma_v06_alignment_detractor_toast left_icon = root }
		}
	}
}

# Chaque année : les souverains musulmans des fronts éveillés prennent parti.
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
				oumma_character_in_awake_front_trigger = yes
				NOR = {
					has_trait = fp3_struggle_supporter
					has_trait = fp3_struggle_detractor
				}
			}
			oumma_v06_alignment_effect = yes
		}
	}
}

# Guerre entre musulmans : un partisan qui bat un détracteur renforce l'autorité du front du vaincu,
# un détracteur qui bat un partisan y fait monter la pression.
oumma_v06_alignment_war_effect = {
	if = {
		limit = {
			$WINNER$ = { has_trait = fp3_struggle_supporter }
			$LOSER$ = { has_trait = fp3_struggle_detractor }
		}
		$LOSER$ = { oumma_front_bonus_effect = { IND = authority VALUE = 8 } }
	}
	else_if = {
		limit = {
			$WINNER$ = { has_trait = fp3_struggle_detractor }
			$LOSER$ = { has_trait = fp3_struggle_supporter }
		}
		$LOSER$ = { oumma_front_bonus_effect = { IND = pressure VALUE = 8 } }
	}
}

# scope = personnage. Le front de sa capitale change de phase (fin de lutte devenue fin de front).
oumma_v06_front_ending_effect = {
	save_scope_as = oumma_ending_actor
	situation:oumma_situation ?= {
		every_situation_sub_region = {
			limit = {
				has_variable = oumma_awake
				situation_sub_region_has_county = scope:oumma_ending_actor.capital_county
			}
			change_phase = $PHASE$
			set_variable = { name = oumma_v06_ending_done value = yes years = 50 }
		}
	}
}

oumma_v06_change_legitimacy_effect = {
	if = {
		limit = { has_global_variable = oumma_caliph_legitimacy }
		change_global_variable = { name = oumma_caliph_legitimacy add = $VALUE$ }
		clamp_global_variable = { name = oumma_caliph_legitimacy min = 0 max = 100 }
	}
}
""")
    return "".join(o)


ENDINGS = [
    # key, phases where open, who, new phase, rewards, fr name, en name, fr desc, en desc, ai base
    dict(key="foundation", phases=["caliphate", "renewal"], who="vassal_of_caliph", to="coexistence",
         rewards="add_prestige = 300\n\t\toumma_v06_change_legitimacy_effect = { VALUE = 5 }\n\t\toumma_front_bonus_effect = { IND = cohesion VALUE = 15 }",
         fr="Tempérer le califat", en="Temper the Caliphate",
         dfr="Les grands vassaux du calife obtiennent une large autonomie : le califat survit, partagé.",
         den="The Caliph's great vassals win broad autonomy: the Caliphate survives, shared.",
         efr="Le front passe en Coexistence. Cohésion +15. Légitimité du calife +5.",
         een="The front moves to Coexistence. Cohesion +15. Caliph legitimacy +5."),
    dict(key="assertion", phases=["caliphate", "renewal"], who="caliph", to="caliphate",
         rewards="add_piety = 300\n\t\toumma_v06_change_legitimacy_effect = { VALUE = 20 }\n\t\toumma_front_bonus_effect = { IND = authority VALUE = 20 }",
         fr="Renforcer le califat", en="Strengthen the Caliphate",
         dfr="Le calife reprend la main sur les émirs et restaure l'autorité de Bagdad.",
         den="The Caliph reasserts control over the emirs and restores Baghdad's authority.",
         efr="Le front passe en Califat. Autorité +20. Légitimité du calife +20.",
         een="The front moves to Caliphate. Authority +20. Caliph legitimacy +20."),
    dict(key="rekindle_iran", phases=["caliphate", "renewal", "fragmentation"], who="iranian", to="renewal",
         rewards="add_prestige = 500\n\t\toumma_v06_change_legitimacy_effect = { VALUE = -15 }\n\t\toumma_front_bonus_effect = { IND = prosperity VALUE = 15 }",
         fr="Raviver l'Iran", en="Rekindle Iran",
         dfr="Les dynasties iraniennes renouent avec la gloire de la Perse, à l'ombre d'un califat affaibli.",
         den="Iranian dynasties revive the glory of Persia, in the shadow of a weakened Caliphate.",
         efr="Le front passe en Renouveau. Prospérité +15. Légitimité du calife -15.",
         een="The front moves to Renewal. Prosperity +15. Caliph legitimacy -15."),
    dict(key="hostility", phases=["sultans", "crisis"], who="king", to="sultans",
         rewards="add_prestige = 400\n\t\toumma_front_bonus_effect = { IND = pressure VALUE = 15 }\n\t\tadd_character_modifier = { modifier = oumma_v06_ending_hostility_modifier years = 25 }",
         fr="Proclamer la guerre sans fin", en="Proclaim Endless War",
         dfr="La frontière devient une guerre permanente entre croyants et infidèles.",
         den="The frontier becomes a permanent war between believers and unbelievers.",
         efr="Le front passe en Sultans. Pression +15. Piété en temps de guerre pendant 25 ans.",
         een="The front moves to Sultans. Pressure +15. Piety while at war for 25 years."),
    dict(key="compromise", phases=["sultans", "renewal", "crisis"], who="king", to="coexistence",
         rewards="add_prestige = 300\n\t\toumma_front_bonus_effect = { IND = pressure VALUE = -15 }\n\t\toumma_front_bonus_effect = { IND = prosperity VALUE = 10 }",
         fr="Imposer un compromis", en="Impose a Compromise",
         dfr="Les puissances du front fixent des frontières et des tributs : la guerre cède au commerce.",
         den="The front's powers fix borders and tributes: war gives way to trade.",
         efr="Le front passe en Coexistence. Pression -15. Prospérité +10.",
         een="The front moves to Coexistence. Pressure -15. Prosperity +10."),
    dict(key="conciliation", phases=["coexistence", "renewal"], who="king", to="coexistence",
         rewards="add_piety = 200\n\t\toumma_front_bonus_effect = { IND = cohesion VALUE = 20 }\n\t\tadd_character_modifier = { modifier = oumma_v06_ending_conciliation_modifier years = 25 }",
         fr="Sceller la convivencia", en="Seal the Convivencia",
         dfr="Musulmans, chrétiens et juifs vivent sous les mêmes lois : le front s'apaise durablement.",
         den="Muslims, Christians and Jews live under the same laws: the front settles for good.",
         efr="Le front reste en Coexistence. Cohésion +20. Acceptation culturelle facilitée pendant 25 ans.",
         een="The front stays in Coexistence. Cohesion +20. Easier cultural acceptance for 25 years."),
]

WHO = {
    "caliph": "oumma_is_caliph_trigger = yes",
    "vassal_of_caliph": "highest_held_title_tier >= tier_kingdom\n\t\texists = liege\n\t\tliege = { oumma_is_caliph_trigger = yes }",
    "iranian": "highest_held_title_tier >= tier_kingdom\n\t\tculture = { has_cultural_pillar = heritage_iranian }",
    "king": "highest_held_title_tier >= tier_kingdom",
}


def decisions():
    o = [HEAD, "\n# Les 6 fins des luttes ibérique et perse, devenues fins de front (une fin tous les 50 ans par front).\n\n"]
    for e in ENDINGS:
        k = e["key"]
        phases = " ".join(f"oumma_character_front_in_phase_trigger = {{ PHASE = oumma_phase_{p} }}" for p in e["phases"])
        o.append(f"""oumma_v06_ending_{k}_decision = {{
	picture = {{ reference = "gfx/interface/illustrations/decisions/decision_realm.dds" }}
	decision_group_type = oumma
	sort_order = 80
	ai_check_interval = 120
	is_shown = {{
		has_game_rule = oumma_struggles_merged
		{WHO[e['who']]}
		OR = {{ {phases} }}
	}}
	is_valid = {{
		custom_tooltip = {{
			text = oumma_v06_ending_cooldown_tt
			save_temporary_scope_as = oumma_ending_char
			situation:oumma_situation ?= {{
				NOT = {{
					any_situation_sub_region = {{
						has_variable = oumma_v06_ending_done
						situation_sub_region_has_county = scope:oumma_ending_char.capital_county
					}}
				}}
			}}
		}}
		prestige >= 500
	}}
	is_valid_showing_failures_only = {{
		is_imprisoned = no
		is_capable_adult = yes
		is_at_war = no
	}}
	cost = {{ prestige = 500 }}
	effect = {{
		custom_tooltip = oumma_v06_ending_{k}_decision_effect_tt
		hidden_effect = {{
		oumma_v06_front_ending_effect = {{ PHASE = oumma_phase_{e['to']} }}
		{e['rewards']}
		}}
	}}
	ai_potential = {{ highest_held_title_tier >= tier_kingdom }}
	ai_will_do = {{
		base = 5
		modifier = {{ add = 10 highest_held_title_tier >= tier_empire }}
	}}
}}

""")
        L.add(f"oumma_v06_ending_{k}_decision", e["fr"], e["en"])
        L.add(f"oumma_v06_ending_{k}_decision_desc", e["dfr"], e["den"])
        L.add(f"oumma_v06_ending_{k}_decision_tooltip", e["dfr"], e["den"])
        L.add(f"oumma_v06_ending_{k}_decision_confirm", "Clore la lutte", "End the struggle")
        L.add(f"oumma_v06_ending_{k}_decision_effect_tt", e["efr"], e["een"])
    L.add("oumma_v06_ending_cooldown_tt", "Aucune fin de lutte dans ce front depuis 50 ans",
          "No struggle ending in this front for 50 years")
    return "".join(o)


def modifiers():
    return HEAD + """
oumma_v06_ending_hostility_modifier = {
	icon = martial_positive
	monthly_war_piety_income_add = 1
	ai_war_chance = 0.25
}

oumma_v06_ending_conciliation_modifier = {
	icon = learning_positive
	cultural_acceptance_gain_mult = 0.25
	same_faith_opinion = 5
}
"""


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
    (MOD / "common/decisions/oumma_v06_ending_decisions.txt").write_text("\ufeff" + decisions(), encoding="utf-8")
    (MOD / "common/modifiers/oumma_v06_modifiers.txt").write_text("\ufeff" + modifiers(), encoding="utf-8")
    (MOD / "common/on_action/oumma_v06_on_actions.txt").write_text("\ufeff" + on_actions(), encoding="utf-8")
    L.add("oumma_v06_alignment_supporter_toast", "Vous soutenez le calife", "You support the Caliph")
    L.add("oumma_v06_alignment_detractor_toast", "Vous contestez le calife", "You oppose the Caliph")
    L.add("oumma_v06_ending_hostility_modifier", "Guerre sans fin", "Endless War")
    L.add("oumma_v06_ending_hostility_modifier_desc", "La frontière ne connaît plus la paix.", "The frontier knows no more peace.")
    L.add("oumma_v06_ending_conciliation_modifier", "Convivencia", "Convivencia")
    L.add("oumma_v06_ending_conciliation_modifier_desc", "Les communautés vivent sous les mêmes lois.",
          "The communities live under the same laws.")
    write_loc(L, "oumma_v06_a")


if __name__ == "__main__":
    main()
