"""Récit « Le calife et ses gardes turcs » (0.13.0, allongé en 0.15.0).

Samarra, 867 : les gardes font et défont les califes. Le récit suit le SIÈGE du calife, pas l'homme :
un calife déposé ou mort laisse les gardes, leur chef et leur colère à son successeur.

Quatre temps : la solde, les deux chefs, l'armée du calife, le jour de la revue. À tout moment, si la colère
des gardes atteint 80, ils entrent au palais la nuit. Fins : gardes brisés (vraie guerre), gardes liés par
la terre, ou calife en cage, dont on peut encore sortir.
guard_plot.py ajoute les décisions, le complot, le combat au palais, l'enfant Takin et la vie en cage.

    python3 tools/gen/v12/gen_guard_story.py
"""
from guard_common import (CHIEF, DEPOSE, END, GT, NS, P, PRINCE, REVOLT, RIVAL, S, SC, SP, SR, W, flag, next_)
from story_lib import block, can_pay, ind, legit, like, log, mods_file, opt, pay, poor, stress, write_loc
import guard_plot


###############################################################################
# Récit
###############################################################################

def story():
    S.put("common/story_cycles/oumma_guard_story.txt", """
oumma_story_guard = {
	visible = yes
	icon = { reference = "gfx/interface/icons/regimenttypes/palace_guards.dds" }
	background = { reference = "gfx/interface/illustrations/event_scenes/armory.dds" }

	visualization = {
		custom_string_key = oumma_guard_story_info
		character = { variable_name = "chief" label = "oumma_guard_chief_label" }
		character_list = { variable_name = "figures" label = "oumma_guard_figures_label" }
		basic_counter = {
			variable_name = "wrath"
			min = 0
			max = 100
			label = "oumma_guard_wrath_label"
			tooltip = "oumma_guard_wrath_label_tt"
		}
		basic_counter = {
			variable_name = "palace"
			min = 0
			max = 100
			label = "oumma_guard_palace_label"
			tooltip = "oumma_guard_palace_label_tt"
		}
		basic_counter = {
			variable_name = "plot"
			min = 0
			max = 100
			label = "oumma_guard_plot_label"
			tooltip = "oumma_guard_plot_label_tt"
		}
	}

	on_setup = {
		set_variable = { name = wrath value = 45 }
		set_variable = { name = palace value = 25 }
		set_variable = { name = phase value = 1 }
		set_variable = { name = beats value = 0 }
		set_variable = { name = depositions value = 0 }
		set_variable = { name = plot value = 0 }
		set_variable = { name = fight value = 0 }
		set_variable = { name = boy_step value = 0 }
		set_variable = { name = boy_bond value = 0 }
	}

	on_end = {
		story_owner = {
			if = {
				limit = { is_alive = yes has_character_modifier = oumma_guard_cage_modifier }
				remove_character_modifier = oumma_guard_cage_modifier
			}
		}
	}

	# Le récit suit le siège du calife, comme l'eunuque suit le titre de l'empereur.
	on_owner_death = {
		save_scope_as = story
		if = {
			limit = { exists = var:seat }
			var:seat = { trigger_event = { id = oumma_guard.9980 delayed = yes } }
		}
		else = { end_story = yes }
	}

	# Entretien : calife déposé, chef disparu, colère qui monte seule.
	effect_group = {
		months = 1
		triggered_effect = {
			trigger = { always = yes }
			effect = { oumma_guard_upkeep_effect = yes }
		}
	}

	# La nuit du palais passe avant tout le reste.
	effect_group = {
		days = { 25 45 }
		trigger = {
			var:phase < 5
			story_owner = {
				is_alive = yes
				oumma_guard_host_trigger = yes
				is_imprisoned = no
			}
			NOR = {
				has_variable = quiet
				has_variable = revolt
				has_variable = just_deposed
			}
			var:chief ?= { is_alive = yes }
			var:wrath >= 80
		}
		triggered_effect = {
			trigger = { always = yes }
			effect = {
				set_variable = { name = quiet value = yes months = 18 }
				story_owner = { trigger_event = oumma_guard.0500 }
			}
		}
	}

	# Le complot du calife contre sa garde.
	effect_group = {
		days = { 60 110 }
		trigger = {
			has_variable = plot_open
			var:phase < 5
			story_owner = {
				is_alive = yes
				oumma_guard_host_trigger = yes
				is_imprisoned = no
			}
			NOR = {
				has_variable = revolt
				has_variable = just_deposed
			}
			var:chief ?= { is_alive = yes }
		}
		triggered_effect = {
			trigger = { always = yes }
			effect = { story_owner = { trigger_event = { on_action = oumma_guard_plot_events } } }
		}
	}

	# Un enfant du palais grandit.
	effect_group = {
		days = { 300 420 }
		trigger = {
			story_owner = {
				is_alive = yes
				oumma_guard_host_trigger = yes
				is_imprisoned = no
			}
			NOR = {
				has_variable = revolt
				has_variable = just_deposed
			}
		}
		first_valid = {
			triggered_effect = {
				trigger = { var:boy_step = 0 var:phase < 5 }
				effect = {
					set_variable = { name = boy_step value = 1 }
					story_owner = { trigger_event = oumma_guard.1000 }
				}
			}
			triggered_effect = {
				trigger = {
					var:boy_step = 1
					var:boy ?= { is_alive = yes }
				}
				effect = {
					set_variable = { name = boy_step value = 2 }
					story_owner = { trigger_event = oumma_guard.1001 }
				}
			}
			triggered_effect = {
				trigger = {
					var:boy_step = 2
					var:boy ?= { is_alive = yes }
					var:chief ?= { is_alive = yes }
				}
				effect = {
					set_variable = { name = boy_step value = 3 }
					story_owner = { trigger_event = oumma_guard.1002 }
				}
			}
			triggered_effect = {
				trigger = {
					var:boy_step = 3
					var:boy ?= {
						is_alive = yes
						is_adult = yes
					}
				}
				effect = {
					set_variable = { name = boy_step value = 4 }
					story_owner = { trigger_event = oumma_guard.1003 }
				}
			}
		}
	}

	# Le fil du récit.
	effect_group = {
		days = { 130 240 }
		trigger = {
			story_owner = {
				is_alive = yes
				oumma_guard_host_trigger = yes
				is_imprisoned = no
			}
			NOR = {
				has_variable = revolt
				has_variable = just_deposed
			}
			var:chief ?= { is_alive = yes }
		}
		first_valid = {
			triggered_effect = {
				trigger = { var:phase = 1 var:beats >= 4 }
				effect = {
					set_variable = { name = phase value = 2 }
					set_variable = { name = beats value = 0 }
					story_owner = { trigger_event = oumma_guard.0200 }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 2 var:beats >= 3 }
				effect = {
					set_variable = { name = phase value = 3 }
					set_variable = { name = beats value = 0 }
					oumma_guard_find_prince_effect = yes
					if = {
						limit = { exists = var:prince }
						story_owner = { trigger_event = oumma_guard.0300 }
					}
					else = { story_owner = { trigger_event = oumma_guard.0301 } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 3 var:beats >= 5 }
				effect = {
					set_variable = { name = phase value = 4 }
					story_owner = { trigger_event = oumma_guard.0400 }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 4 }
				effect = { story_owner = { trigger_event = oumma_guard.0400 } }
			}
			triggered_effect = {
				trigger = { var:phase = 1 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_guard_wages_events } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 2 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_guard_commanders_events } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 3 }
				effect = {
					change_variable = { name = beats add = 1 }
					story_owner = { trigger_event = { on_action = oumma_guard_army_events } }
				}
			}
			triggered_effect = {
				trigger = { var:phase = 5 }
				effect = { story_owner = { trigger_event = { on_action = oumma_guard_cage_events } } }
			}
		}
	}
}
""")
    for k, fr, en in (
        ("oumma_story_guard", "Le calife et ses gardes turcs", "The Caliph and His Turkish Guards"),
        ("oumma_story_guard_desc", "Achetés enfants aux confins de la steppe, les gardes turcs devaient protéger le calife. Ils ont compris depuis que celui qui garde la porte choisit aussi qui la franchit.",
         "Bought as boys at the edge of the steppe, the Turkish guards were meant to protect the caliph. They have since understood that whoever holds the door also chooses who walks through it."),
        ("oumma_guard_story_info", "À 80 de colère, les gardes entrent au palais la nuit et peuvent déposer le calife. Vous pouvez attendre, négocier, ou monter un complot et frapper le premier. Votre emprise décide de ceux qui vous resteront fidèles ce soir-là, et de la taille de la révolte si vous voulez briser la garde. Ce récit passe au calife suivant si vous mourez ou si l'on vous dépose.",
         "At 80 anger, the guards enter the palace by night and may depose the caliph. You can wait, bargain, or build a plot and strike first. Your grip decides who stays loyal that evening, and how large the revolt will be if you choose to break the guard. This story passes to the next caliph if you die or are deposed."),
        ("oumma_guard_chief_label", "Chef des gardes", "Commander of the Guards"),
        ("oumma_guard_figures_label", "Au palais", "In the Palace"),
        ("oumma_guard_wrath_label", "Colère des gardes", "Anger of the Guards"),
        ("oumma_guard_wrath_label_tt", "Monte avec les soldes en retard, et plus vite en temps de guerre. À 80, les gardes entrent au palais.", "Rises with late wages, and faster in wartime. At 80, the guards enter the palace."),
        ("oumma_guard_palace_label", "Emprise du calife", "Grip of the Caliph"),
        ("oumma_guard_palace_label_tt", "Vos fidèles au palais, dans l'armée et dans la rue. Elle affaiblit la révolte des gardes.", "Your loyal men in the palace, the army and the street. It weakens a revolt of the guards."),
    ):
        S.text(k, fr, en)


###############################################################################
# Conditions, effets, valeurs
###############################################################################

def scripts():
    S.put("common/scripted_triggers/oumma_guard_triggers.txt", """
# scope = personnage : un calife maître chez lui, donc à la merci de sa propre garde.
# Cordoue avait ses gardes slaves, et une autre histoire.
oumma_guard_host_trigger = {
	is_landed = yes
	is_independent_ruler = yes
	oumma_l01_caliph_trigger = yes
	highest_held_title_tier >= tier_kingdom
	NOT = { capital_province ?= { geographical_region = oumma_grand_dar_hispania } }
	NOT = {
		any_owned_story = {
			OR = {
				story_type = oumma_story_claimant
				story_type = oumma_story_almohad
			}
		}
	}
}

oumma_guard_in_story_trigger = {
	any_owned_story = { story_type = oumma_story_guard }
}
""")
    S.put("common/script_values/oumma_guard_values.txt", """
# Révolte des gardes. scope:defender = calife, scope:story = récit.
oumma_guard_revolt_factor = {
	value = 0.45
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:wrath
			divide = 200
		}
		subtract = {
			value = scope:story.var:palace
			divide = 250
		}
		# Une garde surprise dans son propre palais part avec moins d'hommes.
		if = {
			limit = { scope:story = { has_variable = struck_first } }
			subtract = 0.15
		}
	}
	min = 0.2
	max = 0.9
}

oumma_guard_revolt_levies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.max_military_strength
	}
	multiply = oumma_guard_revolt_factor
	multiply = 0.6
	min = 1200
	max = 9000
	round = yes
}

# Des soldats de métier, pas des paysans.
oumma_guard_revolt_companies = {
	value = 0
	if = {
		limit = { exists = scope:defender }
		add = scope:defender.max_military_strength
	}
	multiply = oumma_guard_revolt_factor
	divide = 500
	min = 3
	max = 14
	round = yes
}

# La troupe qui choisit le calife la nuit du palais.
oumma_guard_night_loyal = {
	value = scope:story.var:palace
	add = martial
	add = prowess
	min = 5
	max = 90
}

oumma_guard_night_lost = {
	value = 100
	subtract = oumma_guard_night_loyal
}
""")
    S.put("common/scripted_effects/oumma_guard_effects.txt", """
# scope = calife. Ouvre le récit.
oumma_guard_start_effect = {
	save_scope_as = host
	create_story = {
		type = oumma_story_guard
		save_scope_as = story
	}
	if = {
		limit = { faith.religious_head_title.holder ?= scope:host }
		scope:story = { set_variable = { name = seat value = scope:host.faith.religious_head_title } }
	}
	else = {
		scope:story = { set_variable = { name = seat value = scope:host.primary_title } }
	}
	# 867 : Salih ibn Wasif tient la garde de Samarra, Musa ibn Bugha l'armée du Jibal.
	if = {
		limit = {
			has_title = title:d_sunni
			current_date < 870.1.1
			character:turkish000008 ?= { is_alive = yes is_ruler = no is_imprisoned = no }
		}
		character:turkish000008 = {
			if = {
				limit = { NOT = { employer ?= scope:host } }
				set_employer = scope:host
			}
		}
		scope:story = {
			set_variable = { name = chief value = character:turkish000008 }
			set_variable = { name = samarra value = yes }
		}
	}
	if = {
		limit = {
			scope:story = { has_variable = samarra }
			character:163132 ?= { is_alive = yes is_imprisoned = no }
		}
		scope:story = { set_variable = { name = rival value = character:163132 } }
	}
	scope:story = {
		if = {
			limit = { NOT = { exists = var:chief } }
			oumma_guard_new_commander_effect = { ROLE = chief }
		}
		if = {
			limit = { NOT = { exists = var:rival } }
			oumma_guard_new_commander_effect = { ROLE = rival }
		}
		oumma_guard_figures_effect = yes
	}
	set_global_variable = { name = oumma_guard_recent value = yes years = 40 }
	trigger_event = { id = oumma_guard.0001 days = 5 }
	""" + log("guard_story_start", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t").rstrip("\t") + """}

# scope = récit. Un officier turc de la garde prend la place laissée vide.
oumma_guard_new_commander_effect = {
	story_owner = { save_scope_as = host }
	create_character = {
		template = new_commander_character
		employer = scope:host
		gender_female_chance = 0
		faith = scope:host.faith
		culture = culture:turkish
		save_scope_as = new_commander
	}
	scope:new_commander = {
		add_trait = oumma_mamluk_origin
		add_martial_skill = 4
	}
	set_variable = { name = $ROLE$ value = scope:new_commander }
}

# scope = récit. Les visages montrés dans la fenêtre du récit.
oumma_guard_figures_effect = {
	clear_variable_list = figures
	if = {
		limit = { var:rival ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:rival }
	}
	if = {
		limit = { var:prince ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:prince }
	}
	if = {
		limit = { var:boy ?= { is_alive = yes } }
		add_to_variable_list = { name = figures target = var:boy }
	}
}

# scope = récit. Un parent sans terre, le meilleur soldat, qui n'est pas l'héritier.
oumma_guard_find_prince_effect = {
	story_owner = { save_scope_as = host }
	scope:host = {
		ordered_close_family_member = {
			limit = {
				is_adult = yes
				is_male = yes
				is_ruler = no
				is_imprisoned = no
				NOT = { has_trait = incapable }
				house ?= scope:host.house
				NOT = { this = scope:host.primary_heir }
			}
			order_by = martial
			check_range_bounds = no
			save_scope_as = found_prince
		}
	}
	if = {
		limit = { exists = scope:found_prince }
		set_variable = { name = prince value = scope:found_prince }
		oumma_guard_figures_effect = yes
	}
}

# scope = récit. Le siège a changé de main : par la mort, ou par la garde.
oumma_guard_transfer_effect = {
	save_scope_as = story
	if = {
		limit = {
			var:seat.holder ?= {
				is_alive = yes
				oumma_guard_host_trigger = yes
				oumma_guard_in_story_trigger = no
			}
		}
		var:seat.holder = { save_scope_as = new_host }
		make_story_owner = scope:new_host
		var:chief ?= {
			if = {
				limit = {
					is_alive = yes
					is_ruler = no
					is_imprisoned = no
					NOT = { employer ?= scope:new_host }
				}
				set_employer = scope:new_host
			}
		}
		if = {
			limit = { var:prince ?= scope:new_host }
			remove_variable = prince
		}
		var:boy ?= {
			if = {
				limit = {
					is_alive = yes
					is_ruler = no
					is_imprisoned = no
					NOT = { employer ?= scope:new_host }
				}
				set_employer = scope:new_host
			}
		}
		# Le complot meurt avec celui qui le menait.
		remove_variable = plot_open
		set_variable = { name = plot value = 0 }
		oumma_guard_figures_effect = yes
		if = {
			limit = { has_variable = just_deposed }
			remove_variable = just_deposed
			if = {
				limit = { var:phase = 5 }
				scope:new_host = {
					add_character_modifier = { modifier = oumma_guard_cage_modifier }
					trigger_event = { id = oumma_guard.0902 days = 3 }
				}
			}
			else = { scope:new_host = { trigger_event = { id = oumma_guard.0510 days = 3 } } }
		}
		else_if = {
			limit = { NOT = { has_variable = revolt } }
			if = {
				limit = { var:phase = 5 }
				scope:new_host = { add_character_modifier = { modifier = oumma_guard_cage_modifier } }
			}
			else = { scope:new_host = { trigger_event = { id = oumma_guard.0520 days = 10 } } }
		}
	}
	else = { end_story = yes }
}

# scope = récit, chaque mois.
oumma_guard_upkeep_effect = {
	save_scope_as = story
	if = {
		limit = {
			NOT = { exists = var:seat }
		}
		end_story = yes
	}
	# Pendant qu'un joueur déposé choisit la suite de sa vie, le titre peut rester en place quelques jours.
	else_if = {
		limit = {
			NOT = { var:seat.holder ?= story_owner }
		}
		oumma_guard_transfer_effect = yes
	}
	else_if = {
		limit = { story_owner = { oumma_guard_host_trigger = no } }
		end_story = yes
	}
	else = {
		if = {
			limit = {
				NOT = { has_variable = revolt }
				NOT = { var:chief ?= { is_alive = yes is_imprisoned = no is_ruler = no } }
			}
			# Sans chef, la cage s'ouvre d'elle-même ; ailleurs, un autre officier s'avance.
			if = {
				limit = { var:phase = 5 }
				story_owner = { trigger_event = oumma_guard.0903 }
			}
			else = {
				if = {
					limit = {
						var:rival ?= {
							is_alive = yes
							is_ruler = no
							is_imprisoned = no
							employer ?= scope:story.story_owner
						}
					}
					set_variable = { name = chief value = var:rival }
					oumma_guard_new_commander_effect = { ROLE = rival }
				}
				else = { oumma_guard_new_commander_effect = { ROLE = chief } }
				oumma_guard_figures_effect = yes
			}
		}
		if = {
			limit = {
				var:phase < 5
				NOT = { has_variable = revolt }
			}
			change_variable = { name = wrath add = 0.5 }
			if = {
				limit = { story_owner = { OR = { is_at_war = yes gold < 0 } } }
				change_variable = { name = wrath add = 0.5 }
			}
			clamp_variable = { name = wrath min = 0 max = 100 }
		}
		# Un secret que l'on garde longtemps finit par sortir.
		if = {
			limit = {
				has_variable = plot_open
				NOT = { has_variable = plot_quiet }
				var:phase < 5
				NOT = { has_variable = revolt }
			}
			random = {
				chance = 1
				modifier = { add = 2 var:plot >= 40 }
				modifier = { add = 3 var:plot >= 70 }
				modifier = { add = -1 has_variable = plot_boy }
				modifier = { add = -1 has_variable = boy_listens }
				set_variable = { name = plot_quiet value = yes months = 12 }
				story_owner = { trigger_event = oumma_guard.1106 }
			}
		}
		# La guerre a pu finir autrement que par une victoire ou une défaite.
		if = {
			limit = {
				has_variable = revolt
				story_owner = {
					NOT = { any_character_war = { using_cb = oumma_guard_revolt_war } }
				}
				NOT = { has_variable = just_deposed }
			}
			story_owner = { oumma_guard_end_broken_effect = yes }
		}
	}
}

# scope = calife, déposé par sa garde au profit de son héritier (effet du jeu, comme pour le grand émir).
oumma_guard_depose_effect = {
	save_scope_as = fallen
	custom_tooltip = oumma_guard_depose_tt
	hidden_effect = {
		scope:story = {
			change_variable = { name = depositions add = 1 }
			set_variable = { name = wrath value = 40 }
			change_variable = { name = palace add = -10 }
			clamp_variable = { name = palace min = 0 max = 100 }
			set_variable = { name = just_deposed value = yes }
			set_variable = { name = fallen value = scope:fallen }
			remove_variable = plot_open
		}
		every_player = {
			limit = {
				oumma_is_muslim_trigger = yes
				this != scope:fallen
				NOT = { this = scope:fallen.primary_heir }
			}
			trigger_event = { id = oumma_guard.0700 days = 10 }
		}
		""" + log("guard_deposition", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t\t").rstrip("\t") + """
	}
	depose_effect = { DEPOSER = scope:chief }
}

# scope = calife. La garde se soulève : titre temporaire et armée, comme la révolte des Zanj.
oumma_guard_revolt_effect = {
	custom_tooltip = oumma_guard_revolt_tt
	hidden_effect = {
		save_scope_as = defender
		scope:story = {
			set_variable = { name = revolt value = yes }
			var:chief = { save_scope_as = rebel }
		}
		capital_county = { save_scope_as = rebel_county }
		create_dynamic_title = {
			tier = duchy
			name = oumma_guard_revolt_title
			adj = oumma_guard_revolt_title_adj
		}
		create_title_and_vassal_change = {
			type = created
			save_scope_as = change
			add_claim_on_loss = no
		}
		scope:new_title = {
			set_capital_county = scope:rebel_county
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
				cb = oumma_guard_revolt_war
				target = scope:defender
			}
			spawn_army = {
				name = oumma_guard_revolt_army
				levies = oumma_guard_revolt_levies
				men_at_arms = { type = armored_horsemen stacks = oumma_guard_revolt_companies }
				men_at_arms = { type = light_horsemen stacks = oumma_guard_revolt_companies }
				men_at_arms = { type = bowmen stacks = oumma_guard_revolt_companies }
				men_at_arms = { type = onager stacks = 2 }
				location = scope:rebel_county.title_province
				uses_supply = no
				inheritable = yes
			}
		}
		# Chaque grand vassal doit choisir, les joueurs d'abord.
		every_vassal = {
			limit = { is_ai = no }
			trigger_event = { id = oumma_guard.0601 days = 3 }
		}
		ordered_vassal = {
			limit = {
				is_ai = yes
				oumma_is_muslim_trigger = yes
				is_capable_adult = yes
			}
			order_by = max_military_strength
			check_range_bounds = no
			trigger_event = { id = oumma_guard.0601 days = 3 }
		}
		""" + log("guard_revolt", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t\t").rstrip("\t") + """
	}
}

# scope = titulaire d'un titre temporaire.
oumma_guard_clean_title_effect = {
	save_scope_as = temporary_holder
	every_held_title = {
		limit = { has_variable = temporary_title }
		save_scope_as = destroyable_title
		scope:temporary_holder = { destroy_title = scope:destroyable_title }
	}
}

# Les trois fins. scope = calife.
oumma_guard_end_broken_effect = {
	if = {
		limit = { NOT = { exists = scope:story } }
		random_owned_story = {
			limit = { story_type = oumma_story_guard }
			save_scope_as = story
		}
	}
	trigger_event = { id = oumma_guard.0900 days = 2 }
	trigger_event = { id = oumma_guard.1502 days = { 700 1000 } }
	trigger_event = { id = oumma_guard.1500 days = { 1500 2200 } }
	scope:story ?= { end_story = yes }
	""" + log("guard_end", "|how=broken").replace("\n", "\n\t").rstrip("\t") + """}

oumma_guard_end_tamed_effect = {
	custom_tooltip = oumma_guard_tamed_tt
	trigger_event = { id = oumma_guard.0901 days = 2 }
	trigger_event = { id = oumma_guard.1501 days = { 2500 3600 } }
	trigger_event = { id = oumma_guard.1500 days = { 1500 2200 } }
	scope:story ?= { end_story = yes }
	""" + log("guard_end", "|how=tamed").replace("\n", "\n\t").rstrip("\t") + """}

oumma_guard_end_cage_effect = {
	custom_tooltip = oumma_guard_cage_tt
	add_character_modifier = { modifier = oumma_guard_cage_modifier }
	hidden_effect = {
		scope:story = {
			set_variable = { name = phase value = 5 }
			set_variable = { name = wrath value = 20 }
			set_variable = { name = palace value = 10 }
		}
		trigger_event = { id = oumma_guard.0902 days = 10 }
	}
	""" + log("guard_end", "|how=cage").replace("\n", "\n\t").rstrip("\t") + """}
""")
    for k, fr, en in (
        ("oumma_guard_depose_tt", "#N Vous êtes déposé.#! Votre héritier monte sur le trône, et la garde avec lui.", "#N You are deposed.#! Your heir takes the throne, and the guards with it."),
        ("oumma_guard_revolt_tt", "#N La garde se soulève#! autour de son chef. Sa force dépend de sa colère et de votre emprise. Si elle gagne la guerre, vous êtes déposé.", "#N The guards rise#! behind their commander. Their strength depends on their anger and on your grip. If they win the war, you are deposed."),
        ("oumma_guard_cage_tt", "Les gardes tiennent le palais. Vous régnez de nom, jusqu'à ce qu'une occasion se présente.", "The guards hold the palace. You reign in name, until a chance presents itself."),
        ("oumma_guard_tamed_tt", "Les gardes reçoivent des terres et jurent fidélité. Ce récit prend fin.", "The guards receive lands and swear loyalty. This story ends."),
        ("oumma_guard_revolt_title", "Garde turque", "Turkish Guard"),
        ("oumma_guard_revolt_title_adj", "de la garde turque", "Turkish Guard"),
        ("oumma_guard_revolt_army", "Gardes révoltés", "Rebel Guards"),
    ):
        S.text(k, fr, en)

    rows = (
        ("oumma_guard_cage_modifier", "prestige_negative", "monthly_prestige_gain_mult = -0.4\ndomain_tax_mult = -0.2\nvassal_opinion = -10\nmonthly_piety_gain_mult = 0.2\nmen_at_arms_maintenance = 0.15",
         "Calife en cage", "Caged Caliph", "Ses gardes ouvrent son courrier, choisissent ses visiteurs et parlent en son nom.", "The guards open the caliph's letters, choose the visitors and speak in the caliph's name."),
        ("oumma_guard_master_modifier", "martial_positive", "monthly_legitimacy_add = 0.5\nvassal_opinion = 10\nlevy_size = 0.1\ndread_baseline_add = 10\nenemy_hostile_scheme_success_chance_max_add = -10",
         "Maître de son palais", "Master of the Palace", "La garde qui faisait les califes a été brisée par l'un d'eux.", "The guards who made caliphs were broken by one of them."),
        ("oumma_guard_oath_modifier", "stewardship_positive", "men_at_arms_maintenance = -0.15\nknight_effectiveness_mult = 0.15\nmartial = 2\ndomain_tax_mult = -0.05",
         "Serment des gardes", "Oath of the Guards", "Les gardes vivent de terres accordées par le calife, et les perdraient avec lui.", "The guards live off lands granted by the caliph, and would lose them with their master."),
        ("oumma_guard_new_army_modifier", "martial_positive", "levy_size = 0.1\nmen_at_arms_recruitment_cost = -0.15\nmen_at_arms_maintenance = 0.05",
         "Une armée au calife", "An Army of the Caliph's Own", "Des hommes neufs, qui ne doivent rien aux vieux chefs de la garde.", "New men, who owe nothing to the old commanders of the guard."),
        ("oumma_guard_prince_modifier", "diplomacy_positive", "martial = 3\nlevy_reinforcement_rate = 0.2\nmonthly_prestige_gain_mult = -0.1",
         "Le prince et l'épée", "The Prince and the Sword", "Un prince de la famille commande en votre nom. On l'acclame un peu plus fort que vous.", "A prince of the family commands in your name. The cheers for him are a little louder than yours."),
        ("oumma_guard_streets_modifier", "county_modifier_opinion_negative", "popular_opinion_add = -20\nall_tax_mult = -0.15",
         "Rues aux mains des gardes", "Streets of the Guards", "Les cavaliers de la garde renversent les étals, et personne n'ose se plaindre.", "The riders of the guard overturn the stalls, and nobody dares complain."),
        ("oumma_guard_city_modifier", "county_modifier_opinion_positive", "popular_opinion_add = 15\nprosperity_growth_factor = 0.15",
         "Le calife est revenu", "The Caliph Has Returned", "La ville a retrouvé son calife, sa cour et ses commandes.", "The city has regained its caliph, its court and its trade."),
        ("oumma_guard_accounts_modifier", "stewardship_positive", "domain_tax_mult = 0.1",
         "Comptes repris en main", "Accounts in Order", "Les secrétaires savent désormais que quelqu'un relit leurs registres.", "The secretaries now know that someone reads their ledgers."),
    )
    S.put("common/modifiers/oumma_guard_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)


###############################################################################
# Guerre : la garde contre son calife. Aucun territoire ne change de main, le trône si.
###############################################################################

def war():
    S.put("common/casus_belli_types/oumma_guard_casus_belli.txt", """
# D'après fp3_zanj_rebellion_war : l'attaquant ne tient qu'un titre temporaire sans terre.
oumma_guard_revolt_war = {
	icon = independence_faction_war
	group = event
	ai = no
	allow_hostages = no
	target_titles = none
	ignore_effect = change_title_holder

	allowed_for_character = { always = yes }
	allowed_against_character = { always = yes }
	valid_to_start = { always = no }

	landless_attacker_needs_armies = yes
	attacker_capital_gives_war_score = no
	full_occupation_by_defender_gives_victory = no
	max_attacker_score_from_battles = 100
	max_defender_score_from_battles = 100
	max_attacker_score_from_occupation = 150
	defender_ticking_warscore_delay = { months = 12 }
	white_peace_possible = no

	should_invalidate = {
		scope:attacker = { NOT = { any_held_title = { has_variable = temporary_title } } }
	}
	on_invalidated_desc = oumma_guard_revolt_war_invalidated
	on_invalidated = {
		scope:attacker = { oumma_guard_clean_title_effect = yes }
	}

	on_declaration = { on_declared_war = yes }

	on_victory_desc = oumma_guard_revolt_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		scope:attacker = {
			add_prestige = 500
			save_scope_as = chief
		}
		scope:defender = {
			random_owned_story = {
				limit = { story_type = oumma_story_guard }
				save_scope_as = story
				remove_variable = revolt
				set_variable = { name = phase value = 5 }
			}
			oumma_guard_depose_effect = yes
		}
		hidden_effect = {
			scope:attacker = { oumma_guard_clean_title_effect = yes }
			""" + log("guard_war", "|won_by=guards").replace("\n", "\n\t\t\t").rstrip("\t") + """
		}
	}

	# Interdite par white_peace_possible, mais le jeu exige le texte au chargement.
	on_white_peace_desc = oumma_guard_revolt_war_white_peace_desc

	on_defeat_desc = oumma_guard_revolt_war_defeat_desc
	on_defeat = {
		on_defeat_effect = yes
		scope:defender = {
			add_prestige = 700
			random_owned_story = {
				limit = { story_type = oumma_story_guard }
				save_scope_as = story
			}
			scope:attacker = {
				save_scope_as = chief
				oumma_guard_clean_title_effect = yes
			}
			hard_imprison_character_effect = {
				TARGET = scope:attacker
				IMPRISONER = scope:defender
			}
			oumma_guard_end_broken_effect = yes
		}
	}

	transfer_behavior = transfer
	on_primary_attacker_death = inherit
	on_primary_defender_death = inherit
	attacker_allies_inherit = yes
	defender_allies_inherit = yes

	war_name = "OUMMA_GUARD_REVOLT_WAR_NAME"
	war_name_base = "OUMMA_GUARD_REVOLT_WAR_NAME"
	cb_name = "OUMMA_GUARD_REVOLT_WAR_NAME"
	interface_priority = 80
	attacker_wargoal_percentage = 0.8
}
""")
    for k, fr, en in (
        ("oumma_guard_revolt_war", "Révolte de la garde turque", "Revolt of the Turkish Guard"),
        ("OUMMA_GUARD_REVOLT_WAR_NAME", "$oumma_guard_revolt_war$", "$oumma_guard_revolt_war$"),
        ("oumma_guard_revolt_war_invalidated", "La révolte de la garde a pris fin.", "The revolt of the guard has ended."),
        ("oumma_guard_revolt_war_victory_desc", "Les gardes déposent le calife et tiennent le palais de son héritier.", "The guards depose the caliph and hold the palace of the heir."),
        ("oumma_guard_revolt_war_white_peace_desc", "Le calife et ses gardes déposent les armes.", "The caliph and the guards lay down their arms."),
        ("oumma_guard_revolt_war_defeat_desc", "La garde est brisée et son chef jeté en prison.", "The guard is broken and its commander thrown in prison."),
    ):
        S.text(k, fr, en)


###############################################################################
# Évènements
###############################################################################

def events():
    ev = S.ev
    # Ouverture ---------------------------------------------------------------
    ev(1, ("Ceux qui gardent la porte", "Those Who Guard the Door"),
       ("Mon palais est plein d'hommes en armes, et je n'en ai choisi aucun. On les a achetés enfants dans la steppe, on leur a donné un cheval, un sabre et mon nom à crier. Ce matin, [chief.GetFirstName] est entré dans la salle du trône sans attendre d'être annoncé. Il s'est incliné, un peu tard. Le chambellan a baissé les yeux, comme s'il avait vu quelque chose qu'il valait mieux oublier.",
        "My palace is full of armed men, and I chose none of them. They were bought as boys on the steppe, given a horse, a sabre and my name to shout. This morning, [chief.GetFirstName] walked into the throne room without waiting to be announced. He bowed, a little late. The chamberlain lowered his eyes, as if he had seen something better forgotten."),
       [
           opt("Combien sont-ils ? Je veux un registre.", "How many are they? I want a ledger.", P(10) + stress(diligent="-minor", lazy="minor"), 40),
           opt("[chief.GetFirstName|U], dînez avec moi ce soir.", "[chief.GetFirstName|U], dine with me tonight.", W(-10) + like("chief", "pleased", 20) + stress(gregarious="-minor", shy="minor"), 40),
           opt("La prochaine fois, il attendra dehors.", "Next time, he waits outside.", P(5) + W(10) + "add_prestige = minor_prestige_gain\n" + like("chief", "insult", -20), 20, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "worry"), right=("scope:chief", "personality_bold"), theme="crown", trigger=GT + CHIEF, immediate=SC,
       variants=((
           "scope:story = { has_variable = samarra }\nthis = character:34014",
           "En cinq ans, cette ville a vu tomber trois califes. Mon père, mon frère, mon cousin : tous ont dormi dans ce lit, et tous ont entendu des bottes dans ce couloir. Samarra a été bâtie pour éloigner les gardes turcs de Bagdad. On a seulement oublié d'éloigner le calife des gardes. Ce matin, [chief.GetFirstName] est entré sans se faire annoncer. Il s'est incliné, un peu tard.",
           "In five years, this city has seen three caliphs fall. My father, my brother, my cousin: they all slept in this bed, and they all heard boots in this corridor. Samarra was built to keep the Turkish guards away from Baghdad. Nobody thought to keep the caliph away from the guards. This morning, [chief.GetFirstName] walked in unannounced. He bowed, a little late."),))

    # Premier temps : la solde ------------------------------------------------
    ev(100, ("Quatre mois sans solde", "Four Months Without Pay"),
       ("Ils ne crient pas. C'est ce qui m'inquiète le plus. Trois mille hommes se tiennent dans la cour, à pied, les brides de leurs chevaux passées au bras, et ils attendent. [chief.GetFirstName] a posé un registre sur mes genoux. « Quatre mois, dit-il. Je peux les tenir jusqu'à la prière du soir. Après, je serai un homme de plus dans la cour. »",
        "They do not shout. That is what worries me most. Three thousand men stand in the courtyard, on foot, their bridles looped over their arms, and wait. [chief.GetFirstName] has laid a ledger on my knees. \"Four months,\" he says. \"I can hold them until the evening prayer. After that, I will be one more man in the courtyard.\""),
       [
           opt("Ouvrez le trésor. Je paierai moi-même, homme par homme.", "Open the treasury. I will pay them myself, man by man.", pay("major") + W(-25) + P(10), 60, poor("major"), can_pay("major")),
           opt("Deux mois ce soir, deux mois après la récolte.", "Two months tonight, two after the harvest.", pay("medium") + W(-10), 50, poor("medium"), can_pay("medium")),
           opt("Descendre leur parler, sans escorte.", "Go down and speak to them, without an escort.",
               S.duel(100, "c", "diplomacy", "decent_skill_rating",
                      ("Un vieux soldat s'agenouille, puis tous", "An old soldier kneels, then all of them", W(-20) + P(15) + "add_prestige = medium_prestige_gain\n"),
                      ("Quelqu'un rit, et le rire se propage", "Someone laughs, and the laughter spreads", W(15) + P(-5) + "add_prestige = medium_prestige_loss\n"))
               + stress(shy="medium", craven="medium", brave="-minor"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Qu'ils attendent. Un calife ne marchande pas.", "Let them wait. A caliph does not haggle.", W(20) + stress(arrogant="-minor", generous="minor"), 10),
       ], left=("root", "worry"), right=("scope:chief", "personality_cynical"), theme="war", bg="courtyard", trigger=GT + CHIEF, immediate=SC)

    ev(101, ("Où est passé l'argent ?", "Where Did the Money Go?"),
       ("L'impôt du Sawad est arrivé entier. Je l'ai vu entrer, coffre après coffre. Pourtant les caisses de l'armée sont vides et les secrétaires ont tous une explication différente. L'un porte une bague que je reconnais : elle vient du trésor de mon père. Il a suivi mon regard et cache sa main dans sa manche.",
        "The taxes of the Sawad came in whole. I watched them arrive, chest after chest. Yet the army's coffers are empty, and every secretary has a different explanation. One of them wears a ring I recognize: it comes from my father's treasury. He has followed my gaze, and hides his hand in his sleeve."),
       [
           opt("Je relirai chaque registre moi-même.", "I will read every ledger myself.",
               S.duel(101, "a", "stewardship", "decent_skill_rating",
                      ("Le trou est trouvé, et rebouché", "The hole is found, and filled", "add_gold = major_gold_value\n" + W(-10) + P(10) + "add_character_modifier = { modifier = oumma_guard_accounts_modifier years = 10 }\n"),
                      ("Un incendie, fort à propos, dévore les archives", "A most convenient fire devours the archives", W(10) + P(-10)))
               + stress(diligent="-minor", lazy="medium"), 60),
           opt("Livrez-le aux gardes. Ils sauront le faire parler.", "Hand him to the guards. They will make him talk.", "add_gold = medium_gold_value\n" + W(-20) + P(-15) + "add_dread = medium_dread_gain\n" + stress(compassionate="medium", just="medium", sadistic="-medium"), 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
           opt("Gardez la bague. Vous me devez un service.", "Keep the ring. You owe me a favor.", P(15) + W(5) + "add_piety = minor_piety_loss\n" + stress(honest="medium", deceitful="-minor"), 25, "ai_value_modifier = { ai_honor = -0.5 }"),
       ], left=("root", "personality_rational"), theme="stewardship", bg="study", trigger=GT, once=True)

    ev(102, ("Le mur creux", "The Hollow Wall"),
       ("Une servante de ma mère a parlé. Derrière une tenture de ses appartements, le mur sonne creux ; derrière le mur, il y aurait de quoi payer l'armée pendant un an. Hier encore, ma mère jurait sur le Livre qu'il ne lui restait que ses bijoux de noce. « Tu ne vas pas donner cela à ces gens », dit-elle avant même que j'ouvre la bouche.",
        "One of my mother's maids has talked. Behind a hanging in her chambers, the wall sounds hollow; behind the wall, they say, lies enough to pay the army for a year. Only yesterday my mother swore on the Book that nothing was left to her but her wedding jewels. \"You will not give that to those people,\" she says, before I have even opened my mouth."),
       [
           opt("Abattez le mur.", "Break down the wall.", "add_gold = major_gold_value\n" + W(-20) + P(5) + like("mother", "hate", -40) + "add_stress = medium_stress_gain\n", 50),
           opt("Mère, prêtez-moi la moitié. Je vous en prie.", "Mother, lend me half. I beg you.", "add_gold = medium_gold_value\n" + W(-10) + stress(arrogant="minor", humble="-minor"), 50),
           opt("Il n'y a pas de mur. Renvoyez la servante.", "There is no wall. Dismiss the maid.", W(10) + like("mother", "grateful", 30) + "random = {\n\tchance = 40\n" + ind(W(15), 1) + "}\n", 20),
       ], left=("root", "shock"), right=("scope:mother", "anger"), theme="family", bg="bedchamber",
       trigger=GT + "mother ?= { is_alive = yes }", immediate="mother = { save_scope_as = mother }\n", once=True)

    ev(103, ("Un cheval dans le marché", "A Horse in the Market"),
       ("Un cavalier de la garde a traversé le marché au galop. Il n'était pas pressé, dit-on, il s'amusait. L'enfant du marchand de lampes est mort sous les sabots. La foule a pris le cavalier, et ses camarades sont venus le reprendre. Il y a maintenant deux camps dans ma ville, et tous deux envoient quelqu'un me demander justice.",
        "A rider of the guard galloped through the market. He was in no hurry, they say; he was amusing himself. The lamp seller's child died under the hooves. The crowd seized the rider, and his comrades came to take him back. There are now two camps in my city, and both send someone to ask me for justice."),
       [
           opt("Le cavalier sera jugé par le cadi, comme n'importe qui.", "The rider will face the qadi, like anyone else.", W(20) + P(10) + legit("minor_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(just="-medium", arbitrary="minor"), 40, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("Payez le prix du sang, sur ma cassette.", "Pay the blood money, from my own purse.", pay("minor") + W(5) + P(5), 50, poor("minor"), can_pay("minor")),
           opt("Que les marchands regardent où ils marchent.", "Let merchants mind where they walk.", W(-15) + P(-10) + "capital_county = { add_county_modifier = { modifier = oumma_guard_streets_modifier years = 10 } }\n" + stress(compassionate="medium", just="medium", callous="-minor"), 25),
       ], left=("root", "disapproval"), theme="crown", bg="market", trigger=GT, once=True)

    ev(104, ("Diviser l'escadron", "Dividing the Squadron"),
       ("Mon vizir a étalé des jetons sur la carte. Les blancs sont les gardes, tous au même endroit : ici. « Envoyez-en un tiers à la frontière, un tiers aux greniers, dit-il. Trois petites peurs valent mieux qu'une grande. » Le plan est bon. Il a un défaut : il faudra l'annoncer à [chief.GetFirstName].",
        "My vizier has spread counters over the map. The white ones are the guards, all in the same place: here. \"Send a third to the frontier, a third to the granaries,\" he says. \"Three small fears are better than one great one.\" It is a good plan. It has one flaw: someone must announce it to [chief.GetFirstName]."),
       [
           opt("Une promotion pour chaque officier qui part.", "A promotion for every officer who leaves.", pay("medium") + W(-5) + P(20), 50, poor("medium"), can_pay("medium")),
           opt("L'ordre est signé. Ils partent à l'aube.", "The order is signed. They leave at dawn.",
               S.duel(104, "b", "martial", "scope:chief",
                      ("Les colonnes s'ébranlent sans un mot", "The columns move off without a word", P(25) + W(5)),
                      ("À l'aube, personne n'a sellé", "At dawn, nobody has saddled up", W(20) + P(-10))), 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Rangez ces jetons avant qu'on les voie.", "Put those counters away before someone sees them.", W(-5) + "add_stress = minor_stress_gain\n", 25),
       ], left=("root", "thinking"), right=("scope:chief", "personality_callous"), theme="martial", bg="council_chamber", trigger=GT + CHIEF, immediate=SC, once=True)

    ev(105, ("Ils ne partiront pas", "They Will Not March"),
       ("Mes ennemis avancent, et la meilleure armée du monde refuse de quitter sa caserne. « Il fait chaud là-bas, explique [chief.GetFirstName], et l'on y meurt mal. » Il laisse passer un silence. « Double solde, et la moitié avant le départ. » Derrière lui, deux officiers examinent mes tapis avec intérêt.",
        "My enemies advance, and the finest army in the world refuses to leave its barracks. \"It is hot down there,\" [chief.GetFirstName] explains, \"and men die badly.\" He lets a silence pass. \"Double pay, and half of it before we leave.\" Behind him, two officers study my carpets with interest."),
       [
           opt("Double solde. Mais je veux des victoires.", "Double pay. But I want victories.", pay("major") + W(-20) + "add_character_modifier = { modifier = oumma_guard_new_army_modifier years = 2 }\n", 50, poor("major"), can_pay("major")),
           opt("Alors je partirai devant. Voyons qui reste.", "Then I will ride ahead. Let us see who stays.",
               S.duel(105, "b", "martial", "decent_skill_rating",
                      ("La honte les met en selle", "Shame puts them in the saddle", W(-10) + P(20) + "add_prestige = major_prestige_gain\n"),
                      ("Vous chevauchez seul jusqu'au pont, puis vous revenez", "You ride alone as far as the bridge, then you turn back", P(-15) + "add_prestige = major_prestige_loss\n"))
               + stress(craven="major", brave="-medium"), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Je m'en souviendrai.", "I will remember this.", W(5) + "add_stress = medium_stress_gain\n" + stress(vengeful="-medium"), 25),
       ], left=("root", "anger"), right=("scope:chief", "boredom"), theme="war", bg="council_chamber", trigger=GT + CHIEF + "is_at_war = yes", immediate=SC, once=True)

    ev(106, ("Deux cents enfants", "Two Hundred Boys"),
       ("Le marchand vient de Transoxiane. Il a deux cents garçons à vendre, maigres et silencieux, qui montent mieux qu'ils ne marchent. « Dans dix ans, ils mourront pour vous », promet-il. L'un d'eux me regarde droit dans les yeux. [chief.GetFirstName] avait sans doute ce regard-là, le jour où l'on a payé pour lui.",
        "The merchant comes from Transoxiana. He has two hundred boys to sell, thin and silent, who ride better than they walk. \"In ten years, they will die for you,\" he promises. One of them looks me straight in the eye. [chief.GetFirstName] must have had that look, on the day someone paid for him."),
       [
           opt("Je les prends. Ils seront élevés près de moi, pas de lui.", "I will take them. They will be raised near me, not near him.", pay("medium") + P(15) + W(5) + "oumma_v07_buy_mamluk_boy_effect = yes\n", 50, poor("medium"), can_pay("medium")),
           opt("Offrez-les au chef de la garde.", "Make them a gift to the commander.", pay("medium") + W(-20) + P(-10) + like("chief", "grateful", 30), 30, poor("medium"), can_pay("medium")),
           opt("Donnez-leur à manger, et rendez-leur la route.", "Feed them, and give them back the road.", pay("minor") + "add_piety = major_piety_gain\n" + W(5) + stress(compassionate="-major", callous="minor", greedy="medium"), 25, "ai_value_modifier = { ai_compassion = 0.5 }", can_pay("minor")),
           opt("Je n'achèterai plus de maîtres.", "I will buy no more masters.", P(5), 25),
       ], left=("root", "personality_compassionate"), right=("scope:chief", "personality_content"), theme="learning", bg="market", trigger=GT + CHIEF, immediate=SC, once=True)

    # Deuxième temps : les deux chefs ------------------------------------------
    ev(200, ("Les cris du bureau des comptes", "Cries from the Accounts Office"),
       ("[chief.GetFirstName|U] a arrêté mes secrétaires pendant que j'étais à la prière. Tous. Il ne m'a pas demandé mon avis, il m'a envoyé un messager pour m'éviter la surprise. On entend les coups depuis la galerie. Il cherche de l'argent. Il en trouvera, car un homme que l'on bat trouve toujours quelque chose à dire. Mais qui, demain, osera travailler pour moi ?",
        "[chief.GetFirstName|U] arrested my secretaries while I was at prayer. All of them. He did not ask me; he sent a messenger, to spare me the surprise. The blows can be heard from the gallery. He is looking for money. He will find some, for a beaten man always finds something to say. But who, tomorrow, will dare to work for me?"),
       [
           opt("J'y vais. Qu'il lève la main devant moi.", "I am going down. Let him raise his hand in front of me.",
               S.duel(200, "a", "diplomacy", "scope:chief",
                      ("Il repose le bâton", "He puts down the rod", P(20) + legit("minor_legitimacy_gain")),
                      ("Il frappe encore, en vous regardant", "He strikes again, looking at you", P(-20) + "add_stress = medium_stress_gain\n" + "add_prestige = medium_prestige_loss\n"))
               + stress(craven="medium", brave="-minor", just="-minor"), 45, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Écrire à [rival.GetFirstName]. Il n'aime pas [chief.GetFirstName].", "Write to [rival.GetFirstName]. He has no love for [chief.GetFirstName].", W(10) + P(5) + flag("called_rival") + like("rival", "pleased", 20), 45, "", "exists = scope:rival"),
           opt("Prenez la moitié de ce que vous trouverez, et laissez-les vivre.", "Take half of what you find, and let them live.", "add_gold = medium_gold_value\n" + W(-15) + P(-10) + stress(compassionate="minor", just="medium", greedy="-minor"), 35),
       ], left=("root", "fear"), right=("scope:chief", "rage"), low=("scope:rival", None), theme="intrigue", bg="corridor_day",
       trigger=GT + CHIEF, immediate=SC + SR)

    ev(201, ("L'armée de l'Est", "The Army of the East"),
       ("[rival.GetFirstName|U] marche sur la capitale. Il ne vient pas contre moi, écrit-il, il vient « demander des comptes à ceux qui m'ont volé mon calife ». Ses hommes sont turcs aussi, ils ont les mêmes chevaux et les mêmes griefs. [chief.GetFirstName] a fait doubler les gardes devant ma porte, sans préciser s'ils empêchent d'entrer ou de sortir.",
        "[rival.GetFirstName|U] is marching on the capital. He does not come against me, he writes; he comes \"to call to account those who stole my caliph from me\". His men are Turks too, with the same horses and the same grievances. [chief.GetFirstName] has doubled the guards at my door, without saying whether they keep people out or in."),
       [
           opt("Ouvrez les portes à [rival.GetFirstName].", "Open the gates to [rival.GetFirstName].", W(10) + flag("sided_rival") + next_(202, "{ 20 40 }"), 50),
           opt("Fermez-les. [chief.GetFirstName|U] est un loup que je connais.", "Close them. [chief.GetFirstName|U] is a wolf I know.", W(-10) + P(-5) + like("chief", "grateful", 30) + like("rival", "betrayed_me", -40) + flag("sided_chief"), 25),
           opt("Qu'ils s'expliquent entre eux. Je prierai pour le vainqueur.", "Let them settle it. I will pray for the winner.",
               S.chances(201, "c",
                         (45, "", "Ils s'entre-tuent aux portes de la ville", "They cut each other down at the city gates", W(-20) + P(15) + "capital_county = { change_prosperity_level = -1 }\n"),
                         (55, "", "Ils se réconcilient, et viennent vous le dire ensemble", "They make peace, and come together to tell you so", W(20) + P(-10)))
               + stress(deceitful="-minor", honest="minor"), 35),
       ], left=("root", "paranoia"), right=("scope:rival", "marshal"), low=("scope:chief", None), theme="war", bg="terrain",
       trigger=GT + CHIEF + RIVAL, immediate=SC + SR, once=True)

    ev(202, ("Un homme qui se cache", "A Man in Hiding"),
       ("[rival.GetFirstName|U] tient la ville, et [chief.GetFirstName] a disparu. On fouille les caves, les minarets, les jardins de sa sœur. Ce soir, un porteur d'eau m'a glissé un billet : une rue, une porte bleue, trois coups. J'ai donc, dans ma main, la vie de l'homme qui a fait trembler ce palais. [rival.GetFirstName] m'a demandé trois fois si je savais quelque chose.",
        "[rival.GetFirstName|U] holds the city, and [chief.GetFirstName] has vanished. They search the cellars, the minarets, his sister's gardens. Tonight, a water carrier slipped me a note: a street, a blue door, three knocks. So I hold in my hand the life of the man who made this palace tremble. Three times [rival.GetFirstName] has asked me whether I know anything."),
       [
           opt("Donner la porte bleue.", "Give up the blue door.", S.tip("chief_killed", "[chief.GetFirstName|U] est mis à mort. [rival.GetFirstName|U] prend le commandement de la garde.", "[chief.GetFirstName|U] is put to death. [rival.GetFirstName|U] takes command of the guard.", "oumma_guard_swap_chief_effect = yes\n") + W(-25) + P(10) + stress(compassionate="medium", honest="-minor"), 55),
           opt("Le faire sortir de la ville. Il me devra la vie.", "Smuggle him out of the city. He will owe me his life.",
               S.duel(202, "b", "intrigue", "scope:rival",
                      ("Il part, caché sous des sacs d'orge", "He leaves, hidden under sacks of barley", P(20) + like("chief", "grateful", 60) + "add_hook = { type = favor_hook target = scope:chief }\n"),
                      ("On vous a vu. [rival.GetFirstName|U] ne dit rien, et c'est pire", "You were seen. [rival.GetFirstName|U] says nothing, which is worse", W(25) + like("rival", "betrayed_me", -40))), 25, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("Jurer devant tous que je ne sais rien.", "Swear before them all that I know nothing.",
               S.duel(202, "c", "learning", "decent_skill_rating",
                      ("L'épée au côté, vous leur faites honte de vous soupçonner", "With a sword at your side, you shame them for suspecting you", W(-10) + P(20) + "add_piety = medium_piety_gain\n"),
                      ("Le porteur d'eau, lui, a parlé", "The water carrier, however, has talked", W(20) + P(-10) + "add_piety = medium_piety_loss\n")) + stress(honest="major", deceitful="-minor", zealous="medium"), 25),
       ], left=("root", "scheme"), right=("scope:rival", "personality_callous"), low=("scope:chief", None), theme="intrigue", bg="alley_night",
       trigger=GT + CHIEF + RIVAL + "scope:story.var:chief ?= { is_ruler = no }\n", immediate=SC + SR, once=True)

    ev(203, ("La lettre qui n'existe pas", "The Letter That Does Not Exist"),
       ("Un officier subalterne, mal payé, offre d'ouvrir une porte. Une nuit suffirait, dit-il, et [chief.GetFirstName] ne verrait pas le matin. Mon grand-père aurait dit oui sans lever les yeux de son plat. Mais mon grand-père avait encore des amis à qui confier la clé ensuite.",
        "A junior officer, poorly paid, offers to open a door. One night would be enough, he says, and [chief.GetFirstName] would not see the morning. My grandfather would have said yes without looking up from his plate. But my grandfather still had friends to whom he could hand the key afterward."),
       [
           opt("Cette nuit, alors.", "Tonight, then.",
               pay("minor") + S.duel(203, "a", "intrigue", "scope:chief",
                      ("Au matin, la garde cherche un nouveau chef", "By morning, the guard is looking for a new commander", P(25) + W(10) + "scope:chief = { death = { death_reason = death_murder } }\n" + "add_dread = medium_dread_gain\n"),
                      ("L'officier était à lui depuis le début", "The officer was his man from the start", W(35) + P(-15) + like("chief", "hate", -80)), base=40)
               + stress(honest="medium", compassionate="medium", just="medium", callous="-minor"), 30, "ai_value_modifier = { ai_honor = -0.5 }", can_pay("minor")),
           opt("Prévenir [chief.GetFirstName]. Il me croira peut-être.", "Warn [chief.GetFirstName]. He may even believe me.", W(-20) + like("chief", "trust", 30) + P(-5), 40, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("Je ne vous ai jamais vu.", "I have never seen you.", "add_stress = minor_stress_gain\n", 30),
       ], left=("root", "scheme"), right=("scope:chief", "idle"), theme="murder_scheme", bg="corridor_night", trigger=GT + CHIEF + "scope:story.var:chief ?= { is_ruler = no }\n", immediate=SC, once=True)

    ev(204, ("Le prix d'un calife", "The Price of a Caliph"),
       ("On me rapporte une plaisanterie qui fait le tour des casernes. Un astrologue demande combien de temps le nouveau calife régnera. Un garde répond : « Aussi longtemps que nous voudrons. » Tout le monde rit, paraît-il. [chief.GetFirstName] a ri aussi, puis il a demandé qui l'avait racontée le premier, et a donné à l'homme une pièce d'or.",
        "I am told of a joke making the rounds of the barracks. An astrologer is asked how long the new caliph will reign. A guard answers: \"As long as we please.\" Everyone laughs, it seems. [chief.GetFirstName] laughed too, then asked who had told it first, and gave the man a gold coin."),
       [
           opt("Faire venir un poète. La mienne sera meilleure.", "Send for a poet. Mine will be better.",
               S.duel(204, "a", "diplomacy", "average_skill_rating",
                      ("La ville ne chante plus que la vôtre", "The city now sings only yours", P(15) + "add_prestige = medium_prestige_gain\n"),
                      ("On rit encore, mais de vous", "They still laugh, but at you", P(-10) + "add_prestige = minor_prestige_loss\n")), 40),
           opt("La langue du plaisantin, sur un plat.", "The joker's tongue, on a plate.", W(15) + P(10) + "add_dread = major_dread_gain\n" + stress(compassionate="major", forgiving="medium", sadistic="-medium", vengeful="-minor"), 20, "ai_value_modifier = { ai_vengefulness = 0.5 }"),
           opt("Rire, et retenir les noms.", "Laugh, and remember the names.", W(-5) + P(5) + "add_stress = minor_stress_gain\n", 40),
       ], left=("root", "shame"), right=("scope:chief", "laugh"), theme="crown", bg="feast", trigger=GT + CHIEF, immediate=SC, once=True)

    # Troisième temps : l'armée du calife --------------------------------------
    ev(300, ("Un prince que les soldats aiment", "A Prince the Soldiers Love"),
       ("[prince.GetFirstName|U] revient du champ de manœuvre, couvert de poussière et suivi d'une vingtaine de gardes qui rient à ses histoires. Il parle leur langue. Il connaît le nom de leurs chevaux. « Donne-moi une armée, me dit-il, une vraie, à toi. En trois ans, tu n'auras plus peur de ta propre porte. » C'est sans doute vrai. Je me demande seulement de quoi j'aurai peur ensuite.",
        "[prince.GetFirstName|U] comes back from the drill field covered in dust, followed by some twenty guards laughing at his stories. He speaks their language. He knows the names of their horses. \"Give me an army,\" he tells me, \"a real one, yours. In three years, you will no longer fear your own door.\" It is probably true. I only wonder what I will fear next."),
       [
           opt("Prends l'épée, [prince.GetFirstName].", "Take the sword, [prince.GetFirstName].", P(25) + W(-10) + "add_character_modifier = { modifier = oumma_guard_prince_modifier years = 10 }\n" + like("prince", "grateful", 40) + flag("prince_army"), 60),
           opt("L'épée, oui. Mais le trésor reste ici.", "The sword, yes. But the treasury stays here.", P(15) + "add_character_modifier = { modifier = oumma_guard_prince_modifier years = 5 }\n" + like("prince", "annoyed", -15) + flag("prince_army"), 40, "ai_value_modifier = { ai_greed = 0.5 }"),
           opt("Je commanderai moi-même.", "I will command myself.", P(5) + "add_martial_lifestyle_xp = 1000\n" + like("prince", "insult", -25) + flag("prince_scorned") + stress(lazy="medium", ambitious="-minor"), 25, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "interested"), right=("scope:prince", "personality_bold"), theme="martial", bg="courtyard", trigger=GT + PRINCE, immediate=SP)

    ev(301, ("Des hommes neufs", "New Men"),
       ("On ne combat pas la garde avec la garde. Il me faut d'autres soldats. Les Daylamites des montagnes se battent à pied et détestent les Turcs. Les Arabes des tribus frontières ont perdu leur solde quand les Turcs ont pris leur place. Et la ville, si je lui donnais des piques, défendrait ses rues avec une ardeur dont je ne saurais plus que faire après.",
        "One does not fight the guard with the guard. I need other soldiers. The Daylamites of the mountains fight on foot and hate the Turks. The Arabs of the border tribes lost their pay when the Turks took their place. And the city, if I gave it pikes, would defend its streets with a zeal I would not know what to do with afterward."),
       [
           opt("Les Daylamites. La montagne n'a pas d'amis à la cour.", "The Daylamites. The mountain has no friends at court.", pay("major") + P(25) + W(15) + "add_character_modifier = { modifier = oumma_guard_new_army_modifier years = 15 }\n", 45, poor("major"), can_pay("major")),
           opt("Les tribus arabes. Je leur rends leur rang.", "The Arab tribes. I restore their rank.", pay("medium") + P(15) + W(10) + "add_character_modifier = { modifier = oumma_guard_new_army_modifier years = 8 }\n" + legit("minor_legitimacy_gain"), 45, poor("medium"), can_pay("medium")),
           opt("Le peuple. Distribuez les piques.", "The people. Hand out the pikes.",
               S.chances(301, "c",
                         (55, "", "Les quartiers montent la garde en chantant", "The districts stand guard, singing", P(20) + "capital_county = { change_county_control = 10 }\n"),
                         (45, "", "La première nuit, on pille le marché", "On the first night, the market is looted", P(5) + W(15) + "capital_county = { change_prosperity_level = -1 change_county_control = -20 }\n")), 25),
           opt("Rien de tout cela. Je n'ai pas de quoi nourrir deux armées.", "None of these. I cannot feed two armies.", W(-5), 15),
       ], left=("root", "thinking"), theme="martial", bg="army_camp", trigger=GT, once=True)

    ev(302, ("La part du prince", "The Prince's Share"),
       ("[prince.GetFirstName|U] a gagné ses premières batailles, et les courriers s'adressent maintenant à lui directement. Il m'en transmet le résumé. Aujourd'hui, il demande que son nom soit dit au prêche du vendredi, juste après le mien. « Pour les soldats », précise-t-il. Je cherche dans son visage le garçon qui me volait mes dattes. Il est encore là, je crois.",
        "[prince.GetFirstName|U] has won his first battles, and the couriers now write to him directly. He sends me the summary. Today he asks for his name to be spoken in the Friday sermon, just after mine. \"For the soldiers,\" he adds. I search his face for the boy who used to steal my dates. He is still there, I think."),
       [
           opt("Accordé. Ta gloire est la mienne.", "Granted. Your glory is mine.", P(20) + W(-10) + legit("minor_legitimacy_loss") + like("prince", "grateful", 40) + flag("prince_named"), 50),
           opt("Après ma mort, si Dieu veut. Pas avant.", "After my death, God willing. Not before.", like("prince", "disappointed", -20) + legit("minor_legitimacy_gain") + stress(trusting="minor", paranoid="-minor"), 35),
           opt("Le rappeler, et disperser ses officiers.", "Recall him, and scatter his officers.", P(-15) + W(15) + like("prince", "betrayed_me", -40) + "remove_character_modifier = oumma_guard_prince_modifier\n" + flag("prince_scorned"), 15, "modifier = { add = 25 has_trait = paranoid }"),
       ], left=("root", "personality_rational"), right=("scope:prince", "personality_honorable"), theme="family", bg="temple",
       trigger=GT + PRINCE + "scope:story = { has_variable = prince_army }\n", immediate=SP, once=True)

    ev(303, ("La porte fermée à clé", "The Locked Door"),
       ("La porte de mes appartements ne s'ouvre plus de l'intérieur. « C'est pour ta sûreté, explique [prince.GetFirstName] à travers le bois. On complote. Le temps que je mette de l'ordre. » Il a l'air sincère, et c'est cela le plus effrayant : il l'est peut-être. Sur la table, il a laissé une grenade, des livres et du papier. Pas d'encre.",
        "The door of my chambers no longer opens from the inside. \"It is for your safety,\" [prince.GetFirstName] explains through the wood. \"There are plots. Just until I have put things in order.\" He sounds sincere, and that is the most frightening part: perhaps he is. On the table he has left a pomegranate, books and paper. No ink."),
       [
           opt("Patienter. Il se bat pour moi, à sa façon.", "Wait. He fights for me, in his way.", P(20) + W(-15) + "add_prestige = major_prestige_loss\nadd_stress = medium_stress_gain\n" + stress(patient="-medium", impatient="medium"), 40),
           opt("Passer par le toit, et montrer mon visage à la foule.", "Go over the roof, and show my face to the crowd.",
               S.duel(303, "b", "intrigue", "scope:prince",
                      ("Avant midi, la ville entière sait que vous êtes libre", "Before noon, the whole city knows you are free", P(15) + legit("medium_legitimacy_gain") + like("prince", "scared", 10) + "remove_character_modifier = oumma_guard_prince_modifier\n"),
                      ("On vous redescend, avec beaucoup d'égards", "They bring you back down, with great courtesy", P(-10) + "add_stress = major_stress_gain\n")), 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Graver un message pour [chief.GetFirstName] sur l'écorce de la grenade.", "Carve a message to [chief.GetFirstName] in the pomegranate's rind.", W(-20) + P(-20) + like("prince", "betrayed_me", -60) + like("chief", "pleased", 30) + flag("prince_scorned") + "remove_character_modifier = oumma_guard_prince_modifier\n", 20, "ai_value_modifier = { ai_vengefulness = 0.5 }", "exists = scope:chief"),
       ], left=("root", "paranoia"), right=("scope:prince", "personality_compassionate"), theme="prison", bg="bedchamber",
       trigger=GT + PRINCE + "scope:story = { has_variable = prince_named }\n", immediate=SP + SC, once=True)

    ev(304, ("Bagdad attend", "Baghdad Is Waiting"),
       ("Samarra est la ville des gardes. Chaque rue a été tracée pour leurs chevaux, chaque mur leur appartient. À Bagdad, il y a un million d'habitants qui ont gardé de mon arrière-grand-père un souvenir doré et des portes solides. Il suffirait d'une barque, d'une nuit sans lune, et d'emporter le manteau du Prophète. Le reste, on peut le racheter.",
        "Samarra is the city of the guards. Every street was laid out for their horses, every wall belongs to them. In Baghdad there are a million people who keep a golden memory of my forefathers, and solid gates. All it would take is a boat, a moonless night, and the Prophet's mantle under my arm. The rest can be bought again."),
       [
           opt("À la barque. Maintenant.", "To the boat. Now.",
               S.duel(304, "a", "intrigue", "scope:chief",
                      ("L'aube se lève sur Bagdad, et la foule est sur les quais", "Dawn breaks over Baghdad, and the crowd is on the quays", "oumma_guard_move_capital_effect = yes\n" + P(30) + W(15) + "add_prestige = major_prestige_gain\n"),
                      ("Des torches sur la rive : on vous attendait", "Torches on the bank: they were expecting you", W(25) + P(-10) + "add_stress = medium_stress_gain\n"), base=60), 45),
           opt("Annoncer le retour de la cour, en plein jour et en grand cortège.", "Announce the return of the court, in broad daylight and with a great procession.", pay("major") + "oumma_guard_move_capital_effect = yes\n" + P(20) + W(5) + "add_prestige = medium_prestige_gain\n", 60, poor("major"), can_pay("major")),
           opt("Fuir ma propre garde ? Jamais.", "Flee my own guards? Never.", P(-5) + "add_prestige = medium_prestige_gain\n" + stress(arrogant="-minor", stubborn="-minor"), 20),
       ], left=("root", "scheme"), right=("scope:chief", "spymaster"), theme="travel", bg="docks",
       trigger=GT + CHIEF + "capital_county ?= title:c_samarra\nhas_title = title:c_baghdad", immediate=SC, once=True)

    ev(305, ("Le serment d'un simple soldat", "The Oath of a Common Soldier"),
       ("Il s'appelle Yarjukh, il a des cheveux gris et trois doigts à la main gauche. Il a attendu deux heures sous la pluie pour me dire ceci : « Les hommes n'ont rien contre vous. Ce sont les officiers. Ils prennent les terres, les primes et les plus belles armures. Nous, on nous dit que c'est votre faute. » Il tremble, de froid ou de peur. S'il est entendu, il est mort.",
        "His name is Yarjukh; he has gray hair and three fingers on his left hand. He waited two hours in the rain to tell me this: \"The men have nothing against you. It is the officers. They take the land, the bonuses and the best armor. And they tell us it is your doing.\" He is shaking, from cold or from fear. If he is overheard, he is dead."),
       [
           opt("Dites aux hommes que je les paierai sans passer par leurs officiers.", "Tell the men I will pay them without going through their officers.", pay("medium") + P(25) + W(-10) + like("chief", "angry", -30), 55, poor("medium"), can_pay("medium")),
           opt("Rapportez-moi tout ce qu'ils disent.", "Bring me everything they say.", P(15) + "add_intrigue_lifestyle_xp = 500\n", 45),
           opt("Donnez son nom à [chief.GetFirstName]. J'y gagnerai sa confiance.", "Give his name to [chief.GetFirstName]. It will win me his trust.", W(-20) + P(-25) + like("chief", "trust", 30) + stress(compassionate="major", honest="medium", callous="-minor"), 10),
       ], left=("root", "personality_compassionate"), right=("scope:chief", "idle"), theme="court", bg="corridor_night", trigger=GT + CHIEF, immediate=SC, once=True)

    # Le jour de la revue ------------------------------------------------------
    S.text("oumma_guard_wrath_low_tt", "La colère des gardes est à 50 ou moins", "The anger of the guards is at 50 or less")
    ev(400, ("Le jour de la revue", "The Day of the Review"),
       ("Toute la garde est rangée dans la plaine, bannières déployées, pour la grande revue du calife. Il n'y en aura pas d'autre comme celle-ci. Je sais à présent lesquels sont à moi. [chief.GetFirstName] attend, à cheval, au bout de la ligne. Si je lève la main droite, mes hommes ferment les portes derrière eux. Si je lève la gauche, on apporte les actes de propriété. Et si je ne lève aucune main, plus personne ne se demandera qui commande.",
        "The whole guard is drawn up on the plain, banners unfurled, for the great review of the caliph. There will never be another like it. I know by now which of them are mine. [chief.GetFirstName] waits on horseback at the end of the line. If I raise my right hand, my men close the gates behind them. If I raise my left, the land deeds are brought out. And if I raise neither, nobody will ever again wonder who commands."),
       [
           opt("La main droite. Fermez les portes.", "The right hand. Close the gates.", REVOLT + stress(brave="-medium", craven="major", vengeful="-medium"), 30,
               "modifier = { add = 60 scope:story.var:palace >= 50 }\nmodifier = { factor = 0.2 scope:story.var:palace < 25 }\nai_value_modifier = { ai_boldness = 0.5 }"),
           opt("La main gauche. Des terres contre un serment.", "The left hand. Land in exchange for an oath.", pay("major") + END["tamed"], 60, "", "short_term_gold >= major_gold_value\ncustom_tooltip = {\n\ttext = oumma_guard_wrath_low_tt\n\tscope:story.var:wrath <= 50\n}"),
           opt("Aucune. Qu'ils gardent le palais, et moi la vie.", "Neither. Let them keep the palace, and I my life.", END["cage"] + stress(arrogant="major", ambitious="major", craven="-medium", content="-minor"), 15, "ai_value_modifier = { ai_boldness = -0.5 }"),
       ], left=("root", "personality_honorable"), right=("scope:chief", "war_defender"), theme="battle", bg="army_camp", trigger=GT + CHIEF + "scope:story.var:chief ?= { is_ruler = no }\n", immediate=SC)

    # La nuit du palais ---------------------------------------------------------
    ev(500, ("Des bottes dans le couloir", "Boots in the Corridor"),
       ("Ce n'est pas le pas de la relève. Il est trop lourd, et il y en a trop. Quelqu'un pleure derrière une cloison, puis se tait. J'ai le temps d'enfiler une robe, de poser le Livre sur mes genoux, d'écarter la lampe pour qu'on ne voie pas mes mains. La porte s'ouvre. [chief.GetFirstName] a une feuille de papier à la main, et derrière lui il n'y a pas un visage que je connaisse. « C'est l'abdication, dit-il. Il ne manque que votre nom. »",
        "It is not the step of the changing watch. It is too heavy, and there are too many. Someone weeps behind a partition, then falls silent. I have time to pull on a robe, to lay the Book on my knees, to move the lamp so that nobody sees my hands. The door opens. [chief.GetFirstName] holds a sheet of paper, and behind him there is not one face I know. \"The abdication,\" he says. \"It lacks only your name.\""),
       [
           opt("Le trésor est au bout du couloir. Voici la clé.", "The treasury is down the corridor. Here is the key.", pay("major") + W(-45) + P(-10), 90, "", can_pay("major")),
           opt("Se lever, le manteau du Prophète sur les épaules.", "Rise, with the Prophet's mantle on my shoulders.",
               S.duel(500, "b", "learning", "decent_skill_rating",
                      ("Le premier rang s'agenouille. [chief.GetFirstName|U] froisse la feuille", "The front rank kneels. [chief.GetFirstName|U] crumples the sheet", W(-40) + P(20) + "add_piety = major_piety_gain\n" + legit("minor_legitimacy_gain")),
                      ("On vous ôte le manteau des épaules, avec soin", "They lift the mantle from your shoulders, with care", DEPOSE)), 40),
           opt("« À moi ! » On verra bien qui vient.", "\"To me!\" We shall see who comes.",
               S.tip("night_fight", "#V Vous vous battez dans le palais.#! Votre emprise et votre courage décident de vos premiers défenseurs.", "#V You fight inside the palace.#! Your grip and your courage decide who first comes to your defense.", "scope:story = { set_variable = { name = fight value = oumma_guard_fight_defend } }\ntrigger_event = oumma_guard.1201\n")
               + stress(brave="-medium", craven="medium"), 25, "modifier = { add = 50 scope:story.var:palace >= 50 }"),
           opt("« Takin ! » Il dort en travers de ma porte.", "\"Takin!\" He sleeps across my doorway.",
               S.tip("night_boy", "#V Vous vous battez dans le palais#!, et vous n'êtes pas seul.", "#V You fight inside the palace#!, and you are not alone.", "scope:story = {\n\tset_variable = { name = fight value = oumma_guard_fight_defend }\n\tchange_variable = { name = fight add = 25 }\n}\ntrigger_event = oumma_guard.1201\n"),
               80, "", "scope:story = {\n\thas_variable = boy_captain\n\tvar:boy ?= { is_alive = yes is_adult = yes }\n}\n"),
           opt("Donnez-moi la plume.", "Give me the pen.", DEPOSE + "add_piety = medium_piety_gain\n" + stress(arrogant="major", ambitious="major", content="-medium"), 5, "modifier = { add = 25 has_trait = craven }"),
       ], left=("root", "fear"), right=("scope:chief", "threatening"), theme="crown", bg="bedchamber", trigger=GT + CHIEF, immediate=SC)

    ev(510, ("Vous plairait-il de régner ?", "Would It Please You to Reign?"),
       ("Ils m'ont trouvé dans la bibliothèque et ils m'ont salué du titre de calife avant de me dire ce qu'ils avaient fait du précédent. [chief.GetFirstName] tient le sceau dans sa paume ouverte. Il est très poli. L'encre du serment est déjà sèche ; on n'attendait que moi. Dans la cour, j'entends la garde crier mon nom, avec une légère hésitation sur la première syllabe.",
        "They found me in the library, and greeted me as caliph before telling me what they had done with the last one. [chief.GetFirstName] holds the seal in his open palm. He is very polite. The ink of the oath is already dry; they were only waiting for me. In the courtyard I hear the guard shouting my name, with a slight hesitation on the first syllable."),
       [
           opt("Qu'on distribue le don d'avènement.", "Distribute the accession gift.", pay("medium") + W(-25), 60, "", can_pay("medium")),
           opt("Où est mon prédécesseur ? Je veux le voir vivant.", "Where is my predecessor? I want to see the old caliph alive.", W(10) + P(20) + legit("minor_legitimacy_gain") + like("fallen", "grateful", 40) + stress(compassionate="-medium", brave="-minor"), 40, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Prendre le sceau. Sourire. Compter les épées.", "Take the seal. Smile. Count the swords.", P(10) + "add_stress = medium_stress_gain\n", 40),
       ], left=("root", "shock"), right=("scope:chief", "throne_room_bow_1"), theme="crown", bg="study", trigger=GT + CHIEF, immediate=SC)

    ev(520, ("Un nouveau calife, les mêmes gardes", "A New Caliph, the Same Guards"),
       ("Les pleureuses n'ont pas fini que [chief.GetFirstName] me présente déjà ses condoléances, ses officiers et un registre. C'est l'usage : chaque avènement se paie. Mon prédécesseur s'était promis d'abolir l'usage. Le registre porte sa signature, à la première page.",
        "The mourners have not finished, and already [chief.GetFirstName] offers me his condolences, his officers and a ledger. It is the custom: every accession has its price. My predecessor had vowed to abolish the custom. That signature is in the ledger, on the first page."),
       [
           opt("Payez.", "Pay them.", pay("medium") + W(-20), 60, poor("medium"), can_pay("medium")),
           opt("Le deuil d'abord. L'argent ensuite.", "Mourning first. Money later.", W(10) + P(5) + "add_piety = minor_piety_gain\n", 40),
           opt("L'usage est aboli.", "The custom is abolished.", W(30) + P(20) + "add_prestige = medium_prestige_gain\n" + stress(brave="-minor", craven="medium"), 15, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "grief"), right=("scope:chief", "obsequious_bow"), theme="death", trigger=GT + CHIEF, immediate=SC)

    # Vassaux ------------------------------------------------------------------
    VAS = "exists = scope:story\nliege ?= { this = scope:story.story_owner }\nis_capable_adult = yes\n"
    SV = "liege = { save_scope_as = caliph }\n" + SC
    ev(600, ("Une visite de la garde", "A Visit from the Guard"),
       ("L'homme a voyagé sans insigne. Il pose devant moi un anneau aux armes de [chief.GetFirstName], et parle du calife comme on parle d'un malade. « La garde pense à l'avenir, dit-il. Elle aimerait savoir qui, parmi les grands, y pense aussi. » Il ne demande rien. Il attend que je propose.",
        "The man traveled without insignia. He sets before me a ring bearing the arms of [chief.GetFirstName], and speaks of the caliph as one speaks of an invalid. \"The guard is thinking of the future,\" he says. \"It would like to know who, among the great, is thinking of it too.\" He asks for nothing. He waits for me to offer."),
       [
           opt("J'y pense. Dites-le à votre maître.", "I am thinking of it. Tell your master so.", "add_gold = medium_gold_value\n" + W(10) + P(-10) + like("chief", "pleased", 30) + stress(loyal="major", honest="medium", ambitious="-minor"), 25, "ai_value_modifier = { ai_honor = -0.5 ai_greed = 0.5 }"),
           opt("Rapporter cette visite au calife.", "Report this visit to the caliph.", P(15) + "add_prestige = medium_prestige_gain\n" + like("caliph", "grateful", 40) + like("chief", "angry", -40), 40, "ai_value_modifier = { ai_honor = 0.5 }"),
           opt("Rendre l'anneau. Garder le silence.", "Return the ring. Keep silent.", "add_stress = minor_stress_gain\n", 40),
       ], left=("root", "thinking"), theme="intrigue", bg="sitting_room", trigger=VAS + CHIEF, immediate=SV)

    ev(601, ("Le calife ou la garde", "The Caliph or the Guard"),
       ("Deux lettres, le même jour. Celle du calife rappelle mon serment. Celle de [chief.GetFirstName] rappelle que les serments se prêtent à un trône, et qu'un trône change parfois d'occupant. Mes officiers ont déjà lu les deux ; ils font semblant de regarder ailleurs.",
        "Two letters, on the same day. The caliph's reminds me of my oath. The one from [chief.GetFirstName] reminds me that oaths are sworn to a throne, and that thrones sometimes change occupants. My officers have already read both; they pretend to look elsewhere."),
       [
           opt("Mes cavaliers pour le calife.", "My riders for the caliph.", pay("minor") + S.tip("vassal_help", "Vos cavaliers rejoignent l'armée du calife.", "Your riders join the army of the caliph.",
               "scope:caliph = {\n\tspawn_army = {\n\t\tname = oumma_guard_loyal_army\n\t\tlevies = 800\n\t\tmen_at_arms = { type = light_horsemen stacks = 3 }\n\t\tlocation = root.capital_province\n\t\tuses_supply = no\n\t\tinheritable = yes\n\t}\n}\n")
               + like("caliph", "grateful", 60) + "add_prestige = major_prestige_gain\n" + stress(loyal="-medium"), 45, "ai_value_modifier = { ai_honor = 0.5 }", can_pay("minor")),
           opt("De l'or pour la garde, et pas un mot écrit.", "Gold for the guard, and not a word in writing.", pay("medium") + S.tip("rebel_help", "La garde recrute avec votre argent.", "The guard recruits with your money.",
               "scope:chief = {\n\tspawn_army = {\n\t\tname = oumma_guard_revolt_army\n\t\tlevies = 600\n\t\tmen_at_arms = { type = light_horsemen stacks = 3 }\n\t\tlocation = scope:caliph.capital_province\n\t\tuses_supply = no\n\t\tinheritable = yes\n\t}\n}\n")
               + like("chief", "grateful", 50) + "add_piety = medium_piety_loss\n" + stress(loyal="major", honest="medium"), 15, "ai_value_modifier = { ai_honor = -0.5 }", can_pay("medium")),
           opt("Mes terres d'abord. Fermez les portes.", "My lands first. Close the gates.", like("caliph", "disappointed", -20) + "add_prestige = minor_prestige_loss\n", 40),
       ], left=("root", "reading"), right=("scope:caliph", "worry"), theme="war", bg="study",
       trigger=VAS + "liege ?= { any_character_war = { using_cb = oumma_guard_revolt_war } }\n" + CHIEF, immediate=SV)
    S.text("oumma_guard_loyal_army", "Cavaliers fidèles au calife", "Riders Loyal to the Caliph")

    ev(700, ("On a déposé le calife", "The Caliph Has Been Deposed"),
       ("Les voyageurs venus de la capitale parlent bas. [fallen.GetFirstName] n'est plus calife. Sa propre garde est entrée de nuit, avec une feuille à signer. Le nouveau nom a été dit au prêche du vendredi, et la foule a répondu « Amen » avec un temps de retard. S'ils peuvent faire cela au successeur du Prophète, chacun regarde maintenant ses propres gardes un peu autrement.",
        "Travelers from the capital speak in low voices. [fallen.GetFirstName] is caliph no more. The palace guard came in by night, with a sheet to sign. The new name was spoken in the Friday sermon, and the crowd answered \"Amen\" half a beat late. If they can do this to the Prophet's successor, every ruler now looks a little differently at the men by the door."),
       [
           opt("Une honte pour nous tous.", "A shame upon us all.", "add_piety = minor_piety_gain\n"),
           opt("Doublez la solde de mes gardes. Ce soir.", "Double the pay of my guards. Tonight.", pay("minor") + "add_character_modifier = { modifier = oumma_guard_oath_modifier years = 3 }\n", 30, "", can_pay("minor")),
           opt("Un califat faible a besoin d'amis puissants.", "A weak caliphate needs powerful friends.", "add_prestige = minor_prestige_gain\n" + stress(ambitious="-minor"), 30),
       ], left=("root", "shock"), theme="crown", bg="corridor_day", trigger="exists = scope:fallen")

    # Fins ---------------------------------------------------------------------
    ev(900, ("Le palais est silencieux", "The Palace Is Silent"),
       ("J'ai traversé la grande cour à pied, seul, de la mosquée jusqu'à la salle du trône. Personne ne s'est mis en travers. Les écuries de la garde sont vides, et leurs quartiers sentent la chaux. Le chambellan m'a annoncé ; sa voix a résonné longtemps. Il y a des califes qui n'ont jamais entendu ce silence-là.",
        "I crossed the great courtyard on foot, alone, from the mosque to the throne room. Nobody stood in my way. The stables of the guard are empty, and their quarters smell of lime. The chamberlain announced me; his voice echoed for a long time. There have been caliphs who never once heard that silence."),
       [
           opt("Que cela dure mille ans.", "Let it last a thousand years.", "add_character_modifier = { modifier = oumma_guard_master_modifier years = 30 }\n" + legit("major_legitimacy_gain") + "add_prestige = massive_prestige_gain\nadd_stress = major_stress_loss\n", 60),
           opt("Qu'on lise les noms des morts. Tous les noms.", "Read out the names of the dead. All the names.", "add_character_modifier = { modifier = oumma_guard_master_modifier years = 20 }\n" + legit("medium_legitimacy_gain") + "add_piety = massive_piety_gain\n" + stress(compassionate="-major", callous="minor"), 40, "ai_value_modifier = { ai_compassion = 0.5 }"),
       ], left=("root", "personality_bold"), theme="crown", trigger="is_alive = yes\nis_landed = yes\n")

    ev(901, ("La terre et le sabre", "The Land and the Sabre"),
       ("Un par un, ils ont posé la main sur le Livre, puis sur l'acte qui leur donne un village, un canal, un moulin. Un homme qui possède un moulin ne brûle pas volontiers la province. [chief.GetFirstName|U] a reçu le plus beau. En se relevant, il m'a appelé « mon maître », et pour une fois je n'ai pas eu envie de vérifier s'il souriait.",
        "One by one, they laid a hand on the Book, then on the deed that gives them a village, a canal, a mill. A man who owns a mill does not gladly burn the province. The commander received the finest. As he rose, he called me \"my master\", and for once I felt no need to check whether he was smiling."),
       [
           opt("Qu'ils aient des fils, et des soucis de propriétaires.", "May they have sons, and the worries of landlords.", "add_character_modifier = { modifier = oumma_guard_oath_modifier years = 30 }\n" + legit("medium_legitimacy_gain") + "add_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n", 60),
           opt("Et que chacun sache que je peux reprendre l'acte.", "And let each know that I can take back the deed.", "add_character_modifier = { modifier = oumma_guard_oath_modifier years = 20 }\nadd_dread = major_dread_gain\nadd_prestige = medium_prestige_gain\n", 40),
       ], left=("root", "personality_content"), theme="crown", bg="council_chamber", trigger="is_alive = yes\nis_landed = yes\n")

    ev(902, ("L'oiseau de la cage", "The Bird in the Cage"),
       ("On me sert des mets délicats. On me lit des poèmes. On m'apporte, une fois par semaine, une pile de décrets où il ne manque que mon sceau, et l'on se fâche doucement si je lis. Un poète de la ville a écrit ces vers : « Un calife dans une cage, entre deux gardiens, répète ce qu'on lui dit, comme le perroquet. » Le chef de la garde me les a récités lui-même.",
        "They serve me delicate dishes. They read me poems. Once a week they bring me a pile of decrees lacking only my seal, and grow gently cross if I read them. A poet of the city has written these lines: \"A caliph in a cage, between two keepers, repeats what he is told, just as a parrot does.\" The commander of the guard recited them to me himself."),
       [
           opt("Un perroquet écoute. Un perroquet vit longtemps.", "A parrot listens. A parrot lives long.", P(10) + "add_intrigue_lifestyle_xp = 1500\n" + stress(patient="-medium"), 50),
           opt("Qu'on me laisse au moins la prière et les livres.", "Leave me at least prayer and books.", "add_piety = major_piety_gain\nadd_learning_lifestyle_xp = 1500\n" + stress(content="-major"), 50),
       ], left=("root", "sadness"), theme="prison", bg="garden", trigger=GT)

    ev(903, ("La cage est ouverte", "The Cage Is Open"),
       ("Ce matin, personne n'a apporté les décrets. J'ai attendu, par habitude. Puis j'ai poussé la porte, et elle s'est ouverte. Le chef de la garde n'est plus, ses lieutenants se disputent sa maison, ses chevaux et sa place, et pas un n'a pensé à garder le calife. Un vieux serviteur me tend mes sandales de ville. Il pleure.",
        "This morning, nobody brought the decrees. I waited, out of habit. Then I pushed the door, and it opened. The commander of the guard is gone; his lieutenants are quarreling over his house, his horses and his place, and not one of them thought to guard the caliph. An old servant holds out my city sandals. He is weeping."),
       [
           opt("Au divan. Tout de suite, avant qu'ils ne se souviennent.", "To the council hall. At once, before they remember.", legit("medium_legitimacy_gain") + "add_prestige = major_prestige_gain\nadd_character_modifier = { modifier = oumma_guard_master_modifier years = 10 }\n" + S.tip("cage_open", "Vous régnez de nouveau.", "You reign once more.", "remove_character_modifier = oumma_guard_cage_modifier\nscope:story = { end_story = yes }\n"), 70),
           opt("Offrir la place au moins ambitieux d'entre eux.", "Offer the post to the least ambitious of them.", pay("medium") + "add_character_modifier = { modifier = oumma_guard_oath_modifier years = 20 }\n" + S.tip("cage_open", "Vous régnez de nouveau.", "You reign once more.", "remove_character_modifier = oumma_guard_cage_modifier\nscope:story = { end_story = yes }\n"), 40, "", can_pay("medium")),
       ], left=("root", "disbelief"), theme="crown", bg="corridor_day", trigger=GT)

    # Vie en cage --------------------------------------------------------------
    ev(910, ("Un décret de trop", "One Decree Too Many"),
       ("Au milieu de la pile, entre une exemption d'impôt et une nomination de juge, il y a une condamnation à mort. Je connais l'homme. Il a été mon maître, il m'a appris à tenir le calame. Le secrétaire de [chief.GetFirstName] a posé le doigt à l'endroit du sceau et regarde ostensiblement par la fenêtre.",
        "In the middle of the pile, between a tax exemption and the appointment of a judge, there is a death sentence. I know the man. He was my tutor; he taught me to hold a reed pen. The secretary of [chief.GetFirstName] has laid a finger where the seal should go, and gazes pointedly out of the window."),
       [
           opt("Laisser tomber le sceau dans le bassin.", "Drop the seal into the pool.", P(20) + W(20) + "add_piety = medium_piety_gain\n" + stress(brave="-medium", craven="medium"), 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Échanger cette vie contre trois signatures.", "Trade this life for three signatures.", P(5) + legit("minor_legitimacy_loss") + stress(compassionate="-minor"), 45),
           opt("Sceller, sans regarder.", "Seal it, without looking.", W(-10) + P(-5) + "add_piety = major_piety_loss\nadd_stress = major_stress_gain\n", 25),
       ], left=("root", "worry"), right=("scope:chief", "personality_callous"), theme="crown", bg="study", trigger=GT + CHIEF, immediate=SC)

    ev(911, ("La chasse au faucon", "The Hawking Party"),
       ("Une fois l'an, on me laisse chasser. Il y a trente cavaliers autour de moi, et vingt-neuf surveillent l'horizon. Le trentième surveille les vingt-neuf autres ; il m'a fait un signe, ce matin, en ajustant mon étrier. Au-delà de la rivière, dit-il, il y a des hommes qui m'attendent, et des chevaux frais. Le faucon est monté très haut.",
        "Once a year, they let me hunt. There are thirty riders around me, and twenty-nine of them watch the horizon. The thirtieth watches the other twenty-nine; he gave me a sign this morning, as he adjusted my stirrup. Beyond the river, he says, there are men waiting for me, and fresh horses. The falcon has climbed very high."),
       [
           opt("Éperonner.", "Spur the horse.",
               S.chances(911, "a",
                         (0, "modifier = { add = oumma_guard_night_loyal }", "La rivière est franchie, et la guerre commence", "The river is crossed, and the war begins", P(25) + "remove_character_modifier = oumma_guard_cage_modifier\n" + S.tip("cage_flight", "Les gardes vous poursuivent.", "The guards pursue you.", "scope:story = { set_variable = { name = phase value = 4 } }\n") + REVOLT),
                         (0, "modifier = { add = oumma_guard_night_lost }", "Les vingt-neuf sont plus rapides", "The twenty-nine are faster", P(-15) + W(10) + "add_stress = major_stress_gain\n" + "increase_wounds_no_death_effect = { REASON = fight }\n")), 50, "ai_value_modifier = { ai_boldness = 0.5 }\nmodifier = { factor = 0.3 scope:story.var:palace < 30 }"),
           opt("Pas encore. Lui dire de recruter le vingt-neuvième.", "Not yet. Tell him to recruit the twenty-ninth.", P(20) + stress(patient="-minor", impatient="medium"), 60, "modifier = { factor = 0.2 scope:story.var:palace >= 60 }"),
           opt("Regarder le faucon.", "Watch the falcon.", "add_stress = medium_stress_loss\n", 15),
       ], left=("root", "hunting_falcon"), right=("scope:chief", "marshal"), theme="hunting", bg="wilderness", trigger=GT + CHIEF + "scope:story.var:chief ?= { is_ruler = no }\n", immediate=SC)

    # Rouages ------------------------------------------------------------------
    S.hidden(9980, "scope:story = { oumma_guard_transfer_effect = yes }\n", trigger="exists = scope:story", scope="landed_title")


def on_actions():
    S.put("common/on_action/oumma_guard_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_guard_game_start } }
yearly_global_pulse = { on_actions = { oumma_guard_yearly } }

# 867 : l'anarchie de Samarra est en cours.
oumma_guard_game_start = {
	effect = {
		if = {
			limit = {
				current_date < 870.1.1
				title:d_sunni.holder ?= {
					oumma_guard_host_trigger = yes
					oumma_guard_in_story_trigger = no
				}
			}
			title:d_sunni.holder = { oumma_guard_start_effect = yes }
		}
	}
}

# Plus tard : tout calife qui s'entoure de mamelouks, ou dont la légitimité s'effondre.
oumma_guard_yearly = {
	effect = {
		if = {
			limit = { NOT = { has_global_variable = oumma_guard_recent } }
			random_independent_ruler = {
				limit = {
					oumma_guard_host_trigger = yes
					oumma_guard_in_story_trigger = no
					is_capable_adult = yes
					OR = {
						oumma_v07_mamluk_count >= 4
						AND = {
							has_legitimacy = yes
							legitimacy_level <= 1
						}
					}
				}
				random = {
					chance = 20
					oumma_guard_start_effect = yes
				}
			}
		}
	}
}

oumma_guard_wages_events = {
	random_events = {
		100 = oumma_guard.0100
		100 = oumma_guard.0101
		100 = oumma_guard.0102
		100 = oumma_guard.0103
		100 = oumma_guard.0104
		200 = oumma_guard.0105
		100 = oumma_guard.0106
		150 = oumma_guard.1300
		120 = oumma_guard.1301
	}
}

oumma_guard_commanders_events = {
	random_events = {
		1000 = oumma_guard.0201
		100 = oumma_guard.0203
		100 = oumma_guard.0204
		150 = oumma_guard.1300
		120 = oumma_guard.1301
		50 = oumma_guard.0100
	}
	effect = { oumma_guard_ask_vassal_effect = yes }
}

oumma_guard_army_events = {
	random_events = {
		150 = oumma_guard.0301
		300 = oumma_guard.0302
		300 = oumma_guard.0303
		300 = oumma_guard.0304
		100 = oumma_guard.0305
		150 = oumma_guard.1300
		120 = oumma_guard.1301
		50 = oumma_guard.0100
	}
	effect = { oumma_guard_ask_vassal_effect = yes }
}

oumma_guard_cage_events = {
	random_events = {
		100 = oumma_guard.0910
		100 = oumma_guard.0911
		80 = oumma_guard.1300
		80 = oumma_guard.1402
		80 = oumma_guard.1403
		60 = oumma_guard.1404
	}
}
""")


def extra_effects():
    """Effets appelés par les évènements, dans un second fichier."""
    S.put("common/scripted_effects/oumma_guard_events_effects.txt", """
# scope = calife. Le rival tue le chef et prend sa place ; un souverain délègue un officier.
oumma_guard_swap_chief_effect = {
	scope:chief = {
		death = {
			death_reason = death_decapitated
			killer = scope:rival
		}
	}
	scope:story = {
		if = {
			limit = {
				scope:rival = {
					is_ruler = no
					employer ?= scope:story.story_owner
				}
			}
			set_variable = { name = chief value = scope:rival }
			oumma_guard_new_commander_effect = { ROLE = rival }
		}
		else = { oumma_guard_new_commander_effect = { ROLE = chief } }
		oumma_guard_figures_effect = yes
	}
}

# scope = calife. Samarra est abandonnée pour Bagdad.
oumma_guard_move_capital_effect = {
	set_realm_capital = title:c_baghdad
	title:c_baghdad = {
		add_county_modifier = {
			modifier = oumma_guard_city_modifier
			years = 20
		}
	}
}

# scope = calife. Une fois par récit, la garde sonde un grand vassal : un joueur s'il y en a un.
oumma_guard_ask_vassal_effect = {
	if = {
		limit = { scope:story ?= { NOT = { has_variable = vassal_asked } } }
		if = {
			limit = {
				any_vassal = {
					is_ai = no
					is_capable_adult = yes
				}
			}
			random_vassal = {
				limit = {
					is_ai = no
					is_capable_adult = yes
				}
				trigger_event = { id = oumma_guard.0600 days = { 10 40 } }
			}
		}
		else = {
			random_powerful_vassal = {
				limit = {
					is_capable_adult = yes
					oumma_is_muslim_trigger = yes
				}
				trigger_event = { id = oumma_guard.0600 days = { 10 40 } }
			}
		}
		scope:story = { set_variable = { name = vassal_asked value = yes } }
	}
}
""")


def main():
    story()
    scripts()
    war()
    guard_plot.scripts()
    events()
    guard_plot.events()
    extra_effects()
    on_actions()
    S.write_events("events/oumma_guard_events.txt")
    write_loc(S.L, "oumma_guard")
    print("garde turque écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
