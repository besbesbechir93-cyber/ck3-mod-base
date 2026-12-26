"""Grand émir : un homme de guerre peut dominer le calife (0.11.0).

Modèles du jeu de base, dans base/game/common :
- diarchies/diarchy_types/00_primeministerships.txt (vizierate, grand_secretariat) : le partage du pouvoir,
  sa fenêtre, sa balance, ses mandats et les actions du second (détourner, emprisonner, revoir son contrat) ;
- character_interactions/00_diarch_interactions.txt : appoint_vizier, declare_me_regent, liege_dismiss_vizier ;
- casus_belli_types/10_tgp_faction_wars.txt : replace_ceremonial_regent_faction_war ;
- on_action/diarchy_on_action.txt : cycle_vizierate_politicking_events_on_action.
Propre au mod : le grand émir ne prend pas le titre du calife (seul un calife tient le Dar), il en change le titulaire.

    python3 tools/gen/v11/gen_great_emir.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v06"))
from loc import Loc, write_loc  # noqa: E402

MOD = pathlib.Path(__file__).resolve().parents[3] / "mod"
HEAD = "\ufeff# FICHIER GÉNÉRÉ par tools/gen/v11/gen_great_emir.py : ne pas modifier à la main.\n"
NS = "oumma_great_emir"
L = Loc()


def put(rel, body):
    p = MOD / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(HEAD + body, encoding="utf-8")


def ind(text, n):
    return "".join(("\t" * n + ln if ln.strip() else "") + "\n" for ln in text.strip("\n").split("\n"))


###############################################################################
# Type de partage du pouvoir
###############################################################################

def diarchy():
    put("common/diarchies/diarchy_types/oumma_diarchy_types.txt", """
oumma_great_emirate = {
	start = { always = yes }

	end = {
		liege = {
			OR = {
				oumma_is_caliph_trigger = no
				is_independent_ruler = no
			}
		}
	}

	mandate = swell_armies
	mandate = fill_coffers
	mandate = promote_authority
	aptitude_score = {
		add = mandate_type_qualification:swell_armies
		add = mandate_type_qualification:fill_coffers
		add = mandate_type_qualification:promote_authority
	}

	power_level = {
		swing = 0
		parameter = unlock_shift_privileges_interaction
		parameter = lieges_swing_more_against_diarchs
		hidden_parameter = diarchy_is_oumma_great_emirate
		hidden_parameter = mandate_tempo_slow
	}
	power_level = {
		swing = 20
		parameter = unlock_diarch_imprison_interaction
	}
	power_level = {
		swing = 40
		parameter = diarch_gets_a_free_change_on_vassal_contract
		parameter = liege_pays_currency_surcharge_for_mundane_interactions_mild
		parameter = oumma_great_emir_in_the_khutba
	}
	power_level = {
		swing = 60
		parameter = unlock_syphon_treasury_interaction
		parameter = liege_pays_currency_surcharge_for_mundane_interactions_medium
		parameter = oumma_great_emir_cannot_be_dismissed
	}
	power_level = {
		swing = 80
		parameter = liege_pays_currency_surcharge_for_mundane_interactions_major
	}
	power_level = {
		swing = 90
		parameter = liege_pays_currency_surcharge_for_mundane_interactions_massive
		parameter = oumma_great_emir_can_replace_caliph
	}

	# La balance suit le vrai rapport de force : une armée et une légitimité, pas un âge.
	swing_balance = { add = oumma_great_emir_balance_value }

	succession = yes
	candidate_score = { add = oumma_great_emir_candidate_score_value }
	loyalty_score = { add = diarch_loyalty_score_type_vizierate_value }

	end_interaction = oumma_dismiss_great_emir_interaction

	# Le calife garde la dignité, le grand émir l'épée.
	liege_modifier = {
		name = oumma_from_great_emir_caliph
		monthly_piety_gain_mult = 0.25
		levy_reinforcement_rate = 0.25
	}
	diarch_modifier = {
		name = oumma_to_great_emir
		monthly_prestige = 0.5
		men_at_arms_maintenance = -0.02
		scale = {
			value = 1
			if = {
				limit = { liege ?= { has_active_diarchy = yes } }
				add = {
					value = liege.diarchy_swing
					divide = 20
					round = yes
				}
			}
		}
	}
}
""")
    for k, fr, en in (
        ("oumma_great_emirate_diarchy_type", "Tutelle du grand émir", "Great Emirate"),
        ("oumma_great_emirate_diarch_title", "Grand émir", "Great Emir"),
        ("oumma_from_great_emir_caliph", "Dignité du calife", "Dignity of the Caliph"),
        ("oumma_to_great_emir", "Armées du grand émir", "Armies of the Great Emir"),
        ("oumma_great_emir_in_the_khutba", "Le [diarch|E] peut faire dire son nom au prêche du vendredi", "The [diarch|E] can have their name spoken in the Friday sermon"),
        ("oumma_great_emir_cannot_be_dismissed", "Le calife ne peut plus renvoyer son [diarch|E]", "The caliph can no longer dismiss their [diarch|E]"),
        ("oumma_great_emir_can_replace_caliph", "Le [diarch|E] peut déposer le calife au profit de son héritier", "The [diarch|E] can depose the caliph in favour of the heir"),
    ):
        L.add(k, fr, en)

    put("common/script_values/oumma_great_emir_values.txt", """
oumma_great_emir_start_swing = 40
oumma_great_emir_forced_swing = 60
oumma_great_emir_dismissal_limit = 60
oumma_great_emir_replacement_swing = 90

# scope = grand émir (ou candidat). Vers quoi tend la balance.
oumma_great_emir_balance_value = {
	value = 40
	if = {
		limit = { exists = liege }
		if = {
			limit = { max_military_strength >= liege.max_military_strength }
			add = {
				value = 20
				desc = oumma_great_emir_balance.stronger
			}
		}
		else_if = {
			limit = { max_military_strength >= liege.oumma_great_emir_half_strength }
			add = {
				value = 10
				desc = oumma_great_emir_balance.strong
			}
		}
		if = {
			limit = {
				liege = {
					has_legitimacy = yes
					legitimacy_level <= 1
				}
			}
			add = {
				value = 15
				desc = oumma_great_emir_balance.low_legitimacy
			}
		}
		else_if = {
			limit = {
				liege = {
					has_legitimacy = yes
					legitimacy_level >= 4
				}
			}
			add = {
				value = -20
				desc = oumma_great_emir_balance.high_legitimacy
			}
		}
		if = {
			limit = { liege = { is_adult = no } }
			add = {
				value = 15
				desc = oumma_great_emir_balance.child
			}
		}
		if = {
			limit = { has_trait = oumma_ustadh }
			add = {
				value = 5
				desc = oumma_great_emir_balance.ustadh
			}
		}
		if = {
			limit = { liege = { has_trait = oumma_mujtahid } }
			add = {
				value = -5
				desc = oumma_great_emir_balance.mujtahid
			}
		}
	}
	min = 10
	max = 95
}

oumma_great_emir_half_strength = {
	value = max_military_strength
	divide = 2
}

# Seuil pour réclamer la charge
oumma_great_emir_third_strength = {
	value = max_military_strength
	divide = 3
}

# scope = candidat. Qui succède au grand émir : l'épée d'abord, puis la maison.
oumma_great_emir_candidate_score_value = {
	value = 0
	if = {
		limit = { oumma_great_emir_candidate_trigger = yes }
		add = {
			value = 100
			desc = oumma_great_emir_score.eligible
		}
		add = {
			value = martial
			multiply = 3
			desc = oumma_great_emir_score.martial
		}
		if = {
			limit = {
				title:h_dar_al_islam.var:oumma_caliphal_amir_title ?= { holder ?= root }
			}
			add = {
				value = 50
				desc = oumma_great_emir_score.amir
			}
		}
		if = {
			limit = { max_military_strength >= liege.oumma_great_emir_half_strength }
			add = {
				value = 50
				desc = oumma_great_emir_score.army
			}
		}
		if = {
			limit = { liege.diarch ?= { house ?= root.house } }
			add = {
				value = 60
				desc = oumma_great_emir_score.house
			}
		}
		if = {
			limit = { OR = { has_trait = oumma_ustadh has_trait = oumma_muallim } }
			add = {
				value = 20
				desc = oumma_great_emir_score.furusiyya
			}
		}
	}
}
""")
    for k, fr, en in (
        ("balance.stronger", "Son armée dépasse celle du calife", "Army stronger than the caliph's"),
        ("balance.strong", "Armée puissante", "Powerful army"),
        ("balance.low_legitimacy", "Calife contesté", "Contested caliph"),
        ("balance.high_legitimacy", "Calife respecté", "Respected caliph"),
        ("balance.child", "Calife enfant", "Child caliph"),
        ("balance.ustadh", "Maître de furusiyya", "Master of furusiyya"),
        ("balance.mujtahid", "Calife savant", "Learned caliph"),
        ("score.eligible", "Émir du royaume", "Emir of the realm"),
        ("score.martial", "Talent militaire", "Martial skill"),
        ("score.amir", "Commande déjà les armées", "Already commands the armies"),
        ("score.army", "Armée puissante", "Powerful army"),
        ("score.house", "Maison du grand émir en place", "House of the current Great Emir"),
        ("score.furusiyya", "Diplôme de furusiyya", "Furusiyya diploma"),
    ):
        L.add("oumma_great_emir_" + k, fr, en)


###############################################################################
# Déclencheurs et effets
###############################################################################

def scripts():
    put("common/scripted_triggers/oumma_great_emir_triggers.txt", """
# scope = personnage : un émir assez grand pour tenir l'épée du calife, son suzerain direct
oumma_great_emir_candidate_trigger = {
	is_alive = yes
	is_adult = yes
	is_ruler = yes
	is_landed = yes
	highest_held_title_tier >= tier_duchy
	oumma_is_muslim_trigger = yes
	is_imprisoned = no
	is_incapable = no
	exists = liege
	liege != this
	liege = { oumma_great_emir_caliph_trigger = yes }
	NOT = { is_at_war_with = liege }
}

# scope = calife souverain
oumma_great_emir_caliph_trigger = {
	is_alive = yes
	is_landed = yes
	is_independent_ruler = yes
	oumma_is_caliph_trigger = yes
}

# is_diarch_valid_trigger refuse tout émir au-dessus du baron quand le calife a un vizir :
# mêmes conditions, sans cette règle, puisque le grand émir remplace le vizir.
oumma_great_emir_can_serve_trigger = {
	regency_for_personal_reasons_trigger = no
	diarch_matches_liege_faith_gender_preference_trigger = yes
}

oumma_has_great_emir_trigger = {
	has_active_diarchy = yes
	has_diarchy_type = oumma_great_emirate
	exists = diarch
}

# scope = calife. Une faiblesse qu'un émir ambitieux peut exploiter.
oumma_great_emir_weak_caliph_trigger = {
	OR = {
		AND = {
			has_legitimacy = yes
			legitimacy_level <= 1
		}
		is_adult = no
		is_incapable = yes
		is_at_war = yes
		gold < 0
		$EMIR$.max_military_strength > max_military_strength
	}
}
""")
    put("common/scripted_effects/oumma_great_emir_effects.txt", """
# scope = calife. Installe (ou remplace) le grand émir.
oumma_install_great_emir_effect = {
	custom_tooltip = oumma_install_great_emir_tt
	hidden_effect = {
		if = {
			limit = { has_active_diarchy = yes }
			end_diarchy = yes
		}
		# Désigné avant le début, comme Alp Arslan dans game_start.txt : le partage ne commence jamais sans second.
		designate_diarch = $EMIR$
		try_start_diarchy = oumma_great_emirate
		set_diarch = $EMIR$
		set_diarchy_swing = $SWING$
		# Le mod a ses propres scènes d'entrée en charge : pas de celle de la régence en plus.
		$EMIR$ = {
			add_character_flag = has_had_diarch_intro_event_flag
			trigger_event = {
				id = oumma_great_emir.0021
				days = 5
			}
		}
		trigger_event = {
			id = oumma_great_emir.0020
			days = 5
		}
	}
}

# scope = grand émir. Le calife change, la charge reste.
oumma_replace_caliph_effect = {
	liege = { save_scope_as = old_caliph }
	add_piety = major_piety_loss
	add_prestige = major_prestige_gain
	custom_tooltip = oumma_replace_caliph_tt
	scope:old_caliph = {
		add_opinion = {
			target = root
			modifier = hate_opinion
			opinion = -100
		}
		depose_effect = { DEPOSER = root }
	}
	trigger_event = {
		id = oumma_great_emir.0040
		days = 3
	}
}
""")
    L.add("oumma_install_great_emir_tt", "Le [diarch|E] du calife devient son grand émir", "The caliph's [diarch|E] becomes their Great Emir")
    L.add("oumma_replace_caliph_tt", "L'héritier du calife prend sa place, et vous restez grand émir", "The caliph's heir takes their place, and you remain Great Emir")


###############################################################################
# Interactions
###############################################################################

def interactions():
    freq = """	ai_frequency_by_tier = {
		barony = 0
		county = 0
		duchy = %d
		kingdom = %d
		empire = %d
		hegemony = %d
	}
"""
    put("common/character_interactions/oumma_great_emir_interactions.txt", """
# Le calife choisit lui-même son grand émir (d'après appoint_vizier_interaction)
oumma_appoint_great_emir_interaction = {
	category = interaction_category_diarch
	icon = icon_declare_me_regent
	desc = oumma_appoint_great_emir_interaction_desc
	interface_priority = 20

	is_available = {
		oumma_great_emir_caliph_trigger = yes
	}

	is_shown = {
		scope:actor != scope:recipient
		scope:recipient = {
			is_ruler = yes
			highest_held_title_tier >= tier_duchy
			liege ?= scope:actor
			NOT = { is_diarch_of_target = scope:actor }
		}
	}

	is_valid_showing_failures_only = {
		scope:actor = {
			custom_tooltip = {
				text = oumma_appoint_great_emir_free_tt
				OR = {
					has_active_diarchy = no
					has_diarchy_type = vizierate
				}
			}
		}
		scope:recipient = {
			custom_tooltip = {
				text = oumma_great_emir_candidate_tt
				oumma_great_emir_candidate_trigger = yes
			}
			oumma_great_emir_can_serve_trigger = yes
		}
	}

	cooldown = { years = 5 }
	cost = { prestige = major_prestige_value }

	auto_accept = yes

	on_accept = {
		scope:actor = {
			oumma_install_great_emir_effect = { EMIR = scope:recipient SWING = 30 }
			stress_and_fulfillment_impact = {
				paranoid = major_stress_impact_gain
				arrogant = minor_stress_impact_gain
				trusting = minor_stress_impact_loss
				lazy = medium_stress_impact_loss
			}
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = minor_legitimacy_loss
			}
		}
		scope:recipient = {
			add_opinion = {
				target = scope:actor
				modifier = grateful_opinion
				opinion = 40
			}
		}
	}

	ai_targets = {
		ai_recipients = vassals
		max = 10
	}
""" + freq % (0, 60, 60, 60) + """
	# Un calife ne partage l'épée que lorsqu'il ne peut plus la tenir seul.
	ai_will_do = {
		base = -50
		modifier = {
			add = 40
			scope:actor = { is_at_war = yes }
		}
		modifier = {
			add = 30
			scope:actor = {
				has_legitimacy = yes
				legitimacy_level <= 1
			}
		}
		modifier = {
			add = 20
			scope:actor = { OR = { is_adult = no has_trait = lazy has_trait = craven has_trait = content } }
		}
		modifier = {
			add = -40
			scope:actor = { OR = { has_trait = ambitious has_trait = arrogant has_trait = paranoid } }
		}
		modifier = {
			add = 15
			scope:recipient.martial >= high_skill_rating
		}
		opinion_modifier = {
			who = scope:actor
			opinion_target = scope:recipient
			multiplier = 0.5
		}
	}
}

# L'émir réclame la charge (d'après declare_me_regent_interaction)
oumma_demand_great_emirate_interaction = {
	category = interaction_category_diarch
	icon = icon_declare_me_regent
	desc = oumma_demand_great_emirate_interaction_desc
	notification_text = oumma_demand_great_emirate_notification
	interface_priority = 20
	popup_on_receive = yes
	pause_on_receive = yes
	ai_maybe = yes
	can_send_despite_rejection = yes
	ai_min_reply_days = 4
	ai_max_reply_days = 9

	is_available = {
		is_landed = yes
		highest_held_title_tier >= tier_duchy
		is_independent_ruler = no
		liege ?= { oumma_great_emir_caliph_trigger = yes }
	}

	is_shown = {
		scope:actor != scope:recipient
		scope:recipient = scope:actor.liege
		scope:actor = {
			NOT = { is_diarch_of_target = scope:recipient }
		}
	}

	is_valid_showing_failures_only = {
		scope:actor = {
			custom_tooltip = {
				text = oumma_great_emir_candidate_tt
				oumma_great_emir_candidate_trigger = yes
			}
			oumma_great_emir_can_serve_trigger = yes
			custom_tooltip = {
				text = oumma_demand_great_emirate_strength_tt
				max_military_strength >= scope:recipient.oumma_great_emir_third_strength
			}
		}
		scope:recipient = {
			custom_tooltip = {
				text = oumma_demand_great_emirate_weak_tt
				oumma_great_emir_weak_caliph_trigger = { EMIR = scope:actor }
			}
			custom_tooltip = {
				text = oumma_demand_great_emirate_rival_tt
				trigger_if = {
					limit = { oumma_has_great_emir_trigger = yes }
					diarch.max_military_strength < scope:actor.max_military_strength
				}
			}
		}
	}

	cooldown_against_recipient = { years = 10 }
	cost = { prestige = 500 }

	send_options_exclusive = no
	send_option = {
		is_valid = {
			scope:actor = { has_usable_hook = scope:recipient }
		}
		flag = hook
		localization = GENERIC_SPEND_A_HOOK
	}
	should_use_extra_icon = {
		scope:actor = { has_usable_hook = scope:recipient }
	}
	extra_icon = "gfx/interface/icons/character_interactions/hook_icon.dds"

	on_accept = {
		scope:actor = {
			if = {
				limit = {
					scope:hook = yes
					has_usable_hook = scope:recipient
				}
				use_hook = scope:recipient
			}
			send_interface_toast = {
				type = event_toast_effect_good
				title = oumma_demand_great_emirate_success
				left_icon = scope:recipient
				scope:recipient = {
					oumma_install_great_emir_effect = { EMIR = scope:actor SWING = oumma_great_emir_start_swing }
				}
			}
		}
		scope:recipient = {
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = medium_legitimacy_loss
			}
		}
	}

	on_decline = {
		scope:recipient = {
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = minor_legitimacy_gain
			}
		}
		# Céder, ou marcher sur la capitale
		scope:actor = {
			trigger_event = {
				id = oumma_great_emir.0010
				days = 7
			}
		}
	}

	auto_accept = {
		scope:recipient = {
			custom_description = {
				text = "spending_hook"
				subject = scope:actor
				object = scope:recipient
				scope:hook = yes
			}
		}
	}

	ai_accept = {
		base = -40
		opinion_modifier = {
			who = scope:recipient
			opinion_target = scope:actor
			multiplier = 0.5
		}
		ai_value_modifier = {
			who = scope:recipient
			ai_boldness = -0.5
		}
		modifier = {
			add = 50
			scope:actor.max_military_strength > scope:recipient.max_military_strength
			desc = oumma_great_emir_balance.stronger
		}
		modifier = {
			add = 25
			scope:recipient = {
				has_legitimacy = yes
				legitimacy_level <= 1
			}
			desc = oumma_great_emir_balance.low_legitimacy
		}
		modifier = {
			add = -30
			scope:recipient = {
				has_legitimacy = yes
				legitimacy_level >= 4
			}
			desc = oumma_great_emir_balance.high_legitimacy
		}
		modifier = {
			add = 20
			scope:recipient = { is_adult = no }
			desc = oumma_great_emir_balance.child
		}
	}

	ai_targets = { ai_recipients = liege }
""" + freq % (36, 24, 24, 0) + """
	ai_will_do = {
		base = 0
		ai_value_modifier = {
			who = scope:actor
			ai_boldness = 0.5
			ai_energy = 0.25
			ai_honor = -0.5
		}
		modifier = {
			add = 40
			scope:actor = { has_trait = ambitious }
		}
		modifier = {
			add = 25
			scope:actor.max_military_strength > scope:recipient.max_military_strength
		}
		modifier = {
			add = -60
			scope:actor = { OR = { has_trait = loyal has_trait = content has_trait = humble } }
		}
	}
}

# Le calife renvoie son grand émir (d'après liege_dismiss_vizier_interaction)
oumma_dismiss_great_emir_interaction = {
	category = interaction_category_diarch
	common_interaction = yes
	icon = icon_dismiss_temporary_regency
	desc = oumma_dismiss_great_emir_interaction_desc

	is_available = {
		has_active_diarchy = yes
		has_diarchy_type = oumma_great_emirate
	}

	is_shown = {
		scope:actor != scope:recipient
		scope:actor = { diarch ?= scope:recipient }
	}

	is_valid_showing_failures_only = {
		scope:actor = {
			can_leave_diarchy_trigger = yes
			NOT = { is_at_war_with = scope:recipient }
			custom_tooltip = {
				text = oumma_dismiss_great_emir_too_strong_tt
				NOT = { has_diarchy_active_parameter = oumma_great_emir_cannot_be_dismissed }
			}
		}
	}

	cooldown = { years = 5 }
	auto_accept = yes

	on_accept = {
		scope:actor = {
			if = {
				limit = { diarchy_swing >= 20 }
				add_character_modifier = {
					modifier = civil_service_in_chaos_modifier
					years = 5
				}
			}
			end_diarchy = yes
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = medium_legitimacy_gain
			}
		}
		scope:recipient = {
			add_opinion = {
				target = scope:actor
				modifier = insult_opinion
				opinion = -50
			}
			trigger_event = {
				id = oumma_great_emir.0010
				days = 7
			}
		}
	}

	ai_targets = { ai_recipients = diarch }
""" + freq % (0, 24, 24, 24) + """
	ai_will_do = {
		base = 0
		modifier = {
			add = 50
			scope:recipient = { diarch_loyalty <= diarch_loyalty_visibly_disloyal_threshold }
		}
		modifier = {
			add = -75
			scope:recipient.max_military_strength > scope:actor.max_military_strength
		}
		modifier = {
			add = -75
			scope:actor = { is_at_war = yes }
		}
		modifier = {
			add = 25
			scope:actor = { OR = { has_trait = ambitious has_trait = arrogant has_trait = brave } }
		}
		modifier = {
			add = -50
			scope:actor = { OR = { has_trait = craven has_trait = content has_trait = lazy } }
		}
	}
}

# Le nom du grand émir au prêche du vendredi, après celui du calife
oumma_great_emir_khutba_interaction = {
	category = interaction_category_diarch
	icon = scroll_scales
	desc = oumma_great_emir_khutba_interaction_desc

	is_available = {
		is_diarch = yes
		liege ?= { has_diarchy_type = oumma_great_emirate }
	}

	is_shown = {
		scope:recipient = scope:actor.liege
		scope:actor = { is_diarch_of_target = scope:recipient }
	}

	is_valid_showing_failures_only = {
		scope:recipient = { has_diarchy_active_parameter = oumma_great_emir_in_the_khutba }
		scope:actor = {
			is_imprisoned = no
			NOT = { is_at_war_with = scope:recipient }
		}
	}

	cooldown = { years = 5 }
	cost = { piety = medium_piety_value }
	auto_accept = yes

	on_accept = {
		scope:actor = {
			add_prestige = major_prestige_gain
			add_character_modifier = {
				modifier = oumma_great_emir_khutba_modifier
				years = 5
			}
		}
		scope:recipient = {
			change_diarchy_swing = medium_sop_swing_diarch_gain
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = minor_legitimacy_loss
			}
			add_opinion = {
				target = scope:actor
				modifier = insult_opinion
				opinion = -15
			}
		}
	}

	ai_targets = { ai_recipients = liege }
""" + freq % (36, 36, 36, 0) + """
	ai_will_do = {
		base = 20
		modifier = {
			add = 50
			scope:actor = { OR = { has_trait = arrogant has_trait = ambitious } }
		}
		modifier = {
			add = -60
			scope:actor = { diarch_loyalty >= diarch_loyalty_visibly_loyal_threshold }
		}
	}
}

# Au sommet de sa puissance, le grand émir change de calife
oumma_replace_caliph_interaction = {
	category = interaction_category_diarch
	icon = icon_scheme_claim_throne
	desc = oumma_replace_caliph_interaction_desc
	interface_priority = 50
	needs_recipient_to_open = yes

	is_available = {
		is_diarch = yes
		liege ?= { has_diarchy_type = oumma_great_emirate }
	}

	is_shown = {
		scope:recipient = scope:actor.liege
		scope:actor = { is_diarch_of_target = scope:recipient }
	}

	is_valid_showing_failures_only = {
		scope:recipient = {
			has_diarchy_active_parameter = oumma_great_emir_can_replace_caliph
			custom_tooltip = {
				text = oumma_replace_caliph_heir_tt
				exists = primary_heir
				primary_heir != scope:actor
			}
			is_travelling = no
		}
		scope:actor = {
			is_available_adult = yes
			custom_tooltip = {
				text = oumma_replace_caliph_years_tt
				years_as_diarch >= 4
			}
			NOT = { is_at_war_with = scope:recipient }
			NOT = { has_strong_hook = scope:recipient }
		}
	}

	cooldown = { years = 15 }
	cost = { prestige = 1000 }
	auto_accept = yes

	on_accept = {
		scope:actor = {
			stress_and_fulfillment_impact = {
				just = major_stress_impact_gain
				loyal = massive_stress_impact_gain
				zealous = major_stress_impact_gain
				humble = medium_stress_impact_gain
			}
			trigger_event = oumma_great_emir.0030
		}
	}

	ai_targets = { ai_recipients = liege }
""" + freq % (36, 36, 36, 0) + """
	ai_will_do = {
		base = -20
		modifier = {
			add = 60
			scope:actor = { diarch_loyalty <= diarch_loyalty_visibly_disloyal_threshold }
		}
		modifier = {
			add = 25
			scope:actor = { OR = { has_trait = ambitious has_trait = callous has_trait = sadistic } }
		}
		modifier = {
			add = -100
			scope:actor = { OR = { has_trait = loyal has_trait = zealous has_trait = just } }
		}
	}
}
""")
    for k, fr, en in (
        ("oumma_appoint_great_emir_interaction", "Nommer grand émir", "Appoint Great Emir"),
        ("oumma_appoint_great_emir_interaction_desc", "Confier vos armées à ce [vassal|E] : il devient votre [diarch|E], avec le titre de grand émir.",
         "Entrust your armies to this [vassal|E], who becomes your [diarch|E] with the title of Great Emir."),
        ("oumma_demand_great_emirate_interaction", "Réclamer le grand émirat", "Demand the Great Emirate"),
        ("oumma_demand_great_emirate_interaction_desc", "Exiger que le calife vous confie ses armées et partage son pouvoir. S'il refuse, vous pourrez marcher sur sa capitale.",
         "Demand that the caliph entrust you with the armies and share power. If they refuse, you may march on the capital."),
        ("oumma_demand_great_emirate_notification", "[actor.GetTitledFirstName|U] exige de devenir votre grand émir", "[actor.GetTitledFirstName|U] demands to become your Great Emir"),
        ("oumma_demand_great_emirate_strength_tt", "Avoir une armée qui vaut au moins le tiers de celle du calife", "Have an army at least a third as strong as the caliph's"),
        ("oumma_demand_great_emirate_weak_tt", "Le calife est affaibli : peu légitime, en guerre, endetté, mineur, ou moins fort que vous", "The caliph is weakened: low legitimacy, at war, in debt, a child, or weaker than you"),
        ("oumma_demand_great_emirate_rival_tt", "Être plus fort que le grand émir en place", "Be stronger than the current Great Emir"),
        ("oumma_demand_great_emirate_success", "Le calife vous nomme grand émir", "The caliph names you Great Emir"),
        ("oumma_dismiss_great_emir_interaction", "Renvoyer le grand émir", "Dismiss the Great Emir"),
        ("oumma_dismiss_great_emir_interaction_desc", "Reprendre vos armées et gouverner seul. Un grand émir renvoyé peut prendre les armes.",
         "Take back your armies and rule alone. A dismissed Great Emir may take up arms."),
        ("oumma_dismiss_great_emir_too_strong_tt", "La balance du pouvoir est sous 60 : reprenez d'abord du terrain sur votre grand émir", "The scales of power are below 60: win back ground from your Great Emir first"),
        ("oumma_great_emir_khutba_interaction", "Faire dire votre nom au prêche", "Have Your Name Spoken in the Sermon"),
        ("oumma_great_emir_khutba_interaction_desc", "Chaque vendredi, les prêcheurs nommeront le calife, puis vous.", "Every Friday, preachers will name the caliph, and then you."),
        ("oumma_replace_caliph_interaction", "Déposer le calife", "Depose the Caliph"),
        ("oumma_replace_caliph_interaction_desc", "Forcer le calife à abdiquer pour son héritier. Vous restez grand émir : le califat ne se prend pas, mais on peut choisir le calife.",
         "Force the caliph to abdicate for the heir. You remain Great Emir: the caliphate cannot be seized, but the caliph can be chosen."),
        ("oumma_great_emir_candidate_tt", "Être un émir musulman adulte et libre, duc au moins, vassal direct du calife et en paix avec lui",
         "Be an adult, free Muslim emir of at least duchy rank, a direct vassal of the caliph and at peace with them"),
        ("oumma_appoint_great_emir_free_tt", "Vous n'avez ni régent ni grand émir", "You have neither a regent nor a Great Emir"),
        ("oumma_replace_caliph_heir_tt", "Le calife a un héritier, et ce n'est pas vous", "The caliph has an heir, and it is not you"),
        ("oumma_replace_caliph_years_tt", "Être grand émir depuis 4 ans", "Have been Great Emir for 4 years"),
    ):
        L.add(k, fr, en)

    mods = (
        ("oumma_great_emir_khutba_modifier", "\ticon = prestige_positive\n\tmonthly_prestige = 1\n\tdirect_vassal_opinion = 5\n", ("Nommé au prêche", "Son nom suit celui du calife, chaque vendredi."), ("Named in the Sermon", "Their name follows the caliph's every Friday.")),
        ("oumma_great_emir_unpaid_troops_modifier", "\ticon = martial_negative\n\tmen_at_arms_maintenance = 0.15\n\tcontrolled_province_advantage = -3\n", ("Soldats mal payés", "Les soldes sont en retard et la troupe gronde."), ("Unpaid Troops", "Wages are late and the troops grumble.")),
        ("oumma_great_emir_palace_guard_modifier", "\ticon = intrigue_negative\n\tenemy_hostile_scheme_success_chance_add = 10\n", ("Garde du grand émir", "Les hommes qui gardent le palais obéissent à un autre."), ("Guard of the Great Emir", "The men who guard the palace answer to another.")),
        ("oumma_great_emir_works_modifier", "\ticon = county_modifier_prosperity_positive\n\tprosperity_growth_factor = 0.15\n\tpopular_opinion_add = 10\n", ("Hôpital et canaux du grand émir", "On soigne, on cure les canaux, et les marchés revivent."), ("Hospital and Canals of the Great Emir", "The sick are treated, the canals dredged, and the markets revive.")),
        ("oumma_great_emir_plunder_modifier", "\ticon = county_modifier_corruption_negative\n\tprosperity_growth_factor = -0.2\n\tpopular_opinion_add = -20\n", ("Quartiers pillés", "Les soldats se sont payés eux-mêmes."), ("Plundered Quarters", "The soldiers paid themselves.")),
    )
    put("common/modifiers/oumma_great_emir_modifiers.txt", "".join(f"\n{k} = {{\n{b}}}\n" for k, b, _, _ in mods))
    for k, _, fr, en in mods:
        L.add(k, fr[0], en[0])
        L.add(k + "_desc", fr[1], en[1])


###############################################################################
# Guerre
###############################################################################

def war():
    truce = """		hidden_effect = {
			scope:attacker = {
				add_truce_both_ways = {
					character = scope:defender
					days = 1825
					war = root.war
					result = %s
				}
			}
		}
"""
    put("common/casus_belli_types/oumma_great_emir_casus_belli.txt", """
# L'émir marche sur la capitale du calife (d'après replace_ceremonial_regent_faction_war)
oumma_great_emirate_war = {
	icon = dissolution_war
	group = event
	allow_hostages = no
	ai = no
	white_peace_possible = yes

	allowed_for_character = { always = yes }
	allowed_against_character = { always = yes }
	valid_to_start = { always = no }

	target_de_jure_regions_above = yes
	ignore_effect = change_title_holder

	should_invalidate = {
		NOT = { scope:defender = { oumma_great_emir_caliph_trigger = yes } }
	}
	on_invalidated_desc = msg_invalidate_war_title

	on_declaration = {
		on_declared_war = yes
	}

	on_victory_desc = oumma_great_emirate_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		scope:defender = {
			add_prestige = -500
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = major_legitimacy_loss
			}
			custom_tooltip = oumma_great_emirate_war_victory_tt
		}
		scope:attacker = {
			add_prestige = medium_prestige_gain
			trigger_event = {
				id = oumma_great_emir.0012
				days = 1
			}
		}
""" + truce % "victory" + """	}

	on_white_peace_desc = oumma_great_emirate_war_white_peace_desc
	on_white_peace = {
		on_white_peace_effect = yes
""" + truce % "white_peace" + """	}

	on_defeat_desc = oumma_great_emirate_war_defeat_desc
	on_defeat = {
		on_defeat_effect = yes
		scope:defender = {
			add_dread = medium_dread_gain
			if = {
				limit = { has_legitimacy = yes }
				add_legitimacy = major_legitimacy_gain
			}
			if = {
				limit = {
					scope:attacker = {
						is_alive = yes
						is_imprisoned = no
					}
				}
				imprison = {
					target = scope:attacker
					type = house_arrest
				}
			}
		}
		scope:attacker = { add_prestige = major_prestige_loss }
""" + truce % "defeat" + """	}

	transfer_behavior = transfer
	check_attacker_inheritance_validity = no
	on_primary_attacker_death = invalidate
	on_primary_defender_death = inherit
	attacker_allies_inherit = no
	defender_allies_inherit = yes

	war_name = "OUMMA_GREAT_EMIRATE_WAR_NAME"
	war_name_base = "OUMMA_GREAT_EMIRATE_WAR_NAME"
	cb_name = "OUMMA_GREAT_EMIRATE_WAR_NAME"
	interface_priority = 80
	use_de_jure_wargoal_only = yes
	attacker_wargoal_percentage = 0.8
	max_attacker_score_from_battles = 100
	max_defender_score_from_battles = 100
	max_attacker_score_from_occupation = 150
	max_defender_score_from_occupation = 150
}
""")
    for k, fr, en in (
        ("OUMMA_GREAT_EMIRATE_WAR_NAME", "Guerre pour le grand émirat", "War for the Great Emirate"),
        ("oumma_great_emirate_war_victory_desc", "[attacker.GetShortUIName|U] entre dans la capitale et devient grand émir", "[attacker.GetShortUIName|U] enters the capital and becomes Great Emir"),
        ("oumma_great_emirate_war_victory_tt", "Le vainqueur devient grand émir, avec une balance du pouvoir de 60", "The victor becomes Great Emir, with the scales of power at 60"),
        ("oumma_great_emirate_war_white_peace_desc", "Chacun rentre chez soi", "Each side goes home"),
        ("oumma_great_emirate_war_defeat_desc", "Le calife arrête [attacker.GetShortUIName] et gouverne seul", "The caliph arrests [attacker.GetShortUIName] and rules alone"),
    ):
        L.add(k, fr, en)


###############################################################################
# Évènements
###############################################################################

EV = []


def ev(n, title, desc, left, options, right=None, theme="realm", bg="throne_room", trigger=None, immediate=None, hidden=False, cooldown=None):
    """options : (texte, effets, base IA[, corps ai_chance[, trigger]])"""
    k = f"{NS}.{n:04d}"
    if hidden:
        EV.append(f"{k} = {{\n\thidden = yes\n" + (f"\ttrigger = {{\n{ind(trigger, 2)}\t}}\n" if trigger else "")
                  + f"\timmediate = {{\n{ind(immediate, 2)}\t}}\n}}\n\n")
        return
    L.add(k + ".t", *title)
    L.add(k + ".desc", *desc)
    o = [f"{k} = {{\n\ttype = character_event\n\ttitle = {k}.t\n\tdesc = {k}.desc\n\ttheme = {theme}\n\toverride_background = {{ reference = {bg} }}\n"]
    for pos, p in (("left", left), ("right", right)):
        if p:
            o.append(f"\t{pos}_portrait = {{\n\t\tcharacter = {p[0]}\n\t\tanimation = {p[1]}\n\t}}\n")
    if cooldown:
        o.append(f"\tcooldown = {{ years = {cooldown} }}\n")
    if trigger:
        o.append(f"\ttrigger = {{\n{ind(trigger, 2)}\t}}\n")
    if immediate:
        o.append(f"\timmediate = {{\n{ind(immediate, 2)}\t}}\n")
    for i, op in enumerate(options):
        name = f"{k}.{chr(97 + i)}"
        L.add(name, *op[0])
        o.append(f"\toption = {{\n\t\tname = {name}\n")
        if len(op) > 4:
            o.append(f"\t\ttrigger = {{\n{ind(op[4], 3)}\t\t}}\n")
        o.append(ind(op[1], 2) if op[1] else "")
        o.append(f"\t\tai_chance = {{\n\t\t\tbase = {op[2]}\n" + (ind(op[3], 3) if len(op) > 3 and op[3] else "") + "\t\t}\n\t}\n")
    o.append("}\n\n")
    EV.append("".join(o))


EMIR = "diarch = { save_scope_as = great_emir }\n"
CAL = "liege = { save_scope_as = caliph }\n"
IS_CAL = "oumma_has_great_emir_trigger = yes\nis_adult = yes\n"
IS_EMIR = "is_diarch = yes\nliege ?= { oumma_has_great_emir_trigger = yes }\n"
UP = "change_diarchy_swing = {}_sop_swing_diarch_gain\n"
DOWN = "change_diarchy_swing = {}_sop_swing_liege_gain\n"
LEG = "if = {{\n\tlimit = {{ has_legitimacy = yes }}\n\tadd_legitimacy = {}\n}}\n"


def op_(who, mod, n, tgt="root"):
    return f"scope:{who} = {{ add_opinion = {{ target = {tgt} modifier = {mod}_opinion opinion = {n} }} }}\n"


def events():
    ev(10, ("Le refus du calife", "The Caliph's Refusal"),
       ("Le messager n'ose pas me regarder. [caliph.GetTitledFirstName|U] me ferme sa porte. Mes officiers ont déjà la main sur la selle : ils attendent un mot de moi.",
        "The messenger dares not look at me. [caliph.GetTitledFirstName|U] closes the door on me. My officers already have a hand on the saddle: they await one word from me."),
       ("root", "anger"), [
           (("En selle. Nous dormirons au palais.", "To horse. We will sleep in the palace."),
            "start_war = {\n\tcasus_belli = oumma_great_emirate_war\n\ttarget = scope:caliph\n}\nstress_and_fulfillment_impact = { loyal = major_stress_impact_gain }\n",
            30, "ai_value_modifier = { ai_boldness = 0.5 }\nmodifier = { add = 60 max_military_strength > scope:caliph.max_military_strength }\nmodifier = { factor = 0 max_military_strength < scope:caliph.oumma_great_emir_third_strength }"),
           (("Le temps joue pour moi.", "Time is on my side."),
            "add_prestige = minor_prestige_loss\nadd_stress = minor_stress_gain\n", 60),
           (("J'ai parlé trop vite. Qu'on porte mes excuses.", "I spoke too soon. Carry my apologies."),
            "add_prestige = medium_prestige_loss\n" + op_("caliph", "pleased", 20), 20, "ai_value_modifier = { ai_honor = 0.5 }"),
       ], right=("scope:caliph", "dismissal"), theme="war", bg="army_camp",
       trigger="exists = liege\nliege != this\nliege = { oumma_great_emir_caliph_trigger = yes }\nis_available_adult = yes\nNOT = { is_at_war_with = liege }", immediate=CAL)
    ev(12, None, None, None, None, hidden=True,
       trigger="is_alive = yes\nis_imprisoned = no\nexists = liege\nliege != this\nliege = { oumma_great_emir_caliph_trigger = yes }",
       immediate="save_scope_as = new_emir\nliege = { oumma_install_great_emir_effect = { EMIR = scope:new_emir SWING = oumma_great_emir_forced_swing } }\n")
    ev(20, ("Un second maître au palais", "A Second Master in the Palace"),
       ("[great_emir.GetTitledFirstName|U] a baisé le sol devant moi, puis s'est relevé sans attendre mon signe. Les courtisans l'ont vu. Désormais on me saluera, et l'on ira chercher les ordres chez lui.",
        "[great_emir.GetTitledFirstName|U] kissed the ground before me, then rose without waiting for my sign. The courtiers saw it. From now on they will greet me, and seek their orders elsewhere."),
       ("root", "personality_rational"), [
           (("Je lui laisse l'épée. Je garde l'encre et la prière.", "I leave them the sword. I keep the ink and the prayer."),
            "add_piety = medium_piety_gain\nadd_stress = minor_stress_loss\n", 60),
           (("Qu'on surveille chacun de ses pas.", "Have their every step watched."),
            "add_intrigue_lifestyle_xp = 500\n" + DOWN.format("minor"), 40),
       ], right=("scope:great_emir", "personality_bold"), theme="crown", trigger=IS_CAL, immediate=EMIR)
    ev(21, ("L'épée du calife", "The Sword of the Caliph"),
       ("Le calife me tend une robe d'honneur, un sabre et une bannière noire. Il est le commandeur des croyants ; moi, je commande les hommes. Tant que je paierai les soldats, personne n'oubliera la différence.",
        "The caliph hands me a robe of honour, a sabre and a black banner. Theirs is the command of the faithful; mine is the command of men. As long as I pay the soldiers, nobody will forget the difference."),
       ("root", "personality_bold"), [
           (("Je servirai le califat.", "I will serve the caliphate."), op_("caliph", "pleased", 25) + "add_piety = minor_piety_gain\n", 60, "ai_value_modifier = { ai_honor = 1 }"),
           (("Le califat me servira.", "The caliphate will serve me."), "scope:caliph = { " + UP.format("minor").strip() + " }\nadd_prestige = medium_prestige_gain\n" + op_("caliph", "suspicion", -15), 50, "ai_value_modifier = { ai_honor = -1 }"),
       ], right=("scope:caliph", "throne_room_ruler"), theme="crown", trigger=IS_EMIR, immediate=CAL)
    ev(30, ("Choisir un calife", "Choosing a Caliph"),
       ("Mes gardes tiennent les portes. [caliph.GetFirstName] me regarde entrer sans un mot : il a compris. Dans la pièce voisine, son héritier attend, pâle comme la craie.",
        "My guards hold the doors. [caliph.GetFirstName] watches me enter without a word, and understands. In the next room, the heir waits, pale as chalk."),
       ("root", "threatening"), [
           (("Signez l'abdication. Vous vivrez.", "Sign the abdication. You will live."), "oumma_replace_caliph_effect = yes\n", 80),
           (("Pas aujourd'hui. Mais qu'il s'en souvienne.", "Not today. But let this be remembered."),
            "scope:caliph = {\n\tadd_stress = major_stress_gain\n\t" + UP.format("minor").strip() + "\n}\nadd_dread = medium_dread_gain\n", 20, "ai_value_modifier = { ai_compassion = 1 }"),
       ], right=("scope:caliph", "fear"), theme="crown", bg="corridor_night",
       trigger=IS_EMIR, immediate=CAL + "scope:caliph.primary_heir ?= { save_scope_as = heir }\n")
    ev(40, None, None, None, None, hidden=True,
       trigger="is_alive = yes\nis_imprisoned = no\nexists = liege\nliege != this\nliege = {\n\toumma_great_emir_caliph_trigger = yes\n\tNOT = { oumma_has_great_emir_trigger = yes }\n}",
       immediate="save_scope_as = new_emir\nliege = {\n\toumma_install_great_emir_effect = { EMIR = scope:new_emir SWING = oumma_great_emir_forced_swing }\n\tif = {\n\t\tlimit = { has_legitimacy = yes }\n\t\tadd_legitimacy = medium_legitimacy_loss\n\t}\n}\n")

    # Vie du grand émirat, côté calife
    ev(100, ("Les soldes en retard", "Late Wages"),
       ("« Mes hommes n'ont rien reçu depuis trois mois », dit [great_emir.GetFirstName]. « Donnez-moi les impôts d'une province, et vous n'entendrez plus parler d'eux. » Dehors, la troupe frappe ses boucliers.",
        "\"My men have received nothing for three months,\" says [great_emir.GetFirstName]. \"Give me the taxes of a province, and you will hear no more of them.\" Outside, the troops beat their shields."),
       ("root", "worry"), [
           (("Je paie, de ma main, devant eux.", "I pay, with my own hand, in front of them."),
            "remove_short_term_gold = medium_gold_value\n" + DOWN.format("medium"), 50, "modifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
           (("Prenez les impôts de la province.", "Take the taxes of the province."),
            UP.format("medium") + "scope:great_emir = { add_gold = medium_gold_value }\n" + op_("great_emir", "pleased", 20), 50),
           (("Ce sont vos hommes, pas les miens.", "They are your men, not mine."),
            "scope:great_emir = {\n\tadd_character_modifier = { modifier = oumma_great_emir_unpaid_troops_modifier years = 3 }\n}\n" + op_("great_emir", "angry", -30) + "random = {\n\tchance = 30\n\tcapital_county = { add_county_modifier = { modifier = oumma_great_emir_plunder_modifier years = 5 } }\n}\n",
            20, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], right=("scope:great_emir", "personality_cynical"), theme="stewardship", cooldown=8, trigger=IS_CAL, immediate=EMIR)
    ev(101, ("De nouveaux visages à la porte", "New Faces at the Door"),
       ("Ce matin, je ne connais aucun des gardes de mes appartements. Ils s'inclinent, mais c'est le nom de [great_emir.GetFirstName] qui les fait se redresser.",
        "This morning, I know none of the guards at my chambers. They bow, but it is the name of [great_emir.GetFirstName] that makes them stand straight."),
       ("root", "paranoia"), [
           (("Rendez-moi mes hommes, ou je sors à pied jusqu'à la mosquée.", "Give me back my men, or I will walk out to the mosque."),
            "duel = {\n\tskill = diplomacy\n\ttarget = scope:great_emir\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0101.success\n\t\t" + DOWN.format("medium").strip() + "\n\t}\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0101.failure\n\t\tadd_prestige = medium_prestige_loss\n\t\t" + UP.format("minor").strip() + "\n\t\tadd_character_modifier = { modifier = oumma_great_emir_palace_guard_modifier years = 5 }\n\t}\n}\n",
            50, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Qu'ils restent. J'apprendrai leurs noms, et leurs prix.", "Let them stay. I will learn their names, and their prices."),
            "add_character_modifier = { modifier = oumma_great_emir_palace_guard_modifier years = 2 }\nremove_short_term_gold = minor_gold_value\nadd_intrigue_lifestyle_xp = 500\n", 40),
       ], right=("scope:great_emir", "personality_bold"), theme="intrigue", bg="corridor_night", cooldown=12, trigger=IS_CAL, immediate=EMIR)
    L.add("oumma_great_emir.0101.success", "La rue murmure, et il recule", "The street murmurs, and the emir backs down")
    L.add("oumma_great_emir.0101.failure", "Personne n'ouvre la porte", "Nobody opens the door")
    ev(102, ("Une lettre cousue dans une manche", "A Letter Sewn into a Sleeve"),
       ("« Un mot de vous, et mes cavaliers seront aux portes de la ville. » La lettre est de [rival_emir.GetTitledFirstName]. Veut-il me libérer de [great_emir.GetFirstName], ou prendre sa place ?",
        "\"One word from you, and my riders will be at the gates of the city.\" The letter is from [rival_emir.GetTitledFirstName]. To free me from [great_emir.GetFirstName], or to take that very place?"),
       ("root", "scheme"), [
           (("Répondez-lui : qu'il se tienne prêt.", "Answer: be ready."),
            "duel = {\n\tskill = intrigue\n\ttarget = scope:great_emir\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0102.success\n\t\t" + DOWN.format("major").strip() + "\n\t\tscope:rival_emir = { add_opinion = { target = root modifier = pleased_opinion opinion = 25 } }\n\t}\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0102.failure\n\t\t" + UP.format("medium").strip() + "\n\t\tscope:great_emir = {\n\t\t\tadd_opinion = { target = root modifier = angry_opinion opinion = -40 }\n\t\t\ttrigger_event = { id = oumma_great_emir.0111 days = 5 }\n\t\t}\n\t}\n}\n",
            50, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Montrez la lettre à [great_emir.GetFirstName].", "Show the letter to [great_emir.GetFirstName]."),
            op_("great_emir", "grateful", 40) + op_("rival_emir", "angry", -50) + "scope:great_emir = {\n\tprogress_towards_rival_effect = {\n\t\tCHARACTER = scope:rival_emir\n\t\tREASON = rival_accused_cheater\n\t\tOPINION = default_rival_opinion\n\t}\n}\n",
            30),
           (("Au feu. Je n'ai rien lu.", "Into the fire. I read nothing."), "add_stress = minor_stress_gain\n", 30),
       ], theme="intrigue", bg="study", cooldown=10,
       trigger=IS_CAL + "any_powerful_vassal = {\n\tis_adult = yes\n\tis_ai = yes\n\tis_diarch = no\n\toumma_is_muslim_trigger = yes\n}",
       immediate=EMIR + "random_powerful_vassal = {\n\tlimit = {\n\t\tis_adult = yes\n\t\tis_ai = yes\n\t\tis_diarch = no\n\t\toumma_is_muslim_trigger = yes\n\t}\n\tsave_scope_as = rival_emir\n}\n",
       right=("scope:rival_emir", "scheme"))
    L.add("oumma_great_emir.0102.success", "Votre grand émir sent le vent tourner", "Your Great Emir feels the wind turning")
    L.add("oumma_great_emir.0102.failure", "La réponse tombe entre ses mains", "The answer falls into the wrong hands")
    ev(103, ("Un surnom pour l'émir", "A Byname for the Emir"),
       ("[great_emir.GetFirstName] demande un titre d'honneur, un de ces noms en « ad-Dawla » que l'on frappe sur les monnaies. Un nom ne coûte rien. Mais on l'entendra de Cordoue à Samarcande.",
        "[great_emir.GetFirstName] asks for a title of honour, one of those names in \"ad-Dawla\" that are struck on coins. A name costs nothing. But it will be heard from Cordoba to Samarkand."),
       ("root", "thinking"), [
           (("'Adud ad-Dawla, le bras de l'État.", "'Adud al-Dawla, the Arm of the State."), "scope:great_emir = { give_nickname = nick_oumma_adud_ad_dawla }\n" + UP.format("minor") + op_("great_emir", "grateful", 40), 40),
           (("Sayf ad-Dawla, le sabre de l'État.", "Sayf al-Dawla, the Sword of the State."), "scope:great_emir = { give_nickname = nick_oumma_sayf_ad_dawla }\n" + UP.format("minor") + op_("great_emir", "grateful", 40), 40),
           (("Contre un don à mon trésor, alors.", "For a gift to my treasury, then."),
            "scope:great_emir = {\n\tpay_short_term_gold = {\n\t\ttarget = root\n\t\tgold = medium_gold_value\n\t}\n\tgive_nickname = nick_oumma_mu_izz_ad_dawla\n}\n", 40, "", "scope:great_emir = { short_term_gold >= medium_gold_value }"),
           (("Son père lui en a déjà donné un.", "A father already gave this one a name."), op_("great_emir", "insult", -30) + DOWN.format("minor") + LEG.format("miniscule_legitimacy_gain"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], right=("scope:great_emir", "personality_honorable"), theme="crown", cooldown=25,
       trigger=IS_CAL + "diarch = { has_any_nickname = no }", immediate=EMIR)
    ev(104, ("À cheval, un vendredi", "On Horseback, One Friday"),
       ("On me demande de rester au palais, « pour ma sécurité ». Mais c'est vendredi, et la foule attend devant la grande mosquée. Voilà des mois qu'elle n'a pas vu son calife.",
        "I am asked to stay in the palace, \"for my safety\". But it is Friday, and the crowd waits before the great mosque. It has not seen its caliph for months."),
       ("root", "personality_honorable"), [
           (("Sellez mon cheval. J'irai seul.", "Saddle my horse. I will go alone."),
            DOWN.format("medium") + LEG.format("minor_legitimacy_gain") + "add_piety = medium_piety_gain\n" + op_("great_emir", "annoyed", -20), 60, "ai_value_modifier = { ai_boldness = 0.5 }"),
           (("Je prêcherai moi-même, avec le manteau du Prophète.", "I will preach myself, wearing the Prophet's mantle."),
            "duel = {\n\tskill = learning\n\tvalue = decent_skill_rating\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0104.success\n\t\t" + DOWN.format("major").strip() + "\n\t\tadd_piety = major_piety_gain\n\t}\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0104.failure\n\t\t" + UP.format("minor").strip() + "\n\t\tadd_piety = medium_piety_loss\n\t}\n}\n", 40),
           (("Il a raison, la rue est dangereuse.", "They are right, the street is dangerous."), UP.format("minor") + "add_stress = medium_stress_loss\n", 30, "ai_value_modifier = { ai_boldness = -0.5 }"),
       ], right=("scope:great_emir", "disapproval"), theme="faith", bg="temple", cooldown=8, trigger=IS_CAL + "is_travelling = no", immediate=EMIR)
    L.add("oumma_great_emir.0104.success", "La foule pleure et crie votre nom", "The crowd weeps and shouts your name")
    L.add("oumma_great_emir.0104.failure", "Votre voix se brise au milieu du prêche", "Your voice breaks in the middle of the sermon")
    ev(105, ("Les charges à vendre", "Offices for Sale"),
       ("Un juge que je ne connais pas rend la justice en mon nom. Il a payé sa charge à [great_emir.GetFirstName], et il se rembourse sur les plaideurs.",
        "A judge I do not know dispenses justice in my name. The post was bought from [great_emir.GetFirstName], and the litigants pay it back."),
       ("root", "disapproval"), [
           (("Je le révoque. Mon sceau est encore le mien.", "I revoke the post. My seal is still mine."),
            DOWN.format("minor") + LEG.format("minor_legitimacy_gain") + op_("great_emir", "annoyed", -25), 60, "ai_value_modifier = { ai_honor = 1 }"),
           (("Alors je veux la moitié.", "Then I want half."), "add_gold = medium_gold_value\nadd_piety = medium_piety_loss\n" + LEG.format("minor_legitimacy_loss"), 30, "ai_value_modifier = { ai_greed = 1 ai_honor = -1 }"),
           (("Il y a pire que lui.", "There are worse."), UP.format("minor"), 30),
       ], right=("scope:great_emir", "personality_greedy"), theme="stewardship", bg="council_chamber", cooldown=10, trigger=IS_CAL, immediate=EMIR)
    ev(106, ("Le calife reprend les rênes", "The Caliph Takes Back the Reins"),
       ("Depuis des semaines, les officiers viennent me saluer avant d'aller voir [great_emir.GetFirstName]. Ce matin, ils ne sont pas allés le voir du tout.",
        "For weeks, officers have come to greet me before going to see [great_emir.GetFirstName]. This morning, they did not go at all."),
       ("root", "celebrate_sword"), [
           (("Le califat n'a plus besoin de tuteur.", "The caliphate no longer needs a guardian."),
            "end_diarchy = yes\n" + LEG.format("major_legitimacy_gain") + "add_prestige = major_prestige_gain\n" + op_("great_emir", "angry", -40), 80),
           (("Gardez votre titre, et servez-moi.", "Keep your title, and serve me."),
            op_("great_emir", "grateful", 50) + "add_prestige = medium_prestige_gain\n", 30),
       ], right=("scope:great_emir", "shame"), theme="crown", cooldown=15, trigger=IS_CAL + "diarchy_swing <= 15", immediate=EMIR)

    # Côté grand émir
    ev(110, ("La troupe veut son argent", "The Troops Want Their Money"),
       ("Turcs, Daylamites et Kurdes, chacun campe de son côté et tous réclament la même chose. Si je ne paie pas, un autre les paiera.",
        "Turks, Daylamites and Kurds camp apart, and all demand the same thing. If I do not pay, someone else will."),
       ("root", "worry"), [
           (("Ouvrez mes coffres.", "Open my coffers."), "remove_short_term_gold = medium_gold_value\nscope:caliph = { " + UP.format("minor").strip() + " }\n", 50, "modifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
           (("Qu'ils se servent dans la capitale.", "Let them help themselves in the capital."),
            "scope:caliph.capital_county = { add_county_modifier = { modifier = oumma_great_emir_plunder_modifier years = 10 } }\nadd_dread = medium_dread_gain\nadd_piety = major_piety_loss\n" + op_("caliph", "hate", -40) + "stress_and_fulfillment_impact = {\n\tcompassionate = major_stress_impact_gain\n\tjust = medium_stress_impact_gain\n}\n",
            20, "ai_value_modifier = { ai_compassion = -1 }"),
           (("Des promesses, et une revue pour les faire patienter.", "Promises, and a parade to keep them waiting."), "add_character_modifier = { modifier = oumma_great_emir_unpaid_troops_modifier years = 3 }\n", 40),
       ], theme="martial", bg="army_camp", cooldown=8, trigger=IS_EMIR, immediate=CAL)
    ev(111, ("Le calife complote", "The Caliph Is Plotting"),
       ("Mes gardes ont trouvé la lettre dans une corbeille de figues. L'écriture est celle de [caliph.GetFirstName]. Il demande qu'on le débarrasse de moi.",
        "My guards found the letter in a basket of figs. The hand is that of [caliph.GetFirstName]. It asks to be rid of me."),
       ("root", "anger"), [
           (("Plus personne n'entre au palais sans mon accord.", "Nobody enters the palace without my leave."),
            "scope:caliph = {\n\t" + UP.format("major").strip() + "\n\tadd_character_modifier = { modifier = oumma_great_emir_palace_guard_modifier years = 5 }\n}\nadd_piety = medium_piety_loss\n" + op_("caliph", "hate", -40), 50, "ai_value_modifier = { ai_vengefulness = 0.5 }"),
           (("Je lui rapporte la lettre, en silence.", "I bring the letter back, in silence."), "add_hook = { type = weak_blackmail_hook_no_secret target = scope:caliph }\nadd_dread = minor_dread_gain\n", 40, "", "NOT = { has_hook = scope:caliph }"),
           (("À sa place, j'aurais fait pareil.", "I would have done the same."), op_("caliph", "respect", 30) + "stress_and_fulfillment_impact = { forgiving = medium_stress_impact_loss }\n", 20, "ai_value_modifier = { ai_compassion = 1 }"),
       ], right=("scope:caliph", "fear"), theme="intrigue", bg="corridor_night", trigger=IS_EMIR, immediate=CAL)
    ev(112, ("L'hôpital et les canaux", "The Hospital and the Canals"),
       ("On me montre un canal envasé depuis dix ans, un quartier sans eau, et un terrain où l'on pourrait bâtir un hôpital. On se souvient des guerriers le temps d'une chanson. Des bâtisseurs, plus longtemps.",
        "I am shown a canal silted for ten years, a quarter without water, and a plot where a hospital could stand. Warriors are remembered for the length of a song. Builders, for longer."),
       ("root", "personality_content"), [
           (("Bâtissez, et gravez le nom du calife avec le mien.", "Build, and carve the caliph's name beside mine."),
            "remove_short_term_gold = major_gold_value\nscope:caliph.capital_county = { add_county_modifier = { modifier = oumma_great_emir_works_modifier years = 20 } }\nadd_piety = major_piety_gain\n" + op_("caliph", "pleased", 30), 50, "modifier = { factor = 0 short_term_gold < massive_gold_value }", "short_term_gold >= major_gold_value"),
           (("Bâtissez, et ne gravez que le mien.", "Build, and carve only mine."),
            "remove_short_term_gold = major_gold_value\nscope:caliph.capital_county = { add_county_modifier = { modifier = oumma_great_emir_works_modifier years = 20 } }\nadd_prestige = major_prestige_gain\nscope:caliph = { " + UP.format("medium").strip() + " }\n", 30, "modifier = { factor = 0 short_term_gold < massive_gold_value }", "short_term_gold >= major_gold_value"),
           (("L'argent ira aux soldats.", "The money goes to the soldiers."), "add_martial_lifestyle_xp = 500\n", 50),
       ], theme="stewardship", bg="market", cooldown=20, trigger=IS_EMIR, immediate=CAL)
    ev(113, ("Émeute entre deux quartiers", "Riot between Two Quarters"),
       ("Une procession, une insulte, une pierre. Au matin, deux quartiers de la capitale se battent à coups de bâton et de torches. Le calife est leur imam ; mais c'est moi qu'on vient chercher.",
        "A procession, an insult, a stone. By morning, two quarters of the capital fight with sticks and torches. The caliph is their imam; but it is me they come to fetch."),
       ("root", "marshal"), [
           (("La cavalerie, au milieu. On ne frappe que ceux qui frappent.", "Cavalry in the middle. Strike only those who strike."),
            "duel = {\n\tskill = martial\n\tvalue = decent_skill_rating\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0113.success\n\t\tadd_prestige = medium_prestige_gain\n\t\tscope:caliph = { " + UP.format("minor").strip() + " }\n\t}\n\t50 = {\n\t\tcompare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }\n\t\tdesc = oumma_great_emir.0113.failure\n\t\tadd_prestige = medium_prestige_loss\n\t\tscope:caliph.capital_county = { change_county_control = -20 }\n\t}\n}\n", 60),
           (("Que le calife leur parle. C'est son métier.", "Let the caliph speak to them. It is the caliph's trade."),
            "scope:caliph = {\n\t" + DOWN.format("medium").strip() + "\n\tadd_piety = medium_piety_gain\n}\n" + op_("caliph", "pleased", 20), 40),
       ], right=("scope:caliph", "personality_honorable"), theme="realm", bg="market", cooldown=12, trigger=IS_EMIR, immediate=CAL)
    L.add("oumma_great_emir.0113.success", "Le calme revient avant la nuit", "Calm returns before nightfall")
    L.add("oumma_great_emir.0113.failure", "Les deux quartiers se retournent contre vos cavaliers", "Both quarters turn on your riders")

    put("events/oumma_great_emir_events.txt", f"namespace = {NS}\n\n" + "".join(EV))
    put("common/on_action/oumma_great_emir_on_actions.txt", """
# Greffés sur les on_actions du jeu : la racine est le calife.
on_entered_diarchy = { on_actions = { oumma_great_emirate_start } }
on_left_diarchy = { on_actions = { oumma_great_emirate_end } }

oumma_great_emirate_end = {
	trigger = { has_variable = oumma_great_emirate_active }
	effect = {
		remove_variable = oumma_great_emirate_active
		if = {
			limit = { oumma_test_log_on_trigger = yes }
			error_log = "OUMMA|v=0.11.0|event=great_emirate_end|who=[THIS.Char.GetLogName]"
			oumma_log_date_effect = yes
			debug_log_scopes = yes
		}
	}
}

oumma_great_emirate_start = {
	trigger = { oumma_has_great_emir_trigger = yes }
	effect = {
		set_variable = oumma_great_emirate_active
		diarch = {
			if = {
				limit = { oumma_test_log_on_trigger = yes }
				error_log = "OUMMA|v=0.11.0|event=great_emirate_emir|who=[THIS.Char.GetLogName]"
			}
		}
		if = {
			limit = { oumma_test_log_on_trigger = yes }
			error_log = "OUMMA|v=0.11.0|event=great_emirate_start|who=[THIS.Char.GetLogName]"
			oumma_log_date_effect = yes
			debug_log_scopes = yes
		}
		oumma_great_emirate_next_pulse_effect = yes
	}
}

# Trace des essais seulement : pourquoi un calife n'a pas de grand émir.
yearly_playable_pulse = { on_actions = { oumma_great_emirate_trace } }

oumma_great_emirate_trace = {
	trigger = {
		oumma_test_log_on_trigger = yes
		oumma_great_emir_caliph_trigger = yes
		NOT = { oumma_has_great_emir_trigger = yes }
	}
	effect = {
		if = {
			limit = {
				any_vassal = {
					oumma_great_emir_candidate_trigger = yes
					oumma_great_emir_can_serve_trigger = yes
					max_military_strength >= root.oumma_great_emir_third_strength
				}
			}
			random_vassal = {
				limit = {
					oumma_great_emir_candidate_trigger = yes
					oumma_great_emir_can_serve_trigger = yes
					max_military_strength >= root.oumma_great_emir_third_strength
				}
				save_scope_as = trace_emir
			}
			if = {
				limit = { oumma_great_emir_weak_caliph_trigger = { EMIR = scope:trace_emir } }
				error_log = "OUMMA|v=0.11.0|event=great_emirate_absent|reason=nobody_asked"
			}
			else = { error_log = "OUMMA|v=0.11.0|event=great_emirate_absent|reason=caliph_not_weak" }
		}
		else = { error_log = "OUMMA|v=0.11.0|event=great_emirate_absent|reason=no_strong_emir" }
		oumma_log_date_effect = yes
		debug_log_scopes = yes
	}
}

# Se relance de lui-même tant que le grand émirat dure, comme cycle_vizierate_politicking_events_on_action.
oumma_great_emirate_pulse = {
	trigger = {
		oumma_has_great_emir_trigger = yes
		has_variable = oumma_great_emirate_pulse_id
		var:oumma_great_emirate_pulse_id = scope:oumma_pulse_id
	}
	effect = {
		if = {
			limit = {
				NOT = { is_at_war_with = diarch }
				diarch = { is_imprisoned = no }
			}
			random_list = {
				50 = { trigger_event = { on_action = oumma_great_emirate_caliph_events } }
				50 = {
					diarch = { trigger_event = { on_action = oumma_great_emirate_emir_events } }
				}
			}
		}
		oumma_great_emirate_next_pulse_effect = yes
	}
}

oumma_great_emirate_caliph_events = {
	random_events = {
		50 = 0
		100 = oumma_great_emir.0100
		100 = oumma_great_emir.0101
		100 = oumma_great_emir.0102
		60 = oumma_great_emir.0103
		100 = oumma_great_emir.0104
		100 = oumma_great_emir.0105
		500 = oumma_great_emir.0106
	}
}

oumma_great_emirate_emir_events = {
	random_events = {
		50 = 0
		100 = oumma_great_emir.0110
		60 = oumma_great_emir.0112
		100 = oumma_great_emir.0113
	}
}
""")


def pulse():
    # Un seul cycle à la fois : le numéro change à chaque nouveau grand émir.
    p = MOD / "common/scripted_effects/oumma_great_emir_effects.txt"
    p.write_text(p.read_text(encoding="utf-8") + """
# scope = calife. Prochain rendez-vous du grand émirat ; un ancien rendez-vous encore en file ne compte plus.
oumma_great_emirate_next_pulse_effect = {
	if = {
		limit = { has_variable = oumma_great_emirate_pulse_id }
		change_variable = { name = oumma_great_emirate_pulse_id add = 1 }
	}
	else = { set_variable = { name = oumma_great_emirate_pulse_id value = 1 } }
	save_scope_value_as = {
		name = oumma_pulse_id
		value = var:oumma_great_emirate_pulse_id
	}
	trigger_event = {
		on_action = oumma_great_emirate_pulse
		months = { 9 18 }
	}
}
""", encoding="utf-8")


def nicknames():
    put("common/nicknames/oumma_nicknames.txt", "\nnick_oumma_adud_ad_dawla = {}\nnick_oumma_sayf_ad_dawla = {}\nnick_oumma_mu_izz_ad_dawla = {}\n")
    L.add("nick_oumma_adud_ad_dawla", "'Adud ad-Dawla", "'Adud al-Dawla")
    L.add("nick_oumma_sayf_ad_dawla", "Sayf ad-Dawla", "Sayf al-Dawla")
    L.add("nick_oumma_mu_izz_ad_dawla", "Mu'izz ad-Dawla", "Mu'izz al-Dawla")


def main():
    diarchy()
    scripts()
    interactions()
    war()
    events()
    pulse()
    nicknames()
    write_loc(L, "oumma_great_emir")
    print("grand émirat écrit :", sum("type = character_event" in e for e in EV), "évènements,", len(L.rows), "textes")


if __name__ == "__main__":
    main()
