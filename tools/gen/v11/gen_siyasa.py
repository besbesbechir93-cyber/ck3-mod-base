"""Politique du royaume, groupes en colère, terres des soldats, chemins des familles, vie des provinces (0.11.0).

Modèles du jeu de base :
- common/laws/03_imperial_policies.txt et common/law_groups/03_imperial_policie_groups.txt : la politique est une loi ;
- common/factions/10_tgp_factions.txt (imperial_policy_faction), events/factions/faction_demands.txt (0221 à 0227),
  common/casus_belli_types/10_tgp_faction_wars.txt (imperial_policy_faction_war) : la faction qui veut en changer ;
- common/house_aspirations/00_admin_house_powers.txt : les chemins des familles.
Le drapeau « imperial_policy » du groupe de lois l'affiche dans la fenêtre du royaume sans toucher à l'interface.
Propre au mod : les trois groupes (hommes de guerre, savants, gouverneurs) et l'iqta donnée à un soldat.

    python3 tools/gen/v11/gen_siyasa.py
"""
import shutil

import gen_great_emir as g
from loc import Loc, write_loc

L = g.L = Loc()
g.HEAD = "\ufeff# FICHIER GÉNÉRÉ par tools/gen/v11/gen_siyasa.py : ne pas modifier à la main.\n"
g.EV = EV = []
g.NS = "oumma_siyasa"
put, ev, ind, op_ = g.put, g.ev, g.ind, g.op_

# clé, groupe content, groupe fâché, modificateur, base IA, bonus IA, noms, sous-titres, effets
LAWS = (
    ("oumma_mazalim_law", "scholars", "army",
     "clergy_opinion = 10\ncharacter_capital_popular_opinion_add = 10\nprosperity_growth_factor = 0.05\nmonthly_income_mult = -0.05\nmen_at_arms_recruitment_cost = 0.15",
     100, "if = {\n\tlimit = { OR = { has_trait = just has_trait = compassionate has_trait = zealous } }\n\tadd = 75\n}\nif = {\n\tlimit = {\n\t\thas_legitimacy = yes\n\t\tlegitimacy_level <= 1\n\t}\n\tadd = 40\n}",
     ("Justice des mazalim", "Justice of the Mazalim"), ("Le souverain entend lui-même les plaintes contre ses officiers", "The ruler personally hears complaints against the officers")),
    ("oumma_ghazw_law", "army", "governors",
     "men_at_arms_maintenance = -0.15\nmen_at_arms_recruitment_cost = -0.15\nmonthly_prestige_gain_mult = 0.1\nprosperity_growth_factor = -0.1\nmonthly_income_mult = -0.05",
     30, "if = {\n\tlimit = { ai_has_warlike_personality = yes }\n\tadd = 50\n}\nif = {\n\tlimit = { is_at_war = yes }\n\tadd = 40\n}",
     ("Guerre aux frontières", "War on the Frontiers"), ("L'or et les hommes vont aux ribats", "Gold and men go to the ribats")),
    ("oumma_tafwid_law", "governors", "scholars",
     "vassal_opinion = 10\nvassal_limit = 10\nvassal_tax_contribution_mult = -0.15\nvassal_levy_contribution_mult = -0.1",
     50, "if = {\n\tlimit = {\n\t\tany_vassal = {\n\t\t\tcount >= 3\n\t\t\tjoined_faction ?= { faction_target = root }\n\t\t}\n\t}\n\tadd = 100\n}",
     ("Pouvoir aux gouverneurs", "Power to the Governors"), ("Chaque province est gouvernée par son émir, qui n'envoie qu'un tribut", "Each province is ruled by its emir, who only sends a tribute")),
    ("oumma_kharaj_law", "none", "governors",
     "monthly_income_mult = 0.1\nvassal_tax_contribution_mult = 0.15\nvassal_opinion = -10\ncharacter_capital_popular_opinion_add = -10",
     30, "if = {\n\tlimit = { gold < 0 }\n\tadd = 200\n}\nif = {\n\tlimit = { has_trait = greedy }\n\tadd = 75\n}",
     ("Rigueur du kharaj", "Rigour of the Kharaj"), ("Chaque champ est mesuré, chaque dette réclamée", "Every field is measured, every debt claimed")),
    ("oumma_barid_law", "none", "army",
     "enemy_hostile_scheme_success_chance_add = -20\nmonthly_control_change_when_below_baseline_add = 0.2\nmonthly_dread = 0.25\nvassal_opinion = -5\nmonthly_income_mult = -0.05",
     30, "if = {\n\tlimit = { has_trait = paranoid }\n\tadd = 150\n}\nif = {\n\tlimit = { intrigue >= high_skill_rating }\n\tadd = 80\n}",
     ("Regards du barid", "Eyes of the Barid"), ("Les relais de poste rapportent tout au souverain", "The post stations report everything to the ruler")),
)
KEYS = [k[0] for k in LAWS]
GROUPS = (("army", ("hommes de guerre", "men of war"), "oumma_ghazw_law"), ("scholars", ("savants et juges", "scholars and judges"), "oumma_mazalim_law"),
          ("governors", ("gouverneurs et émirs", "governors and emirs"), "oumma_tafwid_law"))


def laws():
    put("common/law_groups/oumma_siyasa_law_groups.txt", """
oumma_siyasa_laws = {
	default = oumma_mazalim_law
	cumulative = no
	flag = imperial_policy
	can_have_group = { oumma_siyasa_ruler_trigger = yes }
}
""")
    out = ["\n@siyasa_cooldown = 10\n@siyasa_cost = 500\n"]
    for i, (k, like, hate, mod, base, bonus, name, sub) in enumerate(LAWS):
        out.append(f"""
{k} = {{
	law_group_type = oumma_siyasa_laws
	index = {i}
	flag = {k}

	can_keep = {{ oumma_siyasa_ruler_trigger = yes }}

	can_pass = {{
		custom_tooltip = {{
			text = oumma_siyasa_cooldown_desc
			NOT = {{ has_variable = oumma_siyasa_cooldown }}
		}}
		custom_tooltip = {{
			text = oumma_siyasa_cost_desc
			prestige >= @siyasa_cost
		}}
	}}

	on_pass = {{
		set_variable = {{
			name = oumma_siyasa_cooldown
			years = @siyasa_cooldown
		}}
		oumma_siyasa_{k[6:-4]}_reaction_effect = yes
	}}
{"	should_start_with = { oumma_siyasa_ruler_trigger = yes }" + chr(10) if i == 0 else ""}
	modifier = {{
{ind(mod, 2)}	}}

	pass_cost = {{ prestige = @siyasa_cost }}

	ai_will_do = {{
		value = {base}
{ind(bonus, 2)}	}}
}}
""")
        L.add(k, *name)
        L.add(k + "_subname", *sub)
        L.add(k + "_desc", *sub)
        gn = {a: b for a, b, _ in GROUPS}
        fr = f"$EFFECT_LIST_BULLET$Fâche les {gn[hate][0]}"
        en = f"$EFFECT_LIST_BULLET$Angers the {gn[hate][1]}"
        if like != "none":
            fr = f"$EFFECT_LIST_BULLET$Contente les {gn[like][0]}\\n" + fr
            en = f"$EFFECT_LIST_BULLET$Pleases the {gn[like][1]}\\n" + en
        L.add(k + "_effects", fr, en)
    put("common/laws/oumma_siyasa_laws.txt", "".join(out))
    L.add("oumma_siyasa_laws", "Politique du royaume", "Realm Policies")
    L.add("oumma_siyasa_laws_singular", "Politique du royaume", "Realm Policy")
    # Même date que imperial_policy_laws_cooldown_desc
    again = "[GetCurrentDateWithDiff( GetVarTimeRemaining( GetPlayer.MakeScope, 'oumma_siyasa_cooldown' ) )]"
    L.add("oumma_siyasa_cooldown_desc", f"La politique a changé récemment : nouveau choix possible à partir du {again}", f"The policy was changed recently: it can be changed again after {again}")
    L.add("oumma_siyasa_cost_desc", "Avoir au moins 500 de [prestige|E]", "Have at least 500 [prestige|E]")


def scripts():
    trig = """
# scope = personnage. Souverain musulman indépendant : le Dar, un empire, ou un calife de rang royal.
oumma_siyasa_ruler_trigger = {
	highest_held_title_tier >= tier_kingdom
	is_landed = yes
	is_independent_ruler = yes
	oumma_is_muslim_trigger = yes
	OR = {
		highest_held_title_tier >= tier_empire
		oumma_is_caliph_trigger = yes
	}
}

oumma_siyasa_realm_trigger = {
	top_liege = { oumma_siyasa_ruler_trigger = yes }
}

# Les trois groupes : la charge d'abord, puis la formation.
oumma_siyasa_army_trigger = {
	OR = {
		any_held_title = {
			has_variable = oumma_caliphal_office_career
			var:oumma_caliphal_office_career = flag:command
		}
		has_trait = oumma_faris
		has_trait = oumma_muallim
		has_trait = oumma_ustadh
		has_trait = education_martial
	}
	oumma_siyasa_scholars_trigger = no
}

oumma_siyasa_scholars_trigger = {
	OR = {
		any_held_title = {
			has_variable = oumma_caliphal_office_career
			var:oumma_caliphal_office_career = flag:justice
		}
		has_trait = oumma_faqih
		has_trait = oumma_mujtahid
		has_trait = education_learning
	}
}

oumma_siyasa_governors_trigger = {
	oumma_siyasa_army_trigger = no
	oumma_siyasa_scholars_trigger = no
}

oumma_siyasa_faction_can_create_trigger = {
	oumma_siyasa_realm_trigger = yes
	scope:target = {
		is_independent_ruler = yes
		this = root.liege
	}
}

# scope = titre de comté. Une iqta dont le soldat est encore au service du détenteur.
oumma_iqta_is_valid_trigger = {
	exists = var:oumma_iqta_holder
	exists = holder
	save_temporary_scope_as = iqta_county
	var:oumma_iqta_holder = {
		is_alive = yes
		this != scope:iqta_county.holder
		OR = {
			liege ?= scope:iqta_county.holder
			employer ?= scope:iqta_county.holder
		}
	}
}
"""
    put("common/scripted_triggers/oumma_siyasa_triggers.txt", trig)
    eff = []
    for k, like, hate, *_ in LAWS:
        body = ""
        for grp, mod, n in ((like, "pleased", 20), (hate, "angry", -20)):
            if grp != "none":
                body += f"""	every_vassal = {{
		limit = {{ oumma_siyasa_{grp}_trigger = yes }}
		custom = oumma_siyasa_{grp}_list
		add_opinion = {{
			target = root
			modifier = {mod}_opinion
			opinion = {n}
		}}
	}}
"""
        if like == "scholars" or hate == "scholars":
            body += f"	oumma_v07_change_ulema_effect = {{ VALUE = {10 if like == 'scholars' else -10} }}\n"
        eff.append(f"\noumma_siyasa_{k[6:-4]}_reaction_effect = {{\n{body}	oumma_siyasa_announce_effect = yes\n}}\n")
    eff.append("""
# Le nouveau cap est annoncé aux joueurs du royaume (d'après tgp_imperial_policy_event_effect).
oumma_siyasa_announce_effect = {
	hidden_effect = {
		save_scope_as = siyasa_ruler
		every_player = {
			limit = {
				top_liege = scope:siyasa_ruler
				this != scope:siyasa_ruler
			}
			trigger_event = {
				id = oumma_siyasa.0001
				days = 1
			}
		}
	}
}

# scope = détenteur du comté
oumma_grant_iqta_effect = {
	$COUNTY$ = {
		set_variable = {
			name = oumma_iqta_holder
			value = $SOLDIER$
		}
		set_variable = {
			name = oumma_iqta_since
			value = current_year
		}
		add_county_modifier = oumma_iqta_county_modifier
	}
	$SOLDIER$ = {
		set_variable = {
			name = oumma_iqta_county
			value = $COUNTY$
		}
		add_character_modifier = oumma_iqta_soldier_modifier
	}
}

# scope = titre de comté
oumma_end_iqta_effect = {
	var:oumma_iqta_holder ?= {
		# Un mort n'a plus de variables
		if = {
			limit = { is_alive = yes }
			remove_variable = oumma_iqta_county
			remove_character_modifier = oumma_iqta_soldier_modifier
		}
	}
	remove_variable = oumma_iqta_holder
	remove_variable = oumma_iqta_since
	remove_county_modifier = oumma_iqta_county_modifier
}
""")
    put("common/scripted_effects/oumma_siyasa_effects.txt", "".join(eff))
    for grp, (fr, en), _ in GROUPS:
        L.add(f"oumma_siyasa_{grp}_list", f"Chaque [vassal|E] parmi les {fr}", f"Every [vassal|E] among the {en}")

    mods = (
        ("oumma_iqta_county_modifier", "\ticon = county_modifier_control_mixed\n\turban_tax_mult = -0.4\n\tagricultural_tax_mult = -0.4\n\tcivic_tax_mult = -0.4\n\tlevy_size = 0.75\n\tgarrison_size = 0.25\n\tpopular_opinion_add = -10\n",
         ("Iqta", "Un soldat lève l'impôt de ce comté pour nourrir ses cavaliers."), ("Iqta", "A soldier collects the taxes of this county to feed their riders.")),
        ("oumma_iqta_soldier_modifier", "\ticon = economy_positive\n\tmonthly_income = 0.5\n\tmonthly_prestige = 0.25\n\topinion_of_liege = 15\n",
         ("Revenu d'une iqta", "Ce soldat vit de l'impôt d'un comté."), ("Income of an Iqta", "This soldier lives off the taxes of a county.")),
        ("oumma_siyasa_drought_modifier", "\ticon = county_modifier_prosperity_negative\n\tagricultural_tax_mult = -0.3\n\tprosperity_growth_factor = -0.25\n", ("Mauvaise crue", "L'eau n'est pas venue."), ("Poor Flood", "The water did not come.")),
        ("oumma_siyasa_relief_modifier", "\ticon = county_modifier_opinion_positive\n\tpopular_opinion_add = 20\n", ("Greniers ouverts", "Le souverain a nourri la province."), ("Open Granaries", "The ruler fed the province.")),
        ("oumma_siyasa_flight_modifier", "\ticon = county_modifier_prosperity_negative\n\tagricultural_tax_mult = -0.2\n\tprosperity_growth_factor = -0.15\n\tpopular_opinion_add = -10\n", ("Villages désertés", "Les paysans ont fui l'impôt."), ("Deserted Villages", "The peasants fled the tax.")),
        ("oumma_siyasa_road_modifier", "\ticon = county_modifier_corruption_negative\n\turban_tax_mult = -0.2\n\ttravel_danger = 15\n", ("Routes coupées", "Les tribus rançonnent les caravanes."), ("Cut Roads", "The tribes hold caravans to ransom.")),
        ("oumma_siyasa_preacher_modifier", "\ticon = county_modifier_opinion_negative\n\tpopular_opinion_add = -20\n\tcontrol_baseline_add = -10\n", ("Prêcheur de révolte", "Il annonce un imam caché et la fin de l'impôt."), ("Preacher of Revolt", "They announce a hidden imam and the end of taxes.")),
        ("oumma_siyasa_debased_modifier", "\ticon = economy_negative\n\tmonthly_income_mult = -0.05\n\tcharacter_capital_popular_opinion_add = -10\n", ("Monnaie affaiblie", "Les changeurs pèsent chaque dinar."), ("Debased Coinage", "Money changers weigh every dinar.")),
    )
    put("common/modifiers/oumma_siyasa_modifiers.txt", "".join(f"\n{k} = {{\n{b}}}\n" for k, b, _, _ in mods))
    for k, _, fr, en in mods:
        L.add(k, fr[0], en[0])
        L.add(k + "_desc", fr[1], en[1])


def faction():
    mods = "\noumma_siyasa_faction_modifiers = {\n"
    for grp, _, law in GROUPS:
        angry = [k for k, _, h, *_ in LAWS if h == grp]
        mods += f"""	modifier = {{
		desc = "FACTION_REASON_OUMMA_SIYASA"
		add = 15
		oumma_siyasa_{grp}_trigger = yes
		$FACTION_TARGET$ = {{ NOT = {{ has_realm_law = {law} }} }}
	}}
	modifier = {{
		desc = "FACTION_REASON_OUMMA_ANGRY"
		add = 20
		oumma_siyasa_{grp}_trigger = yes
		$FACTION_TARGET$ = {{ OR = {{ {' '.join('has_realm_law = ' + a for a in angry)} }} }}
	}}
	modifier = {{
		desc = "FACTION_REASON_OUMMA_CONTENT"
		add = -50
		oumma_siyasa_{grp}_trigger = yes
		$FACTION_TARGET$ = {{ has_realm_law = {law} }}
	}}
"""
    put("common/scripted_modifiers/oumma_siyasa_modifiers.txt", mods + "}\n")
    common = """		common_faction_modifiers = {
			FACTION_TARGET = %s
			OPINION_MULTIPLIER = -1
			MAX_OPINION = 0
			POWER = %s
			THRESHOLD = %s
		}
		oumma_siyasa_faction_modifiers = { FACTION_TARGET = %s }
"""
    put("common/factions/oumma_siyasa_factions.txt", """
# D'après imperial_policy_faction : un groupe mécontent veut une autre politique.
oumma_siyasa_faction = {
	casus_belli = oumma_siyasa_faction_war
	desc = oumma_siyasa_faction_desc
	short_effect_desc = oumma_siyasa_faction_short_effect_desc
	sort_order = 4

	is_shown = { oumma_siyasa_realm_trigger = yes }

	discontent_progress = {
		base = 0
		common_discontent_progress_modifier = yes
	}

	power_threshold = {
		base = 80
		modifier = {
			add = 20
			faction_target = { has_perk = hard_rule_perk }
			desc = "FACTION_POWER_HARD_RULE"
		}
		dynamic_power_threshold_scripted_modifier = {
			FACTION_TYPE1 = claimant_faction
			FACTION_TYPE2 = independence_faction
			FACTION_TYPE3 = liberty_faction
		}
	}

	demand = {
		save_scope_as = faction
		faction_leader = { save_scope_as = faction_leader }
		faction_target = { save_scope_as = faction_target }
		every_faction_member = {
			limit = {
				is_ai = no
				this != scope:faction.faction_leader
			}
			trigger_event = oumma_siyasa.0014
		}
		faction_target = {
			trigger_event = {
				id = oumma_siyasa.0010
				days = 5
			}
		}
	}

	ai_demand_chance = {
		base = 0
		compare_modifier = {
			value = faction_power
			multiplier = 0.375
		}
		compare_modifier = {
			trigger = { faction_power > 110 }
			value = faction_power
			multiplier = 0.75
		}
		modifier = {
			add = -75
			faction_target = {
				any_war_enemy = {
					NOT = { target_is_liege_or_above = root.faction_target }
				}
			}
		}
	}

	is_valid = {
		faction_target ?= { oumma_siyasa_ruler_trigger = yes }
	}

	is_character_valid = {
		common_character_validity_trigger = { FACTION_TARGET = scope:faction.faction_target }
		has_valid_faction_members_trigger = yes
	}

	can_character_create_ui = {
		base_faction_trigger = { FACTION_TYPE = oumma_siyasa_faction }
		common_can_character_create_trigger = { FACTION_TARGET = scope:target }
		oumma_siyasa_faction_can_create_trigger = yes
	}

	can_character_create = {
		common_can_character_create_trigger = { FACTION_TARGET = scope:target }
		oumma_siyasa_faction_can_create_trigger = yes
	}

	can_character_join = {
		common_can_character_join_trigger = { FACTION_TARGET = scope:faction.faction_target }
		oumma_siyasa_realm_trigger = yes
	}

	can_character_become_leader = { can_become_leader_of_faction_trigger = yes }

	ai_create_score = {
		base = 0
		common_create_faction_blockers = {
			FACTION_TARGET = scope:target
			FLAG = recent_oumma_siyasa_faction_war
		}
""" + common % ("scope:target", "0", "80", "scope:target") + """	}

	ai_join_score = {
		base = 0
		common_join_faction_blockers = { FACTION_TARGET = scope:faction.faction_target }
""" + common % ("scope:faction.faction_target", "scope:faction.faction_power", "scope:faction.faction_power_threshold", "scope:faction.faction_target") + """		# On suit d'abord les siens
		modifier = {
			desc = "FACTION_REASON_OUMMA_SAME_GROUP"
			add = 15
			OR = {
				AND = {
					oumma_siyasa_army_trigger = yes
					scope:faction.faction_leader ?= { oumma_siyasa_army_trigger = yes }
				}
				AND = {
					oumma_siyasa_scholars_trigger = yes
					scope:faction.faction_leader ?= { oumma_siyasa_scholars_trigger = yes }
				}
				AND = {
					oumma_siyasa_governors_trigger = yes
					scope:faction.faction_leader ?= { oumma_siyasa_governors_trigger = yes }
				}
			}
		}
	}

	county_allow_join = no
	county_allow_create = no
}
""")
    for a in ("", "_small"):
        pass
    d = g.MOD / "gfx/interface/icons/faction_type"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE / "gfx/interface/icons/faction_type/imperial_policy_faction.dds", d / "oumma_siyasa_faction.dds")

    truce = """				add_truce_both_ways = {
					character = scope:defender
					days = 1825
					war = root.war
					result = %s
				}
"""
    put("common/casus_belli_types/oumma_siyasa_casus_belli.txt", """
# D'après imperial_policy_faction_war
oumma_siyasa_faction_war = {
	icon = dissolution_war
	group = civil_war
	ai_only_against_liege = yes
	allow_hostages = no
	allowed_for_character = {
		scope:attacker = { is_leading_faction_type = oumma_siyasa_faction }
	}
	allowed_against_character = {
		scope:attacker = { liege = scope:defender }
	}
	target_de_jure_regions_above = yes
	target_top_liege_if_outside_realm = no

	valid_to_start = { }
	on_declaration = { }

	on_victory_desc = { desc = oumma_siyasa_war_victory_desc }
	on_victory = {
		on_victory_faction_war_effect = yes
		scope:attacker = { accolade_attacker_war_end_glory_gain_med_effect = yes }
		scope:defender = {
			add_prestige = -500
			add_character_flag = {
				flag = recent_oumma_siyasa_faction_war
				years = liberty_war_victory_cooldown
			}
		}
		scope:attacker = {
			custom_tooltip = oumma_siyasa_choose_policy_tt
			trigger_event = {
				id = oumma_siyasa.0015
				days = 1
			}
		}
		hidden_effect = {
			scope:attacker = {
""" + truce % "victory" + """				joined_faction ?= {
					save_scope_as = saved_faction
					add_faction_discontent = -200
					every_faction_member = {
						if = {
							limit = { exists = scope:attacker.joined_faction }
							leave_faction_with_cooldown_effect = {
								FACTION = scope:attacker.joined_faction
								YEARS = liberty_war_victory_cooldown
							}
						}
						else = {
							add_faction_cooldown_effect = { YEARS = liberty_war_victory_cooldown }
						}
					}
				}
				scope:saved_faction ?= { destroy_faction = yes }
			}
		}
	}

	on_white_peace_desc = { desc = oumma_siyasa_war_white_peace_desc }
	on_white_peace = {
		on_white_peace_faction_war_effect = yes
		scope:defender = {
			add_character_flag = {
				flag = recent_oumma_siyasa_faction_war
				years = faction_war_white_peace_cooldown
			}
		}
	}

	on_defeat_desc = { desc = oumma_siyasa_war_defeat_desc }
	on_defeat = {
		on_defeat_faction_war_effect = yes
		scope:defender = {
			add_character_flag = {
				flag = recent_oumma_siyasa_faction_war
				years = faction_war_defeat_cooldown
			}
			add_dread = medium_dread_gain
		}
	}

	on_invalidated_desc = msg_invalidate_war_title
	check_attacker_inheritance_validity = no
	on_primary_attacker_death = inherit_faction
	on_primary_defender_death = inherit
	transfer_behavior = transfer
	attacker_allies_inherit = no
	defender_allies_inherit = yes
	war_name = "OUMMA_SIYASA_WAR_NAME"
	interface_priority = 80
	use_de_jure_wargoal_only = yes
	attacker_wargoal_percentage = 0.8
	max_attacker_score_from_battles = 100
	max_defender_score_from_battles = 50
	max_defender_score_from_occupation = 150
	max_attacker_score_from_occupation = 150
	max_ai_diplo_distance_to_title = 500
}
""")
    for k, fr, en in (
        ("oumma_siyasa_faction_name", "Mécontents", "Malcontent"),
        ("oumma_siyasa_faction", "Faction des mécontents", "Malcontent Faction"),
        ("oumma_siyasa_faction_desc", "Hommes de guerre, savants ou gouverneurs : ce groupe veut une autre politique du royaume.\\n\\n#S Ultimatum#!\\nLe chef de la faction choisira la nouvelle politique.",
         "Men of war, scholars or governors: this group wants another realm policy.\\n\\n#S Ultimatum#!\\nThe Faction Leader will choose the new policy."),
        ("oumma_siyasa_faction_short_effect_desc", "Veut changer la politique du royaume", "Wants to change the realm policy"),
        ("oumma_siyasa_faction_against_interaction", "Créer une faction des mécontents", "Start Malcontent Faction"),
        ("oumma_siyasa_faction_against_interaction_desc", "Fonder une faction des mécontents contre [secondary_actor.GetShortUINameNoTooltip]", "Found a malcontent faction against [secondary_actor.GetShortUINameNoTooltip]"),
        ("oumma_siyasa_faction_war", "Révolte des mécontents", "Revolt of the Malcontents"),
        ("OUMMA_SIYASA_WAR_NAME", "Révolte des mécontents", "Revolt of the Malcontents"),
        ("oumma_siyasa_war_victory_desc", "[attacker.GetShortUIName|U] choisit la nouvelle politique du royaume", "[attacker.GetShortUIName|U] chooses the new realm policy"),
        ("oumma_siyasa_war_white_peace_desc", "[defender.GetShortUIName|U] garde sa politique et obtient une trêve avec les révoltés", "[defender.GetShortUIName|U] keeps the policy and gets a truce with the rebels"),
        ("oumma_siyasa_war_defeat_desc", "[defender.GetShortUIName|U] garde sa politique et emprisonne les révoltés", "[defender.GetShortUIName|U] keeps the policy and imprisons the rebels"),
        ("oumma_siyasa_choose_policy_tt", "Le chef de la faction choisit la nouvelle politique du royaume", "The Faction Leader chooses the new realm policy"),
        ("FACTION_REASON_OUMMA_SIYASA", "Veut une autre politique : $VALUE|0+=$", "Wants another policy: $VALUE|0+=$"),
        ("FACTION_REASON_OUMMA_ANGRY", "En colère contre la politique du royaume : $VALUE|0+=$", "Angry at the realm policy: $VALUE|0+=$"),
        ("FACTION_REASON_OUMMA_CONTENT", "Content de la politique du royaume : $VALUE|0+=$", "Content with the realm policy: $VALUE|0+=$"),
        ("FACTION_REASON_OUMMA_SAME_GROUP", "Le chef est des siens : $VALUE|0+=$", "The leader is one of their own: $VALUE|0+=$"),
    ):
        L.add(k, fr, en)


def letter(n, sender, title, desc, options, trigger=None, immediate=None):
    k = f"oumma_siyasa.{n:04d}"
    L.add(k + ".t", *title)
    L.add(k + ".desc", *desc)
    s = f"{k} = {{\n\ttype = letter_event\n\tsender = scope:{sender}\n\topening = {{ desc = {k}.t }}\n\tdesc = {k}.desc\n"
    if trigger:
        s += f"\ttrigger = {{\n{ind(trigger, 2)}\t}}\n"
    if immediate:
        s += f"\timmediate = {{\n{ind(immediate, 2)}\t}}\n"
    for i, (txt, body) in enumerate(options):
        L.add(f"{k}.{chr(97 + i)}", *txt)
        s += f"\toption = {{\n\t\tname = {k}.{chr(97 + i)}\n{ind(body, 2) if body else ''}\t}}\n"
    EV.append(s + "}\n\n")


LEG = "if = {{\n\tlimit = {{ has_legitimacy = yes }}\n\tadd_legitimacy = {}\n}}\n"
ULEMA = "oumma_v07_change_ulema_effect = {{ VALUE = {} }}\n"


def cmod(cty, mod, y):
    return f"{cty} = {{ add_county_modifier = {{ modifier = {mod} years = {y} }} }}\n"


def duel(skill, k, ok, ko, tgt="value = decent_skill_rating"):
    return (f"duel = {{\n\tskill = {skill}\n\t{tgt}\n\t50 = {{\n\t\tcompare_modifier = {{ value = scope:duel_value multiplier = 3.5 min = -49 }}\n\t\tdesc = {k}.success\n{ind(ok, 2)}\t}}\n"
            f"\t50 = {{\n\t\tcompare_modifier = {{ value = scope:duel_value multiplier = -3.5 min = -49 }}\n\t\tdesc = {k}.failure\n{ind(ko, 2)}\t}}\n}}\n")


def events():
    # Annonce (d'après tgp_japan_general.9300)
    k = "oumma_siyasa.0001"
    L.add(k + ".t", "Une nouvelle politique", "A New Policy")
    for law, *_, name, sub in LAWS:
        L.add(f"{k}.{law}", f"Un héraut lit la lettre devant la grande mosquée. [siyasa_ruler.GetTitledFirstName|U] change de cap : « {sub[0]}. » Autour de moi, certains sourient, d'autres comptent leurs pertes.",
              f"A herald reads the letter before the great mosque. [siyasa_ruler.GetTitledFirstName|U] changes course: \"{sub[1]}.\" Around me, some smile, others count their losses.")
    L.add(k + ".a", "Nous nous en souviendrons.", "We will remember this.")
    EV.append(f"{k} = {{\n\ttype = character_event\n\ttitle = {k}.t\n\tdesc = {{\n\t\tfirst_valid = {{\n" + "".join(
        f"\t\t\ttriggered_desc = {{\n\t\t\t\ttrigger = {{ scope:siyasa_ruler = {{ has_realm_law = {law} }} }}\n\t\t\t\tdesc = {k}.{law}\n\t\t\t}}\n" for law in KEYS)
        + f"\t\t}}\n\t}}\n\ttheme = crown\n\toverride_background = {{ reference = throne_room }}\n\tleft_portrait = {{\n\t\tcharacter = scope:siyasa_ruler\n\t\tanimation = writing\n\t}}\n\toption = {{ name = {k}.a }}\n}}\n\n")

    # Ultimatum (d'après faction_demand.0221 à 0227)
    letter(10, "faction_leader", ("L'ultimatum des mécontents", "The Malcontents' Ultimatum"),
           ("Nous avons servi, payé et attendu. Votre politique ruine ceux qui portent ce royaume. Changez-la, ou nous la changerons.",
            "We have served, paid and waited. Your policy ruins those who carry this realm. Change it, or we will."),
           [(("Qu'ils choisissent, alors.", "Let them choose, then."),
             """trigger_event = { on_action = on_faction_demand_accepted }
add_dread = medium_dread_loss
faction_accept_demand_legitimacy_effect = yes
add_prestige = -200
add_character_flag = {
	flag = recent_oumma_siyasa_faction_war
	years = 10
}
scope:faction_leader = {
	custom_tooltip = oumma_siyasa_choose_policy_tt
	trigger_event = {
		id = oumma_siyasa.0015
		days = 1
	}
}
scope:faction = { destroy_faction = yes }
ai_chance = {
	base = 10
	modifier = {
		add = 90
		scope:faction = { faction_power >= 100 }
	}
	modifier = {
		add = 100
		scope:faction = { faction_power >= 150 }
	}
	modifier = {
		add = 50
		any_character_war = {
			is_war_leader = root
			is_defender = root
		}
	}
	modifier = {
		add = 10000
		scope:faction_leader = { is_yes_men_enabled = yes }
	}
}"""),
            (("Je ne négocie pas avec des rebelles.", "I do not bargain with rebels."),
             """trigger_event = { on_action = on_faction_demand_rejected }
show_as_tooltip = {
	scope:faction = { custom_tooltip = faction_starts_war.tt.replacement }
}
scope:faction_leader = {
	trigger_event = {
		id = oumma_siyasa.0012
		days = 1
	}
}
ai_chance = {
	base = 100
	ai_value_modifier = { ai_boldness = 4.0 }
	modifier = {
		add = 100
		scope:faction = { faction_power < 60 }
	}
	modifier = {
		add = 10000
		scope:faction_leader = { is_no_men_enabled = yes }
	}
}""")],
           trigger="exists = scope:faction", immediate="save_scope_as = faction_target")
    letter(12, "faction_target", ("Ultimatum refusé", "Ultimatum Refused"), ("Un royaume n'a qu'un maître. Rentrez chez vous tant que la route est libre.", "A realm has only one master. Go home while the road is open."),
           [(("Aux armes !", "To arms!"), "scope:faction = {\n\tfaction_start_war = {}\n\tevery_faction_member = {\n\t\tlimit = { this != scope:faction.faction_leader }\n\t\ttrigger_event = oumma_siyasa.0013\n\t}\n}")],
           trigger="exists = scope:faction")
    letter(13, "faction_target", ("Ultimatum refusé", "Ultimatum Refused"), ("Un royaume n'a qu'un maître. Rentrez chez vous tant que la route est libre.", "A realm has only one master. Go home while the road is open."),
           [(("Aux armes !", "To arms!"), "")])
    letter(14, "faction_leader", ("L'heure est venue", "The Hour Has Come"), ("Notre lettre part ce matin pour la capitale. Qu'on ferre les chevaux, au cas où la réponse serait mauvaise.", "Our letter leaves for the capital this morning. Shoe the horses, in case the answer is a poor one."),
           [(("Ensemble.", "Together."), "")])
    EV.append("""oumma_siyasa.0015 = {
	type = character_event
	title = oumma_siyasa.0015.t
	desc = oumma_siyasa.0015.desc
	theme = crown
	override_background = { reference = study }
	left_portrait = {
		character = root
		animation = war_over_win
	}
	right_portrait = {
		character = scope:siyasa_ruler
		animation = disapproval
	}
	trigger = { oumma_siyasa_realm_trigger = yes }
	immediate = { top_liege = { save_scope_as = siyasa_ruler } }
""" + "".join(f"""	option = {{
		name = oumma_siyasa.0015.{law}
		trigger = {{ scope:siyasa_ruler = {{ NOT = {{ has_realm_law = {law} }} }} }}
		scope:siyasa_ruler = {{ add_realm_law = {law} }}
		ai_chance = {{
			base = 5
{"".join(f'''			modifier = {{
				add = 100
				oumma_siyasa_{grp}_trigger = yes
			}}
''' for grp, _, w in GROUPS if w == law)}		}}
	}}
""" for law in KEYS) + "}\n\n")
    L.add("oumma_siyasa.0015.t", "Dicter la politique", "Dictating the Policy")
    L.add("oumma_siyasa.0015.desc", "Le sceau est sur la table, la cire est chaude, et [siyasa_ruler.GetFirstName] regarde ailleurs. C'est à moi de dicter.", "The seal is on the table, the wax is hot, and [siyasa_ruler.GetFirstName] looks away. It is for me to dictate.")
    for law, *_, name, sub in LAWS:
        L.add("oumma_siyasa.0015." + law, name[0] + ".", name[1] + ".")

    RUL = "oumma_siyasa_ruler_trigger = yes\nis_available_adult = yes\n"
    VAS = ("random_vassal = {\n\tlimit = {\n\t\tis_adult = yes\n\t\tis_landed = yes\n\t\thighest_held_title_tier >= tier_county\n\t\tis_imprisoned = no\n\t}\n\tweight = {\n\t\tbase = 1\n\t\tmodifier = {\n\t\t\tadd = 5\n\t\t\tis_powerful_vassal = yes\n\t\t}\n\t}\n\tsave_scope_as = emir\n}\n")
    HAS = "any_vassal = {\n\tis_adult = yes\n\tis_landed = yes\n\thighest_held_title_tier >= tier_county\n\tis_imprisoned = no\n}\n"
    CTY = "random_sub_realm_county = {\n\tlimit = { NOT = { this = root.capital_county } }\n\tsave_scope_as = county\n}\n"
    HASC = "any_sub_realm_county = {\n\tcount >= 5\n}\n"

    def law(k):
        return f"has_realm_law = {k}\n"

    # Les politiques vécues
    ev(100, ("La plainte d'une veuve", "A Widow's Complaint"),
       ("La séance des mazalim est ouverte à tous. Une veuve en sort un acte froissé : [emir.GetTitledFirstName|U] a pris son verger. L'émir est assis à trois pas, et il me regarde.",
        "The mazalim session is open to all. A widow produces a crumpled deed: [emir.GetTitledFirstName|U] took her orchard. The emir sits three steps away, watching me."),
       ("root", "thinking"), [
           (("Rendez-lui son verger. Ici, maintenant.", "Give back the orchard. Here, now."), op_("emir", "angry", -30) + ULEMA.format(5) + LEG.format("minor_legitimacy_gain"), 60, "ai_value_modifier = { ai_honor = 1 }"),
           (("Que le cadi entende les deux parties.", "Let the qadi hear both sides."), duel("learning", "oumma_siyasa.0100", ULEMA.format(5) + "add_piety = medium_piety_gain", ULEMA.format(-5) + op_("emir", "annoyed", -15)), 50),
           (("L'émir m'est plus utile que le verger.", "The emir is more useful to me than an orchard."), op_("emir", "grateful", 25) + ULEMA.format(-10) + "add_piety = medium_piety_loss\nstress_and_fulfillment_impact = { just = medium_stress_impact_gain }\n", 20, "ai_value_modifier = { ai_honor = -1 }"),
       ], right=("scope:emir", "personality_cynical"), cooldown=8, trigger=RUL + law("oumma_mazalim_law") + HAS, immediate=VAS)
    L.add("oumma_siyasa.0100.success", "Le jugement est clair et tous l'acceptent", "The ruling is clear and all accept it")
    L.add("oumma_siyasa.0100.failure", "La séance tourne à la dispute", "The session turns into a quarrel")
    ev(101, ("Lettre d'un ribat", "Letter from a Ribat"),
       ("« Nous veillons sur votre frontière avec des lances rouillées et des chevaux maigres. » Les volontaires de [county.GetName] demandent des armes, et la permission de s'en servir.",
        "\"We watch over your frontier with rusty lances and lean horses.\" The volunteers of [county.GetName] ask for arms, and leave to use them."),
       ("root", "marshal"), [
           (("Envoyez des armes et des montures.", "Send arms and mounts."), "remove_short_term_gold = medium_gold_value\nadd_piety = major_piety_gain\nadd_martial_lifestyle_xp = 500\n", 50, "modifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
           (("Qu'ils prennent leur part chez l'ennemi.", "Let them take their share from the enemy."), "add_gold = minor_gold_value\nadd_prestige = medium_prestige_gain\n" + cmod("scope:county", "oumma_siyasa_road_modifier", 5), 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Qu'ils prient, et qu'ils attendent.", "Let them pray, and wait."), "add_piety = medium_piety_loss\n", 20),
       ], theme="war", bg="army_camp", cooldown=8, trigger=RUL + law("oumma_ghazw_law") + HASC, immediate=CTY)
    ev(102, ("Le tribut n'arrive pas", "The Tribute Does Not Come"),
       ("[emir.GetTitledFirstName|U] envoie des étoffes, un faucon et de longues excuses. Pas une pièce. En déléguant ma province, lui ai-je aussi donné mon trésor ?",
        "[emir.GetTitledFirstName|U] sends cloth, a falcon and long excuses. Not one coin. In delegating my province, did I also give away my treasury?"),
       ("root", "disapproval"), [
           (("Mon envoyé partira avec cent cavaliers.", "My envoy will ride with a hundred horsemen."),
            duel("martial", "oumma_siyasa.0102", "add_gold = medium_gold_value\nadd_dread = minor_dread_gain", "add_prestige = medium_prestige_loss\n" + op_("emir", "angry", -25), "target = scope:emir"), 50, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Gardez l'argent, donnez-moi vos hommes.", "Keep the money, give me your men."), "add_prestige = minor_prestige_gain\nscope:emir = { add_opinion = { target = root modifier = grateful_opinion opinion = 20 } }\n", 30),
           (("Le faucon est beau.", "It is a fine falcon."), op_("emir", "pleased", 20) + LEG.format("minor_legitimacy_loss"), 30),
       ], right=("scope:emir", "dismissal"), theme="stewardship", bg="council_chamber", cooldown=8, trigger=RUL + law("oumma_tafwid_law") + HAS, immediate=VAS)
    L.add("oumma_siyasa.0102.success", "Le tribut arrive avant la lune nouvelle", "The tribute arrives before the new moon")
    L.add("oumma_siyasa.0102.failure", "Ses portes restent fermées", "The gates stay closed")
    ev(103, ("Des villages vides", "Empty Villages"),
       ("Mes arpenteurs rentrent de [county.GetName] avec des registres blancs. Les maisons sont vides, les puits comblés. Les gens sont partis la nuit, avant l'impôt.",
        "My surveyors return from [county.GetName] with blank registers. The houses are empty, the wells filled in. The people left by night, before the tax."),
       ("root", "stress"), [
           (("Effacez leurs dettes. Qu'ils reviennent.", "Wipe out their debts. Let them return."), "remove_short_term_gold = minor_gold_value\n" + cmod("scope:county", "oumma_siyasa_relief_modifier", 5), 50, "ai_value_modifier = { ai_compassion = 1 }"),
           (("Ramenez-les, enchaînés s'il le faut.", "Bring them back, in chains if need be."), "add_gold = minor_gold_value\nadd_dread = medium_dread_gain\n" + cmod("scope:county", "oumma_siyasa_flight_modifier", 10) + "stress_and_fulfillment_impact = { compassionate = medium_stress_impact_gain }\n", 30, "ai_value_modifier = { ai_compassion = -1 }"),
           (("Que leurs voisins paient pour eux.", "Let their neighbours pay for them."), "add_gold = medium_gold_value\n" + cmod("scope:county", "oumma_siyasa_flight_modifier", 5) + ULEMA.format(-5), 30, "ai_value_modifier = { ai_greed = 1 }"),
       ], theme="stewardship", bg="study", cooldown=8, trigger=RUL + law("oumma_kharaj_law") + HASC, immediate=CTY)
    ev(104, ("Un pigeon, à l'aube", "A Pigeon at Dawn"),
       ("Le maître du barid déplie un papier pas plus grand qu'un ongle. [emir.GetTitledFirstName|U] a parlé de moi, au dîner, devant de mauvais témoins. Mot pour mot.",
        "The master of the barid unfolds a paper no larger than a fingernail. [emir.GetTitledFirstName|U] spoke of me at dinner, before the wrong witnesses. Word for word."),
       ("root", "paranoia"), [
           (("Gardez ce papier. Il servira.", "Keep this paper. It will be of use."), "add_hook = { type = weak_blackmail_hook_no_secret target = scope:emir }\n", 60, "", "NOT = { has_hook = scope:emir }"),
           (("Invitez-le, et lisez-le devant lui.", "Invite the emir, and read it aloud."), "add_dread = major_dread_gain\n" + op_("emir", "fear", 0).replace("add_opinion = { target = root modifier = fear_opinion opinion = 0 }", "add_stress = major_stress_gain") + op_("emir", "angry", -20), 30, "ai_value_modifier = { ai_compassion = -0.5 }"),
           (("Un dîner n'est pas un complot.", "A dinner is not a plot."), "add_stress = minor_stress_loss\n" + op_("emir", "pleased", 10), 30),
       ], right=("scope:emir", "worry"), theme="intrigue", bg="study", cooldown=6, trigger=RUL + law("oumma_barid_law") + HAS, immediate=VAS)

    # Problèmes des provinces, quelle que soit la politique
    ev(110, ("La crue manque", "The Flood Fails"),
       ("On m'apporte une poignée de terre de [county.GetName]. Elle coule entre mes doigts comme du sable. Au marché, le prix du pain a doublé en dix jours.",
        "I am brought a handful of soil from [county.GetName]. It runs through my fingers like sand. In the market, the price of bread has doubled in ten days."),
       ("root", "worry"), [
           (("Ouvrez les greniers.", "Open the granaries."), "remove_short_term_gold = medium_gold_value\nadd_piety = medium_piety_gain\n" + cmod("scope:county", "oumma_siyasa_relief_modifier", 10), 50, "modifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
           (("Fixez le prix du pain, et punissez les accapareurs.", "Fix the price of bread, and punish the hoarders."), duel("stewardship", "oumma_siyasa.0110", "add_prestige = medium_prestige_gain", cmod("scope:county", "oumma_siyasa_drought_modifier", 5)), 50),
           (("Prions pour la pluie.", "Let us pray for rain."), "add_piety = minor_piety_gain\n" + cmod("scope:county", "oumma_siyasa_drought_modifier", 5), 30, "ai_value_modifier = { ai_zeal = 0.5 }"),
       ], theme="realm", bg="market", cooldown=12, trigger=RUL + HASC, immediate=CTY)
    L.add("oumma_siyasa.0110.success", "Le pain revient sur les étals", "Bread returns to the stalls")
    L.add("oumma_siyasa.0110.failure", "Les marchands cachent leur grain", "The merchants hide their grain")
    ev(111, ("Les tribus tiennent la route", "The Tribes Hold the Road"),
       ("Trois caravanes n'ont pas atteint [county.GetName]. Les chefs bédouins ne demandent pas la guerre : ils demandent un droit de passage, comme au temps de leurs grands-pères.",
        "Three caravans never reached [county.GetName]. The Bedouin chiefs do not ask for war: they ask for a toll, as in their grandfathers' time."),
       ("root", "thinking"), [
           (("Payez, et confiez-leur la garde de la route.", "Pay, and entrust them with guarding the road."), "remove_short_term_gold = minor_gold_value\nadd_diplomacy_lifestyle_xp = 500\n", 50),
           (("La cavalerie, avant l'été.", "The cavalry, before summer."), duel("martial", "oumma_siyasa.0111", "add_prestige = medium_prestige_gain\nadd_dread = minor_dread_gain", "add_prestige = medium_prestige_loss\n" + cmod("scope:county", "oumma_siyasa_road_modifier", 10)), 50, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Les marchands trouveront un autre chemin.", "The merchants will find another way."), cmod("scope:county", "oumma_siyasa_road_modifier", 5), 20),
       ], theme="realm", bg="market", cooldown=12, trigger=RUL + HASC, immediate=CTY)
    L.add("oumma_siyasa.0111.success", "La route est libre avant l'été", "The road is open before summer")
    L.add("oumma_siyasa.0111.failure", "Vos cavaliers poursuivent des mirages", "Your riders chase mirages")
    ev(112, ("L'homme au manteau rapiécé", "The One in the Patched Cloak"),
       ("À [county.GetName], un tisserand prêche la nuit. Il promet un imam caché, la terre pour tous et la fin de l'impôt. Les artisans lui versent déjà un dirham chacun.",
        "In [county.GetName], a weaver preaches by night: a hidden imam, land for all and an end to taxes. The craftsmen already pay a dirham each."),
       ("root", "disapproval"), [
           (("Envoyez mes savants débattre avec lui.", "Send my scholars to debate."), duel("learning", "oumma_siyasa.0112", ULEMA.format(10) + "add_piety = medium_piety_gain", cmod("scope:county", "oumma_siyasa_preacher_modifier", 10)), 50, "ai_value_modifier = { ai_honor = 0.5 }"),
           (("Qu'on l'arrête avant l'aube.", "Make the arrest before dawn."), "add_dread = medium_dread_gain\n" + "random = {\n\tchance = 50\n" + ind(cmod("scope:county", "oumma_siyasa_preacher_modifier", 5), 1) + "}\n", 40, "ai_value_modifier = { ai_compassion = -0.5 }"),
           (("Baissez l'impôt, et on ne l'écoutera plus.", "Lower the tax, and nobody will listen."), "remove_short_term_gold = medium_gold_value\n" + cmod("scope:county", "oumma_siyasa_relief_modifier", 10), 30, "", "short_term_gold >= medium_gold_value"),
       ], theme="faith", bg="corridor_night", cooldown=15, trigger=RUL + HASC, immediate=CTY)
    L.add("oumma_siyasa.0112.success", "Ses disciples baissent les yeux", "The disciples lower their eyes")
    L.add("oumma_siyasa.0112.failure", "La foule prend son parti", "The crowd takes the weaver's side")
    ev(113, ("Un dinar trop léger", "A Dinar Too Light"),
       ("Le maître de la monnaie pose deux pièces sur ma table : même sceau, même année. L'une sonne clair. L'autre, non. « Avec un peu de cuivre, dit-il, votre trésor durerait plus longtemps. »",
        "The master of the mint lays two coins on my table: same seal, same year. One rings clear. The other does not. \"With a little copper,\" comes the advice, \"your treasury would last longer.\""),
       ("root", "personality_greedy"), [
           (("Mon nom est sur cette pièce. Elle sera pure.", "My name is on this coin. It will be pure."), "remove_short_term_gold = minor_gold_value\n" + LEG.format("minor_legitimacy_gain"), 60, "ai_value_modifier = { ai_honor = 1 }"),
           (("Un peu de cuivre, alors.", "A little copper, then."), "add_gold = major_gold_value\nadd_character_modifier = { modifier = oumma_siyasa_debased_modifier years = 10 }\n" + ULEMA.format(-5), 30, "ai_value_modifier = { ai_greed = 1 ai_honor = -0.5 }\nmodifier = { add = 50 gold < 0 }"),
       ], theme="stewardship", bg="study", cooldown=20, trigger=RUL)

    # L'iqta : elle nourrit l'armée, puis elle devient une famille.
    IQ = "scope:iqta ?= {\n\toumma_iqta_is_valid_trigger = yes\n\tholder = root\n}\n"
    ev(200, ("La mort d'un muqta'", "Death of a Muqta'"),
       ("Le soldat qui tenait [iqta.GetName] n'est plus à mon service. Ses cavaliers attendent devant le bureau de l'armée. Une iqta n'est pas un héritage, dit la règle. Mais ses fils sont là, et ils sont armés.",
        "The soldier who held [iqta.GetName] is no longer in my service. The riders wait before the army bureau. An iqta is not an inheritance, says the rule. But the sons are here, and they are armed."),
       ("root", "thinking"), [
           (("La règle est la règle. La terre revient au trésor.", "The rule is the rule. The land returns to the treasury."), "scope:iqta = { oumma_end_iqta_effect = yes }\nadd_prestige = medium_prestige_gain\nrandom = {\n\tchance = 30\n" + ind(cmod("scope:iqta", "oumma_siyasa_road_modifier", 5), 1) + "}\n", 50),
           (("Le fils servira comme le père.", "The son will serve as the father did."), "scope:iqta = { oumma_end_iqta_effect = yes }\noumma_grant_iqta_effect = { COUNTY = scope:iqta SOLDIER = scope:heir_soldier }\n" + op_("heir_soldier", "grateful", 40), 50, "", "exists = scope:heir_soldier"),
       ], theme="martial", bg="army_camp",
       trigger="scope:iqta ?= {\n\tholder = root\n\texists = var:oumma_iqta_holder\n\toumma_iqta_is_valid_trigger = no\n}",
       immediate="scope:iqta.var:oumma_iqta_holder.primary_heir ?= {\n\tif = {\n\t\tlimit = {\n\t\t\tis_alive = yes\n\t\t\tis_adult = yes\n\t\t\tthis != root\n\t\t\tNOT = { has_variable = oumma_iqta_county }\n\t\t\tOR = {\n\t\t\t\tliege ?= root\n\t\t\t\temployer ?= root\n\t\t\t}\n\t\t}\n\t\tsave_scope_as = heir_soldier\n\t}\n}\n")
    HOLD = "scope:iqta.var:oumma_iqta_holder = { save_scope_as = soldier }\n"
    ev(201, ("Les paysans de l'iqta", "The Peasants of the Iqta"),
       ("Les gens de [iqta.GetName] ont marché onze jours. [soldier.GetFirstName] leur prend deux récoltes sur trois : il ne sait pas s'il aura encore la terre l'an prochain, alors il la vide.",
        "The people of [iqta.GetName] walked for eleven days. [soldier.GetFirstName] takes two harvests out of three: not knowing who will hold the land next year, the soldier drains it."),
       ("root", "worry"), [
           (("Un inspecteur fixera sa part.", "An inspector will fix the share."), duel("stewardship", "oumma_siyasa.0201", cmod("scope:iqta", "oumma_siyasa_relief_modifier", 5), op_("soldier", "angry", -30) + cmod("scope:iqta", "oumma_siyasa_flight_modifier", 5)), 50),
           (("Reprenez-lui la terre.", "Take back the land."), "scope:iqta = { oumma_end_iqta_effect = yes }\n" + op_("soldier", "hate", -50) + ULEMA.format(5), 30, "ai_value_modifier = { ai_honor = 0.5 }"),
           (("J'ai besoin de ses cavaliers.", "I need those riders."), cmod("scope:iqta", "oumma_siyasa_flight_modifier", 10) + op_("soldier", "grateful", 20), 40),
       ], right=("scope:soldier", "personality_cynical"), theme="stewardship", bg="courtyard", cooldown=6, trigger=IQ, immediate=HOLD)
    L.add("oumma_siyasa.0201.success", "Le muqta' accepte la mesure", "The muqta' accepts the measure")
    L.add("oumma_siyasa.0201.failure", "L'inspecteur rentre sans son cheval", "The inspector returns without a horse")
    ev(202, ("Il a bâti sa maison", "A House Has Been Built"),
       ("Voilà plus de dix ans que [soldier.GetFirstName] tient [iqta.GetName]. Il y a bâti une maison, marié ses enfants, enterré ses morts. Aujourd'hui, il demande que la terre soit vraiment à lui.",
        "For more than ten years [soldier.GetFirstName] has held [iqta.GetName], built a house there, married off children, buried the dead. Today comes the request: that the land be truly theirs."),
       ("root", "thinking"), [
           (("Vous l'avez gagnée. Prêtez serment.", "You have earned it. Swear the oath."),
            "scope:iqta = { oumma_end_iqta_effect = yes }\ncreate_title_and_vassal_change = {\n\ttype = granted\n\tsave_scope_as = change\n\tadd_claim_on_loss = no\n}\nscope:iqta = {\n\tchange_title_holder = {\n\t\tholder = scope:soldier\n\t\tchange = scope:change\n\t}\n}\nscope:soldier = {\n\tchange_liege = {\n\t\tliege = root\n\t\tchange = scope:change\n\t}\n}\nresolve_title_and_vassal_change = scope:change\n" + op_("soldier", "grateful", 80), 20,
            "opinion_modifier = {\n\topinion_target = scope:soldier\n\tmultiplier = 0.5\n}", "scope:iqta != capital_county"),
           (("Encore dix ans, aux mêmes conditions.", "Ten more years, on the same terms."), "scope:iqta = {\n\tset_variable = {\n\t\tname = oumma_iqta_since\n\t\tvalue = current_year\n\t}\n}\nscope:soldier = { pay_short_term_gold = { target = root gold = minor_gold_value } }\n" + op_("soldier", "annoyed", -15), 50),
           (("La terre est au trésor. Rendez-la.", "The land belongs to the treasury. Return it."), "scope:iqta = { oumma_end_iqta_effect = yes }\n" + op_("soldier", "hate", -60) + "add_dread = minor_dread_gain\n", 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], right=("scope:soldier", "personality_honorable"), theme="crown", trigger=IQ, immediate=HOLD)

    put("events/oumma_siyasa_events.txt", "namespace = oumma_siyasa\n\n" + "".join(EV))
    put("common/on_action/oumma_siyasa_on_actions.txt", """
yearly_playable_pulse = { on_actions = { oumma_siyasa_yearly oumma_iqta_yearly } }

oumma_siyasa_yearly = {
	trigger = {
		oumma_siyasa_ruler_trigger = yes
		is_available_adult = yes
	}
	random_events = {
		chance_to_happen = 35
		200 = oumma_siyasa.0100
		200 = oumma_siyasa.0101
		200 = oumma_siyasa.0102
		200 = oumma_siyasa.0103
		200 = oumma_siyasa.0104
		100 = oumma_siyasa.0110
		100 = oumma_siyasa.0111
		100 = oumma_siyasa.0112
		60 = oumma_siyasa.0113
	}
}

# Une seule iqta par an donne un évènement : d'abord celles sans maître, puis les anciennes, puis les autres.
oumma_iqta_yearly = {
	trigger = {
		oumma_is_muslim_trigger = yes
		any_held_county = { has_variable = oumma_iqta_holder }
	}
	effect = {
		if = {
			limit = {
				any_held_county = {
					has_variable = oumma_iqta_holder
					oumma_iqta_is_valid_trigger = no
				}
			}
			random_held_county = {
				limit = {
					has_variable = oumma_iqta_holder
					oumma_iqta_is_valid_trigger = no
				}
				save_scope_as = iqta
			}
			trigger_event = oumma_siyasa.0200
		}
		else_if = {
			limit = {
				any_held_county = {
					has_variable = oumma_iqta_holder
					oumma_iqta_age_value >= 10
				}
			}
			random_held_county = {
				limit = {
					has_variable = oumma_iqta_holder
					oumma_iqta_age_value >= 10
				}
				save_scope_as = iqta
			}
			trigger_event = oumma_siyasa.0202
		}
		else = {
			random = {
				chance = 15
				random_held_county = {
					limit = { has_variable = oumma_iqta_holder }
					save_scope_as = iqta
				}
				trigger_event = oumma_siyasa.0201
			}
		}
	}
}
""")
    put("common/script_values/oumma_siyasa_values.txt", """
# scope = titre de comté donné en iqta
oumma_iqta_age_value = {
	value = current_year
	subtract = var:oumma_iqta_since
}
""")


def interactions():
    put("common/character_interactions/oumma_iqta_interactions.txt", """
# L'impôt d'un comté du domaine paie les cavaliers d'un soldat. La terre reste au souverain.
oumma_grant_iqta_interaction = {
	category = interaction_category_vassal
	icon = grant_titles_interaction
	desc = oumma_grant_iqta_interaction_desc
	target_type = title
	target_filter = actor_domain_titles
	interface_priority = 30

	is_shown = {
		scope:actor = {
			oumma_is_muslim_trigger = yes
			is_landed = yes
			highest_held_title_tier >= tier_duchy
		}
		scope:recipient != scope:actor
		scope:recipient = {
			OR = {
				liege ?= scope:actor
				employer ?= scope:actor
			}
			OR = {
				oumma_siyasa_army_trigger = yes
				is_knight_of = scope:actor
			}
		}
	}

	is_valid_showing_failures_only = {
		scope:recipient = {
			is_adult = yes
			is_imprisoned = no
			custom_tooltip = {
				text = oumma_iqta_only_one_tt
				NOT = { has_variable = oumma_iqta_county }
			}
		}
	}

	can_be_picked_title = {
		scope:target = {
			tier = tier_county
			custom_tooltip = {
				text = oumma_iqta_not_capital_tt
				NOT = { this = scope:actor.capital_county }
			}
			custom_tooltip = {
				text = oumma_iqta_already_tt
				NOT = { has_variable = oumma_iqta_holder }
			}
		}
	}

	auto_accept = yes

	on_accept = {
		scope:actor = {
			oumma_grant_iqta_effect = { COUNTY = scope:target SOLDIER = scope:recipient }
		}
		scope:recipient = {
			add_opinion = {
				target = scope:actor
				modifier = grateful_opinion
				opinion = 25
			}
		}
	}

	ai_targets = {
		ai_recipients = vassals
		max = 5
	}
	ai_targets = {
		ai_recipients = courtiers
		max = 5
	}
	ai_target_quick_trigger = { adult = yes }
	ai_frequency_by_tier = {
		barony = 0
		county = 0
		duchy = 120
		kingdom = 60
		empire = 60
		hegemony = 60
	}

	# On paie en terres quand l'or manque ou que la guerre dure.
	ai_will_do = {
		base = -25
		modifier = {
			add = 40
			scope:actor = {
				is_at_war = yes
				short_term_gold < medium_gold_value
			}
		}
		modifier = {
			add = 15
			scope:recipient.martial >= high_skill_rating
		}
		modifier = {
			add = -100
			scope:actor = {
				any_held_county = {
					count >= 2
					has_variable = oumma_iqta_holder
				}
			}
		}
	}
}

oumma_revoke_iqta_interaction = {
	category = interaction_category_vassal
	icon = revoke_title
	desc = oumma_revoke_iqta_interaction_desc

	is_shown = {
		scope:recipient != scope:actor
		scope:recipient = {
			has_variable = oumma_iqta_county
			var:oumma_iqta_county = { holder ?= scope:actor }
		}
	}

	auto_accept = yes

	on_accept = {
		scope:recipient = {
			var:oumma_iqta_county = { oumma_end_iqta_effect = yes }
			add_opinion = {
				target = scope:actor
				modifier = angry_opinion
				opinion = -40
			}
		}
	}

	# Au joueur seulement : l'IA reprend une iqta par les évènements 0200 à 0202.
	ai_will_do = { base = 0 }
}
""")
    for k, fr, en in (
        ("oumma_grant_iqta_interaction", "Donner une iqta", "Grant an Iqta"),
        ("oumma_grant_iqta_interaction_desc", "Laisser ce soldat lever l'impôt d'un de vos comtés pour nourrir ses cavaliers. Le comté reste à vous. Avec le temps, il voudra le garder.",
         "Let this soldier collect the taxes of one of your counties to feed their riders. The county remains yours. In time, they will want to keep it."),
        ("oumma_revoke_iqta_interaction", "Reprendre l'iqta", "Take Back the Iqta"),
        ("oumma_revoke_iqta_interaction_desc", "Rendre au trésor l'impôt du comté", "Return the taxes of the county to the treasury"),
        ("oumma_iqta_only_one_tt", "Ne tient pas déjà une iqta", "Does not already hold an iqta"),
        ("oumma_iqta_not_capital_tt", "Le comté n'est pas votre capitale", "The county is not your capital"),
        ("oumma_iqta_already_tt", "Le comté n'est pas déjà donné en iqta", "The county is not already granted as an iqta"),
    ):
        L.add(k, fr, en)


# clé, icône du jeu, illustration, bonus du souverain, bonus de la famille, compétence IA, noms
HOUSES = (
    ("oumma_house_of_the_sword", "strength", "decision_knight_kneeling",
     ("army_damage_mult = {}", (0.02, 0.04, 0.06)), ("knight_effectiveness_mult = {}\nmonthly_martial_lifestyle_xp_gain_mult = {}", (0.1, 0.2, 0.3)), "ai_boldness", ("Maison du sabre", "House of the Sword")),
    ("oumma_house_of_the_pen", "service", "decision_erudition",
     ("vassal_tax_contribution_mult = {}", (0.01, 0.02, 0.04)), ("monthly_merit_mult = {}\nmonthly_influence_mult = {}", (0.05, 0.1, 0.2)), "ai_rationality", ("Maison de la plume", "House of the Pen")),
    ("oumma_house_of_knowledge", "humility", "decision_personal_religious",
     ("clergy_opinion = {}", (3, 6, 10)), ("monthly_piety_gain_mult = {}\nmonthly_learning_lifestyle_xp_gain_mult = {}", (0.1, 0.2, 0.3)), "ai_zeal", ("Maison du savoir", "House of Knowledge")),
)


def houses():
    out = ["\n@cooldown_duration = 10\n"]
    d = g.MOD / "gfx/interface/icons/powerful_family_bonus"
    d.mkdir(parents=True, exist_ok=True)
    for k, icon, ill, (lm, lv), (fm, fv), ai, name in HOUSES:
        for s in ("", "_small"):
            shutil.copyfile(BASE / f"gfx/interface/icons/powerful_family_bonus/{icon}{s}.dds", d / f"{k}{s}.dds")
        lvls = ""
        for i, cost in enumerate((250, 1000, 2500)):
            score = f"\t\t\tvalue = 5\n\t\t\troot ?= {{\n\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ {ai} > 0 }}\n\t\t\t\t\tadd = {{\n\t\t\t\t\t\tvalue = {ai}\n\t\t\t\t\t\tmultiply = 0.2\n\t\t\t\t\t}}\n\t\t\t\t}}\n\t\t\t}}\n" if i == 0 else f"\t\t\tvalue = {300 + 100 * i}\n"
            lvls += f"""
	level = {{
		cost = {{ influence = {cost} }}
		powerful_family_top_liege_modifier = {{
{ind(lm.format(lv[i]), 3)}		}}
		powerful_family_member_modifier = {{
{ind(fm.format(fv[i], fv[i]), 3)}		}}
		parameters = {{ {k} = yes }}
		ai_score = {{
{score}		}}
	}}
"""
        out.append(f"""
{k} = {{
	is_shown = {{
		house_head ?= {{
			government_has_flag = government_uses_administrative_house_aspirations
			oumma_is_muslim_trigger = yes
		}}
	}}
{lvls}
	cooldown = {{ years = @cooldown_duration }}
	illustration = "gfx/interface/illustrations/decisions/{ill}.dds"
}}
""")
        L.add(k + "_house_aspiration", *name)
        for i, r in enumerate(("I", "II", "III"), 1):
            L.add(f"{k}_house_aspiration_level_0{i}", f"${k}_house_aspiration$ {r}", f"${k}_house_aspiration$ {r}")
    put("common/house_aspirations/oumma_house_aspirations.txt", "".join(out))


BASE = g.MOD.parent / "base/game"


def main():
    laws()
    scripts()
    faction()
    events()
    interactions()
    houses()
    write_loc(L, "oumma_siyasa")
    print("politique, factions, iqta et familles écrites :", len(EV), "évènements,", len(L.rows), "textes")


if __name__ == "__main__":
    main()
