"""Récits « Le prêcheur de la montagne » et « Le Mahdi » (0.13.0, allongés en 0.15.0).

Avant : dès 893, Abu Abdallah prêche chez les Kutama. Le souverain de Kairouan vit ce récit ; la force qu'il laisse
à la prédication (oumma_dawa, 0 à 100) règle l'armée du soulèvement de gen E-089 (oumma_rival_mahdi_war).
Le calife de Bagdad, lui, poursuit l'imam caché.
Après : si le Mahdi gagne, son récit commence. Promesse, doutes, ville nouvelle, succession, puis la révolte de
l'Homme à l'âne, vraie guerre où le royaume peut se perdre. Puis l'Égypte et la fondation du Caire.
Les actes ajoutés sont dans mahdi_war.py (la guerre vue de Kairouan) et mahdi_nile.py (décisions, Égypte, Caire).

    python3 tools/gen/v12/gen_mahdi_story.py
"""
from mahdi_common import (A, D, DESERT, F, GT, M, MIS, N, O, PRE, V, YAZ, cmod, flagged, has, ref, setv)
from story_lib import can_pay, later, legit, like, log, mods_file, opt, pay, poor, stress, write_loc
import mahdi_nile
import mahdi_war


###############################################################################
# 1. Avant : la prédication
###############################################################################

def dawa_scripts():
    A.put("common/story_cycles/oumma_mahdi_story.txt", """
# Avant le soulèvement : le souverain de Kairouan et le prêcheur des Kutama.
oumma_story_dawa = {
	visible = yes
	icon = { reference = "gfx/interface/icons/story_cycles/story_icon_despoiler.dds" }
	background = { reference = "gfx/interface/illustrations/event_scenes/mountains.dds" }
	visualization = {
		custom_string_key = oumma_dawa_story_info
		character = { variable_name = "preacher" label = "oumma_dawa_preacher_label" }
		character = { variable_name = "brother" label = "oumma_dawa_brother_label" }
		basic_counter = {
			variable_name = "dawa"
			min = 0
			max = 100
			label = "oumma_dawa_dawa_label"
			tooltip = "oumma_dawa_dawa_label_tt"
		}
		basic_counter = {
			variable_name = "will"
			min = 0
			max = 100
			label = "oumma_dawa_will_label"
			tooltip = "oumma_dawa_will_label_tt"
		}
	}

	on_setup = {
		set_variable = { name = dawa value = 40 }
		set_variable = { name = will value = 50 }
		set_global_variable = { name = oumma_dawa value = 40 }
	}
	on_end = {}

	on_owner_death = {
		save_scope_as = story
		title:c_kairwan = { trigger_event = { id = oumma_dawa.9980 delayed = yes } }
	}

	effect_group = {
		months = 1
		triggered_effect = {
			trigger = { always = yes }
			effect = { oumma_dawa_upkeep_effect = yes }
		}
	}

	# La guerre du soulèvement, vue du palais.
	effect_group = {
		days = { 60 100 }
		trigger = {
			has_variable = war
			story_owner = {
				is_alive = yes
				is_imprisoned = no
			}
		}
		first_valid = {
			triggered_effect = {
				trigger = {
					var:will <= 25
					NOT = { has_variable = merchants_came }
				}
				effect = {
					set_variable = { name = merchants_came value = yes days = 400 }
					story_owner = { trigger_event = oumma_dawa.0108 }
				}
			}
			triggered_effect = {
				trigger = {
					var:will >= 70
					NOT = { has_variable = seen_111 }
				}
				effect = { story_owner = { trigger_event = oumma_dawa.0111 } }
			}
			triggered_effect = {
				trigger = { always = yes }
				effect = { story_owner = { trigger_event = { on_action = oumma_dawa_war_events } } }
			}
		}
	}

	effect_group = {
		days = { 260 460 }
		trigger = {
			NOT = { has_variable = war }
			story_owner = {
				is_alive = yes
				is_imprisoned = no
			}
		}
		triggered_effect = {
			trigger = { always = yes }
			effect = { story_owner = { trigger_event = { on_action = oumma_dawa_kairouan_events } } }
		}
		# Pendant ce temps, à Bagdad.
		triggered_effect = {
			trigger = {
				title:d_sunni.holder ?= {
					is_alive = yes
					is_landed = yes
					is_imprisoned = no
				}
			}
			effect = { title:d_sunni.holder = { trigger_event = { on_action = oumma_dawa_baghdad_events } } }
		}
	}
}

# Après la victoire : le Mahdi, puis ses héritiers.
oumma_story_mahdi = {
	visible = yes
	icon = { reference = "gfx/interface/icons/story_cycles/story_icon_conqueror.dds" }
	background = { reference = "gfx/interface/illustrations/event_scenes/mosque.dds" }
	visualization = {
		custom_string_key = oumma_mahdi_story_info
		character_list = { variable_name = "figures" label = "oumma_mahdi_figures_label" }
		basic_counter = {
			variable_name = "fervor"
			min = 0
			max = 100
			label = "oumma_mahdi_fervor_label"
			tooltip = "oumma_mahdi_fervor_label_tt"
		}
		basic_counter = {
			variable_name = "order"
			min = 0
			max = 100
			label = "oumma_mahdi_order_label"
			tooltip = "oumma_mahdi_order_label_tt"
		}
		basic_counter = {
			variable_name = "nile"
			min = 0
			max = 100
			label = "oumma_mahdi_nile_label"
			tooltip = "oumma_mahdi_nile_label_tt"
		}
	}

	on_setup = {
		set_variable = { name = fervor value = 65 }
		set_variable = { name = order value = 30 }
		set_variable = { name = phase value = 1 }
		set_variable = { name = beats value = 0 }
		set_variable = { name = mahdia value = 0 }
		set_variable = { name = donkey value = 0 }
		set_variable = { name = nile value = 0 }
		set_variable = { name = seat value = title:k_africa }
	}
	on_end = {}

	on_owner_death = {
		save_scope_as = story
		var:seat = { trigger_event = { id = oumma_mahdi.9980 delayed = yes } }
	}

	effect_group = {
		months = 1
		triggered_effect = {
			trigger = { always = yes }
			effect = { oumma_mahdi_upkeep_effect = yes }
		}
	}

	# Pendant la révolte de l'Homme à l'âne, tout va plus vite.
	effect_group = {
		days = { 70 120 }
		trigger = {
			has_variable = donkey_war
			story_owner = {
				is_alive = yes
				is_imprisoned = no
			}
		}
		triggered_effect = {
			trigger = { always = yes }
			effect = { story_owner = { trigger_event = { on_action = oumma_mahdi_war_events } } }
		}
	}

	# L'armée de Jawhar est en route.
	effect_group = {
		days = { 70 120 }
		trigger = {
			has_variable = nile_war
			story_owner = {
				is_alive = yes
				is_imprisoned = no
			}
		}
		triggered_effect = {
			trigger = { always = yes }
			effect = { story_owner = { trigger_event = { on_action = oumma_mahdi_nile_war_events } } }
		}
	}

	effect_group = {
		days = { 190 320 }
		trigger = {
			NOT = { has_variable = donkey_war }
			NOT = { has_variable = nile_war }
			story_owner = {
				is_alive = yes
				is_imprisoned = no
			}
		}
		first_valid = {
			triggered_effect = {
				trigger = {
					var:beats = 2
					var:missionary ?= { is_alive = yes is_imprisoned = no }
				}
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = oumma_mahdi.0103 }
				}
			}
			# Le Caire : deux issues, selon ce que l'on a gardé des deux promesses.
			triggered_effect = {
				trigger = { var:phase = 4 var:beats >= 14 }
				effect = {
					if = {
						limit = { oumma_mahdi_final_value >= 110 }
						story_owner = { trigger_event = oumma_mahdi.0530 }
					}
					else = { story_owner = { trigger_event = oumma_mahdi.0531 } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 4 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_mahdi_cairo_events } }
				}
			}
			# L'Égypte est déjà à lui, par une autre guerre ou un héritage.
			triggered_effect = {
				trigger = {
					var:phase >= 2
					title:c_cairo.holder ?= story_owner
				}
				effect = { oumma_mahdi_enter_egypt_effect = yes }
			}
			# L'Homme à l'âne : une rumeur, une prison, une armée.
			triggered_effect = {
				trigger = { oumma_mahdi_donkey_due_trigger = yes var:donkey = 0 }
				effect = {
					set_variable = { name = donkey value = 1 }
					story_owner = { trigger_event = oumma_mahdi.0300 }
				}
			}
			triggered_effect = {
				trigger = { var:donkey = 1 var:phase <= 2 }
				effect = {
					story_owner = { trigger_event = oumma_mahdi.0301 }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 3 var:beats >= 26 current_date >= 975.1.1 }
				effect = { story_owner = { trigger_event = oumma_mahdi.0532 } }
			}
			triggered_effect = {
				trigger = { var:phase = 3 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_mahdi_nile_events } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 1 var:beats >= 6 }
				effect = {
					change_variable = { name = beats add = 1 }
					set_variable = { name = phase value = 2 }
					story_owner = { trigger_event = oumma_mahdi.0200 }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 1 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_mahdi_promise_events } }
				}
			}
			triggered_effect = {
				trigger = { always = yes }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_mahdi_city_events } }
				}
			}
		}
	}

	# Les missionnaires partent chez les autres souverains.
	effect_group = {
		days = { 700 1200 }
		triggered_effect = {
			trigger = { story_owner = { is_alive = yes } }
			effect = { oumma_mahdi_send_missionaries_effect = yes }
		}
	}
}
""")
    for k, fr, en in (
        ("oumma_story_dawa", "Le prêcheur de la montagne", "The Preacher in the Mountains"),
        ("oumma_story_dawa_desc", "Dans les montagnes des Kutama, un inconnu venu du Yémen annonce un maître que personne n'a vu. Les villages cessent un à un d'envoyer l'impôt à Kairouan.",
         "In the mountains of the Kutama, a stranger from Yemen announces a master nobody has seen. One by one, the villages stop sending their taxes to Kairouan."),
        ("oumma_dawa_story_info", "Vers 908, le Mahdi se soulève et attaque le souverain de Kairouan. Plus la prédication est forte à ce moment-là, plus son armée est grande. Sous 10, le soulèvement est retardé d'un an. Le récit continue pendant la guerre : la fermeté de Kairouan décidera de ce que la ville supportera pour vous.",
         "Around 908, the Mahdi rises and attacks the ruler of Kairouan. The stronger the preaching is by then, the larger his army. Below 10, the rising is delayed by a year. The story goes on during the war: the resolve of Kairouan will decide how much the city is willing to bear for you."),
        ("oumma_dawa_preacher_label", "Le prêcheur", "The Preacher"),
        ("oumma_dawa_dawa_label", "Prédication chez les Kutama", "Preaching Among the Kutama"),
        ("oumma_dawa_dawa_label_tt", "Monte un peu chaque année. Règle la taille de l'armée du Mahdi.", "Rises a little every year. Sets the size of the Mahdi's army."),
    ):
        A.text(k, fr, en)

    A.put("common/scripted_triggers/oumma_mahdi_triggers.txt", """
# scope = personnage : le souverain sunnite de Kairouan, cible du futur soulèvement.
oumma_dawa_host_trigger = {
	is_alive = yes
	is_landed = yes
	oumma_is_muslim_trigger = yes
	NOT = { rite = rite:ismaili }
	NOT = { any_owned_story = { story_type = oumma_story_dawa } }
}

# scope = récit du Mahdi. L'Homme à l'âne se montre une génération après la victoire, plus tôt si le Mahdi est mort.
oumma_mahdi_donkey_due_trigger = {
	var:phase <= 2
	OR = {
		var:beats >= 28
		AND = {
			has_variable = heir_reigns
			var:beats >= 16
		}
	}
}
""")
    A.put("common/script_values/oumma_mahdi_values.txt", """
# Portée nulle. La prédication d'Abu Abdallah règle l'armée du Mahdi : 0,6 à 1,4. Sans récit, 1.
oumma_dawa_army_factor = {
	value = 1
	if = {
		limit = { has_global_variable = oumma_dawa }
		value = global_var:oumma_dawa
		divide = 125
		add = 0.6
	}
}

# L'armée de l'Homme à l'âne. scope:defender = souverain fatimide, scope:story = son récit.
# Des villes en paix et des Kutama fidèles lui ôtent des partisans.
oumma_mahdi_donkey_factor = {
	value = 1.15
	if = {
		limit = { exists = scope:story }
		subtract = {
			value = scope:story.var:order
			divide = 125
		}
		subtract = {
			value = scope:story.var:fervor
			divide = 400
		}
		if = {
			limit = { scope:story = { has_variable = donkey_jailed } }
			subtract = 0.2
		}
		if = {
			limit = { scope:story = { has_variable = donkey_horse } }
			subtract = 0.1
		}
	}
	min = 0.35
	max = 1.2
}

oumma_mahdi_donkey_levies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.max_military_strength
	}
	multiply = oumma_mahdi_donkey_factor
	min = 3500
	max = 18000
	round = yes
}

oumma_mahdi_donkey_companies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.max_military_strength
	}
	multiply = oumma_mahdi_donkey_factor
	divide = 900
	min = 3
	max = 12
	round = yes
}
""")


def effects():
    lg = lambda e, x="", n=1: log(e, x).replace("\n", "\n" + "\t" * n).rstrip("\t")  # noqa: E731
    A.put("common/scripted_effects/oumma_mahdi_effects.txt", """
############################
# Avant le soulèvement
############################

# Portée nulle, une fois par an entre 893 et 905.
oumma_dawa_start_yearly_effect = {
	if = {
		limit = {
			current_date >= 893.1.1
			current_date < 905.1.1
			NOT = { has_global_variable = oumma_dawa }
			NOT = { has_global_variable = oumma_rival_mahdi_done }
			title:c_kairwan.holder.top_liege ?= { oumma_dawa_host_trigger = yes }
		}
		title:c_kairwan.holder.top_liege = {
			save_scope_as = host
			create_story = {
				type = oumma_story_dawa
				save_scope_as = story
			}
			# Abu Abdallah al-Shi'i, de Sanaa, mènera l'armée du Mahdi (oumma_rival_mahdi_rise_effect).
			create_character = {
				template = new_commander_character
				name = oumma_person_abu_abdallah_al_shii
				gender_female_chance = 0
				faith = faith:shia
				rite = rite:ismaili
				culture = culture:yemeni
				location = title:c_constantine.title_province
				save_scope_as = preacher
			}
			scope:preacher = {
				add_martial_skill = 6
				add_learning_skill = 8
			}
			scope:story = { set_variable = { name = preacher value = scope:preacher } }
			set_global_variable = { name = oumma_dawa_preacher value = scope:preacher }
			trigger_event = { id = oumma_dawa.0001 days = { 5 40 } }
			""" + lg("dawa_start", "|who=[THIS.Char.GetLogName]", 3) + """
		}
	}
	# Sans récit pour la porter, la prédication continue dans l'ombre.
	else_if = {
		limit = {
			has_global_variable = oumma_dawa
			NOT = { has_global_variable = oumma_rival_mahdi_done }
		}
		change_global_variable = { name = oumma_dawa add = 2 }
		clamp_global_variable = { name = oumma_dawa min = 0 max = 100 }
	}
}

# scope = récit. Le souverain de Kairouan a changé.
oumma_dawa_transfer_effect = {
	save_scope_as = story
	if = {
		limit = { title:c_kairwan.holder.top_liege ?= { oumma_dawa_host_trigger = yes } }
		title:c_kairwan.holder.top_liege = { save_scope_as = new_host }
		make_story_owner = scope:new_host
	}
	else = { end_story = yes }
}

# scope = récit, chaque mois. Le soulèvement n'arrête pas le récit : il continue pendant la guerre.
oumma_dawa_upkeep_effect = {
	save_scope_as = story
	if = {
		limit = {
			story_owner = {
				is_alive = yes
				any_character_war = {
					using_cb = oumma_rival_mahdi_war
					primary_defender = scope:story.story_owner
				}
			}
		}
		if = {
			limit = { NOT = { has_variable = war } }
			set_variable = { name = war value = yes }
			story_owner = { trigger_event = { id = oumma_dawa.0100 days = 5 } }
		}
		else = {
			change_variable = { name = will add = -1 }
			clamp_variable = { name = will min = 0 max = 100 }
		}
		set_variable = { name = dawa value = global_var:oumma_dawa }
	}
	else_if = {
		limit = {
			OR = {
				has_global_variable = oumma_rival_mahdi_done
				current_date >= 930.1.1
				NOT = { exists = title:c_kairwan.holder }
			}
		}
		end_story = yes
	}
	else_if = {
		limit = { NOT = { title:c_kairwan.holder.top_liege ?= story_owner } }
		oumma_dawa_transfer_effect = yes
	}
	else = { set_variable = { name = dawa value = global_var:oumma_dawa } }
}

############################
# Après la victoire
############################

# scope = le Mahdi vainqueur, maître de l'Ifriqiya.
oumma_mahdi_start_effect = {
	save_scope_as = mahdi
	create_story = {
		type = oumma_story_mahdi
		save_scope_as = story
	}
	scope:story = { set_variable = { name = founder value = scope:mahdi } }
	if = {
		limit = { var:oumma_rival_missionary ?= { is_alive = yes } }
		scope:story = { set_variable = { name = missionary value = scope:mahdi.var:oumma_rival_missionary } }
	}
	scope:story = { oumma_mahdi_figures_effect = yes }
	trigger_event = { id = oumma_mahdi.0001 days = 10 }
	# Une autre vie est proposée aux joueurs que cette histoire touche.
	every_player = {
		limit = {
			this != scope:mahdi
			oumma_is_muslim_trigger = yes
		}
		trigger_event = { id = oumma_mahdi.0410 days = 5 }
	}
	""" + lg("mahdi_story_start", "|who=[THIS.Char.GetLogName]") + """}

# scope = récit.
oumma_mahdi_figures_effect = {
	clear_variable_list = figures
	if = {
		limit = { var:missionary ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:missionary }
	}
	if = {
		limit = { story_owner.primary_heir ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = story_owner.primary_heir }
	}
	if = {
		limit = { var:donkey_man ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:donkey_man }
	}
	if = {
		limit = { var:brother ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:brother }
	}
	if = {
		limit = { var:jawhar ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:jawhar }
	}
}

oumma_mahdi_transfer_effect = {
	save_scope_as = story
	if = {
		limit = {
			var:seat.holder ?= {
				is_alive = yes
				is_landed = yes
				dynasty ?= scope:story.var:founder.dynasty
				NOT = { any_owned_story = { story_type = oumma_story_mahdi } }
			}
		}
		var:seat.holder = { save_scope_as = new_host }
		make_story_owner = scope:new_host
		oumma_mahdi_figures_effect = yes
		if = {
			limit = { NOT = { has_variable = heir_reigns } }
			set_variable = { name = heir_reigns value = yes }
			scope:new_host = { trigger_event = { id = oumma_mahdi.0250 days = 3 } }
		}
	}
	# Le siège est perdu, mais l'autre rive tient encore.
	else_if = {
		limit = {
			var:seat = title:k_egypt
			story_owner = {
				is_alive = yes
				has_title = title:k_africa
			}
		}
		set_variable = { name = seat value = title:k_africa }
	}
	# Le royaume est passé à une autre maison.
	else = {
		if = {
			limit = {
				NOT = { has_variable = donkey_war }
				story_owner = { is_alive = yes }
			}
			story_owner = { trigger_event = oumma_mahdi.0390 }
		}
		else_if = {
			limit = { title:d_shiite.holder ?= { is_alive = yes } }
			title:d_shiite.holder = { trigger_event = oumma_mahdi.0390 }
		}
		end_story = yes
	}
}

# scope = récit, chaque mois.
oumma_mahdi_upkeep_effect = {
	save_scope_as = story
	# L'expédition a pris fin sans vainqueur : le maître du Nil a changé.
	if = {
		limit = {
			has_variable = nile_war
			NOT = { has_variable = nile_war_begins }
			story_owner = {
				NOT = { any_character_war = { using_cb = oumma_mahdi_egypt_war } }
			}
		}
		remove_variable = nile_war
	}
	if = {
		limit = { NOT = { var:seat.holder ?= story_owner } }
		oumma_mahdi_transfer_effect = yes
	}
	else = {
		change_variable = { name = fervor add = -0.2 }
		change_variable = { name = order add = 0.1 }
		# Un souverain IA prépare aussi la route, sans hâte : soixante en une quinzaine d'années.
		if = {
			limit = {
				var:phase = 3
				var:nile < 75
				story_owner = {
					is_ai = yes
					title:c_cairo.holder.top_liege ?= { this != root.story_owner.top_liege }
				}
			}
			change_variable = { name = nile add = 0.35 }
		}
		clamp_variable = { name = fervor min = 0 max = 100 }
		clamp_variable = { name = order min = 0 max = 100 }
		clamp_variable = { name = nile min = 0 max = 100 }
		oumma_mahdi_figures_effect = yes
		if = {
			limit = {
				var:fervor <= 15
				NOT = { has_variable = kutama_leaving }
				var:phase < 4
				story_owner = { has_character_modifier = oumma_rival_kutama_state_modifier }
			}
			set_variable = { name = kutama_leaving value = yes days = 120 }
			story_owner = { trigger_event = oumma_mahdi.0115 }
		}
		if = {
			limit = {
				has_variable = donkey_war
				NOT = { has_variable = donkey_war_begins }
				story_owner = {
					NOT = { any_character_war = { using_cb = oumma_mahdi_donkey_war } }
				}
			}
			story_owner = { trigger_event = oumma_mahdi.0310 }
			oumma_mahdi_after_donkey_effect = yes
		}
		# Pendant la guerre, les villes choisissent leur camp, une fois.
		else_if = {
			limit = {
				has_variable = donkey_war
				NOT = { has_variable = donkey_war_begins }
				NOT = { has_variable = cities_chose }
				OR = {
					var:order <= 30
					var:order >= 70
				}
			}
			set_variable = { name = cities_chose value = yes }
			if = {
				limit = { var:order <= 30 }
				story_owner = { trigger_event = oumma_mahdi.0306 }
			}
			else = { story_owner = { trigger_event = oumma_mahdi.0307 } }
		}
	}
}

# scope = récit. Un missionnaire se présente chez un souverain musulman, joueurs d'abord.
oumma_mahdi_send_missionaries_effect = {
	save_scope_as = story
	story_owner = { save_scope_as = mahdi }
	every_player = {
		limit = { oumma_mahdi_dai_target_trigger = yes }
		random = {
			chance = 60
			trigger_event = { id = oumma_mahdi.0400 days = { 5 60 } }
		}
	}
	random_independent_ruler = {
		limit = {
			is_ai = yes
			oumma_mahdi_dai_target_trigger = yes
			highest_held_title_tier >= tier_duchy
		}
		trigger_event = { id = oumma_mahdi.0400 days = { 5 60 } }
	}
}

# scope = souverain fatimide. L'Homme à l'âne : titre temporaire et armée, comme la révolte des Zanj.
oumma_mahdi_donkey_revolt_effect = {
	custom_tooltip = oumma_mahdi_donkey_revolt_tt
	hidden_effect = {
		save_scope_as = defender
		scope:story = {
			set_variable = { name = donkey_war value = yes }
			set_variable = { name = donkey_war_begins value = yes days = 40 }
			var:donkey_man = { save_scope_as = rebel }
		}
		scope:rebel = {
			if = {
				limit = { is_imprisoned = yes }
				release_from_prison = yes
			}
		}
		create_dynamic_title = {
			tier = duchy
			name = oumma_mahdi_donkey_title
			adj = oumma_mahdi_donkey_title_adj
		}
		create_title_and_vassal_change = {
			type = created
			save_scope_as = change
			add_claim_on_loss = no
		}
		scope:new_title = {
			set_capital_county = title:c_tabassa
			set_landless_title = yes
			set_destroy_on_gain_same_tier = yes
			set_no_automatic_claims = yes
			set_can_be_named_after_dynasty = no
			change_title_holder = { holder = scope:rebel change = scope:change }
		}
		resolve_title_and_vassal_change = scope:change
		scope:new_title = {
			generate_coa = yes
			set_variable = { name = temporary_title value = yes }
		}
		scope:rebel = {
			start_war = {
				cb = oumma_mahdi_donkey_war
				target = scope:defender
				target_title = title:k_africa
			}
			spawn_army = {
				name = oumma_mahdi_donkey_army
				levies = oumma_mahdi_donkey_levies
				men_at_arms = { type = light_horsemen stacks = oumma_mahdi_donkey_companies }
				men_at_arms = { type = bowmen stacks = oumma_mahdi_donkey_companies }
				men_at_arms = { type = onager stacks = 2 }
				location = title:c_tabassa.title_province
				uses_supply = no
				inheritable = yes
			}
		}
		""" + lg("donkey_revolt", "|who=[THIS.Char.GetLogName]", 2) + """
	}
}

# scope = souverain fatimide. La ville du Mahdi devient sa capitale.
oumma_mahdi_move_to_mahdia_effect = {
	save_scope_as = founder
	if = {
		limit = {
			NOT = { has_title = title:c_mahdiya }
			title:c_mahdiya.holder ?= { target_is_liege_or_above = scope:founder }
		}
		create_title_and_vassal_change = {
			type = granted
			save_scope_as = change
			add_claim_on_loss = no
		}
		title:c_mahdiya = {
			change_title_holder = {
				holder = scope:founder
				change = scope:change
				take_baronies = yes
			}
		}
		resolve_title_and_vassal_change = scope:change
	}
	if = {
		limit = { has_title = title:c_mahdiya }
		set_realm_capital = title:c_mahdiya
	}
	title:c_mahdiya = {
		add_county_modifier = { modifier = oumma_mahdi_city_modifier }
		change_prosperity_level = 4
	}
}
""")
    A.put("common/scripted_triggers/oumma_mahdi_dai_triggers.txt", """
# scope = souverain chez qui un missionnaire ismaélien peut se présenter.
oumma_mahdi_dai_target_trigger = {
	oumma_is_muslim_trigger = yes
	is_landed = yes
	is_capable_adult = yes
	is_imprisoned = no
	highest_held_title_tier >= tier_county
	NOT = { rite = rite:ismaili }
	NOT = { has_character_flag = oumma_mahdi_met_dai }
}
""")
    for k, fr, en in (
        ("oumma_story_mahdi", "Le Mahdi", "The Mahdi"),
        ("oumma_story_mahdi_desc", "Il devait remplir la terre de justice comme elle avait été remplie d'iniquité. Il a pris Kairouan. Reste à gouverner des hommes qui attendaient la fin des temps.",
         "He was to fill the earth with justice as it had been filled with wrong. He has taken Kairouan. What remains is to govern men who were waiting for the end of time."),
        ("oumma_mahdi_story_info", "Les Kutama veulent un prophète, les villes veulent un roi, et ce qui plaît aux uns fâche les autres. Une génération après la victoire, une grande révolte menacera le royaume : sa taille dépendra de ces deux jauges. Au-delà du désert, l'Égypte attend celui qui aura préparé la route : on peut y aller avant la révolte, ou après, ou jamais. Ce récit passe à vos héritiers.",
         "The Kutama want a prophet, the cities want a king, and what pleases one angers the other. A generation after the victory, a great revolt will threaten the kingdom: its size will depend on these two gauges. Beyond the desert, Egypt waits for the one who has prepared the road: go before the revolt, or after it, or never. This story passes to your heirs."),
        ("oumma_mahdi_figures_label", "Autour du trône", "Around the Throne"),
        ("oumma_mahdi_fervor_label", "Foi des Kutama", "Faith of the Kutama"),
        ("oumma_mahdi_fervor_label_tt", "S'use avec le temps. À 15, les Kutama rentrent chez eux.", "Wears away with time. At 15, the Kutama go home."),
        ("oumma_mahdi_order_label", "Paix de l'Ifriqiya", "Peace of Ifriqiya"),
        ("oumma_mahdi_order_label_tt", "La patience des villes, de leurs savants et de leurs marchands. Elle réduit la grande révolte.", "The patience of the cities, their scholars and their merchants. It shrinks the great revolt."),
        ("oumma_mahdi_donkey_revolt_tt", "#N L'Homme à l'âne descend de l'Aurès#! pour prendre [GetTitleByKey('k_africa').GetName]. Son armée dépend de la paix de l'Ifriqiya et de la foi des Kutama.",
         "#N The Man on the Donkey comes down from the Aures#! to take [GetTitleByKey('k_africa').GetName]. His army depends on the peace of Ifriqiya and the faith of the Kutama."),
        ("oumma_mahdi_donkey_title", "Compagnons de l'Homme à l'âne", "Companions of the Man on the Donkey"),
        ("oumma_mahdi_donkey_title_adj", "des compagnons de l'Homme à l'âne", "Companions'"),
        ("oumma_mahdi_donkey_army", "Compagnons de l'Homme à l'âne", "Companions of the Man on the Donkey"),
        ("nick_oumma_man_on_the_donkey", "l'Homme à l'âne", "the Man on the Donkey"),
    ):
        M.text(k, fr, en)
    A.put("common/nicknames/oumma_mahdi_nicknames.txt", "\nnick_oumma_man_on_the_donkey = {}\n")

    rows = (
        ("oumma_dawa_watchtowers_modifier", "martial_positive", "defender_advantage = 5\nlevy_reinforcement_rate = 0.15",
         "Forts au pied de la montagne", "Forts Below the Mountain", "Des garnisons surveillent les vallées des Kutama.", "Garrisons watch the valleys of the Kutama."),
        ("oumma_dawa_penitent_modifier", "piety_positive", "monthly_piety = 1\nclergy_opinion = 10\nstress_gain_mult = 0.1",
         "Souverain repenti", "Penitent Ruler", "Le vin a coulé dans la cour du palais, devant tout Kairouan.", "The wine was poured out in the palace courtyard, before all of Kairouan."),
        ("oumma_mahdi_city_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.25\nprosperity_growth_factor = 0.3\npopular_opinion_add = 10",
         "La ville du Mahdi", "City of the Mahdi", "Une presqu'île, une seule porte, des greniers creusés dans le roc et un port taillé dans la falaise.", "A peninsula, a single gate, granaries dug in the rock and a harbor cut into the cliff."),
        ("oumma_mahdi_walls_modifier", "martial_positive", "defender_advantage = 6\ncontrolled_province_advantage = 4",
         "Derrière les murs de Mahdia", "Behind the Walls of Mahdia", "La mer nourrit la ville, et la porte de fer ferme le reste du monde.", "The sea feeds the city, and the iron gate shuts out the rest of the world."),
        ("oumma_mahdi_tolerance_modifier", "learning_positive", "different_faith_opinion = 10\nclergy_opinion = 5\nmonthly_piety_gain_mult = -0.1",
         "Chacun sa prière", "To Each His Prayer", "Les savants malikites enseignent encore à Kairouan.", "The Maliki scholars still teach in Kairouan."),
        ("oumma_mahdi_strict_modifier", "piety_positive", "monthly_piety_gain_mult = 0.2\ndifferent_faith_opinion = -15\ndread_baseline_add = 15",
         "Une seule prière", "One Prayer Only", "L'appel à la prière a changé, et l'on surveille ceux qui n'y répondent pas.", "The call to prayer has changed, and those who do not answer it are watched."),
        ("oumma_mahdi_east_modifier", "martial_positive", "levy_size = 0.15\nmen_at_arms_maintenance = -0.1\nmonthly_prestige_gain_mult = 0.1",
         "La marche vers l'Orient", "The March to the East", "L'Égypte d'abord, puis Bagdad. Les Kutama ont recommencé à compter les étapes.", "Egypt first, then Baghdad. The Kutama have begun counting the marches again."),
        ("oumma_mahdi_fleet_modifier", "stewardship_positive", "domain_tax_mult = 0.15\nmonthly_prestige_gain_mult = 0.1",
         "La flotte de Mahdia", "The Fleet of Mahdia", "Les navires du calife rentrent chargés.", "The caliph's ships come home laden."),
        ("oumma_mahdi_zirid_modifier", "diplomacy_positive", "levy_size = 0.1\nvassal_opinion = -5",
         "Dette envers les Sanhaja", "Debt to the Sanhaja", "Ils sont venus quand tout était perdu. Ils ne l'oublieront pas, et ils le rappelleront.", "They came when all was lost. They will not forget it, nor let anyone else."),
        ("oumma_mahdi_desertion_modifier", "martial_negative", "martial = -6\nknight_effectiveness_mult = -0.5",
         "Camps désertés", "Deserted Camps", "Chaque matin, il y a des couvertures en moins.", "Every morning, there are fewer blankets."),
        ("oumma_mahdi_promise_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.1\nmonthly_legitimacy_add = 0.3",
         "La promesse tenue", "The Promise Kept", "La maison du Mahdi a survécu à la prophétie, au doute et à la révolte.", "The house of the Mahdi has outlived prophecy, doubt and revolt."),
        ("oumma_mahdi_secret_circle_modifier", "learning_positive", "learning = 2\nintrigue = 1\nclergy_opinion = -10",
         "Séances de sagesse", "Sessions of Wisdom", "Le soir, un visiteur explique le sens caché des mots ordinaires.", "In the evening, a visitor explains the hidden meaning of ordinary words."),
    )
    A.put("common/modifiers/oumma_mahdi_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        M.text(k, fr, en)
        M.text(k + "_desc", dfr, den)


###############################################################################
# 2. Guerre de l'Homme à l'âne
###############################################################################

def war():
    lg = lambda e, x="", n=3: log(e, x).replace("\n", "\n" + "\t" * n).rstrip("\t")  # noqa: E731
    A.put("common/casus_belli_types/oumma_mahdi_casus_belli.txt", """
# Modèles : fp3_zanj_rebellion_war (attaquant sans terre, titre temporaire) et oumma_rival_mahdi_war (prise du royaume).
oumma_mahdi_donkey_war = {
	icon = peasant_war
	group = event
	ai = no
	allow_hostages = no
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
	max_defender_score_from_battles = 100
	max_attacker_score_from_occupation = 150
	max_defender_score_from_occupation = 50
	full_occupation_by_defender_gives_victory = no
	attacker_capital_gives_war_score = no
	defender_ticking_warscore_delay = { months = 18 }
	white_peace_possible = no

	should_invalidate = {
		scope:defender = { NOT = { has_title = title:k_africa } }
	}
	on_invalidated_desc = oumma_mahdi_donkey_war_invalidated
	on_invalidated = {
		scope:attacker = { oumma_guard_clean_title_effect = yes }
	}

	on_declaration = { on_declared_war = yes }

	on_victory_desc = oumma_mahdi_donkey_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		custom_tooltip = oumma_mahdi_donkey_war_victory_tt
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
					scope:attacker = { is_landed = no }
					title:c_kairwan.holder ?= { target_is_same_character_or_above = scope:defender }
				}
				title:c_kairwan = {
					change_title_holder = { holder = scope:attacker change = scope:spoils take_baronies = yes }
				}
			}
			if = {
				limit = { title:k_africa.holder ?= scope:defender }
				title:k_africa = {
					change_title_holder = { holder = scope:attacker change = scope:spoils }
				}
			}
			resolve_title_and_vassal_change = scope:spoils
			scope:attacker = {
				if = {
					limit = { is_landed = yes }
					oumma_guard_clean_title_effect = yes
					if = {
						limit = { NOT = { government_has_flag = government_is_clan } }
						change_government = clan_government
					}
				}
			}
			scope:defender = {
				trigger_event = { id = oumma_mahdi.0311 days = 2 }
				random_owned_story = {
					limit = { story_type = oumma_story_mahdi }
					end_story = yes
				}
			}
			""" + lg("donkey_war", "|won_by=rebels") + """
		}
	}

	# Interdite par white_peace_possible, mais le jeu exige le texte au chargement.
	on_white_peace_desc = oumma_mahdi_donkey_war_white_peace_desc

	on_defeat_desc = oumma_mahdi_donkey_war_defeat_desc
	on_defeat = {
		on_defeat_effect = yes
		scope:attacker = { oumma_guard_clean_title_effect = yes }
		scope:defender = {
			add_prestige = 700
			hard_imprison_character_effect = {
				TARGET = scope:attacker
				IMPRISONER = scope:defender
			}
		}
		hidden_effect = {
			scope:defender = {
				trigger_event = { id = oumma_mahdi.0310 days = 2 }
				random_owned_story = {
					limit = { story_type = oumma_story_mahdi }
					oumma_mahdi_after_donkey_effect = yes
				}
			}
			""" + lg("donkey_war", "|won_by=fatimids") + """
		}
	}

	transfer_behavior = transfer
	on_primary_attacker_death = inherit
	on_primary_defender_death = inherit
	attacker_allies_inherit = yes
	defender_allies_inherit = yes

	war_name = "OUMMA_MAHDI_DONKEY_WAR_NAME"
	war_name_base = "OUMMA_MAHDI_DONKEY_WAR_NAME"
	cb_name = "OUMMA_MAHDI_DONKEY_WAR_NAME"
	interface_priority = 80
	attacker_wargoal_percentage = 0.8
}
""")
    for k, fr, en in (
        ("oumma_mahdi_donkey_war", "Révolte de l'Homme à l'âne", "Revolt of the Man on the Donkey"),
        ("OUMMA_MAHDI_DONKEY_WAR_NAME", "$oumma_mahdi_donkey_war$", "$oumma_mahdi_donkey_war$"),
        ("oumma_mahdi_donkey_war_invalidated", "La révolte de l'Homme à l'âne a pris fin.", "The revolt of the Man on the Donkey has ended."),
        ("oumma_mahdi_donkey_war_victory_desc", "Les révoltés prennent l'Ifriqiya à la maison du Mahdi.", "The rebels take Ifriqiya from the house of the Mahdi."),
        ("oumma_mahdi_donkey_war_victory_tt", "[attacker.GetShortUIName|U] prend [GetTitleByKey('k_africa').GetName] et les terres de [defender.GetShortUIName] qui en dépendent", "[attacker.GetShortUIName|U] takes [GetTitleByKey('k_africa').GetName] and the lands of [defender.GetShortUIName] that belong to it"),
        ("oumma_mahdi_donkey_war_white_peace_desc", "Les deux camps déposent les armes.", "Both sides lay down their arms."),
        ("oumma_mahdi_donkey_war_defeat_desc", "La révolte est écrasée et son chef capturé.", "The revolt is crushed and its leader captured."),
    ):
        M.text(k, fr, en)


###############################################################################
# 3. Évènements d'avant
###############################################################################

def dawa_events():
    ev = A.ev
    ev(1, ("Un homme du Yémen", "A Man from Yemen"),
       ("Mon percepteur est rentré de la montagne les mains vides et l'air songeur. Les Kutama ne refusent pas l'impôt, explique-t-il. Ils disent qu'ils le gardent pour quelqu'un. Un étranger vit parmi eux, un homme sobre, qui ne prend ni femme ni cadeau et rend la justice sous un arbre. Des pèlerins l'ont ramené de La Mecque comme on ramène un remède. « Et ce quelqu'un ? » Le percepteur hésite. « Ils disent qu'il est déjà né. »",
        "My tax collector has come back from the mountains with empty hands and a thoughtful look. The Kutama do not refuse the tax, he explains. They say they are keeping it for someone. A stranger lives among them, a sober man who accepts neither wife nor gift, and gives justice under a tree. Pilgrims brought him back from Mecca, as one brings back a remedy. \"And this someone?\" The collector hesitates. \"They say he is already born.\""),
       [
           opt("Envoyez mes meilleurs savants débattre avec lui.", "Send my best scholars to debate him.", later(2, "oumma_dawa", "{ 60 120 }"), 45, "ai_value_modifier = { ai_rationality = 0.3 }"),
           opt("Envoyez cent cavaliers.", "Send a hundred riders.",
               A.duel(1, "b", "martial", "scope:preacher",
                      ("Ils reviennent avec l'impôt, et la moitié des hommes", "They return with the tax, and half the men", "add_gold = medium_gold_value\n" + D(-15)),
                      ("La montagne les a gardés, chevaux compris", "The mountain kept them, horses and all", D(15) + "add_prestige = medium_prestige_loss\n")), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Un ermite de plus. La montagne en est pleine.", "One more hermit. The mountains are full of them.", D(10) + "add_stress = minor_stress_loss\n", 40),
       ], left=("root", "personality_cynical"), right=("scope:preacher", "preaching_no_book"), theme="faith", trigger=GT + "scope:story.var:preacher ?= { is_alive = yes }\n", immediate=PRE)

    ev(2, ("La dispute sous l'arbre", "The Debate Under the Tree"),
       ("Mes savants sont partis à douze, avec des mulets chargés de livres. Le prêcheur les a reçus avec du lait et des dattes. Il a écouté sans interrompre. Puis il a posé une seule question : « Si votre émir est juste, pourquoi êtes-vous venus avec des gardes ? » Le plus vieux de mes juristes me raconte la scène en regardant ses mains. Ils ne sont que neuf à être revenus.",
        "Twelve of my scholars set out, with mules laden with books. The preacher received them with milk and dates. He listened without interrupting. Then he asked a single question: \"If your emir is just, why did you come with guards?\" The oldest of my jurists tells me this while looking at his hands. Only nine of them came back."),
       [
           opt("Je lui répondrai moi-même, par écrit, et on lira ma lettre dans chaque mosquée.", "I will answer him myself, in writing, and every mosque will read my letter.",
               A.duel(2, "a", "learning", "scope:preacher",
                      ("La lettre circule, et les villes sourient de l'ermite", "The letter circulates, and the cities smile at the hermit", D(-20) + "add_piety = medium_piety_gain\n"),
                      ("Il la fait lire aux Kutama, ligne par ligne, et ils rient", "He has it read to the Kutama, line by line, and they laugh", D(15) + "add_prestige = minor_prestige_loss\n")), 45),
           opt("Où sont les trois autres ?", "Where are the other three?", D(5) + stress(paranoid="-minor") + "add_intrigue_lifestyle_xp = 500\n", 35),
           opt("Interdire son nom.", "Forbid his name.", D(10) + "add_dread = minor_dread_gain\n", 25),
       ], left=("root", "worry"), right=("scope:preacher", "debating"), theme="debate", bg="study", trigger=GT + "scope:story.var:preacher ?= { is_alive = yes }\n", immediate=PRE)

    ev(10, ("La tête du prêcheur", "The Preacher's Head"),
       ("Le chef kutama est venu seul, de nuit, par la porte des cuisines. Il est maigre, orgueilleux et ruiné : ses clients ne lui baisent plus la main, ils baisent celle de l'étranger. « Je sais où il dort », dit-il. Il veut mille dinars et le gouvernement de sa vallée. Il ne s'est pas assis. Chez les siens, on ne s'assied pas quand on vend quelqu'un.",
        "The Kutama chieftain came alone, by night, through the kitchen door. He is thin, proud and ruined: his clients no longer kiss his hand, they kiss the stranger's. \"I know where he sleeps,\" he says. He wants a thousand dinars and the government of his valley. He has not sat down. Among his people, a man does not sit when he is selling someone."),
       [
           opt("Mille dinars. La moitié maintenant.", "A thousand dinars. Half of it now.",
               pay("medium") + A.duel(10, "a", "intrigue", "scope:preacher",
                      ("Le prêcheur s'enfuit blessé, et trois villages se rendent", "The preacher flees wounded, and three villages submit", D(-30) + "scope:preacher = { increase_wounds_no_death_effect = { REASON = fight } }\n"),
                      ("On vous renvoie les dinars, dans la bouche du chef", "The dinars come back to you, in the chieftain's mouth", D(20) + "add_stress = medium_stress_gain\n"), base=45), 55, poor("medium"), can_pay("medium")),
           opt("Sa vallée, oui. Pour qu'il y reste et qu'il écoute.", "His valley, yes. Provided he stays there and listens.", D(-10) + "add_prestige = minor_prestige_loss\n", 40),
           opt("Je n'achète pas mes victoires.", "I do not buy my victories.", D(5) + "add_prestige = medium_prestige_gain\n" + stress(honest="-minor", brave="-minor"), 25, "ai_value_modifier = { ai_honor = 0.5 }"),
       ], left=("root", "scheme"), theme="intrigue", bg="corridor_night", trigger=GT + has("preacher"), immediate=PRE, once=True)

    ev(11, ("Le vin de l'émir", "The Emir's Wine"),
       ("Il ne prêche plus seulement contre Bagdad. Il prêche contre moi. Mes coupes, mes chanteuses, ce que j'ai fait à mes frères ou ce qu'on dit que j'ai fait : tout y est, avec des chiffres. Le pire est que les gens de Kairouan, qui détestent les hérétiques, hochent la tête en écoutant. L'imam de la grande mosquée me demande une audience. Il a cet air doux qu'on prend avec les malades.",
        "He no longer preaches only against Baghdad. He preaches against me. My cups, my singing girls, what I did to my kin or what they say I did: it is all there, with figures. The worst of it is that the people of Kairouan, who hate heretics, nod as they listen. The imam of the great mosque requests an audience. He wears that gentle look one keeps for the sick."),
       [
           opt("Qu'on vide les jarres dans la cour, devant tout le monde.", "Pour out the jars in the courtyard, before everyone.", D(-20) + V(15) + "add_piety = major_piety_gain\n" + cmod("oumma_dawa_penitent_modifier", 10) + stress(drunkard="major", temperate="-major", zealous="-medium", arrogant="medium"), 40),
           opt("Remettre les taxes que la Loi ne prévoit pas.", "Lift the taxes that the Law does not allow.", pay("medium") + D(-15) + V(10) + legit("minor_legitimacy_gain") + stress(greedy="medium", generous="-minor"), 40, poor("medium"), can_pay("medium")),
           opt("Que l'imam boive avec moi. Nous verrons son air doux.", "Let the imam drink with me. We shall see about that gentle look.", D(20) + V(-15) + "add_piety = major_piety_loss\nadd_stress = medium_stress_loss\n", 15),
       ], left=("root", "drink_goblet"), theme="faith", bg="relaxing_room", trigger=GT, once=True)

    ev(12, ("Mila est tombée", "Mila Has Fallen"),
       ("Ils n'ont pas donné l'assaut. Ils ont campé devant la ville et chanté, trois nuits de suite, et le quatrième matin quelqu'un a ouvert la porte. Le gouverneur est parti avec sa famille, à pied, et personne ne lui a fait de mal. C'est ce détail que mes officiers n'arrivent pas à avaler. On sait combattre des pillards. Mais que fait-on d'une armée qui rend les chèvres ?",
        "They did not storm the walls. They camped before the town and sang, three nights in a row, and on the fourth morning someone opened the gate. The governor left with his family, on foot, and nobody harmed him. That is the detail my officers cannot swallow. They know how to fight looters. But what does one do with an army that gives back the goats?"),
       [
           opt("Reprendre la ville avant la neige.", "Retake the town before the snow.",
               pay("medium") + A.duel(12, "a", "martial", "scope:preacher",
                      ("La bannière blanche est descendue du minaret", "The white banner comes down from the minaret", D(-25) + "add_prestige = major_prestige_gain\n"),
                      ("L'armée fond dans les défilés, sans grande bataille", "The army melts away in the passes, without a real battle", D(15) + "add_prestige = major_prestige_loss\n")), 50, poor("medium") + "\nai_value_modifier = { ai_boldness = 0.3 }", can_pay("medium")),
           opt("Bâtir des forts et fermer les vallées.", "Build forts and close off the valleys.", pay("major") + D(-10) + cmod("oumma_dawa_watchtowers_modifier", 15), 50, poor("major"), can_pay("major")),
           opt("Mila est loin. Rapprochez la cour de la mer.", "Mila is far away. Move the court closer to the sea.", D(20) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_loss\n", 20),
       ], left=("root", "anger"), right=("scope:preacher", "marshal"), theme="war", bg="wilderness_mountains", trigger=GT + has("preacher"), immediate=PRE, once=True)

    ev(13, ("Les mains le long du corps", "Hands at the Sides"),
       ("Un geste, pendant la prière, un seul. Les mains qui restent le long du corps au lieu de se croiser. [convert.GetFirstName] a vu que j'avais vu. Après, dans le couloir, nous avons parlé du temps et des chevaux, et nous avions tous les deux la gorge sèche. Combien sont-ils, dans ce palais, à garder leurs mains le long du corps quand je ne regarde pas ?",
        "One gesture, during prayer, only one. The hands that hang at the sides instead of folding. [convert.GetFirstName] saw that I had seen. Afterward, in the corridor, we spoke of the weather and of horses, and both our throats were dry. How many are there in this palace who let their hands hang when I am not looking?"),
       [
           opt("Lui parler franchement, ce soir, sans témoin.", "Speak openly, tonight, without a witness.",
               A.duel(13, "a", "diplomacy", "scope:convert",
                      ("Des noms sont donnés, avec des larmes", "Names are given, with tears", D(-15) + like("convert", "grateful", 30)),
                      ("Le lendemain, son lit est vide", "The next day, there is an empty bed", D(10) + "scope:convert = { move_to_pool = yes }\n")) + stress(compassionate="-minor"), 45),
           opt("En prison, et qu'on l'interroge.", "To prison, and have the questions asked there.", D(-20) + "rightfully_imprison_character_effect = {\n\tTARGET = scope:convert\n\tIMPRISONER = root\n}\nadd_dread = medium_dread_gain\n" + stress(compassionate="medium", trusting="medium"), 30, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
           opt("Je n'ai rien vu.", "I saw nothing.", D(10) + "add_stress = minor_stress_gain\n", 30),
       ], left=("root", "paranoia"), right=("scope:convert", "prayer"), theme="faith", bg="temple",
       trigger=GT + "any_courtier = {\n\tis_adult = yes\n\tis_imprisoned = no\n\toumma_is_muslim_trigger = yes\n\tNOT = { this = root.primary_spouse }\n}",
       immediate="random_courtier = {\n\tlimit = {\n\t\tis_adult = yes\n\t\tis_imprisoned = no\n\t\toumma_is_muslim_trigger = yes\n\t\tNOT = { this = root.primary_spouse }\n\t}\n\tweight = {\n\t\tbase = 1\n\t\tmodifier = { add = 20 house ?= root.house }\n\t}\n\tsave_scope_as = convert\n}\n", once=True)

    ev(14, ("La dernière revue de Raqqada", "The Last Review at Raqqada"),
       ("Quarante mille hommes, me dit-on. J'en compte moins. Les cavaliers arabes ont de belles robes et de vieux griefs, les gardes noirs n'ont pas été payés depuis l'été, et mon meilleur général a demandé hier, d'un ton léger, si l'Égypte était agréable en hiver. Là-bas, dans la montagne, on ne passe pas de revues. On compte les jours.",
        "Forty thousand men, they tell me. I count fewer. The Arab horsemen have fine robes and old grievances, the black guards have not been paid since summer, and yesterday my best general asked, in a light tone, whether Egypt was pleasant in winter. Over there, in the mountains, they hold no reviews. They count the days."),
       [
           opt("Payez tout le monde. Tout de suite, tout.", "Pay everyone. Now, in full.", pay("major") + D(-15) + V(15) + cmod("oumma_dawa_watchtowers_modifier", 10), 55, poor("major"), can_pay("major")),
           opt("Le général restera à mes côtés. Il n'ira pas en Égypte.", "The general will stay by my side. He will not see Egypt.", D(-5) + "add_dread = medium_dread_gain\n" + stress(trusting="minor", paranoid="-medium"), 40),
           opt("Préparez trente chameaux, sans bruit.", "Ready thirty camels, quietly.", D(15) + V(-15) + setv("camels") + "add_gold = medium_gold_value\nadd_prestige = major_prestige_loss\n" + stress(brave="major", craven="-medium"), 15, "ai_value_modifier = { ai_boldness = -0.5 }"),
       ], left=("root", "marshal"), theme="war", bg="army_camp", trigger=GT + "current_date >= 904.1.1", once=True)

    ev(15, ("Le percepteur ne monte plus", "The Collector Climbs No More"),
       ("Trois vallées de plus. On n'y trouve plus un voleur, plus une jarre de vin, plus un sceau à mon nom. Les hommes y donnent au prêcheur le cinquième de leurs biens et l'appellent « le dépôt ». Un dépôt, cela se rend à son propriétaire. J'aimerais savoir ce qu'ils feront de moi le jour où le propriétaire viendra.",
        "Three more valleys. Not a thief is to be found there anymore, nor a jar of wine, nor a seal bearing my name. The men give the preacher a fifth of their goods and call it \"the deposit\". A deposit is returned to its owner. I would like to know what they intend to do with me on the day the owner comes."),
       [
           opt("Fermez les marchés de la plaine aux Kutama.", "Close the markets of the plain to the Kutama.", D(-10) + "remove_short_term_gold = minor_gold_value\n", 40),
           opt("Offrez la même justice dans mes villes.", "Offer the same justice in my own cities.", pay("minor") + D(-10) + V(10) + legit("miniscule_legitimacy_gain") + stress(just="-minor", arbitrary="minor"), 40, "", can_pay("minor")),
           opt("L'an prochain. Il y a plus pressé.", "Next year. There are more pressing matters.", D(10), 40),
       ], left=("root", "personality_rational"), theme="stewardship", bg="council_chamber", trigger=GT + "NOT = { has_character_flag = oumma_dawa_collector }", immediate="add_character_flag = { flag = oumma_dawa_collector years = 4 }\n")

    # Bagdad -------------------------------------------------------------------
    BT = "exists = scope:story\nhas_title = title:d_sunni\nis_landed = yes\n"

    def step(n):
        return f"hidden_effect = {{ set_global_variable = {{ name = oumma_dawa_hunt value = {n} }} }}\n"

    ev(20, ("Le marchand de Salamiyya", "The Merchant of Salamiyya"),
       ("Il vend des étoffes, à la lisière du désert de Syrie. Il paie ses taxes, il prête sans intérêt, il a des amis partout et des clients nulle part. Mon maître de poste a fini par trouver cela curieux. Des lettres partent de chez lui vers le Yémen, la Perse, le Maghreb, et toutes commencent par la même salutation, celle que l'on réserve à un imam.",
        "He sells cloth, at the edge of the Syrian desert. He pays his taxes, he lends without interest, he has friends everywhere and customers nowhere. My postmaster finally came to find this curious. Letters leave his house for Yemen, Persia, the Maghreb, and all of them open with the same greeting, the one kept for an imam."),
       [
           opt("Arrêtez-le. Avant ce soir.", "Arrest him. Before tonight.",
               A.duel(20, "a", "intrigue", "decent_skill_rating",
                      ("La maison est vide, mais le coffre à lettres est plein", "The house is empty, but the letter chest is full", D(-20) + step(1) + "add_prestige = medium_prestige_gain\n"),
                      ("Le pain est encore chaud", "The bread is still warm", D(5) + step(1))), 50),
           opt("Ne le touchez pas. Lisez ses lettres.", "Do not touch him. Read his letters.", D(-10) + step(1) + "add_intrigue_lifestyle_xp = 1000\n" + stress(patient="-minor", impatient="minor"), 40),
           opt("Un drapier. Vous me réveillez pour un drapier.", "A draper. You woke me for a draper.", D(10) + step(9), 25),
       ], left=("root", "reading"), theme="intrigue", bg="study", trigger=BT + "NOT = { has_global_variable = oumma_dawa_hunt }")

    ev(21, ("Un voyageur sur le Nil", "A Traveler on the Nile"),
       ("On l'a vu en Égypte, déguisé en négociant, avec un garçon, une vieille servante et beaucoup trop de bagages. Mon gouverneur l'a interrogé pendant une heure, puis l'a laissé repartir. Le rapport est impeccable. Il manque seulement la raison pour laquelle le gouverneur a fait bâtir, le mois suivant, un pavillon neuf dans son jardin.",
        "He was seen in Egypt, dressed as a trader, with a boy, an old servant and far too much baggage. The governor questioned him for an hour, then let him go on his way. The report is flawless. It lacks only the reason why, the following month, the governor had a new pavilion built in his garden."),
       [
           opt("Des cavaliers sur toutes les routes de l'Ouest.", "Riders on every road to the west.", pay("medium") + D(-15) + step(2), 50, poor("medium"), can_pay("medium")),
           opt("Que le gouverneur partage son pavillon avec le trésor.", "Let the governor share his pavilion with the treasury.", "add_gold = medium_gold_value\n" + D(5) + step(2) + stress(greedy="-minor", just="minor"), 35),
           opt("Il fuit vers le désert. Laissons-le au désert.", "He is fleeing into the desert. Leave him to the desert.", D(10) + step(2), 30),
       ], left=("root", "personality_cynical"), theme="travel", bg="council_chamber", trigger=BT + "global_var:oumma_dawa_hunt ?= 1")

    ev(22, ("Le prisonnier de Sijilmasa", "The Prisoner of Sijilmasa"),
       ("Au bout du monde, là où l'or sort du désert, l'émir de Sijilmasa a mis un marchand en résidence. Il hésite. L'homme est généreux, bien né, et ne répond jamais tout à fait aux questions. Ma lettre lui dira qui il héberge. Mais il faut quatre mois pour aller à Sijilmasa, et l'on murmure que l'armée des Kutama a déjà pris cette route.",
        "At the end of the world, where gold comes out of the desert, the emir of Sijilmasa has placed a merchant under house arrest. He hesitates. The man is generous, well born, and never quite answers a question. My letter will tell the emir whom he is sheltering. But Sijilmasa is four months away, and it is whispered that the army of the Kutama has already taken that road."),
       [
           opt("Mon meilleur courrier, et le sceau du calife.", "My best courier, and the caliph's seal.",
               A.duel(22, "a", "diplomacy", "decent_skill_rating",
                      ("L'émir obéit, et l'imam caché est mis au secret", "The emir obeys, and the hidden imam is locked away", D(-25) + step(9) + legit("minor_legitimacy_gain")),
                      ("L'émir obéit trop tard", "The emir obeys too late", D(5) + step(9))), 50),
           opt("Publier partout que cet homme est un imposteur, fils de forgeron.", "Proclaim everywhere that the man is an impostor, a blacksmith's son.", D(-10) + step(9) + "add_piety = minor_piety_loss\n" + stress(honest="medium", deceitful="-minor"), 45),
           opt("Prier. Le reste est trop loin.", "Pray. The rest is too far away.", D(10) + "add_piety = medium_piety_gain\n" + step(9), 25),
       ], left=("root", "worry"), theme="prison", bg="throne_room", trigger=BT + "global_var:oumma_dawa_hunt ?= 2")

    A.hidden(9980, "scope:story = { oumma_dawa_transfer_effect = yes }\n", trigger="exists = scope:story", scope="landed_title")


###############################################################################
# 4. Évènements d'après
###############################################################################

def mahdi_events():
    ev = M.ev
    NS = "oumma_mahdi"
    # La promesse --------------------------------------------------------------
    ev(1, ("L'attendu", "The Awaited One"),
       ("Ils ont vidé les rues pour me voir et maintenant ils se taisent. Je sais ce qu'ils cherchent sur mon visage : un grain de beauté, une lumière, un signe décrit dans un livre. Pendant des années j'ai été un nom que l'on chuchotait. Un nom ne transpire pas, ne boite pas après une longue étape. Au premier rang, un vieux Kutama pleure et tend la main vers ma botte. Il a perdu deux fils pour m'amener jusqu'ici.",
        "They emptied the streets to see me, and now they are silent. I know what they are looking for in my face: a mole, a light, a sign described in some book. For years I was a name that people whispered. A name does not sweat, does not limp after a long march. In the front row, an old Kutama weeps and stretches a hand toward my boot. He lost two sons to bring me here."),
       [
           opt("Je remplirai la terre de justice.", "I will fill the earth with justice.", F(15) + O(-5) + "add_piety = major_piety_gain\n" + stress(honest="minor", zealous="-medium"), 45),
           opt("La justice commence demain, au tribunal, à l'aube.", "Justice begins tomorrow, in court, at dawn.", O(15) + legit("medium_legitimacy_gain") + stress(just="-medium"), 45),
           opt("Descendre de cheval. Relever le vieil homme.", "Dismount. Raise the old man to his feet.", F(10) + O(5) + "add_prestige = medium_prestige_gain\n" + stress(compassionate="-medium", arrogant="medium"), 40, "ai_value_modifier = { ai_compassion = 0.5 }"),
       ], left=("root", "personality_honorable"), right=("scope:missionary", "ecstasy"), theme="faith", bg="courtyard", trigger=GT, immediate=MIS)

    ev(101, ("L'appel à la prière", "The Call to Prayer"),
       ("À Kairouan, on m'obéit et l'on ne me croit pas. Les savants malikites se lèvent quand j'entre, exactement aussi bas que le veut l'usage. Vendredi, l'appel devra contenir les mots de ma famille : « Venez à la meilleure des œuvres. » Le vieux muezzin a répondu qu'il était enroué. Il est enroué depuis trois semaines, et la ville entière prend de ses nouvelles.",
        "In Kairouan, I am obeyed and not believed. The Maliki scholars rise when I enter, exactly as far as custom requires. On Friday, the call must include the words of my family: \"Come to the best of works.\" The old muezzin replied that he was hoarse. He has been hoarse for three weeks now, and the whole city asks after his health."),
       [
           opt("Un autre muezzin. Et des gardes au pied du minaret.", "Another muezzin. And guards at the foot of the minaret.", F(15) + O(-20) + cmod("oumma_mahdi_strict_modifier", 15) + stress(zealous="-medium", compassionate="minor"), 40, "ai_value_modifier = { ai_zeal = 0.5 }"),
           opt("Que Kairouan prie comme ses pères. Mon palais priera comme les miens.", "Let Kairouan pray as its fathers did. My palace will pray as mine did.", O(20) + F(-15) + cmod("oumma_mahdi_tolerance_modifier", 15) + stress(zealous="medium", cynical="-minor"), 45),
           opt("Convoquer les savants. Une nuit de débat, portes fermées.", "Summon the scholars. One night of debate, behind closed doors.",
               M.duel(101, "c", "learning", "decent_skill_rating",
                      ("À l'aube, deux d'entre eux restent pour poser d'autres questions", "At dawn, two of them stay behind to ask more questions", F(5) + O(15) + "add_piety = medium_piety_gain\n"),
                      ("À l'aube, l'un d'eux récite votre défaite sur le parvis", "At dawn, one of them recites your defeat on the forecourt", F(-10) + O(-10) + "add_piety = medium_piety_loss\n")), 35),
       ], left=("root", "disapproval"), theme="faith", bg="temple", trigger=GT, once=True)

    ev(102, ("La part des Kutama", "The Share of the Kutama"),
       ("Ils ont marché pieds nus dans la neige pour moi. À présent ils campent dans les jardins de Raqqada, ils cuisinent sous les orangers, et leurs cheikhs demandent poliment quand commencera le partage. L'un veut un palais. L'autre voudrait que les riches de Kairouan soient chassés, puisque ce sont des mécréants, n'est-ce pas ? C'est ce qu'on leur avait dit.",
        "They walked barefoot in the snow for me. Now they camp in the gardens of Raqqada, cook under the orange trees, and their sheikhs politely ask when the sharing will begin. One wants a palace. Another would like the rich of Kairouan driven out, since they are unbelievers, are they not? That is what they had been told."),
       [
           opt("L'or, à parts égales. Sur ma cassette.", "Gold, in equal shares. From my own purse.", pay("major") + F(20) + O(5), 45, poor("major"), can_pay("major")),
           opt("Les maisons des anciens émirs. Pas celles des marchands.", "The houses of the old emirs. Not those of the merchants.", F(10) + O(-5), 50),
           opt("La récompense est auprès de Dieu.", "The reward is with God.", F(-20) + O(10) + stress(generous="medium", greedy="-minor"), 25),
           opt("Une nuit. Une seule. Et je n'en saurai rien.", "One night. Only one. And I will know nothing of it.", F(15) + O(-30) + "add_gold = medium_gold_value\nadd_dread = medium_dread_gain\ntitle:c_kairwan = { change_prosperity_level = -2 }\n" + stress(compassionate="major", just="major", callous="-minor"), 8, "ai_value_modifier = { ai_compassion = -0.4 }"),
       ], left=("root", "thinking"), theme="stewardship", bg="garden", trigger=GT, once=True)

    ev(103, ("Est-ce bien lui ?", "Is It Truly He?"),
       ("[missionary.GetFirstName|U] m'a tout donné : une armée, une ville, un trône où il ne s'est jamais assis. Il attendait un homme qui lirait dans les cœurs. J'ai lu, moi, dans les registres, et j'ai repris l'impôt qu'il avait aboli. Hier, son frère a dit devant trente cheikhs : « Le Mahdi imprime son sceau dans la pierre. Qu'il nous montre. » [missionary.GetFirstName|U] n'a pas protesté. Il a regardé le sol.",
        "[missionary.GetFirstName|U] gave me everything: an army, a city, a throne he never once sat upon. He was waiting for a man who would read hearts. I read the ledgers instead, and brought back the tax he had abolished. Yesterday, before thirty sheikhs, his brother said: \"The Mahdi presses his seal into stone. Let him show us.\" [missionary.GetFirstName|U] did not object. He looked at the ground."),
       [
           opt("Le recevoir seul. Lui rappeler les années de prison.", "Receive him alone. Remind him of the years in prison.",
               M.duel(103, "a", "diplomacy", "scope:missionary",
                      ("Il pleure, et demande pardon d'avoir douté", "He weeps, and asks forgiveness for doubting", F(20) + like("missionary", "trust", 40) + setv("missionary_loyal")),
                      ("« Je ne sais plus qui j'ai délivré », dit-il", "\"I no longer know whom I set free,\" he says", F(-10) + later(104, NS, "{ 60 150 }"))), 40, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Le couvrir d'honneurs, et l'éloigner de l'armée.", "Shower him with honors, and keep him away from the army.", pay("medium") + F(-5) + O(5) + later(104, NS, "{ 120 240 }"), 35, poor("medium"), can_pay("medium")),
           opt("Il en sait trop, et il est trop aimé.", "He knows too much, and is loved too well.", later(105, NS, "{ 10 30 }") + stress(compassionate="medium", honest="medium", paranoid="-medium"), 35, "ai_value_modifier = { ai_honor = -0.5 }"),
       ], left=("root", "worry"), right=("scope:missionary", "shame"), theme="faith", bg="corridor_day", trigger=GT + has("missionary"), immediate=MIS)

    ev(104, ("Le serment des tentes", "The Oath in the Tents"),
       ("Un cheikh que j'ai fait riche m'a donné la liste. Ils se réunissent la nuit, chaque fois sous une autre tente, et [missionary.GetFirstName] est assis au milieu. Ils ont juré de se lever le premier jour où je sortirai sans mes gardes. Le cheikh a retiré son turban pour me parler. « Il a pleuré en jurant, précise-t-il. Il a dit qu'il réparait sa faute. »",
        "A sheikh I made rich has given me the list. They meet by night, each time in a different tent, and [missionary.GetFirstName] sits in the middle. They have sworn to rise on the first day I go out without my guards. The sheikh took off his turban to speak to me. \"He wept as he swore,\" he adds. \"He said he was mending his fault.\""),
       [
           opt("Entrer sous la tente, seul, et m'asseoir parmi eux.", "Walk into the tent, alone, and sit down among them.",
               M.duel(104, "a", "prowess", "scope:missionary",
                      ("Personne ne dégaine. L'un après l'autre, ils baissent les yeux", "Nobody draws. One after another, they lower their eyes", F(25) + "add_prestige = massive_prestige_gain\n" + setv("missionary_loyal")),
                      ("Un couteau sort trop tôt. Vos gardes, qui suivaient, font le reste", "A knife comes out too soon. Your guards, who had followed, do the rest", "increase_wounds_no_death_effect = { REASON = fight }\n" + F(-20) + M.tip("missionary_dies", "[missionary.GetFirstName|U] meurt.", "[missionary.GetFirstName|U] dies.", "scope:missionary = { death = { death_reason = death_execution killer = root } }\nscope:story.var:brother ?= {\n\tif = {\n\t\tlimit = { is_alive = yes is_courtier_of = root }\n\t\tdeath = { death_reason = death_execution killer = root }\n\t}\n}\nscope:story = { set_variable = { name = martyr value = yes } }\n")))
               + stress(brave="-major", craven="major"), 25, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("L'inviter à déjeuner.", "Invite him to dine.", later(105, NS, "{ 5 10 }") + stress(honest="medium", compassionate="medium"), 60),
           opt("Lui offrir un navire et un exil : qu'il retourne au Yémen.", "Offer him a ship and exile: let him go back to Yemen.", pay("minor") + F(-15) + O(5) + like("missionary", "grateful", 20) + "scope:missionary = { move_to_pool = yes }\n", 30, "ai_value_modifier = { ai_compassion = 0.5 }", can_pay("minor")),
       ], left=("root", "shock"), right=("scope:missionary", "grief"), theme="intrigue", bg="army_camp", trigger=GT + has("missionary"), immediate=MIS)

    ev(105, ("Le repas de midi", "The Midday Meal"),
       ("La table est mise pour deux. Entre la porte du jardin et la salle, il y a trente pas, et mes gardes attendent au vingtième. [missionary.GetFirstName|U] arrive à l'heure, dans sa vieille robe de laine, celle qu'il portait sous l'arbre. Il regarde les hommes, puis la fenêtre où je me tiens. « Fais vite, mon fils, dit-il au premier garde. Celui à qui tu m'as ordonné d'obéir t'ordonne cela. »",
        "The table is laid for two. Between the garden gate and the hall there are thirty paces, and my guards wait at the twentieth. [missionary.GetFirstName|U] arrives on time, in his old woolen robe, the one he wore under the tree. He looks at the men, then at the window where I stand. \"Be quick, my son,\" he says to the first guard. \"The one whom I taught you to obey has commanded it.\""),
       [
           opt("Fermer les yeux.", "Close my eyes.", M.tip("missionary_dies", "[missionary.GetFirstName|U] meurt.", "[missionary.GetFirstName|U] dies.", "scope:missionary = { death = { death_reason = death_execution killer = root } }\nscope:story.var:brother ?= {\n\tif = {\n\t\tlimit = { is_alive = yes is_courtier_of = root }\n\t\tdeath = { death_reason = death_execution killer = root }\n\t}\n}\nscope:story = { set_variable = { name = martyr value = yes } }\n") + F(-25) + O(10) + "add_dread = major_dread_gain\nadd_stress = major_stress_gain\n", 65),
           opt("Arrêtez ! Qu'il monte. Le repas refroidit.", "Stop! Let him come up. The meal is getting cold.",
               M.chances(105, "b",
                         (60, "", "Vous mangez en silence, et vous vous comprenez", "You eat in silence, and you understand each other", F(20) + setv("missionary_loyal") + like("missionary", "grateful", 60) + "add_stress = major_stress_loss\n"),
                         (40, "", "Il part le soir même, et la moitié des Kutama le suivent", "He leaves that evening, and half the Kutama follow him", F(-30) + "scope:missionary = { move_to_pool = yes }\n")), 25, "ai_value_modifier = { ai_compassion = 0.5 }"),
       ], left=("root", "shame"), right=("scope:missionary", "personality_forgiving"), theme="death", bg="garden", trigger=GT + has("missionary"), immediate=MIS)

    ev(106, ("Un autre Mahdi, dans la neige", "Another Mahdi, in the Snow"),
       ("Les Kutama ont trouvé un enfant. Il a dix ans, il a vu [missionary.GetFirstName] en rêve, et [missionary.GetFirstName] lui a dit que je n'étais que le portier. On lui a bâti une maison ronde où l'on tourne en pleurant. Je sais mieux que personne comment cela commence. Moi aussi, un jour, j'ai été un enfant devant qui des hommes armés se mettaient à genoux.",
        "The Kutama have found a child. He is ten years old, he has seen [missionary.GetFirstName] in a dream, and [missionary.GetFirstName] told him that I was only the doorkeeper. They have built him a round house, and walk around it weeping. I know better than anyone how this begins. I too was once a child before whom armed men went down on their knees."),
       [
           opt("Mon fils ira dans la montagne, avec l'armée.", "My son will go into the mountains, with the army.", pay("medium") + M.duel(106, "a", "martial", "decent_skill_rating",
                      ("La maison ronde brûle, et l'on n'en parle plus", "The round house burns, and nobody speaks of it again", F(-5) + O(10) + "add_dread = medium_dread_gain\n"),
                      ("La neige les défend mieux que des murs", "The snow defends them better than walls", F(-20) + O(-10) + "add_prestige = medium_prestige_loss\n")), 45, poor("medium"), can_pay("medium")),
           opt("Amenez-moi l'enfant. Vivant. Il apprendra à lire ici.", "Bring me the child. Alive. He will learn to read here.",
               M.duel(106, "b", "diplomacy", "decent_skill_rating",
                      ("Il joue dans les jardins, et ne rêve plus", "He plays in the gardens, and dreams no more", F(20) + "add_piety = major_piety_gain\n"),
                      ("Les cheikhs vous renvoient un agneau, égorgé", "The sheikhs send you back a lamb, with its throat cut", F(-15) + "add_stress = medium_stress_gain\n")) + stress(compassionate="-medium", callous="minor"), 40, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Élever un tombeau à [missionary.GetFirstName], et y prier le premier.", "Raise a tomb for [missionary.GetFirstName], and be the first to pray there.", pay("medium") + F(25) + "add_prestige = medium_prestige_loss\n" + stress(arrogant="major", honest="-medium"), 25, "", can_pay("medium")),
       ], left=("root", "disbelief"), right=("scope:missionary", None), theme="faith", bg="wilderness_mountains",
       trigger=GT + flagged("martyr") + "exists = scope:story.var:missionary\n", immediate=MIS, once=True)

    ev(107, ("Montre-nous un signe", "Show Us a Sign"),
       ("Le cheikh est très vieux, il va mourir et n'a plus peur de rien. « On nous a dit que le soleil se lèverait à l'Occident, dit-il. Il s'est levé à l'Orient ce matin, je l'ai regardé exprès. » Autour de lui, personne ne sourit. Cent hommes attendent ma réponse, et mille autres attendent dehors que ces cent-là sortent.",
        "The sheikh is very old; he is dying and no longer fears anything. \"We were told the sun would rise in the west,\" he says. \"It rose in the east this morning. I watched on purpose.\" Around him, nobody smiles. A hundred men wait for my answer, and a thousand more wait outside for those hundred to come out."),
       [
           opt("« Le soleil, c'est moi. Et je me suis levé chez toi. »", "\"I am the sun. And I rose in your land.\"",
               M.duel(107, "a", "diplomacy", "decent_skill_rating",
                      ("Un cri monte, de tente en tente", "A cry goes up, from tent to tent", F(30) + "add_piety = major_piety_gain\n"),
                      ("Le vieux hoche la tête, poliment", "The old man nods, politely", F(-15)))
               + stress(humble="medium", honest="minor", arrogant="-medium"), 45),
           opt("« Les signes sont pour ceux qui doutent. Je t'offre des lois. »", "\"Signs are for those who doubt. I offer you laws.\"", F(-10) + O(15) + legit("minor_legitimacy_gain"), 40),
           opt("Prévoir une éclipse. Mes astronomes en attendent une.", "Foretell an eclipse. My astronomers are expecting one.",
               M.duel(107, "c", "learning", "high_skill_rating",
                      ("À midi, le ciel s'éteint. Ils tombent face contre terre", "At noon, the sky goes out. They fall on their faces", F(40) + "add_prestige = major_prestige_gain\n"),
                      ("À midi, il fait un temps superbe", "At noon, the weather is magnificent", F(-30) + "add_prestige = major_prestige_loss\n"))
               + stress(honest="major", deceitful="-medium", zealous="medium"), 20, "ai_value_modifier = { ai_honor = -0.5 }"),
       ], left=("root", "thinking"), theme="faith", bg="army_camp", trigger=GT + "NOT = { scope:story = { has_variable = heir_reigns } }", once=True)

    ev(108, ("Le parfum de Raqqada", "The Scent of Raqqada"),
       ("Dans les coffres des anciens émirs, il y a des soies de Constantinople, des échiquiers de cristal, des brûle-parfums d'argent en forme d'oiseaux. Mon fils joue avec les oiseaux. Les Kutama regardent par les fenêtres. Ils ont suivi un homme en robe de laine, et ce soir le cuisinier me demande si je préfère la gazelle aux abricots ou au miel.",
        "In the coffers of the old emirs there are silks from Constantinople, crystal chessboards, silver incense burners shaped like birds. My son plays with the birds. The Kutama look in through the windows. They followed a man in a woolen robe, and tonight the cook asks me whether I prefer the gazelle with apricots or with honey."),
       [
           opt("Du pain et des olives. Et que les oiseaux soient fondus en monnaie.", "Bread and olives. And melt the birds into coins.", F(15) + "add_gold = medium_gold_value\nadd_piety = medium_piety_gain\n" + stress(greedy="medium", gluttonous="medium", temperate="-medium", humble="-minor"), 45),
           opt("Un calife doit éblouir. Ouvrez les portes, qu'on admire.", "A caliph must dazzle. Open the doors, let them admire.", F(-15) + O(10) + "add_prestige = major_prestige_gain\n" + stress(arrogant="-medium", humble="medium"), 40),
           opt("Aux abricots. Et tirez les rideaux.", "With apricots. And draw the curtains.", F(-20) + "add_stress = major_stress_loss\n", 20),
       ], left=("root", "interested"), theme="crown", bg="relaxing_room", trigger=GT, once=True)

    ev(115, ("Les Kutama rentrent chez eux", "The Kutama Go Home"),
       ("Ils ne se sont pas révoltés. Un matin, il y avait seulement moins de feux dans la plaine, et le lendemain moins encore. Ils ont laissé les tentes que je leur avais offertes, bien pliées. Un enfant garde les chèvres qu'on n'a pas pu emmener. « Mon père dit que vous êtes un bon émir », m'explique-t-il. Dans sa bouche, c'est une épitaphe.",
        "They did not revolt. One morning there were simply fewer fires on the plain, and the next day fewer still. They left behind the tents I had given them, neatly folded. A boy watches the goats that could not be taken along. \"My father says you are a good emir,\" he tells me. In his mouth, it is an epitaph."),
       [
           opt("Les poursuivre, et leur parler sur la route.", "Ride after them, and speak to them on the road.",
               M.duel(115, "a", "diplomacy", "decent_skill_rating",
                      ("Ils posent leurs ballots, et vous écoutent", "They set down their bundles, and listen", F(30)),
                      ("Ils vous saluent, et continuent", "They greet you, and walk on", "oumma_mahdi_lose_kutama_effect = yes\n")), 60),
           opt("Lever une garde qu'il suffira de payer.", "Raise a guard that will only need paying.", pay("major") + "oumma_mahdi_lose_kutama_effect = yes\n" + O(15) + cmod("oumma_guard_new_army_modifier", 15), 40, poor("major"), can_pay("major")),
           opt("Un royaume n'a pas besoin de prophètes.", "A kingdom has no need of prophets.", "oumma_mahdi_lose_kutama_effect = yes\n" + O(10) + stress(cynical="-medium", zealous="major"), 20),
       ], left=("root", "sadness"), theme="faith", bg="army_camp", trigger=GT + "has_character_modifier = oumma_rival_kutama_state_modifier")
    M.text("oumma_mahdi_lose_kutama_tt", "Les Kutama ne défendent plus votre royaume.", "The Kutama no longer defend your kingdom.")

    # La ville ------------------------------------------------------------------
    ev(200, ("Une main posée sur la mer", "A Hand Laid Upon the Sea"),
       ("J'ai longé la côte pendant deux mois, en disant que je cherchais du poisson. Et la voici : une presqu'île étroite, comme une main reliée à la terre par le poignet. Un mur au poignet, une seule porte, et le monde entier peut venir s'y casser les dents. Kairouan me hait à voix basse. Ici, il n'y a que des mouettes. « Je bâtis cette ville, ai-je dit à mon architecte, pour que la descendance de Fatima s'y abrite une heure, un jour donné. » Il n'a pas demandé lequel.",
        "I followed the coast for two months, saying I was looking for fish. And here it is: a narrow peninsula, like a hand joined to the land at the wrist. A wall at the wrist, a single gate, and the whole world may come and break its teeth on it. Kairouan hates me in a low voice. Here, there are only gulls. \"I am building this city,\" I told my architect, \"so that the children of Fatima may shelter in it for one hour, on a certain day.\" He did not ask which day."),
       [
           opt("Posez la première pierre. Elle s'appellera Mahdia.", "Lay the first stone. It will be called Mahdia.", pay("major") + setv("mahdia", "1") + F(10) + "add_prestige = medium_prestige_gain\n", 70, "", can_pay("major")),
           opt("Commencez par le mur. Le reste attendra l'argent.", "Begin with the wall. The rest can wait for money.", pay("minor") + setv("mahdia", "1") + O(-5), 50, "", can_pay("minor")),
           opt("Un calife qui se cache n'est plus un calife. Restons à Raqqada.", "A caliph who hides is no caliph. We stay at Raqqada.", O(15) + "add_stress = minor_stress_loss\n" + stress(paranoid="major", brave="-minor"), 15),
       ], left=("root", "survey"), theme="stewardship", bg="docks", trigger=GT)

    ev(201, ("Les greniers et les tombes", "Granaries and Graves"),
       ("Le mur monte. On creuse le port dans la roche, à la main, et chaque semaine l'architecte me montre deux listes : l'une compte les pierres, l'autre les ouvriers. La seconde s'allonge plus vite. Il propose de faire venir des captifs de Sicile. Ou d'arrêter les greniers. Je lui demande combien de temps la ville pourrait tenir sans les greniers. Il compte sur ses doigts, et s'arrête avant la fin d'une main.",
        "The wall is rising. The harbor is being cut into the rock, by hand, and every week the architect shows me two lists: one counts the stones, the other the workmen. The second is growing faster. He suggests bringing in captives from Sicily. Or giving up the granaries. I ask him how long the city could hold without the granaries. He counts on his fingers, and stops before the end of one hand."),
       [
           opt("Les greniers, et double paie pour les ouvriers.", "The granaries, and double wages for the workmen.", pay("major") + setv("mahdia", "2") + setv("granaries") + O(10), 55, poor("major"), can_pay("major")),
           opt("Des captifs, alors. Que Dieu me pardonne.", "Captives, then. May God forgive me.", pay("minor") + setv("mahdia", "2") + setv("granaries") + "add_piety = major_piety_loss\n" + O(-10) + stress(compassionate="major", callous="-minor"), 35, "ai_value_modifier = { ai_compassion = -0.5 }", can_pay("minor")),
           opt("Pas de greniers. Personne n'assiégera la mer.", "No granaries. Nobody lays siege to the sea.", setv("mahdia", "2"), 30),
       ], left=("root", "thinking"), theme="stewardship", bg="docks", trigger=GT + "scope:story.var:mahdia = 1")

    ev(202, ("La porte de fer", "The Iron Gate"),
       ("Chaque battant pèse autant que cent hommes, et un enfant peut le faire tourner. Ils ont roulé sans un bruit, puis il y a eu ce choc sourd, au bout, et j'ai senti mes épaules descendre pour la première fois depuis l'enfance. « Aujourd'hui je suis tranquille pour les filles de Fatima », ai-je dit. La mer brillait des trois côtés. Du quatrième, très loin, on devinait les montagnes de l'Aurès.",
        "Each leaf weighs as much as a hundred men, and a child can turn it. They rolled without a sound, then came that dull blow, at the end, and I felt my shoulders drop for the first time since childhood. \"Today I am at ease about the daughters of Fatima,\" I said. The sea shone on three sides. On the fourth, very far away, one could make out the mountains of the Aures."),
       [
           opt("Que la cour s'installe. Cette ville est la mienne.", "Let the court move in. This city is mine.", M.tip("mahdia_capital", "Mahdia devient votre capitale, et sa prospérité grandit.", "Mahdia becomes your capital, and grows in prosperity.", "oumma_mahdi_move_to_mahdia_effect = yes\nscope:story = { set_variable = { name = mahdia value = 3 } }\n") + F(10) + "add_prestige = major_prestige_gain\nadd_stress = major_stress_loss\n", 80),
           opt("Le trésor à Mahdia, et moi à Kairouan, parmi les gens.", "The treasury in Mahdia, and I in Kairouan, among the people.", M.tip("mahdia_done", "Mahdia prospère, prête à vous abriter.", "Mahdia prospers, ready to shelter you.", "title:c_mahdiya = { add_county_modifier = { modifier = oumma_mahdi_city_modifier } }\nscope:story = { set_variable = { name = mahdia value = 3 } }\n") + O(20) + "add_prestige = medium_prestige_gain\n", 30),
       ], left=("root", "personality_content"), theme="crown", bg="docks", trigger=GT + "scope:story.var:mahdia = 2\ntitle:c_mahdiya.holder ?= {\n\tOR = {\n\t\tthis = root\n\t\ttarget_is_liege_or_above = root\n\t}\n}")

    ev(210, ("Le nom de mes pères", "The Names of My Fathers"),
       ("Une lettre de Bagdad, puis dix. On y lit que je ne descends de personne : mon aïeul aurait été oculiste, ou forgeron, selon le secrétaire de service. Le marché de Kairouan en fait des plaisanteries. Mon propre scribe me demande, la plume levée, quels noms il faut écrire. Mes pères ont vécu cachés sous ceux d'autres hommes, et ils ont si bien réussi que même les fidèles s'y perdent.",
        "One letter from Baghdad, then ten. They say that I descend from nobody: my forefather was an eye doctor, or a blacksmith, depending on which secretary was on duty. The market of Kairouan makes jokes of it. My own scribe asks me, pen raised, which names he should write. My fathers lived hidden under the names of other men, and did it so well that even the faithful lose their way."),
       [
           opt("« Si je ne suis personne, pourquoi m'ont-ils cherché de prison en prison ? »", "\"If I am nobody, why did they hunt me from prison to prison?\"",
               M.duel(210, "a", "diplomacy", "decent_skill_rating",
                      ("Le marché change de plaisanterie", "The market changes its joke", O(15) + "add_prestige = medium_prestige_gain\n"),
                      ("« Pour vos dettes », répond le marché", "\"For your debts,\" the market replies", O(-10) + "add_prestige = minor_prestige_loss\n")), 45),
           opt("Le premier qui en parle parlera à ma garde.", "The first to speak of it will speak to my guard.", "add_dread = major_dread_gain\n" + F(10) + O(-15), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Écrire aux fidèles du Yémen, avec tous les vrais noms, jusqu'à Ali.", "Write to the faithful of Yemen, with all the true names, back to Ali.",
               M.duel(210, "c", "learning", "decent_skill_rating",
                      ("La lettre est recopiée avec respect", "The letter is copied with reverence", legit("major_legitimacy_gain") + F(10)),
                      ("Les noms ne sont pas ceux qu'on leur avait enseignés", "The names are not the ones they had been taught", legit("medium_legitimacy_loss") + F(-15))), 40),
       ], left=("root", "personality_cynical"), theme="learning", bg="study", trigger=GT, once=True)

    ev(211, ("Les gens de Bahreïn", "The People of Bahrain"),
       ("Eux aussi attendaient un Mahdi. Ils ont cessé de m'écrire le jour où j'ai dit que c'était moi. Depuis, les Qarmates coupent les routes du hajj, et la rumeur dit qu'ils ont porté la main sur la Kaaba elle-même. Tout l'Islam me regarde : de loin, un ismaélien ressemble à un autre. Leur envoyé est assis devant moi. Il ne m'a pas appelé « imam ». Il m'a appelé « cousin ».",
        "They too were waiting for a Mahdi. They stopped writing to me on the day I said it was I. Since then the Qarmatians have cut the roads of the hajj, and rumor says they have laid hands on the Kaaba itself. All Islam is looking at me: from afar, one Ismaili looks much like another. Their envoy sits before me. He did not call me \"imam\". He called me \"cousin\"."),
       [
           opt("Les maudire, en chaire, à La Mecque comme à Mahdia.", "Curse them from the pulpit, in Mecca as in Mahdia.", O(15) + F(-5) + "add_piety = major_piety_gain\n" + legit("minor_legitimacy_gain"), 50),
           opt("Qu'ils continuent. Chaque pèlerin dépouillé affaiblit Bagdad.", "Let them go on. Every pilgrim robbed weakens Baghdad.", F(10) + O(-15) + "add_piety = major_piety_loss\n" + "title:d_sunni.holder ?= {\n\tif = {\n\t\tlimit = { has_legitimacy = yes }\n\t\tadd_legitimacy = medium_legitimacy_loss\n\t}\n}\n" + stress(honest="medium", zealous="medium", deceitful="-minor"), 25, "ai_value_modifier = { ai_honor = -0.5 }"),
           opt("Une lettre très longue, très savante, très froide.", "A very long letter, very learned, very cold.",
               M.duel(211, "c", "learning", "high_skill_rating",
                      ("Un an plus tard, une de leurs tribus vous prête serment", "A year later, one of their tribes swears allegiance to you", F(20) + "add_piety = major_piety_gain\nadd_prestige = major_prestige_gain\n"),
                      ("On s'en sert à Bahreïn pour allumer le feu", "In Bahrain, they use it to light the fire", "add_prestige = minor_prestige_loss\n")), 30),
       ], left=("root", "disgust"), theme="faith", bg="council_chamber", trigger=GT, once=True)

    ev(212, ("La route de l'Égypte", "The Road to Egypt"),
       ("Ce royaume n'est qu'une étape, je l'ai toujours dit. Mes missionnaires sont sur le Nil depuis des années. Ils écrivent que le Nil a été mauvais, que les soldats sont payés en promesses, et que dans certaines maisons on prie déjà à notre manière, volets fermés. Entre eux et moi, il y a trente étapes de désert, et des puits que l'on peut empoisonner.",
        "This kingdom is only a halt on the way; I have always said so. My missionaries have been on the Nile for years. They write that the flood was poor, that the soldiers are paid in promises, and that in certain houses people already pray as we do, behind closed shutters. Between them and me lie thirty marches of desert, and wells that can be poisoned."),
       [
           opt("Les Kutama creuseront les puits. Moi, je suivrai.", "The Kutama will dig the wells. I will follow.", pay("major") + "add_pressed_claim = title:k_egypt\n" + cmod("oumma_mahdi_east_modifier", 8) + F(20) + N(15), 50, poor("major") + "\nmodifier = { factor = 0.3 is_at_war = yes }", can_pay("major")),
           opt("D'abord les cœurs, ensuite les murs. Doublez les missionnaires.", "Hearts first, walls later. Double the missionaries.", pay("medium") + "add_unpressed_claim = title:k_egypt\n" + F(10) + O(5) + N(20), 45, poor("medium"), can_pay("medium")),
           opt("L'Égypte a tué des hommes plus pressés que moi.", "Egypt has killed men in less of a hurry than I.", F(-15) + O(10), 30),
       ], left=("root", "personality_bold"), theme="war", bg="wilderness_desert", trigger=GT + "NOT = { title:k_egypt.holder ?= root }\nNOT = { has_title = title:c_cairo }", once=True)

    ev(213, ("Des voiles au large", "Sails Offshore"),
       ("Les pêcheurs de Mahdia sont devenus marins, et les marins s'ennuient. L'amiral, un ancien esclave slave qui jure dans quatre langues, a étalé une carte tachée d'huile. Son doigt va de la Calabre à Gênes, sans s'attarder sur les villes fortifiées. « Au printemps, dit-il, ces gens-là rentrent leurs vaches et oublient leurs églises. »",
        "The fishermen of Mahdia have become sailors, and the sailors are bored. The admiral, a former Slavic slave who swears in four languages, has spread out a map stained with oil. His finger travels from Calabria to Genoa, without lingering on the walled towns. \"In spring,\" he says, \"those people bring in their cows and forget about their churches.\""),
       [
           opt("Vingt navires. Rapportez de l'or, pas des excuses.", "Twenty ships. Bring back gold, not excuses.",
               pay("medium") + M.duel(213, "a", "martial", "decent_skill_rating",
                      ("Ils rentrent si bas sur l'eau qu'on les croit perdus", "They come home so low in the water that all think them lost", "add_gold = major_gold_value\n" + "add_prestige = major_prestige_gain\n" + F(10) + cmod("oumma_mahdi_fleet_modifier", 10)),
                      ("Trois navires reviennent, et aucun n'en parle", "Three ships return, and none will speak of it", "add_prestige = medium_prestige_loss\n" + F(-5))), 45, poor("medium"), can_pay("medium")),
           opt("Des navires marchands. La guerre finit, le blé se vend toujours.", "Merchant ships. Wars end; grain always sells.", pay("minor") + O(10) + cmod("oumma_mahdi_fleet_modifier", 10), 45, "", can_pay("minor")),
           opt("Rangez cette carte.", "Put that map away.", "add_stress = minor_stress_loss\n", 20),
       ], left=("root", "interested"), theme="travel", bg="docks", trigger=GT + "scope:story.var:mahdia >= 2", once=True)

    ev(214, ("Le cadi de Kairouan", "The Qadi of Kairouan"),
       ("Il a condamné un de mes gouverneurs. Pour un âne. L'âne avait été pris à une veuve, sans reçu, et le gouverneur a ri quand elle a réclamé. Le cadi est malikite, il ne prie pas pour moi, il n'a pas d'escorte. Il a envoyé la sentence au palais par un enfant. Le gouverneur, lui, attend dans l'antichambre avec trois cheikhs kutama, et il ne rit plus.",
        "He has sentenced one of my governors. Over a donkey. The donkey had been taken from a widow, without a receipt, and the governor laughed when she claimed it back. The qadi is a Maliki; he does not pray for me, he has no escort. He sent the sentence to the palace by a child. The governor waits in the antechamber with three Kutama sheikhs, and he is no longer laughing."),
       [
           opt("Rendez l'âne. Et que le gouverneur le conduise lui-même.", "Return the donkey. And let the governor lead it back himself.", O(25) + F(-10) + legit("minor_legitimacy_gain") + stress(just="-major", arbitrary="medium"), 50, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("Trois ânes pour la veuve, et le silence pour tout le monde.", "Three donkeys for the widow, and silence for everyone.", pay("minor") + O(10), 45, "", can_pay("minor")),
           opt("Qui a nommé ce cadi ?", "Who appointed this qadi?", O(-20) + F(10) + "add_dread = minor_dread_gain\n" + stress(just="medium"), 20),
       ], left=("root", "personality_rational"), theme="crown", bg="throne_room", trigger=GT, once=True)

    ev(215, ("L'impôt du sel", "The Salt Tax"),
       ("Tout coûte plus cher que la prophétie ne l'annonçait. Mon trésorier propose de taxer le sel, les moulins, les pèlerins qui passent par nos ports, et de compter les palmiers un par un. « Cela a l'air mesquin, reconnaît-il. L'empire de Rome est tombé pour avoir trouvé cela mesquin. » On me dit que dans le Djérid, un maître d'école se moque de nos compteurs de palmiers, et que les enfants rient beaucoup.",
        "Everything costs more than the prophecy had foretold. My treasurer proposes to tax salt, mills, the pilgrims who pass through our ports, and to count the palm trees one by one. \"It looks petty,\" he admits. \"Rome fell for finding it petty.\" They tell me that in the Jerid a schoolmaster makes fun of our palm counters, and that the children laugh a great deal."),
       [
           opt("Comptez les palmiers.", "Count the palm trees.", "add_gold = major_gold_value\n" + O(-20) + stress(generous="medium", greedy="-medium"), 40, "ai_value_modifier = { ai_greed = 0.5 }"),
           opt("Le sel, oui. Pas les pèlerins.", "Salt, yes. Not the pilgrims.", "add_gold = medium_gold_value\n" + O(-5), 45),
           opt("Rien de plus que la Loi. Vendez mes chevaux.", "Nothing beyond the Law. Sell my horses.", O(20) + F(5) + "add_piety = medium_piety_gain\n" + pay("minor"), 30, "", can_pay("minor")),
       ], left=("root", "steward"), theme="stewardship", bg="study", trigger=GT + "NOT = { has_character_flag = oumma_mahdi_salt }", immediate="add_character_flag = { flag = oumma_mahdi_salt years = 9 }\n")

    ev(216, ("Les séances du soir", "The Evening Sessions"),
       ("Une fois la semaine, les portes se ferment et je parle à ceux qui ont prêté serment. Je leur dis que chaque mot a un dehors et un dedans, que la prière est un corps et le sens son âme. Certains comprennent. D'autres comprennent trop bien : hier, un jeune homme a demandé, les yeux brillants, si celui qui possède l'âme a encore besoin du corps, et si l'on pouvait donc cesser de jeûner.",
        "Once a week the doors are closed and I speak to those who have sworn the oath. I tell them that every word has an outside and an inside, that prayer is a body and meaning its soul. Some understand. Others understand too well: yesterday a young man asked, with shining eyes, whether he who owns the soul still needs the body, and whether one might therefore stop fasting."),
       [
           opt("Le corps et l'âme, ou rien. Qu'il jeûne deux mois.", "Body and soul, or nothing. Let him fast for two months.", O(15) + F(-5) + "add_piety = medium_piety_gain\n", 50),
           opt("Le garder près de moi. Il fera un grand missionnaire.", "Keep him close. He will make a great missionary.", F(15) + O(-10) + cmod("oumma_mahdi_secret_circle_modifier", 10), 40),
           opt("Écrire tout cela dans un livre, pour couper court.", "Set it all down in a book, and settle the matter.",
               M.duel(216, "c", "learning", "decent_skill_rating",
                      ("On le copie jusqu'au Khorassan", "It is copied as far as Khorasan", F(15) + O(10) + "add_prestige = major_prestige_gain\nadd_learning_lifestyle_xp = 1500\n"),
                      ("Chaque phrase fait naître trois hérésies", "Every sentence gives birth to three heresies", F(-10) + O(-5) + "add_stress = medium_stress_gain\n")), 35),
       ], left=("root", "storyteller"), theme="learning", bg="temple", trigger=GT, once=True)

    # Succession ----------------------------------------------------------------
    ev(250, ("La fin des temps est remise", "The End of Time Is Postponed"),
       ("Le Mahdi est mort. Un mardi, comme n'importe quel homme. Nous sommes quatre à le savoir. Il devait régner jusqu'à ce que la terre soit remplie de justice, et la terre, vue de cette fenêtre, est comme d'habitude. Le médecin attend que je parle. Dans la cour, les Kutama se demandent pourquoi l'on ne baisse pas la lampe de sa chambre.",
        "The Mahdi is dead. On a Tuesday, like any other man. Four of us know. He was to reign until the earth was filled with justice, and the earth, from this window, looks much as usual. The physician waits for me to speak. In the courtyard, the Kutama wonder why nobody has dimmed the lamp in his room."),
       [
           opt("Cent jours. Qu'on lui porte ses repas, et que je signe en son nom.", "A hundred days. Bring him his meals, and I will sign in his name.",
               M.duel(250, "a", "intrigue", "decent_skill_rating",
                      ("Quand la nouvelle sort, vous tenez déjà tout", "When the news comes out, you already hold everything", F(10) + O(15) + legit("medium_legitimacy_gain")),
                      ("Une odeur de camphre, une servante, et tout Mahdia le sait", "A smell of camphor, a maid, and all of Mahdia knows", F(-25) + O(-10) + legit("medium_legitimacy_loss")))
               + stress(honest="major", deceitful="-medium"), 45),
           opt("Dire la vérité, et porter le deuil toute ma vie.", "Tell the truth, and wear mourning all my life.", F(-10) + O(10) + "add_piety = major_piety_gain\n" + stress(honest="-major", compassionate="-minor"), 45, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("« Il était le commencement. Je suis celui qui se lève. »", "\"He was the beginning. I am the one who rises.\"",
               M.duel(250, "c", "diplomacy", "decent_skill_rating",
                      ("La promesse passe sur vos épaules", "The promise passes onto your shoulders", F(30) + "add_prestige = major_prestige_gain\n"),
                      ("On se souvient surtout que c'est ce qu'il disait", "They mostly remember that he used to say the same", F(-15) + "add_prestige = medium_prestige_loss\n")), 35),
       ], left=("root", "grief"), theme="death", bg="bedchamber", trigger=GT)

    DONKEY = ("On me l'a décrit de cinq façons, et l'âne est dans toutes. [donkey_man.GetFirstName] est sorti de l'Aurès avec les Zénètes, les Hawwara, des paysans, des juristes de Kairouan qui prient autrement que lui mais détestent les mêmes gens. Ils disent « Dieu est le seul juge », et ils brûlent les registres avant les maisons.",
              "He has been described to me in five ways, and the donkey is in all of them. [donkey_man.GetFirstName] has come out of the Aures with the Zenata, the Hawwara, with peasants, with jurists of Kairouan who pray differently but hate the same people. They say \"God alone is judge\", and they burn the ledgers before the houses.")

    # L'Homme à l'âne ------------------------------------------------------------
    ev(300, ("Le maître d'école boiteux", "The Lame Schoolmaster"),
       ("Il enseigne le Coran aux enfants du Djérid. Il a la cinquantaine passée, une jambe qui traîne, une chemise de laine, et il se déplace sur un âne gris qu'on lui a offert. Il dit que l'impôt est un vol, que les Mahdi sont des hommes, et que tout musulman pieux, fût-il un esclave noir, peut être imam. Le gouverneur trouve cela comique. La lettre du gouverneur a mis neuf jours à venir, parce que les relais de poste étaient vides.",
        "He teaches the Quran to the children of the Jerid. He is well past fifty, with a dragging leg and a woolen shirt, and he travels on a gray donkey that someone gave him. He says that taxes are theft, that Mahdis are men, and that any pious Muslim, be he a black slave, may be imam. The governor finds this comical. The governor's letter took nine days to arrive, because the post stations were empty."),
       [
           opt("Qu'on l'arrête, avant que ce soit moins drôle.", "Arrest him, before it stops being funny.",
               M.duel(300, "a", "intrigue", "scope:donkey_man",
                      ("Il entre en prison à Tozeur, sur son âne", "He enters the prison of Tozeur, on his donkey", setv("donkey_jailed") + O(5)),
                      ("L'école est vide. Sur l'ardoise, un verset sur Pharaon", "The school is empty. On the slate, a verse about Pharaoh", O(-10)))
               , 50),
           opt("Supprimer l'impôt dont il se moque.", "Abolish the tax he mocks.", pay("major") + O(25) + F(5) + stress(greedy="medium", generous="-minor"), 40, poor("major"), can_pay("major")),
           opt("Lui envoyer un cheval. Voyons s'il l'accepte.", "Send him a horse. Let us see if he takes it.",
               M.duel(300, "c", "diplomacy", "scope:donkey_man",
                      ("Il l'accepte, et l'on rit de lui tout l'hiver", "He takes it, and is laughed at all winter", O(15) + setv("donkey_horse")),
                      ("Il le donne à un mendiant, devant deux mille personnes", "He gives it to a beggar, before two thousand people", O(-15) + "add_prestige = minor_prestige_loss\n")), 30),
           opt("Un maître d'école. Vraiment.", "A schoolmaster. Really.", O(-10), 25),
       ], left=("root", "eyeroll"), right=("scope:donkey_man", "storyteller"), theme="faith", bg="throne_room", trigger=GT,
       immediate="oumma_mahdi_create_donkey_man_effect = yes\n" + YAZ)

    ev(301, ("La montagne descend", "The Mountain Comes Down"),
       (DONKEY[0] + " J'ai longtemps cru qu'un royaume se gagnait une seule fois.",
        DONKEY[1] + " For a long time I believed that a kingdom is won only once."),
       [
           opt("Appelez les Kutama. Tous ceux qui se souviennent.", "Summon the Kutama. All who remember.", "oumma_mahdi_donkey_revolt_effect = yes\n" + M.tip("kutama_answer", "Une armée kutama vous rejoint, d'autant plus grande que leur foi est vive et que leur premier missionnaire vous est resté fidèle.", "A Kutama army joins you, the larger for the strength of their faith and the loyalty of their first missionary.", "oumma_mahdi_kutama_army_effect = yes\n"), 60),
           opt("Tout le monde derrière la porte de fer.", "Everyone behind the iron gate.", "oumma_mahdi_donkey_revolt_effect = yes\n" + cmod("oumma_mahdi_walls_modifier", 5), 60, "", "scope:story.var:mahdia = 3"),
           opt("Ouvrez le trésor : dix dinars par homme qui s'arme.", "Open the treasury: ten dinars for every man who arms himself.", pay("major") + "oumma_mahdi_donkey_revolt_effect = yes\n" + cmod("oumma_guard_new_army_modifier", 5) + O(10), 45, poor("major"), can_pay("major")),
       ], left=("root", "war_defender"), right=("scope:donkey_man", "personality_zealous"), theme="war", bg="wilderness_mountains", trigger=GT, immediate="oumma_mahdi_create_donkey_man_effect = yes\n" + YAZ,
       variants=(("scope:story = { has_variable = heir_reigns }\nscope:story.var:mahdia >= 3", DONKEY[0] + " Voilà pourquoi le Mahdi a bâti sur la mer. Il avait dit : « une heure, un jour donné ». Nous y sommes.",
                  DONKEY[1] + " So this is why the Mahdi built upon the sea. \"For one hour,\" he had said, \"on a certain day.\" The day has come."),))

    ev(302, ("Kairouan ouvre ses portes", "Kairouan Opens Its Gates"),
       ("Le marché a fermé à midi, ce qui n'arrive jamais. Une délégation est allée au-devant des révoltés avec du pain. Les juristes ont prononcé que combattre avec un hérétique contre un pire hérétique était permis, et ils ont mis une heure à décider lequel était le pire. Mon gouverneur s'est rendu, et il a été exécuté. Une phrase court la ville : « Nous avons retrouvé la voix du muezzin. »",
        "The market closed at noon, which never happens. A delegation went out to meet the rebels with bread. The jurists ruled that fighting beside a heretic against a worse heretic was permitted, and took an hour to decide which one was worse. My governor surrendered, and was put to death. A phrase runs through the city: \"The muezzin has found his voice again.\""),
       [
           opt("Pardonner d'avance à qui rentrera chez soi.", "Pardon in advance any man who goes home.", O(20) + "add_prestige = medium_prestige_loss\n" + stress(forgiving="-medium", vengeful="medium"), 45),
           opt("Rappeler aux juristes ce que ses hommes font des juristes.", "Remind the jurists of what his men do to jurists.",
               M.duel(302, "b", "intrigue", "scope:donkey_man",
                      ("Avant l'hiver, Kairouan regrette son pain", "Before winter, Kairouan regrets its bread", O(25) + "add_prestige = major_prestige_gain\n"),
                      ("On vous répond par une chanson", "They answer you with a song", O(-10))), 40),
           opt("Je m'en souviendrai rue par rue.", "I will remember it, street by street.", O(-15) + F(10) + "add_dread = major_dread_gain\n", 25, "ai_value_modifier = { ai_vengefulness = 0.5 }"),
       ], left=("root", "anger"), right=("scope:donkey_man", "personality_bold"), theme="war", bg="burning_building", trigger=GT + "scope:story.var:order < 60", immediate=YAZ, once=True)

    ev(303, ("La lance plantée dans la porte", "The Spear in the Gate"),
       ("Il est venu jusqu'à la porte de fer, sur son âne, et il y a planté sa lance. Les anciens racontent que le Mahdi l'avait annoncé : « Il arrivera jusqu'ici, et pas plus loin. » Je ne sais pas s'il l'a vraiment dit. Je sais qu'il reste du blé, que l'on mange déjà les chevaux dans le faubourg, et que du haut du mur trois mille personnes attendent que je me montre.",
        "He came as far as the iron gate, on his donkey, and drove his spear into it. The elders say the Mahdi had foretold it: \"He will come this far, and no farther.\" I do not know whether he truly said so. I know that there is still some grain, that in the suburbs they are already eating the horses, and that along the wall three thousand people are waiting for me to appear."),
       [
           opt("Ouvrez les greniers. À tous, malikites compris.", "Open the granaries. To everyone, Malikis too.", O(25) + F(10) + cmod("oumma_mahdi_walls_modifier", 3) + stress(compassionate="-medium"), 60, "", flagged("granaries")),
           opt("Une sortie, cette nuit, et je mène.", "A sortie, tonight, and I will lead it.",
               M.duel(303, "b", "martial", "scope:donkey_man",
                      ("Leur camp brûle, et la lance est rapportée dans la ville", "Their camp burns, and the spear is brought back into the city", F(25) + "add_prestige = massive_prestige_gain\n" + cmod("oumma_mahdi_walls_modifier", 3)),
                      ("Moins d'hommes rentrent qu'il n'en était sorti", "Fewer men return than went out", F(-15) + "increase_wounds_no_death_effect = { REASON = battle }\n"))
               + stress(brave="-medium", craven="major"), 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Dire la prophétie au peuple, comme si je l'avais entendue.", "Tell the people the prophecy, as if I had heard it myself.", F(20) + O(5) + "add_piety = medium_piety_gain\n" + stress(honest="medium", zealous="-minor"), 45),
       ], left=("root", "personality_honorable"), right=("scope:donkey_man", "aggressive_sword"), theme="battle", bg="courtyard", trigger=GT + "scope:story.var:mahdia >= 3\nscope:story = { has_variable = heir_reigns }", immediate=YAZ, once=True)

    ev(304, ("Les cavaliers des Sanhaja", "The Riders of the Sanhaja"),
       ("Leur chef s'appelle Ziri. Il a traversé les lignes avec mille charges de blé et n'a pas demandé à s'asseoir. « Nous n'aimons pas les gens de l'âne », dit-il, et cela semble lui suffire comme doctrine. Puis il parle d'une ville qu'il voudrait bâtir, sur ses montagnes, avec ses propres murs et ses propres juges. Il regarde ma salle du trône comme on regarde une maison que l'on pourrait, un jour, acheter.",
        "Their chief is called Ziri. He crossed the lines with a thousand loads of grain and did not ask to sit down. \"We do not like the people of the donkey,\" he says, and that seems to be doctrine enough for him. Then he speaks of a city he would like to build in his mountains, with its own walls and its own judges. He looks at my throne room as one looks at a house one might, some day, buy."),
       [
           opt("Bâtis ta ville, Ziri. Et va chercher tes cavaliers.", "Build your city, Ziri. And go fetch your riders.", M.tip("ziri_army", "Les cavaliers sanhaja rejoignent votre armée.", "The Sanhaja riders join your army.",
               "spawn_army = {\n\tname = oumma_mahdi_ziri_army\n\tlevies = 1500\n\tmen_at_arms = { type = light_horsemen stacks = 6 }\n\tlocation = root.capital_province\n\tuses_supply = no\n\tinheritable = yes\n}\n") + cmod("oumma_mahdi_zirid_modifier", 30), 70),
           opt("Le blé, je le paie. La ville, nous en reparlerons.", "The grain I will pay for. The city we will discuss later.", pay("medium") + O(10), 35, poor("medium"), can_pay("medium")),
       ], left=("root", "interested"), theme="war", bg="throne_room", trigger=GT, once=True)
    M.text("Makhlad", "Makhlad", "Makhlad")
    M.text("oumma_mahdi_ziri_army", "Cavaliers sanhaja", "Sanhaja Riders")
    M.text("oumma_mahdi_kutama_army", "Kutama fidèles", "Faithful Kutama")

    ev(305, ("La robe de soie", "The Silk Robe"),
       ("Un déserteur nous a raconté cela en se grattant la tête. Après la prise des villes, on a offert à [donkey_man.GetFirstName] un cheval pur-sang et une robe de soie. Il les a acceptés. L'âne, personne ne sait ce qu'il est devenu. Le soir même, des hommes qui l'avaient suivi depuis le Djérid ont plié leur couverture. « On s'était levés contre un homme en soie », dit le déserteur.",
        "A deserter told us this while scratching his head. After the cities fell, [donkey_man.GetFirstName] was offered a thoroughbred horse and a silk robe. He accepted them. As for the donkey, nobody knows what became of it. That same evening, men who had followed him all the way from the Jerid folded up their blankets. \"We had risen against a man in silk,\" says the deserter."),
       [
           opt("Que chaque village l'apprenne, avec le prix de la robe.", "Let every village hear of it, and the price of the robe.",
               M.duel(305, "a", "intrigue", "scope:donkey_man",
                      ("Ses camps se vident par la queue", "His camps empty from the rear", O(20) + DESERT),
                      ("Il remet sa chemise de laine le lendemain", "He puts his woolen shirt back on the next day", O(-5))), 60),
           opt("Trouver l'âne. Le faire défiler dans Mahdia.", "Find the donkey. Parade it through Mahdia.", pay("minor") + F(10) + O(10) + "add_prestige = medium_prestige_gain\n", 45, "", can_pay("minor")),
           opt("Regarder ma propre manche.", "Look at my own sleeve.", "add_piety = major_piety_gain\nadd_stress = minor_stress_gain\n" + F(10) + stress(humble="-medium", arrogant="minor"), 25),
       ], left=("root", "schadenfreude"), right=("scope:donkey_man", "personality_greedy"), theme="intrigue", bg="army_camp", trigger=GT + "scope:story.var:donkey_man ?= { is_alive = yes }\n", immediate=YAZ, once=True)

    ev(306, ("Les fils des villes", "The Sons of the Cities"),
       ("Tunis, Béja, Laribus. Je lis les noms sur la liste comme on lit une liste de dettes, et c'en est une. Chaque ville que j'ai pressée, humiliée ou oubliée vient d'envoyer ses fils à l'Homme à l'âne, avec des lances neuves. Le secrétaire a laissé un blanc au bas de la page. « Pour demain », explique-t-il.",
        "Tunis, Beja, Laribus. I read the names on the list as one reads a list of debts, and so it is. Every city I squeezed, humiliated or forgot has just sent its sons to the Man on the Donkey, with new spears. The secretary has left a blank space at the foot of the page. \"For tomorrow,\" he explains."),
       [
           opt("Remettre les dettes. Toutes. Ce soir.", "Forgive the debts. All of them. Tonight.", pay("major") + O(25), 45, poor("major"), can_pay("major")),
           opt("Ils ont choisi. Qu'ils comptent leurs fils.", "They have chosen. Let them count their sons.", "add_dread = medium_dread_gain\n" + F(5) + stress(vengeful="-minor", compassionate="medium"), 50),
       ], left=("root", "worry"), theme="war", bg="study", trigger=GT + "scope:story.var:donkey_man ?= { is_alive = yes }\n",
       immediate=YAZ + "save_scope_as = defender\n" + M.tip("cities_rise", "#N Une nouvelle armée rejoint l'Homme à l'âne.#!", "#N A new army joins the Man on the Donkey.#!", "scope:donkey_man = {\n\tspawn_army = {\n\t\tname = oumma_mahdi_donkey_army\n\t\tlevies = {\n\t\t\tvalue = oumma_mahdi_donkey_levies\n\t\t\tmultiply = 0.4\n\t\t}\n\t\tmen_at_arms = { type = bowmen stacks = 3 }\n\t\tlocation = title:c_tabassa.title_province\n\t\tuses_supply = no\n\t\tinheritable = yes\n\t}\n}\n"))

    ev(307, ("Les portes restent fermées", "The Gates Stay Closed"),
       ("L'Homme à l'âne a prêché trois jours devant Béja. Le quatrième, une vieille femme lui a crié du haut du mur que le calife avait payé le puits, et que lui, qu'avait-il payé ? Il paraît que l'on a ri dans son propre camp. Ce n'est pas de l'amour. Je ne m'y trompe pas. Mais un royaume tient très bien avec des puits.",
        "The Man on the Donkey preached before Beja for three days. On the fourth, an old woman shouted from the wall that the caliph had paid for the well, and what had he ever paid for? They say there was laughter in his own camp. This is not love. I am not deceived. But a kingdom holds up very well on wells."),
       [
           opt("Un second puits pour Béja.", "A second well for Beja.", pay("minor") + legit("minor_legitimacy_gain") + DESERT, 50, "", can_pay("minor")),
           opt("Que Béja envoie donc ses archers.", "Then let Beja send its archers.", M.tip("beja_archers", "Des archers des villes rejoignent votre armée.", "Archers from the cities join your army.", "spawn_army = {\n\tname = oumma_mahdi_city_army\n\tlevies = 1200\n\tmen_at_arms = { type = bowmen stacks = 5 }\n\tlocation = root.capital_province\n\tuses_supply = no\n\tinheritable = yes\n}\n") + O(-10), 50),
       ], left=("root", "personality_content"), theme="war", bg="council_chamber", trigger=GT, immediate=YAZ)
    M.text("oumma_mahdi_city_army", "Archers des villes", "City Archers")

    # Fins -----------------------------------------------------------------------
    ev(310, ("Celui qui a survécu à la promesse", "The One Who Outlived the Promise"),
       ("On a retrouvé le révolté dans un ravin, couvert de blessures, trop fier pour dire qu'il avait soif. Je suis resté longtemps à le regarder. Il avait raison sur les impôts. Les Kutama chantent dans la cour, les savants de Kairouan demandent audience, et mon scribe attend de savoir quel nom graver sur les monnaies. La terre n'est pas remplie de justice. Mais il y a un royaume, il est debout, et demain il y aura du pain.",
        "They found the rebel in a ravine, covered in wounds, too proud to say that he was thirsty. I stood looking at him for a long time. He was right about the taxes. The Kutama are singing in the courtyard, the scholars of Kairouan request an audience, and my scribe is waiting to know what name to strike on the coins. The earth is not filled with justice. But there is a kingdom, it is standing, and tomorrow there will be bread."),
       [
           opt("« Al-Mansur. » Le Victorieux.", "\"Al-Mansur.\" The Victorious.", "give_nickname = nick_al_mansur\nadd_prestige = massive_prestige_gain\n" + legit("major_legitimacy_gain") + cmod("oumma_mahdi_promise_modifier", 50) + "add_stress = major_stress_loss\n", 60),
           opt("Gravez le nom de Dieu, et baissez l'impôt.", "Strike the name of God, and lower the tax.", "add_piety = massive_piety_gain\n" + legit("medium_legitimacy_gain") + cmod("oumma_mahdi_promise_modifier", 50) + cmod("oumma_mahdi_tolerance_modifier", 30) + stress(just="-major", greedy="medium"), 45, "ai_value_modifier = { ai_compassion = 0.5 }"),
       ], left=("root", "personality_bold"), theme="crown", trigger="is_alive = yes\nis_landed = yes\n")

    ev(311, ("La porte ouverte", "The Open Gate"),
       ("La porte n'a pas été enfoncée. Quelqu'un l'a ouverte de l'intérieur, comme toujours. Du pont du navire, je regarde s'éloigner la côte où l'on nous avait promis la fin des temps. Elle nous a donné quelques années, ce qui est déjà beaucoup. Ma sœur a sauvé les livres. Un vieux Kutama a sauvé la bannière, roulée autour de son corps sous sa chemise. « La première fois aussi, dit-il, nous avons commencé avec rien. »",
        "The gate was not broken down. Someone opened it from the inside, as always. From the deck of the ship, I watch the coast grow smaller, where we were promised the end of time. It gave us a few years, which is already a great deal. My sister saved the books. An old Kutama saved the banner, rolled around his body beneath his shirt. \"The first time, too,\" he says, \"we started with nothing.\""),
       [
           opt("Alors nous recommencerons.", "Then we will begin again.", "add_pressed_claim = title:k_africa\nadd_prestige = medium_prestige_loss\n" + stress(ambitious="-medium", stubborn="-medium"), 60),
           opt("Les livres d'abord. Les royaumes viennent après.", "The books first. Kingdoms come later.", "add_piety = major_piety_gain\nadd_learning_lifestyle_xp = 2000\nadd_stress = medium_stress_loss\n", 40),
       ], left=("root", "sadness"), theme="death", bg="docks", trigger="is_alive = yes")

    ev(390, ("La maison du Mahdi sans royaume", "The House of the Mahdi, Without a Kingdom"),
       ("L'Ifriqiya appartient à un autre. On prononce son nom au prêche, avec la même conviction qu'on mettait à prononcer le mien. Quelques Kutama sont restés. Ils m'appellent encore imam, à voix basse, ce qui me rajeunit : c'est ainsi que l'on parlait de nous dans mon enfance. Un imam caché n'a besoin que d'une porte, d'une lampe et de patience.",
        "Ifriqiya belongs to another. That ruler's name is spoken in the sermon, with the very conviction people used to put into mine. A few Kutama have stayed. They still call me imam, in low voices, which makes me feel younger: that is how people spoke of us when I was a child. A hidden imam needs only a door, a lamp and patience."),
       [
           opt("Nous savons attendre.", "We know how to wait.", "add_piety = major_piety_gain\n" + stress(patient="-medium", impatient="medium"), 50),
           opt("Pas cette fois.", "Not this time.", "add_pressed_claim = title:k_africa\nadd_stress = medium_stress_gain\n", 50),
       ], left=("root", "sadness"), theme="faith", bg="study", trigger="is_alive = yes")

    # Ailleurs -------------------------------------------------------------------
    DT = "oumma_is_muslim_trigger = yes\nis_landed = yes\nis_capable_adult = yes\n"
    ev(400, ("L'étranger qui pose des questions", "The Stranger Who Asks Questions"),
       ("Il est médecin, dit-il, ou poète, cela dépend des soirs. Il a soigné mon intendant et refusé d'être payé. À table, il ne contredit personne ; il demande. Pourquoi sept cieux ? Pourquoi sept versets dans la première sourate ? Quand on lui retourne la question, il sourit et parle du temps qu'il fait. Mon chapelain ne dort plus. Il m'a glissé un mot : « Celui-là vient de l'imam d'Ifriqiya. »",
        "He is a physician, he says, or a poet, depending on the evening. He healed my steward and refused to be paid. At table, he contradicts nobody; he asks. Why seven heavens? Why seven verses in the first chapter? When the question is turned back on him, he smiles and speaks of the weather. My chaplain no longer sleeps. He slipped me a note: \"That one comes from the imam of Ifriqiya.\""),
       [
           opt("Reste. Tes questions me plaisent.", "Stay. I like your questions.", M.tip("dai_stays", "L'étranger s'installe à votre cour. Vous le reverrez.", "The stranger settles at your court. You will see him again.", later(401, NS, "{ 300 600 }")) + "add_learning_lifestyle_xp = 750\n" + stress(cynical="-minor", zealous="medium"), 30),
           opt("Dispute publique, vendredi, avec mon chapelain.", "A public debate, on Friday, with my chaplain.",
               M.duel(400, "b", "learning", "decent_skill_rating",
                      ("On découvre le missionnaire sous le médecin", "The missionary is uncovered beneath the physician", "add_piety = major_piety_gain\n" + legit("minor_legitimacy_gain")),
                      ("Le chapelain bafouille, et la salle s'en souvient", "The chaplain stammers, and the hall remembers", "add_piety = medium_piety_loss\n" + later(401, NS, "{ 300 600 }"))), 40),
           opt("Son maître paie bien. Et s'il me payait aussi ?", "His master pays well. What if he paid me too?", "add_gold = minor_gold_value\nadd_piety = medium_piety_loss\n" + stress(greedy="-minor", honest="medium"), 20, "ai_value_modifier = { ai_greed = 0.5 }"),
           opt("Hors de mes terres, avant la nuit.", "Off my lands, before nightfall.", "add_dread = minor_dread_gain\nadd_piety = minor_piety_gain\n", 45),
       ], left=("root", "interested"), theme="faith", bg="feast", trigger=DT, immediate="add_character_flag = { flag = oumma_mahdi_met_dai years = 12 }\n")

    ev(401, ("Le dedans des mots", "The Inside of Words"),
       ("Un soir, il a fermé la porte et cessé de poser des questions. Il a parlé longtemps. De l'imam vivant, du sens sous la lettre, d'un serment que l'on prête une main sur le cœur et l'autre sur les lèvres. C'était beau, je dois le reconnaître. J'ai vu, à la lueur de la lampe, que je n'étais pas le premier de cette maison à l'écouter : il connaissait déjà la marche qui grince.",
        "One evening, he closed the door and stopped asking questions. He spoke for a long time. Of the living imam, of the meaning beneath the letter, of an oath sworn with one hand on the heart and the other on the lips. It was beautiful, I must admit. By the light of the lamp I understood that I was not the first in this house to listen to him: he already knew which step creaks."),
       [
           opt("Poser la main sur mon cœur.", "Lay my hand on my heart.", "set_character_faith = faith:shia\nset_character_rite = rite:ismaili\nadd_piety = major_piety_gain\n" + stress(zealous="major", honest="-minor"), 2, "ai_value_modifier = { ai_zeal = -0.1 }", "NOT = { has_title = title:d_sunni }"),
           opt("Écouter encore. Ne rien jurer.", "Go on listening. Swear nothing.", cmod("oumma_mahdi_secret_circle_modifier", 10) + "add_stress = medium_stress_loss\n" + stress(zealous="major", cynical="-medium"), 35),
           opt("Lui confier un message pour son maître.", "Entrust him with a message for his master.", "title:d_shiite.holder ?= {\n\tadd_opinion = { target = root modifier = pleased_opinion opinion = 40 }\n}\nadd_opinion = { target = title:d_shiite.holder modifier = pleased_opinion opinion = 20 }\nadd_prestige = medium_prestige_gain\n", 30, "", "exists = title:d_shiite.holder"),
           opt("Appeler les gardes. Et réparer la marche.", "Call the guards. And have the step repaired.", "add_piety = major_piety_gain\nadd_dread = medium_dread_gain\n" + stress(compassionate="minor", zealous="-medium", gregarious="minor"), 45),
       ], left=("root", "thinking"), theme="learning", bg="study", trigger=DT)

    ev(410, ("La vie du Mahdi", "The Life of the Mahdi"),
       ("La nouvelle court plus vite que les caravanes : [mahdi.GetFirstName] a pris l'Ifriqiya. Un homme que Bagdad cherchait de prison en prison est maintenant calife, avec un peuple qui attend de lui la fin de l'injustice et un missionnaire qui commence à douter. Son histoire ne fait que commencer, et rien n'y est écrit d'avance.",
        "The news travels faster than the caravans: [mahdi.GetFirstName] has taken Ifriqiya. A man whom Baghdad hunted from prison to prison is now caliph, with a people who expect him to end injustice, and a missionary who is beginning to doubt. His story is only beginning, and nothing in it is written in advance."),
       [
           opt("Je continue ma propre histoire.", "I continue my own story.", "", 100),
           opt("Devenir [mahdi.GetFirstName].", "Become [mahdi.GetFirstName].", "custom_tooltip = oumma_mahdi_become_tt\nset_player_character = scope:mahdi\n", 0, "", "scope:mahdi ?= {\n\tis_alive = yes\n\tis_ai = yes\n\tis_landed = yes\n}"),
       ], left=("scope:mahdi", "personality_zealous"), theme="faith", trigger="scope:mahdi ?= {\n\tis_alive = yes\n\tis_landed = yes\n}\nis_ai = no")
    M.text("oumma_mahdi_become_tt", "Vous jouez désormais [mahdi.GetFirstName] et sa maison. Votre personnage actuel passe à l'ordinateur.", "You now play as [mahdi.GetFirstName] and his house. Your current character is handed to the computer.")

    M.hidden(9980, "scope:story = { oumma_mahdi_transfer_effect = yes }\n", trigger="exists = scope:story", scope="landed_title")

    A.put("common/scripted_effects/oumma_mahdi_events_effects.txt", """
# scope = souverain fatimide.
oumma_mahdi_lose_kutama_effect = {
	custom_tooltip = oumma_mahdi_lose_kutama_tt
	hidden_effect = {
		remove_character_modifier = oumma_rival_kutama_state_modifier
		# oumma_rival_mahdi_state_yearly_effect ne les rend pas à l'héritier.
		set_global_variable = { name = oumma_rival_kutama_gone value = yes years = 25 }
	}
}

# scope = souverain fatimide. Abu Yazid Makhlad, maître d'école ibadite du Djérid.
oumma_mahdi_create_donkey_man_effect = {
	if = {
		limit = { NOT = { scope:story.var:donkey_man ?= { is_alive = yes } } }
		create_character = {
			name = Makhlad
			age = { 52 60 }
			gender_female_chance = 0
			faith = faith:kharijite
			rite = rite:ibadi
			culture = culture:butr
			dynasty = none
			location = title:c_tabassa.title_province
			trait = education_martial_3
			trait = zealous
			trait = stubborn
			trait = humble
			trait = peasant_leader
			random_traits = no
			save_scope_as = donkey_man
		}
		scope:donkey_man = {
			give_nickname = nick_oumma_man_on_the_donkey
			add_martial_skill = 6
			add_diplomacy_skill = 8
		}
		scope:story = { set_variable = { name = donkey_man value = scope:donkey_man } }
	}
}

# scope = souverain fatimide. Les Kutama répondent à l'appel, selon leur foi.
oumma_mahdi_kutama_army_effect = {
	spawn_army = {
		name = oumma_mahdi_kutama_army
		levies = {
			value = scope:story.var:fervor
			multiply = 45
			if = {
				limit = { scope:story = { has_variable = missionary_loyal } }
				add = 1500
			}
			min = 400
		}
		men_at_arms = { type = mubarizun stacks = 3 }
		location = capital_province
		uses_supply = no
		inheritable = yes
	}
}
""")


def on_actions():
    A.put("common/on_action/oumma_mahdi_on_actions.txt", """
yearly_global_pulse = { on_actions = { oumma_dawa_yearly } }

oumma_dawa_yearly = {
	effect = { oumma_dawa_start_yearly_effect = yes }
}

oumma_dawa_kairouan_events = {
	random_events = {
		100 = oumma_dawa.0010
		100 = oumma_dawa.0011
		120 = oumma_dawa.0012
		100 = oumma_dawa.0013
		140 = oumma_dawa.0030
		160 = oumma_dawa.0031
		200 = oumma_dawa.0032
		300 = oumma_dawa.0014
		60 = oumma_dawa.0015
	}
}

oumma_dawa_baghdad_events = {
	random_events = {
		60 = 0
		100 = oumma_dawa.0020
		100 = oumma_dawa.0021
		100 = oumma_dawa.0022
	}
}

oumma_mahdi_promise_events = {
	random_events = {
		200 = oumma_mahdi.0101
		200 = oumma_mahdi.0102
		200 = oumma_mahdi.0106
		100 = oumma_mahdi.0107
		100 = oumma_mahdi.0108
		160 = oumma_mahdi.0120
		160 = oumma_mahdi.0121
		80 = oumma_mahdi.0122
	}
}

oumma_mahdi_city_events = {
	random_events = {
		60 = 0
		300 = oumma_mahdi.0201
		300 = oumma_mahdi.0202
		100 = oumma_mahdi.0106
		100 = oumma_mahdi.0107
		60 = oumma_mahdi.0108
		100 = oumma_mahdi.0210
		100 = oumma_mahdi.0211
		150 = oumma_mahdi.0212
		120 = oumma_mahdi.0122
		100 = oumma_mahdi.0217
		140 = oumma_mahdi.0501
		80 = oumma_mahdi.0503
		80 = oumma_mahdi.0504
		80 = oumma_mahdi.0505
		80 = oumma_mahdi.0507
		100 = oumma_mahdi.0213
		100 = oumma_mahdi.0214
		60 = oumma_mahdi.0215
		100 = oumma_mahdi.0216
	}
}

oumma_mahdi_war_events = {
	random_events = {
		100 = oumma_mahdi.0302
		100 = oumma_mahdi.0303
		100 = oumma_mahdi.0304
		100 = oumma_mahdi.0305
	}
}
""")


def main():
    dawa_scripts()
    effects()
    war()
    mahdi_war.files()
    mahdi_nile.scripts()
    dawa_events()
    mahdi_war.events()
    mahdi_events()
    mahdi_nile.events()
    on_actions()
    A.write_events("events/oumma_dawa_events.txt")
    M.write_events("events/oumma_mahdi_events.txt")
    write_loc(A.L, "oumma_dawa")
    write_loc(M.L, "oumma_mahdi")
    print("Mahdi écrit :", A.count, "+", M.count, "évènements,", len(A.L.rows) + len(M.L.rows), "textes")


if __name__ == "__main__":
    main()
