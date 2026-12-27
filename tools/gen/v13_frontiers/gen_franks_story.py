"""Récit « La réponse aux Francs » (0.16.0) : la croisade vue de l'autre côté.

Deux parties. 1) Pendant une croisade du jeu, le souverain attaqué et ses voisins reçoivent des évènements et de vrais
renforts. 2) Quand des Francs tiennent Jérusalem, le plus fort souverain musulman de Syrie, de Djézireh ou d'Égypte porte
le récit. Deux jauges, l'union des émirs et l'appel au jihad, qui se contrarient souvent. À 110 à elles deux, il peut
marcher sur Jérusalem, dans une vraie guerre. Le récit passe au plus fort suivant s'il meurt, comme de Zengi à Nur
al-Din puis à Saladin. Après la victoire, un roi vient de la mer reprendre la côte.

Sources des scènes : Ibn al-Athir et Ibn al-Jawzi (le cadi de Damas à Bagdad en 1099, la chaire brisée de 1111), Sulami
(1105), Usama ibn Munqidh, Ibn Jubayr (1184), Ibn Shaddad (le nageur d'Acre, la neige et les fruits, Jaffa 1192), Imad
al-Din (Hattin, la rançon de Jérusalem, la chaire d'Alep), Ibn Wasil (l'empereur qui parlait arabe, 1229).
Le poignard sur le lit est une histoire célèbre et invérifiable ; elle est racontée comme une menace, sans magie.

    python3 tools/gen/v13_frontiers/gen_franks_story.py
"""
from frontier_common import (GT, Frontier, alive, army, beat, can_pay, cmod, cycle, decision, has, hasnt, horde_start, ind, legit, lg,
                             like, modifiers, opt, pay, pool, poor, pulse, ref, setv, stress, war_cb, war_end, war_texts, write_loc)

NS = "oumma_franks"
KEY = "oumma_story_franks"
S = Frontier(NS, "gen_franks_story.py", {
    "unity": ("Union des émirs", "Unity of the Emirs", 1, ""),
    "fervor": ("Appel au jihad", "Call to Jihad", 1, ""),
}, KEY)
U = lambda n: S.g("unity", n)   # noqa: E731
F = lambda n: S.g("fervor", n)  # noqa: E731
QUDS = "oumma_franks_quds_war"
SEA = "oumma_franks_sea_war"
WAR = GT + has("war")
WAIT = GT + "scope:story.var:phase = 1\n"
WON = GT + "scope:story.var:phase = 2\n"
SEAWAR = GT + has("sea_war")
KING = ref("king")
QUIET = "hidden_effect = {\n\tset_global_variable = { name = oumma_franks_quiet value = yes years = 15 }\n\tscope:story ?= { end_story = yes }\n}\n"
SEA_PEACE = ("scope:story = { remove_variable = sea_war }\n" + war_end(SEA, "defender", "white_peace") + "trigger_event = { id = oumma_franks.0212 days = 8 }\n")


def scripts():
    fig = cycle(S, KEY, "story_icon_conqueror", "ep2_holysite_jerusalem", [("unity", 20), ("fervor", 25)], ("preacher", "neighbor", "castellan", "king"), "",
                "var:seat = { trigger_event = { id = oumma_franks.9980 delayed = yes } }\n", "oumma_franks_upkeep_effect = yes\n", [
                    pulse("60 100", [
                        ("has_variable = war", "story_owner = { trigger_event = { on_action = oumma_franks_war_events } }\n"),
                        ("always = yes", "story_owner = { trigger_event = { on_action = oumma_franks_sea_events } }\n"),
                    ], "OR = {\n\thas_variable = war\n\thas_variable = sea_war\n}\n"),
                    pulse("170 290", [
                        ("var:phase = 2\nvar:beats >= 3\nNOT = { has_variable = king_came }\nstory_owner = { is_at_war = no }", "set_variable = { name = king_came value = yes }\nstory_owner = { trigger_event = oumma_franks.0170 }\n"),
                        ("var:phase = 2\nvar:beats >= 7", "story_owner = { trigger_event = oumma_franks.0214 }\n"),
                        ("var:phase = 2", beat("oumma_franks_city_events")),
                        ("var:beats >= 20", "story_owner = { trigger_event = oumma_franks.0206 }\n"),
                        ("always = yes", beat("oumma_franks_years_events")),
                    ], "NOR = {\n\thas_variable = war\n\thas_variable = sea_war\n}\n"),
                ])
    S.put("common/scripted_effects/oumma_franks_effects.txt", fig + S.people_effects() + S.transfer("oumma_franks_host_trigger", "oumma_franks.0090", """
if = {
	limit = { NOT = { exists = scope:new_host } }
	oumma_franks_pick_champion_effect = yes
	if = {
		limit = { exists = scope:champion }
		scope:champion = { save_scope_as = new_host }
		set_variable = { name = seat value = scope:champion.primary_title }
	}
}
""") + """
# Pose scope:champion : le plus fort souverain musulman autour de Jérusalem.
oumma_franks_pick_champion_effect = {
	ordered_independent_ruler = {
		limit = { oumma_franks_host_trigger = yes }
		order_by = max_military_strength
		max = 1
		save_scope_as = champion
	}
}

# Portée nulle, une fois par an.
oumma_franks_start_effect = {
	if = {
		limit = {
			NOT = { has_global_variable = oumma_franks_quiet }
			oumma_franks_hold_quds_trigger = yes
		}
		oumma_franks_pick_champion_effect = yes
		if = {
			limit = { exists = scope:champion }
			# Relancé seulement si le récit s'éteint : quinze ans après sa fin.
			set_global_variable = { name = oumma_franks_quiet value = yes years = 15 }
			scope:champion = {
				save_scope_as = host
				create_story = {
					type = oumma_story_franks
					save_scope_as = story
				}
				scope:story = { set_variable = { name = seat value = scope:champion.primary_title } }
				trigger_event = { id = oumma_franks.0001 days = 20 }
""" + ind(lg("franks_story", "|who=[THIS.Char.GetLogName]"), 4) + """			}
		}
	}
}

# scope = récit, chaque mois.
oumma_franks_upkeep_effect = {
	save_scope_as = story
	oumma_franks_figures_effect = yes
	# Le récit vit plus longtemps que le délai global : un seul à la fois.
	set_global_variable = { name = oumma_franks_quiet value = yes years = 15 }
	if = {
		limit = { has_variable = closing }
		clamp_variable = { name = unity min = 0 max = 100 }
	}
	else_if = {
		limit = {
			OR = {
				NOT = { var:seat.holder ?= story_owner }
				story_owner = { is_independent_ruler = no }
			}
		}
		oumma_franks_transfer_effect = yes
	}
	else_if = {
		limit = {
			has_variable = war
			NOT = { has_variable = war_begins }
			story_owner = { NOT = { any_character_war = { using_cb = oumma_franks_quds_war } } }
		}
		remove_variable = war
		if = {
			limit = { title:c_jerusalem.holder ?= { oumma_is_muslim_trigger = no } }
			story_owner = { trigger_event = oumma_franks.0202 }
		}
	}
	else_if = {
		limit = {
			has_variable = sea_war
			NOT = { has_variable = war_begins }
			story_owner = { NOT = { any_character_war = { using_cb = oumma_franks_sea_war } } }
		}
		remove_variable = sea_war
		story_owner = { trigger_event = oumma_franks.0212 }
	}
	# Jérusalem a changé de main sans attendre le récit.
	else_if = {
		limit = {
			var:phase = 1
			NOT = { has_variable = war }
			oumma_franks_hold_quds_trigger = no
		}
		if = {
			limit = { title:c_jerusalem.holder.top_liege ?= story_owner }
			set_variable = { name = phase value = 2 }
			set_variable = { name = beats value = 0 }
			story_owner = { trigger_event = oumma_franks.0200 }
		}
		else = {
			set_variable = { name = closing value = yes days = 60 }
			story_owner = { trigger_event = oumma_franks.0205 }
		}
	}
	else_if = {
		limit = {
			var:phase = 2
			NOT = { has_variable = sea_war }
			NOT = { title:c_jerusalem.holder.top_liege ?= story_owner }
		}
		end_story = yes
	}
	else_if = {
		limit = { var:phase = 1 }
		change_variable = { name = unity add = -0.25 }
		clamp_variable = { name = unity min = 0 max = 100 }
	}
}

# scope = champion. La marche sur Jérusalem : ses armées, les contingents des émirs et les volontaires.
oumma_franks_march_effect = {
	custom_tooltip = oumma_franks_march_tt
	hidden_effect = {
		title:c_jerusalem.holder.top_liege = { save_scope_as = defender }
		scope:story = {
			set_variable = { name = war value = yes }
			set_variable = { name = war_begins value = yes days = 40 }
			set_variable = { name = marched value = yes years = 7 }
		}
		start_war = {
			cb = oumma_franks_quds_war
			target = scope:defender
			target_title = title:k_jerusalem
		}
""" + ind(army("oumma_franks_emirs_army", "oumma_franks_emirs_levies", [("light_horsemen", "oumma_franks_emirs_companies"), ("horse_archers", "oumma_franks_emirs_companies"), ("onager", 3)], "capital_province"), 2)
          + ind(army("oumma_franks_volunteers_army", "oumma_franks_volunteers_levies", [("bowmen", 4)], "capital_province"), 2)
          + ind(lg("franks_quds_war", "|who=[THIS.Char.GetLogName]"), 2) + """	}
}

# scope = champion vainqueur. Un roi d'outre-mer débarque sur la côte avec son armée.
oumma_franks_sea_king_effect = {
	custom_tooltip = oumma_franks_sea_king_tt
	hidden_effect = {
		save_scope_as = defender
		title:d_urdunn.title_capital_county = { save_scope_as = shore }
		if = {
			limit = {
				title:c_acre.holder ?= { target_is_same_character_or_above = scope:defender }
			}
			title:c_acre = { save_scope_as = shore }
		}
		# Acre est à un autre : n'importe quel comté du pays que tient le vainqueur, sauf Jérusalem.
		else = {
			title:k_jerusalem = {
				random_de_jure_county = {
					limit = {
						NOT = { this = title:c_jerusalem }
						holder ?= { target_is_same_character_or_above = scope:defender }
					}
					save_scope_as = shore
				}
			}
		}
		scope:story = {
			set_variable = { name = sea_war value = yes }
			set_variable = { name = war_begins value = yes days = 40 }
			var:king = { save_scope_as = king }
		}
		scope:king = { set_variable = { name = oumma_shore value = scope:shore } }
""" + ind(horde_start(NS, "scope:king", SEA, "scope:defender", "title:d_urdunn", "scope:shore",
                      army("oumma_franks_sea_army", "oumma_franks_sea_levies", [("armored_horsemen", "oumma_franks_sea_companies"), ("armored_footmen", "oumma_franks_sea_companies"), ("bowmen", "oumma_franks_sea_companies"), ("mangonel", 4)],
                           "scope:shore.title_province", commander="king")), 2) + ind(lg("franks_sea_war", "|who=[THIS.Char.GetLogName]"), 2) + """	}
}

# scope = récit. Le roi, créé quand sa flotte est annoncée.
oumma_franks_create_king_effect = {
	if = {
		limit = { NOT = { var:king ?= { is_alive = yes } } }
		create_character = {
			location = title:c_messina.title_province
			name = Richard
			gender_female_chance = 0
			age = { 30 36 }
			faith = faith:catholic
			rite = rite:roman_rite
			culture = culture:norman
			dynasty = generate
			trait = education_martial_5
			trait = brave
			trait = wrathful
			trait = generous
			random_traits = no
			save_scope_as = king
		}
		scope:king = {
			add_martial_skill = 6
			add_prowess_skill = 8
			add_gold = 300
		}
		set_variable = { name = king value = scope:king }
		oumma_franks_figures_effect = yes
	}
}

# scope = souverain musulman attaqué par une croisade du jeu ; scope:war.
oumma_franks_defense_army_effect = {
	spawn_army = {
		name = oumma_franks_volunteers_army
		levies = $LEVIES$
		men_at_arms = { type = light_horsemen stacks = $COMPANIES$ }
		men_at_arms = { type = bowmen stacks = $COMPANIES$ }
		location = capital_province
		uses_supply = no
		inheritable = yes
	}
}
""")
    S.put("common/scripted_triggers/oumma_franks_triggers.txt", """
# Aucun scope requis. Des chrétiens venus d'ailleurs tiennent Jérusalem (l'empire de Constantinople n'est pas franc).
oumma_franks_hold_quds_trigger = {
	title:c_jerusalem.holder.top_liege ?= {
		has_religion = religion:christianity_religion
		NOT = { has_title = title:e_byzantium }
	}
}

# scope = souverain. Le pays d'où l'on peut répondre : Syrie, Djézireh, Égypte, Irak et leurs bords.
oumma_franks_host_trigger = {
	is_alive = yes
	is_landed = yes
	is_independent_ruler = yes
	# Un héritier enfant garde la guerre de son père.
	OR = {
		is_adult = yes
		any_character_war = {
			OR = {
				using_cb = oumma_franks_quds_war
				using_cb = oumma_franks_sea_war
			}
		}
	}
	highest_held_title_tier >= tier_duchy
	oumma_is_muslim_trigger = yes
	capital_county.kingdom ?= {
		OR = {
			this = title:k_syria
			this = title:k_jazira
			this = title:k_egypt
			this = title:k_jerusalem
			this = title:k_mesopotamia
			this = title:k_armenia
			this = title:k_anatolia
			this = title:k_arabia
		}
	}
	NOT = { any_owned_story = { story_type = oumma_story_franks } }
}

oumma_franks_waiting_trigger = {
	any_owned_story = {
		story_type = oumma_story_franks
		var:phase = 1
		NOT = { has_variable = war }
	}
}

# scope = guerre. Une croisade du jeu.
oumma_franks_crusade_trigger = {
	OR = {
		using_cb = undirected_great_holy_war
		using_cb = directed_great_holy_war
	}
}

# scope = personnage. Une croisade du jeu vise encore ce souverain.
oumma_franks_under_crusade_trigger = {
	any_character_war = {
		oumma_franks_crusade_trigger = yes
		primary_defender = prev
	}
}
""")
    S.put("common/script_values/oumma_franks_values.txt", """
# scope:story = récit du champion. L'union fait les contingents, l'appel fait les volontaires.
oumma_franks_emirs_levies = {
	value = 500
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:unity
			multiply = 55
		}
	}
	round = yes
}

oumma_franks_emirs_companies = {
	value = 1
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:unity
			divide = 10
		}
	}
	round = yes
}

oumma_franks_volunteers_levies = {
	value = 500
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:fervor
			multiply = 40
		}
	}
	round = yes
}

# Le roi venu de la mer, à la mesure du vainqueur de Jérusalem.
oumma_franks_sea_levies = {
	value = 8000
	if = {
		limit = { exists = scope:defender }
		value = scope:defender.oumma_rival_opposition_value
	}
	multiply = 1.1
	# Une ville massacrée amène plus de croisés, une ville rançonnée moins.
	if = {
		limit = {
			exists = scope:story
			scope:story = { has_variable = blood }
		}
		multiply = 1.25
	}
	else_if = {
		limit = {
			exists = scope:story
			scope:story = { has_variable = mercy }
		}
		multiply = 0.9
	}
	min = 6000
	max = 18000
	round = yes
}

oumma_franks_sea_companies = {
	value = 8
	if = {
		limit = { exists = scope:defender }
		value = scope:defender.oumma_rival_opposition_value
		divide = 700
	}
	min = 6
	max = 16
	round = yes
}

# scope = champion. Ses forces et les renforts promis, pour que l'IA ne marche pas à sa perte.
oumma_franks_hope = {
	value = max_military_strength
	add = 6000
}
""")
    S.put("common/on_action/oumma_franks_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_franks_begin } }
yearly_global_pulse = { on_actions = { oumma_franks_begin } }
on_war_started = { on_actions = { oumma_franks_crusade_called } }

oumma_franks_begin = {
	effect = { oumma_franks_start_effect = yes }
}

# Mêmes scopes que le jeu : scope:war, scope:attacker, scope:defender.
oumma_franks_crusade_called = {
	trigger = {
		scope:war ?= { oumma_franks_crusade_trigger = yes }
		scope:attacker ?= { has_religion = religion:christianity_religion }
		scope:defender ?= { oumma_is_muslim_trigger = yes }
	}
	effect = {
		scope:defender = {
			trigger_event = { id = oumma_franks.0300 days = 5 }
			trigger_event = { id = oumma_franks.0302 days = { 160 240 } }
			trigger_event = { id = oumma_franks.0303 days = { 320 420 } }
			every_neighboring_top_liege_realm_owner = {
				limit = {
					oumma_is_muslim_trigger = yes
					highest_held_title_tier >= tier_duchy
				}
				trigger_event = { id = oumma_franks.0301 days = { 20 40 } }
			}
		}
	}
}

""" + "\n".join((
        pool("oumma_franks_years_events", (90, "0"), *((100, f"oumma_franks.{n:04d}") for n in range(10, 22))),
        pool("oumma_franks_war_events", (70, "0"), *((100, f"oumma_franks.{n:04d}") for n in range(110, 115))),
        pool("oumma_franks_city_events", (40, "0"), *((100, f"oumma_franks.{n:04d}") for n in range(150, 154))),
        pool("oumma_franks_sea_events", (60, "0"), *((100, f"oumma_franks.{n:04d}") for n in range(171, 176))))))

    def champion(side, ev, more=""):
        """scope = casus belli. Rend l'issue de la guerre au récit du champion."""
        return (f"scope:{side} = {{\n\trandom_owned_story = {{\n\t\tlimit = {{ story_type = oumma_story_franks }}\n\t\tsave_scope_as = story\n"
                "\t\tremove_variable = war\n\t\tremove_variable = sea_war\n" + ind(more, 2) + "\t}\n"
                f"\ttrigger_event = {{ id = oumma_franks.{ev} days = 2 }}\n}}\n")
    body = "\n# Modèles : oumma_mahdi_egypt_war pour la marche, fp3_zanj_rebellion_war pour le roi sans terre venu de la mer.\n"
    body += war_cb(QUDS, "kingdom", "OUMMA_FRANKS_QUDS_WAR_NAME", "major_religious_war", False, "title:c_jerusalem",
                   champion("attacker", "0200", "set_variable = { name = phase value = 2 }\nset_variable = { name = beats value = 0 }\n") + lg("franks_quds_war_end", "|won_by=champion"),
                   champion("attacker", "0202") + lg("franks_quds_war_end", "|won_by=franks"), QUDS + "_victory_tt",
                   "NOT = {\n\ttitle:c_jerusalem.holder ?= { target_is_same_character_or_above = scope:defender }\n}", months=24)
    body += war_cb(SEA, "duchy", "OUMMA_FRANKS_SEA_WAR_NAME", "major_religious_war", True, "scope:attacker.var:oumma_shore",
                   champion("defender", "0211", "set_variable = { name = closing value = yes days = 60 }\n") + lg("franks_sea_war_end", "|won_by=king"),
                   champion("defender", "0210", "set_variable = { name = closing value = yes days = 60 }\n") + lg("franks_sea_war_end", "|won_by=champion"), SEA + "_victory_tt",
                   "scope:defender = { is_landed = no }", settle="if = {\n\tlimit = { NOT = { government_has_flag = government_is_feudal } }\n\tchange_government = feudal_government\n}\n", months=24)
    S.put("common/casus_belli_types/oumma_franks_casus_belli.txt", body)
    war_texts(S, QUDS, "OUMMA_FRANKS_QUDS_WAR_NAME", ("Marche sur Jérusalem", "March on Jerusalem"),
              ("Jérusalem et son royaume reviennent à l'islam.", "Jerusalem and its kingdom return to Islam."), ("Les armées rentrent pour les semailles.", "The armies go home for the sowing."),
              ("Les Francs gardent la ville, et l'union des émirs se défait.", "The Franks keep the city, and the unity of the emirs comes apart."), ("La marche sur Jérusalem a pris fin.", "The march on Jerusalem has ended."))
    war_texts(S, SEA, "OUMMA_FRANKS_SEA_WAR_NAME", ("Le roi venu de la mer", "The King from the Sea"),
              ("Le roi garde la côte. Jérusalem ne lui revient pas.", "The king keeps the coast. Jerusalem is not returned to him."), ("La côte et l'intérieur s'accordent. Le roi reprend la mer.", "The coast and the inland come to terms. The king goes back to sea."),
              ("Le roi est battu sur le rivage.", "The king is beaten on the shore."), ("L'armée venue de la mer s'est dispersée.", "The army from the sea has scattered."))

    st = "random_owned_story = {\n\tlimit = { story_type = oumma_story_franks }\n\tsave_scope_as = story\n}\n"
    dec = decision(S, "oumma_franks_council_decision", ("Réunir les émirs", "Gather the Emirs"),
                   ("Ils viendront tous. Chacun demandera qui d'autre vient, puis où il sera assis, puis ce que l'on mange, et enfin de quoi il s'agit.",
                    "They will all come. Each will ask who else is coming, then where he will sit, then what there is to eat, and finally what it is about."),
                   ("Renforcer l'union des émirs", "Strengthen the unity of the emirs"), ("Préparer un très long tapis", "Prepare a Very Long Carpet"),
                   "oumma_franks_waiting_trigger = yes\n", st + "trigger_event = oumma_franks.0030\n", valid="short_term_gold >= medium_gold_value", years=3, ai=60, picture="decision_social", sort=95)
    dec += decision(S, "oumma_franks_minbar_decision", ("Commander la chaire de Jérusalem", "Commission the Pulpit of Jerusalem"),
                    ("Un maître d'Alep, ses frères, dix ans de cèdre et d'ivoire. Une chaire pour une mosquée où les Francs rangent leurs chevaux.",
                     "A master of Aleppo, his brothers, ten years of cedar and ivory. A pulpit for a mosque where the Franks stable their horses."),
                    ("Élever très haut l'appel au jihad, et tenir une promesse plus tard", "Raise the call to jihad very high, and have a promise to keep later"), ("Du cèdre", "Cedar"),
                    "oumma_franks_waiting_trigger = yes\nany_owned_story = {\n\tstory_type = oumma_story_franks\n\tNOT = { has_variable = minbar }\n}\n", st + "trigger_event = oumma_franks.0032\n", valid="short_term_gold >= major_gold_value", years=1, ai=50, picture="decision_major_religion", sort=94)
    dec += decision(S, "oumma_franks_truce_decision", ("Faire trêve avec les Francs", "Make a Truce with the Franks"),
                    ("Dix ans, dix mois, dix jours et dix heures : c'est la formule. Personne n'est jamais allé jusqu'aux heures.",
                     "Ten years, ten months, ten days, and ten hours: such is the formula. Nobody has ever got as far as the hours."),
                    ("Gagner de l'or et du temps pour unir les émirs, au prix de l'appel au jihad", "Win gold, and time to unite the emirs, at the cost of the call to jihad"), ("Apporter l'encre", "Bring the Ink"),
                    "oumma_franks_waiting_trigger = yes\n", st + "trigger_event = oumma_franks.0034\n", valid="is_at_war = no\n", years=5, ai=25, picture="decision_misc", sort=93)
    dec += decision(S, "oumma_franks_march_decision", ("Marcher sur Jérusalem", "March on Jerusalem"),
                    ("Tout le monde en parle depuis si longtemps que les enfants jouent à y aller. Il y a toujours une dispute pour savoir qui fait les Francs.",
                     "Everybody has been talking about it for so long that the children play at going there. There is always a quarrel over who has to be the Franks."),
                    ("Déclarer une vraie guerre pour le royaume de Jérusalem. Les contingents dépendent de l'union, les volontaires de l'appel", "Declare a real war for the kingdom of Jerusalem. The contingents depend on unity, the volunteers on the call"), ("Vendredi, après la prière", "Friday, after Prayers"),
                    "oumma_franks_waiting_trigger = yes\n", st + "trigger_event = oumma_franks.0100\n",
                    valid="is_at_war = no\ncustom_tooltip = {\n\ttext = oumma_franks_ready_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_franks\n\t\toumma_franks_total >= 110\n\t\tNOT = { has_variable = marched }\n\t}\n\toumma_franks_hold_quds_trigger = yes\n}\ntrigger_if = {\n\tlimit = { exists = title:c_jerusalem.holder }\n\tNOT = { has_truce = title:c_jerusalem.holder.top_liege }\n}\n",
                    cost="prestige = 300", years=3, ai=90, ai_mods="modifier = {\n\tfactor = 0\n\texists = title:c_jerusalem.holder\n\toumma_franks_hope < title:c_jerusalem.holder.top_liege.max_military_strength\n}\n", picture="decision_destiny_goal", sort=96)
    S.put("common/decisions/oumma_franks_decisions.txt", "\n" + dec)
    p = "common/script_values/oumma_franks_values.txt"
    from story_lib import MOD
    head, _, rest = (MOD / p).read_text(encoding="utf-8").partition("\n")
    S.put(p, rest + "\n# scope = récit. Il faut 110 pour marcher.\noumma_franks_total = {\n\tvalue = var:unity\n\tadd = var:fervor\n}\n")

    modifiers(S, (
        ("oumma_franks_emirs_modifier", "diplomacy_positive", "vassal_opinion = 5\nindependent_ruler_opinion = 10", "Un seul tapis", "One Carpet", "Ils sont assis ensemble. Personne ne s'est levé.", "They are sitting together. Nobody has got up."),
        ("oumma_franks_preacher_modifier", "piety_positive", "monthly_piety = 0.7\nlevy_size = 0.05", "Le livre du jihad", "The Book of Jihad", "Six auditeurs la première année. On manque de nattes à présent.", "Six listeners the first year. Now there are not enough mats."),
        ("oumma_franks_truce_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nmonthly_piety_gain_mult = -0.1", "Le pays partagé par moitié", "The Land Shared by Halves", "On moissonne ensemble, et on compte les gerbes à voix haute.", "They harvest together, and count the sheaves aloud."),
        ("oumma_franks_dagger_modifier", "intrigue_negative", "stress_gain_mult = 0.2\nowned_hostile_scheme_success_chance_add = -5\nenemy_hostile_scheme_success_chance_add = -15", "Dormir dans une tour de bois", "Sleeping in a Wooden Tower", "On retire l'échelle derrière soi.", "The ladder is pulled up afterward."),
        ("oumma_franks_justice_modifier", "stewardship_positive", "monthly_legitimacy_add = 0.4\npopular_opinion_add = 5", "La Maison de la Justice", "The House of Justice", "Deux fois par semaine, n'importe qui, contre n'importe qui.", "Twice a week, anyone, against anyone."),
        ("oumma_franks_springs_modifier", "martial_positive", "attacker_advantage = 8\nmovement_speed = 0.1", "Entre eux et l'eau", "Between Them and the Water", "Le lac est derrière nous. Ils le voient très bien.", "The lake is behind us. They can see it very well."),
        ("oumma_franks_thirst_modifier", "martial_negative", "defender_advantage = -8\nattacker_advantage = -6", "Un été sans eau", "A Summer without Water", "On a mis le feu à l'herbe sèche.", "Someone has set fire to the dry grass."),
        ("oumma_franks_quds_modifier", "piety_positive", "monthly_piety_gain_mult = 0.2\nmonthly_dynasty_prestige_mult = 0.1\nmonthly_legitimacy_add = 0.4", "Celui qui a rouvert Jérusalem", "The One Who Reopened Jerusalem", "Même les Francs prononcent son nom, avec leur accent.", "Even the Franks say the name, in their accent."),
        ("oumma_franks_mercy_modifier", "diplomacy_positive", "different_faith_opinion = 20\nmonthly_prestige = 1\ndiplomacy = 1", "Dix dinars par homme", "Ten Dinars a Man", "Cinq par femme, un par enfant, et beaucoup que personne n'a comptés.", "Five a woman, one a child, and a great many that nobody counted."),
        ("oumma_franks_blood_modifier", "dread_positive", "monthly_dread = 0.3\ndifferent_faith_opinion = -20", "Comme en leur temps", "As in Their Day", "On a rendu exactement ce qui avait été pris.", "What had been taken was given back exactly."),
        ("oumma_franks_city_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.2\nprosperity_growth_factor = 0.3\npopular_opinion_add = 10", "La ville aux trois sabbats", "The City of Three Sabbaths", "Les boutiques sont fermées vendredi, samedi ou dimanche. Jamais les trois.", "The shops close on Friday, Saturday, or Sunday. Never all three."),
        ("oumma_franks_coast_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nindependent_ruler_opinion = 10", "La côte et l'intérieur", "The Coast and the Inland", "Trois ans et huit mois, sur la parole de deux malades.", "Three years and eight months, on the word of two sick men."),
    ))
    for k, fr, en in (
        (KEY, "La réponse aux Francs", "The Answer to the Franks"),
        (KEY + "_desc", "Ils sont venus de la mer, ils ont pris Jérusalem un vendredi, et les émirs qui auraient pu l'empêcher étaient occupés les uns des autres. Ils le sont toujours.",
         "They came from the sea, they took Jerusalem on a Friday, and the emirs who could have stopped them were busy with one another. They still are."),
        (NS + "_story_info", "Il faut 110 aux deux jauges réunies pour marcher sur Jérusalem. L'union donne des contingents, l'appel donne des volontaires, et ce qui sert l'une fâche souvent l'autre. L'union s'use chaque mois. Si le champion meurt, sa cause passe à son héritier, ou au plus fort souverain de la région. Jérusalem prise, il faudra encore la garder.",
         "The two gauges must reach 110 together before you can march on Jerusalem. Unity brings contingents, the call brings volunteers, and what serves one often angers the other. Unity wears out every month. If the champion dies, the cause passes to the heir, or to the strongest ruler of the region. Once Jerusalem is taken, it will still have to be kept."),
        (NS + "_figures_label", "Ceux que cela occupe", "Those Whom It Concerns"),
        (NS + "_unity_label", "Union des émirs", "Unity of the Emirs"),
        (NS + "_unity_label_tt", "Le temps qu'ils passent sans se trahir. Elle s'use chaque mois.", "The time they spend without betraying one another. It wears out every month."),
        (NS + "_fervor_label", "Appel au jihad", "Call to Jihad"),
        (NS + "_fervor_label_tt", "Ce que l'on dit dans les mosquées, et qui l'écoute.", "What is said in the mosques, and who listens."),
        (NS + "_ready_tt", "L'union et l'appel atteignent 110 à eux deux, des Francs tiennent Jérusalem, et votre dernière marche est assez ancienne", "Unity and the call add up to at least 110, Franks hold Jerusalem, and your last march is old enough"),
        (NS + "_march_tt", "Une vraie guerre commence pour [GetTitleByKey('k_jerusalem').GetName]. Les contingents des émirs et les volontaires vous rejoignent.", "A real war begins for [GetTitleByKey('k_jerusalem').GetName]. The contingents of the emirs and the volunteers join you."),
        (NS + "_sea_king_tt", "#N Un roi franc débarque sur la côte#! avec une grande armée, pour la reprendre.", "#N A Frankish king lands on the coast#! with a great army, to take it back."),
        (QUDS + "_victory_tt", "[attacker.GetShortUIName|U] prend [GetTitleByKey('c_jerusalem').GetName] et les terres du royaume tenues par [defender.GetShortUIName]", "[attacker.GetShortUIName|U] takes [GetTitleByKey('c_jerusalem').GetName] and the lands of the kingdom held by [defender.GetShortUIName]"),
        (SEA + "_victory_tt", "[attacker.GetShortUIName|U] s'établit sur la côte, dans [GetTitleByKey('d_urdunn').GetName]", "[attacker.GetShortUIName|U] settles on the coast, in [GetTitleByKey('d_urdunn').GetName]"),
        (NS + "_horde_title", "Croisés d'outre-mer", "Crusaders from beyond the Sea"),
        (NS + "_horde_title_adj", "des croisés", "Crusader"),
        (NS + "_emirs_army", "Contingents des émirs", "Contingents of the Emirs"),
        (NS + "_volunteers_army", "Volontaires du jihad", "Volunteers of the Jihad"),
        (NS + "_sea_army", "Armée du roi venu de la mer", "Army of the King from the Sea"),
    ):
        S.text(k, fr, en)


def events():
    ev = S.ev
    ev(1, ("On mange pendant le ramadan", "Eating in Ramadan"),
       ("C'est un cadi, un homme grave, en turban de deuil. Il est entré dans la mosquée un vendredi de ramadan, il s'est assis au milieu, il a sorti du pain et il a mangé. On a failli le tuer. Il a attendu que tout le monde crie. « Vous voilà indignés, a-t-il dit. Une bouchée. Et Jérusalem ? » Puis il a raconté : les femmes, la rue du Temple, l'eau que l'on ne pouvait pas boire. Il a fait le tour des cours avec ce morceau de pain. Il lui en reste pour moi.",
        "He is a cadi, a grave man, in a turban of mourning. He walked into the mosque on a Friday in Ramadan, sat down in the middle, took out some bread, and ate. They nearly killed him. He waited until everyone was shouting. \"Now you are outraged,\" he said. \"Over a mouthful. And Jerusalem?\" Then he told them: the women, the street of the Temple, the water that could not be drunk. He has been around the courts with that piece of bread. He has some left for me."),
       [
           opt("Rompre le pain avec lui, et jurer.", "Break the bread with him, and swear.", F(20) + "add_piety = medium_piety_gain\n" + stress(zealous="-medium", cynical="medium"), 50),
           opt("« Combien d'émirs ont pleuré, et combien sont venus ? »", "\"How many emirs wept, and how many came?\"", U(15) + F(5) + "add_diplomacy_lifestyle_xp = 500\n", 45),
           opt("Lui donner une robe et une escorte. Pour ailleurs.", "Give him a robe, and an escort. To somewhere else.", F(-10) + "add_stress = medium_stress_gain\n" + legit("minor_legitimacy_loss"), 12),
       ], left=("root", "shame"), right=("scope:preacher", "preaching"), theme="faith", bg="temple_mosque", trigger=GT,
       immediate=S.person("preacher", "Muhammad", 52, "scope:host.faith", "scope:host.rite", "scope:host.culture", "education_learning_4", "zealous"))

    ev(90, ("La cause change de maison", "The Cause Changes House"),
       ("On m'a apporté ce que l'on apporte dans ces cas-là : des lettres, une carte usée au pli de Jérusalem, une liste d'émirs avec, en face de chaque nom, ce qu'il a coûté. Celui qui portait cela avant moi écrivait bien. Dans la marge, à la dernière page, il a noté : « Il ne manque presque rien. » C'est daté d'il y a onze ans.",
        "They have brought me what is brought in such cases: letters, a map worn through at the fold where Jerusalem is, a list of emirs with, opposite each name, what he cost. Whoever carried this before me wrote well. In the margin of the last page is a note: \"There is almost nothing missing.\" It is dated eleven years ago."),
       [
           opt("Recopier la liste. Mettre les prix à jour.", "Copy out the list. Update the prices.", U(15), 45),
           opt("Recopier la note.", "Copy out the note.", F(15) + stress(cynical="minor"), 45),
           opt("Tout relire, du début.", "Read it all again, from the beginning.", U(5) + F(5) + "add_learning_lifestyle_xp = 500\nadd_stress = minor_stress_gain\n", 30),
       ], left=("root", "reading"), theme="crown", bg="study", trigger=GT,
       variants=(("scope:story.var:phase = 2",
                  "On m'a apporté les clés de Jérusalem sur un plateau, et avec elles ce que l'on ne montrait pas : des lettres, une liste d'émirs avec, en face de chaque nom, ce qu'il a coûté, et les noms de ceux d'outre-mer qui ont juré de revenir. Celui qui portait cela avant moi écrivait bien. Dans la marge, à la dernière page, il a noté : « La prendre était le plus facile. »",
                  "They have brought me the keys of Jerusalem on a tray, and with them what was never shown: letters, a list of emirs with, opposite each name, what he cost, and the names of those beyond the sea who have sworn to return. Whoever carried this before me wrote well. In the margin of the last page is a note: \"Taking it was the easy part.\""),))

    # Les années -----------------------------------------------------------------------
    ev(10, ("Six auditeurs", "Six Listeners"),
       ("Il enseigne derrière une colonne, dans un faubourg, parce que la grande mosquée était prise. Sur le registre d'audition il y a six noms, dont le portier. Il explique que les Francs ne sont pas une punition tombée du ciel mais une armée, avec des bateaux ; que si on les laisse, ils prendront le reste ; que le combat contre l'ennemi commence par un autre, contre soi-même. Il l'a écrit en douze cahiers. Le portier a posé une question. Elle était bonne.",
        "He teaches behind a pillar, in a suburb, because the great mosque was taken. On the register of attendance there are six names, including the doorman. He explains that the Franks are not a punishment fallen from heaven but an army, with boats; that if they are left alone, they will take the rest; that the fight against the enemy begins with another, against oneself. He has written it in twelve notebooks. The doorman asked a question. It was a good one."),
       [
           opt("Cent copistes. Une copie par ville.", "A hundred copyists. One copy for every city.", pay("minor") + F(20) + cmod("oumma_franks_preacher_modifier", 20), 55, poor("minor"), can_pay("minor")),
           opt("M'asseoir. Cela fera sept.", "Sit down. That will make seven.", F(15) + "add_piety = medium_piety_gain\nadd_stress = medium_stress_loss\n" + stress(arrogant="minor", humble="-minor"), 45),
           opt("Un peu trop de « contre soi-même ».", "Rather too much \"against oneself\".", F(5) + U(5) + "add_prestige = minor_prestige_gain\n", 20),
       ], left=("root", "interested"), right=("scope:preacher", "preaching_no_book"), theme="learning", bg="temple_mosque", trigger=WAIT + alive("preacher"), immediate=ref("preacher"), once=True)

    ev(11, ("Une lettre qui s'est trompée de roi", "A Letter to the Wrong King"),
       ("[neighbor.GetFirstName|U] est mon voisin, mon allié et le mari d'une de mes cousines. Il a écrit au roi des Francs. Le courrier, un garçon consciencieux, a vu « au roi » et l'a apporté au plus proche. Dedans, mon allié propose une amitié perpétuelle, un tribut et le chemin par lequel j'ai l'habitude de passer en mai. L'écriture est ravissante. J'ai fait recacheter la lettre. J'hésite sur l'adresse.",
        "[neighbor.GetFirstName|U] is my neighbor, my ally, and the husband of one of my cousins. He has written to the king of the Franks. The courier, a conscientious boy, saw \"to the king\" and brought it to the nearest one. In it, my ally offers perpetual friendship, a tribute, and the road I usually take in May. The handwriting is lovely. I have had the letter resealed. I am hesitating over the address."),
       [
           opt("La lui renvoyer, avec un mot : « Je passerai par ailleurs. »", "Send it back to him, with a note: \"I shall take another road.\"", U(15) + "add_dread = minor_dread_gain\nadd_prestige = medium_prestige_gain\n" + stress(forgiving="-minor", vengeful="medium"), 50),
           opt("Aller lui prendre sa ville.", "Go and take his city from him.", pay("medium") + S.duel(11, "b", "martial", "medium_skill_rating", ("Il ouvre la porte en pyjama. La ville est à la cause", "He opens the gate in his nightshirt. The city belongs to the cause", U(25) + F(-5) + "add_prestige = major_prestige_gain\n"), ("Il appelle les Francs. Ils viennent", "He calls the Franks. They come", U(-20) + F(5) + "add_prestige = medium_prestige_loss\n")), 35, poor("medium"), can_pay("medium")),
           opt("La faire lire vendredi, dans toutes les mosquées.", "Have it read on Friday, in every mosque.", F(20) + U(-15) + stress(honest="-minor"), 30),
       ], left=("root", "personality_cynical"), right=("scope:neighbor", "scheme"), theme="intrigue", bg="study", trigger=WAIT, once=True,
       immediate=S.person("neighbor", "Ridwan", 36, "scope:host.faith", "scope:host.rite", "culture:turkish", "education_intrigue_3", "deceitful"))

    ev(12, ("La chaire brisée", "The Broken Pulpit"),
       ("Des gens d'Alep sont venus à Bagdad : un cadi, des soufis, des marchands ruinés. Le vendredi, à la mosquée du sultan, ils ont tiré le prêcheur en bas et cassé la chaire. Le vendredi suivant, à celle du calife, ils ont cassé la chaire et la grille. Ce jour-là la sœur du sultan faisait son entrée dans la ville avec ses bijoux et ses chameaux, et le calife a trouvé cela très gênant. On me demande s'il faut punir ces gens ou les nourrir.",
        "People from Aleppo have come to Baghdad: a cadi, some Sufis, some ruined merchants. On Friday, in the sultan's mosque, they pulled the preacher down and broke the pulpit. The next Friday, in the caliph's, they broke the pulpit and the grille. That day the sultan's sister was making her entry into the city with her jewels and her camels, and the caliph found it all most awkward. I am asked whether these people should be punished or fed."),
       [
           opt("Les nourrir. Puis les écouter. Puis les suivre.", "Feed them. Then listen to them. Then follow them.", pay("minor") + F(20) + U(5) + stress(zealous="-minor"), 50, poor("minor"), can_pay("minor")),
           opt("Envoyer une armée. Avec un chef que les autres supportent.", "Send an army. Under a leader the others can bear.", pay("medium") + U(15) + F(10) + "add_prestige = medium_prestige_gain\n", 40, poor("medium"), can_pay("medium")),
           opt("Offrir deux chaires neuves.", "Offer two new pulpits.", "remove_short_term_gold = minor_gold_value\n" + F(-15) + "add_prestige = minor_prestige_gain\n" + stress(content="-minor"), 20),
       ], left=("root", "shock"), theme="faith", bg="temple_mosque", trigger=WAIT, once=True)

    ev(13, ("Des galettes encore chaudes", "Cakes Still Warm"),
       ("Ma tente est gardée par des hommes que je connais depuis l'enfance. Je me suis réveillé avant l'aube. Sur le tapis, à la place de ma lampe, il y avait des galettes encore chaudes, un poignard, et une feuille pliée. Le Vieux de la Montagne me salue. Il me fait dire que je suis entre ses mains, et que la prochaine fois j'aurai l'obligeance d'aller faire mes sièges ailleurs. Je n'ai pas crié. J'ai goûté une galette, puisque de toute façon. Elle était au miel.",
        "My tent is guarded by men I have known since childhood. I woke before dawn. On the carpet, where my lamp should have been, there were cakes, still warm, a dagger, and a folded sheet of paper. The Old Man of the Mountain sends me greetings. He lets me know that I am in his hands, and that next time I will be good enough to lay my sieges elsewhere. I did not cry out. I tasted a cake, since after all. It was made with honey."),
       [
           opt("Lever le siège. Il y a d'autres ennemis.", "Lift the siege. There are other enemies.", U(15) + F(-5) + "add_prestige = minor_prestige_loss\nadd_stress = medium_stress_loss\n" + stress(arrogant="medium"), 50),
           opt("Dormir dans une tour de bois et continuer.", "Sleep in a wooden tower, and carry on.", U(-5) + F(10) + cmod("oumma_franks_dagger_modifier", 10) + stress(paranoid="medium", brave="-minor"), 35),
           opt("Répondre : « Trop de miel. »", "Reply: \"Too much honey.\"",
               S.duel(13, "c", "intrigue", "medium_skill_rating", ("Un mois plus tard, un seigneur franc est poignardé par deux faux moines", "A month later, a Frankish lord is stabbed by two false monks", U(10) + F(10) + "add_dread = medium_dread_gain\nadd_prestige = medium_prestige_gain\n"), ("Le lendemain, il y a deux poignards", "The next day, there are two daggers", "add_stress = major_stress_gain\n" + cmod("oumma_franks_dagger_modifier", 10))), 20),
       ], left=("root", "fear"), theme="intrigue", bg="ep3_military_tent", trigger=WAIT + "is_adult = yes\n", once=True)

    ev(14, ("Mon ami du Temple", "My Friend of the Temple"),
       ("À Jérusalem, où j'étais allé pour une rançon, les Templiers m'ont prêté une petite salle pour prier. Un Franc tout juste débarqué m'a attrapé, m'a tourné vers l'est et m'a crié : « On prie comme cela ! » Mes amis du Temple l'ont mis dehors et se sont excusés. « Il vient d'arriver », disaient-ils, « il n'a encore vu personne. » Le soir, l'un d'eux, un homme bon, m'a proposé d'emmener mon jeune page dans son pays pour qu'il y apprenne la sagesse. J'ai dit que sa grand-mère ne le permettrait pas. Dieu sait que je lui voulais du bien.",
        "In Jerusalem, where I had gone about a ransom, the Templars lent me a small room to pray in. A Frank fresh off the boat seized me, turned me to face east, and shouted: \"This is how you pray!\" My friends of the Temple put him out, and apologized. \"He has just arrived,\" they said. \"He has not seen anybody yet.\" That evening one of them, a good man, offered to take my young page to his country, to learn wisdom there. I said that his grandmother would never allow it. God knows I wished him well."),
       [
           opt("Garder l'ami. Et noter l'épaisseur des murs.", "Keep the friend. And note the thickness of the walls.", F(-5) + U(5) + "add_intrigue_lifestyle_xp = 500\nadd_stress = medium_stress_loss\n", 50),
           opt("Écrire cela, un jour, pour faire rire mes petits-enfants.", "Write it down one day, to make my grandchildren laugh.", "add_learning_lifestyle_xp = 1000\nadd_prestige = medium_prestige_gain\nadd_stress = medium_stress_loss\n", 40),
           opt("Ils ont une église dans ma mosquée. Cela suffit.", "They have a church inside my mosque. That is enough.", F(15) + stress(zealous="-minor", gregarious="minor"), 40),
       ], left=("root", "eyeroll"), theme="friendly", bg="corridor_day", trigger=WAIT, once=True)

    ev(15, ("Moitié-moitié", "By Halves"),
       ("Un voyageur andalou rentre du pays des Francs et il est scandalisé, mais pas par ce que je croyais. Dans une vallée, au pied d'un de leurs châteaux, il a vu musulmans et Francs se partager la récolte : la moitié aux uns, la moitié aux autres, et les troupeaux mêlés. Pas d'injustice, dit-il. Les paysans musulmans vivent mieux sous ces porcs que leurs frères sous leurs propres émirs. Il a honte de le dire, il le dit à voix basse, il le répète trois fois.",
        "An Andalusian traveler is back from the land of the Franks, and he is scandalized, though not by what I expected. In a valley, at the foot of one of their castles, he saw Muslims and Franks sharing the harvest: half to these, half to those, and the herds mingled. No injustice, he says. The Muslim peasants live better under those swine than their brothers do under their own emirs. He is ashamed to say it, he says it under his breath, and he says it three times."),
       [
           opt("Baisser l'impôt des nôtres au niveau de celui des porcs.", "Lower our taxes to the level of the swine's.", U(10) + legit("medium_legitimacy_gain") + "remove_short_term_gold = minor_gold_value\n" + cmod("oumma_franks_justice_modifier", 15) + stress(greedy="medium", just="-medium"), 50),
           opt("Proposer le même partage ailleurs.", "Offer the same sharing elsewhere.", F(-10) + cmod("oumma_franks_truce_modifier", 10) + "add_gold = minor_gold_value\n", 35),
           opt("Lui interdire d'écrire ce livre.", "Forbid him to write that book.", F(10) + legit("minor_legitimacy_loss") + stress(honest="medium"), 20),
       ], left=("root", "thinking"), theme="stewardship", bg="farmland", trigger=WAIT, once=True)

    ev(16, ("Le seigneur du château rouge", "The Lord of the Red Castle"),
       ("[castellan.GetFirstName|U] tient une forteresse au bord du désert, là où passent les pèlerins. Il a pris une caravane en pleine trêve. Quand on lui a parlé de la trêve, il a répondu : « Que votre Muhammad vienne donc vous délivrer. » Puis il a fait porter des navires en morceaux, à dos de chameau, jusqu'à la mer Rouge, et il les a remontés. On dit qu'il voulait aller à La Mecque. Son propre roi lui a demandé de rendre la caravane. Il a répondu qu'il était maître sur sa terre.",
        "[castellan.GetFirstName|U] holds a fortress at the edge of the desert, where the pilgrims pass. He took a caravan in the middle of a truce. When they spoke to him of the truce, he answered: \"Let your Muhammad come and free you, then.\" Then he had ships carried in pieces, on camels, down to the Red Sea, and put back together. They say he meant to go to Mecca. His own king asked him to return the caravan. He replied that he was master on his own land."),
       [
           opt("Jurer, devant témoins, de le tuer de ma main.", "Swear, before witnesses, to kill him with my own hand.", F(25) + U(5) + setv("oath") + "add_stress = minor_stress_gain\n" + stress(wrathful="-medium", forgiving="medium"), 50),
           opt("Racheter les pèlerins, un par un.", "Buy back the pilgrims, one by one.", pay("medium") + F(5) + U(10) + "add_piety = major_piety_gain\n" + stress(compassionate="-medium", greedy="medium"), 45, poor("medium"), can_pay("medium")),
           opt("Une flotte à nous. Sur cette mer-là aussi.", "A fleet of our own. On that sea as well.", pay("medium") + F(15) + "add_prestige = major_prestige_gain\n", 30, poor("medium"), can_pay("medium")),
       ], left=("root", "rage"), right=("scope:castellan", "personality_callous"), theme="war", bg="wilderness_desert", trigger=WAIT + "NOT = { title:c_mecca.holder.top_liege ?= title:c_jerusalem.holder.top_liege }\n", once=True,
       immediate=S.person("castellan", "Renaud", 48, "faith:catholic", "rite:roman_rite", "culture:french", "education_martial_3", "sadistic"))

    ev(17, ("La Maison de la Justice", "The House of Justice"),
       ("Mon plus vieux général a acheté la moitié des vergers de la ville, à des gens qui, paraît-il, voulaient vendre. J'ai fait construire une maison avec une grande porte. J'y siège deux fois par semaine, avec des juristes des quatre écoles, et on peut s'y plaindre de n'importe qui. Le général a réuni ses intendants le soir même. « Rendez tout, leur a-t-il dit. Si je suis cité là-dedans, je vous crucifie. » Le premier mardi, personne n'est venu. Il n'y avait plus rien à dire.",
        "My oldest general has bought half the orchards of the city, from people who, it seems, wished to sell. I have had a house built with a wide door. I sit there twice a week, with jurists of the four schools, and anyone may complain there of anyone. The general gathered his stewards that very evening. \"Give it all back,\" he told them. \"If my name is called in that place, I will crucify you.\" On the first Tuesday, nobody came. There was nothing left to say."),
       [
           opt("Laisser la porte ouverte quand même.", "Leave the door open all the same.", U(10) + legit("medium_legitimacy_gain") + cmod("oumma_franks_justice_modifier", 25) + stress(just="-medium"), 60),
           opt("La première plainte sera contre moi.", "Let the first complaint be against myself.", U(15) + legit("major_legitimacy_gain") + "remove_short_term_gold = minor_gold_value\nadd_prestige = medium_prestige_gain\n" + stress(arrogant="medium", humble="-medium"), 35),
           opt("Le général a compris. Fermons.", "The general has understood. Let us close it.", U(5) + "add_dread = medium_dread_gain\n", 15),
       ], left=("root", "personality_rational"), theme="stewardship", bg="courtyard", trigger=WAIT + "is_adult = yes\n", once=True)

    ev(18, ("Le médecin franc", "The Frankish Doctor"),
       ("Notre médecin est revenu du château des Francs au bout de dix jours. On lui avait confié un chevalier avec un abcès à la jambe : il a posé un cataplasme, l'abcès s'est ouvert. Et une femme qui dépérissait : il l'a mise au régime. Alors est arrivé un médecin de chez eux. Il a demandé une hache. Pour la femme, il a dit qu'elle avait un démon dans la tête. « Avez-vous encore besoin de moi ? » a demandé le nôtre. Il jure aussi qu'il en a vu un autre laver les plaies au vinaigre, et que cela marche. Il veut essayer.",
        "Our doctor is back from the Franks' castle after ten days. They had entrusted him with a knight who had an abscess on his leg: he applied a poultice, and the abscess opened. And with a woman who was wasting away: he put her on a diet. Then one of their own doctors came. He asked for an axe. As for the woman, he said there was a demon in her head. \"Do you still need me?\" asked ours. He also swears that he saw another of them wash wounds with vinegar, and that it works. He wishes to try it."),
       [
           opt("Du vinaigre pour toute l'armée.", "Vinegar for the whole army.", F(5) + "add_learning_lifestyle_xp = 750\nadd_prestige = minor_prestige_gain\n" + cmod("oumma_franks_emirs_modifier", 5), 45),
           opt("Faire raconter l'histoire de la hache partout.", "Have the story of the axe told everywhere.", F(10) + "add_stress = medium_stress_loss\n", 45),
           opt("Lui bâtir un hôpital, ouvert à tous, Francs compris.", "Build him a hospital, open to all, Franks included.", pay("medium") + U(10) + "add_piety = major_piety_gain\n" + legit("medium_legitimacy_gain") + stress(compassionate="-medium"), 35, poor("medium"), can_pay("medium")),
       ], left=("root", "disbelief"), theme="medicine", bg="physicians_study", trigger=WAIT, once=True)

    ev(19, ("La veuve de Damas", "The Widow of Damascus"),
       ("La ville que je veux par-dessus tout appartient à un garçon de onze ans et à sa mère. Elle a déjà vu passer trois tuteurs et un poignard. Elle n'aime ni les Francs ni moi. Elle me reçoit debout. « Vous dites que nous sommes frères contre eux. Il y a deux ans, votre frère à vous m'a pris une forteresse. » Elle a un joli mur, des vergers, de l'eau courante dans chaque maison, et une armée franque à trois jours qui propose, elle, de me tenir à distance.",
        "The city I want above all others belongs to a boy of eleven and his mother. She has already seen three guardians come and go, and one dagger. She likes neither the Franks nor me. She receives me standing. \"You say that we are brothers against them. Two years ago, your own brother took a fortress from me.\" She has a fine wall, orchards, running water in every house, and a Frankish army three days away which, for its part, offers to keep me at a distance."),
       [
           opt("Rendre la forteresse. Sans rien demander.", "Give back the fortress. And ask for nothing.", U(25) + "add_prestige = minor_prestige_loss\n" + stress(greedy="medium", generous="-medium", ambitious="minor"), 45),
           opt("Lui demander sa main.", "Ask for her hand.", S.duel(19, "b", "diplomacy", "medium_skill_rating", ("Elle rit pour la première fois depuis des années. Elle ne dit pas non", "She laughs for the first time in years. She does not say no", U(25) + "add_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n"), ("Elle vous fait raccompagner, très poliment, par la garde franque", "She has you seen out, most politely, by the Frankish guard", U(-10) + "add_prestige = medium_prestige_loss\n")), 30, "", "is_male = yes\n"),
           opt("Parler au peuple, par-dessus sa tête.", "Speak to the people, over her head.", F(15) + U(5) + "add_dread = minor_dread_gain\n" + stress(honest="minor", just="minor"), 35),
       ], left=("root", "flirtation"), theme="diplomacy", bg="garden", trigger=WAIT + "NOT = { title:c_damascus.holder.top_liege ?= root }\n", once=True)

    ev(20, ("Un pigeon de trop", "One Pigeon Too Many"),
       ("Le pigeonnier de la citadelle a reçu un pigeon qui n'est pas à nous. Il vient de la côte, il était fatigué, il a vu de la lumière. Le message est en latin, puis en arabe pour celui qui doit le lire : un de mes propres vassaux. On lui demande où sont mes dépôts d'orge. Le maître des pigeons, qui ne comprend pas la politique, trouve que l'oiseau est magnifique et voudrait le garder pour la reproduction.",
        "The dovecote of the citadel has received a pigeon that is not ours. It comes from the coast, it was tired, it saw a light. The message is in Latin, then in Arabic for the man who is to read it: one of my own vassals. They are asking him where my barley is stored. The master of the pigeons, who does not understand politics, finds the bird magnificent, and would like to keep it for breeding."),
       [
           opt("Répondre à sa place. Loin d'ici, l'orge.", "Answer in his stead. Far from here, the barley.", U(5) + F(5) + S.duel(20, "a", "intrigue", "decent_skill_rating", ("Mille Francs assiègent une grange vide", "A thousand Franks lay siege to an empty barn", F(15) + "add_prestige = major_prestige_gain\n"), ("Ils connaissaient l'écriture", "They knew the handwriting", "add_prestige = minor_prestige_loss\n")), 50),
           opt("Montrer le pigeon à l'intéressé, au dîner.", "Show the pigeon to the man concerned, at dinner.", U(15) + "add_dread = medium_dread_gain\n", 45),
           opt("Donner l'oiseau au maître. Il a l'air heureux.", "Give the master his bird. He looks happy.", "add_stress = medium_stress_loss\n" + U(-5) + "add_diplomacy_lifestyle_xp = 500\n", 20),
       ], left=("root", "personality_cynical"), theme="intrigue", bg="study", trigger=WAIT, once=True)

    ev(21, ("La poussière de mes campagnes", "The Dust of My Campaigns"),
       ("Après chaque campagne, un vieux serviteur secoue mon manteau au-dessus d'une boîte. Il y a dix ans qu'il le fait et je viens seulement de lui demander pourquoi. C'est la poussière des routes du jihad, dit-il ; il en fera une brique, et la brique ira sous ma tête, dans la tombe. J'ai soulevé la boîte. Elle est presque pleine. Une bonne partie de cette poussière, je dois l'avouer, vient de routes où je me battais contre mes cousins.",
        "After every campaign, an old servant shakes out my cloak over a box. He has been doing it for ten years, and I have only just asked him why. It is the dust of the roads of jihad, he says; he will make a brick of it, and the brick will go under my head, in the grave. I lifted the box. It is nearly full. A good part of that dust, I must admit, comes from roads where I was fighting my cousins."),
       [
           opt("« Peux-tu trier ? »", "\"Can you sort it?\"", U(15) + "add_piety = medium_piety_gain\n" + stress(honest="-medium", humble="-minor"), 45),
           opt("Il me faut une plus grande boîte.", "I need a bigger box.", F(20) + stress(ambitious="-minor", zealous="-minor"), 45),
           opt("Le remercier. Donner le manteau à laver.", "Thank him. Send the cloak to be washed.", "add_stress = medium_stress_loss\n", 25),
       ], left=("root", "personality_content"), theme="faith", bg="bedchamber", trigger=WAIT + "is_adult = yes\nscope:story.var:beats >= 3\n", once=True)

    # Les décisions ---------------------------------------------------------------------
    ev(30, ("Le plus long tapis de Syrie", "The Longest Carpet in Syria"),
       ("Personne n'est assis au bout, puisque le tapis est rond. C'est une idée de ma mère. Ils sont là, tous : ceux qui se haïssent, ceux qui se doivent de l'argent, celui qui a vendu un défilé aux Francs l'an dernier et qui me félicite pour l'agneau. Je n'ai que ce soir. Demain ils se seront reparlé.",
        "Nobody is sitting at the end of it, since the carpet is round. It was my mother's idea. They are all here: those who hate each other, those who owe each other money, the one who sold a pass to the Franks last year, and who compliments me on the lamb. I have only this evening. By tomorrow they will have talked to one another."),
       [
           opt("Une part du butin pour chacun, écrite et scellée.", "A share of the spoils for each, written and sealed.", pay("medium") + U(25) + cmod("oumma_franks_emirs_modifier", 5) + stress(greedy="minor"), 50, poor("medium")),
           opt("Leur parler de Jérusalem.", "Speak to them of Jerusalem.", pay("minor") + S.duel(30, "b", "diplomacy", "medium_skill_rating", ("Celui du défilé pleure pour de bon", "The one with the pass is truly weeping", U(20) + F(15)), ("On vous demande s'il reste de l'agneau", "They ask if there is any lamb left", U(5))), 45),
           opt("Lire à voix haute les lettres que j'ai interceptées.", "Read aloud the letters I have intercepted.", pay("minor") + U(15) + F(5) + "add_dread = medium_dread_gain\nadd_tyranny = 5\n" + stress(compassionate="minor", deceitful="-minor"), 25),
       ], left=("root", "toast_goblet"), theme="diplomacy", bg="feast", trigger=GT)

    ev(32, ("Une chaire sans mosquée", "A Pulpit without a Mosque"),
       ("Le maître a posé la première planche. Pas un clou : les étoiles de bois se tiennent les unes les autres, douze mille morceaux, et si l'on en retire une, tout s'en souvient. Il a demandé pour quelle mosquée, à cause des mesures. Je le lui ai dit. Il a regardé ses frères. Puis il a pris une corde, et il est allé trouver un marchand qui avait vu Jérusalem, et il lui a fait marcher la largeur de la niche, plusieurs fois, dans la cour.",
        "The master has laid the first plank. Not one nail: the wooden stars hold each other, twelve thousand pieces, and if you take one away, all the others remember it. He asked for which mosque, on account of the measurements. I told him. He looked at his brothers. Then he took a rope, and went to find a merchant who had seen Jerusalem, and made him walk the width of the niche, several times, in the courtyard."),
       [
           opt("Graver la date, et laisser la place du jour.", "Carve the year, and leave a space for the day.", pay("major") + F(30) + setv("minbar") + "add_piety = major_piety_gain\n" + stress(patient="-minor", impatient="medium"), 60),
           opt("L'exposer ici, que chacun voie ce qui manque.", "Display it here, so that all may see what is missing.", pay("major") + F(20) + U(15) + setv("minbar") + "add_prestige = major_prestige_gain\n", 45),
       ], left=("root", "admiration"), theme="faith", bg="courtyard", trigger=GT)

    ev(34, ("Dix ans et dix heures", "Ten Years and Ten Hours"),
       ("L'ambassadeur des Francs est né ici. Il s'évente, il demande des nouvelles de mon foie, il a un cuisinier égyptien. Son grand-père est arrivé avec une croix cousue sur l'épaule et lui a surtout laissé des oliviers. Nous parlons des oliviers. Puis de la trêve. Puis d'un nouveau, débarqué au printemps, qui a insulté tout le monde et qu'il a fallu mettre au lit. « Vous n'imaginez pas ce que nous endurons », dit-il.",
        "The ambassador of the Franks was born here. He fans himself, he asks after my liver, he has an Egyptian cook. His grandfather arrived with a cross sewn on his shoulder, and left him mostly olive trees. We talk about the olive trees. Then about the truce. Then about a newcomer, landed in the spring, who insulted everybody and had to be put to bed. \"You cannot imagine what we endure,\" he says."),
       [
           opt("Une trêve, un droit de passage, et la moitié des olives.", "A truce, a toll, and half the olives.", F(-20) + U(20) + cmod("oumma_franks_truce_modifier", 5) + "add_gold = medium_gold_value\n" + stress(zealous="medium", content="-minor"), 55),
           opt("Une trêve. Et tous les prisonniers.", "A truce. And all the prisoners.", F(-10) + U(10) + "add_piety = major_piety_gain\n" + legit("minor_legitimacy_gain"), 45),
       ], left=("root", "personality_cynical"), theme="diplomacy", bg="garden", trigger=GT)

    # La marche -------------------------------------------------------------------------
    ev(100, ("Vendredi", "Friday"),
       ("On n'a jamais vu autant de monde se lever si tôt. Les contingents arrivent par toutes les portes avec leurs couleurs, leurs tambours et leurs querelles de préséance. Il y a des Kurdes, des Turcs, des Bédouins, un professeur, trois frères bouchers. [neighbor.GetFirstName|U] est là aussi, avec cent chevaux et un air de n'avoir jamais écrit de lettre à personne. Le vieux serviteur a apporté la boîte.",
        "Nobody has ever seen so many people get up so early. The contingents come in by every gate, with their colors, their drums, and their quarrels over precedence. There are Kurds, Turks, Bedouins, a professor, three brothers who are butchers. [neighbor.GetFirstName|U] is here as well, with a hundred horses, and the air of never having written a letter to anyone. The old servant has brought the box."),
       [
           opt("À Jérusalem.", "To Jerusalem.", "oumma_franks_march_effect = yes\nadd_piety = major_piety_gain\n", 100),
           opt("Pas cette année. Les puits sont bas.", "Not this year. The wells are low.", U(-15) + F(-15) + "add_stress = medium_stress_gain\n", 3),
       ], left=("root", "personality_zealous"), right=("scope:neighbor", "personality_honorable"), theme="war", bg="army_camp", trigger=GT + "oumma_franks_hold_quds_trigger = yes\n",
       immediate=S.person("neighbor", "Ridwan", 36, "scope:host.faith", "scope:host.rite", "culture:turkish", "education_intrigue_3", "deceitful"))

    ev(110, ("Les deux cornes", "The Two Horns"),
       ("Ils ont quitté la source pour venir au secours d'une forteresse, dix lieues de pierres en plein juillet. Au milieu du plateau il y a une colline avec deux sommets, comme des cornes. Derrière nous, le lac. On le voit de partout, il brille, et ils le voient aussi. Cette nuit ils n'ont pas dormi : ils entendaient les nôtres boire. L'herbe est sèche, le vent vient de l'ouest. Le garçon qui tient mon cheval me tire par la manche : « Ils sont battus ! » « Tais-toi, lui ai-je dit. Pas tant que cette tente est debout. »",
        "They have left their spring to come to the aid of a fortress, ten leagues of stones in the middle of July. In the middle of the plateau is a hill with two peaks, like horns. Behind us is the lake. It can be seen from everywhere, it shines, and they see it too. Last night they did not sleep: they could hear our men drinking. The grass is dry, the wind is from the west. The boy who holds my horse tugs at my sleeve: \"They are beaten!\" \"Be quiet,\" I told him. \"Not while that tent is standing.\""),
       [
           opt("Mettre le feu à l'herbe.", "Set fire to the grass.", S.duel(110, "a", "martial", "decent_skill_rating", ("La tente rouge tombe. On vous amène un roi qui a soif", "The red tent falls. They bring you a king who is thirsty", F(20) + U(10) + cmod("oumma_franks_springs_modifier", 3) + "add_prestige = massive_prestige_gain\nhidden_effect = { title:c_jerusalem.holder.top_liege ?= { add_character_modifier = { modifier = oumma_franks_thirst_modifier years = 2 } } }\n"),
                      ("Le vent tourne", "The wind turns", U(-15) + "add_prestige = medium_prestige_loss\n"), base=60), 55),
           opt("Attendre. La soif travaille pour rien.", "Wait. Thirst works for free.", F(5) + cmod("oumma_franks_springs_modifier", 2) + "add_prestige = major_prestige_gain\n" + stress(patient="-medium", impatient="medium"), 45),
           opt("Leur porter de l'eau.", "Carry water to them.", F(-15) + U(-10) + "add_piety = massive_piety_gain\nadd_prestige = medium_prestige_gain\n" + stress(compassionate="-major"), 6, "ai_value_modifier = { ai_compassion = 0.3 }"),
       ], left=("root", "personality_bold"), theme="battle", bg="wilderness_mountains", trigger=WAR, once=True)

    ev(111, ("L'eau glacée", "Iced Water"),
       ("J'ai tendu au roi une coupe d'eau de rose et de neige. Il a bu, puis il l'a passée à [castellan.GetFirstName]. « C'est toi qui la lui donnes, lui ai-je fait dire. Pas moi. » Chez nous, l'homme qui a bu de ta main ne peut plus mourir de ta main. Le seigneur du château rouge a bu quand même, et il m'a regardé par-dessus le bord. Il sait compter les caravanes, lui aussi. Il y a dans la tente un silence comme avant une vente.",
        "I handed the king a cup of rose water and snow. He drank, then passed it to [castellan.GetFirstName]. \"It is you who give it to him,\" I had him told. \"Not I.\" With us, a man who has drunk from your hand can no longer die by it. The lord of the red castle drank all the same, and looked at me over the rim. He too can count caravans. There is a silence in the tent like the one before a sale."),
       [
           opt("J'avais juré.", "I had sworn.", F(15) + "add_dread = major_dread_gain\nadd_prestige = major_prestige_gain\n" + S.tip("castellan_dies", "[castellan.GetFirstName|U] meurt de votre main.", "[castellan.GetFirstName|U] dies by your hand.", "scope:castellan ?= {\n\tdeath = {\n\t\tdeath_reason = death_execution\n\t\tkiller = root\n\t}\n}\n") + stress(vengeful="-major", forgiving="medium", wrathful="-minor"), 60),
           opt("L'échanger contre toute sa forteresse.", "Trade him for the whole of his fortress.", U(15) + "add_gold = major_gold_value\n" + F(-10) + stress(honest="major", greedy="-minor"), 25),
           opt("Lui tendre la coupe moi-même.", "Hand him the cup myself.", F(-10) + "add_piety = major_piety_gain\nadd_stress = medium_stress_loss\n" + legit("medium_legitimacy_gain") + stress(forgiving="-major", vengeful="major", honest="medium"), 10),
       ], left=("root", "throne_room_ruler"), right=("scope:castellan", "fear"), theme="dread", bg="ep3_military_tent", trigger=WAR + has("oath") + alive("castellan"), immediate=ref("castellan"), once=True)

    ev(112, ("L'automne des alliés", "The Autumn of the Allies"),
       ("La pluie vient. Le seigneur de Sinjar voudrait rentrer, il a mal aux dents. Celui de la Djézireh a des récoltes. Leurs hommes n'ont pas été payés depuis trois mois, ce qui est vrai, et ils n'ont pas vu leurs femmes depuis cinq, ce qui est vrai aussi. Ils viennent me baiser la main un par un, avec leurs bagages déjà faits. Chacun promet de revenir au printemps. Je crois même qu'ils sont sincères.",
        "The rains are coming. The lord of Sinjar would like to go home, he has a toothache. The one from the Jazira has crops. Their men have not been paid for three months, which is true, and have not seen their wives for five, which is also true. They come to kiss my hand one by one, with their baggage already packed. Each promises to return in the spring. I even believe they are sincere."),
       [
           opt("Payer. Tout, ce soir, sur une couverture.", "Pay. Everything, tonight, on a blanket.", pay("major") + U(20) + "add_prestige = medium_prestige_gain\n", 45, poor("major"), can_pay("major")),
           opt("Les laisser partir par moitiés.", "Let them leave by halves.", U(-5) + legit("minor_legitimacy_gain") + "add_stress = minor_stress_loss\n" + stress(just="-minor"), 45),
           opt("Celui de Sinjar, je lui coupe la main qu'il me baise.", "As for the one from Sinjar, I shall cut off the hand he kisses with.", U(-15) + F(5) + "add_dread = major_dread_gain\n" + stress(wrathful="-medium", compassionate="medium"), 15),
       ], left=("root", "stress"), theme="martial", bg="army_camp", trigger=WAR, once=True)

    ev(113, ("L'homme qui sait éteindre le feu", "The Man Who Knows about Fire"),
       ("Trois tours roulantes, plus hautes que le mur, couvertes de peaux trempées de vinaigre. Le naphte coule dessus et s'éteint. Un garçon de Damas, fils de chaudronnier, prétend qu'il a trouvé un mélange. Les gens du métier rient. Il ne veut pas d'argent. Il lance d'abord des pots vides, et les Francs, du haut de la tour, se moquent de lui, dansent, l'appellent. Il lance ensuite un pot qui n'est pas vide.",
        "Three rolling towers, taller than the wall, covered in hides soaked in vinegar. Naphtha runs down them and goes out. A boy from Damascus, a coppersmith's son, claims he has found a mixture. The men of the trade laugh. He does not want money. First he throws empty pots, and the Franks, from the top of the tower, mock him, dance, call to him. Then he throws a pot that is not empty."),
       [
           opt("Lui demander ce qu'il veut.", "Ask him what he wants.", F(20) + "add_prestige = major_prestige_gain\nadd_piety = medium_piety_gain\nhidden_effect = { title:c_jerusalem.holder.top_liege ?= { add_character_modifier = { modifier = oumma_franks_thirst_modifier years = 1 } } }\n", 55),
           opt("Enfermer la recette, et le garçon.", "Lock up the recipe, and the boy.", F(5) + cmod("oumma_franks_springs_modifier", 2) + "add_dread = minor_dread_gain\n" + stress(just="medium", paranoid="-minor"), 25),
           opt("Recueillir ceux qui ont sauté.", "Take in those who jumped.", F(-5) + "add_piety = major_piety_gain\nadd_prestige = medium_prestige_gain\n" + stress(compassionate="-medium"), 30),
       ], left=("root", "shock"), theme="war", bg="burning_building", trigger=WAR, once=True)

    ev(114, ("Le chevalier qui a prêté serment", "The Knight under Oath"),
       ("Il m'avait demandé un sauf-conduit pour aller chercher sa femme dans Jérusalem, une nuit, sans épée. Je l'avais donné. En ville on l'a reconnu, on s'est accroché à ses étriers : il ne restait que deux chevaliers et des bourgeois. Il m'écrit, très embarrassé. Il a juré devant moi, et il a juré devant eux. Il demande lequel des deux serments je le prie de rompre. Il ajoute que sa femme va bien.",
        "He had asked me for a safe conduct to fetch his wife from Jerusalem, for one night, without a sword. I had granted it. In the city he was recognized, they clung to his stirrups: there were only two knights left, and townsmen. He writes to me, deeply embarrassed. He has sworn before me, and he has sworn before them. He asks which of the two oaths I would have him break. He adds that his wife is well."),
       [
           opt("Celui qu'il m'a fait. Et envoyer une escorte à sa femme.", "The one he made to me. And send an escort for his wife.", "add_prestige = major_prestige_gain\n" + legit("medium_legitimacy_gain") + setv("pears") + "add_stress = medium_stress_loss\n" + stress(just="-minor", vengeful="medium"), 50, "ai_value_modifier = { ai_honor = 0.4 }"),
           opt("Aucun. Qu'il ouvre la porte.", "Neither. Let him open the gate.", S.duel(114, "b", "diplomacy", "medium_skill_rating", ("Il n'ouvre pas. Mais il commence à compter ce qui reste de farine", "He does not open it. But he begins to count what flour is left", F(5) + U(10) + setv("pears")), ("Il fait chevalier tout garçon de plus de seize ans", "He knights every boy over sixteen", F(-10))), 35),
           opt("Il n'y a pas de serment avec eux.", "There is no oath with them.", F(10) + "add_prestige = medium_prestige_loss\n" + stress(honest="medium", zealous="-minor"), 20),
       ], left=("root", "reading"), theme="diplomacy", bg="ep3_military_tent", trigger=WAR, once=True)

    # Jérusalem -------------------------------------------------------------------------
    ev(200, ("La porte de David", "The Gate of David"),
       ("Leur envoyé a changé de ton au milieu d'une phrase. Si je refuse des conditions, dit-il, ils tueront leurs propres enfants, puis les cinq mille captifs musulmans, puis ils abattront le Dôme pierre par pierre, et ensuite ils sortiront. Il y a dans mon camp des hommes qui attendent depuis que leur grand-père le leur a raconté. Ils connaissent le chiffre des morts d'alors. Ils ne m'ont rien demandé. Ils me regardent, et le soleil est exactement où il doit être pour la prière.",
        "Their envoy changed his tone in the middle of a sentence. If I refuse to give terms, he says, they will kill their own children, then the five thousand Muslim captives, then pull down the Dome stone by stone, and after that they will come out. In my camp there are men who have been waiting ever since their grandfather told them of it. They know the number of the dead of that time. They have not asked me for anything. They are looking at me, and the sun is exactly where it should be for prayer."),
       [
           opt("Dix dinars par homme, cinq par femme, un par enfant. Et la vie.", "Ten dinars a man, five a woman, one a child. And their lives.", "add_gold = major_gold_value\n" + cmod("oumma_franks_quds_modifier", 60) + cmod("oumma_franks_mercy_modifier", 40) + legit("major_legitimacy_gain") + "add_piety = massive_piety_gain\nadd_prestige = massive_prestige_gain\n" + setv("mercy") + stress(compassionate="-major", vengeful="medium"), 65),
           opt("La vie. Et que les pauvres sortent par la petite porte, sans compter.", "Their lives. And let the poor go out by the small gate, uncounted.", cmod("oumma_franks_quds_modifier", 60) + cmod("oumma_franks_mercy_modifier", 80) + legit("major_legitimacy_gain") + "add_piety = massive_piety_gain\nadd_prestige = massive_prestige_gain\nadd_stress = major_stress_loss\n" + setv("mercy") + stress(greedy="major", generous="-major"), 35, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Comme en leur temps.", "As in their day.", cmod("oumma_franks_quds_modifier", 30) + cmod("oumma_franks_blood_modifier", 40) + "add_dread = massive_dread_gain\nadd_prestige = major_prestige_gain\n" + "title:c_jerusalem = { change_prosperity_level = -8 }\n" + setv("blood") + stress(compassionate="massive", just="major", vengeful="-major", sadistic="-major"), 8, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "personality_zealous"), theme="faith", bg="ep3_city_gate", trigger=GT + "title:c_jerusalem.holder.top_liege ?= root\n")

    ev(202, ("Les semailles", "The Sowing"),
       ("On rentre. Personne ne le dit comme cela : on dit que l'on hiverne, que l'on refait les chevaux. Les trois frères bouchers ne sont plus que deux, et ils portent à eux deux le couteau du troisième. [neighbor.GetFirstName|U] a déjà écrit à quelqu'un, je le vois à ses doigts. Au dernier virage, d'où l'on aperçoit la coupole quand l'air est propre, la colonne a ralenti sans que je donne d'ordre.",
        "We are going home. Nobody puts it that way: they say that we are wintering, that we are resting the horses. The three brothers who were butchers are now only two, and between them they carry the third one's knife. [neighbor.GetFirstName|U] has already written to somebody, I can tell by the fingers. At the last bend, from which one can see the dome when the air is clean, the column slowed down without my giving any order."),
       [
           opt("La laisser ralentir.", "Let it slow down.", F(10) + U(-20) + "add_stress = medium_stress_gain\nadd_piety = medium_piety_gain\n", 50),
           opt("Compter ce qu'il faudrait la prochaine fois.", "Work out what would be needed next time.", U(-10) + F(-10) + "add_martial_lifestyle_xp = 1000\n" + stress(diligent="-minor"), 45),
           opt("Ce n'était pas à moi de le faire.", "It was not for me to do.", U(-30) + F(-20) + "add_stress = major_stress_loss\n", 10),
       ], left=("root", "sadness"), right=("scope:neighbor", "personality_cynical"), theme="war", bg="wilderness_desert", trigger=GT, immediate=ref("neighbor"))

    ev(205, ("Un autre l'a fait", "Someone Else Did It"),
       ("La nouvelle est arrivée par le marché aux épices, avant le courrier. Jérusalem est rouverte, et ce n'est pas par moi. J'ai fait distribuer des aumônes, tirer des feux, lire la sourate de la Victoire. On m'a félicité. J'ai remercié. Le soir, j'ai sorti la carte usée au pli, et j'ai cherché ce que j'aurais pu faire de plus vite.",
        "The news came by way of the spice market, ahead of the courier. Jerusalem is open again, and not by my doing. I have had alms given out, fires lit, the sura of Victory read. People congratulated me. I thanked them. In the evening, I took out the map worn through at the fold, and tried to see what I could have done faster."),
       [
           opt("Lui envoyer la carte.", "Send the map to whoever did it.", "add_piety = major_piety_gain\nadd_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n" + stress(humble="-medium", ambitious="medium") + QUIET, 60),
           opt("La garder.", "Keep it.", "add_stress = minor_stress_gain\nadd_prestige = minor_prestige_gain\n" + QUIET, 40),
       ], left=("root", "disbelief"), theme="faith", bg="study", trigger=GT,
       variants=(("title:c_jerusalem.holder.top_liege ?= { has_title = title:e_byzantium }",
                  "La nouvelle est arrivée par le marché aux épices, avant le courrier. Les Francs ne tiennent plus Jérusalem. L'empereur de Constantinople l'a reprise, en frère, et ils ont chanté des psaumes ensemble avant de se disputer les clés. Mes émirs trouvent cela très drôle. J'ai sorti la carte usée au pli. Avec les Romains, au moins, on se connaît.",
                  "The news came by way of the spice market, ahead of the courier. The Franks no longer hold Jerusalem. The emperor of Constantinople has taken it back, as a brother, and they sang psalms together before quarreling over the keys. My emirs find this very funny. I took out the map worn through at the fold. With the Romans, at least, we know each other."),))

    ev(206, ("L'habitude", "Habit"),
       ("Il y a vingt ans que nous leur faisons la guerre, et personne ici n'a connu l'époque où ils n'y étaient pas. Leurs huiles sont bonnes. Les enfants connaissent le blason de leurs châteaux et les dessinent sur les murs, avec les couleurs exactes. Un vieil homme mange encore du pain, chaque année, dans la mosquée, le premier vendredi de ramadan. Les gens lui sourient. On croit que c'est une coutume.",
        "We have been at war with them for twenty years, and nobody here has known a time when they were not there. Their oil is good. The children know the arms of their castles, and draw them on the walls, in the right colors. An old man still eats bread, every year, in the mosque, on the first Friday of Ramadan. People smile at him. They think it is a custom."),
       [
           opt("M'asseoir et manger avec lui.", "Sit down, and eat with him.", F(30) + U(10) + "add_piety = major_piety_gain\n" + setv("beats", "8") + stress(cynical="medium", zealous="-medium"), 40, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("Signer la grande trêve. Celle qui dure.", "Sign the great truce. The one that lasts.", cmod("oumma_franks_truce_modifier", 30) + "add_gold = major_gold_value\nadd_prestige = minor_prestige_loss\nadd_stress = medium_stress_loss\n" + QUIET, 50),
       ], left=("root", "sadness"), theme="realm", bg="temple_mosque", trigger=GT)

    # La ville reprise ------------------------------------------------------------------
    ev(150, ("Douze mille morceaux", "Twelve Thousand Pieces"),
       ("Elle a voyagé debout, sur un chariot, enveloppée de feutre, et dans chaque village on sortait pour la voir passer. Le maître est mort. Son plus jeune frère est venu, avec la corde. Il a mesuré la niche. Il a eu un moment de doute, puis il s'est mis à rire tout seul : le marchand marchait à grands pas, et ils avaient corrigé. Elle entre à un doigt près. Il reste, en bas, une place vide pour le jour.",
        "It traveled standing up, on a cart, wrapped in felt, and in every village people came out to see it pass. The master is dead. His youngest brother has come, with the rope. He measured the niche. He had a moment of doubt, then began to laugh to himself: the merchant had long strides, and they had allowed for it. It fits to within a finger's breadth. At the bottom, there is an empty space left for the day."),
       [
           opt("Graver le jour.", "Carve the day.", "add_piety = massive_piety_gain\n" + legit("major_legitimacy_gain") + "add_prestige = major_prestige_gain\nadd_stress = major_stress_loss\n", 60),
           opt("Y faire monter le vieux cadi, avec son morceau de pain.", "Send the old cadi up into it, with his piece of bread.", "add_piety = massive_piety_gain\nadd_prestige = massive_prestige_gain\n" + legit("medium_legitimacy_gain"), 70, "", alive("preacher")),
       ], left=("root", "prayer"), theme="faith", bg="temple_mosque", trigger=WON + has("minbar"), immediate=ref("preacher"), once=True)

    ev(151, ("L'eau de rose", "Rose Water"),
       ("On a lavé le Rocher à l'eau de rose, et mon neveu y a travaillé lui-même, les manches relevées. Un officier propose maintenant de raser leur église, celle du Tombeau. « Ils viennent de l'autre bout du monde pour elle. Sans elle, ils ne viendront plus. » Un autre fait remarquer qu'ils viennent pour l'endroit, pas pour les pierres, et que lorsque Omar a pris la ville, il a laissé l'église où elle était. Il a même refusé d'y prier, de peur que nous n'en fassions une mosquée.",
        "The Rock has been washed with rose water, and my nephew worked at it himself, with his sleeves rolled up. An officer now proposes to raze their church, the one of the Tomb. \"They come from the other end of the world for it. Without it, they will come no more.\" Another observes that they come for the place, not for the stones, and that when Umar took the city, he left the church where it was. He even refused to pray in it, for fear that we would make a mosque of it."),
       [
           opt("Omar avait raison. Rouvrir l'église.", "Umar was right. Reopen the church.", "title:c_jerusalem = { add_county_modifier = { modifier = oumma_franks_city_modifier years = 60 } }\nadd_piety = major_piety_gain\n" + legit("medium_legitimacy_gain") + stress(zealous="minor", just="-medium"), 60),
           opt("La rouvrir, à dix pièces l'entrée.", "Reopen it, at ten pieces a visit.", "title:c_jerusalem = { add_county_modifier = { modifier = oumma_franks_city_modifier years = 30 } }\nadd_gold = major_gold_value\n" + stress(greedy="-medium"), 40),
           opt("Les pierres serviront au mur.", "The stones will serve for the wall.", "add_dread = medium_dread_gain\nadd_character_modifier = { modifier = oumma_franks_blood_modifier years = 25 }\n" + setv("blood") + stress(just="medium", zealous="-minor"), 10, "ai_value_modifier = { ai_zeal = 0.2 }"),
       ], left=("root", "personality_rational"), theme="faith", bg="temple", trigger=WON, once=True)

    ev(152, ("Ceux qui reviennent", "Those Who Return"),
       ("J'ai fait savoir que les juifs pouvaient rentrer. Les Francs les en avaient chassés. Il en est venu du Yémen, d'Ascalon, du Maghreb, et trois rabbins d'un pays si froid qu'ils demandaient des nouvelles du soleil. Un vieux de Naplouse, musulman celui-là, a retrouvé la maison de son arrière-grand-père. Une famille y vit. Ils sont chrétiens d'ici, ils ont fui, ils sont revenus eux aussi. Ils sont tous assis devant la porte, et il y a trois clés pour la même serrure.",
        "I have let it be known that the Jews might come back. The Franks had driven them out. Some have come from Yemen, from Ascalon, from the Maghreb, and three rabbis from a country so cold that they were asking for news of the sun. An old man of Nablus, a Muslim this one, has found his great-grandfather's house. A family lives there. They are Christians of these parts, they fled, they too have come back. They are all sitting before the door, and there are three keys for the same lock."),
       [
           opt("Un juge, et trois maisons. J'en ai plus que de gens.", "A judge, and three houses. I have more of them than people.", pay("medium") + "title:c_jerusalem = { change_prosperity_level = 5 }\nadd_piety = major_piety_gain\n" + legit("medium_legitimacy_gain") + stress(just="-medium"), 50, poor("medium"), can_pay("medium")),
           opt("Essayer les clés.", "Try the keys.", "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\ntitle:c_jerusalem = { change_prosperity_level = 2 }\n", 40),
           opt("Au plus offrant.", "To the highest bidder.", "add_gold = medium_gold_value\n" + legit("minor_legitimacy_loss") + stress(greedy="-minor", just="medium"), 15),
       ], left=("root", "personality_compassionate"), theme="realm", bg="alley_day", trigger=WON, once=True)

    ev(153, ("La boîte est pleine", "The Box Is Full"),
       ("Le vieux serviteur est mort ce matin, sans avoir fait sa brique. On a trouvé la boîte sous son lit, fermée avec une ficelle. Dessus il avait tracé un trait, puis un autre plus haut, puis un autre, et sous le dernier : « assez ». Le trésorier, lui, voudrait me parler. J'ai donné tant de chevaux, de robes et de villes cette année qu'il cache désormais de l'or pour les urgences et prie Dieu que je ne le trouve pas. Il y a, en tout, quarante-sept pièces d'argent.",
        "The old servant died this morning, without having made his brick. They found the box under his bed, tied with string. On it he had drawn a line, then another one higher up, then another, and beneath the last: \"enough\". The treasurer, for his part, would like a word with me. I have given away so many horses, robes, and cities this year that he now hides gold for emergencies, and prays to God that I will not find it. There are, in all, forty-seven pieces of silver."),
       [
           opt("Les donner aussi.", "Give those away as well.", "add_piety = massive_piety_gain\nadd_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n" + stress(generous="-major", greedy="major"), 45),
           opt("Lui dire que j'ai vu où il cache le reste. Et l'y laisser.", "Tell him I have seen where he hides the rest. And leave it there.", "add_gold = medium_gold_value\nadd_stress = medium_stress_loss\n", 45),
           opt("Faire la brique moi-même.", "Make the brick myself.", "add_piety = major_piety_gain\n" + legit("medium_legitimacy_gain") + stress(arrogant="minor", humble="-medium"), 40),
       ], left=("root", "sadness"), theme="death", bg="bedchamber", trigger=WON, once=True)

    # Le roi venu de la mer ---------------------------------------------------------------
    ev(170, ("Des voiles, du nord au sud", "Sails, from North to South"),
       ("Là-bas on a peint un tableau, dit mon espion : un cavalier arabe dont le cheval souille le tombeau de leur Christ. On le promène de ville en ville, et les gens quittent leurs champs. Trois rois ont juré. L'un s'est noyé dans une rivière peu profonde, l'autre est malade et compte ses dépenses. Le troisième s'appelle [king.GetFirstName]. Il a pris une île en chemin, parce qu'elle était là. Il a la fièvre, il se fait porter en litière devant les murs, et de sa litière il tire à l'arbalète.",
        "Over there they have painted a picture, says my spy: an Arab rider whose horse is fouling the tomb of their Christ. It is carried from town to town, and people leave their fields. Three kings have sworn. One drowned in a shallow river, another is ill and counting his expenses. The third is called [king.GetFirstName]. He took an island on the way, because it was there. He has a fever, he is carried in a litter before the walls, and from his litter he shoots a crossbow."),
       [
           opt("Le recevoir sur la plage.", "Receive him on the beach.", "oumma_franks_sea_king_effect = yes\nadd_prestige = medium_prestige_gain\n" + stress(brave="-minor", craven="medium"), 50),
           opt("Raser les murs de la côte. Qu'il n'ait rien à prendre.", "Raze the walls of the coast. Leave him nothing to take.", "oumma_franks_sea_king_effect = yes\nhidden_effect = { scope:king ?= { add_character_modifier = { modifier = oumma_franks_thirst_modifier years = 2 } } }\nadd_prestige = minor_prestige_loss\nadd_stress = medium_stress_gain\n", 45),
           opt("Lui envoyer mon médecin.", "Send him my doctor.", "oumma_franks_sea_king_effect = yes\n" + setv("pears") + "add_piety = medium_piety_gain\nadd_prestige = major_prestige_gain\n" + stress(compassionate="-medium"), 35),
       ], left=("root", "survey"), right=("scope:king", "personality_bold"), theme="war", bg="docks", trigger=WON, immediate="scope:story = { oumma_franks_create_king_effect = yes }\n" + KING)

    ev(171, ("Poires et neige", "Pears and Snow"),
       ("Le roi a toujours la fièvre. Il a fait demander des fruits, et si possible de la neige. Mes émirs se sont récriés. J'ai fait descendre de la montagne une charge de neige entre deux couches de paille, avec des poires et des prunes. Mon envoyé est revenu avec des compliments, et le nombre exact des chevaliers encore debout dans son camp. C'est trois cents. Je ne sais pas lequel des deux a été le plus poli.",
        "The king still has a fever. He has sent to ask for fruit and, if possible, snow. My emirs protested. I had a load of snow brought down from the mountain between two layers of straw, with pears and plums. My envoy came back with compliments, and the exact number of knights still on their feet in his camp. It is three hundred. I do not know which of the two was the more polite."),
       [
           opt("Encore des poires.", "More pears.", "add_prestige = medium_prestige_gain\n" + setv("pears") + like("king", "respect", 40) + "add_stress = minor_stress_loss\n", 45),
           opt("Trois cents. Cette nuit.", "Three hundred. Tonight.", S.duel(171, "b", "martial", "medium_skill_rating", ("On le surprend sans bottes. Il se bat quand même, mais il recule", "They surprise him without his boots. He fights all the same, but he falls back", "add_prestige = major_prestige_gain\nhidden_effect = { scope:king ?= { add_character_modifier = { modifier = oumma_franks_thirst_modifier years = 1 } } }\n"),
                                                                 ("Il n'avait que dix chevaux, et personne n'a osé avancer. Il a déjeuné devant vos lignes", "He had only ten horses, and nobody dared advance. He had lunch before your lines", "add_prestige = major_prestige_loss\nadd_stress = medium_stress_gain\n"), base=45) + stress(honest="medium", just="minor"), 35),
       ], left=("root", "personality_content"), right=("scope:king", "sick"), theme="diplomacy", bg="ep3_military_tent", trigger=SEAWAR + alive("king"), immediate=KING, once=True)

    ev(172, ("Le nageur", "The Swimmer"),
       ("Il s'appelait Isa. Il passait la nuit, à la nage, sous les coques des Francs, avec des lettres et de l'or cousus à la ceinture, et de l'autre côté il lâchait un pigeon pour dire qu'il était arrivé. Mardi il n'y a pas eu de pigeon. Vendredi, des enfants jouaient sur la plage de la ville assiégée et la mer leur a rendu un homme. La ceinture était pleine. Il ne manquait pas une pièce. « On n'avait jamais vu, a dit mon secrétaire, un mort remettre ce qu'on lui avait confié. »",
        "His name was Isa. He crossed by night, swimming, under the hulls of the Franks, with letters and gold sewn into his belt, and on the other side he released a pigeon to say that he had arrived. On Tuesday there was no pigeon. On Friday, children were playing on the beach of the besieged city, and the sea gave them back a man. The belt was full. Not one piece was missing. \"Never before,\" said my secretary, \"has a dead man been seen to deliver what was entrusted to him.\""),
       [
           opt("L'or à sa mère. Tout.", "The gold to his mother. All of it.", pay("minor") + "add_piety = major_piety_gain\n" + legit("medium_legitimacy_gain") + stress(compassionate="-medium", greedy="medium"), 55, "", can_pay("minor")),
           opt("Demander qui sait nager.", "Ask who can swim.", "add_prestige = medium_prestige_gain\nadd_character_modifier = { modifier = oumma_franks_springs_modifier years = 1 }\n", 45),
       ], left=("root", "sadness"), theme="war", bg="docks", trigger=SEAWAR, once=True)

    ev(173, ("La sœur du roi", "The King's Sister"),
       ("Mon cousin s'est présenté avec l'air d'un homme qui n'est pour rien dans ce qu'il va dire. Le roi propose de lui donner sa sœur. Ils régneraient ensemble à Jérusalem, elle sur la côte, lui sur l'intérieur, les prisonniers rentreraient, tout le monde aussi. Je suis presque sûr que c'est une plaisanterie. J'ai dit oui tout de suite, trois fois, devant témoins, pour voir. Le lendemain on nous apprend que la sœur est entrée dans une colère effroyable, et l'on demande si mon cousin ne voudrait pas, par hasard, se faire chrétien.",
        "My cousin presented himself with the air of a man who has no part in what he is about to say. The king proposes to give him his sister. They would reign together in Jerusalem, she over the coast, he over the inland, the prisoners would go home, and so would everybody else. I am almost certain it is a joke. I said yes at once, three times, before witnesses, to see. The next day we are told that the sister has flown into a frightful rage, and they inquire whether my cousin might not, by any chance, care to become a Christian."),
       [
           opt("Faire durer. Chaque semaine il perd des hommes.", "Draw it out. Every week he loses men.", S.duel(173, "a", "diplomacy", "medium_skill_rating", ("Six semaines de politesses. Une armée fond très bien en six semaines", "Six weeks of courtesies. An army melts very nicely in six weeks", "add_prestige = medium_prestige_gain\nhidden_effect = { scope:king ?= { add_character_modifier = { modifier = oumma_franks_thirst_modifier years = 1 } } }\n"), ("C'était lui qui faisait durer", "It was he who was drawing it out", "add_prestige = minor_prestige_loss\nadd_stress = minor_stress_gain\n")), 45),
           opt("Proposer ma nièce.", "Offer my niece.", setv("pears") + like("king", "respect", 30) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n", 35),
           opt("Mon cousin a l'air déçu. L'envoyer dîner chez eux.", "My cousin looks disappointed. Send him to dine with them.", setv("pears") + "add_diplomacy_lifestyle_xp = 750\n" + like("king", "respect", 20), 35),
       ], left=("root", "disbelief"), right=("scope:king", "laugh"), theme="marriage", bg="ep3_military_tent", trigger=SEAWAR + alive("king"), immediate=KING, once=True)

    ev(174, ("Trois ans et huit mois", "Three Years and Eight Months"),
       ("Il est malade et je suis malade. Il voit Jérusalem d'une colline et se cache les yeux derrière son bouclier : s'il ne peut pas la prendre, dit-il, il ne la regardera pas. Chez lui, son frère lui vole son royaume. Chez moi, on me montre des coffres vides avec beaucoup de tact. Il écrit : « Les musulmans et les Francs sont à bout, le pays est ruiné. » Je n'ai rien à changer à la phrase. Il garderait la côte pour ses marchands, nous garderions la ville, et leurs pèlerins y viendraient sans armes, manger à notre table.",
        "He is ill, and I am ill. From a hill he sees Jerusalem, and hides his eyes behind his shield: if he cannot take it, he says, he will not look at it. At home, his brother is stealing his kingdom. In mine, I am shown empty chests with a great deal of tact. He writes: \"The Muslims and the Franks are at the end of their strength, the land is ruined.\" I have nothing to change in the sentence. His merchants would trade along the coast, we would keep the city, and their pilgrims would come there without weapons, to eat at our table."),
       [
           opt("Donnez-moi votre main. Elle tremble aussi.", "Give me your hand. It is shaking too.", S.tip("sea_peace", "La guerre prend fin. Vous gardez Jérusalem et la côte, les pèlerins viennent librement.", "The war ends. You keep Jerusalem and the coast, and the pilgrims come freely.", SEA_PEACE) + "add_piety = major_piety_gain\nadd_prestige = medium_prestige_gain\n", 55, "modifier = { add = 25 scope:story = { has_variable = pears } }"),
           opt("Il est venu prendre une ville. Il n'aura même pas la plage.", "He came to take a city. He will not even have the beach.", "add_prestige = medium_prestige_gain\n" + legit("minor_legitimacy_gain") + stress(ambitious="-minor", patient="minor"), 35),
       ], left=("root", "personality_rational"), right=("scope:king", "personality_honorable"), theme="diplomacy", bg="ep3_military_tent", trigger=SEAWAR + alive("king") + "NOT = { scope:story = { has_variable = war_begins } }\n", immediate=KING, once=True)

    ev(175, ("Deux armées qui attendent", "Two Armies Waiting"),
       ("À force de se faire face, on s'est mis à se parler. Le jeudi, entre les tranchées, il y a des combats d'enfants : deux des nôtres contre deux des leurs, on parie, les pères crient. Un petit Franc a pris un des nôtres par la taille et l'a déclaré prisonnier, et l'on a payé sa rançon, deux dinars, très sérieusement. Des soldats dansent avec ceux qu'ils ont manqués le mercredi. Mes officiers me disent que c'est mauvais pour la guerre.",
        "By dint of facing each other, they have begun to talk. On Thursdays, between the trenches, there are fights between children: two of ours against two of theirs, with bets, and fathers shouting. A little Frank seized one of ours around the waist and declared him a prisoner, and his ransom was paid, two dinars, in all seriousness. Soldiers dance with those they missed on Wednesday. My officers tell me that this is bad for the war."),
       [
           opt("Je l'espère.", "I hope so.", "add_stress = major_stress_loss\nadd_piety = minor_piety_gain\n" + setv("pears") + stress(zealous="minor", compassionate="-minor"), 45),
           opt("Parier deux dinars.", "Bet two dinars.", "add_stress = medium_stress_loss\nadd_prestige = minor_prestige_gain\n", 40),
           opt("Les faire rentrer. C'est vendredi demain.", "Send them back in. Tomorrow is Friday.", legit("minor_legitimacy_gain") + "add_dread = minor_dread_gain\n", 25),
       ], left=("root", "laugh"), theme="friendly", bg="army_camp", trigger=SEAWAR, once=True)

    GOLD = cmod("oumma_franks_quds_modifier", 80) + "house ?= { add_house_modifier = { modifier = oumma_franks_quds_modifier years = 60 } }\n"
    ev(210, ("La plage", "The Beach"),
       ("Il ne reste du roi venu de la mer qu'un cheval bai qui erre dans les vagues, et que personne n'arrive à attraper. On m'apporte sa bannière, trois lions, ou trois léopards, les avis divergent. L'homme lui-même attend sous une toile, il a refusé de s'asseoir. Il demande si c'est bien moi qui ai envoyé les poires.",
        "All that remains of the king from the sea is a bay horse wandering in the waves, which nobody can catch. They bring me his banner, three lions, or three leopards, opinions differ. The man himself is waiting under an awning, and has refused to sit down. He asks if it was really I who sent the pears."),
       [
           opt("Un bateau, son cheval, et des poires pour la route.", "A boat, his horse, and pears for the journey.", GOLD + S.tip("king_freed", "[king.GetFirstName|U] rentre chez lui, libre.", "[king.GetFirstName|U] goes home, a free man.", "scope:king ?= {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n}\n") + "add_prestige = massive_prestige_gain\nadd_piety = major_piety_gain\n" + cmod("oumma_franks_mercy_modifier", 40) + QUIET, 50),
           opt("La rançon d'un roi. On y ajoutera le cheval.", "A king's ransom. The horse will be added to the bill.", GOLD + S.tip("king_ransomed", "[king.GetFirstName|U] rentre chez lui contre une énorme rançon.", "[king.GetFirstName|U] goes home for an enormous ransom.", "scope:king ?= {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n}\n") + "add_gold = massive_gold_value\nadd_prestige = major_prestige_gain\n" + QUIET, 50),
       ], left=("root", "personality_honorable"), right=("scope:king", "personality_bold"), theme="war", bg="docks", trigger=GT, immediate="scope:defender ?= { save_scope_as = victor }\n" + KING)

    ev(211, ("La côte", "The Coast"),
       ("Il a la côte. Il a rebâti un mur en trois semaines, en portant des pierres lui-même, ce que mes maçons racontent encore. Mais il n'est pas monté jusqu'ici. Le matin, quand l'air est propre, je vois la mer du haut de la tour, et eux, je suppose, voient la coupole. Il y a entre nous une route. Des deux côtés, on a commencé par y poster des soldats, puis un marchand de fruits.",
        "He has the coast. He rebuilt a wall in three weeks, carrying stones himself, which my masons still talk about. But he did not come up as far as this. In the morning, when the air is clean, I can see the sea from the top of the tower, and they, I suppose, can see the dome. There is a road between us. On both sides, they began by posting soldiers on it, then a fruit seller."),
       [
           opt("Tenir la ville. La mer peut attendre.", "Hold the city. The sea can wait.", cmod("oumma_franks_quds_modifier", 40) + legit("minor_legitimacy_gain") + "add_stress = medium_stress_gain\n" + QUIET, 60),
           opt("Acheter des fruits.", "Buy some fruit.", cmod("oumma_franks_coast_modifier", 30) + "add_stress = medium_stress_loss\nadd_gold = medium_gold_value\n" + QUIET, 40),
       ], left=("root", "personality_rational"), theme="realm", bg="docks", trigger=GT + "title:c_jerusalem.holder.top_liege ?= root\n")

    ev(212, ("Les pèlerins sans épée", "Pilgrims without Swords"),
       ("Ils arrivent par petits groupes, rouges de soleil, et ils laissent leurs armes à la porte dans un ordre parfait. Certains d'entre eux se battaient contre moi au printemps. Je leur fais servir à dîner, je les interroge sur leur pays, je me moque un peu de leur cuisine. Leur évêque m'a demandé deux prêtres latins au Tombeau. J'ai accordé les deux prêtres. Il m'a regardé très longtemps, et il a dit : « Si l'on pouvait vous mélanger tous les deux, le roi et vous. »",
        "They arrive in small groups, red from the sun, and leave their weapons at the gate in perfect order. Some of them were fighting me in the spring. I have dinner served to them, I ask them about their country, I make a little fun of their cooking. Their bishop asked me for two Latin priests at the Tomb. I granted the two priests. He looked at me for a very long time, and said: \"If only the two of you could be mixed together, the king and yourself.\""),
       [
           opt("« Dites-lui que j'aurais aimé le perdre contre lui. »", "\"Tell him that if I had to lose it, I would rather it were to him.\"", GOLD + cmod("oumma_franks_coast_modifier", 40) + "add_prestige = massive_prestige_gain\nadd_stress = major_stress_loss\n" + QUIET, 60),
           opt("« Il manque de patience. Et moi d'argent. »", "\"He lacks patience. And I lack money.\"", GOLD + cmod("oumma_franks_coast_modifier", 40) + "add_piety = major_piety_gain\nadd_gold = medium_gold_value\n" + QUIET, 45),
       ], left=("root", "personality_content"), theme="diplomacy", bg="ep3_city_gate", trigger=GT)

    ev(214, ("L'empereur qui parlait arabe", "The Emperor Who Spoke Arabic"),
       ("Il est petit, roux, il a la vue basse, et il m'a envoyé des problèmes de géométrie avant de m'envoyer une ambassade. Il ne veut pas se battre. Il veut pouvoir dire là-bas qu'il est entré à Jérusalem, et il me demande comme un service d'en parler ensemble. Le premier soir, par égard pour lui, le cadi a fait taire l'appel à la prière. Au matin l'empereur est allé trouver le cadi. « Tu as eu tort, lui a-t-il dit. Si j'ai voulu dormir à Jérusalem, c'était pour l'entendre la nuit. »",
        "He is small, red-haired, short-sighted, and he sent me problems in geometry before he sent me an embassy. He does not want to fight. He wants to be able to say, back there, that he entered Jerusalem, and he asks me as a favor to talk it over. On the first evening, out of regard for him, the cadi silenced the call to prayer. In the morning the emperor went to find the cadi. \"You were wrong,\" he told him. \"If I wished to sleep in Jerusalem, it was to hear it in the night.\""),
       [
           opt("Lui laisser la nuit, et garder la ville.", "Let him have the night, and keep the city.", GOLD + "add_stress = major_stress_loss\nadd_prestige = massive_prestige_gain\nadd_learning_lifestyle_xp = 1500\n" + QUIET, 60),
           opt("Lui renvoyer trois problèmes d'algèbre.", "Send him back three problems in algebra.", GOLD + "add_prestige = major_prestige_gain\nadd_learning_lifestyle_xp = 2500\n" + QUIET, 40),
           opt("Le raccompagner à son bateau.", "See him back to his ship.", GOLD + "add_piety = massive_piety_gain\n" + legit("medium_legitimacy_gain") + stress(zealous="-medium", gregarious="minor") + QUIET, 35),
       ], left=("root", "admiration"), theme="friendly", bg="corridor_night", trigger=WON)

    # La croisade du jeu, vue par ceux qu'elle vise ------------------------------------------
    CRU = "oumma_franks_under_crusade_trigger = yes\n"
    ev(300, ("Ils ont cousu des croix", "They Have Sewn Crosses"),
       ("Le rapport vient d'un marchand qui vend du poivre chez eux. Un vieil homme en blanc a parlé dans un champ, dit-il, et la foule a crié la même phrase, et le soir il n'y avait plus une aune d'étoffe rouge dans la ville. Ils viennent. Des chevaliers, mais aussi des charretiers, des femmes, des enfants qui demandent à chaque clocher si c'est encore loin. C'est ici, le loin. Le marchand me montre ce qu'il a pu sauver de sa cargaison. Il s'excuse pour le poivre.",
        "The report comes from a merchant who sells pepper in their country. An old man in white spoke in a field, he says, and the crowd cried out the same words, and by evening there was not a yard of red cloth left in the town. They are coming. Knights, but also carters, women, children who ask at every steeple if it is much further. This is it, the further. The merchant shows me what he was able to save of his cargo. He apologizes about the pepper."),
       [
           opt("Lire l'appel dans toutes les mosquées.", "Have the call read in every mosque.", "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n" + S.tip("crusade_volunteers", "Des volontaires vous rejoignent.", "Volunteers join you.", "oumma_franks_defense_army_effect = { LEVIES = 2500 COMPANIES = 4 }\n"), 55),
           opt("Écrire aux voisins, sans parler du passé.", "Write to the neighbors, without mentioning the past.", S.duel(300, "b", "diplomacy", "decent_skill_rating", ("Deux d'entre eux arrivent avant leur réponse", "Two of them arrive before their answer does", S.tip("crusade_neighbors", "Des contingents voisins vous rejoignent.", "Contingents from your neighbors join you.", "oumma_franks_defense_army_effect = { LEVIES = 3500 COMPANIES = 6 }\n")),
                      ("Ils répondent en parlant du passé", "They answer by mentioning the past", "add_stress = medium_stress_gain\n")), 45),
           opt("Racheter tout le grain de la côte.", "Buy up all the grain on the coast.", pay("medium") + legit("medium_legitimacy_gain") + cmod("oumma_franks_springs_modifier", 3), 40, poor("medium"), can_pay("medium")),
       ], left=("root", "worry"), theme="war", bg="council_chamber", trigger=CRU)

    ev(301, ("Le voisin brûle", "The Neighbor Is on Fire"),
       ("La lettre de [defender.GetFirstName] n'est pas adroite. Il y a trop de versets, et l'on sent qu'elle a été recommencée. Les Francs sont chez lui. S'il tombe, écrit-il, je serai le suivant ; et s'il ne tombe pas, il n'oubliera pas. Mon conseil est partagé. La moitié rappelle qu'il nous doit de l'argent. L'autre moitié rappelle que nous lui en devons aussi.",
        "The letter from [defender.GetFirstName] is not a skillful one. There are too many verses in it, and one can tell it was begun again several times. The Franks are upon that realm. If it falls, the letter says, mine will be next; and if it does not fall, it will not be forgotten. My council is divided. Half of it recalls that we are owed money there. The other half recalls that we owe some too."),
       [
           opt("Des hommes. Tout de suite.", "Men. At once.", pay("medium") + "add_piety = major_piety_gain\nadd_prestige = medium_prestige_gain\n" + S.tip("neighbor_men", "Vos contingents rejoignent [defender.GetShortUIName].", "Your contingents join [defender.GetShortUIName].", "scope:defender ?= {\n\toumma_franks_defense_army_effect = { LEVIES = 2000 COMPANIES = 4 }\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 60 }\n}\n"), 40, poor("medium") + "\nai_value_modifier = { ai_zeal = 0.4 }", can_pay("medium")),
           opt("De l'or, et effacer la dette.", "Gold, and the debt forgotten.", pay("medium") + "add_piety = medium_piety_gain\n" + S.tip("neighbor_gold", "[defender.GetShortUIName|U] reçoit de l'or.", "[defender.GetShortUIName|U] receives gold.", "scope:defender ?= {\n\tadd_gold = 150\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n}\n") + stress(greedy="minor"), 35, poor("medium"), can_pay("medium")),
           opt("Trop de versets.", "Too many verses.", "add_piety = medium_piety_loss\n" + "hidden_effect = { scope:defender ?= { add_opinion = { target = root modifier = angry_opinion opinion = -30 } } }\n" + stress(compassionate="minor", zealous="medium", callous="-minor"), 35),
       ], left=("root", "reading"), right=("scope:defender", "worry"), theme="diplomacy", bg="council_chamber",
       trigger="scope:defender ?= {\n\tis_alive = yes\n\toumma_franks_under_crusade_trigger = yes\n}")

    ev(302, ("Les étoiles et les chardons", "Stars and Thistles"),
       ("Ils assiègent, et ils meurent de faim. On a vu un comte vendre son cheval pour douze sous et pleurer, non pas à cause du comte, à cause du cheval. On les a vus manger des chardons sans sel, et d'autres choses, que les éclaireurs racontent en regardant leurs pieds. Et ils ne partent pas. Un moine a rêvé d'une lance enterrée sous une église, on a creusé, on a trouvé du fer. Depuis, ils chantent. J'ai déjà vu des armées. C'est la première fois que je vois cela.",
        "They are besieging, and they are starving. A count was seen selling his horse for twelve pennies, and weeping, not on the count's account but on the horse's. They have been seen eating thistles without salt, and other things, which the scouts tell of with their eyes on their feet. And they do not leave. A monk dreamed of a lance buried under a church, they dug, they found some iron. Since then they have been singing. I have seen armies before. It is the first time I have seen this."),
       [
           opt("Frapper pendant qu'ils chantent.", "Strike while they are singing.", S.duel(302, "a", "martial", "medium_skill_rating", ("Le chant s'arrête par le milieu", "The singing stops in the middle", "add_prestige = massive_prestige_gain\n" + cmod("oumma_franks_springs_modifier", 2)), ("Ils sortent, à pied, en chemise, derrière un morceau de fer, et vos émirs s'en vont l'un après l'autre", "They come out, on foot, in their shirts, behind a piece of iron, and your emirs leave one after the other", "add_prestige = major_prestige_loss\nadd_stress = medium_stress_gain\n")), 45, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Leur vendre du pain contre des otages.", "Sell them bread, for hostages.", "add_gold = major_gold_value\nadd_piety = minor_piety_loss\n" + stress(greedy="-medium", zealous="medium"), 25),
           opt("Tenir l'eau, les routes, et attendre l'été.", "Hold the water and the roads, and wait for summer.", cmod("oumma_franks_springs_modifier", 1) + legit("minor_legitimacy_loss") + stress(patient="-medium", impatient="medium"), 45),
       ], left=("root", "shock"), theme="war", bg="army_camp", trigger=CRU)

    ev(303, ("L'émir qui n'est pas venu", "The Emir Who Did Not Come"),
       ("Il campe à deux journées, avec une très belle armée, depuis cinq semaines. Il attend, dit-il, que les astres soient favorables. Il m'a envoyé un faucon. Mes hommes savent compter les feux d'un camp, la nuit, et ils savent aussi ce qu'il y a dans une armée qui n'avance pas : quelqu'un qui se demande ce qu'il aura si je perds.",
        "He has been camped two days away, with a very fine army, for five weeks. He is waiting, he says, for the stars to be favorable. He has sent me a falcon. My men know how to count the fires of a camp at night, and they also know what there is inside an army that does not advance: somebody wondering what he will get if I lose."),
       [
           opt("Lui promettre une ville. N'importe laquelle.", "Promise him a city. Any city.", pay("medium") + S.tip("late_emir", "L'émir se décide et vous rejoint.", "The emir makes up his mind, and joins you.", "oumma_franks_defense_army_effect = { LEVIES = 3000 COMPANIES = 6 }\n") + stress(honest="minor"), 45, poor("medium"), can_pay("medium")),
           opt("Lui renvoyer le faucon. Aveuglé.", "Send him back his falcon. Blinded.", S.chances(303, "b", (50, "", "Il comprend, et il arrive au galop", "He understands, and comes at a gallop", S.tip("late_emir", "L'émir se décide et vous rejoint.", "The emir makes up his mind, and joins you.", "oumma_franks_defense_army_effect = { LEVIES = 3000 COMPANIES = 6 }\n") + "add_dread = medium_dread_gain\n"),
                                                                                             (50, "", "Il comprend, et il rentre chez lui", "He understands, and goes home", "add_prestige = minor_prestige_loss\n")) + stress(compassionate="medium", callous="-minor"), 25),
           opt("Aller chasser avec lui, demain, devant tout le monde.", "Go hunting with him, tomorrow, in front of everybody.", S.duel(303, "c", "diplomacy", "medium_skill_rating", ("Au retour, il demande où se mettre", "On the way back, he asks where he should stand", S.tip("late_emir", "L'émir se décide et vous rejoint.", "The emir makes up his mind, and joins you.", "oumma_franks_defense_army_effect = { LEVIES = 3000 COMPANIES = 6 }\n")), ("La chasse était bonne", "The hunting was good", "add_stress = medium_stress_loss\n")), 40),
       ], left=("root", "personality_cynical"), theme="war", bg="army_camp", trigger=CRU)
    S.heir_hook()


def main():
    scripts()
    events()
    S.write_events("events/oumma_franks_events.txt")
    write_loc(S.L, NS)
    print("Francs écrits :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
