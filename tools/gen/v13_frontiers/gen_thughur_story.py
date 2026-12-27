"""Récit « Les marches du Taurus » (0.16.0) : les émirs de la frontière face à Constantinople.

Le récit suit un duché de la frontière (Cilicie, Mélitène ou Alep). Trois jauges : l'ardeur des volontaires, la parole
donnée au bord du Lamos, et les captifs à échanger. Les razzias nourrissent la première et ruinent la deuxième. Quand la
parole ne vaut plus rien, l'empereur marche : la guerre est vraie, et c'est le suzerain de l'émir qui la subit.

Sources des scènes : Tabari et Masudi (échanges du Lamos, 845, 896, 938), Ibn Hawqal (les maisons de Tarse), Yaqut (les
deux lances de 965), Miskawayh (secours arrivés trop tard), Abu Firas (poèmes de captivité), l'histoire d'Abu Qudama et
le roman de Digénis, racontés comme des histoires, Skylitzès (feux d'alarme, linge d'Édesse en 944).

    python3 tools/gen/v13_frontiers/gen_thughur_story.py
"""
from frontier_common import (GT, Frontier, alive, army, beat, block, can_pay, cmod, cycle, decision, has, hasnt, ind, later, legit, lg,
                             like, modifiers, opt, pay, pool, poor, pulse, ref, setv, stress, war_cb, war_end, war_texts, write_loc)

NS = "oumma_thughur"
KEY = "oumma_story_thughur"
S = Frontier(NS, "gen_thughur_story.py", {
    "zeal": ("Ardeur des marches", "Zeal of the Marches", 1, ""),
    "lamos": ("Parole du Lamos", "Word of the Lamos", 1, ""),
    "captives": ("Captifs", "Captives", 1, ""),
}, KEY)
Z = lambda n: S.g("zeal", n)      # noqa: E731
L = lambda n: S.g("lamos", n)     # noqa: E731
C = lambda n: S.g("captives", n)  # noqa: E731
WAR = GT + has("war")
RUM = "oumma_thughur_rum_war"
PUSH = "oumma_thughur_push_war"
EMP = "title:e_byzantium.holder ?= { save_scope_as = emperor }\n"
LIEGE = "top_liege = { save_scope_as = sovereign }\n"
QUIET = "hidden_effect = {\n\tset_global_variable = { name = oumma_thughur_quiet value = yes years = 25 }\n\tscope:story ?= { end_story = yes }\n}\n"


def burn(years=5):
    """Un comté de l'empire, au-delà des cols, porte la trace du passage."""
    return "hidden_effect = { oumma_thughur_burn_effect = { YEARS = " + str(years) + " } }\n"


def scripts():
    fig = cycle(S, KEY, "story_icon_conqueror", "mountains", [("zeal", 45), ("lamos", 45), ("captives", 15)], ("general", "akrites", "captive", "guest"), "",
                "var:seat = { trigger_event = { id = oumma_thughur.9980 delayed = yes } }\n", "oumma_thughur_upkeep_effect = yes\n", [
                    pulse("60 100", [("always = yes", "story_owner = { trigger_event = { on_action = oumma_thughur_war_events } }\n")], "has_variable = war\n"),
                    pulse("170 290", [
                        ("var:beats >= 3\nNOT = { has_variable = rum_tried }\nOR = {\n\tvar:lamos <= 15\n\tAND = {\n\t\tvar:lamos <= 40\n\t\tvar:beats >= 7\n\t}\n}\noumma_thughur_emperor_free_trigger = yes",
                         "set_variable = { name = rum_tried value = yes years = 9 }\ntitle:e_byzantium.holder = { trigger_event = oumma_thughur.0100 }\n"),
                        ("var:beats >= 15", "oumma_thughur_ending_effect = yes\n"),
                        ("always = yes", beat("oumma_thughur_march_events")),
                    ], "NOT = { has_variable = war }\n"),
                ])
    start = ""
    for i, t in enumerate(("d_cilicia", "d_mesopotamia", "d_aleppo")):
        start += f"""{"else_" if i else ""}if = {{
	limit = {{ title:{t}.holder ?= {{ oumma_thughur_host_trigger = yes }} }}
	title:{t} = {{ save_scope_as = seat }}
}}
"""
    S.put("common/scripted_effects/oumma_thughur_effects.txt", fig + S.people_effects() + S.transfer("oumma_thughur_host_trigger", "oumma_thughur.0090") + """
# Portée nulle, au lancement puis chaque année. Un seul émir à la fois porte la frontière.
oumma_thughur_start_effect = {
	if = {
		limit = {
			current_date < 1180.1.1
			NOT = { has_global_variable = oumma_thughur_quiet }
			title:e_byzantium.holder ?= { oumma_is_muslim_trigger = no }
		}
""" + ind(start, 2) + """		if = {
			limit = { exists = scope:seat }
			set_global_variable = { name = oumma_thughur_quiet value = yes years = 25 }
			scope:seat.holder = {
				save_scope_as = host
				create_story = {
					type = oumma_story_thughur
					save_scope_as = story
				}
				scope:story = { set_variable = { name = seat value = scope:seat } }
				trigger_event = { id = oumma_thughur.0001 days = 25 }
""" + ind(lg("thughur_story", "|who=[THIS.Char.GetLogName]"), 4) + """			}
		}
	}
}

# scope = récit, chaque mois.
oumma_thughur_upkeep_effect = {
	save_scope_as = story
	oumma_thughur_figures_effect = yes
	if = {
		limit = { NOT = { exists = title:e_byzantium.holder } }
		end_story = yes
	}
	# La guerre vient de finir : l'émir vaincu a encore un évènement à vivre.
	else_if = {
		limit = { has_variable = closing }
		set_global_variable = { name = oumma_thughur_emir value = story_owner }
	}
	else_if = {
		limit = { NOT = { var:seat.holder ?= story_owner } }
		oumma_thughur_transfer_effect = yes
	}
	else_if = {
		limit = { has_variable = war }
		# La guerre a pu s'éteindre sans vainqueur, ou par une paix blanche.
		if = {
			limit = {
				NOT = { has_variable = war_begins }
				title:e_byzantium.holder = {
					NOT = {
						any_character_war = {
							OR = {
								using_cb = oumma_thughur_rum_war
								using_cb = oumma_thughur_push_war
							}
						}
					}
				}
			}
			remove_variable = war
			story_owner = { trigger_event = oumma_thughur.0220 }
		}
		set_global_variable = { name = oumma_thughur_emir value = story_owner }
	}
	else = {
		change_variable = { name = zeal add = -0.3 }
		clamp_variable = { name = zeal min = 0 max = 100 }
		set_global_variable = { name = oumma_thughur_emir value = story_owner }
	}
}

# scope = récit. Quinze saisons ont passé : ce que la frontière est devenue.
oumma_thughur_ending_effect = {
	save_scope_as = story
	if = {
		limit = { var:lamos >= 60 }
		story_owner = { trigger_event = oumma_thughur.0200 }
""" + ind(lg("thughur_end", "|how=river"), 2) + """	}
	else_if = {
		limit = { var:zeal >= 60 }
		story_owner = { trigger_event = oumma_thughur.0201 }
""" + ind(lg("thughur_end", "|how=gate"), 2) + """	}
	else = {
		story_owner = { trigger_event = oumma_thughur.0202 }
""" + ind(lg("thughur_end", "|how=grass"), 2) + """	}
}

# scope = émir. Un comté de l'empire au-delà des cols est ravagé.
oumma_thughur_burn_effect = {
	title:k_anatolia = {
		random_de_jure_county = {
			limit = {
				holder.top_liege ?= title:e_byzantium.holder
				NOT = { has_county_modifier = oumma_thughur_burnt_modifier }
			}
			add_county_modifier = { modifier = oumma_thughur_burnt_modifier years = $YEARS$ }
		}
	}
}

# scope = empereur. L'armée d'Orient passe le Taurus contre le suzerain de l'émir.
oumma_thughur_rum_march_effect = {
	custom_tooltip = oumma_thughur_rum_march_tt
	hidden_effect = {
		save_scope_as = emperor
		scope:story = {
			set_variable = { name = war value = yes }
			set_variable = { name = war_begins value = yes days = 40 }
			var:seat = { save_scope_as = seat }
			story_owner = { save_scope_as = emir }
		}
		scope:emir.top_liege = { save_scope_as = defender }
		set_global_variable = { name = oumma_thughur_emir value = scope:emir }
		set_variable = { name = oumma_thughur_city value = scope:seat.title_capital_county }
		start_war = {
			cb = oumma_thughur_rum_war
			target = scope:defender
			target_title = scope:seat
		}
""" + ind(army("oumma_thughur_rum_army", "oumma_thughur_rum_levies", [("armored_horsemen", "oumma_thughur_rum_companies"), ("armored_footmen", "oumma_thughur_rum_companies"), ("mangonel", 3)], "capital_province"), 2) + """		# Les volontaires de la frontière se rangent sous l'étendard de celui qui défend le pays.
		scope:defender = {
""" + ind(army("oumma_thughur_ghazi_army", "oumma_thughur_ghazi_levies", [("light_horsemen", "oumma_thughur_ghazi_companies"), ("bowmen", "oumma_thughur_ghazi_companies")], "scope:seat.title_capital_county.title_province"), 3) + """		}
		scope:emir = { trigger_event = { id = oumma_thughur.0101 days = 3 } }
		title:d_sunni.holder ?= {
			if = {
				limit = {
					is_landed = yes
					this != scope:emir
				}
				trigger_event = { id = oumma_thughur.0140 days = 30 }
			}
		}
""" + ind(lg("thughur_rum_war", "|who=[THIS.Char.GetLogName]"), 2) + """	}
}

# scope = émir indépendant. Il porte la guerre au-delà des cols, avec tous les volontaires de la frontière.
oumma_thughur_push_effect = {
	custom_tooltip = oumma_thughur_push_tt
	hidden_effect = {
		save_scope_as = emir
		set_global_variable = { name = oumma_thughur_emir value = scope:emir }
		title:e_byzantium.holder = { save_scope_as = defender }
		oumma_thughur_pick_theme_effect = yes
		scope:story = {
			set_variable = { name = war value = yes }
			set_variable = { name = war_begins value = yes days = 40 }
			set_variable = { name = pushed value = yes years = 12 }
			var:seat = { save_scope_as = seat }
		}
		set_variable = { name = oumma_thughur_city value = scope:theme.title_capital_county }
		start_war = {
			cb = oumma_thughur_push_war
			target = scope:defender
			target_title = scope:theme
		}
""" + ind(army("oumma_thughur_ghazi_army", "oumma_thughur_ghazi_levies", [("light_horsemen", "oumma_thughur_ghazi_companies"), ("bowmen", "oumma_thughur_ghazi_companies"), ("onager", 2)], "scope:seat.title_capital_county.title_province"), 2) + ind(lg("thughur_push_war", "|who=[THIS.Char.GetLogName]"), 2) + """	}
}

# Pose scope:theme : le premier thème impérial au-delà des cols.
oumma_thughur_pick_theme_effect = {
""" + ind("".join(f"""{"else_" if i else ""}if = {{
	limit = {{ title:{t}.title_capital_county.holder.top_liege ?= title:e_byzantium.holder }}
	title:{t} = {{ save_scope_as = theme }}
}}
""" for i, t in enumerate(("d_cilicia", "d_cappadocia", "d_charsianon", "d_anatolia"))), 1) + """}
""")
    S.put("common/scripted_triggers/oumma_thughur_triggers.txt", """
# scope = personnage : l'émir de la frontière, vassal ou non.
oumma_thughur_host_trigger = {
	is_alive = yes
	is_landed = yes
	oumma_is_muslim_trigger = yes
	NOT = { any_owned_story = { story_type = oumma_story_thughur } }
}

oumma_thughur_story_trigger = {
	any_owned_story = {
		story_type = oumma_story_thughur
		NOT = { has_variable = war }
	}
}

# scope = récit. L'empereur a les mains libres, et le suzerain de l'émir n'est pas déjà son ennemi.
oumma_thughur_emperor_free_trigger = {
	save_temporary_scope_as = march_story
	title:e_byzantium.holder ?= {
		is_at_war = no
		is_adult = yes
		is_imprisoned = no
		this != scope:march_story.story_owner.top_liege
		NOT = { has_truce = scope:march_story.story_owner.top_liege }
	}
}

# Un thème impérial est à portée.
oumma_thughur_theme_near_trigger = {
	exists = title:e_byzantium.holder
	OR = {
		title:d_cilicia.title_capital_county.holder.top_liege ?= title:e_byzantium.holder
		title:d_cappadocia.title_capital_county.holder.top_liege ?= title:e_byzantium.holder
		title:d_charsianon.title_capital_county.holder.top_liege ?= title:e_byzantium.holder
		title:d_anatolia.title_capital_county.holder.top_liege ?= title:e_byzantium.holder
	}
}
""")
    S.put("common/script_values/oumma_thughur_values.txt", """
# scope = empereur. L'armée d'Orient grossit quand la parole du Lamos ne vaut plus rien.
oumma_thughur_rum_levies = {
	value = 2500
	if = {
		limit = { exists = scope:story }
		add = {
			value = 60
			subtract = scope:story.var:lamos
			multiply = 60
			min = 0
		}
	}
	max = 6500
	round = yes
}

oumma_thughur_rum_companies = {
	value = 4
	if = {
		limit = { exists = scope:story }
		add = {
			value = 60
			subtract = scope:story.var:lamos
			divide = 15
			min = 0
		}
	}
	round = yes
}

# Volontaires venus de tout l'islam, tant que l'ardeur dure.
oumma_thughur_ghazi_levies = {
	value = 600
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:zeal
			multiply = 45
		}
	}
	round = yes
}

oumma_thughur_ghazi_companies = {
	value = 2
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:zeal
			divide = 10
		}
	}
	round = yes
}
""")
    S.put("common/on_action/oumma_thughur_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_thughur_begin } }
yearly_global_pulse = { on_actions = { oumma_thughur_begin } }

oumma_thughur_begin = {
	effect = { oumma_thughur_start_effect = yes }
}

""" + "\n".join((pool("oumma_thughur_march_events", (80, "0"), *((100, f"oumma_thughur.{n:04d}") for n in range(10, 21))),
                 pool("oumma_thughur_war_events", (80, "0"), *((100, f"oumma_thughur.{n:04d}") for n in range(110, 116))))))

    # L'émir du récit est tenu à jour chaque mois dans une variable globale : aucun balayage des souverains.
    def ending(ev, win=""):
        return ("scope:attacker = { save_scope_as = victor }\n" + "global_var:oumma_thughur_emir ?= {\n\trandom_owned_story = {\n\t\tlimit = { story_type = oumma_story_thughur }\n\t\tsave_scope_as = story\n"
                "\t\tremove_variable = war\n\t\tset_variable = { name = closing value = yes days = 60 }\n\t}\n"
                f"\ttrigger_event = {{ id = oumma_thughur.{ev} days = 2 }}\n}}\n" + win)
    body = "\n# Modèle : oumma_mahdi_egypt_war (conquête d'un titre de droit par un souverain).\n"
    city = "scope:attacker.var:oumma_thughur_city"
    body += war_cb(RUM, "duchy", "OUMMA_THUGHUR_RUM_WAR_NAME", "invasion", False, city,
                   ending("0211") + lg("thughur_rum_war_end", "|won_by=rum"), ending("0210") + lg("thughur_rum_war_end", "|won_by=emir"),
                   "oumma_thughur_rum_war_victory_tt", "scope:defender = { is_landed = no }", months=24)
    body += war_cb(PUSH, "duchy", "OUMMA_THUGHUR_PUSH_WAR_NAME", "major_religious_war", False, city,
                   ending("0212") + lg("thughur_push_war_end", "|won_by=emir"), ending("0220") + lg("thughur_push_war_end", "|won_by=rum"),
                   "oumma_thughur_push_war_victory_tt", "scope:defender = { is_landed = no }", months=24)
    S.put("common/casus_belli_types/oumma_thughur_casus_belli.txt", body)
    war_texts(S, RUM, "OUMMA_THUGHUR_RUM_WAR_NAME", ("Campagne d'Orient", "Eastern Campaign"),
              ("L'empereur prend la ville frontière et son pays.", "The emperor takes the frontier city and its land."), ("Les cols se referment. Personne n'a gagné.", "The passes close again. Nobody has won."),
              ("L'armée d'Orient repasse les cols, vaincue.", "The Army of the East goes back over the passes, beaten."), ("La campagne d'Orient a pris fin.", "The Eastern Campaign has ended."))
    war_texts(S, PUSH, "OUMMA_THUGHUR_PUSH_WAR_NAME", ("Guerre au-delà des cols", "War beyond the Passes"),
              ("Le pays au-delà des cols passe à l'émir.", "The land beyond the passes goes to the emir."), ("Les cols se referment. Personne n'a gagné.", "The passes close again. Nobody has won."),
              ("Les volontaires rentrent, moins nombreux.", "The volunteers go home, fewer than they came."), ("La guerre au-delà des cols a pris fin.", "The war beyond the passes has ended."))

    st = "random_owned_story = {\n\tlimit = { story_type = oumma_story_thughur }\n\tsave_scope_as = story\n}\n"
    dec = decision(S, "oumma_thughur_raid_decision", ("Mener l'expédition d'été", "Lead the Summer Expedition"),
                   ("Il y a l'expédition de printemps, quand l'herbe est haute, celle d'été, quand les blés sont mûrs, et celle d'hiver, que l'on raconte plus volontiers qu'on ne la fait.",
                    "There is the spring expedition, when the grass is high, the summer one, when the wheat is ripe, and the winter one, which people would rather tell of than take part in."),
                   ("Gagner du butin, des captifs et de l'ardeur, au prix de la parole du Lamos", "Win spoils, captives, and zeal, at the cost of the word of the Lamos"), ("Ouvrir la porte du Jihad", "Open the Gate of Jihad"),
                   "oumma_thughur_story_trigger = yes\n", st + "trigger_event = oumma_thughur.0030\n", valid="is_at_war = no\n", years=2, ai=45, ai_mods="modifier = { factor = 1.5 ai_boldness >= 25 }\nmodifier = { factor = 0.5 ai_compassion >= 50 }\n", picture="decision_siege_warfare", sort=95)
    dec += decision(S, "oumma_thughur_exchange_decision", ("Convoquer l'échange au Lamos", "Call the Exchange at the Lamos"),
                    ("Une petite rivière, à une journée de la ville. On y construit deux ponts, l'un pour ceux qui rentrent, l'autre pour ceux qui rentrent aussi.",
                     "A small river, a day from the city. Two bridges are built over it, one for those going home, the other for those going home as well."),
                    ("Rendre les captifs et reprendre les nôtres. La parole du Lamos en sort grandie", "Give back the captives and recover ours. The word of the Lamos grows stronger"), ("Envoyer un héraut", "Send a Herald"),
                    "oumma_thughur_story_trigger = yes\n", st + "trigger_event = oumma_thughur.0035\n",
                    valid="custom_tooltip = {\n\ttext = oumma_thughur_captives_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_thughur\n\t\tvar:captives >= 25\n\t}\n}\n", years=3, ai=55, picture="ep3_decision_hold_triumph", sort=94)
    dec += decision(S, "oumma_thughur_houses_decision", ("Doter les maisons de la frontière", "Endow the Houses of the Frontier"),
                    ("Chaque grande ville de l'islam entretient ici une maison pour ses volontaires. Celle de Nishapur a un figuier. Celle de Kufa a des dettes.",
                     "Every great city of Islam keeps a house here for its volunteers. The one of Nishapur has a fig tree. The one of Kufa has debts."),
                    ("Attirer des volontaires et relever leur ardeur", "Draw volunteers and raise their zeal"), ("Payer les dettes de Kufa", "Pay the Debts of Kufa"),
                    "oumma_thughur_story_trigger = yes\n", st + "trigger_event = oumma_thughur.0037\n", valid="short_term_gold >= medium_gold_value", years=4, ai=45, picture="decision_castle_view", sort=93)
    dec += decision(S, "oumma_thughur_push_decision", ("Porter la guerre au-delà des cols", "Carry the War beyond the Passes"),
                    ("On fait ces choses par saisons depuis deux cents ans : y aller, revenir. Personne n'a jamais essayé de rester.",
                     "For two hundred years these things have been done by seasons: going there, and coming back. Nobody has ever tried to stay."),
                    ("Déclarer une vraie guerre à l'empire pour un pays au-delà du Taurus", "Declare a real war on the empire for a land beyond the Taurus"), ("Rester", "Stay There"),
                    "oumma_thughur_story_trigger = yes\nis_independent_ruler = yes\n", st + "trigger_event = oumma_thughur.0039\n",
                    valid="is_at_war = no\ncustom_tooltip = {\n\ttext = oumma_thughur_push_ready_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_thughur\n\t\tvar:zeal >= 70\n\t\tNOT = { has_variable = pushed }\n\t}\n\toumma_thughur_theme_near_trigger = yes\n}\ntrigger_if = {\n\tlimit = { exists = title:e_byzantium.holder }\n\tNOT = { has_truce = title:e_byzantium.holder }\n}\n",
                    cost="prestige = 300", years=10, ai=30, ai_mods="modifier = {\n\tfactor = 0\n\texists = title:e_byzantium.holder\n\tmax_military_strength < title:e_byzantium.holder.max_military_strength\n}\n", picture="decision_destiny_goal", sort=96)
    S.put("common/decisions/oumma_thughur_decisions.txt", "\n" + dec)

    modifiers(S, (
        ("oumma_thughur_burnt_modifier", "county_modifier_prosperity_negative", "all_tax_mult = -0.25\nlevy_size = -0.2\nprosperity_growth_factor = -0.3", "Sur la route des expéditions", "On the Road of the Expeditions", "On sème en regardant vers les cols.", "They sow with one eye on the passes."),
        ("oumma_thughur_houses_modifier", "martial_positive", "knight_effectiveness_mult = 0.15\nmonthly_piety = 0.4", "Les maisons des volontaires", "Houses of the Volunteers", "Vingt accents à la prière du matin, et une seule cuisine.", "Twenty accents at the morning prayer, and a single kitchen."),
        ("oumma_thughur_braid_modifier", "piety_positive", "monthly_piety = 0.5\nattacker_advantage = 2", "Une tresse pour bride", "A Braid for a Bridle", "Elle n'avait rien d'autre à envoyer.", "She had nothing else to send."),
        ("oumma_thughur_general_modifier", "martial_positive", "martial = 2\nattacker_advantage = 3\ndifferent_faith_opinion = 5", "Le général d'en face", "The General from the Other Side", "Il connaît les cols par leur autre nom.", "He knows the passes by their other names."),
        ("oumma_thughur_beacons_modifier", "martial_positive", "defender_advantage = 5\nenemy_hostile_scheme_success_chance_add = -5", "Des feux sur les crêtes", "Fires on the Ridges", "Un feu : ils bougent. Deux feux : ils viennent. Trois feux : ils sont là.", "One fire: they are stirring. Two fires: they are coming. Three fires: they are here."),
        ("oumma_thughur_famine_modifier", "martial_negative", "defender_advantage = -5\nlevy_reinforcement_rate = -0.3", "Deux moissons brûlées", "Two Burnt Harvests", "Les murs sont intacts. On mange les ânes.", "The walls are intact. People are eating the donkeys."),
        ("oumma_thughur_customs_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nindependent_ruler_opinion = 5", "La douane du pont", "Customs at the Bridge", "La dixième part des soieries, la dixième part du poisson salé, et la paix en entier.", "A tenth of the silks, a tenth of the salt fish, and the whole of the peace."),
        ("oumma_thughur_gate_modifier", "martial_positive", "monthly_prestige_gain_mult = 0.1\nmonthly_piety_gain_mult = 0.1\nlevy_size = 0.1", "La porte du Jihad", "The Gate of Jihad", "La ville a cinq portes. On ne donne des noms qu'à celle-là.", "The city has five gates. Only this one is given names."),
        ("oumma_thughur_themes_modifier", "prestige_positive", "monthly_prestige = 1\ndifferent_faith_opinion = 10\ndomain_tax_mult = 0.05", "De l'autre côté des cols", "On the Other Side of the Passes", "L'eau y est plus froide et les gens posent les mêmes questions.", "The water is colder there, and people ask the same questions."),
        ("oumma_thughur_exile_modifier", "prestige_negative", "monthly_prestige_gain_mult = -0.1\nadvantage_against_coreligionists = -2", "Ceux de la frontière perdue", "People of the Lost Frontier", "Ils ont gardé la clé, comme tout le monde.", "They have kept the key, like everybody."),
    ))
    for k, fr, en in (
        (KEY, "Les marches du Taurus", "The Marches of the Taurus"),
        (KEY + "_desc", "Entre l'islam et l'empire des Romains, il y a une montagne, quelques cols, et une ville où l'on vient de partout pour mourir utilement. La plupart des gens y vivent.",
         "Between Islam and the empire of the Romans there is a mountain, a few passes, and a city where people come from everywhere to die usefully. Most of them live there instead."),
        (NS + "_story_info", "Les expéditions nourrissent l'ardeur des volontaires et ruinent la parole donnée à l'empire. Quand cette parole tombe à 15, ou reste sous 40 trop longtemps, l'empereur marche avec une vraie armée pour prendre la ville. Les volontaires la défendent, d'autant plus nombreux que l'ardeur est haute. Au bout d'une dizaine d'années, la frontière devient un pont, une porte, ou de l'herbe.",
         "Expeditions feed the zeal of the volunteers and ruin the word given to the empire. When that word falls to 15, or stays under 40 for too long, the emperor marches with a real army to take the city. The volunteers defend it, the more of them the higher the zeal. After ten years or so, the frontier becomes a bridge, a gate, or grass."),
        (NS + "_figures_label", "Des deux côtés de la montagne", "On Both Sides of the Mountain"),
        (NS + "_zeal_label", "Ardeur des marches", "Zeal of the Marches"),
        (NS + "_zeal_label_tt", "Ceux qui viennent de Khurasan, d'Égypte ou de Kufa pour une saison, et qui restent. Elle s'use d'elle-même.", "Those who come from Khurasan, Egypt, or Kufa for one season, and stay. It wears out by itself."),
        (NS + "_lamos_label", "Parole du Lamos", "Word of the Lamos"),
        (NS + "_lamos_label_tt", "La confiance de l'ennemi. Elle se gagne sur un pont, avec des prisonniers qui rentrent chez eux.", "The trust of the enemy. It is earned on a bridge, with prisoners going home."),
        (NS + "_captives_label", "Captifs", "Captives"),
        (NS + "_captives_label_tt", "Ceux que l'on garde ici en attendant ceux que l'on garde là-bas. À partir de 25, un échange est possible.", "Those kept here while waiting for those kept over there. From 25, an exchange is possible."),
        (NS + "_captives_tt", "Vous tenez assez de captifs pour un échange (25)", "You hold enough captives for an exchange (25)"),
        (NS + "_push_ready_tt", "L'ardeur des marches atteint 70, l'empire tient encore un pays voisin des cols, et votre dernière tentative est assez ancienne", "The zeal of the marches is at least 70, the empire still holds a land near the passes, and your last attempt is old enough"),
        (NS + "_rum_march_tt", "#N L'armée d'Orient passe le Taurus#! pour prendre la ville frontière. Moins la parole du Lamos vaut, plus elle est grande.", "#N The Army of the East crosses the Taurus#! to take the frontier city. The less the word of the Lamos is worth, the larger it is."),
        (NS + "_push_tt", "Une vraie guerre commence contre l'empire, pour un pays au-delà des cols. Les volontaires de la frontière vous suivent.", "A real war begins against the empire, for a land beyond the passes. The volunteers of the frontier follow you."),
        (RUM + "_victory_tt", "[attacker.GetShortUIName|U] prend la ville frontière et le pays qui en dépend", "[attacker.GetShortUIName|U] takes the frontier city and the land that belongs to it"),
        (PUSH + "_victory_tt", "[attacker.GetShortUIName|U] prend le pays visé au-delà des cols", "[attacker.GetShortUIName|U] takes the land this war is fought for beyond the passes"),
        (NS + "_rum_army", "Armée d'Orient", "Army of the East"),
        (NS + "_ghazi_army", "Volontaires de la frontière", "Volunteers of the Frontier"),
    ):
        S.text(k, fr, en)


def events():
    ev = S.ev
    ev(1, ("Une ville de volontaires", "A City of Volunteers"),
       ("On me demande souvent combien d'habitants a la ville, et je ne sais jamais quoi répondre. Il y a ceux qui y sont nés. Il y a ceux qui sont venus pour un été, il y a dix ans. Il y a la maison des gens du Sistan, celle des gens d'Égypte, et la dame de Bagdad qui paie le fourrage de vingt chevaux qu'elle ne verra jamais. Ce matin on a enterré un tisserand et baptisé un pont. Au nord, il y a la montagne, et derrière, quelqu'un qui compte nos feux, comme nous comptons les siens.",
        "People often ask me how many inhabitants the city has, and I never know what to answer. There are those who were born here. There are those who came for one summer, ten years ago. There is the house of the people of Sistan, the house of the people of Egypt, and the lady of Baghdad who pays the fodder of twenty horses she will never see. This morning we buried a weaver and named a bridge. To the north is the mountain, and behind it, someone who counts our fires as we count theirs."),
       [
           opt("Allumer un feu de plus.", "Light one more fire.", Z(10) + "add_piety = medium_piety_gain\n", 45),
           opt("Envoyer quelqu'un acheter du poisson de l'autre côté. Et écouter.", "Send someone to buy fish on the other side. And listen.", L(10) + "add_diplomacy_lifestyle_xp = 500\n", 40),
           opt("Vérifier les comptes de la dame de Bagdad.", "Check the accounts of the lady of Baghdad.", "add_gold = medium_gold_value\n" + Z(-5) + stress(greedy="-minor", just="minor"), 20),
       ], left=("root", "survey"), theme="realm", bg="ep3_city_gate", trigger=GT)

    ev(90, ("Le nouvel émir des cols", "The New Emir of the Passes"),
       ("Les volontaires défilent, maison par maison, avec des bannières dont certaines ont plus de reprises que de tissu. Un vieux de Bukhara me regarde longtemps. Il a servi sous six émirs, dit-il. Deux étaient braves, trois étaient riches, et le sixième savait le nom des chevaux. Il ne me dit pas lequel était le meilleur. Je crois que c'est une question.",
        "The volunteers march past, house by house, with banners some of which have more mending than cloth. An old man from Bukhara looks at me for a long time. He has served under six emirs, he says. Two were brave, three were rich, and the sixth knew the names of the horses. He does not tell me which was the best. I believe it is a question."),
       [
           opt("« Comment s'appelle celui-ci ? »", "\"What is this one called?\"", Z(15) + "add_stress = minor_stress_loss\n", 50),
           opt("Le brave.", "The brave one.", Z(10) + L(-5) + "add_prestige = minor_prestige_gain\n" + stress(craven="minor", brave="-minor"), 40),
           opt("Combien d'entre eux sont morts dans leur lit ?", "How many of them died in their beds?", L(10) + stress(brave="minor", craven="-minor"), 30),
       ], left=("root", "personality_honorable"), theme="martial", bg="courtyard", trigger=GT)

    # Les saisons -----------------------------------------------------------------------
    ev(10, ("La bride", "The Bridle"),
       ("On raconte cette histoire dans toutes les maisons, et chacun jure l'avoir vue. Une femme a arrêté un cavalier sur la route et lui a donné un paquet. C'étaient ses cheveux. Elle en avait fait une bride. « Je n'ai pas de fils en âge, je n'ai pas d'argent. Attache ton cheval avec cela, que quelque chose de moi y soit allé. » Aujourd'hui un volontaire m'a montré la bride. Elle est grise, et très douce. Elle a peut-être servi à dix histoires.",
        "They tell this story in every house, and everybody swears they saw it. A woman stopped a rider on the road and gave him a parcel. It was her hair. She had made a bridle of it. \"I have no son of age, I have no money. Tie your horse with this, so that something of me will have gone.\" Today a volunteer showed me the bridle. It is grey, and very soft. It may have served for ten stories."),
       [
           opt("Qu'elle soit la première à passer le col.", "Let it be the first to cross the pass.", Z(20) + L(-5) + cmod("oumma_thughur_braid_modifier", 10), 50),
           opt("Retrouver cette femme, et lui faire une pension.", "Find that woman, and grant her a pension.", pay("minor") + Z(5) + legit("minor_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(compassionate="-minor"), 45, poor("minor"), can_pay("minor")),
       ], left=("root", "personality_compassionate"), theme="faith", bg="courtyard", trigger=GT, once=True)

    ev(11, ("Les hérétiques d'en face", "Heretics of the Other Side"),
       ("Au nord de Mélitène vivent des chrétiens que les autres chrétiens brûlent. Ils disent que le monde a été fait par quelqu'un de mauvais, et vu d'ici on ne peut pas leur donner entièrement tort. Ils se battent comme des gens qui n'ont pas de porte de derrière. Leur chef m'envoie un homme sans arme. L'empereur a décidé d'en finir avec eux, et ils voudraient savoir si l'ennemi de leur ennemi a du blé.",
        "North of Melitene live Christians whom the other Christians burn. They say that the world was made by someone wicked, and from where we stand one cannot say they are entirely wrong. They fight like people who have no back door. Their chief sends me a man without a weapon. The emperor has decided to be done with them, and they would like to know whether the enemy of their enemy has any wheat."),
       [
           opt("Du blé, et des forgerons.", "Wheat, and blacksmiths.", pay("medium") + Z(10) + L(-15) + burn(10) + "add_prestige = medium_prestige_gain\n", 45, poor("medium"), can_pay("medium")),
           opt("Des villages vides, de ce côté-ci. Qu'ils viennent.", "Empty villages, on this side. Let them come.", L(-5) + "capital_county ?= { change_prosperity_level = 2 }\n" + "add_piety = minor_piety_loss\n" + stress(zealous="minor", compassionate="-medium"), 40),
           opt("Prévenir l'empereur. Cela vaut bien un échange.", "Warn the emperor. That is surely worth an exchange.", L(25) + C(10) + "add_dread = minor_dread_gain\n" + stress(honest="medium", compassionate="major"), 15),
       ], left=("root", "thinking"), theme="diplomacy", bg="wilderness_mountains", trigger=GT + "current_date < 879.1.1", once=True)

    ev(12, ("Le poète a faim", "The Poet Is Hungry"),
       ("Il n'écrit de panégyriques qu'assis, et veut que cela soit dans le contrat. Son dernier maître a oublié de le payer, et n'existe plus que sous la forme de quatre vers dont il ne se remettra jamais. [guest.GetFirstName|U] a vu mes cavaliers rentrer hier. Il me lit ce qu'il en a fait. Il y a trente chevaux dans mon écurie ; dans le poème, la poussière cache le soleil. Je dois avouer que je préfère le poème.",
        "He only writes praise sitting down, and wants that in the contract. His last patron forgot to pay him, and now exists only in the form of four lines from which he will never recover. [guest.GetFirstName|U] saw my riders come home yesterday. He reads me what he has made of it. There are thirty horses in my stable; in the poem, the dust hides the sun. I must confess that I prefer the poem."),
       [
           opt("Mille dinars, et une chaise.", "A thousand dinars, and a chair.", pay("medium") + Z(20) + "add_prestige = major_prestige_gain\nadd_courtier = scope:guest\n" + like("guest", "grateful", 50), 50, poor("medium"), can_pay("medium")),
           opt("« Mets-y aussi les morts. »", "\"Put the dead in it as well.\"", Z(5) + legit("medium_legitimacy_gain") + "add_stress = medium_stress_loss\n" + stress(honest="-minor", arrogant="medium"), 40),
           opt("Qu'il dorme avec les chevaux. Il les comptera.", "Let him sleep with the horses. He can count them.", "add_prestige = medium_prestige_loss\nadd_stress = minor_stress_loss\n", 15),
       ], left=("root", "personality_content"), right=("scope:guest", "storyteller"), theme="court", bg="sitting_room", trigger=GT + "current_date >= 930.1.1", once=True,
       immediate=S.person("guest", "Ahmad", 32, "scope:host.faith", "scope:host.rite", "culture:bedouin", "education_learning_4", "arrogant"))

    ev(13, ("L'homme aux deux sangs", "The Man of Two Bloods"),
       ("Je suis allé seul à la source, il y était déjà. Son père était un émir d'ici, qui a passé les cols pour enlever la fille d'un général grec, et qui, l'ayant vue, est resté et s'est fait baptiser. Il garde maintenant le défilé pour l'empereur. Il parle ma langue mieux que mon secrétaire. On chante déjà sur lui, des deux côtés, et les deux chansons finissent autrement. « Laquelle est vraie ? » Il boit, il s'essuie la barbe. « Celle où j'ai un cheval noir. »",
        "I went alone to the spring, and he was already there. His father was an emir from these parts who crossed the passes to carry off the daughter of a Greek general, and who, having seen her, stayed, and had himself baptized. The son now guards the defile for the emperor. He speaks my language better than my secretary does. They already sing about him, on both sides, and the two songs end differently. \"Which one is true?\" He drinks, he wipes his beard. \"The one where I have a black horse.\""),
       [
           opt("« Demain, au même endroit, avec des sabres. »", "\"Tomorrow, same place, with swords.\"",
               S.duel(13, "a", "prowess", "scope:akrites", ("Il perd, il rit, il vous donne le cheval noir", "He loses, he laughs, he gives you the black horse", Z(15) + "add_prestige = major_prestige_gain\n" + L(5)), ("Il gagne, et vous raccompagne jusqu'au col", "He wins, and sees you back to the pass", "increase_wounds_effect = { REASON = duel }\n" + L(10))) + stress(craven="medium", brave="-medium"), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Partager le pain, et le prix du sel de ce côté-là.", "Share the bread, and the price of salt over there.", L(20) + setv("friend") + "add_stress = medium_stress_loss\n" + stress(zealous="minor"), 45),
           opt("« Ton père avait une maison ici. Elle est vide. »", "\"Your father had a house here. It is empty.\"",
               S.duel(13, "c", "diplomacy", "medium_skill_rating", ("Il ne dit rien. Il arrive un mois plus tard, avec le cheval", "He says nothing. He arrives a month later, with the horse", Z(10) + L(-10) + "add_courtier = scope:akrites\nadd_prestige = medium_prestige_gain\n"), ("« Ma mère aussi avait une maison », dit-il", "\"My mother had a house too,\" he says", L(5))), 25),
       ], left=("root", "personality_honorable"), right=("scope:akrites", "personality_bold"), theme="friendly", bg="wilderness_mountains", trigger=GT, once=True,
       immediate=S.person("akrites", "Basileios", 26, "faith:orthodox", "rite:byzantine_rite", "culture:greek", "education_martial_4", "gregarious"))

    ev(14, ("Le linge", "The Cloth"),
       ("L'armée de l'empereur est devant Édesse, et elle ne demande ni la ville ni l'argent. Elle demande un linge. Les chrétiens d'Édesse disent que leur prophète s'y est essuyé le visage et que le visage est resté. En échange : deux cents des nôtres, douze mille pièces d'argent, et l'empire ne reviendra plus de ce côté. J'ai réuni les savants. L'un d'eux dit que l'on ne livre pas à l'ennemi un trésor qui est chez nous depuis trois siècles. Un vieux vizir se lève : « Qui est le mieux gardé, un linge ou deux cents musulmans ? »",
        "The emperor's army is before Edessa, and it wants neither the city nor its money. It wants a cloth. The Christians of Edessa say that their prophet wiped his face on it, and that the face remained. In return: two hundred of our people, twelve thousand pieces of silver, and the empire will not come back this way. I have assembled the scholars. One says that you do not hand over to the enemy a treasure that has been with us for three centuries. An old vizier rises: \"Which needs keeping more, a cloth, or two hundred Muslims?\""),
       [
           opt("Les deux cents.", "The two hundred.", L(30) + "add_gold = medium_gold_value\n" + legit("medium_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium"), 60),
           opt("Jésus est aussi notre prophète. Le linge reste.", "Jesus is our prophet as well. The cloth stays.", L(-20) + Z(15) + "add_piety = major_piety_gain\n" + legit("minor_legitimacy_loss") + stress(compassionate="medium", zealous="-minor"), 25),
           opt("Demander à voir le visage.", "Ask to see the face.", L(20) + "add_stress = major_stress_loss\nadd_learning_lifestyle_xp = 750\n" + stress(cynical="-minor"), 25),
       ], left=("root", "thinking"), theme="faith", bg="council_chamber", once=True,
       trigger=GT + "current_date >= 935.1.1\ncurrent_date < 1000.1.1\ntitle:c_edessa.holder.top_liege ?= root.top_liege")

    ev(15, ("Un général à la porte", "A General at the Gate"),
       ("[general.GetFirstName|U] a commandé dix mille hommes contre moi. Il est à ma porte avec sa famille, sept coffres et une fièvre. On l'a calomnié à la cour ; un eunuque, une lettre fausse, une robe impériale trouvée dans une armoire où elle n'était pas la veille. Il connaît chaque fort de la frontière, puisqu'il les a bâtis. L'empereur m'écrit déjà. La lettre est très aimable. À l'intérieur il y en a une autre, toute petite, à remettre au général en secret, « par bonté ».",
        "[general.GetFirstName|U] commanded ten thousand men against me. Now he is at my gate with his family, seven chests, and a fever. He has been slandered at court; a eunuch, a forged letter, an imperial robe found in a cupboard where it had not been the day before. He knows every fort on the frontier, since he built them. The emperor is already writing to me. The letter is most amiable. Inside it is another, very small, to be handed to the general in secret, \"out of kindness\"."),
       [
           opt("Brûler la petite lettre et faire venir un médecin.", "Burn the small letter, and send for a doctor.", L(-20) + Z(5) + cmod("oumma_thughur_general_modifier", 15) + "add_courtier = scope:general\n" + like("general", "grateful", 80) + setv("general_here"), 50),
           opt("Le rendre, contre trois cents captifs.", "Give him back, against three hundred captives.", L(30) + Z(-10) + legit("minor_legitimacy_gain") + stress(compassionate="medium", just="major", callous="-minor"), 25),
           opt("Lui remettre la petite lettre, et regarder son visage.", "Hand him the small letter, and watch his face.",
               S.duel(15, "c", "intrigue", "scope:general", ("Il la lit à voix haute. C'est un pardon, et c'est un piège, et il le sait", "He reads it aloud. It is a pardon, and a trap, and he knows it", L(-5) + Z(10) + cmod("oumma_thughur_general_modifier", 25) + "add_courtier = scope:general\n" + setv("general_here")), ("Il sourit trop vite. Au matin, il est parti, et vos plans aussi", "He smiles too quickly. By morning he is gone, and so are your plans", L(10) + Z(-15) + "add_prestige = medium_prestige_loss\n")), 35),
       ], left=("root", "interested"), right=("scope:general", "worry"), theme="intrigue", bg="throne_room", trigger=GT, once=True,
       immediate=EMP + S.person("general", "Andronikos", 41, "faith:orthodox", "rite:byzantine_rite", "culture:greek", "education_martial_4", "just"))

    ev(16, ("Lettres en vers", "Letters in Verse"),
       ("Mon cousin [captive.GetFirstName] a été pris au bord d'un ruisseau, une flèche dans la cuisse, et depuis deux ans il écrit. Il écrit très bien. À sa mère d'abord, à qui il demande de ne pas venir au bord de la mer. À une colombe, posée sur sa fenêtre à Constantinople, à qui il propose d'échanger leurs peines. À moi enfin. C'est un poème sur la fidélité. Tout le monde l'a lu avant moi, on le chante au marché. Il y a un vers où il compte les années, et c'est exact.",
        "My cousin [captive.GetFirstName] was taken by a stream, with an arrow in his thigh, and for two years he has been writing. He writes very well. To his mother first, whom he asks not to come to the seashore. To a dove, perched on his window in Constantinople, with whom he offers to trade sorrows. To me, at last. It is a poem about loyalty. Everyone read it before I did, they sing it in the market. There is a line where he counts the years, and the count is right."),
       [
           opt("Payer. Lui seul, s'il le faut.", "Pay. For him alone, if need be.", pay("major") + L(5) + Z(-5) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n" + stress(greedy="medium"), 35, poor("major"), can_pay("major")),
           opt("Lui répondre la vérité : il rentrera avec tous les autres.", "Answer him truthfully: he will come home with all the others.", Z(15) + legit("medium_legitimacy_gain") + setv("cousin") + "add_stress = medium_stress_gain\n" + stress(just="-medium", honest="-minor"), 45),
           opt("Lui répondre en vers.", "Answer him in verse.", S.duel(16, "c", "learning", "medium_skill_rating", ("On chante les deux au marché, l'un après l'autre", "They sing both in the market, one after the other", Z(10) + "add_prestige = major_prestige_gain\n" + setv("cousin")), ("Le sien était meilleur", "His was better", "add_prestige = minor_prestige_loss\n" + setv("cousin"))), 25),
       ], left=("root", "reading"), right=("scope:captive", "sadness"), theme="family", bg="study", trigger=GT, once=True,
       immediate=S.person("captive", "Harith", 27, "scope:host.faith", "scope:host.rite", "scope:host.culture", "education_martial_3", "brave"))

    ev(17, ("Neuf feux", "Nine Fires"),
       ("Du haut de la forteresse que nous leur avons reprise, on voit le premier de leurs feux. Il y en a neuf, dit-on, de crête en crête, jusqu'au phare du palais. En une heure l'empereur sait que nous avons bougé. Un savant de chez eux a réglé deux horloges, une à chaque bout, pour que l'heure du feu dise de quelle nouvelle il s'agit. J'ai demandé à l'ingénieur s'il pouvait m'en faire autant. Il réfléchit. Il propose, pour commencer, d'éteindre le leur.",
        "From the top of the fortress we took back from them, we can see the first of their fires. There are nine, they say, from ridge to ridge, all the way to the lighthouse of the palace. Within an hour the emperor knows that we have stirred. One of their scholars set two clocks, one at each end, so that the hour of the fire tells which piece of news it is. I asked the engineer if he could make me the same. He thinks it over. He suggests, to begin with, putting theirs out."),
       [
           opt("Les nôtres, d'abord : une crête, un feu, un homme sobre.", "Ours, first: one ridge, one fire, one sober man.", pay("medium") + Z(5) + cmod("oumma_thughur_beacons_modifier", 25) + setv("beacons"), 45, poor("medium"), can_pay("medium")),
           opt("Allumer le leur. Tous les soirs. Pour rien.", "Light theirs. Every evening. For nothing.",
               S.duel(17, "b", "intrigue", "medium_skill_rating", ("Au dixième soir, plus personne ne regarde", "By the tenth evening, nobody is watching", Z(10) + L(-10) + "add_prestige = medium_prestige_gain\n" + setv("false_fires")), ("Au dixième soir, ils vous attendaient au pied du feu", "On the tenth evening, they were waiting for you at the foot of the fire", L(-15) + Z(-10))), 40),
           opt("Écrire au savant.", "Write to the scholar.", L(15) + "add_learning_lifestyle_xp = 1000\n" + stress(zealous="minor"), 25),
       ], left=("root", "survey"), theme="martial", bg="wilderness_mountains", trigger=GT, once=True)

    ev(18, ("La trêve des moissons", "The Harvest Truce"),
       ("Deux vieux sont venus, un de chaque côté, sur le même âne, à tour de rôle. Leurs villages partagent un ruisseau. Tous les étés l'un des deux brûle, puis l'autre. Ils ne se plaignent pas ; ils proposent que cette année on commence les expéditions trois semaines plus tard. « Après, dit le Grec, vous aurez davantage à brûler. » L'autre hoche la tête. Ils ont dû préparer la phrase en chemin.",
        "Two old men have come, one from each side, on the same donkey, taking turns. Their villages share a stream. Every summer one of the two burns, then the other. They are not complaining; they propose that this year the expeditions begin three weeks later. \"After that,\" says the Greek, \"you will have more to burn.\" The other nods. They must have prepared the sentence on the way."),
       [
           opt("Trois semaines. Tous les ans.", "Three weeks. Every year.", L(20) + Z(-10) + legit("minor_legitimacy_gain") + "add_stress = medium_stress_loss\n" + stress(compassionate="-medium"), 50, "ai_value_modifier = { ai_compassion = 0.4 }"),
           opt("Trois semaines, et vous me direz ce que vous voyez.", "Three weeks, and you will tell me what you see.", L(10) + setv("friend") + stress(deceitful="-minor"), 40),
           opt("L'été n'attend pas.", "Summer does not wait.", Z(10) + L(-10) + stress(compassionate="medium", zealous="-minor"), 25),
       ], left=("root", "personality_compassionate"), theme="diplomacy", bg="farmland", trigger=GT, once=True)

    ev(19, ("Le cinquième", "The Fifth"),
       ("Du butin, un cinquième va à Dieu, au Prophète, aux orphelins, aux pauvres et aux voyageurs. C'est dans le Livre. Les volontaires demandent qui, exactement, est le voyageur qui a acheté une troisième maison près des bains. Mon trésorier leur explique que les murs coûtent cher. L'un d'eux, un cordonnier d'Égypte, pose sur la table un bol d'argent, très bosselé. « C'est ma part. Quatre hommes pour ce bol. Montrez-moi où vous le mettez, c'est tout. »",
        "Of the spoils, a fifth goes to God, to the Prophet, to orphans, to the poor, and to travelers. It is in the Book. The volunteers wish to know who, exactly, is the traveler who has bought a third house near the baths. My treasurer explains to them that walls are expensive. One of them, a cobbler from Egypt, sets a silver bowl on the table, badly dented. \"This is my share. Four men for this bowl. Show me where you put it, that is all.\""),
       [
           opt("Ouvrir les comptes, sur la place, à voix haute.", "Open the accounts, in the square, aloud.", "remove_short_term_gold = minor_gold_value\n" + Z(20) + legit("medium_legitimacy_gain") + stress(just="-medium", greedy="medium"), 50, "ai_value_modifier = { ai_honor = 0.4 }"),
           opt("Le trésorier vend la maison près des bains.", "The treasurer sells the house near the baths.", "add_gold = minor_gold_value\n" + Z(10) + "add_dread = minor_dread_gain\n", 45),
           opt("C'est un très joli bol.", "It is a very pretty bowl.", "add_gold = medium_gold_value\n" + Z(-25) + stress(just="medium", greedy="-medium"), 15, "ai_value_modifier = { ai_greed = 0.5 }"),
       ], left=("root", "personality_rational"), theme="stewardship", bg="courtyard", trigger=GT + "scope:story.var:captives >= 15\n", once=True)

    ev(20, ("La mer", "The Sea"),
       ("[guest.GetFirstName|U] est né grec, on l'a pris enfant, et la mer ne lui a pas demandé sa religion. Il a cinquante-quatre navires neufs et une idée. Les villes de l'empire ont des murs du côté de la terre. Du côté de l'eau, elles ont des pêcheurs. Il a regardé la grande ville du nord, la deuxième de l'empire, pendant une fête de saint. Le mur du port, dit-il en montrant sa ceinture, m'arrive là.",
        "[guest.GetFirstName|U] was born Greek, was taken as a child, and the sea never asked him his religion. He has fifty-four new ships, and an idea. The cities of the empire have walls on the land side. On the water side, they have fishermen. He has looked at the great city of the north, the second of the empire, during a saint's feast. The harbor wall, he says, pointing at his belt, comes up to here."),
       [
           opt("Va.", "Go.", pay("major") + S.duel(20, "a", "martial", "medium_skill_rating",
               ("Vingt mille captifs, et l'empereur porte le deuil", "Twenty thousand captives, and the emperor wears mourning", C(45) + Z(25) + L(-35) + "add_gold = massive_gold_value\nadd_prestige = massive_prestige_gain\n"),
               ("Une tempête, et du feu sur l'eau", "A storm, and fire upon the water", Z(-15) + L(-20) + "add_prestige = major_prestige_loss\n")), 35, poor("major") + "\nai_value_modifier = { ai_boldness = 0.4 }", can_pay("major")),
           opt("Des îles. Commence par des îles.", "Islands. Begin with islands.", pay("minor") + C(15) + Z(5) + L(-15) + "add_gold = medium_gold_value\n", 40, "", can_pay("minor")),
           opt("Que les navires portent du bois et du blé.", "Let the ships carry timber and wheat.", L(10) + "add_gold = medium_gold_value\n" + stress(greedy="-minor", brave="minor"), 35),
       ], left=("root", "interested"), right=("scope:guest", "personality_bold"), theme="martial", bg="docks", trigger=GT + "current_date < 965.1.1", once=True,
       immediate=S.person("guest", "Bishr", 38, "scope:host.faith", "scope:host.rite", "culture:greek", "education_martial_4", "brave"))

    # Les décisions ---------------------------------------------------------------------
    ev(30, ("Où va l'été", "Where the Summer Goes"),
       ("La porte du nord est ouverte et les femmes ont tiré l'eau. On part à l'aube, on roule la nuit, on fait courir le bruit que l'on va ailleurs. Les guides ont étalé du sable sur une table et tracé trois chemins avec un doigt. Le premier est court et tout le monde le connaît. Le deuxième est long. Le troisième passe par un endroit que le guide appelle « l'escalier », et il ne sourit pas.",
        "The north gate is open, and the women have drawn the water. We leave at dawn, we march by night, we spread the word that we are going somewhere else. The guides have spread sand on a table and drawn three roads with a finger. The first is short, and everyone knows it. The second is long. The third goes through a place that the guide calls \"the staircase\", and he does not smile."),
       [
           opt("Le chemin court : les fermes, les troupeaux, et rentrer.", "The short road: the farms, the herds, and home.", Z(10) + L(-10) + C(15) + burn() + "add_gold = minor_gold_value\nadd_prestige = minor_prestige_gain\n" + stress(compassionate="medium"), 45),
           opt("Le long : une ville de l'empire.", "The long one: a city of the empire.",
               pay("minor") + S.duel(30, "b", "martial", "medium_skill_rating", ("La ville paie, et vous rapportez les battants de sa porte", "The city pays, and you bring back the leaves of its gate", Z(20) + L(-20) + C(30) + burn(10) + "add_gold = major_gold_value\nadd_prestige = major_prestige_gain\n"),
                                     ("Des feux sur toutes les crêtes. On rentre à pied", "Fires on every ridge. The way home is on foot", Z(-10) + L(-15) + "add_prestige = medium_prestige_loss\nincrease_wounds_effect = { REASON = battle }\n")), 40, "ai_value_modifier = { ai_boldness = 0.3 }", can_pay("minor")),
           opt("L'escalier. Et personne ne tousse.", "The staircase. And nobody coughs.",
               S.duel(30, "c", "intrigue", "medium_skill_rating", ("Vous sortez de la montagne dans la chambre du gouverneur", "You come out of the mountain into the governor's bedroom", Z(25) + L(-15) + C(25) + "add_prestige = major_prestige_gain\nadd_gold = medium_gold_value\n"),
                      ("Quelqu'un a toussé", "Somebody coughed", Z(-15) + C(-10) + "add_stress = medium_stress_gain\n")), 25),
           opt("Les feux ont menti dix soirs de suite. Par la grand-route.", "The fires have lied ten nights running. By the high road.", Z(20) + L(-20) + C(35) + burn(10) + "add_gold = major_gold_value\nadd_prestige = major_prestige_gain\nhidden_effect = { scope:story = { remove_variable = false_fires } }\n", 100, "", has("false_fires")),
       ], left=("root", "marshal"), theme="war", bg="army_camp", trigger=GT)

    ev(35, ("Deux ponts", "Two Bridges"),
       ("Un des leurs s'avance, un des nôtres s'avance. Ils se croisent au milieu de l'eau, chacun sur son pont, et ils ne se regardent pas. En arrivant, le nôtre crie que Dieu est grand et toute la rive répond. En face, on chante « Seigneur, prends pitié ». Cela dure sept jours. Le greffier appelle les noms. Il y a une petite fille qui ne parle que le grec et que sa grand-mère, de ce côté, appelle Fatima. Il y a un homme qui, arrivé au milieu, s'est assis.",
        "One of theirs steps forward, one of ours steps forward. They pass in the middle of the water, each on his bridge, and do not look at each other. On arriving, ours cries out that God is great, and the whole bank answers. On the far side, they sing \"Lord, have mercy\". It lasts seven days. The clerk calls out the names. There is a little girl who speaks only Greek and whom her grandmother, on this side, calls Fatima. There is a man who, having reached the middle, has sat down."),
       [
           opt("Un pour un. Jusqu'au dernier.", "One for one. Down to the last.", C(-25) + L(25) + Z(-5) + legit("medium_legitimacy_gain") + "add_piety = major_piety_gain\nadd_stress = medium_stress_loss\n", 55),
           opt("Rendre aussi ceux qui restent. Sans contrepartie.", "Give back those who are left as well. For nothing.", C(-60) + L(40) + Z(-15) + "add_piety = massive_piety_gain\n" + stress(compassionate="-major", greedy="medium", zealous="minor"), 25, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Demander à chacun ce qu'il croit, avant de le laisser rentrer.", "Ask each one what he believes, before letting him home.", C(-20) + L(5) + "add_piety = medium_piety_gain\n" + legit("medium_legitimacy_loss") + stress(zealous="-medium", compassionate="medium", just="medium"), 10),
           opt("Mon cousin est le quarantième. Je compte.", "My cousin is the fortieth. I am counting.", C(-25) + L(25) + "add_stress = major_stress_loss\nadd_prestige = major_prestige_gain\n" + S.tip("cousin_home", "[captive.GetFirstName|U] rentre à votre cour.", "[captive.GetFirstName|U] comes home to your court.", "scope:captive ?= { add_opinion = { target = root modifier = love_opinion opinion = 60 } }\nif = {\n\tlimit = { exists = scope:captive }\n\tadd_courtier = scope:captive\n}\nscope:story = { remove_variable = cousin }\n"), 100, "", has("cousin") + alive("captive")),
       ], left=("root", "personality_compassionate"), theme="diplomacy", bg="bp3_riverside", trigger=GT, immediate=ref("captive"))

    ev(37, ("La cuisine commune", "The Common Kitchen"),
       ("J'ai visité les maisons. Chez les Khurasaniens on discute, chez les Yéménites on chante, chez les Maghrébins on répare une selle à six. Un notaire de Basra, qui n'a jamais tenu de sabre, tient les registres des morts et écrit aux familles. Il écrit à toutes la même chose : qu'il était de bonne humeur la veille. Il me demande du papier. Il lui en faut beaucoup.",
        "I have visited the houses. Among the Khurasanis they argue, among the Yemenis they sing, among the Maghrebis six of them are mending one saddle. A notary from Basra, who has never held a sword, keeps the register of the dead and writes to the families. He writes the same thing to all of them: that he was in good spirits the evening before. He asks me for paper. He needs a great deal of it."),
       [
           opt("Un toit neuf, un puits, et du papier.", "A new roof, a well, and paper.", pay("medium") + Z(20) + cmod("oumma_thughur_houses_modifier", 20) + "add_piety = medium_piety_gain\n", 55, poor("medium")),
           opt("Que les villes de l'islam paient leur part. J'écrirai moi-même.", "Let the cities of Islam pay their share. I shall write myself.",
               S.duel(37, "b", "diplomacy", "decent_skill_rating", ("L'or arrive de villes que vous ne sauriez pas placer sur une carte", "Gold comes in from cities you could not place on a map", Z(20) + "add_gold = medium_gold_value\n"), ("On vous répond par de très belles prières", "They answer with very beautiful prayers", Z(5) + "add_piety = minor_piety_gain\n")), 45),
       ], left=("root", "writing"), theme="faith", bg="courtyard", trigger=GT)

    ev(39, ("Des semences dans les bagages", "Seed in the Baggage"),
       ("Le cordonnier, le notaire, le vieux de Bukhara : tout le monde a remarqué la même chose. D'habitude on emporte des cordes, pour ramener. Cette fois les mulets portent des sacs de semence, des meules, une porte de four. Personne ne m'a rien demandé. Mais ce soir, dans la maison du Sistan, ils ont démonté le toit pour garder les poutres.",
        "The cobbler, the notary, the old man of Bukhara: everyone has noticed the same thing. As a rule we take ropes, for bringing things back. This time the mules carry sacks of seed, millstones, the door of an oven. Nobody has asked me anything. But this evening, in the house of Sistan, they took down the roof to keep the beams."),
       [
           opt("Au-delà des cols, et sans billet de retour.", "Beyond the passes, and not to return.", "oumma_thughur_push_effect = yes\n" + Z(10) + L(-30) + stress(brave="-medium", craven="major"), 90),
           opt("Remettez ce toit.", "Put that roof back.", Z(-20) + "add_stress = medium_stress_loss\n", 10),
       ], left=("root", "personality_bold"), theme="war", bg="ep3_city_gate", trigger=GT + "oumma_thughur_theme_near_trigger = yes")

    # La guerre de l'empereur -------------------------------------------------------------
    ev(100, ("La question d'Orient", "The Question of the East"),
       ("Le domestique des Écoles a étalé une peau de bœuf sur la table et dessiné les cols au charbon. Depuis deux siècles, dit-il, ils passent quand ils veulent, ils prennent les gens au milieu des vêpres, et nous rachetons au printemps ce que l'on nous a volé en été. Il ne propose pas de les punir. Il propose de prendre la ville d'où ils partent et de fermer la porte. Il a calculé le prix du foin. C'est cela qui m'inquiète : d'habitude, ils parlent de gloire.",
        "The Domestic of the Schools has spread an oxhide on the table and drawn the passes in charcoal. For two centuries, he says, they have come through as they pleased, taken people in the middle of vespers, and in spring we buy back what was stolen from us in summer. He does not propose to punish them. He proposes to take the city they set out from, and close the door. He has worked out the price of the hay. That is what worries me: as a rule, they talk of glory."),
       [
           opt("Achetez le foin.", "Buy the hay.", "oumma_thughur_rum_march_effect = yes\n", 75),
           opt("Encore un échange, encore un printemps.", "One more exchange, one more spring.", S.tip("rum_waits", "La parole du Lamos se relève un peu.", "The word of the Lamos recovers a little.", "scope:story ?= {\n\tchange_variable = { name = lamos add = 15 }\n\tclamp_variable = { name = lamos min = 0 max = 100 }\n}\n") + "add_prestige = minor_prestige_loss\n", 25),
       ], left=("root", "thinking"), theme="emperor", bg="ep3_byzantium_throneroom", trigger="exists = scope:story\nscope:story.story_owner ?= { is_alive = yes is_landed = yes }\n")

    ev(101, ("Ils font leur moisson chez nous", "They Are Reaping Our Harvest"),
       ("Trois feux sur la crête. Les paysans rentrent par la porte du nord avec leurs lits sur la tête. En bas, dans la plaine, l'armée de l'empereur ne monte pas de machines, ne crie pas, n'insulte personne. Elle fauche. En rang, le blé vert, méthodiquement, jusqu'à la rivière. Le vieux de Bukhara regarde cela sans rien dire, puis il va compter les ânes.",
        "Three fires on the ridge. The peasants come in by the north gate with their beds on their heads. Down on the plain, the emperor's army is not setting up engines, not shouting, insulting nobody. It is mowing. In a line, the green wheat, methodically, as far as the river. The old man of Bukhara watches this without a word, then goes off to count the donkeys."),
       [
           opt("Rationner dès ce soir. Moi le premier.", "Rationing from tonight. Myself first.", Z(10) + legit("medium_legitimacy_gain") + stress(gluttonous="major", temperate="-minor"), 50),
           opt("Sortir. Leur prendre les faux.", "Go out. Take the scythes from them.",
               S.duel(101, "b", "martial", "medium_skill_rating", ("Ils laissent quatre cents faux et la moitié du blé", "They leave behind four hundred scythes and half the wheat", Z(20) + "add_prestige = major_prestige_gain\n"), ("Leur cavalerie de fer attendait derrière les gerbes", "Their iron cavalry was waiting behind the sheaves", Z(-15) + "top_liege = { add_character_modifier = { modifier = oumma_thughur_famine_modifier years = 1 } }\n")), 40, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Nos feux ont parlé il y a trois jours. Le blé est déjà dedans.", "Our fires spoke three days ago. The wheat is already inside.", Z(15) + "add_prestige = medium_prestige_gain\nadd_stress = medium_stress_loss\n", 100, "", has("beacons")),
       ], left=("root", "war_defender"), theme="war", bg="ep3_city_gate", trigger=GT)

    ev(110, ("Cinq mille Khurasaniens", "Five Thousand Khurasanis"),
       ("Ils ont marché depuis Nishapur, un vieux cheikh en tête, avec des tambours. Ils sont cinq mille, admirables, et ils ont faim. Il n'y a plus de pain ici depuis dix jours. Ils veulent se battre tout de suite. L'ennemi, qui les a vus arriver, s'est retiré de deux étapes, et il attend, à côté de ses charrettes de farine, que cinq mille héros aient fini de manger ce qui nous reste.",
        "They have marched from Nishapur, an old sheikh at their head, with drums. There are five thousand of them, they are splendid, and they are hungry. There has been no bread here for ten days. They want to fight at once. The enemy, who saw them coming, has withdrawn two stages, and is waiting, beside his wagons of flour, for five thousand heroes to finish eating what we have left."),
       [
           opt("Marcher avec eux, demain, le ventre vide.", "March with them, tomorrow, on empty stomachs.",
               S.duel(110, "a", "martial", "medium_skill_rating", ("Les charrettes de farine changent de camp", "The flour wagons change sides", Z(25) + "add_prestige = massive_prestige_gain\n"), ("L'ennemi recule encore d'une étape, et la route est longue", "The enemy falls back one more stage, and the road is long", Z(-20))), 40, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Nourrir le cheikh et ses hommes. Payer le blé trois fois son prix.", "Feed the sheikh and his men. Pay three times the price for the wheat.", pay("medium") + Z(20) + "add_piety = medium_piety_gain\n", 50, poor("medium"), can_pay("medium")),
           opt("Les remercier. Leur demander de rentrer.", "Thank them. Ask them to go home.", Z(-15) + legit("minor_legitimacy_gain") + stress(honest="-minor", zealous="medium"), 25),
       ], left=("root", "stress"), theme="war", bg="ep3_city_gate", trigger=WAR, once=True)

    ev(111, ("Le coin de fer", "The Wedge of Iron"),
       ("Je les avais vus en dessin. Ils avancent au pas. Pas un trot, pas un cri. Douze rangs en triangle, l'homme et le cheval sous la même ferraille, on ne voit que les yeux, et pas toujours. Mes archers tirent et cela fait un bruit de pluie sur un toit. Un des volontaires, celui qui chante, a cessé de chanter. Il me demande par où cela se mange.",
        "I had seen them in drawings. They advance at a walk. Not a trot, not a shout. Twelve ranks in a triangle, man and horse under the same scrap iron, you can see only the eyes, and not always. My archers shoot, and it sounds like rain on a roof. One of the volunteers, the one who sings, has stopped singing. He asks me which end of it one eats."),
       [
           opt("Par les pattes. À pied, sous les chevaux, avec des couteaux.", "By the legs. On foot, under the horses, with knives.",
               S.duel(111, "a", "prowess", "decent_skill_rating", ("Le triangle s'arrête. Il n'est pas fait pour s'arrêter", "The triangle stops. It is not made for stopping", Z(20) + "add_prestige = massive_prestige_gain\n"), ("Vous vous réveillez sous un cheval", "You wake up under a horse", "increase_wounds_effect = { REASON = battle }\n" + Z(-10))) + stress(craven="major", brave="-medium"), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("S'ouvrir. Laisser passer le fer, et refermer sur ceux qui suivent.", "Open up. Let the iron through, and close on those behind.",
               S.duel(111, "b", "martial", "medium_skill_rating", ("Le fer cherche un ennemi, et n'en trouve plus", "The iron looks for an enemy, and finds none", Z(15) + "add_prestige = major_prestige_gain\n"), ("On s'ouvre très bien. On ne se referme pas", "The ranks open very well. They do not close", Z(-15))), 45),
           opt("Le général sait où le harnais s'attache.", "The general knows where the harness is fastened.", Z(15) + "add_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n", 100, "", has("general_here") + alive("general")),
       ], left=("root", "shock"), theme="battle", bg="battlefield", trigger=WAR, immediate=ref("general"), once=True)

    ev(112, ("Le défilé, au retour", "The Defile, on the Way Back"),
       ("Une colonne de l'empereur a pris une mosquée de village, trois hameaux et trop de vaches. Elle remonte par la gorge avec tout cela, et une gorge pleine de vaches est une chose merveilleuse. Nous sommes en haut, avec des pierres. Au milieu de la colonne il y a aussi nos gens, attachés par dix. On voit les robes de couleur.",
        "One of the emperor's columns has taken a village mosque, three hamlets, and too many cows. It is climbing back through the gorge with all of it, and a gorge full of cows is a marvelous thing. We are above, with stones. In the middle of the column are our own people as well, tied in tens. You can see the colored robes."),
       [
           opt("Les pierres.", "The stones.", Z(15) + "add_prestige = major_prestige_gain\nadd_dread = medium_dread_gain\n" + C(10) + stress(compassionate="major", callous="-minor"), 35),
           opt("Descendre à la nuit et couper les cordes.", "Go down at night and cut the ropes.",
               S.duel(112, "b", "intrigue", "medium_skill_rating", ("Au matin il leur reste les vaches", "By morning they have only the cows left", Z(20) + "add_piety = major_piety_gain\n" + legit("medium_legitimacy_gain")), ("Une vache a meuglé", "A cow lowed", Z(-10) + "increase_wounds_effect = { REASON = battle }\n")), 45),
           opt("L'homme de la source tient l'autre bout de la gorge. Lui parler.", "The man of the spring holds the far end of the gorge. Talk to him.", L(15) + Z(5) + "add_stress = medium_stress_loss\nadd_piety = medium_piety_gain\n", 80, "", has("friend") + alive("akrites")),
       ], left=("root", "aggressive_sword"), theme="war", bg="wilderness_mountains", trigger=WAR, immediate=ref("akrites"), once=True)

    ev(113, ("L'âne à soixante dinars", "A Donkey for Sixty Dinars"),
       ("On ne vend plus les ânes entiers. Le juge a fixé le prix de la tête et celui des côtes, puis il a renoncé. Hier un homme a offert sa maison contre un sac d'orge ; le vendeur a refusé, il en avait déjà trois. Et pourtant, à l'aube, aux cinq portes, il y a du monde sur le mur. Le notaire est mort. Quelqu'un a pris son registre et a écrit, de la même écriture appliquée, qu'il était de bonne humeur la veille.",
        "Donkeys are no longer sold whole. The judge set a price for the head and one for the ribs, then gave up. Yesterday a man offered his house for a sack of barley; the seller refused, he already had three. And yet at dawn, at the five gates, there are people on the wall. The notary is dead. Someone has picked up his register and written, in the same careful hand, that he was in good spirits the evening before."),
       [
           opt("Ouvrir ma cuisine, puis mon écurie.", "Open my kitchen, then my stable.", Z(20) + legit("major_legitimacy_gain") + "add_stress = medium_stress_gain\n" + stress(greedy="medium", generous="-medium"), 50),
           opt("Faire sortir les enfants par la mer.", "Send the children out by sea.", pay("medium") + Z(5) + "add_piety = major_piety_gain\n" + stress(compassionate="-major"), 45, poor("medium"), can_pay("medium")),
           opt("Un navire de blé pour qui en aura le prix.", "A shipload of wheat, for whoever can pay.", "add_gold = major_gold_value\n" + Z(-25) + legit("medium_legitimacy_loss") + stress(greedy="-medium", compassionate="major"), 15, "ai_value_modifier = { ai_greed = 0.5 }"),
       ], left=("root", "sadness"), theme="war", bg="market", trigger=WAR, once=True)

    ev(114, ("Deux langues sous la tente", "Two Languages in the Tent"),
       ("Leur négociateur et le mien ont appris le grec chez la même vieille, à Mélitène, à dix ans d'intervalle. Ils ont commencé par parler d'elle. Au bout de deux heures ils ont une proposition. L'armée rentre, la ville reste à son maître, on rase deux forts, on ouvre le pont aux marchands, et cette paix durera jusqu'à ce que quelqu'un d'important ait besoin d'une victoire.",
        "Their negotiator and mine learned Greek from the same old woman, in Melitene, ten years apart. They began by talking about her. After two hours they have a proposal. The army goes home, the city stays with its master, two forts are razed, the bridge is opened to merchants, and this peace will last until somebody important needs a victory."),
       [
           opt("Rasez les forts. Ouvrez le pont.", "Raze the forts. Open the bridge.", L(35) + Z(-20) + "add_prestige = medium_prestige_loss\n" + S.tip("rum_peace", "La guerre prend fin sans vainqueur.", "The war ends with no winner.", "scope:story = { remove_variable = war }\ntitle:e_byzantium.holder = {\n" + ind(war_end(RUM, "attacker", "white_peace"), 1) + "}\ntrigger_event = { id = oumma_thughur.0220 days = 8 }\n"), 35, "modifier = { add = 30 scope:story.var:zeal <= 35 }"),
           opt("Les forts restent debout.", "The forts stay standing.", Z(10) + "add_prestige = medium_prestige_gain\n", 50),
           opt("Demander des nouvelles de la vieille.", "Ask after the old woman.", L(10) + "add_stress = medium_stress_loss\n", 25),
       ], left=("root", "thinking"), theme="diplomacy", bg="ep3_military_tent", trigger=WAR + "title:e_byzantium.holder = {\n\tany_character_war = {\n\t\tusing_cb = oumma_thughur_rum_war\n\t\tprimary_attacker = prev\n\t}\n}\n" + "is_independent_ruler = yes\n", once=True)

    ev(115, ("Le secours est en route", "Help Is on the Way"),
       ("Nous avons écrit à Bagdad, en Égypte, à Mossoul, à un cousin de Damas. Bagdad répond par une prière publique. Mossoul répond qu'elle est notre sœur. D'Égypte, un capitaine jure qu'une flotte a pris la mer avec du grain, qu'il l'a vue, qu'elle est à dix jours, à huit, que le vent est contraire. Les gens montent sur la tour du port le soir. Ils ont commencé à distinguer des voiles.",
        "We have written to Baghdad, to Egypt, to Mosul, to a cousin in Damascus. Baghdad answers with public prayers. Mosul answers that it is our sister. From Egypt, a captain swears that a fleet has put to sea with grain, that he saw it, that it is ten days away, eight, that the wind is against it. People climb the harbor tower in the evening. They have begun to make out sails."),
       [
           opt("Tenir dix jours. Je l'ai promis à voix haute.", "Hold for ten days. I promised it aloud.",
               S.chances(115, "a", (45, "modifier = { add = 20 scope:story.var:zeal >= 60 }\n", "Au neuvième jour, les voiles sont vraies", "On the ninth day, the sails are real", Z(30) + legit("major_legitimacy_gain") + "top_liege = { remove_character_modifier = oumma_thughur_famine_modifier }\n"),
                         (55, "", "Au onzième jour, il n'y a que la mer", "On the eleventh day, there is only the sea", Z(-20) + legit("medium_legitimacy_loss"))), 45),
           opt("Leur dire que personne ne viendra.", "Tell them that nobody is coming.", Z(5) + legit("minor_legitimacy_gain") + "add_stress = major_stress_gain\n" + stress(honest="-medium", deceitful="medium"), 40),
           opt("Monter sur la tour avec eux.", "Climb the tower with them.", Z(10) + "add_stress = minor_stress_loss\n", 30),
       ], left=("root", "worry"), theme="war", bg="docks", trigger=WAR, once=True)

    ev(140, ("Les cheveux coupés", "Shorn Heads"),
       ("Ils ont interrompu le prêche. Des gens de la frontière, la tête rasée, avec des femmes, des livres brûlés dans un drap. Ils ne demandent pas d'argent. L'un d'eux a crié : « Vous mangez ? » et toute la mosquée a pleuré. Depuis, la foule a ouvert les prisons, brûlé un pont et jeté dans le Tigre les registres des impôts, ce qui n'aide pas la frontière, mais on sent bien que l'intention y est.",
        "They interrupted the sermon. People from the frontier, their heads shaved, with women, with burnt books in a sheet. They are not asking for money. One of them cried out: \"Are you eating?\" and the whole mosque wept. Since then, the crowd has opened the prisons, burned a bridge, and thrown the tax registers into the river, which does not help the frontier, but one can tell the intention is there."),
       [
           opt("De l'or, des armes, et mon meilleur général.", "Gold, weapons, and my best general.", pay("major") + legit("major_legitimacy_gain") + "add_piety = major_piety_gain\n" + S.tip("caliph_helps", "Les défenseurs de la frontière reçoivent des volontaires et de l'or.", "The defenders of the frontier receive volunteers and gold.", "scope:defender ?= {\n\tadd_gold = 200\n" + ind(army("oumma_thughur_ghazi_army", "oumma_thughur_ghazi_levies", [("light_horsemen", 6)], "capital_province"), 1) + "}\n"), 45, poor("major"), can_pay("major")),
           opt("Une prière publique, et moi au premier rang.", "Public prayers, with myself in the front row.", "add_piety = medium_piety_gain\n" + S.tip("caliph_prays", "L'ardeur des marches monte un peu.", "The zeal of the marches rises a little.", "scope:story ?= {\n\tchange_variable = { name = zeal add = 10 }\n\tclamp_variable = { name = zeal min = 0 max = 100 }\n}\n"), 45),
           opt("Rétablir l'ordre. Et repêcher les registres.", "Restore order. And fish out the registers.", "add_dread = medium_dread_gain\n" + legit("major_legitimacy_loss") + stress(compassionate="medium"), 25),
       ], left=("root", "shame"), theme="faith", bg="temple_mosque", trigger="is_landed = yes\nexists = scope:story\n")

    # Les fins --------------------------------------------------------------------------
    ev(210, ("Ils repassent les cols", "Back over the Passes"),
       ("Il ne reste sur la plaine que des ronds d'herbe jaune où il y avait des tentes. Les gens sortent par les cinq portes et ne font rien de particulier. Ils marchent. L'un d'eux ramasse une faux oubliée, l'essaie, la garde. Le vieux de Bukhara est monté sur le mur avec une chaise. Il a servi sous sept émirs, dit-il à qui veut l'entendre. Il dit le chiffre en me regardant.",
        "Nothing is left on the plain but rings of yellow grass where there were tents. People go out by the five gates and do nothing in particular. They walk. One of them picks up a forgotten scythe, tries it, keeps it. The old man of Bukhara has gone up on the wall with a chair. He has served under seven emirs, he says to anyone who will listen. He looks at me as he says the number."),
       [
           opt("Semer. Tout de suite. Il reste trois semaines.", "Sow. At once. There are three weeks left.", Z(10) + C(20) + legit("major_legitimacy_gain") + "add_prestige = massive_prestige_gain\nadd_stress = major_stress_loss\n", 50),
           opt("Les suivre jusqu'au col, et au-delà.", "Follow them to the pass, and beyond.", Z(25) + L(-10) + C(25) + burn(10) + "add_prestige = massive_prestige_gain\nadd_gold = major_gold_value\n" + stress(patient="minor", wrathful="-minor"), 45, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Renvoyer leurs blessés, soignés, par le pont.", "Send back their wounded, healed, over the bridge.", L(35) + legit("medium_legitimacy_gain") + "add_piety = major_piety_gain\nadd_prestige = major_prestige_gain\n" + stress(compassionate="-major", vengeful="medium"), 35, "ai_value_modifier = { ai_compassion = 0.4 }"),
       ], left=("root", "war_over_win"), theme="war", bg="ep3_city_gate", trigger=GT)

    ev(211, ("Les deux lances", "The Two Lances"),
       ("L'empereur a fait planter deux lances devant la porte. À la première iront ceux qui veulent rester : ils garderont leur maison, paieront l'impôt et feront attention à ce qu'ils disent. À la seconde, ceux qui veulent partir : on les escortera jusqu'en pays ami avec ce qu'ils peuvent porter. C'est honnête. Cela dure tout un jour. Des femmes ont essayé une lance, puis l'autre. Le vieux de Bukhara est allé s'asseoir exactement entre les deux, et il a fallu l'y laisser.",
        "The emperor has had two lances planted before the gate. To the first will go those who wish to stay: they will keep their house, pay the tax, and be careful what they say. To the second, those who wish to leave: they will be escorted to friendly country with whatever they can carry. It is fair. It lasts a whole day. Some women tried one lance, then the other. The old man of Bukhara went and sat down exactly between the two, and he had to be left there."),
       [
           opt("Porter ce que l'on peut. Prendre le registre des morts.", "Carry what one can. Take the register of the dead.", "add_piety = major_piety_gain\n" + cmod("oumma_thughur_exile_modifier", 15) + "add_character_modifier = { modifier = oumma_claim_hunted_modifier years = 3 }\n" + stress(brave="medium") + QUIET, 60),
           opt("Monter une dernière fois sur la chaire, et ne pas en redescendre.", "Go up into the pulpit one last time, and not come down.",
               S.chances(211, "b", (50, "", "L'empereur vous écoute jusqu'au bout, puis il vous fait raccompagner", "The emperor hears you to the end, then has you escorted out", "add_piety = massive_piety_gain\nadd_prestige = major_prestige_gain\n"),
                         (50, "", "Ses hommes n'aiment pas les sermons", "His men do not care for sermons", "add_piety = massive_piety_gain\nincrease_wounds_effect = { REASON = battle }\n")) + stress(craven="major", zealous="-major") + QUIET, 25, "ai_value_modifier = { ai_zeal = 0.4 }"),
       ], left=("root", "grief"), right=("scope:emperor", "personality_honorable"), theme="war", bg="ep3_city_gate", trigger=GT, immediate=EMP)

    ev(212, ("De l'autre côté", "On the Other Side"),
       ("Le four marche. C'est la première chose que l'on a remontée, avant le mur. Les gens d'ici sont venus voir. Ils parlent grec entre eux, arménien aux bêtes et, avec nous, une chose qui s'invente au fur et à mesure et où il y a déjà quarante mots, dont « pain » et « demain ». Un enfant m'a demandé si nous étions les Romains. Je lui ai répondu que non. Il a réfléchi, et il a voulu savoir qui l'était, alors.",
        "The oven works. It is the first thing we rebuilt, before the wall. The people of the place came to see. They speak Greek among themselves, Armenian to the animals and, with us, something that is being made up as we go along and already has forty words, among them \"bread\" and \"tomorrow\". A child asked me if we were the Romans. I told him we were not. He thought about it, and wanted to know who was, then."),
       [
           opt("« Nous, dans un moment. »", "\"We shall be, in a moment.\"", cmod("oumma_thughur_themes_modifier", 40) + "add_prestige = massive_prestige_gain\nhouse ?= { add_house_modifier = { modifier = oumma_thughur_themes_modifier years = 50 } }\n" + stress(ambitious="-medium") + QUIET, 50),
           opt("« Ceux qui réparent la route. »", "\"Whoever mends the road.\"", cmod("oumma_thughur_themes_modifier", 40) + legit("major_legitimacy_gain") + "add_stress = medium_stress_loss\nadd_piety = major_piety_gain\n" + QUIET, 50),
           opt("Il reste d'autres cols.", "There are other passes.", Z(-20) + "add_prestige = major_prestige_gain\n", 35),
       ], left=("root", "personality_content"), theme="realm", bg="village", trigger=GT, immediate=lg("thughur_end", "|how=themes"))

    ev(220, ("Match nul", "Even"),
       ("L'armée est rentrée, la leur aussi. On a perdu un fort et gagné un puits. Sur la route du col, les deux arrière-gardes se sont suivies pendant une journée entière à portée de voix, trop fatiguées pour se battre, et vers le soir quelqu'un a commencé une chanson que les deux connaissaient. Mon rapport au suzerain parlera d'une victoire. J'imagine que le sien aussi.",
        "The army has gone home, and so has theirs. We lost a fort and gained a well. On the road to the pass, the two rearguards followed each other for a whole day within earshot, too tired to fight, and toward evening somebody started a song that both sides knew. My report will speak of a victory. I imagine that theirs will too."),
       [
           opt("Réparer ce qui peut l'être.", "Repair what can be repaired.", Z(5) + L(10) + "add_stress = minor_stress_loss\n", 50),
           opt("Demander les paroles.", "Ask for the words.", L(20) + "add_stress = medium_stress_loss\n" + stress(zealous="minor"), 35),
           opt("C'était une victoire.", "It was a victory.", Z(10) + "add_prestige = medium_prestige_gain\n" + stress(honest="minor", deceitful="-minor"), 35),
       ], left=("root", "personality_cynical"), theme="war", bg="wilderness_mountains", trigger=GT)

    ev(200, ("Le pont", "The Bridge"),
       ("Au bord du Lamos, on démontait les deux ponts après chaque échange. Cette année, personne n'a donné l'ordre. Une femme y vend des beignets. Le douanier de l'empereur et le mien partagent la même guérite, à cause de la pluie, et le même poêle, à cause du reste. J'ai un traité de trente articles, très beau. Celui qui marche vraiment, c'est le trente et unième, que personne n'a écrit : on prévient avant.",
        "On the bank of the Lamos, the two bridges used to be taken down after every exchange. This year, nobody gave the order. A woman sells fritters there. The emperor's customs officer and mine share one hut, because of the rain, and one stove, because of everything else. I have a treaty in thirty articles, very handsome. The one that really works is the thirty-first, which nobody wrote: you give warning first."),
       [
           opt("Un beignet de chaque côté.", "One fritter from each side.", cmod("oumma_thughur_customs_modifier", 40) + "add_gold = major_gold_value\n" + legit("medium_legitimacy_gain") + "add_stress = major_stress_loss\nadd_prestige = major_prestige_gain\n" + QUIET, 60),
           opt("Bâtir le pont en pierre.", "Build the bridge in stone.", pay("major") + cmod("oumma_thughur_customs_modifier", 80) + "house ?= { add_house_modifier = { modifier = oumma_thughur_customs_modifier years = 60 } }\nadd_prestige = massive_prestige_gain\n" + QUIET, 40, poor("major"), can_pay("major")),
       ], left=("root", "personality_content"), theme="diplomacy", bg="bp3_riverside", trigger=GT)

    ev(201, ("La porte que l'on nomme", "The Gate That Has a Name"),
       ("Un enfant de la ville m'a demandé, hier, ce qu'il y avait avant la guerre. J'ai cherché quelqu'un d'assez vieux pour lui répondre et je n'ai trouvé personne. Il y a vingt maisons, vingt cuisines, un registre à dix volumes. On vient de Samarcande pour voir la porte du nord. Un marchand vend de petites portes en terre cuite. La montagne n'a pas bougé d'un doigt, ni eux, ni nous, et tout cela tient debout, comme une voûte, parce que des deux côtés on pousse.",
        "Yesterday a child of the city asked me what there was before the war. I looked for someone old enough to answer him, and found nobody. There are twenty houses, twenty kitchens, a register in ten volumes. People come from Samarkand to see the north gate. A merchant sells little gates of baked clay. The mountain has not moved an inch, nor have they, nor have we, and it all stands up, like a vault, because both sides are pushing."),
       [
           opt("Que l'on pousse encore cent ans.", "May they push for another hundred years.", cmod("oumma_thughur_gate_modifier", 50) + "add_piety = massive_piety_gain\nadd_prestige = major_prestige_gain\nhouse ?= { add_house_modifier = { modifier = oumma_thughur_gate_modifier years = 50 } }\n" + QUIET, 60),
           opt("Lui acheter une petite porte.", "Buy a little gate.", cmod("oumma_thughur_gate_modifier", 30) + "add_stress = major_stress_loss\nadd_piety = major_piety_gain\n" + QUIET, 40),
       ], left=("root", "personality_honorable"), theme="faith", bg="ep3_city_gate", trigger=GT)

    ev(202, ("De l'herbe", "Grass"),
       ("La maison du Sistan est fermée, celle de Kufa a été vendue, enfin, pour payer ses dettes. La dame de Bagdad est morte et ses héritiers n'aiment pas les chevaux. Dans la rue des volontaires, l'herbe pousse entre les dalles, une herbe très fine. Le vieux de Bukhara la fait brouter par une chèvre. L'ennemi ne vient plus non plus. Il a d'autres soucis, dit-on, et cela m'a presque vexé.",
        "The house of Sistan is closed, the one of Kufa has been sold, at last, to pay its debts. The lady of Baghdad is dead, and her heirs do not care for horses. In the street of the volunteers, grass is growing between the paving stones, a very fine grass. The old man of Bukhara has a goat graze on it. The enemy no longer comes either. He has other worries, they say, and I was almost offended."),
       [
           opt("Donner les maisons à qui voudra y vivre.", "Give the houses to whoever will live in them.", "capital_county ?= { change_prosperity_level = 3 }\n" + legit("minor_legitimacy_gain") + "add_stress = medium_stress_loss\n" + QUIET, 55),
           opt("Garder la clé du nord sur moi.", "Keep the north key on me.", "add_piety = medium_piety_gain\nadd_prestige = minor_prestige_gain\n" + QUIET, 45),
       ], left=("root", "sadness"), theme="realm", bg="alley_day", trigger=GT)
    S.heir_hook()


def main():
    scripts()
    events()
    S.write_events("events/oumma_thughur_events.txt")
    write_loc(S.L, NS)
    print("Taurus écrit :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
