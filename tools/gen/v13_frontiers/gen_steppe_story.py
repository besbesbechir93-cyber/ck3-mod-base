"""Récit « Les cavaliers de la steppe » (0.16.0) : l'invasion annoncée, la guerre, puis ce qu'il en reste.

Remplace le pile ou face de la 0.4 (oumma_mech.0501). Un raid ouvre le récit ; deux jauges se répondent, la faim de la
steppe et la garde des marches ; elles décident si la horde vient et avec quelle armée. La guerre est vraie.

Sources des scènes : Bayhaqi (la supplique des Turkmènes de 1035, les cadeaux de Suri, Nishapur ouverte en 1038,
Dandanqan et ses puits en 1040), Gardizi (l'avis de couper les pouces), Rawandi (l'arc et les flèches d'Isra'il, récit
tardif, raconté comme tel), Ibn Fadlan (les Oghouz en 922), Nizam al-Mulk. Les noms propres restent ceux de la partie.

    python3 tools/gen/v13_frontiers/gen_steppe_story.py
"""
from frontier_common import (END, GT, Frontier, alive, army, beat, block, can_pay, cmod, cycle, decision, has, hasnt, horde_start, ind,
                             later, legit, lg, like, modifiers, opt, pay, pool, poor, pulse, ref, setv, stress, war_cb, war_end,
                             war_texts, write_loc)

NS = "oumma_steppe"
KEY = "oumma_story_steppe"
S = Frontier(NS, "gen_steppe_story.py", {
    "hunger": ("Faim de la steppe", "Hunger of the Steppe", -1, ""),
    "wall": ("Garde des marches", "Watch on the Marches", 1, ""),
}, KEY)
H = lambda n: S.g("hunger", n)  # noqa: E731
W = lambda n: S.g("wall", n)    # noqa: E731
WAR = GT + has("war")
KHAN = ref("khan")
CBS = ("oumma_steppe_kingdom_war", "oumma_steppe_duchy_war")
ANY_CB = "OR = {\n\tusing_cb = oumma_steppe_kingdom_war\n\tusing_cb = oumma_steppe_duchy_war\n}\n"
GATE = "scope:story.var:gate ?= { save_scope_as = gate }\n"


def scripts():
    fig = cycle(S, KEY, "story_icon_despoiler", "ep2_travel_steppe", [("hunger", 45), ("wall", 25)], ("khan", "brother", "guest"), "",
                "var:seat = { trigger_event = { id = oumma_steppe.9980 delayed = yes } }\n", "oumma_steppe_upkeep_effect = yes\n", [
                    # La guerre : un évènement tous les deux ou trois mois.
                    pulse("60 100", [("always = yes", "story_owner = { trigger_event = { on_action = oumma_steppe_war_events } }\n")], "has_variable = war\n"),
                    pulse("150 270", [
                        ("OR = {\n\tvar:hunger >= 90\n\tAND = {\n\t\tvar:hunger >= 55\n\t\tvar:beats >= 5\n\t\tstory_owner = { is_at_war = no }\n\t}\n}",
                         "story_owner = { trigger_event = oumma_steppe.0100 }\n"),
                        ("OR = {\n\tvar:beats >= 10\n\tAND = {\n\t\tvar:beats >= 4\n\t\tvar:hunger <= 15\n\t}\n}", "story_owner = { trigger_event = oumma_steppe.0200 }\n"),
                        ("always = yes", beat("oumma_steppe_omen_events")),
                    ], "NOT = { has_variable = war }\n"),
                ])
    S.put("common/scripted_effects/oumma_steppe_effects.txt", fig + S.people_effects() + S.transfer("oumma_steppe_host_trigger", "oumma_steppe.0090") + """
# scope = souverain frappé par un raid ; scope:oumma_invasion_county = comté pillé. Le raid peut ouvrir le récit.
oumma_steppe_raided_effect = {
	if = {
		limit = {
			oumma_steppe_host_trigger = yes
			NOT = { has_global_variable = oumma_steppe_quiet }
		}
		set_global_variable = { name = oumma_steppe_quiet value = yes years = 12 }
		create_story = {
			type = oumma_story_steppe
			save_scope_as = story
		}
		scope:story = {
			set_variable = { name = seat value = scope:story.story_owner.primary_title }
			set_variable = { name = gate value = scope:oumma_invasion_county }
			# La guerre vise le royaume de droit pillé, ou un seul duché s'il s'agit du cœur du pays.
			if = {
				limit = {
					exists = scope:oumma_invasion_county.kingdom
					story_owner = { NOT = { capital_county.kingdom ?= scope:oumma_invasion_county.kingdom } }
				}
				set_variable = { name = prize value = scope:oumma_invasion_county.kingdom }
			}
			else = { set_variable = { name = prize value = scope:oumma_invasion_county.duchy } }
			oumma_steppe_create_khan_effect = yes
		}
		trigger_event = { id = oumma_steppe.0001 days = 6 }
""" + ind(lg("steppe_story", "|who=[THIS.Char.GetLogName]"), 2) + """	}
	else = { trigger_event = oumma_steppe.0002 }
}

# scope = récit. Le chef des Turcs d'au-delà du fleuve. Avant 950, il suit encore les usages de la steppe.
oumma_steppe_create_khan_effect = {
	story_owner = { save_scope_as = host }
	if = {
		limit = { current_date < 950.1.1 }
		create_character = {
			location = var:gate.title_province
			gender_female_chance = 0
			age = { 30 42 }
			faith = faith:tengri_pagan
			rite = rite:tengrism_generic_rite
			culture = culture:turkish
			dynasty = generate
			trait = education_martial_4
			trait = brave
			trait = ambitious
			random_traits = yes
			save_scope_as = khan
		}
	}
	else = {
		create_character = {
			location = var:gate.title_province
			gender_female_chance = 0
			age = { 30 42 }
			faith = scope:host.faith
			rite = scope:host.rite
			culture = culture:turkish
			dynasty = generate
			trait = education_martial_4
			trait = brave
			trait = ambitious
			random_traits = yes
			save_scope_as = khan
		}
		set_variable = { name = khan_muslim value = yes }
	}
	scope:khan = {
		add_martial_skill = 5
		add_gold = 200
		game_rule_create_spouse_and_children = { CHARACTER = this LOCATION = this }
	}
	set_variable = { name = khan value = scope:khan }
	oumma_steppe_figures_effect = yes
}

# scope = récit, chaque mois.
oumma_steppe_upkeep_effect = {
	save_scope_as = story
	oumma_steppe_figures_effect = yes
	# La guerre vient de finir : le souverain a encore un évènement à vivre.
	if = {
		limit = { has_variable = closing }
		clamp_variable = { name = hunger min = 0 max = 100 }
	}
	else_if = {
		limit = { NOT = { var:seat.holder ?= story_owner } }
		oumma_steppe_transfer_effect = yes
	}
	else_if = {
		limit = { has_variable = war }
		# La guerre a pu s'éteindre sans vainqueur.
		if = {
			limit = {
				NOT = { has_variable = war_begins }
				story_owner = {
					NOT = {
						any_character_war = {
							""" + ANY_CB.replace("\n", "\n\t\t\t\t\t\t\t").rstrip("\t") + """						}
					}
				}
			}
			remove_variable = war
			story_owner = { trigger_event = oumma_steppe.0230 }
		}
	}
	else = {
		change_variable = { name = hunger add = 0.5 }
		clamp_variable = { name = hunger min = 0 max = 100 }
		if = {
			limit = { NOT = { var:khan ?= { is_alive = yes is_ruler = no } } }
			oumma_steppe_create_khan_effect = yes
		}
	}
}

# scope = souverain. La horde passe le fleuve.
oumma_steppe_war_effect = {
	custom_tooltip = oumma_steppe_war_tt
	hidden_effect = {
		save_scope_as = defender
		scope:story = {
			if = {
				limit = { NOT = { var:khan ?= { is_alive = yes is_ruler = no } } }
				oumma_steppe_create_khan_effect = yes
			}
			set_variable = { name = war value = yes }
			set_variable = { name = war_begins value = yes days = 40 }
			var:khan = { save_scope_as = khan }
			var:gate = { save_scope_as = gate }
			var:prize = { save_scope_as = prize }
		}
		scope:khan = { set_variable = { name = oumma_gate value = scope:gate } }
		if = {
			limit = { scope:prize = { tier = tier_kingdom } }
""" + ind(horde_start(NS, "scope:khan", CBS[0], "scope:defender", "scope:prize", "scope:gate", ""), 3) + """		}
		else = {
""" + ind(horde_start(NS, "scope:khan", CBS[1], "scope:defender", "scope:prize", "scope:gate", ""), 3) + """		}
		scope:khan = {
""" + ind(army("oumma_steppe_horde_army", "oumma_steppe_horde_levies", [("horse_archers", "oumma_steppe_horde_companies"), ("light_horsemen", "oumma_steppe_horde_companies"), ("onager", 2)],
               "scope:gate.title_province", commander="khan"), 3) + """		}
""" + ind(lg("steppe_war", "|who=[THIS.Char.GetLogName]"), 2) + """	}
}

# scope = souverain. Une armée qui rejoint la défense : volontaires des ribats ou clan installé.
oumma_steppe_allies_army_effect = {
	spawn_army = {
		name = $NAME$
		levies = oumma_steppe_allies_levies
		men_at_arms = { type = $TYPE$ stacks = $COMPANIES$ }
		location = capital_province
		uses_supply = no
		inheritable = yes
	}
}

# Portée nulle. Une paix conclue pendant la guerre : le khan garde le pays pillé, et rien de plus.
oumma_steppe_pasture_peace_effect = {
	custom_tooltip = oumma_steppe_pasture_peace_tt
	hidden_effect = {
		scope:story = {
			set_variable = { name = pasture value = yes }
			remove_variable = war
		}
""" + "".join(ind(war_end(cb, "defender", "white_peace"), 2) for cb in CBS) + """		trigger_event = { id = oumma_steppe.0230 days = 8 }
	}
}

# scope = khan victorieux. Le vainqueur prend la foi des villes qu'il a prises, comme les Turcs de Bukhara et de Merv.
oumma_steppe_settle_effect = {
	if = {
		limit = { NOT = { government_has_flag = government_is_clan } }
		change_government = clan_government
	}
	if = {
		limit = { oumma_is_muslim_trigger = no }
		set_character_faith_with_conversion = scope:defender.faith
		set_character_rite = scope:defender.rite
	}
	add_character_modifier = { modifier = oumma_steppe_conqueror_modifier years = 20 }
	add_gold = 250
	every_neighboring_top_liege_realm_owner = {
		limit = {
			this != scope:attacker
			NOT = { is_at_war_with = scope:attacker }
		}
		add_truce_both_ways = {
			character = scope:attacker
			days = 1825
			name = oumma_steppe_truce
		}
	}
	trigger_event = { id = oumma_steppe.0300 days = { 200 320 } }
	trigger_event = { id = oumma_steppe.0301 days = { 700 900 } }
	trigger_event = { id = oumma_steppe.0302 days = { 1300 1700 } }
}
""")
    S.put("common/scripted_triggers/oumma_steppe_triggers.txt", """
# scope = personnage. Un royaume musulman indépendant : plus petit, il subit des raids, pas une invasion.
oumma_steppe_host_trigger = {
	is_alive = yes
	is_landed = yes
	is_independent_ruler = yes
	highest_held_title_tier >= tier_kingdom
	oumma_is_muslim_trigger = yes
	NOT = { any_owned_story = { story_type = oumma_story_steppe } }
}

# scope = personnage. Le récit court et la horde n'a pas encore passé le fleuve.
oumma_steppe_waiting_trigger = {
	any_owned_story = {
		story_type = oumma_story_steppe
		NOT = { has_variable = war }
	}
}
""")
    S.put("common/script_values/oumma_steppe_values.txt", """
# La faim pousse les tentes, la garde des marches en arrête une partie. 0,75 à 1,9 fois la force du souverain attaqué :
# max_military_strength compte environ la moitié des hommes réellement levés (voir oumma_rival_mahdi_levies).
oumma_steppe_horde_factor = {
	value = 0.9
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:hunger
			divide = 100
		}
		subtract = {
			value = scope:story.var:wall
			divide = 140
		}
		if = {
			limit = { scope:story = { has_variable = split } }
			subtract = 0.25
		}
	}
	min = 0.75
}

oumma_steppe_horde_levies = {
	value = 6000
	if = {
		limit = { exists = scope:defender }
		value = scope:defender.oumma_rival_opposition_value
	}
	multiply = oumma_steppe_horde_factor
	min = 5000
	max = 22000
	round = yes
}

oumma_steppe_horde_companies = {
	value = 6000
	if = {
		limit = { exists = scope:defender }
		value = scope:defender.oumma_rival_opposition_value
	}
	divide = 550
	multiply = oumma_steppe_horde_factor
	min = 6
	max = 20
	round = yes
}

# Volontaires des ribats et clans fidèles : la garde des marches les a préparés, ou non.
oumma_steppe_allies_levies = {
	value = 800
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:wall
			multiply = 30
		}
	}
	round = yes
}
""")
    win = """scope:defender = {
	save_scope_as = loser
	random_owned_story = {
		limit = { story_type = oumma_story_steppe }
		save_scope_as = story
		remove_variable = war
		set_variable = { name = closing value = yes days = 60 }
	}
	scope:attacker = { save_scope_as = khan }
	trigger_event = { id = oumma_steppe.0220 days = 2 }
}
title:d_sunni.holder ?= {
	if = {
		limit = {
			is_landed = yes
			this != scope:defender
			this != scope:attacker
		}
		trigger_event = { id = oumma_steppe.0310 days = { 60 120 } }
	}
}
""" + lg("steppe_war_end", "|won_by=horde")
    lose = """scope:defender = {
	random_owned_story = {
		limit = { story_type = oumma_story_steppe }
		save_scope_as = story
		remove_variable = war
		set_variable = { name = closing value = yes days = 60 }
	}
	scope:attacker = { save_scope_as = khan }
	hard_imprison_character_effect = {
		TARGET = scope:attacker
		IMPRISONER = scope:defender
	}
	trigger_event = { id = oumma_steppe.0210 days = 2 }
}
""" + lg("steppe_war_end", "|won_by=host")
    head = "\n# Modèles : fp3_seljuk_invasion_cb (la horde s'installe) et fp3_zanj_rebellion_war (attaquant sans terre).\n"
    body = head
    for cb, tier in zip(CBS, ("kingdom", "duchy")):
        body += war_cb(cb, tier, "OUMMA_STEPPE_WAR_NAME", "invasion", True, "scope:attacker.var:oumma_gate", win, lose, "oumma_steppe_war_victory_tt",
                       "scope:defender = { is_landed = no }", settle="oumma_steppe_settle_effect = yes\n")
        war_texts(S, cb, "OUMMA_STEPPE_WAR_NAME", ("Invasion de la steppe", "Invasion from the Steppe"),
                  ("La horde s'installe et son chef devient souverain des terres conquises.", "The horde settles, and its chief becomes the ruler of the conquered lands."),
                  ("Les tentes restent où elles sont. Personne n'a gagné.", "The tents stay where they are. Nobody has won."),
                  ("La horde est brisée et son chef capturé.", "The horde is broken and its chief captured."),
                  ("L'invasion s'est éteinte.", "The invasion has died out."))
    S.put("common/casus_belli_types/oumma_steppe_casus_belli.txt", body)

    st = "random_owned_story = {\n\tlimit = { story_type = oumma_story_steppe }\n\tsave_scope_as = story\n}\n"
    dec = decision(S, "oumma_steppe_ribats_decision", ("Armer les ribats", "Arm the Ribats"),
                   ("Une ligne de petits forts où l'on prie la nuit et où l'on monte à cheval le jour. Mon grand-père en payait l'huile. Mon père, la moitié de l'huile. Il fait noir là-bas.",
                    "A line of small forts where men pray by night and ride by day. My grandfather paid for their oil. My father paid for half of it. It is dark out there."),
                   ("Renforcer la garde des marches et préparer des volontaires pour la guerre", "Strengthen the watch on the marches, and prepare volunteers for the war"), ("Envoyer l'huile", "Send the Oil"),
                   "oumma_steppe_waiting_trigger = yes\n", st + "trigger_event = oumma_steppe.0020\n", valid="short_term_gold >= medium_gold_value", years=2, ai=60, picture="decision_castle_view", sort=95)
    dec += decision(S, "oumma_steppe_gifts_decision", ("Envoyer des présents au-delà du fleuve", "Send Gifts Beyond the River"),
                    ("Du grain, de la soie, des robes d'honneur. Les poètes parleront de tribut. Les poètes n'ont pas de champs au bord du fleuve.",
                     "Grain, silk, robes of honor. The poets will call it tribute. The poets own no fields by the river."),
                    ("Apaiser la faim de la steppe, au prix de votre prestige", "Ease the hunger of the steppe, at the cost of your prestige"), ("Charger les chameaux", "Load the Camels"),
                    "oumma_steppe_waiting_trigger = yes\n", st + "trigger_event = oumma_steppe.0021\n", valid="short_term_gold >= medium_gold_value", years=2, ai=35, ai_mods="modifier = { factor = 0.3 ai_boldness >= 50 }\n", picture="decision_spend_money", sort=94)
    dec += decision(S, "oumma_steppe_strike_decision", ("Passer le fleuve le premier", "Cross the River First"),
                    ("En hiver, leurs chevaux sont maigres et les nôtres mangent de l'orge. C'est la seule saison où nous allons plus vite qu'eux.",
                     "In winter their horses are thin, and ours eat barley. It is the only season when we are faster than they are."),
                    ("Frapper les campements avant qu'ils ne se rassemblent", "Strike the camps before they gather"), ("Seller en silence", "Saddle in Silence"),
                    "oumma_steppe_waiting_trigger = yes\n", st + "trigger_event = oumma_steppe.0022\n", valid="is_at_war = no\nshort_term_gold >= medium_gold_value", years=4, ai=12, ai_mods="modifier = { factor = 3 ai_boldness >= 50 }\n", picture="decision_siege_warfare", sort=93)
    S.put("common/decisions/oumma_steppe_decisions.txt", "\n" + dec)

    modifiers(S, (
        ("oumma_steppe_ribat_modifier", "martial_positive", "defender_advantage = 4\ngarrison_size = 0.15", "La ligne des ribats", "The Line of Ribats", "Quarante lampes le long du fleuve, et chacune voit la suivante.", "Forty lamps along the river, and each can see the next."),
        ("oumma_steppe_guards_modifier", "martial_positive", "levy_reinforcement_rate = 0.2\nlight_cavalry_damage_mult = 0.1\nvassal_opinion = -5", "Les tentes de ce côté-ci", "The Tents on This Side", "Ils gardent la frontière contre leurs cousins. Ils connaissent très bien leurs cousins.", "They guard the border against their cousins. They know their cousins very well."),
        ("oumma_steppe_shame_modifier", "prestige_negative", "monthly_prestige_gain_mult = -0.1\nvassal_opinion = -5", "L'or passe le fleuve", "Gold Crosses the River", "On l'appelle présent quand les chameaux partent, et tribut quand ils arrivent.", "It is called a gift when the camels leave, and a tribute when they arrive."),
        ("oumma_steppe_light_modifier", "martial_positive", "movement_speed = 0.15\nattacker_advantage = 4\ndomain_tax_mult = -0.05", "Une armée sans bagages", "An Army without Baggage", "Une outre, un arc, trois chevaux par homme. Les tapis sont restés au palais.", "One waterskin, one bow, three horses a man. The carpets stayed at the palace."),
        ("oumma_steppe_thirst_modifier", "martial_negative", "movement_speed = -0.1\nattacker_advantage = -5\ndefender_advantage = -3", "Des puits bouchés", "Choked Wells", "Un âne mort au fond, et du sable par-dessus.", "A dead donkey at the bottom, and sand on top."),
        ("oumma_steppe_taxed_modifier", "stewardship_negative", "popular_opinion_add = -15\ndomain_tax_mult = 0.1", "La province pressée", "The Squeezed Province", "Cinq cents charges de cadeaux, et pas une question.", "Five hundred loads of gifts, and not one question."),
        ("oumma_steppe_kept_promise_modifier", "diplomacy_positive", "diplomacy = 1\nmonthly_prestige = 0.5\nindependent_ruler_opinion = 5", "Le sel partagé", "Shared Salt", "On a mangé sous leur tente et dormi sans garde.", "You ate under their tent, and slept without a guard."),
        ("oumma_steppe_feigned_modifier", "martial_positive", "martial = 2\nenemy_hard_casualty_modifier = 0.1", "La fuite feinte", "The Feigned Flight", "Ils se sauvent en désordre. Le désordre est répété depuis l'enfance.", "They run away in disorder. The disorder has been rehearsed since childhood."),
        ("oumma_steppe_conqueror_modifier", "martial_positive", "vassal_opinion = 10\nmen_at_arms_maintenance = -0.25\nlevy_size = 0.15", "Des tentes devant les palais", "Tents before the Palaces", "Il règne sur la ville et dort dehors.", "He rules the city and sleeps outside."),
        ("oumma_steppe_vizier_modifier", "stewardship_positive", "domain_tax_mult = 0.15\nmonthly_legitimacy_add = 0.3", "Le vizir à l'encrier", "The Vizier with the Inkwell", "Le sabre a pris le pays. L'encrier le garde.", "The sword took the land. The inkwell keeps it."),
        ("oumma_steppe_clans_modifier", "martial_positive", "men_at_arms_maintenance = -0.1\nknight_effectiveness_mult = 0.2\ndomain_tax_mult = -0.1", "Un partage entre cousins", "Shares among Cousins", "Une ville à chacun, et la meilleure à celui qui crie le plus fort.", "A city for each, and the best for whoever shouts loudest."),
        ("oumma_steppe_sons_modifier", "martial_positive", "knight_effectiveness_mult = 0.15\nmen_at_arms_cap = 1", "Les fils des vaincus", "Sons of the Defeated", "Ils ont grandi ici. Ils tirent toujours en se retournant.", "They grew up here. They still shoot over their shoulders."),
    ))
    for k, fr, en in (
        (KEY, "Les cavaliers de la steppe", "The Riders of the Steppe"),
        (KEY + "_desc", "Au-delà du fleuve, l'herbe commande. Quand elle manque, des peuples entiers se lèvent avec leurs tentes, et ce qu'ils cherchent est ici.",
         "Beyond the river, the grass gives the orders. When it fails, whole peoples rise with their tents, and what they are looking for is here."),
        (NS + "_story_info", "La faim de la steppe monte chaque mois. À 90, ou à partir de 55 après quelques saisons, la horde passe le fleuve et une vraie guerre commence. Son armée est d'autant plus grande que la faim est haute et la garde des marches basse. Des présents, des terres ou un coup de main d'hiver peuvent encore tout changer.",
         "The hunger of the steppe grows every month. At 90, or from 55 after a few seasons, the horde crosses the river and a real war begins. Its army is larger the greater the hunger, and smaller the stronger the watch on the marches. Gifts, land, or a winter raid can still change everything."),
        (NS + "_figures_label", "De part et d'autre du fleuve", "On Both Sides of the River"),
        (NS + "_hunger_label", "Faim de la steppe", "Hunger of the Steppe"),
        (NS + "_hunger_label_tt", "Hivers, troupeaux morts, cousins trop nombreux. Tout ce qui pousse les tentes vers le sud.", "Winters, dead herds, too many cousins. Everything that pushes the tents south."),
        (NS + "_wall_label", "Garde des marches", "Watch on the Marches"),
        (NS + "_wall_label_tt", "Ribats, éclaireurs, puits gardés, et la bonne humeur de ceux qui vivent là-bas.", "Ribats, scouts, guarded wells, and the good temper of those who live out there."),
        (NS + "_war_tt", "#N La horde passe le fleuve !#! [khan.GetFirstName|U] déclare la guerre pour prendre le pays. Son armée dépend de la faim de la steppe et de la garde des marches.", "#N The horde crosses the river!#! [khan.GetFirstName|U] goes to war to take the land. The army depends on the hunger of the steppe and on the watch on the marches."),
        (NS + "_war_victory_tt", "[attacker.GetShortUIName|U] prend les terres visées par la guerre et s'y installe", "[attacker.GetShortUIName|U] takes the lands this war is fought for, and settles there"),
        (NS + "_pasture_peace_tt", "La guerre prend fin sans vainqueur. La horde garde des pâturages chez vous.", "The war ends with no winner. The horde keeps pastures in your land."),
        (NS + "_horde_title", "Horde d'au-delà du fleuve", "Horde from Beyond the River"),
        (NS + "_horde_title_adj", "de la horde", "Horde"),
        (NS + "_horde_army", "Cavaliers de la steppe", "Riders of the Steppe"),
        (NS + "_ghazi_army", "Volontaires des ribats", "Volunteers of the Ribats"),
        (NS + "_clan_army", "Turcs de ce côté-ci", "Turks of This Side"),
        (NS + "_truce", "Le temps de planter les tentes", "Time to Pitch the Tents"),
        (NS + "_become_tt", "Vous jouez désormais [khan.GetFirstName] et sa maison. Votre personnage actuel passe à l'ordinateur.", "You now play as [khan.GetFirstName] and his house. Your current character is handed to the computer."),
    ):
        S.text(k, fr, en)
    S.put("common/on_action/oumma_steppe_on_actions.txt", "\n" + "\n".join((
        pool("oumma_steppe_omen_events", (60, "0"), *((100, f"oumma_steppe.{n:04d}") for n in range(10, 20))),
        pool("oumma_steppe_war_events", (60, "0"), *((100, f"oumma_steppe.{n:04d}") for n in range(110, 120))))))


def events():
    ev = S.ev
    ev(1, ("Des chevaux dans le canal", "Horses in the Canal"),
       ("Ils ont fait boire leurs bêtes dans le canal du moulin, puis ils ont pris le moulin, puis le meunier. Trois jours plus tard ils étaient repartis. Le paysan qui me raconte cela tient encore son bonnet à la main. Il a vu des pillards toute sa vie, dit-il, et ceux-là étaient différents. Ils avaient des enfants avec eux. L'un d'eux, un certain [khan.GetFirstName], a pris de la terre dans sa paume, l'a sentie, et l'a remise soigneusement à sa place.",
        "They watered their beasts in the mill canal, then they took the mill, then the miller. Three days later they were gone. The peasant who tells me this is still holding his cap. He has seen raiders all his life, he says, and these were different. They had children with them. One of them, a certain [khan.GetFirstName], took some earth in his palm, smelled it, and put it carefully back in its place."),
       [
           opt("Doubler les patrouilles du fleuve.", "Double the patrols along the river.", pay("minor") + W(15), 50, poor("minor"), can_pay("minor")),
           opt("Qui est cet homme ? Que mange-t-il ? Qui le hait ?", "Who is this man? What does he eat? Who hates him?", W(5) + "add_intrigue_lifestyle_xp = 500\n", 45),
           opt("Le meunier avait-il payé l'impôt ?", "Had the miller paid his taxes?", "add_gold = minor_gold_value\n" + W(-10) + stress(callous="-minor", compassionate="medium"), 15),
       ], left=("root", "worry"), right=("scope:khan", "survey"), theme="realm", bg="throne_room", trigger=GT, immediate=KHAN)

    ev(2, ("La poussière du nord", "Dust from the North"),
       ("Des cavaliers venus de la steppe ont brûlé quelques villages et sont repartis avec les troupeaux. Les survivants attendent dans ma cour. Ils ne demandent pas justice, ils n'y croient pas. Ils demandent des bœufs, parce que la saison des labours commence dans dix jours.",
        "Riders from the steppe have burned a few villages and gone off with the herds. The survivors are waiting in my courtyard. They are not asking for justice, they do not believe in it. They are asking for oxen, because ploughing begins in ten days."),
       [
           opt("Donnez-leur des bœufs.", "Give them oxen.", pay("minor") + legit("minor_legitimacy_gain") + stress(compassionate="-minor", greedy="minor"), 55, poor("minor"), can_pay("minor")),
           opt("À cheval, pendant que les traces sont fraîches.", "To horse, while the tracks are fresh.",
               S.duel(2, "b", "martial", "decent_skill_rating", ("Vous ramenez les troupeaux, et quelques pillards à pied derrière", "You bring back the herds, with a few raiders walking behind", "add_prestige = medium_prestige_gain\nadd_character_modifier = { modifier = oumma_steppe_victory_modifier years = 5 }\n"),
                      ("Les traces mènent à d'autres traces", "The tracks lead to other tracks", "add_prestige = minor_prestige_loss\nadd_stress = minor_stress_gain\n")), 45),
           opt("Qu'ils prient. Il y aura d'autres saisons.", "Let them pray. There will be other seasons.", "add_piety = minor_piety_gain\n" + legit("minor_legitimacy_loss"), 15),
       ], left=("root", "worry"), theme="realm", bg="courtyard")

    ev(90, ("On m'a laissé un fleuve", "I Was Left a River"),
       ("Dans les papiers de mon prédécesseur, entre le compte des écuries et une liste de cadeaux de mariage, il y a une carte. Le fleuve y est tracé en bleu, d'une main sûre. Au-delà, plus rien, sauf un nom écrit au crayon rouge : [khan.GetFirstName]. Il est souligné trois fois. La dernière fois, la plume a traversé le papier.",
        "Among my predecessor's papers, between the stable accounts and a list of wedding gifts, there is a map. The river is drawn on it in blue, in a steady hand. Beyond it there is nothing, except for a name in red ink: [khan.GetFirstName]. It is underlined three times. The third time, the pen went through the paper."),
       [
           opt("Aller voir le fleuve moi-même.", "Go and see the river for myself.", W(10) + "add_prestige = minor_prestige_gain\n" + stress(brave="-minor", craven="minor"), 50),
           opt("Lui écrire. Un nouveau règne, une nouvelle encre.", "Write to him. A new reign, a new ink.", H(-10) + stress(gregarious="-minor", shy="minor"), 45),
       ], left=("root", "reading"), theme="crown", bg="study", trigger=GT, immediate=KHAN)

    # Les présages ----------------------------------------------------------------------
    ev(10, ("L'hiver de fer", "The Iron Winter"),
       ("Un marchand de fourrures arrive du nord, sans fourrures. Là-bas, dit-il, il a plu sur la neige, puis il a gelé. L'herbe est sous la glace et les bêtes ne savent pas creuser la glace. Il a marché deux jours entre des moutons debout, morts, « comme une armée qui attend un ordre ». Les gens ont un mot pour cela. Le mot veut aussi dire : partons.",
        "A fur trader arrives from the north, without furs. Up there, he says, it rained on the snow, and then it froze. The grass is under ice, and the animals do not know how to dig through ice. He walked for two days among sheep standing dead, \"like an army waiting for an order\". The people there have a word for it. The word also means: let us go."),
       [
           opt("Ouvrir les marchés du fleuve. Qu'ils achètent du grain.", "Open the river markets. Let them buy grain.", "remove_short_term_gold = minor_gold_value\n" + H(-15) + stress(compassionate="-minor"), 45, poor("minor")),
           opt("Fermer les gués, et prier pour un printemps précoce.", "Close the fords, and pray for an early spring.", H(15) + W(10), 40),
           opt("Acheter leurs chevaux tant qu'ils ont faim.", "Buy their horses while they are hungry.", pay("minor") + H(5) + "add_character_modifier = { modifier = oumma_steppe_light_modifier years = 5 }\n" + stress(greedy="-minor", generous="minor"), 30, poor("minor"), can_pay("minor")),
       ], left=("root", "thinking"), theme="disaster", bg="bp3_steppe_winter", trigger=GT, immediate=KHAN + "hidden_effect = { scope:story = { change_variable = { name = hunger add = 10 } } }\n", once=True)

    ev(11, ("La supplique", "The Petition"),
       ("La lettre est adressée à mon vizir, par politesse. « Nous étions sept cents tentes, nous sommes dix mille. Nous n'avons plus de lieu sur la terre. Que le maître nous donne les pâturages au bord du désert, et nous serons ses esclaves ; nous lui garderons le chemin contre tous les autres. » Mon vizir la lit deux fois et la pose. « Ils sont déjà sur les pâturages, dit-il. Ils écrivent bien, d'ailleurs. »",
        "The letter is addressed to my vizier, out of courtesy. \"We were seven hundred tents, we are ten thousand. We have no place left on earth. Let the master give us the pastures at the edge of the desert, and we shall be his slaves; we shall guard the road for him against all others.\" My vizier reads it twice and lays it down. \"They are already on the pastures,\" he says. \"They write well, incidentally.\""),
       [
           opt("Accordé. Ils garderont la frontière.", "Granted. They shall guard the border.", H(-25) + W(5) + cmod("oumma_steppe_guards_modifier", 15) + setv("settled"), 45, "ai_value_modifier = { ai_compassion = 0.3 ai_boldness = -0.2 }"),
           opt("Accordé, contre dix de leurs fils à ma cour.", "Granted, against ten of their sons at my court.", H(-15) + W(10) + cmod("oumma_steppe_guards_modifier", 15) + setv("settled") + setv("hostages") + stress(trusting="minor", paranoid="-minor"), 40),
           opt("Renvoyer la lettre, avec les fautes corrigées.", "Send the letter back, with the mistakes corrected.", H(20) + "add_prestige = medium_prestige_gain\n" + W(5) + stress(arrogant="-minor", humble="minor"), 30, "ai_value_modifier = { ai_boldness = 0.4 }"),
       ], left=("root", "reading"), theme="diplomacy", bg="council_chamber", trigger=GT + hasnt("settled"), immediate=KHAN, once=True)

    ev(12, ("L'arc et la flèche", "The Bow and the Arrow"),
       ("[khan.GetFirstName|U] a envoyé son oncle dîner. L'homme est vieux, il mange proprement, il a posé son arc contre le mur. Je lui demande, par jeu, combien de cavaliers viendraient si j'avais besoin d'aide. Il me tend une flèche : « Envoie celle-ci à nos tentes, il en viendra trente mille. » Et s'il m'en fallait plus ? Il en tend une seconde. Et plus encore ? Il regarde son arc. On raconte cette histoire d'un autre roi, et ce que ce roi a fait ensuite. L'oncle doit la connaître aussi. Il est venu quand même.",
        "[khan.GetFirstName|U] has sent his uncle to dinner. The man is old, he eats neatly, he has leaned his bow against the wall. I ask him, for sport, how many riders would come if I needed help. He hands me an arrow: \"Send this to our tents, and thirty thousand will come.\" And if I needed more? He holds out a second one. And more than that? He looks at his bow. They tell this story of another king, and of what that king did next. The uncle must know it too. He came all the same."),
       [
           opt("Fermer les portes. Il restera longtemps.", "Close the doors. He will be staying a long time.", H(-10) + W(10) + "add_dread = medium_dread_gain\n" + "hidden_effect = { scope:khan ?= { add_opinion = { target = root modifier = hate_opinion opinion = -60 } } }\n" + stress(just="major", honest="medium", deceitful="-minor"), 35, "ai_value_modifier = { ai_honor = -0.4 }"),
           opt("Lui rendre ses flèches, et trois chevaux.", "Give him back his arrows, and three horses.", H(-10) + cmod("oumma_steppe_kept_promise_modifier", 15) + "add_prestige = medium_prestige_gain\n" + setv("salt") + stress(just="-minor", paranoid="medium"), 45, "ai_value_modifier = { ai_honor = 0.4 }"),
           opt("« Et sans flèche, combien viendraient ? »", "\"And without an arrow, how many would come?\"",
               S.duel(12, "c", "diplomacy", "decent_skill_rating", ("Il rit, puis il vous donne le vrai chiffre, et le nom des cousins fâchés", "He laughs, then gives you the true number, and the names of the cousins who are angry", W(15)), ("Il ne rit pas. « Tous », dit-il", "He does not laugh. \"All of them,\" he says", H(10))), 35),
       ], left=("root", "interested"), right=("scope:brother", "personality_honorable"), theme="feast_activity", bg="feast", trigger=GT + hasnt("settled"), once=True,
       immediate=KHAN + S.person("brother", "", 62, "scope:khan.faith", "scope:khan.rite", "culture:turkish", "education_diplomacy_3", "patient"))

    ev(13, ("Celui qui laboure en armes", "He Who Ploughs in Armor"),
       ("Au ribat du gué, ils sont trente et un. Un ancien voleur, deux fils de marchands, un professeur de grammaire, et un vieillard qui laboure son carré de fèves le sabre au côté parce que, dit-il, l'ange de la mort et les Turcs ont la même habitude de ne pas prévenir. Ils ne me demandent pas d'or. Ils demandent de l'orge, des cordes d'arc, et qu'on leur envoie quelqu'un qui sache soigner les dents.",
        "There are thirty-one of them at the ribat by the ford. A former thief, two merchants' sons, a teacher of grammar, and an old man who ploughs his patch of beans with a sword at his side because, he says, the angel of death and the Turks share the habit of not giving notice. They do not ask me for gold. They ask for barley, for bowstrings, and for someone who knows about teeth."),
       [
           opt("L'orge, les cordes et le dentiste.", "The barley, the bowstrings, and the tooth-puller.", pay("minor") + W(20) + "add_piety = medium_piety_gain\n", 55, poor("minor"), can_pay("minor")),
           opt("Passer une nuit de garde avec eux.", "Stand a night's watch with them.", W(10) + "add_stress = medium_stress_loss\nadd_piety = minor_piety_gain\n" + stress(lazy="medium", brave="-minor"), 40),
           opt("Le professeur de grammaire serait plus utile ici.", "The teacher of grammar would be more useful here.", W(-10) + "add_learning_lifestyle_xp = 750\n", 15),
       ], left=("root", "personality_compassionate"), theme="faith", bg="wilderness_steppe", trigger=GT, once=True)

    ev(14, ("Les pouces", "The Thumbs"),
       ("Le général a réfléchi tout l'hiver et il a trouvé. On n'a pas besoin de tuer les Turcs que l'on capture. Il suffit de leur couper le pouce droit. « Sans pouce, on ne tire plus à l'arc. On peut encore traire, tisser, embrasser ses enfants. C'est presque de la bonté. » Il m'a dessiné un pouce. Autour de la table, chacun regarde le sien.",
        "The general has been thinking all winter, and he has found it. There is no need to kill the Turks we capture. It is enough to cut off their right thumbs. \"Without a thumb, a man can no longer draw a bow. He can still milk, weave, embrace his children. It is almost a kindness.\" He has drawn me a thumb. Around the table, everyone is looking at his own."),
       [
           opt("Nous ne sommes pas ces gens-là.", "We are not such people.", legit("minor_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", sadistic="medium"), 50, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Faites.", "Do it.", W(20) + H(15) + "add_dread = major_dread_gain\nadd_tyranny = 10\n" + stress(compassionate="major", callous="-minor", sadistic="-medium"), 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
           opt("Les enrôler, avec leurs dix doigts.", "Enlist them, with all ten fingers.", pay("minor") + W(10) + "add_character_modifier = { modifier = oumma_steppe_light_modifier years = 8 }\n", 45, poor("minor"), can_pay("minor")),
       ], left=("root", "disgust"), theme="martial", bg="council_chamber", trigger=GT, once=True)

    ev(15, ("Au marché des garçons", "At the Market of Boys"),
       ("La file s'allonge devant les marchands, et c'est la mauvaise file : ce ne sont pas des acheteurs. Des pères venus d'au-delà du fleuve poussent devant eux des garçons de huit, dix ans. L'un d'eux explique à son fils qu'il mangera tous les jours, qu'il aura un cheval, que les généraux du calife ont commencé comme cela. Le petit écoute, très droit. Il demande qui s'occupera de la jument.",
        "The line in front of the dealers is long, and it is the wrong line: these are not buyers. Fathers from beyond the river push boys of eight or ten in front of them. One of them explains to his son that he will eat every day, that he will have a horse, that the caliph's generals began this way. The little one listens, standing very straight. He asks who will look after the mare."),
       [
           opt("Acheter toute la file, et l'élever dans mes casernes.", "Buy the whole line, and raise it in my barracks.", pay("medium") + H(-5) + cmod("oumma_steppe_sons_modifier", 25) + stress(compassionate="minor"), 40, poor("medium"), can_pay("medium")),
           opt("Du grain pour les pères. Que les garçons rentrent.", "Grain for the fathers. Let the boys go home.", pay("minor") + H(-20) + "add_piety = major_piety_gain\n" + stress(compassionate="-major", greedy="medium"), 45, "ai_value_modifier = { ai_compassion = 0.5 }", can_pay("minor")),
           opt("Prélever la taxe sur les ventes.", "Collect the sales tax.", "add_gold = medium_gold_value\n" + H(5) + stress(compassionate="medium", greedy="-minor"), 25),
       ], left=("root", "sadness"), theme="stewardship", bg="market_east", trigger=GT, once=True)

    ev(16, ("L'envoyé et la jument", "The Envoy and the Mare"),
       ("Mon envoyé est revenu de la steppe avec un carnet. Il y a tout noté : que l'on jure sur le ciel, que l'on ne se lave pas en été parce que l'eau s'en offense, qu'un homme s'est fait raser la barbe sauf un petit bout, « comme un bouc », et qu'il avait l'air très satisfait. Le soir, sous la tente, [khan.GetFirstName] lui a demandé si son Dieu avait une femme. L'envoyé a crié au blasphème. Alors [khan.GetFirstName] a crié aussi, par courtoisie. Puis il a demandé qu'on lui récite encore ce passage, celui qui ressemble à un galop.",
        "My envoy is back from the steppe with a notebook. He wrote everything down: that they swear by the sky, that they do not wash in summer because the water takes offense, that one man had shaved off his beard except for a tuft, \"like a goat\", and looked very pleased. In the evening, in the tent, [khan.GetFirstName] asked him if his God had a wife. The envoy cried out at the blasphemy. So [khan.GetFirstName] cried out as well, out of courtesy. Then he asked to hear that passage again, the one that sounds like a gallop."),
       [
           opt("Envoyer dix lecteurs du Coran, et du savon.", "Send ten readers of the Quran, and soap.", pay("minor") + H(-10) + "add_piety = medium_piety_gain\n" + setv("khan_muslim") + setv("salt"), 55, poor("minor"), can_pay("minor")),
           opt("Publier le carnet. C'est très drôle.", "Publish the notebook. It is very funny.", "add_prestige = medium_prestige_gain\n" + H(5) + "add_learning_lifestyle_xp = 500\n", 30),
           opt("Où étaient les puits ? Il a noté les puits ?", "Where were the wells? Did he write down the wells?", W(15) + setv("wells"), 40),
       ], left=("root", "laugh"), right=("scope:khan", "interested"), theme="diplomacy", bg="mpo_tent_interior_mongol", trigger=GT + "scope:story.var:khan ?= {\n\toumma_is_muslim_trigger = no\n}\n" + hasnt("khan_muslim"), immediate=KHAN, once=True)

    ev(17, ("Cinq cents charges de cadeaux", "Five Hundred Loads of Gifts"),
       ("Le gouverneur de la marche est arrivé avec cinq cents charges : soies, camphre, perles, gobelets, des esclaves tenant chacun un plateau. La cour applaudit. Un vieil officier du trésor, assis à côté de moi, ne regarde pas les plateaux. Il murmure : « Demandez-lui, maître, ce qu'il a laissé derrière. » On m'a remis ce matin une copie d'une lettre. Des notables de là-bas écrivent aux Turcs. Ils leur demandent ce qu'ils attendent.",
        "The governor of the march has arrived with five hundred loads: silks, camphor, pearls, goblets, slaves each holding a tray. The court applauds. An old treasury officer, sitting beside me, does not look at the trays. He murmurs: \"Ask him, master, what he has left behind.\" This morning I was handed a copy of a letter. The notables of that country are writing to the Turks. They are asking them what they are waiting for."),
       [
           opt("Tout lui rendre, et tout rendre aux gens. Lui, au cachot.", "Give it all back to the people. And him, to the dungeon.", W(20) + legit("medium_legitimacy_gain") + "add_dread = minor_dread_gain\n" + stress(just="-medium", greedy="medium"), 40, "ai_value_modifier = { ai_honor = 0.4 ai_greed = -0.3 }"),
           opt("Quelles belles perles.", "What lovely pearls.", "add_gold = major_gold_value\n" + W(-25) + "scope:gate ?= { add_county_modifier = { modifier = oumma_steppe_taxed_modifier years = 10 } }\n" + setv("bitter") + stress(just="medium", greedy="-medium"), 35, "ai_value_modifier = { ai_greed = 0.5 }"),
           opt("Garder la moitié, et la moitié du gouverneur.", "Keep half of it, and half of the governor.", "add_gold = medium_gold_value\n" + W(-5) + "add_dread = medium_dread_gain\n" + stress(just="minor"), 25),
       ], left=("root", "personality_greedy"), theme="corruption", bg="throne_room", trigger=GT, immediate=GATE, once=True)

    ev(18, ("La carte des puits", "The Map of Wells"),
       ("Entre le fleuve et la ville il y a neuf jours de sable et onze puits. Le géographe les a tous goûtés : trois sont bons, cinq sont salés, deux rendent malade, et le dernier appartient à une veuve qui jette des pierres. « Celui qui tient les puits, dit-il, n'a pas besoin de tenir le désert. » Le général voudrait les combler. La veuve a fait savoir qu'elle avait encore beaucoup de pierres.",
        "Between the river and the city there are nine days of sand, and eleven wells. The geographer has tasted them all: three are good, five are salty, two make you ill, and the last belongs to a widow who throws stones. \"Whoever holds the wells,\" he says, \"has no need to hold the desert.\" The general would like to fill them in. The widow has let it be known that she still has plenty of stones."),
       [
           opt("Une tour et vingt hommes à chaque bon puits.", "A tower and twenty men at every good well.", pay("medium") + W(20) + setv("wells"), 45, poor("medium"), can_pay("medium")),
           opt("Les combler tous. Sauf celui de la veuve.", "Fill them all in. Except the widow's.", W(10) + stress(compassionate="minor"), 35),
           opt("Nommer la veuve gouverneur du désert.", "Appoint the widow governor of the desert.", W(10) + "add_stress = medium_stress_loss\nadd_prestige = minor_prestige_gain\n" + setv("widow") + stress(arrogant="minor"), 30),
       ], left=("root", "survey"), theme="martial", bg="wilderness_desert", trigger=GT + hasnt("wells"), once=True)

    ev(19, ("Un cousin mal placé à table", "A Cousin Badly Seated"),
       ("Chez eux, on juge un homme à sa place autour du feu et au morceau de mouton qu'on lui tend. Un cousin de [khan.GetFirstName] a reçu l'épaule quand il attendait la hanche. Il est arrivé chez moi avec quatre cents tentes et une colère toute neuve. Il a droit au commandement, dit-il, par sa grand-mère. Il compte sur ses doigts pour le prouver, et il lui en manque un.",
        "Among them, a man is judged by his place at the fire and by the cut of mutton he is handed. A cousin of [khan.GetFirstName] was given the shoulder when he expected the haunch. He has arrived at my court with four hundred tents and a brand new anger. Command is his by right, he says, through his grandmother. He counts on his fingers to prove it, and one of them is missing."),
       [
           opt("Lui servir la hanche. Et de l'argent.", "Serve him the haunch. And some silver.", pay("medium") + H(-10) + setv("split") + stress(honest="minor", deceitful="-minor"), 45, poor("medium"), can_pay("medium")),
           opt("Le renvoyer chez lui, escorté, avec mes regrets.", "Send him home under escort, with my regrets.", H(-10) + setv("salt") + like("khan", "grateful", 30), 35, "ai_value_modifier = { ai_honor = 0.3 }"),
           opt("L'installer sur le fleuve. Il connaît tous les gués.", "Settle him on the river. He knows every ford.", W(15) + cmod("oumma_steppe_guards_modifier", 10) + setv("settled"), 40),
       ], left=("root", "thinking"), right=("scope:guest", "anger"), theme="intrigue", bg="feast", trigger=GT + "NOT = { scope:story.var:hunger >= 85 }\n", once=True,
       immediate=KHAN + S.person("guest", "", 30, "scope:khan.faith", "scope:khan.rite", "culture:turkish", "education_martial_3", "wrathful"))

    # Les décisions ---------------------------------------------------------------------
    ev(20, ("L'huile des lampes", "Oil for the Lamps"),
       ("Le secrétaire a préparé trois registres. Le premier coûte cher et bâtit en pierre. Le deuxième coûte peu et ne bâtit rien : il paie des hommes qui se lèvent tôt. Le troisième, il l'a glissé sous les autres en espérant que je ne le verrais pas. Il propose de réduire l'impôt des villages du fleuve, pour que ceux qui y vivent aient envie d'y rester.",
        "The secretary has prepared three ledgers. The first is expensive, and builds in stone. The second is cheap, and builds nothing: it pays men who rise early. The third he has slipped under the others, hoping I would not see it. It proposes lowering the taxes of the river villages, so that those who live there may wish to stay."),
       [
           opt("La pierre.", "The stone.", pay("medium") + W(25) + cmod("oumma_steppe_ribat_modifier", 25) + setv("ribats"), 50, poor("medium")),
           opt("Les hommes qui se lèvent tôt.", "The men who rise early.", pay("minor") + W(15) + setv("ribats"), 45),
           opt("Le registre du dessous.", "The ledger underneath.", pay("minor") + W(15) + legit("minor_legitimacy_gain") + "add_piety = minor_piety_gain\n" + stress(greedy="minor", just="-minor"), 35),
       ], left=("root", "page_flipping"), theme="stewardship", bg="study", trigger=GT)

    ev(21, ("Des robes pour la steppe", "Robes for the Steppe"),
       ("Vingt robes de brocart, avec mon nom brodé sur la manche. Celui qui la porte est à moi : c'est ce que dit la robe. Celui qui l'envoie a peur : c'est ce que dit la steppe. On ajoute du grain, qui ne dit rien du tout et qui se mange.",
        "Twenty robes of brocade, with my name embroidered on the sleeve. Whoever wears it is mine: that is what the robe says. Whoever sends it is afraid: that is what the steppe says. We add grain, which says nothing at all, and can be eaten."),
       [
           opt("Surtout du grain.", "Mostly grain.", pay("medium") + H(-25) + cmod("oumma_steppe_shame_modifier", 5) + stress(arrogant="medium", humble="-minor"), 50),
           opt("Surtout des robes, pour ses rivaux.", "Mostly robes, for his rivals.", pay("medium") + H(-10) + setv("split") + stress(honest="minor"), 40, "", hasnt("split")),
           opt("Une fille de ma maison, et sa dot.", "A daughter of my house, and her dowry.", pay("medium") + H(-20) + setv("salt") + like("khan", "respect", 40) + "add_prestige = minor_prestige_loss\n", 20, "", hasnt("salt")),
       ], left=("root", "thinking"), theme="diplomacy", bg="market_east", trigger=GT, immediate=KHAN)

    ev(22, ("Sur la glace", "On the Ice"),
       ("Le fleuve porte un homme depuis hier, un cheval depuis ce matin. On a enveloppé les sabots dans du feutre. De l'autre côté, on devine les feux, et l'on entend, très loin, une femme chanter pour endormir quelqu'un. Mille cinq cents cavaliers attendent que je baisse la main. Elle est gelée, ma main. Je ne suis pas sûr qu'elle baisse.",
        "Since yesterday the river has borne a man, since this morning a horse. The hooves have been wrapped in felt. On the far side we can make out the fires and hear, very far off, a woman singing someone to sleep. Fifteen hundred riders are waiting for me to lower my hand. My hand is frozen. I am not sure it will come down."),
       [
           opt("Les troupeaux d'abord. Sans bêtes, pas de guerre.", "The herds first. Without beasts, there is no war.",
               pay("medium") + S.duel(22, "a", "martial", "medium_skill_rating", ("Ils n'ont plus de chevaux pour le printemps", "They have no horses left for the spring", H(-25) + W(10) + "add_prestige = major_prestige_gain\nadd_gold = medium_gold_value\n" + setv("split")),
                      ("La glace cède au retour", "The ice gives way on the return", H(15) + W(-15) + "add_prestige = medium_prestige_loss\nadd_stress = medium_stress_gain\n")), 45),
           opt("La tente du chef.", "The chief's tent.",
               pay("medium") + S.duel(22, "b", "martial", "scope:khan", ("Il s'enfuit pieds nus dans la neige, blessé", "He flees barefoot into the snow, wounded", H(-15) + "add_prestige = major_prestige_gain\nhidden_effect = { scope:khan = { increase_wounds_effect = { REASON = battle } } }\n" + setv("split")),
                      ("La tente était vide, et les feux trop nombreux", "The tent was empty, and there were too many fires", H(20) + W(-20) + "increase_wounds_effect = { REASON = battle }\n"), base=45), 35, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Rentrer. Quelqu'un dort, là-bas.", "Go home. Someone is sleeping over there.", "add_stress = major_stress_loss\nadd_prestige = minor_prestige_loss\n" + stress(compassionate="-medium", wrathful="medium"), 15, "ai_value_modifier = { ai_compassion = 0.4 }"),
       ], left=("root", "personality_bold"), right=("scope:khan", "personality_content"), theme="battle", bg="bp3_steppe_winter", trigger=GT, immediate=KHAN)

    # La guerre -------------------------------------------------------------------------
    ev(100, ("Le fleuve est blanc", "The River Is White"),
       ("Le guetteur a d'abord cru à la brume. C'étaient des moutons. Des moutons, puis des chariots, des chameaux avec des berceaux de chaque côté, et devant tout cela, sans bruit, les hommes. Il a compté jusqu'à ce que son feu s'éteigne. [khan.GetFirstName|U] me fait dire qu'il ne vient pas me piller. Il vient habiter.",
        "At first the watchman thought it was mist. It was sheep. Sheep, then carts, then camels with a cradle on each side, and ahead of it all, without a sound, the men. He counted until his fire went out. [khan.GetFirstName|U] sends me word that he has not come to raid. He has come to live here."),
       [
           opt("L'armée, tout entière.", "The army, all of it.", "oumma_steppe_war_effect = yes\n" + legit("minor_legitimacy_gain"), 50),
           opt("Que les ribats allument leurs lampes.", "Let the ribats light their lamps.", "oumma_steppe_war_effect = yes\n" + S.tip("ghazis_join", "Des volontaires vous rejoignent, d'autant plus nombreux que la garde des marches est haute.", "Volunteers join you, the more of them the stronger the watch on the marches.",
               "oumma_steppe_allies_army_effect = { NAME = oumma_steppe_ghazi_army TYPE = light_horsemen COMPANIES = 4 }\n"), 80, "", has("ribats")),
           opt("Brûler les récoltes devant eux.", "Burn the crops before them.", "oumma_steppe_war_effect = yes\n" + "scope:gate ?= { add_county_modifier = { modifier = oumma_steppe_devastation_modifier years = 5 } }\n" + "hidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 2 } } }\n" + stress(compassionate="medium", callous="-minor"), 25),
       ], left=("root", "war_defender"), right=("scope:khan", "personality_bold"), theme="war", bg="wilderness_steppe", trigger=GT + hasnt("war"), immediate=KHAN + GATE,
       variants=((has("salt"),
                  "Le guetteur a d'abord cru à la brume. C'étaient des moutons, puis des chariots, des berceaux, et devant, sans bruit, les hommes. [khan.GetFirstName|U] m'envoie une lettre, la plus triste que j'aie reçue. Nous avons mangé le même sel, écrit-il, et j'ai retenu les miens deux hivers. Il n'y a plus d'herbe. Pardonne-moi, je passe le fleuve demain.",
                  "At first the watchman thought it was mist. It was sheep, then carts, then cradles, and ahead, without a sound, the men. [khan.GetFirstName|U] sends me a letter, the saddest I have ever received. We ate the same salt, he writes, and I held my people back for two winters. There is no more grass. Forgive me, I cross the river tomorrow."),))

    ev(110, ("Les clés de la ville", "The Keys of the City"),
       ("Deux cents cavaliers se sont présentés devant une ville de trente mille âmes. Ils portaient des manteaux déchirés. Leur chef avait un arc passé au bras et trois flèches à la ceinture, et il a demandé, très poliment, si l'on voulait se battre. Les notables se sont réunis chez le vieux cadi. « Nous sommes des sujets, a dit le cadi. Le roi a une armée. Si le roi veut sa ville, qu'il la garde. » Ils m'écrivent pour savoir ce qu'ils doivent faire. La lettre a mis neuf jours. Je crois qu'ils ont déjà fait.",
        "Two hundred riders appeared before a city of thirty thousand souls. Their coats were torn. Their chief had a bow slung over his arm and three arrows in his belt, and he asked, very politely, whether anyone wished to fight. The notables met at the old cadi's house. \"We are subjects,\" said the cadi. \"The king has an army. If the king wants his city, let him keep it.\" They are writing to ask me what they should do. The letter took nine days. I believe they have already done it."),
       [
           opt("Leur écrire : ouvrez, vivez, attendez-moi.", "Write to them: open, live, wait for me.", legit("medium_legitimacy_gain") + W(-10) + "add_prestige = minor_prestige_loss\n" + stress(compassionate="-minor", arrogant="medium"), 45),
           opt("Se battre maison par maison. C'est un ordre.", "Fight house by house. That is an order.",
               S.chances(110, "b", (45, "modifier = { add = 25 scope:story.var:wall >= 50 }\nmodifier = { add = -25 scope:story = { has_variable = bitter } }\n", "Ils se battent, à votre grande surprise et à la leur", "They fight, to your great surprise and theirs", W(15) + "add_prestige = medium_prestige_gain\nhidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 1 } } }\n"),
                         (55, "", "Les portes étaient ouvertes avant votre lettre", "The gates were open before your letter came", W(-15) + legit("minor_legitimacy_loss"))), 35),
           opt("Y entrer moi-même, de nuit, avec cent hommes.", "Go in myself, by night, with a hundred men.",
               S.duel(110, "c", "prowess", "decent_skill_rating", ("À l'aube, ils voient votre étendard sur la citadelle", "At dawn, they see your banner on the citadel", W(20) + "add_prestige = major_prestige_gain\n" + legit("medium_legitimacy_gain")), ("Vous en sortez par une fenêtre", "You leave through a window", "increase_wounds_effect = { REASON = battle }\n" + W(-10)), base=45) + stress(craven="major", brave="-medium"), 25, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "reading"), right=("scope:khan", "personality_honorable"), theme="war", bg="ep3_city_gate", trigger=WAR, immediate=KHAN, once=True)

    ev(111, ("Onze puits", "Eleven Wells"),
       ("Le troisième jour, les hommes se battent pour l'eau, et ce n'est pas contre l'ennemi. Il fait une chaleur de four. Un sergent a échangé son casque contre une gourde, puis la gourde contre une gorgée. La forteresse est à une journée. Il y a un puits à l'intérieur des murs, et quatre dehors, et les Turcs ont jeté des charognes dans les quatre. Mes officiers veulent savoir s'il faut camper ici ou marcher encore. Si l'on repart, dit l'un d'eux, personne ne restera en rang.",
        "On the third day the men are fighting over water, and not against the enemy. It is as hot as an oven. A sergeant traded his helmet for a flask, then the flask for a mouthful. The fortress is a day away. There is one well inside its walls and four outside, and the Turks have thrown carcasses into the four. My officers wish to know whether to camp here or march on. If we set off again, says one of them, nobody will stay in line."),
       [
           opt("Camper. Creuser. Boire boueux.", "Camp. Dig. Drink mud.", W(5) + "add_stress = minor_stress_gain\nadd_prestige = minor_prestige_loss\n" + stress(patient="-minor", impatient="medium"), 45),
           opt("Marcher, en carré, les outres au centre.", "March on, in a square, the waterskins in the middle.",
               S.duel(111, "b", "martial", "medium_skill_rating", ("Le carré tient. Il entre dans la forteresse au pas", "The square holds. It walks into the fortress in step", W(15) + "add_prestige = major_prestige_gain\nhidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 1 } } }\n"),
                      ("Quelqu'un a crié « l'eau ! », et il n'y a plus eu d'armée", "Somebody shouted \"water!\", and there was no more army", W(-20) + cmod("oumma_steppe_thirst_modifier", 1) + "add_prestige = medium_prestige_loss\n")), 40),
           opt("Les tours gardent les bons puits. Prenons ce chemin-là.", "The towers hold the good wells. Let us take that road.", W(15) + "add_stress = medium_stress_loss\nhidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 2 } } }\n", 90, "", has("wells")),
           opt("Demander à la veuve.", "Ask the widow.", W(10) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n", 90, "", has("widow")),
       ], left=("root", "stress"), theme="war", bg="wilderness_desert", trigger=WAR, immediate=KHAN, once=True)

    ev(112, ("Le train des bagages", "The Baggage Train"),
       ("Trois mille chameaux portent l'armée. Deux mille autres portent la cour : des tapis, les cuisines, les tentes des dames, les poètes, une cage avec un guépard. Les Turcs voyagent avec un arc et un sac de lait séché. Ils nous attendent le matin, nous regardent plier les tapis, et s'en vont avant midi. L'intendant me signale que le guépard ne supporte pas la poussière.",
        "Three thousand camels carry the army. Two thousand more carry the court: carpets, kitchens, the ladies' tents, the poets, a cage with a cheetah. The Turks travel with a bow and a bag of dried milk. They wait for us in the morning, watch us roll up the carpets, and leave before noon. The steward informs me that the cheetah does not tolerate the dust."),
       [
           opt("Tout renvoyer. Moi aussi, je dormirai par terre.", "Send it all back. I too shall sleep on the ground.", cmod("oumma_steppe_light_modifier", 3) + W(10) + stress(arrogant="medium", lazy="medium", humble="-minor", temperate="-minor"), 50),
           opt("Un roi sans tapis est un fuyard.", "A king without carpets is a fugitive.", "add_prestige = medium_prestige_gain\n" + W(-10) + stress(arrogant="-minor"), 25),
           opt("Garder les poètes. Ils mangent peu.", "Keep the poets. They eat little.", "add_stress = medium_stress_loss\nadd_prestige = minor_prestige_gain\n", 30),
       ], left=("root", "eyeroll"), theme="martial", bg="army_camp", trigger=WAR + "is_independent_ruler = yes\n", once=True)

    ev(113, ("Ils se sauvent", "They Are Running Away"),
       ("Leur centre a cédé. Ils tournent bride, ils perdent leurs bonnets, on voit leurs dos. Mes jeunes officiers sont déjà en selle et me regardent avec des yeux de chiens de chasse. Le plus vieux de mes éclaireurs, un Turc à notre service, n'a pas bougé. Il crache un noyau de datte. « Joli, dit-il. Mon frère le faisait mieux. »",
        "Their center has given way. They are turning, they are losing their caps, we can see their backs. My young officers are already in the saddle and look at me with the eyes of hunting dogs. The oldest of my scouts, a Turk in our service, has not moved. He spits out a date stone. \"Pretty,\" he says. \"My brother did it better.\""),
       [
           opt("Tenir la ligne. Laisser courir le théâtre.", "Hold the line. Let the theater run.", W(15) + cmod("oumma_steppe_feigned_modifier", 10) + stress(patient="-minor", impatient="medium", wrathful="minor"), 45, "ai_value_modifier = { ai_rationality = 0.4 }"),
           opt("Les poursuivre !", "After them!",
               S.duel(113, "b", "martial", "scope:khan", ("Cette fois, ils fuyaient pour de bon", "This time, they really were running", "add_prestige = major_prestige_gain\n" + W(10) + "hidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 1 } } }\n"),
                      ("Derrière la colline, les dos redeviennent des visages", "Behind the hill, the backs turn into faces again", W(-15) + "add_prestige = medium_prestige_loss\nincrease_wounds_effect = { REASON = battle }\n"), base=40), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Fuir aussi. De l'autre côté.", "Run away as well. The other way.",
               S.duel(113, "c", "intrigue", "medium_skill_rating", ("Ils reviennent chercher leur victoire, et trouvent vos archers", "They come back for their victory, and find your archers", "add_prestige = massive_prestige_gain\n" + cmod("oumma_steppe_feigned_modifier", 20)), ("Vos hommes n'avaient pas compris que c'était pour rire", "Your men had not understood that it was in jest", W(-20) + cmod("oumma_steppe_thirst_modifier", 1))), 15),
       ], left=("root", "personality_bold"), right=("scope:khan", "schadenfreude"), theme="battle", bg="battlefield", trigger=WAR, immediate=KHAN, once=True)

    ev(114, ("Des pâturages, et rien de plus", "Pastures, and Nothing More"),
       ("[khan.GetFirstName|U] demande à parler. Il est venu avec six hommes et du fromage. Ses gens sont fatigués, dit-il, les miens aussi, et l'herbe d'ici est bonne. Qu'on lui laisse les pâturages qu'il tient déjà, il fera dire mon nom à la prière et il gardera le fleuve. Il regarde mes murs en parlant. Pas comme un homme qui mesure. Comme un homme qui se demande où mettre les moutons.",
        "[khan.GetFirstName|U] asks to talk. He has come with six men and some cheese. His people are tired, he says, so are mine, and the grass here is good. Let him keep the pastures he already holds, and he will have my name said at prayers, and he will guard the river. He looks at my walls as he speaks. Not like a man taking their measure. Like a man wondering where to put the sheep."),
       [
           opt("Le fromage est bon. Restez.", "The cheese is good. Stay.", "oumma_steppe_pasture_peace_effect = yes\n" + legit("medium_legitimacy_loss") + stress(ambitious="medium", content="-minor"), 25, "modifier = { add = 40 is_at_war = yes gold < 0 }\nai_value_modifier = { ai_boldness = -0.4 }"),
           opt("Personne ne s'installe chez moi avec du fromage.", "Nobody moves into my house with cheese.", "add_prestige = medium_prestige_gain\n" + legit("minor_legitimacy_gain"), 60),
           opt("L'inviter à dormir, et ne pas le laisser repartir.", "Invite him to stay the night, and do not let him leave.",
               S.duel(114, "c", "intrigue", "scope:khan", ("Au matin, la horde n'a plus de chef", "By morning, the horde has no chief", "add_dread = major_dread_gain\nadd_prestige = major_prestige_loss\n" + S.tip("khan_taken", "La guerre prend fin : la horde est vaincue.", "The war ends: the horde is defeated.", "".join(war_end(cb, "defender", "defender") for cb in CBS))),
                      ("Il avait gardé ses bottes. Il s'en va par le toit", "He had kept his boots on. He leaves over the roof", "add_prestige = major_prestige_loss\n" + W(-10)), base=30) + stress(honest="major", just="major", deceitful="-minor"), 10, "ai_value_modifier = { ai_honor = -0.4 }"),
       ], left=("root", "thinking"), right=("scope:khan", "personality_content"), theme="diplomacy", bg="mpo_tent_interior_mongol", trigger=WAR + "scope:story.var:khan ?= { is_alive = yes }\n", immediate=KHAN, once=True)

    ev(115, ("Les tentes de ce côté-ci", "The Tents on This Side"),
       ("Le clan que j'ai installé sur le fleuve n'a pas bougé depuis l'invasion. Ni pour moi, ni contre moi. Ils traient leurs juments. Cette nuit leur chef est venu seul, à pied, ce qu'un Turc ne fait jamais. « Mon cousin m'offre une ville, dit-il. Toi, tu m'as donné de l'herbe quand je n'avais rien. Ma femme dit que l'herbe vaut mieux. Mes fils disent la ville. Dis-moi quelque chose que je puisse leur répéter. »",
        "The clan I settled on the river has not stirred since the invasion. Neither for me nor against me. They milk their mares. Tonight their chief came alone, on foot, which a Turk never does. \"My cousin offers me a city,\" he says. \"You gave me grass when I had nothing. My wife says the grass is worth more. My sons say the city. Tell me something I can repeat to them.\""),
       [
           opt("« Dis-leur que je n'ai pas demandé d'otages. »", "\"Tell them that I never asked for hostages.\"", W(10) + S.tip("clan_joins", "Le clan se bat pour vous.", "The clan fights for you.", "oumma_steppe_allies_army_effect = { NAME = oumma_steppe_clan_army TYPE = horse_archers COMPANIES = 8 }\n") + "add_prestige = medium_prestige_gain\n", 90, "", hasnt("hostages")),
           opt("« Dis-leur que leurs frères vont bien, chez moi. »", "\"Tell them that their brothers are well, at my court.\"", W(5) + "add_dread = medium_dread_gain\n" + S.tip("clan_joins", "Le clan se bat pour vous.", "The clan fights for you.", "oumma_steppe_allies_army_effect = { NAME = oumma_steppe_clan_army TYPE = horse_archers COMPANIES = 5 }\n") + stress(compassionate="medium"), 80, "", has("hostages")),
           opt("De l'or. Pour les fils.", "Gold. For the sons.", pay("major") + S.tip("clan_joins", "Le clan se bat pour vous.", "The clan fights for you.", "oumma_steppe_allies_army_effect = { NAME = oumma_steppe_clan_army TYPE = horse_archers COMPANIES = 8 }\n"), 30, poor("major"), can_pay("major")),
           opt("Rien. Qu'ils choisissent.", "Nothing. Let them choose.", S.chances(115, "d", (50, "modifier = { add = 25 scope:story.var:wall >= 50 }\n", "Au matin, leurs chevaux sont tournés vers la steppe", "By morning, their horses are facing the steppe", W(10)),
                                                                           (50, "", "Au matin, il n'y a plus de tentes", "By morning, the tents are gone", W(-20) + "hidden_effect = { root = { remove_character_modifier = oumma_steppe_guards_modifier } }\n")), 15),
       ], left=("root", "personality_honorable"), theme="friendly", bg="mpo_camp_steppe", trigger=WAR + has("settled"), once=True)

    ev(116, ("Le prix du pain", "The Price of Bread"),
       ("Ils arrivent par la route du nord avec des chèvres, des portes, un vieux sur une brouette. Une porte est tout ce que l'on peut sauver d'une maison, m'explique une femme : on en refait une autour. Le pain a doublé, puis doublé encore. Les gens de la capitale commencent à dire « ceux-là » en parlant d'eux. Ils dorment dans les bains, dans les mosquées, sous les arches du pont.",
        "They arrive by the northern road with goats, with doors, with an old man in a wheelbarrow. A door is all you can save of a house, a woman explains to me: you build another around it. The price of bread has doubled, then doubled again. The people of the capital are beginning to say \"that lot\" when they speak of them. They sleep in the baths, in the mosques, under the arches of the bridge."),
       [
           opt("Ouvrir mes greniers.", "Open my granaries.", pay("medium") + legit("medium_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", greedy="medium"), 50, poor("medium"), can_pay("medium")),
           opt("Armer les hommes. Ils savent pourquoi ils se battent.", "Arm the men. They know what they are fighting for.", W(15) + "add_prestige = minor_prestige_gain\n", 45),
           opt("Fermer le pont.", "Close the bridge.", "add_dread = medium_dread_gain\n" + legit("medium_legitimacy_loss") + stress(compassionate="major", callous="-minor"), 15, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "sadness"), theme="realm", bg="ep3_city_gate", trigger=WAR, once=True)

    ev(117, ("Le prisonnier qui rit", "The Prisoner Who Laughs"),
       ("On m'amène un garçon de quinze ans, pris en train de voler un melon dans mon propre jardin. Il est à [khan.GetFirstName], neveu ou petit-fils, il ne sait pas bien le mot. Il a traversé trois lignes de sentinelles. « Pour le melon ? » Il réfléchit. « Pour dire que je l'ai fait. » Il a encore des pépins sur le menton. Le bourreau me demande s'il doit attendre.",
        "They bring me a boy of fifteen, caught stealing a melon in my own garden. He belongs to [khan.GetFirstName], a nephew or a grandson, he is not sure of the word. He crossed three lines of sentries. \"For the melon?\" He thinks about it. \"To say that I did it.\" There are still seeds on his chin. The executioner asks me whether he should wait."),
       [
           opt("Le renvoyer à cheval, avec une charrette de melons.", "Send him back on horseback, with a cartload of melons.", "add_prestige = medium_prestige_gain\nadd_stress = medium_stress_loss\n" + setv("salt") + H(-10) + like("khan", "respect", 30) + stress(compassionate="-minor", wrathful="minor"), 45, "ai_value_modifier = { ai_compassion = 0.4 }"),
           opt("Le garder. Son oncle viendra parler.", "Keep him. His uncle will come and talk.", W(10) + "add_gold = medium_gold_value\n" + setv("hostages"), 45),
           opt("Il a vu trois lignes de sentinelles. Qu'il ne les raconte pas.", "He saw three lines of sentries. He must not tell of them.", "add_dread = major_dread_gain\n" + H(10) + W(5) + like("khan", "hate", -80) + stress(compassionate="massive", just="medium", callous="-minor"), 12, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "laugh"), theme="prison", bg="garden", trigger=WAR, immediate=KHAN, once=True)

    ev(118, ("Quand la neige travaille pour nous", "When the Snow Works for Us"),
       ("Un vieux berger est venu m'apprendre la guerre. Ces chevaux-là mangent l'herbe, me dit-il, rien d'autre ; on ne leur a jamais donné d'orge, ils ne sauraient pas quoi en faire. Il a neigé cette nuit. Il neigera encore. « Dans quarante jours, maître, ce ne sera plus une horde, ce sera une foule. » Mes officiers veulent se battre maintenant, tant que les routes portent les machines.",
        "An old shepherd has come to teach me war. Those horses eat grass, he tells me, nothing else; they have never been given barley, they would not know what to do with it. It snowed last night. It will snow again. \"In forty days, master, it will no longer be a horde, it will be a crowd.\" My officers want to fight now, while the roads can still bear the engines."),
       [
           opt("Attendre quarante jours.", "Wait forty days.", W(15) + legit("minor_legitimacy_loss") + "hidden_effect = { scope:khan ?= { add_character_modifier = { modifier = oumma_steppe_thirst_modifier years = 1 } } }\n" + stress(patient="-medium", impatient="major"), 50, "ai_value_modifier = { ai_rationality = 0.4 }"),
           opt("Maintenant. Avant que les villages ne gèlent aussi.", "Now. Before the villages freeze as well.", legit("minor_legitimacy_gain") + cmod("oumma_steppe_light_modifier", 1) + stress(compassionate="-minor"), 40),
           opt("Que le berger commande une aile.", "Let the shepherd command a wing.", W(10) + "add_stress = minor_stress_loss\nadd_martial_lifestyle_xp = 500\n" + stress(arrogant="medium", humble="-minor"), 20),
       ], left=("root", "thinking"), theme="martial", bg="bp3_plains_winter", trigger=WAR, immediate=KHAN, once=True)

    ev(119, ("Le nom à la prière", "The Name at Prayers"),
       ("C'était vendredi, à la grande mosquée d'une ville qu'ils tiennent. Le prêcheur est monté. Il devait dire un nom après celui du calife, et tout le monde attendait de savoir lequel. Il a dit le sien, à [khan.GetFirstName]. Personne n'a crié. Une voix, au fond, a seulement demandé comment cela s'écrivait. Mon informateur est resté pour la prière. Il s'en excuse.",
        "It was Friday, in the great mosque of a city they hold. The preacher went up. He had to say a name after the caliph's, and everyone was waiting to hear which. He said [khan.GetFirstName]'s. Nobody cried out. A voice at the back merely asked how it was spelled. My informant stayed for the prayer. He apologizes for that."),
       [
           opt("Qu'on dise le mien deux fois, partout ailleurs.", "Let mine be said twice, everywhere else.", pay("minor") + legit("medium_legitimacy_gain"), 45, poor("minor"), can_pay("minor")),
           opt("Écrire au calife. C'est à lui de dire qui est qui.", "Write to the caliph. It is for him to say who is who.", "add_piety = medium_piety_gain\n" + legit("minor_legitimacy_gain") + W(5), 40, "", "oumma_is_caliph_trigger = no"),
           opt("Comment cela s'écrit-il, au juste ?", "How is it spelled, exactly?", "add_stress = medium_stress_gain\nadd_dread = minor_dread_gain\n" + legit("minor_legitimacy_loss"), 15),
       ], left=("root", "disbelief"), right=("scope:khan", "personality_content"), theme="faith", bg="temple_mosque", trigger=WAR, immediate=KHAN, once=True)

    # Les fins --------------------------------------------------------------------------
    ev(200, ("Ils ont tourné à l'ouest", "They Have Turned West"),
       ("Il a plu en mars, comme il faut, et en avril, comme il faut. Les éclaireurs ont suivi les tentes pendant douze jours. Elles s'en vont. L'herbe est haute là-bas, ou quelqu'un d'autre est plus faible que moi ; dans la steppe c'est la même nouvelle. Le vieux du ribat a rangé son sabre derrière la porte. Il a demandé si l'on pouvait garder le dentiste.",
        "It rained in March, as it should, and in April, as it should. The scouts followed the tents for twelve days. They are leaving. The grass is high out there, or someone else is weaker than I am; on the steppe it is the same piece of news. The old man of the ribat has put his sword away behind the door. He asked if they could keep the tooth-puller."),
       [
           opt("Garder le dentiste. Garder les lampes.", "Keep the tooth-puller. Keep the lamps.", "add_prestige = major_prestige_gain\n" + legit("medium_legitimacy_gain") + cmod("oumma_steppe_ribat_modifier", 30) + "add_stress = medium_stress_loss\n" + END, 60),
           opt("Éteindre les lampes. L'huile est chère.", "Put out the lamps. Oil is expensive.", "add_gold = medium_gold_value\nadd_prestige = medium_prestige_gain\n" + END, 30),
           opt("Envoyer un cheval à [khan.GetFirstName], pour la route.", "Send [khan.GetFirstName] a horse, for the road.", cmod("oumma_steppe_kept_promise_modifier", 30) + "add_prestige = medium_prestige_gain\nadd_stress = medium_stress_loss\n" + END, 40, "", has("salt")),
       ], left=("root", "personality_content"), theme="realm", bg="wilderness_steppe", trigger=GT, immediate=KHAN + lg("steppe_story_end", "|how=passed"))

    ev(210, ("Le khan sans cheval", "The Khan without a Horse"),
       ("On l'a pris à pied. Son cheval était mort et il lui avait couvert les yeux avec son manteau. Il se tient devant moi, les mains liées, et il regarde les tapis. Derrière lui, il y a ses gens : trente mille, dit le greffier, dont vingt mille ne m'arrivent pas à la ceinture. Ils n'ont nulle part où retourner. C'est pour cela qu'ils étaient venus.",
        "He was taken on foot. His horse was dead, and he had covered its eyes with his cloak. He stands before me, hands bound, looking at the carpets. Behind him are his people: thirty thousand, says the clerk, twenty thousand of whom do not come up to my belt. They have nowhere to go back to. That is why they had come."),
       [
           opt("Des terres, dispersées, et leurs fils dans ma garde.", "Land, well scattered, and their sons in my guard.", cmod("oumma_steppe_sons_modifier", 40) + legit("medium_legitimacy_gain") + "add_prestige = major_prestige_gain\nhidden_effect = { trigger_event = { id = oumma_steppe.0240 days = { 2500 3600 } } }\n" + END, 50),
           opt("Qu'il s'asseye. Nous parlerons du fleuve.", "Let him sit down. We shall talk about the river.", S.tip("khan_freed", "[khan.GetFirstName|U] est libre et vous garde le fleuve.", "[khan.GetFirstName|U] goes free, and guards the river for you.", "scope:khan ?= {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 100 }\n}\nadd_courtier = scope:khan\n")
               + cmod("oumma_steppe_guards_modifier", 30) + cmod("oumma_steppe_kept_promise_modifier", 30) + "add_prestige = major_prestige_gain\n" + stress(compassionate="-minor", vengeful="medium", forgiving="-medium") + END, 40, "ai_value_modifier = { ai_compassion = 0.4 }"),
           opt("Le sabre pour lui. Le désert pour les autres.", "The sword for him. The desert for the others.", "add_dread = massive_dread_gain\nadd_character_modifier = { modifier = oumma_steppe_victory_modifier years = 20 }\n" + S.tip("khan_dies", "[khan.GetFirstName|U] est exécuté.", "[khan.GetFirstName|U] is executed.", "scope:khan ?= {\n\tdeath = {\n\t\tdeath_reason = death_execution\n\t\tkiller = root\n\t}\n}\n") + stress(compassionate="massive", callous="-minor", sadistic="-medium") + END, 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "throne_room_ruler"), right=("scope:khan", "shame"), theme="war", bg="throne_room", trigger=GT, immediate="scope:khan ?= { save_scope_as = khan }\n")

    ev(220, ("Il s'est assis sur le trône", "He Sat Down on the Throne"),
       ("Un serviteur est resté pour voir, puis il a marché vingt jours pour me le raconter. [khan.GetFirstName|U] est entré dans le palais avec ses bottes. Il a fait le tour du trône. Il s'est assis, tout au bord, comme on essaie un cheval. On lui a servi un gâteau aux amandes ; il a dit que c'était de bonnes nouilles, mais qu'il y manquait de l'ail. Ses hommes ont pris le camphre pour du sel. Et ils sont restés. Voilà ce que le serviteur tenait à me dire : ils sont restés.",
        "A servant stayed behind to see, then walked for twenty days to tell me. [khan.GetFirstName|U] entered the palace in his boots. He walked around the throne. He sat down, on the very edge, as one tries a horse. They served him an almond cake; he said that these were good noodles, but that they wanted garlic. His men took the camphor for salt. And they stayed. That is what the servant was anxious to tell me: they stayed."),
       [
           opt("Je reviendrai.", "I shall return.", "add_character_modifier = { modifier = oumma_claim_hunted_modifier years = 5 }\nadd_stress = medium_stress_gain\n" + stress(ambitious="-medium", content="medium") + END, 60),
           opt("Il lui faudra quelqu'un qui sache compter.", "He will need someone who can count.", "add_stress = medium_stress_loss\n" + like("khan", "respect", 30) + END, 30),
           opt("Suivre le serviteur dans l'autre sens. #weak (Continuer avec le khan)#!", "Follow the servant the other way. #weak (Continue as the khan)#!", END + "custom_tooltip = oumma_steppe_become_tt\nset_player_character = scope:khan\n", 0, "", "is_ai = no\nscope:khan ?= {\n\tis_alive = yes\n\tis_ai = yes\n\tis_landed = yes\n}"),
       ], left=("root", "grief"), right=("scope:khan", "personality_content"), theme="war", bg="throne_room", trigger=GT)

    ev(230, ("Des moutons dans les vergers", "Sheep in the Orchards"),
       ("Personne n'a gagné, et cela se voit. Il y a des tentes au nord de la route et des villages au sud, et entre les deux un marché où l'on se vole mutuellement avec beaucoup de politesse. Les paysans disent qu'ils ont ruiné les vergers. Les bergers disent qu'il y avait des arbres dans leurs pâturages. Les uns et les autres ont raison, et les enfants ont déjà une langue à eux.",
        "Nobody has won, and it shows. There are tents north of the road and villages south of it, and between the two a market where people rob one another with great courtesy. The peasants say that the orchards have been ruined. The shepherds say that there were trees in their pastures. Both are right, and the children already have a language of their own."),
       [
           opt("Nommer un juge qui parle cette langue-là.", "Appoint a judge who speaks that language.", pay("minor") + legit("minor_legitimacy_gain") + cmod("oumma_steppe_guards_modifier", 25) + cmod("oumma_steppe_kept_promise_modifier", 15) + END, 55, "", can_pay("minor")),
           opt("Un mur, de la route au désert.", "A wall, from the road to the desert.", cmod("oumma_steppe_ribat_modifier", 25) + "add_prestige = minor_prestige_loss\n" + END, 35),
           opt("Les laisser faire.", "Leave them to it.", cmod("oumma_steppe_guards_modifier", 15) + "add_stress = minor_stress_loss\n" + END, 30),
       ], left=("root", "personality_rational"), theme="realm", bg="market_east", trigger=GT, immediate=lg("steppe_war_end", "|won_by=nobody"))

    ev(240, ("Celui qui tire en se retournant", "The One Who Shoots over His Shoulder"),
       ("Le concours de tir s'est arrêté net. Un officier de ma garde, au grand galop, a dépassé la cible, s'est retourné sur sa selle et a mis la flèche au centre. On lui demande où il a appris cela. Il rougit. Il ne sait pas : il est né ici, il n'est jamais allé au nord du pont. Sa mère chantait, dit-il, et il y avait un cheval dans la chanson.",
        "The archery contest came to a dead stop. An officer of my guard, at full gallop, passed the target, turned in his saddle, and put his arrow in the center. They ask him where he learned that. He blushes. He does not know: he was born here, he has never been north of the bridge. His mother used to sing, he says, and there was a horse in the song."),
       [
           opt("Qu'il l'apprenne aux autres.", "Let him teach the others.", cmod("oumma_steppe_feigned_modifier", 25) + "add_prestige = medium_prestige_gain\n", 60),
           opt("Demander les paroles de la chanson.", "Ask for the words of the song.", "add_stress = major_stress_loss\nadd_learning_lifestyle_xp = 500\n", 40),
       ], left=("root", "admiration"), theme="martial", bg="courtyard", trigger="has_character_modifier = oumma_steppe_sons_modifier")

    # Le khan devenu souverain ------------------------------------------------------------
    KT = "is_landed = yes\nis_alive = yes\n"
    ev(300, ("L'homme à l'encrier", "The Man with the Inkwell"),
       ("Il était secrétaire du roi que j'ai chassé, et il est resté assis à son bureau pendant le pillage, à classer. Je lui demande ce qu'il attend. « Que vous ayez besoin de l'impôt », dit-il. Il parle cinq langues et il a peur des chevaux. Mes cousins trouvent qu'un pays se gouverne à cheval. Il leur répond, sans lever les yeux, qu'un pays se prend à cheval, mais qu'il faut bien descendre un jour, ne serait-ce que pour manger.",
        "He was secretary to the king I drove out, and he stayed at his desk throughout the looting, filing papers. I ask him what he is waiting for. \"For you to need taxes,\" he says. He speaks five languages and is afraid of horses. My cousins hold that a country is governed from the saddle. He answers them, without looking up, that a country is taken from the saddle, but that one has to dismount some day, if only to eat."),
       [
           opt("Donnez-lui de l'encre.", "Give him ink.", cmod("oumma_steppe_vizier_modifier", 40) + legit("medium_legitimacy_gain") + stress(arrogant="minor"), 60),
           opt("Apprenez-lui à monter.", "Teach him to ride.", cmod("oumma_steppe_vizier_modifier", 20) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n", 35),
           opt("Nous n'avons jamais eu besoin d'encre.", "We have never needed ink.", cmod("oumma_steppe_clans_modifier", 30) + "add_dread = medium_dread_gain\n", 25),
       ], left=("root", "thinking"), theme="stewardship", bg="study", trigger=KT)

    ev(301, ("La part des cousins", "The Cousins' Share"),
       ("Chez nous, ce que l'on prend ensemble est à tout le monde. Mes cousins sont venus me le rappeler, un par un, puis tous à la fois. Chacun a déjà choisi sa ville. L'un d'eux a brisé une flèche devant moi, puis il a essayé d'en briser dix ensemble et il n'a pas pu. « Tu vois », a-t-il dit. Je crois que nous n'avons pas vu la même chose.",
        "Among us, what is taken together belongs to everyone. My cousins have come to remind me, one by one, then all at once. Each has already chosen his city. One of them broke an arrow before me, then tried to break ten together, and could not. \"You see,\" he said. I believe we did not see the same thing."),
       [
           opt("Une ville à chacun. Nous sommes une famille.", "A city for each. We are a family.", cmod("oumma_steppe_clans_modifier", 30) + "add_prestige = major_prestige_gain\n" + legit("minor_legitimacy_loss") + stress(generous="-minor", greedy="medium"), 45),
           opt("Un royaume a un roi. Pas dix.", "A kingdom has one king. Not ten.",
               S.duel(301, "b", "martial", "medium_skill_rating", ("Ils baissent la tête. Pas longtemps, mais ils la baissent", "They bow their heads. Not for long, but they bow them", legit("major_legitimacy_gain") + "add_dread = medium_dread_gain\n"), ("L'un d'eux rit, et les autres regardent ailleurs", "One of them laughs, and the others look away", legit("medium_legitimacy_loss") + "add_stress = medium_stress_gain\n")), 45),
           opt("La frontière est à qui la prendra.", "The frontier belongs to whoever takes it.", cmod("oumma_steppe_light_modifier", 10) + "add_prestige = medium_prestige_gain\n", 35),
       ], left=("root", "personality_rational"), theme="family", bg="mpo_tent_interior_mongol", trigger=KT)

    ev(302, ("La chambre aux murs", "The Room with Walls"),
       ("Je n'arrive pas à dormir dans une pièce qui ne bouge pas. J'ai fait planter une tente dans la cour du palais, et mon fils a demandé à garder sa chambre. Il a un lit. Il apprend à lire. Hier, il est tombé de cheval et cela a fait rire les palefreniers, et pas moi. Ma mère disait que l'on n'habite pas un pays avant d'y avoir enterré quelqu'un. Nous l'avons enterrée au printemps, face au sud.",
        "I cannot sleep in a room that does not move. I have had a tent pitched in the palace courtyard, and my son has asked to keep his bedroom. He has a bed. He is learning to read. Yesterday he fell off a horse, and the grooms laughed, and I did not. My mother used to say that you do not live in a country until you have buried someone in it. We buried her in the spring, facing south."),
       [
           opt("Démonter la tente. Garder le feutre.", "Take down the tent. Keep the felt.", legit("medium_legitimacy_gain") + "add_stress = medium_stress_gain\nadd_piety = major_piety_gain\n" + stress(ambitious="-minor"), 45),
           opt("Les étés dehors, les hivers dedans. Le fils aussi.", "Summers outside, winters inside. The son as well.", "add_stress = major_stress_loss\nadd_martial_lifestyle_xp = 750\n" + cmod("oumma_steppe_feigned_modifier", 20), 50),
       ], left=("root", "personality_content"), theme="family", bg="courtyard", trigger=KT)

    ev(310, ("Un nouveau sultan", "A New Sultan"),
       ("Un cavalier apporte une lettre de [khan.GetFirstName], qui était berger et qui est roi. Elle est d'une humilité admirable, rédigée par quelqu'un d'autre. Il a trouvé un pays mal tenu, il l'a ramené à l'obéissance de Dieu et à la mienne, et il demande qu'on lui donne un titre. Il joint vingt mille dinars, pour les pauvres. Mon chambellan a déjà préparé trois formules. Il les a rangées de la moins chère à la plus belle.",
        "A rider brings a letter from [khan.GetFirstName], who was a shepherd and is a king. It is admirably humble, and written by somebody else. He found a country badly kept, he has brought it back to obedience to God and to me, and he asks to be given a title. He encloses twenty thousand dinars, for the poor. My chamberlain has already prepared three formulas. He has arranged them from the cheapest to the finest."),
       [
           opt("« Pilier de la dynastie, roi de l'Orient et de l'Occident. »", "\"Pillar of the Dynasty, King of the East and the West.\"", "add_gold = major_gold_value\n" + like("khan", "grateful", 80) + "hidden_effect = {\n\tscope:khan ?= {\n\t\tadd_prestige = massive_prestige_gain\n\t\tif = {\n\t\t\tlimit = { has_legitimacy = yes }\n\t\t\tadd_legitimacy = major_legitimacy_gain\n\t\t}\n\t}\n}\n" + stress(arrogant="minor"), 55),
           opt("Une robe, un sabre, et beaucoup de conseils.", "A robe, a sword, and a great deal of advice.", "add_gold = medium_gold_value\n" + legit("minor_legitimacy_gain") + like("khan", "respect", 30), 45),
           opt("Rendre l'argent. Je connais l'ancien roi.", "Return the money. I know the old king.", legit("medium_legitimacy_gain") + "add_piety = medium_piety_gain\n" + like("khan", "insult", -50) + stress(just="-medium", greedy="medium"), 25, "ai_value_modifier = { ai_honor = 0.4 }"),
       ], left=("root", "reading"), right=("scope:khan", "obsequious_bow"), theme="crown", bg="throne_room", trigger="scope:khan ?= {\n\tis_alive = yes\n\tis_landed = yes\n}")
    S.heir_hook()


def main():
    scripts()
    events()
    S.write_events("events/oumma_steppe_events.txt")
    write_loc(S.L, NS)
    print("Steppe écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
