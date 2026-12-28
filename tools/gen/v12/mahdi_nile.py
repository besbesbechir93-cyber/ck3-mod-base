"""Récit du Mahdi, actes ajoutés (0.15.0) : le frère qui doute, les décisions du calife, la route de l'Égypte,
Jawhar, la fondation du Caire et ses suites. Appelé par gen_mahdi_story.py.

Sources des scènes : l'adieu à Jawhar (février 969), l'aman de Fustat, le prêche de juillet 969, al-Azhar (970),
la tranchée d'Ayn Shams (971), les cercueils des ancêtres et l'entrée au Caire (973), Ziri et Buluggin.
L'anecdote de l'épée et de l'or, et celle du corbeau sur la corde, sont des légendes et sont racontées comme telles.
"""
from mahdi_common import F, GT, M, MIS, N, O, army, cmod, flagged, has, once, ref, setv
from story_lib import block, can_pay, decision, ind, later, legit, like, log, mods_file, opt, pay, poor, stress

NS = "oumma_mahdi"
JAW = ref("jawhar")
BRO = ref("brother")
WAR = GT + flagged("nile_war")
EGY = GT + "scope:story.var:phase = 4\n"
BAGHDAD = "title:d_sunni.holder ?= {\n\tis_alive = yes\n\tis_landed = yes\n}\n"
FOE = ("random_character_war = {\n\tlimit = { using_cb = oumma_mahdi_egypt_war }\n"
       "\tprimary_defender = { save_scope_as = egypt }\n}\n")


def scripts():
    rows = (
        ("oumma_mahdi_arsenal_modifier", "martial_positive", "embarkation_cost_mult = -0.5\nnaval_movement_speed_mult = 0.25\nmonthly_prestige = 0.3",
         "L'arsenal dans la falaise", "The Arsenal in the Cliff", "Deux cents galères dorment au sec, sous une voûte de roche.", "Two hundred galleys sleep dry beneath a vault of rock."),
        ("oumma_mahdi_zawila_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nenemy_hostile_scheme_success_chance_add = -10",
         "Les boutiques et les lits", "Shops and Beds", "Le jour, les marchands sont séparés de leurs familles. La nuit, de leurs marchandises.", "By day, the merchants are kept from their families. By night, from their goods."),
        ("oumma_mahdi_nile_desert_modifier", "martial_negative", "defender_advantage = -5\nlevy_reinforcement_rate = -0.25",
         "Fustat négocie", "Fustat Is Negotiating", "Les notables du Nil ont lu la lettre d'aman, et la trouvent bien écrite.", "The notables of the Nile have read the letter of safe conduct, and find it well written."),
        ("oumma_mahdi_nile_road_modifier", "martial_positive", "attacker_advantage = 6\nsupply_duration = 0.5",
         "Des puits tous les deux jours", "Wells Every Two Days", "On a creusé pendant deux ans pour marcher quatre mois.", "Two years of digging, for four months of marching."),
        ("oumma_mahdi_cairo_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.3\nprosperity_growth_factor = 0.4\npopular_opinion_add = 10",
         "La Victorieuse", "The Victorious", "Une ville close pour un calife, des palais face à face, et au milieu une esplanade pour dix mille soldats.", "A walled city for one caliph, palaces facing one another, and between them a square for ten thousand soldiers."),
        ("oumma_mahdi_azhar_modifier", "learning_positive", "learning = 2\nmonthly_piety_gain_mult = 0.2\nmonthly_learning_lifestyle_xp_gain_mult = 0.15",
         "Al-Azhar", "Al-Azhar", "Trente-cinq juristes y sont logés, nourris et vêtus, et une mule attend chacun d'eux.", "Thirty-five jurists are housed, fed and clothed there, and a mule waits for each of them."),
        ("oumma_mahdi_grain_modifier", "stewardship_positive", "general_opinion = 5\ndomain_tax_mult = -0.05",
         "Le prix du pain", "The Price of Bread", "Un seul marché, une seule balance, et un homme à vous derrière chaque sac.", "One market, one scale, and a man of yours behind every sack."),
        ("oumma_mahdi_turks_modifier", "martial_positive", "knight_effectiveness_mult = 0.25\nmen_at_arms_maintenance = 0.15\nlevy_size = 0.1",
         "Kutama à droite, Turcs à gauche", "Kutama to the Right, Turks to the Left", "Ils paradent sur la même esplanade et ne se saluent pas.", "They parade on the same square, and do not greet each other."),
        ("oumma_mahdi_nile_golden_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.15\nmonthly_legitimacy_add = 0.5\ndomain_tax_mult = 0.1\ndifferent_faith_opinion = 10",
         "Le calife du Nil", "The Caliph of the Nile", "Un calife ismaélien, des vizirs juifs, des scribes coptes, des juges malikites, et le Nil pour tous.", "An Ismaili caliph, Jewish viziers, Coptic scribes, Maliki judges, and the Nile for all of them."),
    )
    M.put("common/modifiers/oumma_mahdi_nile_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        M.text(k, fr, en)
        M.text(k + "_desc", dfr, den)

    M.put("common/script_values/oumma_mahdi_nile_values.txt", """
# scope:defender = maître de l'Égypte, scope:story = récit de l'attaquant. La préparation fait l'armée de Jawhar.
oumma_mahdi_nile_levies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.oumma_rival_opposition_value
	}
	if = {
		limit = { exists = scope:story }
		multiply = {
			value = scope:story.var:nile
			divide = 100
		}
	}
	min = 4000
	max = 14000
	# Les expéditions de 914, 919 et 935 ont échoué. Celle de 969 trouve une Égypte affamée et sans maître.
	if = {
		limit = { current_date >= 955.1.1 }
		add = 4000
	}
	round = yes
}

oumma_mahdi_nile_companies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.oumma_rival_opposition_value
	}
	divide = 900
	min = 4
	max = 12
	round = yes
}

# scope = souverain fatimide. Ses forces et l'armée promise, pour que l'IA ne marche pas à sa perte.
oumma_mahdi_nile_hope = {
	value = max_military_strength
	add = {
		value = title:c_cairo.holder.top_liege.max_military_strength
		multiply = 0.7
		min = 4000
		max = 14000
	}
	if = {
		limit = { current_date >= 955.1.1 }
		add = 4000
	}
	# Le maître lointain de l'Égypte n'envoie jamais tout ce qu'il a.
	multiply = 1.5
}

# scope = récit. Ce qu'il reste d'une promesse au bord du Nil.
oumma_mahdi_final_value = {
	value = var:fervor
	add = var:order
}
""")
    M.put("common/scripted_triggers/oumma_mahdi_nile_triggers.txt", """
# scope = souverain fatimide. L'Égypte appartient à un autre.
oumma_mahdi_egypt_foreign_trigger = {
	exists = title:c_cairo.holder
	title:c_cairo.holder.top_liege != root.top_liege
}
""")
    M.put("common/scripted_effects/oumma_mahdi_nile_effects.txt", """
# scope = souverain fatimide. Jawhar, esclave slave devenu scribe, puis général.
oumma_mahdi_create_jawhar_effect = {
	if = {
		limit = { NOT = { scope:story.var:jawhar ?= { is_alive = yes } } }
		create_character = {
			name = oumma_person_jawhar_al_siqilli
			age = { 34 44 }
			gender_female_chance = 0
			faith = root.faith
			rite = root.rite
			culture = culture:croatian
			dynasty = none
			employer = root
			trait = education_martial_4
			trait = patient
			trait = diligent
			trait = just
			trait = logistician
			random_traits = no
			save_scope_as = jawhar
		}
		scope:jawhar = {
			add_martial_skill = 6
			add_stewardship_skill = 6
		}
		scope:story = { set_variable = { name = jawhar value = scope:jawhar } }
	}
}

# scope = souverain fatimide. Le frère du prêcheur : celui que Kairouan a tenu en prison, ou un inconnu du même nom.
oumma_mahdi_find_brother_effect = {
	if = {
		limit = {
			NOT = { scope:story.var:brother ?= { is_alive = yes } }
			global_var:oumma_dawa_brother ?= {
				is_alive = yes
				is_ruler = no
			}
		}
		global_var:oumma_dawa_brother = {
			save_scope_as = brother
			if = {
				limit = { is_imprisoned = yes }
				release_from_prison = yes
			}
		}
		add_courtier = scope:brother
		scope:story = { set_variable = { name = brother value = scope:brother } }
	}
	else_if = {
		limit = { NOT = { scope:story.var:brother ?= { is_alive = yes } } }
		create_character = {
			name = oumma_person_abu_al_abbas_muhammad
			age = { 48 56 }
			gender_female_chance = 0
			faith = root.faith
			rite = root.rite
			culture = culture:yemeni
			dynasty = none
			employer = root
			trait = education_learning_4
			trait = gregarious
			trait = arrogant
			trait = impatient
			random_traits = no
			save_scope_as = brother
		}
		scope:story = { set_variable = { name = brother value = scope:brother } }
	}
}

# scope = souverain fatimide. L'armée de Jawhar part pour le Nil.
oumma_mahdi_egypt_march_effect = {
	custom_tooltip = oumma_mahdi_egypt_march_tt
	hidden_effect = {
		title:c_cairo.holder.top_liege = { save_scope_as = defender }
		scope:story = {
			set_variable = { name = nile_war value = yes }
			set_variable = { name = nile_war_begins value = yes days = 40 }
			set_variable = { name = nile_tried value = yes days = 2920 }
		}
		start_war = {
			cb = oumma_mahdi_egypt_war
			target = scope:defender
			target_title = title:k_egypt
		}
		spawn_army = {
			name = oumma_mahdi_nile_army
			levies = oumma_mahdi_nile_levies
			men_at_arms = { type = mubarizun stacks = oumma_mahdi_nile_companies }
			men_at_arms = { type = light_horsemen stacks = oumma_mahdi_nile_companies }
			men_at_arms = { type = camel_rider stacks = 3 }
			men_at_arms = { type = onager stacks = 3 }
			location = title:c_barqa.title_province
			uses_supply = no
			inheritable = yes
			save_scope_as = nile_army
		}
		if = {
			limit = {
				scope:story.var:jawhar ?= {
					is_alive = yes
					is_imprisoned = no
					is_courtier_of = root
				}
			}
			scope:nile_army ?= { assign_commander = scope:story.var:jawhar }
		}
		""" + ind(log("nile_march", "|who=[THIS.Char.GetLogName]"), 2).strip() + """
	}
}

# scope = récit. L'Égypte est prise : les bords du Nil deviennent son théâtre.
oumma_mahdi_enter_egypt_effect = {
	save_scope_as = story
	remove_variable = nile_war
	set_variable = { name = phase value = 4 }
	set_variable = { name = beats value = 0 }
	story_owner = { trigger_event = { id = oumma_mahdi.0520 days = 10 } }
}

# scope = souverain fatimide. La cour s'installe au bord du Nil, et le récit avec elle.
oumma_mahdi_move_to_cairo_effect = {
	save_scope_as = founder
	scope:story = { set_variable = { name = seat value = title:k_egypt } }
	if = {
		limit = { has_title = title:k_egypt }
		if = {
			limit = { highest_held_title_tier = tier_kingdom }
			set_primary_title_to = title:k_egypt
		}
	}
	if = {
		limit = { has_title = title:c_cairo }
		set_realm_capital = title:c_cairo
	}
	title:c_cairo = {
		add_county_modifier = { modifier = oumma_mahdi_cairo_modifier }
		change_prosperity_level = 4
	}
}

# scope = souverain fatimide. L'Ifriqiya va au fils de Ziri, vice-roi. Un empereur le garde pour vassal ;
# un roi ne peut pas avoir un roi pour vassal : Buluggin règne alors seul, en ami.
oumma_mahdi_leave_africa_effect = {
	save_scope_as = giver
	create_character = {
		name = Buluggin
		age = { 32 40 }
		gender_female_chance = 0
		faith = root.faith
		rite = root.rite
		culture = culture:baranis
		dynasty = none
		location = title:c_kairwan.title_province
		trait = education_martial_4
		trait = brave
		trait = ambitious
		random_traits = yes
		save_scope_as = viceroy
	}
	# Reuse the historical Zirid house from the base-game Buluggin.
	character:20932.house ?= {
		save_temporary_scope_as = oumma_zirid_house
		scope:viceroy = { set_house = scope:oumma_zirid_house }
	}
	create_title_and_vassal_change = {
		type = granted
		save_scope_as = change
		add_claim_on_loss = no
	}
	if = {
		limit = { has_title = title:c_kairwan }
		title:c_kairwan = {
			change_title_holder = { holder = scope:viceroy change = scope:change take_baronies = yes }
		}
	}
	else_if = {
		limit = { has_title = title:c_mahdiya }
		title:c_mahdiya = {
			change_title_holder = { holder = scope:viceroy change = scope:change take_baronies = yes }
		}
	}
	title:k_africa = {
		change_title_holder = { holder = scope:viceroy change = scope:change }
	}
	every_vassal = {
		limit = {
			this != scope:viceroy
			highest_held_title_tier < tier_kingdom
			highest_held_title_tier >= tier_county
			capital_county.kingdom ?= title:k_africa
		}
		change_liege = { liege = scope:viceroy change = scope:change }
	}
	if = {
		limit = { highest_held_title_tier >= tier_empire }
		scope:viceroy = { change_liege = { liege = scope:giver change = scope:change } }
	}
	else = {
		scope:viceroy = { becomes_independent = { change = scope:change } }
	}
	resolve_title_and_vassal_change = scope:change
	scope:viceroy = {
		if = {
			limit = {
				is_landed = yes
				NOT = { government_has_flag = government_is_clan }
			}
			change_government = clan_government
		}
		add_opinion = { target = scope:giver modifier = grateful_opinion opinion = 80 }
	}
	add_truce_both_ways = {
		character = scope:viceroy
		days = 7300
		name = oumma_mahdi_viceroy_truce
	}
}

# scope = province du Caire. Le grand district d'al-Azhar, comme la décision du jeu.
oumma_mahdi_azhar_effect = {
	if = {
		limit = {
			has_special_district_slot = no
			NOT = { exists = var:university }
		}
		add_special_district_slot = al_azhar_university_district
		set_variable = { name = university value = yes }
	}
}

# scope = souverain fatimide.
oumma_mahdi_end_story_effect = {
	random_owned_story = {
		limit = { story_type = oumma_story_mahdi }
		end_story = yes
	}
}

# scope = récit. La révolte de l'Homme à l'âne est finie, le royaume est debout, la route de l'Est est libre.
oumma_mahdi_after_donkey_effect = {
	remove_variable = donkey_war
	set_variable = { name = donkey value = 2 }
	set_variable = { name = phase value = 3 }
	set_variable = { name = beats value = 0 }
	change_variable = { name = order add = 15 }
	change_variable = { name = nile add = 10 }
	clamp_variable = { name = order min = 0 max = 100 }
	clamp_variable = { name = nile min = 0 max = 100 }
}
""")
    for k, fr, en in (
        ("oumma_mahdi_nile_label", "Route de l'Égypte", "Road to Egypt"),
        ("oumma_mahdi_nile_label_tt", "Puits, or, lettres et promesses. À 60, vous pouvez marcher sur le Nil. Plus elle est haute, plus l'armée est grande.",
         "Wells, gold, letters and promises. At 60, you can march on the Nile. The higher it is, the larger the army."),
        ("oumma_mahdi_nile_army", "Armée de l'Égypte", "Army of Egypt"),
        ("oumma_mahdi_viceroy_truce", "Trêve avec le vice-roi de Kairouan", "Truce With the Viceroy of Kairouan"),
        ("oumma_mahdi_egypt_march_tt", "#V L'armée part pour l'Égypte#!, contre [GetTitleByKey('c_cairo').GetHolder.GetTopLiege.GetShortUIName]. Votre préparation décide de sa taille.",
         "#V The army leaves for Egypt#!, against [GetTitleByKey('c_cairo').GetHolder.GetTopLiege.GetShortUIName]. Your preparation decides its size."),
    ):
        M.text(k, fr, en)

    story = "random_owned_story = {\n\tlimit = { story_type = oumma_story_mahdi }\n\tsave_scope_as = story\n}\n"
    calm = "NOT = { has_variable = donkey_war }\n\tNOT = { has_variable = nile_war }"
    has_story = "any_owned_story = {{\n\tstory_type = oumma_story_mahdi\n\t{}\n}}\n"
    dec = decision(
        M, "oumma_mahdi_works_decision", ("Bâtir pour la maison du Mahdi", "Build for the House of the Mahdi"),
        ("Un prophète laisse des paroles. Un roi laisse des murs, des bassins et des navires, et c'est à cela qu'on le reconnaît.",
         "A prophet leaves words. A king leaves walls, basins and ships, and that is how one can tell them apart."),
        ("Lancer un grand chantier.", "Begin a great work."), ("Voir les plans", "See the Plans"),
        has_story.format(calm), story + "trigger_event = oumma_mahdi.0230\n", years=4, ai=50, picture="ep3_decision_city")
    dec += "\n" + decision(
        M, "oumma_mahdi_sermon_decision", ("Monter en chaire", "Climb Into the Pulpit"),
        ("Le vendredi, tous écoutent, même ceux qui font semblant de tousser. Encore faut-il savoir à qui je parle.",
         "On Friday everyone listens, even those who pretend to cough. But I must first know whom I am speaking to."),
        ("Parler aux Kutama, aux villes ou à l'Orient.", "Speak to the Kutama, to the cities, or to the East."), ("Préparer le prêche", "Prepare the Sermon"),
        has_story.format(calm), story + "trigger_event = oumma_mahdi.0240\n", years=3, ai=60, picture="decision_major_religion")
    dec += "\n" + decision(
        M, "oumma_mahdi_nile_decision", ("Préparer la route de l'Égypte", "Prepare the Road to Egypt"),
        ("Trente étapes de désert séparent deux mondes. On ne les franchit pas avec du courage, mais avec des puits, de l'orge et des lettres.",
         "Thirty marches of desert lie between two worlds. They are not crossed with courage, but with wells, barley and letters."),
        ("Augmenter la jauge « Route de l'Égypte ».", "Raise the Road to Egypt gauge."), ("Préparer", "Prepare"),
        has_story.format(calm + "\n\tvar:phase >= 2\n\tvar:phase < 4") + "oumma_mahdi_egypt_foreign_trigger = yes\n", story + "trigger_event = oumma_mahdi.0500\n",
        years=1, ai=70, picture="decision_recruitment")
    dec += "\n" + decision(
        M, "oumma_mahdi_march_decision", ("Marcher sur l'Égypte", "March on Egypt"),
        ("Tout est prêt, dit-on, et l'on ne sait jamais ce que ce mot oublie. D'autres ont essayé avant nous. Le Nil les a regardés repartir.",
         "Everything is ready, they say, and one never knows what that word leaves out. Others have tried before us. The Nile watched them leave."),
        ("Lancer la conquête de l'Égypte.", "Launch the conquest of Egypt."), ("Donner l'ordre", "Give the Order"),
        has_story.format(calm + "\n\tvar:phase >= 2\n\tvar:phase < 4\n\tvar:nile >= 40") + "oumma_mahdi_egypt_foreign_trigger = yes\n",
        story + "trigger_event = oumma_mahdi.0510\n",
        valid=("is_independent_ruler = yes\nis_at_war = no\n"
               "custom_tooltip = {\n\ttext = oumma_mahdi_nile_ready_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_mahdi\n\t\tvar:nile >= 60\n\t}\n}\n"
               "custom_tooltip = {\n\ttext = oumma_mahdi_nile_retry_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_mahdi\n\t\tNOT = { has_variable = nile_tried }\n\t}\n}\n"
               "NOT = { has_truce = title:c_cairo.holder.top_liege }\n"),
        years=1, ai=100, ai_mods="modifier = {\n\tfactor = 0\n\toumma_mahdi_nile_hope < title:c_cairo.holder.top_liege.oumma_rival_opposition_value\n}", picture="decision_siege_warfare")
    M.put("common/decisions/oumma_mahdi_decisions.txt", "\n" + dec)
    M.text("oumma_mahdi_nile_ready_tt", "La route de l'Égypte atteint 60", "The Road to Egypt has reached 60")
    M.text("oumma_mahdi_nile_retry_tt", "Huit ans ont passé depuis la dernière expédition", "Eight years have passed since the last expedition")
    casus()

    M.put("common/on_action/oumma_mahdi_nile_on_actions.txt", """
oumma_mahdi_nile_events = {
	random_events = {
		100 = 0
		100 = oumma_mahdi.0501
		100 = oumma_mahdi.0503
		100 = oumma_mahdi.0504
		100 = oumma_mahdi.0505
		100 = oumma_mahdi.0507
		80 = oumma_mahdi.0502
		80 = oumma_mahdi.0217
		60 = oumma_mahdi.0214
		60 = oumma_mahdi.0215
		60 = oumma_mahdi.0216
		60 = oumma_mahdi.0213
	}
}

oumma_mahdi_nile_war_events = {
	random_events = {
		120 = oumma_mahdi.0512
		100 = oumma_mahdi.0513
		100 = oumma_mahdi.0514
		50 = 0
	}
}

oumma_mahdi_cairo_events = {
	random_events = {
		50 = 0
		120 = oumma_mahdi.0524
		100 = oumma_mahdi.0525
		100 = oumma_mahdi.0526
		120 = oumma_mahdi.0527
		100 = oumma_mahdi.0528
		50 = oumma_mahdi.0214
		50 = oumma_mahdi.0216
	}
}
""")


def casus():
    lg = lambda e, x: ind(log(e, x), 3).strip()  # noqa: E731
    M.put("common/casus_belli_types/oumma_mahdi_egypt_casus_belli.txt", """
# La conquête de l'Égypte. Modèle : oumma_rival_mahdi_war (prise d'un royaume de droit).
oumma_mahdi_egypt_war = {
	icon = invasion
	group = event
	ai = no
	combine_into_one = yes
	target_titles = all
	target_title_tier = kingdom
	target_de_jure_regions_above = yes
	ignore_effect = change_title_holder
	use_de_jure_wargoal_only = yes

	allowed_for_character = { always = yes }
	allowed_against_character = { always = yes }
	valid_to_start = { always = no }

	max_attacker_score_from_battles = 75
	max_defender_score_from_battles = 75
	max_attacker_score_from_occupation = 150
	max_defender_score_from_occupation = 150
	defender_ticking_warscore_delay = { months = 24 }

	should_invalidate = {
		NOT = {
			title:c_cairo.holder ?= { target_is_same_character_or_above = scope:defender }
		}
	}
	on_invalidated_desc = msg_invasion_war_invalidated_message

	on_declaration = { on_declared_war = yes }

	on_victory_desc = oumma_mahdi_egypt_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		custom_tooltip = oumma_mahdi_egypt_war_victory_tt
		hidden_effect = {
			create_title_and_vassal_change = {
				type = conquest
				save_scope_as = change
				add_claim_on_loss = yes
			}
			setup_invasion_cb = {
				titles = target_titles
				attacker = scope:attacker
				defender = scope:defender
				change = scope:change
				take_occupied = no
			}
			resolve_title_and_vassal_change = scope:change
			create_title_and_vassal_change = {
				type = conquest
				save_scope_as = spoils
				add_claim_on_loss = yes
			}
			if = {
				limit = {
					NOT = { title:c_cairo.holder ?= scope:attacker }
					title:c_cairo.holder ?= {
						OR = {
							target_is_same_character_or_above = scope:defender
							target_is_liege_or_above = scope:attacker
						}
					}
				}
				title:c_cairo = {
					change_title_holder = { holder = scope:attacker change = scope:spoils take_baronies = yes }
				}
			}
			if = {
				limit = {
					NOT = { title:k_egypt.holder ?= scope:attacker }
					OR = {
						NOT = { exists = title:k_egypt.holder }
						title:k_egypt.holder ?= { target_is_same_character_or_above = scope:defender }
					}
				}
				title:k_egypt = {
					change_title_holder = { holder = scope:attacker change = scope:spoils }
				}
			}
			resolve_title_and_vassal_change = scope:spoils
			scope:attacker = {
				random_owned_story = {
					limit = { story_type = oumma_story_mahdi }
					oumma_mahdi_enter_egypt_effect = yes
				}
			}
			title:d_sunni.holder ?= {
				if = {
					limit = {
						is_landed = yes
						this != scope:attacker
					}
					trigger_event = { id = oumma_mahdi.0540 days = 40 }
				}
			}
			""" + lg("nile_war", "|won_by=fatimids") + """
		}
	}

	on_white_peace_desc = oumma_mahdi_egypt_war_white_peace_desc
	on_white_peace = {
		scope:attacker = {
			add_prestige = medium_prestige_loss
			trigger_event = { id = oumma_mahdi.0521 days = 5 }
		}
	}

	on_defeat_desc = oumma_mahdi_egypt_war_defeat_desc
	on_defeat = {
		on_defeat_effect = yes
		scope:attacker = {
			add_prestige = major_prestige_loss
			pay_short_term_gold_reparations_effect = { GOLD_VALUE = 2 }
			trigger_event = { id = oumma_mahdi.0521 days = 5 }
		}
		scope:defender = { add_prestige = major_prestige_gain }
		hidden_effect = {
			""" + lg("nile_war", "|won_by=egypt") + """
		}
	}

	transfer_behavior = transfer
	on_primary_attacker_death = inherit
	on_primary_defender_death = inherit
	attacker_allies_inherit = yes
	defender_allies_inherit = yes

	war_name = "OUMMA_MAHDI_EGYPT_WAR_NAME"
	war_name_base = "OUMMA_MAHDI_EGYPT_WAR_NAME"
	cb_name = "OUMMA_MAHDI_EGYPT_WAR_NAME"
	interface_priority = 80
	attacker_wargoal_percentage = 0.8
}
""")
    for k, fr, en in (
        ("oumma_mahdi_egypt_war", "Conquête fatimide de l'Égypte", "Fatimid Conquest of Egypt"),
        ("OUMMA_MAHDI_EGYPT_WAR_NAME", "$oumma_mahdi_egypt_war$", "$oumma_mahdi_egypt_war$"),
        ("oumma_mahdi_egypt_war_victory_desc", "La maison du Mahdi prend l'Égypte.", "The house of the Mahdi takes Egypt."),
        ("oumma_mahdi_egypt_war_victory_tt", "[attacker.GetShortUIName|U] prend [GetTitleByKey('c_cairo').GetName], [GetTitleByKey('k_egypt').GetName] et les terres de [defender.GetShortUIName] qui en dépendent", "[attacker.GetShortUIName|U] takes [GetTitleByKey('c_cairo').GetName], [GetTitleByKey('k_egypt').GetName] and the lands of [defender.GetShortUIName] that belong to it"),
        ("oumma_mahdi_egypt_war_white_peace_desc", "L'armée reprend le chemin du désert.", "The army takes the desert road home."),
        ("oumma_mahdi_egypt_war_defeat_desc", "L'expédition échoue sur le Nil.", "The expedition fails on the Nile."),
    ):
        M.text(k, fr, en)


def events():
    ev = M.ev
    # Le frère et l'héritier -------------------------------------------------------
    ev(120, ("Le frère qui parle trop", "The Brother Who Talks Too Much"),
       ("[missionary.GetFirstName|U] se tait et son frère parle. [brother.GetFirstName] a tenu tête aux juristes de Kairouan pendant des semaines ; aujourd'hui il s'ennuie, et un savant qui s'ennuie est une torche dans une grange. « Tu avais tout, dit-il à son frère, et tu as donné. Maintenant, un inconnu te fait attendre dans l'antichambre. » Il l'a dit à table, devant moi, avec un sourire de famille.",
        "[missionary.GetFirstName|U] keeps silent, and his brother talks. [brother.GetFirstName] held his own against the jurists of Kairouan for weeks; now he is bored, and a bored scholar is a torch in a barn. \"You had everything,\" he tells his brother, \"and you gave it away. Now a stranger keeps you waiting in the antechamber.\" He said it at table, in front of me, with a family smile."),
       [
           opt("Lui confier les juges de Kairouan. Qu'il parle, et qu'on le paie.", "Entrust him with the judges of Kairouan. Let him talk, and be paid for it.",
               pay("minor") + M.duel(120, "a", "diplomacy", "scope:brother",
                      ("Il se découvre une passion pour les règlements", "He discovers a passion for regulations", O(10) + setv("brother_tamed")),
                      ("Il prend la charge, et garde sa langue", "He takes the office, and keeps his tongue", F(-10))), 50, "", can_pay("minor")),
           opt("Répondre à table, avec le même sourire.", "Answer at table, with the same smile.",
               M.duel(120, "b", "learning", "scope:brother",
                      ("Les Kutama rient, et c'est de lui", "The Kutama laugh, and it is at him", F(15) + "add_prestige = medium_prestige_gain\n"),
                      ("Les Kutama ne rient pas", "The Kutama do not laugh", F(-15))), 40),
           opt("Le renvoyer au Yémen, sans son frère.", "Send him back to Yemen, without his brother.", F(-10) + like("missionary", "insult", -30) + setv("brother_tamed") + "scope:brother = { move_to_pool = yes }\n", 30),
       ], left=("root", "disapproval"), right=("scope:brother", "personality_cynical"), low=("scope:missionary", None), theme="intrigue", bg="feast",
       trigger=GT + has("missionary"), immediate=MIS + "oumma_mahdi_find_brother_effect = yes\n", once=True)

    ev(121, ("Ce que l'on dit la nuit", "What Is Said at Night"),
       ("Un des Kutama n'a pas pu dormir et m'a tout raconté. [brother.GetFirstName] fait le tour des tentes. Il demande si l'imam attendu n'aurait pas su, sans qu'on le lui dise, que leur chèvre était malade ou que leur fille mentait. Il ne m'accuse de rien. Il pose des questions, comme on les lui posait en prison. Et chaque soir, en partant, il ajoute : « Mon frère l'a cru. Mon frère peut se tromper. »",
        "One of the Kutama could not sleep, and told me everything. [brother.GetFirstName] makes the rounds of the tents. He asks whether the awaited imam would not have known, without being told, that their goat was ill or their daughter was lying. He accuses me of nothing. He asks questions, the way they were put to him in prison. And every evening, as he leaves, he adds: \"My brother believed him. My brother can be wrong.\""),
       [
           opt("Sortir la nuit, et m'asseoir avec eux avant qu'il n'arrive.", "Go out by night, and sit with them before he comes.",
               M.duel(121, "a", "diplomacy", "scope:brother",
                      ("Il trouve la tente pleine, et sa place prise", "He finds the tent full, and his place taken", F(25) + "add_prestige = medium_prestige_gain\n"),
                      ("On vous demande des nouvelles de la chèvre", "They ask you for news of the goat", F(-15) + "add_stress = medium_stress_gain\n")), 45),
           opt("Son frère doit choisir. Ce soir.", "His brother must choose. Tonight.",
               M.duel(121, "b", "intrigue", "scope:missionary",
                      ("[missionary.GetFirstName|U] conduit lui-même son frère au navire", "[missionary.GetFirstName|U] walks his brother to the ship himself", F(10) + setv("missionary_loyal") + "scope:brother = { move_to_pool = yes }\n"),
                      ("[missionary.GetFirstName|U] choisit son frère", "[missionary.GetFirstName|U] chooses his brother", F(-15) + later(104, NS, "{ 30 90 }"))), 40),
           opt("Le laisser parler. Et noter qui l'écoute.", "Let him talk. And write down who listens.", F(-10) + "add_intrigue_lifestyle_xp = 1000\n" + "add_dread = minor_dread_gain\n" + stress(paranoid="-minor"), 30),
       ], left=("root", "paranoia"), right=("scope:brother", "storyteller"), theme="intrigue", bg="army_camp",
       trigger=GT + has("missionary") + has("brother") + "scope:story = { NOT = { has_variable = brother_tamed } }\n", immediate=MIS + BRO, once=True)

    ev(122, ("L'héritier que personne n'a présenté", "The Heir Nobody Introduced"),
       ("Aux cérémonies, [heir.GetFirstName] se tient à ma droite, sous un parasol, et l'on chuchote. J'ai fait frapper son nom sur l'étoffe des bannières sans rien expliquer. Certains en concluent que le vrai Mahdi, c'est lui. D'autres, que ce n'est pas mon enfant, mais celui d'un maître que je servais. Une vie entière à cacher sa famille apprend à très mal la montrer.",
        "At ceremonies, [heir.GetFirstName] stands at my right, beneath a parasol, and people whisper. I had that name woven into the banners without a word of explanation. Some conclude that there stands the true Mahdi. Others, that this is no child of mine, but of a master I once served. A lifetime spent hiding one's family teaches one to show it very badly."),
       [
           opt("Le dire en chaire : mon sang, mon nom, mon successeur.", "Say it from the pulpit: my blood, my name, my successor.", O(15) + F(5) + legit("medium_legitimacy_gain") + "scope:heir ?= { add_prestige = major_prestige_gain }\n", 50),
           opt("Donner une armée à [heir.GetFirstName]. Les armées expliquent tout.", "Give [heir.GetFirstName] an army. Armies explain everything.", pay("medium") + F(20) + "scope:heir ?= {\n\tadd_martial_skill = 3\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n}\n", 45, poor("medium"), can_pay("medium")),
           opt("Laisser chuchoter. Un secret de plus nous protège.", "Let them whisper. One more secret protects us.", F(10) + O(-10) + stress(deceitful="-minor", honest="medium"), 30),
       ], left=("root", "thinking"), right=("scope:heir", "personality_honorable"), theme="family", bg="temple",
       trigger=GT + "primary_heir ?= {\n\tis_alive = yes\n\tis_adult = yes\n\tis_child_of = root\n}\n", immediate="primary_heir = { save_scope_as = heir }\n", once=True)

    ev(217, ("Le grand navire de Cordoue", "The Great Ship of Córdoba"),
       ("Il était si haut que nos marins l'ont pris pour une tour. C'était un marchand de Cordoue, sur la route d'Alexandrie, et il a croisé un petit bateau à nous qui venait de Sicile avec une lettre pour moi. Les Andalous ont pris la lettre, les rames et les cartes, pour que le messager ne puisse prévenir personne. Il est rentré quand même, à la voile, furieux, et il m'a récité la lettre par cœur.",
        "It was so tall that our sailors took it for a tower. It was a merchant ship from Córdoba, bound for Alexandria, and it crossed a small boat of ours coming from Sicily with a letter for me. The Andalusians took the letter, the oars and the charts, so that the messenger could warn nobody. He came home all the same, under sail, furious, and recited the letter to me by heart."),
       [
           opt("Qu'on aille le chercher dans le port d'Almería, avec le port.", "Go and fetch it from the harbor of Almería, along with the harbor.",
               pay("medium") + M.duel(217, "a", "martial", "decent_skill_rating",
                      ("Le navire et la moitié de l'arsenal brûlent", "The ship burns, and half the arsenal with it", F(20) + "add_prestige = major_prestige_gain\nadd_gold = medium_gold_value\n" + M.tip("almeria", "Córdoba apprend la perte de sa flotte.", "Córdoba learns of the loss of its fleet.", "title:c_cordoba.holder.top_liege ?= { trigger_event = { id = oumma_mahdi.0220 days = 30 } }\n")),
                      ("Une tempête, puis des excuses", "A storm, and then excuses", F(-5) + "add_prestige = minor_prestige_loss\n")), 45, poor("medium"), can_pay("medium")),
           opt("Rendez-moi la lettre, et l'on n'en parle plus.", "Give back the letter, and no more will be said.", O(10) + "title:c_cordoba.holder.top_liege ?= { add_opinion = { target = root modifier = pleased_opinion opinion = 25 } }\n", 40),
           opt("Donner au messager un navire à lui.", "Give the messenger a ship of his own.", pay("minor") + F(5) + "add_prestige = minor_prestige_gain\n", 35, "", can_pay("minor")),
       ], left=("root", "anger"), theme="war", bg="docks",
       trigger=GT + "current_date >= 930.1.1\nscope:story.var:mahdia >= 1\ntitle:c_almeria.holder.top_liege ?= title:c_cordoba.holder.top_liege\ntitle:c_cordoba.holder.top_liege ?= {\n\tthis != root\n\toumma_is_muslim_trigger = yes\n}\n", once=True)

    ev(220, ("La nuit d'Almería", "The Night of Almería"),
       ("Le gouverneur d'Almería est venu lui-même, la barbe roussie. Des galères sans lanterne, venues d'Ifriqiya. Elles ont brûlé tout ce qui flottait, puis les entrepôts, puis sont reparties en ordre, comme des gens qui ont fini leur travail. Mon grand navire est au fond du port. Il paraît que tout cela, c'est pour une lettre.",
        "The governor of Almería came in person, his beard singed. Galleys without lanterns, out of Ifriqiya. They burned everything that floated, then the warehouses, then left in good order, like people who have finished their work. My great ship lies at the bottom of the harbor. It seems that all of this was about a letter."),
       [
           opt("Soixante-dix navires. Nous brûlerons les leurs.", "Seventy ships. We will burn theirs.",
               pay("medium") + M.duel(220, "a", "martial", "decent_skill_rating",
                      ("Leurs côtes fument tout l'été", "Their coasts smoke all summer long", "add_prestige = major_prestige_gain\nadd_gold = minor_gold_value\n"),
                      ("Leurs guetteurs vous attendaient", "Their lookouts were expecting you", "add_prestige = medium_prestige_loss\n"))
               + "title:d_shiite.holder ?= { add_opinion = { target = root modifier = angry_opinion opinion = -40 } }\n", 50, poor("medium"), can_pay("medium")),
           opt("Qu'on maudisse leur calife dans chaque mosquée, tous les vendredis.", "Have their caliph cursed in every mosque, every Friday.", "add_piety = medium_piety_gain\n" + legit("minor_legitimacy_gain")
               + "random_owned_story = {\n\tlimit = { story_type = oumma_story_cordoba }\n\tchange_variable = { name = fuqaha add = 10 }\n\tclamp_variable = { name = fuqaha min = 0 max = 100 }\n}\n", 45),
           opt("Qui a eu l'idée de prendre cette lettre ?", "Whose idea was it to take that letter?", "add_prestige = minor_prestige_loss\nadd_stress = minor_stress_gain\n", 20),
       ], left=("root", "shock"), theme="disaster", bg="burning_building", trigger="is_landed = yes\noumma_is_muslim_trigger = yes")

    # Chantiers et prêches -----------------------------------------------------------
    t1, m1 = once("w_arsenal")
    t2, m2 = once("w_zawila")
    t3, m3 = once("w_cisterns")
    ev(230, ("Trois rouleaux sur la table", "Three Scrolls on the Table"),
       ("L'architecte en a apporté trois et n'a pas dit lequel il préfère, ce qui est sa façon de le dire. Un arsenal taillé dans la falaise. Des citernes et des aqueducs, pour Kairouan qui ne nous aime pas. Et un faubourg pour les marchands, où les boutiques seraient d'un côté du mur et les maisons de l'autre. « Ainsi, explique-t-il, le jour ils ne peuvent pas comploter avec leurs familles, ni la nuit avec leur argent. »",
        "The architect brought three of them, and did not say which he prefers, which is his way of saying it. An arsenal cut into the cliff. Cisterns and aqueducts, for Kairouan, which does not love us. And a suburb for the merchants, where the shops would stand on one side of the wall and the houses on the other. \"That way,\" he explains, \"by day they cannot plot with their families, nor by night with their money.\""),
       [
           opt("L'arsenal. Que la mer apprenne notre nom.", "The arsenal. Let the sea learn our name.", m1 + pay("major") + cmod("oumma_mahdi_arsenal_modifier", 40) + F(10) + N(5), 50, poor("major"), t1 + can_pay("major")),
           opt("L'eau de Kairouan. On hait moins, quand on a bu.", "Water for Kairouan. People hate less once they have drunk.", m3 + pay("major") + O(25) + M.tip("cisterns", "Kairouan prospère.", "Kairouan prospers.", "title:c_kairwan = { change_prosperity_level = 3 }\n") + "add_piety = medium_piety_gain\n", 50, poor("major"), t3 + can_pay("major")),
           opt("Le faubourg. L'idée est odieuse. Commencez demain.", "The suburb. The idea is odious. Begin tomorrow.", m2 + pay("medium") + cmod("oumma_mahdi_zawila_modifier", 40) + O(-10) + stress(trusting="medium", paranoid="-medium"), 40, "", t2 + can_pay("medium")),
           opt("Roulez tout cela. Les Kutama ne mangent pas de plans.", "Roll it all up. The Kutama do not eat plans.", F(5), 5),
       ], left=("root", "survey"), theme="stewardship", bg="study", trigger=GT)

    ev(240, ("À qui parler ?", "Whom Shall I Address?"),
       ("Le prêche est écrit. Trois fois. Dans l'un, je rappelle aux Kutama la neige, les pieds nus, la promesse. Dans le second, je parle aux gens de Kairouan de poids justes et d'impôts lisibles. Dans le troisième, je ne parle à personne d'ici : je regarde vers l'est, et je nomme le Nil, puis l'Euphrate. Mon secrétaire tient les trois rouleaux. On entend la foule s'asseoir.",
        "The sermon is written. Three times over. In the first, I remind the Kutama of the snow, the bare feet, the promise. In the second, I speak to the people of Kairouan of fair weights and taxes one can read. In the third, I speak to nobody here: I look to the east, and I name the Nile, and then the Euphrates. My secretary holds the three scrolls. We can hear the crowd sitting down."),
       [
           opt("Le premier. Pour ceux de la neige.", "The first. For those of the snow.", M.duel(240, "a", "diplomacy", "decent_skill_rating",
                      ("Les vieux se lèvent, un par un", "The old men rise, one by one", F(20) + O(-5)),
                      ("Les jeunes n'étaient pas nés", "The young had not yet been born", F(5) + O(-5))), 50, "modifier = {\n\tadd = 40\n\tscope:story.var:fervor <= 40\n}"),
           opt("Le second. Pour ceux du marché.", "The second. For those of the market.", M.duel(240, "b", "stewardship", "decent_skill_rating",
                      ("Un drapier hoche la tête, et tout le rang l'imite", "A draper nods, and the whole row does the same", O(20) + F(-5)),
                      ("On compte les fautes, puis les impôts", "They count the mistakes, then the taxes", O(5) + F(-5))), 50, "modifier = {\n\tadd = 40\n\tscope:story.var:order <= 40\n}"),
           opt("Le troisième. Pour ceux qui attendent là-bas.", "The third. For those who are waiting over there.", N(10) + F(5) + O(-5) + "add_prestige = minor_prestige_gain\n", 45, "", "scope:story.var:phase >= 2\nscope:story.var:phase < 4\n"),
           opt("Aucun. J'improviserai.", "None of them. I will improvise.", M.duel(240, "d", "learning", "high_skill_rating",
                      ("On en parlera à vos petits-enfants", "They will speak of it to your grandchildren", F(15) + O(15) + "add_piety = major_piety_gain\n"),
                      ("On en parlera aussi, hélas", "They will speak of it too, alas", F(-10) + O(-10) + "add_prestige = medium_prestige_loss\n")), 20, "ai_value_modifier = { ai_boldness = 0.4 }"),
       ], left=("root", "preaching"), theme="faith", bg="temple_mosque", trigger=GT)

    # La route du Nil -----------------------------------------------------------------
    t1, m1 = once("n_wells")
    t2, m2 = once("n_banners")
    t3, m3 = once("n_barley")
    ev(500, ("Trente étapes", "Thirty Marches"),
       ("J'ai fait dessiner la route sur une seule bande de cuir, longue comme la salle. Kairouan est à un bout, le Nil à l'autre, et entre les deux, presque rien : un puits, un nom de tribu, une croix où une armée d'autrefois a fait demi-tour. Les officiers marchent le long de la carte en comptant à voix basse. Le cuir est un peu usé à l'endroit de la croix. Quelqu'un vient là, quand je n'y suis pas.",
        "I had the road drawn on a single strip of leather, as long as the hall. Kairouan is at one end, the Nile at the other, and in between, almost nothing: a well, the name of a tribe, a cross where an army of old turned back. The officers walk along the map, counting under their breath. The leather is a little worn at the place of the cross. Someone comes to stand there when I am away."),
       [
           opt("Un puits toutes les deux étapes, avec un gardien et sa famille.", "A well every two marches, with a keeper and his family.", m1 + pay("medium") + N(20) + cmod("oumma_mahdi_nile_road_modifier", 20), 60, poor("medium"), t1 + can_pay("medium")),
           opt("Des bannières blanches à nos amis de Fustat. Qu'ils les cachent bien.", "White banners for our friends in Fustat. Let them hide them well.",
               m2 + M.duel(500, "b", "intrigue", "decent_skill_rating",
                           ("On les coud dans des matelas", "They are sewn into mattresses", N(20) + setv("banners")),
                           ("Un matelas est vendu par erreur à la police", "One mattress is sold by mistake to the police", N(5) + "add_prestige = minor_prestige_loss\n")), 50, "", t2),
           opt("De l'orge et des chameaux dans chaque ville de la côte.", "Barley and camels in every town along the coast.", m3 + pay("medium") + N(15) + O(-5), 55, poor("medium"), t3 + can_pay("medium")),
           opt("Un impôt pour l'Égypte. Dites qu'il sera le dernier.", "A tax for Egypt. Say that it will be the last.", "add_gold = major_gold_value\n" + N(10) + O(-20) + stress(honest="medium", greedy="-minor"), 25),
           opt("Que chaque clan kutama donne ses fils aînés.", "Let each Kutama clan give its eldest sons.", N(10) + F(-15), 25, "modifier = {\n\tfactor = 0\n\tscope:story.var:fervor <= 40\n}"),
       ], left=("root", "survey"), theme="war", bg="council_chamber", trigger=GT)

    ev(501, ("Le scribe qui savait compter les hommes", "The Scribe Who Could Count Men"),
       ("[jawhar.GetFirstName] est arrivé ici dans la cale d'un marchand, avec un numéro. On l'a vendu trois fois. Il a appris à lire en tenant les comptes de ses propres maîtres, et à commander en rangeant les archives de l'armée : « Un soldat, dit-il, c'est une ration, une solde et une raison. S'il en manque une, il s'en va. » Mes généraux sont tous fils de quelqu'un. Ils le trouvent poli.",
        "[jawhar.GetFirstName] came here in the hold of a merchant ship, with a number. He was sold three times. He learned to read by keeping his own masters' accounts, and to command by sorting the archives of the army. \"A soldier,\" he says, \"is a ration, a wage and a reason. If one is missing, he leaves.\" My generals are all somebody's sons. They find him polite."),
       [
           opt("Donnez-lui l'armée de l'Ouest. Qu'il aille jusqu'à l'océan.", "Give him the army of the West. Let him go as far as the ocean.", N(10) + F(-5) + like("jawhar", "grateful", 60) + setv("jawhar_west") + later(502, NS, "{ 300 600 }"), 60),
           opt("L'affranchir d'abord. Ensuite, nous parlerons d'armées.", "Free him first. We will speak of armies afterward.", N(5) + like("jawhar", "grateful", 80) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", just="-minor"), 45),
           opt("Un général a un père. Laissez-le aux archives.", "A general has a father. Leave him to the archives.", F(10) + O(5) + stress(arrogant="-minor"), 15),
       ], left=("root", "interested"), right=("scope:jawhar", "personality_rational"), theme="martial", bg="study", trigger=GT + "scope:story.var:phase >= 2\nscope:story = { has_variable = heir_reigns }\n", immediate="oumma_mahdi_create_jawhar_effect = yes\n", once=True)

    ev(502, ("Des poissons de l'océan", "Fish from the Ocean"),
       ("Un courrier est arrivé du bout du monde avec deux grandes jarres scellées. Dedans, dans l'eau de mer, des poissons vivants que personne ici ne sait nommer. [jawhar.GetFirstName] a pris Fès, puis il a continué vers l'ouest jusqu'à ce que son cheval ait de l'eau au poitrail. Pas de lettre, pas de bulletin de victoire. Rien que ces poissons, qui tournent, et qui me regardent.",
        "A courier has arrived from the end of the world with two great sealed jars. Inside, in sea water, live fish that nobody here can name. [jawhar.GetFirstName] took Fez, then went on westward until the water reached his horse's chest. No letter, no victory dispatch. Only these fish, turning around and around, looking at me."),
       [
           opt("Montrez-les à toute la ville. Puis à l'ambassadeur de Cordoue.", "Show them to the whole city. Then to the ambassador of Córdoba.", "add_prestige = massive_prestige_gain\n" + F(10) + N(5), 60),
           opt("Rappelez-le. Celui qui a trouvé un océan trouvera bien un fleuve.", "Call him back. A man who found an ocean can surely find a river.", N(15) + "add_prestige = medium_prestige_gain\n", 60),
       ], left=("root", "admiration"), theme="travel", bg="docks", trigger=GT + flagged("jawhar_west") + has("jawhar"), immediate=JAW, once=True)

    ev(503, ("L'homme qui connaît les comptes du Nil", "The Man Who Knows the Accounts of the Nile"),
       ("Il s'appelle Yaqub ibn Killis. Né juif à Bagdad, ruiné en Syrie, il a dirigé les impôts de l'Égypte, puis on l'a jeté en prison ; il en est sorti en payant tout le monde, et il est venu à pied, ou presque. Il ne porte aucun papier. Il ferme les yeux et récite : tel village, tant de feddans, tant de blé, et combien le gouverneur en vole. Il récite depuis une heure. Mon trésorier pleure de bonheur.",
        "His name is Yaqub ibn Killis. Born a Jew in Baghdad, ruined in Syria, he ran the taxes of Egypt and was then thrown in prison; he got out by paying everyone, and came here on foot, or nearly so. He carries no papers. He closes his eyes and recites: such a village, so many acres, so much grain, and how much of it the governor steals. He has been reciting for an hour. My treasurer is weeping with joy."),
       [
           opt("Restez. Quand nous serons là-bas, vous tiendrez les livres.", "Stay. When we are there, you will keep the books.", pay("minor") + N(20) + setv("killis") + stress(greedy="-minor"), 60, "", can_pay("minor")),
           opt("Et s'il était envoyé par Fustat ? Vérifiez trois villages.", "And if Fustat sent him? Check three villages.",
               M.duel(503, "b", "intrigue", "decent_skill_rating",
                      ("Tout est exact, à un sac d'orge près", "All of it is exact, to within a sack of barley", N(20) + setv("killis")),
                      ("Vexé, il s'en va réciter ailleurs", "Offended, he goes off to recite elsewhere", N(-5))), 40, "ai_value_modifier = { ai_rationality = 0.3 }"),
           opt("Je ne bâtirai pas un califat sur un percepteur.", "I will not build a caliphate on a tax collector.", F(10) + stress(zealous="-minor"), 20),
       ], left=("root", "interested"), theme="stewardship", bg="throne_room", trigger=GT + "current_date >= 930.1.1\nscope:story.var:nile >= 20\noumma_mahdi_egypt_foreign_trigger = yes\n", once=True)

    ev(504, ("Le Nil n'est pas monté", "The Nile Did Not Rise"),
       ("Au nilomètre, il faut seize coudées pour que l'Égypte mange. Cette année, il y en a eu treize. Mes correspondants n'écrivent plus de politique, ils écrivent des prix : l'œuf, le poulet, l'âne, puis le chien. On enterre sans linceul. Les soldats pillent les greniers, et le percepteur passe quand même. L'un d'eux conclut : « Si vous venez, venez avec du blé. On ouvrira les portes à un sac. »",
        "At the Nilometer, sixteen cubits are needed for Egypt to eat. This year there were thirteen. My correspondents no longer write about politics, they write about prices: the egg, the chicken, the donkey, then the dog. People are buried without shrouds. The soldiers loot the granaries, and the tax collector comes all the same. One of them concludes: \"If you come, come with grain. They will open the gates to a sack.\""),
       [
           opt("Des navires de blé, maintenant. Sans condition.", "Ships of grain, now. Without conditions.", pay("major") + N(20) + O(-5) + "add_piety = major_piety_gain\n" + stress(compassionate="-major", greedy="medium"), 45, poor("major"), can_pay("major")),
           opt("Du blé, oui. Avec mon nom peint sur chaque sac.", "Grain, yes. With my name painted on every sack.", pay("medium") + N(15) + "add_prestige = medium_prestige_gain\n", 50, poor("medium"), can_pay("medium")),
           opt("Attendons. La faim travaille pour nous.", "Let us wait. Hunger is working for us.", N(10) + "add_piety = major_piety_loss\n" + stress(compassionate="major", callous="-minor"), 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "reading"), theme="disaster", bg="study", trigger=GT + "scope:story.var:phase >= 2\noumma_mahdi_egypt_foreign_trigger = yes\n", once=True)

    ev(505, ("Le maître de l'Égypte", "The Master of Egypt"),
       ("Je lui ai envoyé un ambassadeur, qui revient perplexe. [egypt.GetFirstName|U] l'a très bien reçu, l'a fait asseoir, a demandé de mes nouvelles, puis lui a montré, dans la même matinée, un cadeau de Bagdad et une place vide à côté. « Celle-ci, c'est pour ton maître. J'aime la symétrie. » Il paie le calife noir, il ménage le calife blanc, et il dort, paraît-il, d'un sommeil d'enfant.",
        "I sent an ambassador there, who has come back puzzled. [egypt.GetFirstName|U] received him very well, had him seated, asked after my health, and then showed him, in the same morning, a gift from Baghdad and an empty space beside it. \"This one is for your master. I am fond of symmetry.\" Such is the ruler of Egypt: a word for the black banners, a word for the white, and, they say, the sleep of a child."),
       [
           opt("Remplir la place vide. Un cadeau plus lourd que celui de Bagdad.", "Fill the empty space. A gift heavier than Baghdad's.", pay("medium") + N(10) + like("egypt", "pleased", 40), 40, poor("medium"), can_pay("medium")),
           opt("Acheter ses officiers, pas sa personne.", "Buy the officers, not their master.",
               pay("medium") + M.duel(505, "b", "intrigue", "scope:egypt",
                      ("Trois colonels attendent votre bannière", "Three colonels are waiting for your banner", N(20)),
                      ("Ils encaissent, et font leur rapport", "They pocket the money, and make their report", N(-5) + like("egypt", "angry", -30))), 50, poor("medium"), can_pay("medium")),
           opt("Lui écrire qu'il n'y a qu'un imam, et qu'une place.", "Write that there is only one imam, and only one place.", F(15) + "add_piety = medium_piety_gain\n" + like("egypt", "angry", -20), 35),
       ], left=("root", "thinking"), right=("scope:egypt", "personality_content"), theme="diplomacy", bg="throne_room",
       trigger=GT + "scope:story.var:phase >= 2\noumma_mahdi_egypt_foreign_trigger = yes\n", immediate="title:c_cairo.holder.top_liege = { save_scope_as = egypt }\n", once=True)

    ev(507, ("Les archers de Takin", "Takin's Archers"),
       ("Un vieux soldat raconte aux jeunes le jour où sa bande a voulu piller Giza. On voyait les minarets, dit-il, on se partageait déjà les maisons. En face, il y avait Takin, un Khazar que l'on avait acheté enfant, et ses cavaliers tiraient en se retournant, au galop, comme on se retourne pour dire adieu. « Combien êtes-vous revenus ? » Il lève une main à laquelle il manque deux doigts.",
        "An old soldier is telling the young men about the day his band tried to raid Giza. We could see the minarets, he says, we were already sharing out the houses. Facing us was Takin, a Khazar who had been bought as a child, and his horsemen shot while turning back in the saddle, at full gallop, the way one turns to say farewell. \"How many of you came back?\" He raises a hand that is missing two fingers."),
       [
           opt("Qu'il enseigne à nos cavaliers à tirer en fuyant.", "Let him teach our horsemen to shoot while fleeing.", pay("minor") + N(15) + F(5), 55, "", can_pay("minor")),
           opt("Achetons des Turcs, nous aussi.", "Let us buy Turks too.", pay("medium") + N(15) + F(-15) + cmod("oumma_guard_new_army_modifier", 15) + setv("turks"), 35, poor("medium"), can_pay("medium")),
           opt("Dites aux jeunes que les minarets sont toujours là.", "Tell the young men the minarets are still there.", F(15), 40),
       ], left=("root", "worry"), theme="martial", bg="army_camp", trigger=GT + "scope:story.var:phase >= 2\ncurrent_date >= 920.1.1\noumma_mahdi_egypt_foreign_trigger = yes\n", once=True)

    ev(510, ("L'adieu à l'armée", "Farewell to the Army"),
       ("Les coffres d'or sont fondus en meules, pour que chacun les voie passer sur les chameaux. Toute la cour est à pied, mes fils aussi. Deux hommes seulement sont à cheval, celui qui part et celui qui reste. Je me suis penché sur l'encolure pour lui parler, longtemps, et les autres font semblant de regarder les bannières. Je n'ai plus froid : je viens d'ôter ma robe, et de la lui faire porter.",
        "The gold has been cast into millstones, so that everyone may see it go by on the camels. The whole court is on foot, my sons as well. Only two men are on horseback, the one who leaves and the one who stays. I leaned over my horse's neck to speak to him, for a long time, while the others pretended to look at the banners. I am not cold: I have just taken off my robe, and had it carried to him."),
       [
           opt("« Tu entreras dans Fustat sans tirer l'épée, et tu y bâtiras une ville. »", "\"You will enter Fustat without drawing your sword, and there you will build a city.\"", "oumma_mahdi_egypt_march_effect = yes\n" + F(15) + "add_prestige = medium_prestige_gain\n", 70),
           opt("Partir avec eux. Un imam marche devant.", "Leave with them. An imam walks in front.", "oumma_mahdi_egypt_march_effect = yes\n" + F(25) + O(-20) + "add_prestige = major_prestige_gain\n" + cmod("oumma_mahdi_east_modifier", 5) + stress(brave="-medium", craven="major"), 30, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Pas cette année. Que l'on fonde les meules.", "Not this year. Melt the millstones down.", F(-10) + "add_stress = minor_stress_loss\n", 5),
       ], left=("root", "personality_honorable"), right=("scope:jawhar", "throne_room_bow_1"), theme="war", bg="courtyard", trigger=GT + "oumma_mahdi_egypt_foreign_trigger = yes\n", immediate="oumma_mahdi_create_jawhar_effect = yes\n" + JAW)

    ev(512, ("La lettre d'aman", "The Letter of Safe Conduct"),
       ("Une barque a remonté le delta avec une délégation : un juge, un descendant du Prophète, un gros marchand. Ils demandent ce que nous ferons. [jawhar.GetFirstName] m'a envoyé le brouillon de sa réponse. On n'y touche ni aux personnes, ni aux biens ; on réparera les routes, les mosquées et la monnaie ; chacun priera selon son école. « C'est long, écrit-il, mais chaque ligne vaut mille hommes. »",
        "A boat came up through the delta with a delegation: a judge, a descendant of the Prophet, a fat merchant. They ask what we will do. [jawhar.GetFirstName] has sent me the draft of his answer. Neither persons nor property will be touched; the roads, the mosques and the coinage will be mended; each will pray according to his school. \"It is long,\" he writes, \"but every line is worth a thousand men.\""),
       [
           opt("Signez tout. Et tenez-le.", "Sign all of it. And keep it.", M.tip("aman_nile", "Les notables d'Égypte se détachent de leur maître.", "The notables of Egypt turn away from their master.", "scope:egypt = { add_character_modifier = { modifier = oumma_mahdi_nile_desert_modifier years = 3 } }\n") + setv("aman_kept") + O(5) + stress(just="-minor", zealous="medium"), 60),
           opt("Signez. Nous relirons plus tard ce que cela veut dire.", "Sign. We will read it over later, and see what it means.", M.tip("aman_nile", "Les notables d'Égypte se détachent de leur maître.", "The notables of Egypt turn away from their master.", "scope:egypt = { add_character_modifier = { modifier = oumma_mahdi_nile_desert_modifier years = 3 } }\n") + F(10) + stress(honest="medium", deceitful="-minor"), 35),
           opt("Un imam n'a pas à négocier sa prière.", "An imam does not bargain over his prayer.", F(20) + "add_piety = medium_piety_gain\n", 25, "ai_value_modifier = { ai_zeal = 0.4 }"),
       ], left=("root", "writing"), right=("scope:egypt", "worry"), theme="diplomacy", bg="study", trigger=WAR, immediate=FOE + "oumma_mahdi_create_jawhar_effect = yes\n" + JAW, once=True)

    ev(513, ("Le puits empoisonné", "The Poisoned Well"),
       ("À la quinzième étape, l'eau avait un goût de laurier. Quarante chevaux sont morts avant midi. Les guides jurent, chacun, que c'est la faute de l'autre. Il y a un second puits à deux jours, dont personne n'a de nouvelles, et une tribu de bédouins, à une demi-journée, qui vend de l'eau très cher et sourit beaucoup.",
        "At the fifteenth march, the water tasted of oleander. Forty horses were dead before noon. The guides each swear that it is the other's fault. There is a second well two days away, of which nobody has any news, and a tribe of Bedouins, half a day off, who sell water at a very high price, and smile a great deal."),
       [
           opt("Nos puits, les nôtres, tous les deux jours. Continuez.", "Our wells, our own, every two days. Go on.", F(10) + "add_prestige = medium_prestige_gain\n", 80, "", flagged("n_wells")),
           opt("Payer les bédouins, et les engager.", "Pay the Bedouins, and hire them.", pay("medium") + M.tip("bedouins", "Des chameliers bédouins rejoignent l'armée.", "Bedouin camel riders join the army.", army("oumma_mahdi_nile_army", 1000, "camel_rider", 4, "title:c_barqa.title_province")), 50, poor("medium"), can_pay("medium")),
           opt("Marcher de nuit vers le second puits.", "March by night to the second well.",
               M.duel(513, "c", "martial", "decent_skill_rating",
                      ("L'eau est claire, et l'ennemi n'attendait personne", "The water is clear, and the enemy expected nobody", F(10) + cmod("oumma_mahdi_nile_road_modifier", 2)),
                      ("Le second puits est à sec", "The second well is dry", F(-20) + "add_prestige = medium_prestige_loss\n")), 40),
       ], left=("root", "disgust"), theme="travel", bg="wilderness_desert", trigger=WAR, immediate=FOE, once=True)

    ev(514, ("Le pont de bateaux", "The Bridge of Boats"),
       ("Ils ont coupé le pont de l'île et rangé leurs archers sur l'autre rive. Le Nil est large comme une réponse qui tarde. Un officier du nom de Jafar a commencé à se déshabiller. « Si c'est pour aujourd'hui, a-t-il dit, c'est par ici. » Les autres regardent l'eau, les crocodiles supposés, et l'homme en caleçon. Puis ils commencent à ôter leurs bottes.",
        "They have cut the bridge to the island and lined up their archers on the far bank. The Nile is as wide as an answer that will not come. An officer named Jafar has begun to undress. \"If it is to be today,\" he said, \"it is this way.\" The others look at the water, at the supposed crocodiles, and at the man in his drawers. Then they begin to take off their boots."),
       [
           opt("À la nage, et les barques derrière !", "Swim, and let the boats follow!",
               M.duel(514, "a", "martial", "scope:egypt",
                      ("À midi, vos bannières sèchent sur l'autre rive", "By noon, your banners are drying on the far bank", F(20) + "add_prestige = major_prestige_gain\n" + "hidden_effect = { scope:egypt = { add_character_modifier = { modifier = oumma_mahdi_nile_desert_modifier years = 3 } } }\n"),
                      ("Le fleuve en garde la moitié", "The river keeps half of them", F(-20) + "add_prestige = medium_prestige_loss\n")), 45, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Que nos amis de Fustat sortent leurs bannières.", "Let our friends in Fustat bring out their banners.", M.tip("banners", "Fustat se couvre de blanc, et une troupe passe de votre côté.", "Fustat turns white, and a company comes over to your side.", army("oumma_mahdi_nile_army", 2000, "bowmen", 4, "title:c_giza.title_province") + "scope:egypt = { add_character_modifier = { modifier = oumma_mahdi_nile_desert_modifier years = 3 } }\n"), 90, "", flagged("banners")),
           opt("Attendre les barques du delta.", "Wait for the boats from the delta.", pay("minor") + F(-5), 40, "", can_pay("minor")),
       ], left=("root", "war_attacker"), right=("scope:egypt", "war_defender"), theme="battle", bg="bp3_riverside", trigger=WAR, immediate=FOE, once=True)

    # Le Caire -------------------------------------------------------------------------
    ev(520, ("Un prêche sur un papier plié", "A Sermon on a Folded Note"),
       ("À la vieille mosquée d'Amr, le prédicateur était vêtu de blanc. Il n'avait pas eu le temps d'apprendre mes noms ; il les a lus sur un billet, lentement, en suivant du doigt. Personne n'a crié. Les gens de Fustat ont vu passer beaucoup de noms dans cette chaire. À la sortie, on a parlé du prix du pain. Voilà. Depuis si longtemps, ma famille rêvait de cette minute, et elle sentait le papier et les pieds mouillés.",
        "In the old mosque of Amr, the preacher was dressed in white. He had not had time to learn my names; he read them from a note, slowly, following with his finger. Nobody shouted. The people of Fustat have seen many names pass through that pulpit. On the way out, they spoke of the price of bread. So there it is. My family had dreamed of that minute for so long, and it smelled of paper and wet feet."),
       [
           opt("Du pain d'abord. Le prédicateur aura le temps d'apprendre.", "Bread first. The preacher will have time to learn.", pay("medium") + O(20) + legit("medium_legitimacy_gain") + later(522, NS, "{ 60 120 }"), 55, "", can_pay("medium")),
           opt("Mon nom sur la monnaie, avant l'hiver.", "My name on the coins, before winter.", F(15) + "add_prestige = major_prestige_gain\n" + later(522, NS, "{ 60 120 }"), 50),
       ], left=("root", "personality_content"), theme="faith", bg="temple_mosque", trigger=GT)

    ev(522, ("Le corbeau sur la corde", "The Crow on the Rope"),
       ("On a tracé la ville au cordeau, au nord de Fustat, sur du sable nu. Des clochettes pendaient aux cordes : les astrologues devaient les faire sonner à la bonne seconde, pour que tous les ouvriers creusent en même temps. On raconte qu'un corbeau s'est posé dessus avant. Tout a sonné, tout le monde a creusé, et les astrologues ont crié que Mars se levait. Mars, la planète qui dompte, al-Qahir. On me demande un nom.",
        "They marked out the city with ropes, north of Fustat, on bare sand. Bells hung from the ropes: the astrologers were to ring them at the right second, so that all the workmen would dig at once. The story goes that a crow landed on them first. Everything rang, everyone dug, and the astrologers cried out that Mars was rising. Mars, the planet that subdues, al-Qahir. They ask me for a name."),
       [
           opt("« Al-Qahira ». La Victorieuse. Et nourrissez le corbeau.", "\"Al-Qahira\". The Victorious. And feed the crow.", pay("major") + setv("cairo") + F(10) + "add_prestige = massive_prestige_gain\n" + M.tip("cairo_city", "La ville nouvelle prospère.", "The new city prospers.", "title:c_cairo = {\n\tadd_county_modifier = { modifier = oumma_mahdi_cairo_modifier }\n\tchange_prosperity_level = 3\n}\n") + later(523, NS, "{ 200 400 }"), 80, "", can_pay("major")),
           opt("Le nom de mon père. Un oiseau ne baptise pas ma ville.", "My father's name. No bird christens my city.", pay("medium") + setv("cairo") + legit("medium_legitimacy_gain") + M.tip("cairo_city", "La ville nouvelle prospère.", "The new city prospers.", "title:c_cairo = {\n\tadd_county_modifier = { modifier = oumma_mahdi_cairo_modifier }\n\tchange_prosperity_level = 3\n}\n") + later(523, NS, "{ 200 400 }"), 40, "", can_pay("medium")),
           opt("Rebouchez. Je logerai à Fustat, comme tout le monde.", "Fill it in. I will live in Fustat, like everyone else.", O(25) + "add_piety = medium_piety_gain\n" + stress(humble="-medium", arrogant="medium") + later(523, NS, "{ 200 400 }"), 15),
       ], left=("root", "survey"), theme="stewardship", bg="wilderness_desert", trigger=GT)

    ev(523, ("Les cercueils des ancêtres", "The Coffins of the Forefathers"),
       ("Les palais sont prêts, me dit-on. On m'attend. Il faut donc décider ce que l'on emporte, et j'ai commencé par les morts : les cercueils du Mahdi et de ceux qui l'ont suivi, sur des chameaux blancs. On n'emporte pas ses morts pour un voyage. Les Kutama l'ont compris avant ma femme. Et l'Ifriqiya, que nous avons payée si cher, attend de savoir à qui nous la laissons.",
        "The palaces are ready, they tell me. I am expected. So one must decide what to take, and I began with the dead: the coffins of the Mahdi and of those who came after him, on white camels. One does not take one's dead along on a journey. The Kutama understood that before my own household did. And Ifriqiya, for which we paid so dearly, is waiting to know to whom we are leaving it."),
       [
           opt("À Buluggin, le fils de Ziri. « N'exempte pas les bédouins, et ne lève pas l'épée des Berbères. »", "To Buluggin, son of Ziri. \"Never exempt the Bedouins, and never lift the sword from the Berbers.\"", M.tip("leave_africa", "Vous vous installez sur le Nil. #V Buluggin#! reçoit [GetTitleByKey('k_africa').GetName] et ses vassaux : il vous sert si vous êtes empereur, sinon il règne seul, en ami.", "You settle on the Nile. #V Buluggin#! receives [GetTitleByKey('k_africa').GetName] and its vassals: he serves you if you are an emperor; otherwise he rules alone, as a friend.", "oumma_mahdi_move_to_cairo_effect = yes\noumma_mahdi_leave_africa_effect = yes\n") + O(20) + "add_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n", 45, "", "has_title = title:k_africa\nhas_title = title:k_egypt\nhas_title = title:c_cairo\n"),
           opt("À personne. Nous tiendrons les deux rives du désert.", "To nobody. We will hold both shores of the desert.", M.tip("move_cairo", "Vous vous installez sur le Nil et gardez l'Ifriqiya.", "You settle on the Nile, and keep Ifriqiya.", "oumma_mahdi_move_to_cairo_effect = yes\n") + O(-15) + F(5) + "add_prestige = massive_prestige_gain\n" + stress(greedy="-minor", ambitious="-medium"), 40, "", "has_title = title:k_egypt\nhas_title = title:c_cairo\n"),
           opt("Reposez les cercueils. Jawhar gouvernera l'Égypte.", "Set the coffins down again. Jawhar will govern Egypt.", F(15) + O(10) + stress(content="-medium", ambitious="medium"), 20),
       ], left=("root", "grief"), theme="travel", bg="courtyard", trigger=GT,
       variants=(("scope:story = { NOT = { has_variable = heir_reigns } }",
                  "Les palais sont prêts, me dit-on. On m'attend. Il faut donc décider ce que l'on emporte, et j'ai commencé par les morts : les os de mes pères, tirés de tombes sans nom, sur des chameaux blancs. On n'emporte pas ses morts pour un voyage. Les Kutama l'ont compris avant ma propre maison. Et l'Ifriqiya, que nous avons payée si cher, attend de savoir à qui nous la laissons.",
                  "The palaces are ready, they tell me. I am expected. So one must decide what to take, and I began with the dead: the bones of my fathers, drawn from graves without names, on white camels. One does not take one's dead along on a journey. The Kutama understood that before my own household did. And Ifriqiya, for which we paid so dearly, is waiting to know to whom we are leaving it."),))

    ev(524, ("La Resplendissante", "The Resplendent"),
       ("La mosquée est finie. Le stuc sent encore l'eau. Un professeur s'est assis au pied d'une colonne, puis dix étudiants autour, puis un vieux juriste de Fustat, pas pour écouter, a-t-il précisé, pour vérifier. Mon vizir propose de loger les maîtres à côté, de les nourrir, de leur donner une mule. « On construit une mosquée pour prier, dit-il. Celle-ci pourrait durer plus longtemps que nous. »",
        "The mosque is finished. The stucco still smells of water. A teacher sat down at the foot of a column, then ten students around him, then an old jurist from Fustat, not to listen, he explained, but to check. My vizier proposes housing the masters next door, feeding them, and giving each a mule. \"One builds a mosque to pray in,\" he says. \"This one might last longer than we do.\""),
       [
           opt("Les logis, le pain, les robes et les mules.", "The lodgings, the bread, the robes and the mules.", pay("major") + cmod("oumma_mahdi_azhar_modifier", 60) + M.tip("azhar", "Le Caire peut accueillir la grande université d'al-Azhar.", "Cairo can now house the great university of al-Azhar.", "title:b_cairo.title_province = { oumma_mahdi_azhar_effect = yes }\n") + "add_piety = major_piety_gain\n" + F(10) + setv("azhar"), 60, poor("major"), can_pay("major")),
           opt("Que le vieux juriste y enseigne aussi. Son école, son heure.", "Let the old jurist teach here too. His school, his hour.", pay("medium") + O(25) + F(-10) + cmod("oumma_mahdi_azhar_modifier", 30) + M.tip("azhar", "Le Caire peut accueillir la grande université d'al-Azhar.", "Cairo can now house the great university of al-Azhar.", "title:b_cairo.title_province = { oumma_mahdi_azhar_effect = yes }\n") + setv("azhar") + stress(zealous="medium", just="-minor"), 45, "", can_pay("medium")),
           opt("Une mosquée est faite pour prier.", "A mosque is for praying in.", F(5) + "add_piety = medium_piety_gain\n", 25),
       ], left=("root", "personality_content"), theme="learning", bg="temple_mosque", trigger=EGY + "title:c_cairo.holder.top_liege ?= root\n", once=True)

    ev(525, ("L'épée et l'or", "The Sword and the Gold"),
       ("Les nobles de Fustat sont venus en délégation, avec des barbes blanches et une question. Un descendant d'Ali, très courtois, la pose pour tous : « Notre maître voudrait-il nous dire sa généalogie ? » On raconte déjà en ville ce que j'aurais répondu : que j'aurais tiré l'épée à demi en disant « voici mes ancêtres », puis jeté l'or par poignées en disant « voici mes preuves ». Je ne l'ai pas encore fait. La salle attend.",
        "The nobles of Fustat have come as a delegation, with white beards and a question. A descendant of Ali, very courteous, asks it for them all: \"Would our master tell us his genealogy?\" They are already telling in the city how I replied: that I half drew my sword, saying \"here are my ancestors\", then threw gold by the handful, saying \"here are my proofs\". I have not done so yet. The hall is waiting."),
       [
           opt("Faire comme dans l'histoire.", "Do as in the story.", pay("medium") + "add_prestige = massive_prestige_gain\nadd_dread = medium_dread_gain\n" + O(5) + stress(arrogant="-minor", honest="minor"), 50, "", can_pay("medium")),
           opt("Leur lire la vraie liste. Avec les noms de prison.", "Read them the real list. With the prison names.",
               M.duel(525, "b", "learning", "high_skill_rating",
                      ("Au quatrième nom, le vieil homme se lève et vous embrasse", "At the fourth name, the old man rises and embraces you", legit("massive_legitimacy_gain") + O(20)),
                      ("Au quatrième nom, il fronce les sourcils", "At the fourth name, he frowns", legit("medium_legitimacy_loss") + O(-10))) + stress(honest="-medium"), 35, "ai_value_modifier = { ai_honor = 0.4 }"),
           opt("« Demandez au fleuve s'il a eu un père. »", "\"Ask the river whether it had a father.\"", F(10) + O(-5) + "add_piety = medium_piety_gain\n", 30),
       ], left=("root", "personality_bold"), theme="crown", trigger=EGY, once=True)

    ev(526, ("Le prix du pain", "The Price of Bread"),
       ("Le Nil est encore bas, et les marchands de grain ont les yeux baissés, eux aussi, de peur que l'on y lise des chiffres. Mon inspecteur a trouvé onze entrepôts pleins derrière onze boutiques vides. La foule est devant, silencieuse, avec des paniers. En Ifriqiya on se révoltait pour Dieu. Ici, je l'apprends, on se révolte à midi, quand le pain n'est pas arrivé.",
        "The Nile is still low, and the grain merchants keep their eyes low as well, for fear that figures might be read there. My inspector found eleven full warehouses behind eleven empty shops. The crowd stands outside, silent, with baskets. In Ifriqiya people rose up for God. Here, I am learning, they rise up at noon, when the bread has not arrived."),
       [
           opt("Un seul marché, une seule balance, et mes hommes derrière chaque sac.", "One market, one scale, and my men behind every sack.", O(20) + cmod("oumma_mahdi_grain_modifier", 20) + "remove_short_term_gold = minor_gold_value\n", 55),
           opt("Fouettez les onze. En public, à midi.", "Flog the eleven. In public, at noon.", O(10) + "add_dread = major_dread_gain\n" + stress(compassionate="medium", vengeful="-minor"), 40),
           opt("Que Yaqub ibn Killis s'en occupe. Il sait où ils cachent le reste.", "Let Yaqub ibn Killis see to it. He knows where they hide the rest.", O(25) + "add_gold = major_gold_value\n", 90, "", flagged("killis")),
           opt("Le marché se corrigera.", "The market will correct itself.", O(-20) + "add_gold = medium_gold_value\n" + stress(greedy="-minor", compassionate="medium"), 15),
       ], left=("root", "steward"), theme="stewardship", bg="market_east", trigger=EGY, once=True)

    ev(527, ("La tranchée d'Ayn Shams", "The Trench at Ayn Shams"),
       ("Les cousins de Bahreïn ne m'appellent plus cousin. Ils ont pris Damas, ils ont traversé le Sinaï, et leur chef écrit de mauvais vers où il promet à ses chevaux l'eau du Nil. On creuse une tranchée au nord de la ville, de la colline au fleuve. On y a posé les portes de fer du jardin d'un ancien maître de l'Égypte. Des boulangers creusent à côté des Kutama. C'est la première fois que je vois cela.",
        "The cousins from Bahrain no longer call me cousin. They have taken Damascus, they have crossed the Sinai, and their leader writes bad verses in which he promises his horses the water of the Nile. We are digging a trench north of the city, from the hill to the river. The iron gates from the garden of a former master of Egypt have been set into it. Bakers are digging beside the Kutama. It is the first time I have seen that."),
       [
           opt("Attendre qu'ils s'épuisent, et sortir au coucher du soleil.", "Wait until they tire, and come out at sunset.",
               M.duel(527, "a", "martial", "high_skill_rating",
                      ("Ils laissent leurs tentes, leurs vers et leurs chevaux", "They leave behind their tents, their verses and their horses", F(20) + O(20) + "add_prestige = massive_prestige_gain\n"),
                      ("Ils repartent chargés, et reviendront", "They leave laden, and will be back", O(-20) + F(-10) + "remove_short_term_gold = medium_gold_value\ntitle:c_cairo = { change_prosperity_level = -2 }\n"), base=60), 55),
           opt("Acheter les bédouins qui les suivent. Avec de la fausse monnaie.", "Buy the Bedouins who follow them. With false coins.",
               pay("minor") + M.duel(527, "b", "intrigue", "decent_skill_rating",
                      ("Ils quittent le champ au milieu de la bataille, enchantés", "They leave the field in mid-battle, delighted", O(15) + "add_prestige = medium_prestige_gain\n" + stress(deceitful="-minor", honest="medium")),
                      ("Ils mordent les pièces", "They bite the coins", O(-15) + "add_prestige = medium_prestige_loss\ntitle:c_cairo = { change_prosperity_level = -1 }\n")), 45, "", can_pay("minor")),
           opt("Leur payer ce que l'ancien maître leur payait.", "Pay them what the former master used to pay.", pay("major") + F(-20) + O(5) + stress(arrogant="medium"), 25, poor("major"), can_pay("major")),
       ], left=("root", "marshal"), theme="battle", bg="ep3_city_gate", trigger=EGY, once=True)

    ev(528, ("Les Kutama et les Turcs", "The Kutama and the Turks"),
       ("Un émir turc battu en Syrie s'est jeté à mes pieds, et j'ai fait ce que font les rois, je l'ai relevé et payé. Ses hommes manient l'arc comme personne. Les Kutama ne disent rien. Leur doyen, qui avait trois ans dans la neige, m'a seulement demandé si je savais comment vont les choses à Bagdad, chez le calife que gardent les Turcs. Il le demandait sans malice. Il aime les nouvelles de l'étranger.",
        "A Turkish emir, beaten in Syria, threw himself at my feet, and I did what kings do: I raised him up and paid him. His men handle the bow like no others. The Kutama say nothing. Their eldest, who was a child in the snow, only asked me whether I knew how things stood in Baghdad, with the caliph whom the Turks guard. He asked without malice. He enjoys news from abroad."),
       [
           opt("Les Turcs à gauche, les Kutama à droite, et moi au milieu.", "The Turks on the left, the Kutama on the right, and myself in the middle.", cmod("oumma_mahdi_turks_modifier", 30) + F(-10) + O(5), 50),
           opt("Les Turcs garderont la Syrie, pas ma porte.", "The Turks will guard Syria, not my door.", F(10) + O(5) + "add_prestige = medium_prestige_gain\n", 45),
           opt("Que le doyen des Kutama garde ma chambre, lui et ses petits-fils.", "Let the eldest of the Kutama guard my chamber, he and his grandsons.", F(25) + O(-5) + "add_stress = medium_stress_loss\n", 40),
       ], left=("root", "thinking"), theme="martial", bg="courtyard", trigger=EGY, once=True)

    # Issues ----------------------------------------------------------------------------
    ev(521, ("La croix sur la carte", "The Cross on the Map"),
       ("Ils reviennent par petits groupes, la nuit, pour qu'on ne les compte pas. Le Nil est toujours là-bas, avec ses minarets, et mon nom n'y est prononcé par personne. J'ai demandé la longue carte de cuir. J'ai cherché longtemps l'endroit, puis j'ai tracé moi-même une seconde croix, un peu plus à l'est que la première. C'est ce que j'ai trouvé de plus honnête à en dire.",
        "They come back in small groups, by night, so as not to be counted. The Nile is still there, with its minarets, and nobody speaks my name beside it. I asked for the long leather map. I searched a long while for the place, then I drew a second cross with my own hand, a little farther east than the first. It is the most honest thing I could find to say about it."),
       [
           opt("Une croix plus à l'est, c'est une route qui avance.", "A cross farther east means a road that is moving forward.", F(-10) + "add_prestige = minor_prestige_gain\n" + stress(stubborn="-medium", ambitious="-minor"), 60),
           opt("Payer les veuves, et rouler la carte.", "Pay the widows, and roll up the map.", pay("medium") + F(10) + O(10) + "add_piety = medium_piety_gain\n", 45, "", can_pay("medium")),
           opt("Quelqu'un a trahi. Trouvez-le.", "Someone betrayed us. Find him.", F(-15) + "add_dread = major_dread_gain\n" + stress(paranoid="-minor", just="medium"), 25),
       ], left=("root", "sadness"), theme="death", bg="study", trigger=GT,
       immediate="scope:story = {\n\tremove_variable = nile_war\n\tchange_variable = { name = nile add = -40 }\n\tclamp_variable = { name = nile min = 0 max = 100 }\n}\n")

    ev(530, ("Celui qui a tenu parole au bord du Nil", "The One Who Kept His Word Beside the Nile"),
       ("Ce soir, on a allumé les lampes de la mosquée, toutes, pour rien, pour voir. Du balcon, j'entends un cours de grammaire, une dispute en copte, un tambour kutama et un marchand de fèves. Un de mes juges est malikite. Mon trésorier fut juif. Mon architecte ne me dit pas ce qu'il est. Le Mahdi devait remplir la terre de justice. Il aurait compté les fautes. Mais il serait resté longtemps au balcon, je crois.",
        "Tonight they lit the lamps of the mosque, all of them, for no reason, just to see. From the balcony I can hear a grammar lesson, an argument in Coptic, a Kutama drum and a seller of beans. One of my judges is a Maliki. My treasurer was once a Jew. My architect does not tell me what he is. The Mahdi was to fill the earth with justice. He would have counted the faults. But he would have stood at the balcony a long time, I think."),
       [
           opt("Laissez les lampes allumées.", "Leave the lamps lit.", cmod("oumma_mahdi_nile_golden_modifier", 80) + "add_prestige = massive_prestige_gain\nadd_stress = massive_stress_loss\n" + legit("major_legitimacy_gain") + "dynasty ?= { add_dynasty_prestige = 1500 }\noumma_mahdi_end_story_effect = yes\n", 60),
           opt("Encore un prêche, vers l'est. Bagdad entendra peut-être.", "One more sermon, toward the east. Perhaps Baghdad will hear.", cmod("oumma_mahdi_nile_golden_modifier", 50) + cmod("oumma_mahdi_east_modifier", 20) + "add_piety = massive_piety_gain\noumma_mahdi_end_story_effect = yes\n" + stress(ambitious="-medium", content="medium"), 45),
       ], left=("root", "personality_content"), theme="crown", bg="terrain", trigger=GT,
       variants=(("scope:story = { NOT = { has_variable = heir_reigns } }",
                  "Ce soir, on a allumé les lampes, toutes, pour rien, pour voir. Du balcon, j'entends un cours de grammaire, une dispute en copte, un tambour kutama et un marchand de fèves. Un de mes juges est malikite. Mon architecte ne me dit pas ce qu'il est. J'avais promis de remplir la terre de justice. Je connais le compte des fautes mieux que personne. Mais je reste au balcon, et personne en bas n'a l'air d'attendre la fin des temps.",
                  "Tonight they lit the lamps, all of them, for no reason, just to see. From the balcony I can hear a grammar lesson, an argument in Coptic, a Kutama drum and a seller of beans. One of my judges is a Maliki. My architect does not tell me what he is. I had promised to fill the earth with justice. I know the count of the faults better than anyone. But I stay at the balcony, and nobody down there seems to be waiting for the end of time."),))

    ev(531, ("Un roi parmi d'autres, au bord du Nil", "One King Among Others, Beside the Nile"),
       ("Le fleuve monte et descend, et l'on s'aperçoit qu'il ne m'a pas attendu. Le marché murmure, les Kutama vieillissent dans leurs casernes et racontent la neige à des enfants qui n'ont jamais vu que du sable. J'ai une ville, une flotte, un nom sur les monnaies. Personne ne me demande plus si je suis l'imam attendu. Je n'arrive pas à savoir si c'est du respect.",
        "The river rises and falls, and one notices that it had not been waiting for me. The market grumbles; the Kutama grow old in their barracks and describe snow to children who have only ever seen sand. I have a city, a fleet, a name on the coins. Nobody asks me any longer whether I am the awaited imam. I cannot tell whether that is respect."),
       [
           opt("Alors gouvernons. C'est déjà beaucoup.", "Then let us govern. That is already a great deal.", legit("medium_legitimacy_gain") + cmod("oumma_mahdi_grain_modifier", 20) + "add_prestige = major_prestige_gain\noumma_mahdi_end_story_effect = yes\n", 60),
           opt("Fermer les portes du palais, et redevenir un secret.", "Close the palace gates, and become a secret again.", "add_piety = massive_piety_gain\n" + cmod("oumma_mahdi_secret_circle_modifier", 30) + "oumma_mahdi_end_story_effect = yes\n", 35),
       ], left=("root", "sadness"), theme="crown", bg="bp3_riverside", trigger=GT)

    ev(532, ("La route que l'on n'a pas prise", "The Road Not Taken"),
       ("La carte de cuir sert à présent de tapis à mes petits-enfants. Ils courent de Kairouan au Nil en six enjambées, puis reviennent goûter. Nous sommes restés. Il y a des oliviers que j'ai vu planter et qui donnent de l'huile. De temps en temps, un voyageur raconte les minarets de Fustat, et la salle devient silencieuse, comme lorsqu'on prononce le nom d'une femme que l'on aurait pu épouser.",
        "The leather map now serves as a rug for the children of the palace. They run from Kairouan to the Nile in six strides, then come back for something to eat. We stayed. There are olive trees I saw planted that now give oil. From time to time a traveler describes the minarets of Fustat, and the hall falls silent, as when someone speaks the name of a woman one might have married."),
       [
           opt("Nous avons un royaume. Qu'il dure.", "We have a kingdom. May it last.", cmod("oumma_mahdi_promise_modifier", 60) + legit("medium_legitimacy_gain") + "add_stress = major_stress_loss\n" + "oumma_mahdi_end_story_effect = yes\n" + stress(content="-medium", ambitious="medium"), 60),
           opt("Raccommoder la carte, et la léguer.", "Mend the map, and leave it as a legacy.", "add_pressed_claim = title:k_egypt\nadd_prestige = major_prestige_gain\noumma_mahdi_end_story_effect = yes\n", 40),
       ], left=("root", "personality_content"), theme="realm", bg="sitting_room", trigger=GT)

    ev(540, ("Les bannières blanches sur le Nil", "White Banners on the Nile"),
       ("L'Égypte a prononcé un autre nom. On me l'a dit entre deux portes, comme on annonce une mort à quelqu'un qui dîne. L'Égypte, c'est-à-dire le blé de La Mecque, l'or de Nubie, la moitié de ce qui fait d'un homme le calife de tous. Les officiers de ma garde ont offert leurs condoléances. L'un d'eux, déjà, calculait sur ses doigts ce que cela ferait de moins au moment de la solde.",
        "Egypt has spoken another name. They told me between two doors, the way one announces a death to a man at dinner. Egypt, which is to say the grain of Mecca, the gold of Nubia, half of what makes a man the caliph of all. The officers of my guard offered their condolences. One of them was already working out on his fingers how much less there would be on payday."),
       [
           opt("Un manifeste, signé par tous les savants de Bagdad : cet homme n'est pas le fils de Fatima.", "A manifesto, signed by every scholar in Baghdad: this man is no child of Fatima.",
               M.duel(540, "a", "learning", "decent_skill_rating",
                      ("On le lit jusqu'à Cordoue", "It is read as far as Córdoba", legit("major_legitimacy_gain") + "title:d_shiite.holder ?= {\n\tif = {\n\t\tlimit = { has_legitimacy = yes }\n\t\tadd_legitimacy = medium_legitimacy_loss\n\t}\n}\n"),
                      ("On compte surtout ceux qui n'ont pas signé", "What people count is those who did not sign", legit("minor_legitimacy_loss"))), 50),
           opt("Je reprendrai le Nil.", "I will take back the Nile.", "add_pressed_claim = title:k_egypt\nadd_prestige = medium_prestige_gain\n" + stress(brave="-minor", craven="medium"), 40, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Lui écrire. Un calife à un calife.", "Write to him. One caliph to another.", "title:d_shiite.holder ?= { add_opinion = { target = root modifier = pleased_opinion opinion = 30 } }\n" + legit("medium_legitimacy_loss") + stress(humble="-minor", arrogant="major"), 20),
       ], left=("root", "shock"), theme="realm", bg="corridor_night", trigger="has_title = title:d_sunni\nis_landed = yes",
       immediate="if = {\n\tlimit = { any_owned_story = { story_type = oumma_story_guard } }\n\trandom_owned_story = {\n\t\tlimit = { story_type = oumma_story_guard }\n\t\tchange_variable = { name = wrath add = 10 }\n\t\tclamp_variable = { name = wrath min = 0 max = 100 }\n\t}\n}\n")
