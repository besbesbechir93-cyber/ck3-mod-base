"""Version 0.8.0 : cinq vraies activités du jeu (sans DLC) pour le monde musulman.

Conception : document « Oumma 0.8 — six activités islamiques » (https://claude.ai/artifact/FNgwHjdBCn3w1qVzzM6rY4).

- activity_oumma_majlis      : majlis al-ʿilm ; option « grand majlis du calife » (remplace 3 décisions avec la furusiyya)
- activity_oumma_furusiyya   : épreuve de furusiyya
- activity_oumma_sulh        : conseil de réconciliation entre musulmans en guerre (remplace l'arbitrage)
- activity_oumma_khutba      : khutba du vendredi, le nom prononcé change la légitimité du calife
- activity_oumma_hajj_caravan: caravane du hajj vers La Mecque, avec invités (remplace la décision)

Modèle : le rituel des sorcières (activity_witch_ritual), seul type vanilla complet sans DLC.
Les examens réutilisent la chaîne d'événements oumma_exam (tools/gen/v06/gen_v06_b.py) : les candidats
sont les invités qui ont choisi l'intention « Passer l'examen ».
Les icônes (activité, en-tête, phases, catégories d'options) sont dessinées par tools/gfx/make_activity_icons.py.

    python3 tools/gen/v08/gen_v08.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v06"))
from loc import Loc, write_loc  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
V = "0.8.4"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v08/gen_v08.py : ne pas modifier à la main.\n"
NS = "oumma_act"
L = Loc()
OUT = {}

ATYPES = "common/activities/activity_types/oumma_v08_activities.txt"
INTENTS = "common/activities/intents/oumma_v08_intents.txt"
PULSES = "common/activities/pulse_actions/oumma_v08_pulse_actions.txt"
RULES = "common/activities/guest_invite_rules/oumma_v08_invite_rules.txt"
EVENTS = "events/oumma_v08_activity_events.txt"


def put(rel, text):
    OUT.setdefault(rel, []).append(text)


def log(event):
    return ('if = { limit = { oumma_test_log_on_trigger = yes } debug_log = "OUMMA|v=%s|event=%s" debug_log_scopes = yes }'
            % (V, event))


###############################################################################
# Morceaux communs
###############################################################################

IS_SHOWN = """		highest_held_title_tier > tier_barony
		is_playable_character = yes
		oumma_is_muslim_trigger = yes
		ai_activity_war_check = yes
"""

INVALIDATED = """	on_invalidated = {
		invalidation_incapable_effect = yes
		invalidation_unlanded_effect = yes
		invalidation_imprisoned_effect = yes
		invalidation_host_isolated_effect = yes
	}
	on_host_death = {
		invalidation_host_death_effect = yes
	}
"""

IS_VALID = """	is_valid = {
		scope:host = {
			is_playable_character = yes
			is_physically_able_adult = yes
		}
	}
"""

AI_TIERS = """	ai_check_interval_by_tier = {
		barony = 0
		county = %d
		duchy = %d
		kingdom = %d
		empire = %d
		hegemony = %d
	}
"""

WINDOW_CHARACTERS = """	window_characters = {
		host = {
			camera = camera_event_center
			effect = {
				if = {
					limit = { scope:host.location = scope:activity.activity_location }
					scope:host = { add_to_list = characters }
				}
			}
			scripted_animation = {
				animation = %(host_anim)s
			}
		}
		travel_host = {
			camera = camera_event_center
			effect = {
				if = {
					limit = { NOT = { scope:host.location = scope:activity.activity_location } }
					scope:host = { add_to_list = characters }
				}
			}
			scripted_animation = horse_camel_activity_travel_animation
		}
		guest = {
			camera = camera_event_center
			effect = {
				every_attending_character = {
					limit = {
						this != scope:host
						location = scope:activity.activity_location
					}
					add_to_list = characters
				}
			}
			scripted_animation = {
				animation = %(guest_anim)s
			}
		}
	}
"""

MAP_ENTITY = """	map_entity = {
		trigger = {
			activity_location.culture = {
				has_graphical_india_culture_group_trigger = yes
			}
		}
		reference = "building_indian_feast_01_entity"
	}
	map_entity = "building_mena_feast_01_entity"
"""


def background(texture, env, amb):
    return """	background = {
		texture = "gfx/interface/illustrations/event_scenes/%s.dds"
		environment = "%s"
		ambience = "%s"
	}
""" % (texture, env, amb)


def cost_block(kind, value):
    return """	cost = {
		%s = {
			add = {
				value = %s
				desc = hunt_base_cost
			}
		}
	}
	ui_predicted_cost = {
		%s = %s
	}
""" % (kind, value, kind, value)


def act_loc(key, fr, en):
    """fr/en = dict(name, desc, dest, sel, host, guest, cost, travel)."""
    a = "activity_" + key
    L.add(a, fr["name"], en["name"])
    L.add(a + "_name", "%s de [ACTIVITY.GetHost.GetShortUINameNoTooltip]" % fr["name"],
          "[ACTIVITY.GetHost.GetNamePossessiveOrMy|U] %s" % en["name"])
    L.add(a + "_owner", "Hôte", "Host")
    L.add(a + "_desc", fr["desc"], en["desc"])
    L.add(a + "_destination_selection", fr["dest"], en["dest"])
    L.add(a + "_selection_tooltip", fr["sel"], en["sel"])
    L.add(a + "_host_desc", fr["host"], en["host"])
    L.add(a + "_guest_desc", fr["guest"], en["guest"])
    L.add(a + "_guest_help_text", "$%s_desc$" % a, "$%s_desc$" % a)
    L.add(a + "_conclusion_desc", "L'activité « %s » est terminée." % fr["name"],
          "The [GetActivityType( '%s' ).GetName] has concluded" % a)
    L.add(a + "_predicted_cost", fr["cost"], en["cost"])
    L.add(a + "_host_an_a", "$host_activity_a$", "$host_activity_a$")
    L.add("TRAVEL_NAME_FOR_" + a, fr["travel"], en["travel"])


def intent(key, body, fr, en, icon):
    put(INTENTS, "%s = {\n\ticon = %s\n\tauto_complete = yes\n%s}\n\n" % (key, icon, body))
    L.add(key, fr[0], en[0])
    L.add(key + "_desc", fr[1], en[1])


def phase_loc(key, fr, en):
    L.add(key, fr[0], en[0])
    L.add(key + "_desc", fr[1], en[1])


def option_loc(key, fr, en):
    L.add(key, fr[0], en[0])
    if len(fr) > 1:
        L.add(key + "_desc", fr[1], en[1])


def pulse(key, valid, effect, fr, en, icon):
    put(PULSES, """%s = {
	icon = %s
	is_valid = {
		is_current_phase_active = yes
%s	}
	weight = { value = 1 }
	effect = {
%s	}
}

""" % (key, icon, valid, effect))
    L.add(key + "_title", fr, en)


def rule(key, effect, fr, en):
    put(RULES, "%s = {\n\teffect = {\n%s\t}\n}\n\n" % (key, effect))
    L.add(key, fr, en)


def opinion(key, value, years, fr, en):
    put("common/opinion_modifiers/oumma_v08_opinions.txt",
        "%s = {\n\topinion = %d\n\tyears = %d\n\tdecaying = yes\n}\n\n" % (key, value, years))
    L.add(key, fr, en)


def modifier(key, body, fr, en):
    put("common/modifiers/oumma_v08_modifiers.txt", "%s = {\n%s}\n\n" % (key, body))
    L.add(key, fr[0], en[0])
    L.add(key + "_desc", fr[1], en[1])


###############################################################################
# Règles d'invitation, opinions, intentions partagées
###############################################################################

def shared():
    rule("activity_invite_rule_oumma_students", """		every_courtier = {
			limit = {
				oumma_v06_exam_base_candidate_trigger = yes
				bannable_serving_diarch_trigger = no
			}
			add_to_list = characters
		}
		every_vassal = {
			limit = { highest_held_title_tier >= tier_county }
			every_courtier = {
				limit = { oumma_v06_exam_base_candidate_trigger = yes }
				add_to_list = characters
			}
		}
		every_vassal = {
			limit = {
				oumma_caliphal_in_service_trigger = yes
				oumma_v06_exam_base_candidate_trigger = yes
			}
			add_to_list = characters
		}
""", "Étudiants et jeunes cavaliers", "Students and Young Riders")
    rule("activity_invite_rule_oumma_scholars", """		every_courtier_or_guest = {
			limit = {
				oumma_is_muslim_trigger = yes
				is_adult = yes
				OR = {
					learning >= 12
					oumma_v06_has_ijaza_trigger = yes
					has_trait = oumma_hafiz
				}
				bannable_serving_diarch_trigger = no
			}
			add_to_list = characters
		}
""", "Savants", "Scholars")
    rule("activity_invite_rule_oumma_muslim_vassals", """		every_vassal = {
			limit = {
				oumma_is_muslim_trigger = yes
				trigger_if = {
					limit = { root = { is_ai = yes } }
					highest_held_title_tier >= tier_county
				}
			}
			add_to_list = characters
		}
""", "Vassaux musulmans", "Muslim Vassals")
    rule("activity_invite_rule_oumma_belligerents", """		every_ruler = {
			limit = {
				this != root
				oumma_v08_muslim_war_leader_trigger = yes
				in_diplomatic_range = root
			}
			add_to_list = characters
			# 0.8.4 : son envoyé (chancelier, sinon héritier, sinon conjoint) est invité aussi
			if = {
				limit = { cp:councillor_chancellor ?= { oumma_v08_sulh_envoy_ok_trigger = yes } }
				cp:councillor_chancellor = { add_to_list = characters }
			}
			else_if = {
				limit = { primary_heir ?= { oumma_v08_sulh_envoy_ok_trigger = yes } }
				primary_heir = { add_to_list = characters }
			}
			else_if = {
				limit = { any_spouse = { oumma_v08_sulh_envoy_ok_trigger = yes } }
				random_spouse = {
					limit = { oumma_v08_sulh_envoy_ok_trigger = yes }
					add_to_list = characters
				}
			}
		}
""", "Chefs des guerres entre musulmans et leurs envoyés", "Leaders of Wars between Muslims and Their Envoys")
    rule("activity_invite_rule_oumma_pilgrims", """		every_courtier = {
			limit = {
				oumma_is_muslim_trigger = yes
				is_adult = yes
				NOT = { has_trait = hajjaj }
				bannable_serving_diarch_trigger = no
			}
			add_to_list = characters
		}
		every_vassal = {
			limit = {
				oumma_is_muslim_trigger = yes
				NOT = { has_trait = hajjaj }
				highest_held_title_tier >= tier_county
			}
			add_to_list = characters
		}
""", "Pèlerins qui n'ont pas fait le hajj", "Pilgrims Who Have Not Made the Hajj")

    put("common/scripted_triggers/oumma_v08_triggers.txt", """
# Chef (attaquant ou défenseur principal) d'une guerre contre un autre souverain musulman (scope = personnage)
oumma_v08_muslim_war_leader_trigger = {
	is_at_war = yes
	oumma_is_muslim_trigger = yes
	any_character_war = {
		OR = {
			AND = {
				primary_attacker = prev
				primary_defender = { oumma_is_muslim_trigger = yes }
			}
			AND = {
				primary_defender = prev
				primary_attacker = { oumma_is_muslim_trigger = yes }
			}
		}
	}
}

# 0.8.4 : personnage qui peut servir d'envoyé au conseil (scope = personnage)
oumma_v08_sulh_envoy_ok_trigger = {
	is_adult = yes
	oumma_is_muslim_trigger = yes
	is_available_adult = yes
}

# 0.8.4 : chef de guerre présent au conseil, en personne ou par son envoyé (scope = chef ; scope:activity)
oumma_v08_sulh_represented_trigger = {
	OR = {
		is_participant_in_activity = scope:activity
		cp:councillor_chancellor ?= { is_participant_in_activity = scope:activity }
		primary_heir ?= { is_participant_in_activity = scope:activity }
		any_spouse = { is_participant_in_activity = scope:activity }
	}
}

# Envoyé d'un chef de guerre musulman (scope = personnage)
oumma_v08_sulh_envoy_trigger = {
	OR = {
		AND = {
			exists = liege
			liege = { oumma_v08_muslim_war_leader_trigger = yes }
			liege.cp:councillor_chancellor ?= this
		}
		any_parent = { oumma_v08_muslim_war_leader_trigger = yes primary_heir ?= prev }
		any_spouse = { oumma_v08_muslim_war_leader_trigger = yes }
	}
}

# Guerre entre deux musulmans dont les deux camps sont représentés au conseil (scope = guerre)
oumma_v08_war_both_present_trigger = {
	primary_attacker = {
		oumma_is_muslim_trigger = yes
		oumma_v08_sulh_represented_trigger = yes
	}
	primary_defender = {
		oumma_is_muslim_trigger = yes
		oumma_v08_sulh_represented_trigger = yes
	}
}

# Province avec un quartier donné, dans le domaine de l'hôte (scope = province)
oumma_v08_host_district_province_trigger = {
	province_owner ?= scope:host
	province_has_district = $DISTRICT$
}
""")

    opinion("oumma_v08_attended_majlis_opinion", 10, 5, "A assisté à mon majlis", "Attended My Majlis")
    opinion("oumma_v08_attended_furusiyya_opinion", 10, 5, "A assisté à ma furusiyya", "Attended My Furusiyya")
    opinion("oumma_v08_heard_khutba_opinion", 10, 3, "A écouté ma khutba", "Heard My Khutba")
    opinion("oumma_v08_hajj_companion_opinion", 20, 10, "Compagnon de hajj", "Hajj Companion")
    opinion("oumma_v08_made_peace_opinion", 15, 10, "M'a réconcilié", "Reconciled Me")
    opinion("oumma_v08_failed_peace_opinion", -10, 5, "Arbitrage manqué", "Failed Arbitration")

    modifier("oumma_v08_khutba_county_modifier", "\ticon = county_modifier_opinion_positive\n\tpopular_opinion_add = 5\n",
             ("Khutba du vendredi", "La foule a entendu la khutba de son seigneur à la grande mosquée."),
             ("Friday Khutba", "The crowd heard their lord's khutba at the great mosque."))
    modifier("oumma_v08_khutba_waqf_county_modifier", "\ticon = county_modifier_opinion_positive\n\tpopular_opinion_add = 10\n\tmonthly_control_change_when_below_baseline_add = 0.2\n",
             ("Khutba de la grande mosquée", "La khutba a été prononcée dans une grande mosquée financée par un waqf : toute la ville est venue."),
             ("Great Mosque Khutba", "The khutba was given in a great mosque funded by a waqf: the whole city came."))

    # Intentions de l'hôte et des invités
    intent("oumma_examiner_intent", """	ai_will_do = { value = 60 }
	scripted_animation = { animation = personality_rational }
""", ("Examiner avec rigueur", "Vous interrogez vous-même les candidats : chaque épreuve leur donne 1 point de plus."),
        ("Examine Rigorously", "You question the candidates yourself: each trial gives them 1 more point."), "intent_knowledge")
    intent("oumma_exam_candidate_intent", """	is_valid = {
		oumma_v06_exam_base_candidate_trigger = yes
	}
	ai_will_do = { value = 100 }
	scripted_animation = { animation = thinking }
""", ("Passer l'examen", "Se présenter devant les maîtres pour passer les trois épreuves et gagner un diplôme."),
        ("Sit the Examination", "Stand before the masters, take the three trials and earn a diploma."), "intent_study_hard")
    intent("oumma_exam_audience_intent", """	ai_will_do = { value = 30 }
	scripted_animation = { animation = admiration }
""", ("Écouter les maîtres", "Assister aux épreuves : expérience et piété, et l'estime de l'hôte."),
        ("Listen to the Masters", "Watch the trials: experience and piety, and the host's esteem."), "intent_curiosity")
    intent("oumma_seek_peace_intent", """	ai_will_do = {
		value = 50
		if = { limit = { has_trait = calm } add = 30 }
		if = { limit = { has_trait = forgiving } add = 30 }
	}
	scripted_animation = { animation = personality_honorable }
""", ("Chercher la paix", "Venir au conseil prêt à faire la paix : les chances de réconciliation augmentent."),
        ("Seek Peace", "Come to the council ready for peace: the chances of reconciliation rise."), "intent_diplomacy")
    intent("oumma_demand_terms_intent", """	ai_will_do = {
		value = 30
		if = { limit = { has_trait = arrogant } add = 40 }
		if = { limit = { has_trait = wrathful } add = 30 }
	}
	scripted_animation = { animation = anger }
""", ("Exiger des conditions", "Venir pour exiger réparation : les chances de paix baissent, mais une paix vous rapporte du prestige."),
        ("Demand Terms", "Come to demand redress: the chances of peace drop, but a peace earns you prestige."), "intent_influence")
    intent("oumma_listen_khutba_intent", """	ai_will_do = { value = 50 }
	scripted_animation = { animation = admiration }
""", ("Écouter pieusement", "Prier avec la communauté : piété et moins de stress."),
        ("Listen Piously", "Pray with the community: piety and less stress."), "pious_intent")
    intent("oumma_preach_intent", """	ai_will_do = { value = 50 }
	scripted_animation = { animation = personality_zealous }
""", ("Prêcher soi-même", "Vous montez au minbar : plus de piété et de faveur des oulémas."),
        ("Preach in Person", "You climb the minbar yourself: more piety and ulema favour."), "spiritual_intent")
    intent("oumma_pilgrim_intent", """	ai_will_do = { value = 50 }
	scripted_animation = { animation = admiration }
""", ("Accomplir le hajj", "Faire le pèlerinage avec la caravane : le trait de hajji et de la piété."),
        ("Perform the Hajj", "Make the pilgrimage with the caravan: the hajji trait and piety."), "pious_intent")
    intent("oumma_caravan_leader_intent", """	ai_will_do = { value = 50 }
	scripted_animation = { animation = personality_honorable }
""", ("Conduire la caravane", "Protéger et nourrir les pèlerins : prestige et gratitude du maître de La Mecque."),
        ("Lead the Caravan", "Protect and feed the pilgrims: prestige and the gratitude of Mecca's master."), "overseer_intent")


###############################################################################
# Examens : majlis al-ʿilm et furusiyya
###############################################################################

def exam_activity(key, track, district, first_event, scale_cat, opts, phase, anim, bg, cool, gold, fr, en):
    cand_rule = "activity_invite_rule_oumma_students"
    third = "activity_invite_rule_oumma_scholars" if track == "ilm" else "activity_invite_rule_knights"
    put(ATYPES, """activity_%(key)s = {
	is_shown = {
%(shown)s	}
	can_start_showing_failures_only = {
		NOT = { is_activity_type_on_cooldown = activity_%(key)s }
		is_available_adult = yes # 0.8.2 : pas en voyage, comme le Vanilla
	}
%(valid)s%(inval)s	wait_time_before_start = { months = 2 }
	max_guest_arrival_delay_time = { months = 4 }

	options = {
		%(cat)s = {
%(opts)s		}
	}

	phases = {
		%(phase)s = {
			is_predefined = yes
			on_phase_active = {
				if = {
					limit = { this = scope:host }
					scope:activity = { progress_activity_phase_after = { weeks = 3 } }
					trigger_event = { id = oumma_exam.%(first)04d days = 1 }
					%(log)s
				}
			}
		}
	}

	ai_will_do = {
		value = 20
		if = { limit = { any_courtier = { oumma_v06_exam_base_candidate_trigger = yes } } add = 20 }
		if = { limit = { any_vassal = { oumma_caliphal_in_service_trigger = yes oumma_v06_exam_base_candidate_trigger = yes } } add = 20 }
		if = { limit = { NOT = { can_make_expensive_purchase_trigger = { PRICE = %(gold)d } } } add = -50 }
		add = activity_general_ai_will_do_value
	}
%(tiers)s
	ai_will_select_province = {
		value = 10
		if = {
			limit = { province_has_district = %(district)s }
			add = { value = 40 desc = activity_%(key)s_province_district_desc }
		}
	}
	is_location_valid = {
		custom_tooltip = {
			text = oumma_v08_location_capital_or_district_tt
			OR = {
				this = scope:host.capital_province
				oumma_v08_host_district_province_trigger = { DISTRICT = %(district)s }
			}
		}
	}
	province_description = {
		first_valid = {
			triggered_desc = {
				trigger = { province_has_district = %(district)s }
				desc = activity_%(key)s_province_district_desc
			}
			triggered_desc = {
				trigger = { this = scope:host.capital_province }
				desc = activity_%(key)s_province_capital_desc
			}
		}
	}
	province_filter = domain
	ai_province_filter = capital
	max_province_icons = 5
%(cost)s	cooldown = { years = %(cool)d }

	pulse_actions = {
		entries = { %(pulses)s }
		chance_of_no_event = 40
	}

	max_guests = 25
	guest_invite_rules = {
		defaults = {
			1 = %(cand_rule)s
			2 = %(third)s
		}
		rules = {
			3 = activity_invite_rule_oumma_muslim_vassals
			4 = activity_invite_rule_friends
			5 = activity_invite_rule_close_family
		}
	}
	can_be_activity_guest = {
		oumma_is_muslim_trigger = yes
		age >= 14
		is_available = yes
		in_diplomatic_range = scope:host
	}

	host_intents = {
		intents = { oumma_examiner_intent reduce_stress_intent }
		default = oumma_examiner_intent
	}
	guest_intents = {
		intents = { oumma_exam_candidate_intent oumma_exam_audience_intent reduce_stress_intent }
		default = oumma_exam_audience_intent
	}
	guest_join_chance = {
		base = 15
		base_activity_modifier = yes
		activity_guest_shared_ai_accept_modifier = yes
		modifier = { add = 40 is_courtier_of = scope:host }
	}

	on_complete = {
		if = {
			limit = { this = scope:host }
			add_prestige = 25
			%(log_done)s
		}
		else_if = {
			limit = { has_activity_intent = oumma_exam_audience_intent }
			%(audience)s
			add_opinion = { target = scope:host modifier = %(op)s }%(l05)s
		}
	}

%(map)s	header_background = "gfx/interface/illustrations/activity_header_backgrounds/%(header)s.dds"
%(bg)s%(window)s}

""" % dict(key=key, shown=IS_SHOWN,
           valid=IS_VALID, inval=INVALIDATED, cat=scale_cat, opts=opts, phase=phase, first=first_event,
           log=log(key[6:] + "_start"), log_done=log(key[6:] + "_done"), gold=gold, tiers=AI_TIERS % (120, 96, 72, 60, 60),
           district=district, cost=cost_block("gold", gold), cool=cool,
           pulses=" ".join(p for p in (fr["pulses"])), cand_rule=cand_rule, third=third,
           audience=("add_piety = 25\n\t\t\tadd_learning_lifestyle_xp = 100" if track == "ilm"
                     else "add_prestige = 25\n\t\t\tadd_martial_lifestyle_xp = 100"),
           op="oumma_v08_attended_majlis_opinion" if track == "ilm" else "oumma_v08_attended_furusiyya_opinion",
           l05=("\n\t\t\toumma_l05_majlis_guest_effect = yes # L05 : auditeur venu d'un autre front" if track == "ilm" else ""),
           map=MAP_ENTITY, header=fr["header"], bg=bg,
           window=WINDOW_CHARACTERS % dict(host_anim=anim[0], guest_anim=anim[1])))
    a = "activity_" + key
    L.add(a + "_province_district_desc", fr["prov_district"], en["prov_district"])
    L.add(a + "_province_capital_desc", "C'est votre [capital|E]", "This is your [capital|E]")


def exams():
    madrasa_opts = """			oumma_majlis_modest = {
				default = yes
			}
			oumma_majlis_grand = {
				is_shown = { oumma_is_caliph_trigger = yes }
				is_valid = {
					custom_tooltip = {
						text = oumma_majlis_grand_needs_madrasa_tt
						any_directly_owned_province = {
							province_has_district = oumma_madrasa_district
							has_building_or_higher = pb_oumma_madrasa_03
						}
					}
				}
				cost = {
					gold = {
						add = { value = 100 desc = oumma_majlis_grand }
					}
				}
				on_start = {
					scope:host = { set_variable = { name = oumma_exam_grand value = yes } }
				}
				ai_will_do = { value = 50 }
			}
"""
    exam_activity(
        "oumma_majlis", "ilm", "oumma_madrasa_district", 1, "oumma_majlis_scale", madrasa_opts, "oumma_majlis_phase",
        ("happy_teacher", "reading"),
        background("bp2_university_mena", "environment_bp2_university_mena", "event:/SFX/Events/Backgrounds/meetingchamber_western"),
        3, 50,
        dict(header="activity_local_examination", pulses=["oumma_apa_recitation", "oumma_apa_dispute"],
             prov_district="Un quartier des madrasas s'élève ici"),
        dict(prov_district="A Madrasa Quarter stands here"))
    act_loc("oumma_majlis",
            dict(name="Majlis al-ʿilm",
                 desc="Les maîtres de la madrasa interrogent les étudiants venus de toute la région. Les meilleurs reçoivent une ijâza qui les autorise à enseigner.",
                 dest="Un majlis se tient dans votre [capital|E] ou dans une province de votre domaine qui a un quartier des madrasas.",
                 sel="Ouvrir la madrasa aux candidats\n\nRécompenses attendues :\n$BULLET_WITH_TAB$Diplômes (ijâza) pour les candidats : Talib, Faqih, Mujtahid, Hafiz\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] et autorité sur le front",
                 host="$BULLET_WITH_TAB$Les invités qui choisissent « Passer l'examen » affrontent trois épreuves : récitation, droit, débat\n$BULLET_WITH_TAB$Chaque diplômé vous rapporte du [prestige|E]",
                 guest="$BULLET_WITH_TAB$Les candidats peuvent gagner une ijâza\n$BULLET_WITH_TAB$Les auditeurs gagnent de la [piety|E] et de l'expérience d'érudition",
                 cost="Le coût d'un majlis est fixe ; le grand majlis du calife coûte plus cher.",
                 travel="Voyage vers le majlis"),
            dict(name="Majlis al-'Ilm",
                 desc="The masters of the madrasa examine students who come from the whole region. The best receive an ijaza that allows them to teach.",
                 dest="A majlis is held in your [capital|E] or in a province of your domain with a Madrasa Quarter.",
                 sel="Open the madrasa to candidates\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$Diplomas (ijaza) for the candidates: Talib, Faqih, Mujtahid, Hafiz\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] and authority on your front",
                 host="$BULLET_WITH_TAB$Guests who choose \"Sit the Examination\" face three trials: recitation, law, debate\n$BULLET_WITH_TAB$Each graduate earns you [prestige|E]",
                 guest="$BULLET_WITH_TAB$Candidates may earn an ijaza\n$BULLET_WITH_TAB$Listeners gain [piety|E] and learning experience",
                 cost="A majlis has a fixed cost; the Caliph's Grand Majlis costs more.",
                 travel="Travel to the Majlis"))
    option_loc("oumma_majlis_scale", ("Ampleur du majlis",), ("Scale of the Majlis",))
    option_loc("oumma_majlis_modest", ("Majlis ordinaire", "$EFFECT_LIST_BULLET$ Jusqu'à 5 candidats"),
               ("Ordinary Majlis", "$EFFECT_LIST_BULLET$ Up to 5 candidates"))
    option_loc("oumma_majlis_grand", ("Grand majlis du calife",
                                      "$EFFECT_LIST_BULLET$ Jusqu'à 10 candidats\n$EFFECT_LIST_BULLET$ [prestige|E] et autorité gagnés doublés\n\n#weak Le calife convoque les savants de tout le monde musulman dans sa grande madrasa.#!"),
               ("The Caliph's Grand Majlis",
                "$EFFECT_LIST_BULLET$ Up to 10 candidates\n$EFFECT_LIST_BULLET$ [prestige|E] and authority gained are doubled\n\n#weak The caliph summons the scholars of the whole Muslim world to his great madrasa.#!"))
    L.add("oumma_majlis_grand_needs_madrasa_tt", "Avoir une madrasa de niveau III dans son domaine", "Have a level III madrasa in your domain")
    phase_loc("oumma_majlis_phase", ("Les trois épreuves", "Récitation, droit et débat devant les maîtres."),
              ("The Three Trials", "Recitation, law and debate before the masters."))

    furu_opts = """			oumma_furusiyya_modest = {
				default = yes
			}
			oumma_furusiyya_grand = {
				cost = {
					gold = {
						add = { value = 75 desc = oumma_furusiyya_grand }
					}
				}
				on_start = {
					scope:host = { set_variable = { name = oumma_exam_grand value = yes } }
				}
				ai_will_do = { value = 20 }
			}
"""
    exam_activity(
        "oumma_furusiyya", "furu", "oumma_ribat_district", 101, "oumma_furusiyya_scale", furu_opts, "oumma_furusiyya_phase",
        ("marshal", "personality_content"),
        background("ep2_tournament_mena", "environment_event_bp1_desert", "event:/DLC/EP2/SFX/Events/Backgrounds/evn_background_feast_mena"),
        3, 50,
        dict(header="activity_tournament", pulses=["oumma_apa_horse_bolts", "oumma_apa_archery"],
             prov_district="Un ribat s'élève ici"),
        dict(prov_district="A Ribat stands here"))
    act_loc("oumma_furusiyya",
            dict(name="Épreuve de furusiyya",
                 desc="Sur le maydân, les jeunes cavaliers montrent ce que leurs maîtres leur ont appris : monter, tirer à l'arc, commander.",
                 dest="L'épreuve se tient dans votre [capital|E] ou dans une province de votre domaine qui a un ribat.",
                 sel="Ouvrir le maydân aux cavaliers\n\nRécompenses attendues :\n$BULLET_WITH_TAB$Traits Faris et Muʿallim, traits de commandant\n$BULLET_WITH_TAB$[prestige_i] [prestige|E]",
                 host="$BULLET_WITH_TAB$Les invités qui choisissent « Passer l'examen » affrontent trois épreuves : équitation, arc, tactique\n$BULLET_WITH_TAB$Chaque diplômé vous rapporte du [prestige|E]",
                 guest="$BULLET_WITH_TAB$Les candidats peuvent devenir Faris\n$BULLET_WITH_TAB$Les spectateurs gagnent du [prestige|E] et de l'expérience martiale",
                 cost="Le coût de l'épreuve est fixe ; une grande épreuve coûte plus cher.",
                 travel="Voyage vers le maydân"),
            dict(name="Furusiyya Trial",
                 desc="On the maydan, young horsemen show what their masters taught them: riding, archery, command.",
                 dest="The trial is held in your [capital|E] or in a province of your domain with a Ribat.",
                 sel="Open the maydan to riders\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$Faris and Mu'allim traits, commander traits\n$BULLET_WITH_TAB$[prestige_i] [prestige|E]",
                 host="$BULLET_WITH_TAB$Guests who choose \"Sit the Examination\" face three trials: riding, archery, tactics\n$BULLET_WITH_TAB$Each graduate earns you [prestige|E]",
                 guest="$BULLET_WITH_TAB$Candidates may become Faris\n$BULLET_WITH_TAB$Spectators gain [prestige|E] and martial experience",
                 cost="The trial has a fixed cost; a grand trial costs more.",
                 travel="Travel to the Maydan"))
    option_loc("oumma_furusiyya_scale", ("Ampleur de l'épreuve",), ("Scale of the Trial",))
    option_loc("oumma_furusiyya_modest", ("Épreuve ordinaire", "$EFFECT_LIST_BULLET$ Jusqu'à 5 candidats"),
               ("Ordinary Trial", "$EFFECT_LIST_BULLET$ Up to 5 candidates"))
    option_loc("oumma_furusiyya_grand", ("Grande épreuve", "$EFFECT_LIST_BULLET$ Jusqu'à 10 candidats\n$EFFECT_LIST_BULLET$ [prestige|E] gagné doublé"),
               ("Grand Trial", "$EFFECT_LIST_BULLET$ Up to 10 candidates\n$EFFECT_LIST_BULLET$ [prestige|E] gained is doubled"))
    phase_loc("oumma_furusiyya_phase", ("Le maydân", "Équitation, tir à l'arc et tactique."),
              ("The Maydan", "Riding, archery and tactics."))

    pulse("oumma_apa_recitation", """		any_attending_character = {
			location = scope:province
			has_activity_intent = oumma_exam_candidate_intent
		}
""", """		random_attending_character = {
			limit = {
				location = scope:province
				has_activity_intent = oumma_exam_candidate_intent
			}
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_recitation
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_piety = 10 }
		}
""", "[first.GetShortUIName|U] récite une sourate sans faute", "[first.GetShortUIName|U] recites a surah flawlessly", "learning")
    pulse("oumma_apa_dispute", """		any_attending_character = {
			location = scope:province
			count >= 2
			is_adult = yes
		}
""", """		random_attending_character = {
			limit = { location = scope:province is_adult = yes }
			save_scope_as = first
		}
		random_attending_character = {
			limit = { location = scope:province is_adult = yes this != scope:first }
			save_scope_as = second
		}
		add_activity_log_entry = {
			key = oumma_apa_dispute
			tags = { pulse_action }
			character = scope:first
			target = scope:second
			scope:first = { add_learning_lifestyle_xp = 50 }
			scope:second = { add_learning_lifestyle_xp = 50 }
		}
""", "[first.GetShortUIName|U] et [second.GetShortUIName] débattent d'un point de droit", "[first.GetShortUIName|U] and [second.GetShortUIName] debate a point of law", "learning")
    pulse("oumma_apa_horse_bolts", """		any_attending_character = {
			location = scope:province
			has_activity_intent = oumma_exam_candidate_intent
		}
""", """		random_attending_character = {
			limit = {
				location = scope:province
				has_activity_intent = oumma_exam_candidate_intent
			}
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_horse_bolts
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_prestige = -10 add_martial_lifestyle_xp = 50 }
		}
""", "Le cheval de [first.GetShortUIName] s'emballe devant la foule", "[first.GetShortUIName|U]'s horse bolts in front of the crowd", "martial")
    pulse("oumma_apa_archery", """		any_attending_character = {
			location = scope:province
			is_adult = yes
		}
""", """		random_attending_character = {
			limit = { location = scope:province is_adult = yes }
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_archery
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_prestige = 15 }
		}
""", "[first.GetShortUIName|U] fend une flèche au galop", "[first.GetShortUIName|U] splits an arrow at full gallop", "martial")


###############################################################################
# Conseil de réconciliation (sulh)
###############################################################################

def sulh():
    put(ATYPES, """activity_oumma_sulh = {
	is_shown = {
%(shown)s		oumma_situation_active_trigger = yes
		highest_held_title_tier >= tier_duchy
	}
	can_start_showing_failures_only = {
		NOT = { is_activity_type_on_cooldown = activity_oumma_sulh }
		is_available_adult = yes # 0.8.2 : pas en voyage, comme le Vanilla
		piety >= 100
		custom_tooltip = {
			text = oumma_rayonnement_needed_arbitration_tt
			oumma_rayonnement >= oumma_arbitration_cost
		}
		custom_tooltip = {
			text = oumma_sulh_needs_war_tt
			save_temporary_scope_as = oumma_arbiter
			any_ruler = {
				this != scope:oumma_arbiter
				oumma_v08_muslim_war_leader_trigger = yes
				in_diplomatic_range = scope:oumma_arbiter
			}
		}
	}
%(valid)s%(inval)s	wait_time_before_start = { months = 2 }
	max_guest_arrival_delay_time = { months = 5 }

	options = {
		oumma_sulh_tone = {
			oumma_sulh_discreet = {
				default = yes
			}
			oumma_sulh_solemn = {
				cost = {
					gold = {
						add = { value = 100 desc = oumma_sulh_solemn }
					}
				}
				ai_will_do = { value = 20 }
			}
		}
	}

	phases = {
		oumma_sulh_phase = {
			is_predefined = yes
			on_phase_active = {
				if = {
					limit = { this = scope:host }
					scope:activity = { progress_activity_phase_after = { weeks = 3 } }
					trigger_event = { id = %(ns)s.0101 days = 10 }
					%(log)s
				}
			}
		}
	}

	ai_will_do = {
		value = 30
		if = { limit = { has_trait = diplomat } add = 30 }
		if = { limit = { is_at_war = yes } add = -100 }
		add = activity_general_ai_will_do_value
	}
%(tiers)s
	ai_will_select_province = { value = 10 }
	is_location_valid = {
		custom_tooltip = {
			text = oumma_v08_location_capital_tt
			this = scope:host.capital_province
		}
	}
	province_description = {
		desc = activity_oumma_sulh_province_capital_desc
	}
	province_filter = capital
	ai_province_filter = capital
%(cost)s	cooldown = { years = 5 }

	pulse_actions = {
		entries = { oumma_apa_insult oumma_apa_shared_meal }
		chance_of_no_event = 40
	}

	max_guests = 12
	guest_invite_rules = {
		defaults = {
			1 = activity_invite_rule_oumma_belligerents
		}
		rules = {
			2 = activity_invite_rule_oumma_scholars
			3 = activity_invite_rule_oumma_muslim_vassals
		}
	}
	can_be_activity_guest = {
		oumma_is_muslim_trigger = yes
		is_adult = yes
		is_available = yes
		in_diplomatic_range = scope:host
	}

	host_intents = {
		intents = { oumma_seek_peace_intent reduce_stress_intent }
		default = oumma_seek_peace_intent
	}
	guest_intents = {
		intents = { oumma_seek_peace_intent oumma_demand_terms_intent }
		default = oumma_seek_peace_intent
	}
	guest_join_chance = {
		base = 25
		base_activity_modifier = yes
		activity_guest_shared_ai_accept_modifier = yes
		modifier = { add = 25 oumma_v08_muslim_war_leader_trigger = yes }
		modifier = { add = 40 oumma_v08_sulh_envoy_trigger = yes } # 0.8.4
		modifier = { add = 15 has_trait = calm }
		modifier = { add = -20 has_trait = wrathful }
	}

%(map)s	header_background = "gfx/interface/illustrations/activity_header_backgrounds/activity_debate.dds"
%(bg)s%(window)s}

""" % dict(shown=IS_SHOWN, valid=IS_VALID, inval=INVALIDATED, ns=NS, log=log("sulh_start"),
           tiers=AI_TIERS % (0, 120, 96, 72, 72), cost=cost_block("piety", 100), map=MAP_ENTITY,
           bg=background("councilchamber", "environment_council", "event:/SFX/Events/Backgrounds/meetingchamber_western"),
           window=WINDOW_CHARACTERS % dict(host_anim="chancellor", guest_anim="pondering")))
    L.add("activity_oumma_sulh_province_capital_desc", "C'est votre [capital|E]", "This is your [capital|E]")
    L.add("oumma_sulh_needs_war_tt", "Une guerre entre souverains musulmans à portée diplomatique",
          "A war between Muslim rulers within diplomatic range")
    act_loc("oumma_sulh",
            dict(name="Conseil de réconciliation",
                 desc="Vous invitez les souverains musulmans en guerre à votre cour pour les réconcilier, au nom de la paix entre croyants.",
                 dest="Le conseil se tient dans votre [capital|E].",
                 sel="Réconcilier les musulmans en guerre\n\nRécompenses attendues :\n$BULLET_WITH_TAB$Paix blanche entre les camps présents\n$BULLET_WITH_TAB$Stabilité du front et rayonnement",
                 host="$BULLET_WITH_TAB$Si les deux camps d'une guerre viennent (le chef ou son envoyé : chancelier, héritier ou conjoint), vous tentez une paix blanche\n$BULLET_WITH_TAB$Chances selon votre [diplomacy|E], votre niveau de [piety|E] et les intentions des invités\n$BULLET_WITH_TAB$Un échec vous coûte du [prestige|E]",
                 guest="$BULLET_WITH_TAB$« Chercher la paix » augmente les chances\n$BULLET_WITH_TAB$« Exiger des conditions » les baisse, mais une paix vous rapporte du [prestige|E]",
                 cost="Le conseil coûte de la [piety|E] ; la version solennelle coûte aussi de l'or.",
                 travel="Voyage vers le conseil"),
            dict(name="Reconciliation Council",
                 desc="You invite the Muslim rulers at war to your court to reconcile them, in the name of peace between believers.",
                 dest="The council is held in your [capital|E].",
                 sel="Reconcile the Muslims at war\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$White peace between the sides present\n$BULLET_WITH_TAB$Front stability and influence",
                 host="$BULLET_WITH_TAB$If both sides of a war attend (the leader or their envoy: chancellor, heir or spouse), you attempt a white peace\n$BULLET_WITH_TAB$Chances depend on your [diplomacy|E], your [piety|E] level and the guests' intents\n$BULLET_WITH_TAB$Failure costs you [prestige|E]",
                 guest="$BULLET_WITH_TAB$\"Seek Peace\" raises the chances\n$BULLET_WITH_TAB$\"Demand Terms\" lowers them, but a peace earns you [prestige|E]",
                 cost="The council costs [piety|E]; the solemn version also costs gold.",
                 travel="Travel to the Council"))
    option_loc("oumma_sulh_tone", ("Ton du conseil",), ("Tone of the Council",))
    option_loc("oumma_sulh_discreet", ("Conseil discret", "$EFFECT_LIST_BULLET$ Chances de paix normales"),
               ("Discreet Council", "$EFFECT_LIST_BULLET$ Normal chances of peace"))
    option_loc("oumma_sulh_solemn", ("Conseil solennel", "$EFFECT_LIST_BULLET$ Chances de paix #P +15#!\n\n#weak Des cadeaux et un grand banquet mettent les invités dans de bonnes dispositions.#!"),
               ("Solemn Council", "$EFFECT_LIST_BULLET$ Chances of peace #P +15#!\n\n#weak Gifts and a great banquet put the guests in a good mood.#!"))
    phase_loc("oumma_sulh_phase", ("Les pourparlers", "Les chefs exposent leurs griefs devant l'arbitre."),
              ("The Talks", "The leaders lay out their grievances before the arbiter."))

    put("common/script_values/oumma_v08_values.txt", """
# Chance de paix au conseil de réconciliation (scope = hôte, scope:activity)
oumma_v08_sulh_chance = {
	value = 30
	add = { value = diplomacy multiply = 2 max = 40 }
	add = { value = piety_level multiply = 5 }
	if = {
		limit = { scope:activity = { has_activity_option = { category = oumma_sulh_tone option = oumma_sulh_solemn } } }
		add = 15
	}
	scope:activity = {
		every_attending_character = {
			limit = { has_activity_intent = oumma_seek_peace_intent }
			add = 5
		}
		every_attending_character = {
			limit = { has_activity_intent = oumma_demand_terms_intent }
			add = -10
		}
	}
	min = 10
	max = 90
}
""")
    pulse("oumma_apa_insult", """		any_attending_character = {
			location = scope:province
			has_activity_intent = oumma_demand_terms_intent
		}
""", """		random_attending_character = {
			limit = {
				location = scope:province
				has_activity_intent = oumma_demand_terms_intent
			}
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_insult
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_prestige = 10 add_stress = 10 }
		}
""", "[first.GetShortUIName|U] quitte la salle en criant à l'injustice", "[first.GetShortUIName|U] storms out of the hall decrying injustice", "stress_gain")
    pulse("oumma_apa_shared_meal", """		any_attending_character = {
			location = scope:province
			count >= 2
			is_adult = yes
		}
""", """		random_attending_character = {
			limit = { location = scope:province is_adult = yes }
			save_scope_as = first
		}
		random_attending_character = {
			limit = { location = scope:province is_adult = yes this != scope:first }
			save_scope_as = second
		}
		add_activity_log_entry = {
			key = oumma_apa_shared_meal
			tags = { pulse_action }
			character = scope:first
			target = scope:second
			scope:first = { add_stress = -10 }
			scope:second = { add_stress = -10 }
		}
""", "[first.GetShortUIName|U] et [second.GetShortUIName] rompent le pain ensemble", "[first.GetShortUIName|U] and [second.GetShortUIName] break bread together", "stress_loss")

    put(EVENTS, """
# Conseil de réconciliation : verdict (scope = hôte ; scope:activity)
%(ns)s.0101 = {
	type = activity_event
	title = %(ns)s.0101.t
	desc = {
		first_valid = {
			triggered_desc = {
				trigger = { var:oumma_sulh_wars = 0 }
				desc = %(ns)s.0101.desc_none
			}
			triggered_desc = {
				trigger = { var:oumma_sulh_roll <= var:oumma_sulh_chance }
				desc = %(ns)s.0101.desc_success
			}
			desc = %(ns)s.0101.desc_fail
		}
	}
	theme = diplomacy
	left_portrait = { character = root animation = personality_honorable }
	right_portrait = { character = scope:oumma_sulh_guest animation = worry }
	immediate = {
		set_variable = { name = oumma_sulh_wars value = 0 }
		set_variable = { name = oumma_sulh_chance value = oumma_v08_sulh_chance }
		set_variable = { name = oumma_sulh_roll value = { integer_range = { min = 1 max = 100 } } }
		# 0.8.4 : un camp peut être représenté par un envoyé ; on part des chefs attaquants pour compter chaque guerre une fois
		every_ruler = {
			limit = {
				this != root
				oumma_v08_muslim_war_leader_trigger = yes
				in_diplomatic_range = root
			}
			every_character_war = {
				limit = {
					primary_attacker = prev
					oumma_v08_war_both_present_trigger = yes
				}
				root = { change_variable = { name = oumma_sulh_wars add = 1 } }
			}
		}
		scope:activity = {
			random_attending_character = {
				limit = { this != root }
				save_scope_as = oumma_sulh_guest
			}
		}
		%(log)s
	}
	option = { # Personne à réconcilier
		name = %(ns)s.0101.a
		trigger = { var:oumma_sulh_wars = 0 }
		add_prestige = -25
	}
	option = { # Paix
		name = %(ns)s.0101.b
		trigger = {
			var:oumma_sulh_wars > 0
			var:oumma_sulh_roll <= var:oumma_sulh_chance
		}
		every_ruler = {
			limit = {
				this != root
				oumma_v08_muslim_war_leader_trigger = yes
				in_diplomatic_range = root
			}
			every_character_war = {
				limit = {
					primary_attacker = prev
					oumma_v08_war_both_present_trigger = yes
				}
				end_war = white_peace
			}
		}
		scope:activity = {
			every_attending_character = {
				limit = { this != root }
				if = {
					limit = { has_activity_intent = oumma_demand_terms_intent }
					add_prestige = 100
				}
				add_opinion = { target = root modifier = oumma_v08_made_peace_opinion }
			}
		}
		add_prestige = 150
		add_piety = 100
		oumma_change_rayonnement_effect = { VALUE = oumma_arbitration_cost_neg }
		add_character_modifier = { modifier = oumma_arbiter_modifier years = 10 }
		oumma_v07_change_ulema_effect = { VALUE = 5 }
		hidden_effect = {
			save_scope_as = oumma_arbiter
			situation:oumma_situation ?= {
				every_situation_sub_region = {
					limit = {
						OR = {
							situation_sub_region_has_county = scope:oumma_arbiter.capital_county
							scope:oumma_arbiter = { oumma_is_patron_of_sub_region_trigger = { SUB_REGION = prev } }
						}
					}
					trigger_sub_region_catalyst = oumma_catalyst_arbitration
					change_variable = { name = oumma_stability add = 5 }
					clamp_variable = { name = oumma_stability min = 0 max = 100 }
				}
			}
		}
	}
	option = { # Échec
		name = %(ns)s.0101.c
		trigger = {
			var:oumma_sulh_wars > 0
			var:oumma_sulh_roll > var:oumma_sulh_chance
		}
		add_prestige = -100
		scope:activity = {
			every_attending_character = {
				limit = {
					this != root
					oumma_v08_muslim_war_leader_trigger = yes
				}
				add_opinion = { target = root modifier = oumma_v08_failed_peace_opinion }
			}
		}
	}
	after = {
		remove_variable = oumma_sulh_wars
		remove_variable = oumma_sulh_chance
		remove_variable = oumma_sulh_roll
	}
}
""" % dict(ns=NS, log=log("sulh_verdict")))
    L.add(NS + ".0101.t", "Le verdict de l'arbitre", "The Arbiter's Verdict")
    L.add(NS + ".0101.desc_none",
          "Les fauteuils des belligérants restent vides : aucun des deux camps n'a voulu s'asseoir à la même table. Le conseil se disperse sans rien conclure.",
          "The seats of the warring parties stay empty: no two sides would sit at the same table. The council breaks up with nothing settled.")
    L.add(NS + ".0101.desc_success",
          "Après des jours de griefs et de serments, les chefs se donnent l'accolade devant vous. Au nom de la fraternité des croyants, les armes se taisent. (Chance : [ROOT.Char.MakeScope.Var('oumma_sulh_chance').GetValue|0] %)",
          "After days of grievances and oaths, the leaders embrace before you. In the name of the brotherhood of believers, the weapons fall silent. (Chance: [ROOT.Char.MakeScope.Var('oumma_sulh_chance').GetValue|0]%)")
    L.add(NS + ".0101.desc_fail",
          "Les reproches tournent aux insultes, et les invités repartent plus ennemis qu'avant. On murmure que votre arbitrage ne vaut rien. (Chance : [ROOT.Char.MakeScope.Var('oumma_sulh_chance').GetValue|0] %)",
          "Reproaches turn to insults, and the guests leave more bitter than before. People whisper that your arbitration is worthless. (Chance: [ROOT.Char.MakeScope.Var('oumma_sulh_chance').GetValue|0]%)")
    L.add(NS + ".0101.a", "Dommage.", "A pity.")
    L.add(NS + ".0101.b", "La paix soit sur vous.", "Peace be upon you.")
    L.add(NS + ".0101.c", "Ils ont refusé la voix de la raison.", "They refused the voice of reason.")


###############################################################################
# Khutba du vendredi
###############################################################################

def khutba():
    put(ATYPES, """activity_oumma_khutba = {
	is_shown = {
%(shown)s	}
	can_start_showing_failures_only = {
		NOT = { is_activity_type_on_cooldown = activity_oumma_khutba }
		is_available_adult = yes # 0.8.2 : pas en voyage, comme le Vanilla
	}
%(valid)s%(inval)s	wait_time_before_start = { days = 14 }
	max_guest_arrival_delay_time = { months = 2 }

	options = {
		oumma_khutba_name = {
			oumma_khutba_caliph = {
				is_shown = { exists = global_var:oumma_main_caliph }
				default = { exists = global_var:oumma_main_caliph }
				ai_will_do = {
					value = 50
					if = { limit = { has_trait = fp3_struggle_supporter } add = 50 }
				}
			}
			oumma_khutba_protector = {
				is_shown = { oumma_l01_main_caliph_protector_exists_trigger = yes }
				ai_will_do = {
					value = 10
					if = { limit = { oumma_v07_is_protector_trigger = yes } add = 80 }
				}
			}
			oumma_khutba_self = {
				is_shown = { has_variable = oumma_v07_anticaliph }
				ai_will_do = { value = 100 }
			}
			oumma_khutba_none = {
				default = yes
				ai_will_do = {
					value = 10
					if = { limit = { has_trait = fp3_struggle_detractor } add = 40 }
				}
			}
		}
	}

	phases = {
		oumma_khutba_phase = {
			is_predefined = yes
			on_phase_active = {
				if = {
					limit = { this = scope:host }
					scope:activity = { progress_activity_phase_after = { days = 7 } }
					trigger_event = { id = %(ns)s.0001 days = 2 }
					%(log)s
				}
			}
		}
	}

	ai_will_do = {
		value = 25
		if = { limit = { ai_zeal >= 25 } add = 25 }
		add = activity_general_ai_will_do_value
	}
%(tiers)s
	ai_will_select_province = {
		value = 10
		if = { limit = { province_has_district = oumma_waqf_district } add = 30 }
	}
	is_location_valid = {
		custom_tooltip = {
			text = oumma_v08_location_capital_or_district_tt
			OR = {
				this = scope:host.capital_province
				oumma_v08_host_district_province_trigger = { DISTRICT = oumma_waqf_district }
			}
		}
	}
	province_description = {
		first_valid = {
			triggered_desc = {
				trigger = { province_has_district = oumma_waqf_district }
				desc = activity_oumma_khutba_province_district_desc
			}
			desc = activity_oumma_khutba_province_capital_desc
		}
	}
	province_filter = domain
	ai_province_filter = capital
	max_province_icons = 5
%(cost)s	cooldown = { years = 1 }

	pulse_actions = {
		entries = { oumma_apa_tears oumma_apa_beggar }
		chance_of_no_event = 50
	}

	max_guests = 20
	guest_invite_rules = {
		defaults = {
			1 = activity_invite_rule_oumma_muslim_vassals
			2 = activity_invite_rule_courtiers
		}
		rules = {
			3 = activity_invite_rule_oumma_scholars
			4 = activity_invite_rule_close_family
		}
	}
	can_be_activity_guest = {
		oumma_is_muslim_trigger = yes
		is_adult = yes
		is_available = yes
		in_diplomatic_range = scope:host
	}

	host_intents = {
		intents = { oumma_preach_intent reduce_stress_intent }
		default = oumma_preach_intent
	}
	guest_intents = {
		intents = { oumma_listen_khutba_intent reduce_stress_intent }
		default = oumma_listen_khutba_intent
	}
	guest_join_chance = {
		base = 20
		base_activity_modifier = yes
		activity_guest_shared_ai_accept_modifier = yes
		modifier = { add = 30 is_vassal_of = scope:host }
		modifier = { add = 20 has_trait = zealous }
	}

	on_complete = {
		if = {
			limit = { this != scope:host }
			if = {
				limit = { has_activity_intent = oumma_listen_khutba_intent }
				add_piety = 20
				add_stress = -15
			}
			add_opinion = { target = scope:host modifier = oumma_v08_heard_khutba_opinion }
		}
	}

%(map)s	header_background = "gfx/interface/illustrations/activity_header_backgrounds/activity_pilgrimage.dds"
%(bg)s%(window)s}

""" % dict(shown=IS_SHOWN, valid=IS_VALID, inval=INVALIDATED, ns=NS, log=log("khutba_start"),
           tiers=AI_TIERS % (120, 60, 48, 48, 48), cost=cost_block("gold", 15), map=MAP_ENTITY,
           bg=background("ep2_holysite_mena", "environment_generic_holy_site_mena", "event:/DLC/EP2/SFX/Events/Backgrounds/evn_background_holysite_mena"),
           window=WINDOW_CHARACTERS % dict(host_anim="personality_zealous", guest_anim="prayer_standing")))
    L.add("activity_oumma_khutba_province_capital_desc", "C'est votre [capital|E]", "This is your [capital|E]")
    L.add("activity_oumma_khutba_province_district_desc", "Une grande mosquée financée par un waqf s'élève ici : la khutba y touche toute la ville",
          "A great mosque funded by a waqf stands here: the khutba reaches the whole city")
    act_loc("oumma_khutba",
            dict(name="Khutba du vendredi",
                 desc="À la grande mosquée, vous faites prononcer la khutba devant vos vassaux et la foule. Le nom que l'on cite après celui du Prophète dit à qui vous obéissez.",
                 dest="La khutba se prononce dans votre [capital|E] ou dans une province de votre domaine qui a une grande mosquée (quartier des waqfs).",
                 sel="Faire prononcer la khutba\n\nRécompenses attendues :\n$BULLET_WITH_TAB$[piety_i] [piety|E] et faveur des oulémas\n$BULLET_WITH_TAB$Opinion populaire du comté\n$BULLET_WITH_TAB$Légitimité du calife, selon le nom cité",
                 host="$BULLET_WITH_TAB$Citer le calife renforce sa légitimité et plaît aux oulémas\n$BULLET_WITH_TAB$Se citer soi-même (anti-calife) rapporte du [prestige|E] mais affaiblit le calife et fâche les oulémas\n$BULLET_WITH_TAB$Le comté gagne de l'opinion populaire pendant un an",
                 guest="$BULLET_WITH_TAB$Les fidèles gagnent de la [piety|E] et perdent du [stress|E]",
                 cost="Une khutba ne coûte presque rien.",
                 travel="Voyage vers la grande mosquée"),
            dict(name="Friday Khutba",
                 desc="At the great mosque, you have the khutba given before your vassals and the crowd. The name spoken after the Prophet's says whom you obey.",
                 dest="The khutba is given in your [capital|E] or in a province of your domain with a great mosque (Waqf Quarter).",
                 sel="Have the khutba given\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$[piety_i] [piety|E] and ulema favour\n$BULLET_WITH_TAB$County popular opinion\n$BULLET_WITH_TAB$The caliph's legitimacy, depending on the name spoken",
                 host="$BULLET_WITH_TAB$Naming the caliph strengthens his legitimacy and pleases the ulema\n$BULLET_WITH_TAB$Naming yourself (anti-caliph) earns [prestige|E] but weakens the caliph and angers the ulema\n$BULLET_WITH_TAB$The county gains popular opinion for a year",
                 guest="$BULLET_WITH_TAB$The faithful gain [piety|E] and lose [stress|E]",
                 cost="A khutba costs almost nothing.",
                 travel="Travel to the Great Mosque"))
    option_loc("oumma_khutba_name", ("Nom cité dans la khutba",), ("Name Spoken in the Khutba",))
    option_loc("oumma_khutba_caliph", ("Le calife", "$EFFECT_LIST_BULLET$ Légitimité du calife #P +3#!\n$EFFECT_LIST_BULLET$ Approbation des oulémas #P +5#!\n\n#weak On prie pour le Commandeur des croyants, comme le veut l'usage.#!"),
               ("The Caliph", "$EFFECT_LIST_BULLET$ Caliph's legitimacy #P +3#!\n$EFFECT_LIST_BULLET$ Ulema approval #P +5#!\n\n#weak Prayers for the Commander of the Faithful, as custom demands.#!"))
    option_loc("oumma_khutba_protector", ("Le protecteur du calife", "$EFFECT_LIST_BULLET$ Le protecteur gagne du [prestige|E]\n$EFFECT_LIST_BULLET$ Approbation des oulémas #P +2#!\n\n#weak On cite le sultan qui tient le calife sous sa garde.#!"),
               ("The Caliph's Protector", "$EFFECT_LIST_BULLET$ The protector gains [prestige|E]\n$EFFECT_LIST_BULLET$ Ulema approval #P +2#!\n\n#weak The sultan who keeps the caliph in his care is named.#!"))
    option_loc("oumma_khutba_self", ("Vous-même", "$EFFECT_LIST_BULLET$ [prestige|E] #P +100#!\n$EFFECT_LIST_BULLET$ Légitimité du calife #N -3#!\n$EFFECT_LIST_BULLET$ Approbation des oulémas #N -5#!\n\n#weak Seul un anti-calife ose faire prier pour lui-même.#!"),
               ("Yourself", "$EFFECT_LIST_BULLET$ [prestige|E] #P +100#!\n$EFFECT_LIST_BULLET$ Caliph's legitimacy #N -3#!\n$EFFECT_LIST_BULLET$ Ulema approval #N -5#!\n\n#weak Only an anti-caliph dares to have prayers said for himself.#!"))
    option_loc("oumma_khutba_none", ("Personne", "$EFFECT_LIST_BULLET$ Approbation des oulémas #N -3#!\n\n#weak Une khutba sans nom est un silence que tout le monde entend.#!"),
               ("No One", "$EFFECT_LIST_BULLET$ Ulema approval #N -3#!\n\n#weak A khutba without a name is a silence everyone hears.#!"))
    phase_loc("oumma_khutba_phase", ("La prière du vendredi", "Le prêche, puis la prière en commun."),
              ("Friday Prayer", "The sermon, then the communal prayer."))

    opt = lambda o: "scope:activity = { has_activity_option = { category = oumma_khutba_name option = %s } }" % o  # noqa: E731
    put(EVENTS, """
# Khutba du vendredi : le prêche (scope = hôte ; scope:activity, scope:province)
%(ns)s.0001 = {
	type = activity_event
	title = %(ns)s.0001.t
	desc = {
		desc = %(ns)s.0001.desc
		first_valid = {
			triggered_desc = { trigger = { %(caliph)s } desc = %(ns)s.0001.desc_caliph }
			triggered_desc = { trigger = { %(protector)s } desc = %(ns)s.0001.desc_protector }
			triggered_desc = { trigger = { %(self)s } desc = %(ns)s.0001.desc_self }
			desc = %(ns)s.0001.desc_none
		}
	}
	theme = faith
	left_portrait = { character = root animation = personality_zealous }
	immediate = {
		scope:activity.activity_location ?= { save_scope_as = oumma_khutba_province }
		global_var:oumma_main_caliph ?= { save_scope_as = oumma_khutba_caliph }
		oumma_l01_save_main_caliph_protector_effect = yes
		%(log)s
	}
	option = {
		name = %(ns)s.0001.a
		add_piety = 50
		if = {
			limit = { has_activity_intent = oumma_preach_intent }
			add_piety = 50
			custom_tooltip = %(ns)s.0001.tt_ulema_2
			oumma_v07_change_ulema_effect = { VALUE = 2 }
		}
		if = {
			limit = { %(caliph)s }
			custom_tooltip = %(ns)s.0001.tt_caliph
			oumma_v07_change_legitimacy_effect = { VALUE = 3 }
			oumma_v07_change_ulema_effect = { VALUE = 5 }
			global_var:oumma_main_caliph ?= {
				if = {
					limit = { this != root }
					add_opinion = { target = root modifier = oumma_v08_heard_khutba_opinion }
				}
			}
		}
		else_if = {
			limit = { %(protector)s }
			if = {
				limit = { oumma_l01_khutba_protector_current_trigger = yes }
				custom_tooltip = %(ns)s.0001.tt_ulema_2
				oumma_v07_change_ulema_effect = { VALUE = 2 }
				if = {
					limit = { oumma_l01_enabled_trigger = yes }
					scope:oumma_khutba_protector ?= { add_prestige = 50 }
				}
				else = { global_var:oumma_v07_protector ?= { add_prestige = 50 } }
			}
		}
		else_if = {
			limit = { %(self)s }
			add_prestige = 100
			custom_tooltip = %(ns)s.0001.tt_self
			oumma_v07_change_legitimacy_effect = { VALUE = -3 }
			oumma_v07_change_ulema_effect = { VALUE = -5 }
		}
		else = {
			custom_tooltip = %(ns)s.0001.tt_none
			oumma_v07_change_ulema_effect = { VALUE = -3 }
		}
		scope:oumma_khutba_province ?= {
			county = {
				if = {
					limit = { any_county_province = { province_has_district = oumma_waqf_district } }
					add_county_modifier = { modifier = oumma_v08_khutba_waqf_county_modifier years = 1 }
				}
				else = {
					add_county_modifier = { modifier = oumma_v08_khutba_county_modifier years = 1 }
				}
			}
		}
	}
}
""" % dict(ns=NS, caliph=opt("oumma_khutba_caliph"), protector=opt("oumma_khutba_protector"),
           self=opt("oumma_khutba_self"), log=log("khutba_sermon")))
    L.add(NS + ".0001.t", "La khutba du vendredi", "The Friday Khutba")
    L.add(NS + ".0001.desc", "Le khatib monte les marches du minbar. La mosquée est pleine ; même la cour est couverte de nattes. Après les louanges de Dieu et du Prophète vient le moment que tous attendent : le nom du souverain.\n\n",
          "The khatib climbs the steps of the minbar. The mosque is full; even the courtyard is covered with mats. After the praise of God and the Prophet comes the moment everyone awaits: the name of the sovereign.\n\n")
    L.add(NS + ".0001.desc_caliph", "« ... et accorde Ta grâce au Commandeur des croyants, [oumma_khutba_caliph.GetTitledFirstName]. » La foule répond d'une seule voix : amîn.",
          "\"... and grant Your grace to the Commander of the Faithful, [oumma_khutba_caliph.GetTitledFirstName].\" The crowd answers with one voice: amin.")
    L.add(NS + ".0001.desc_protector", "Le khatib cite le calife, puis, plus longuement, celui qui le protège : [oumma_khutba_protector.GetTitledFirstName]. Chacun comprend qui gouverne vraiment.",
          "The khatib names the caliph, then, at greater length, the one who protects him: [oumma_khutba_protector.GetTitledFirstName]. Everyone understands who truly rules.")
    L.add(NS + ".0001.desc_self", "Le khatib prononce votre nom à la place de celui du calife. Un murmure parcourt la mosquée : certains baissent la tête, d'autres lèvent le poing.",
          "The khatib speaks your name in place of the caliph's. A murmur runs through the mosque: some bow their heads, others raise their fists.")
    L.add(NS + ".0001.desc_none", "Le khatib passe directement à la prière, sans citer aucun souverain. Ce silence fera parler les oulémas pendant des semaines.",
          "The khatib goes straight to the prayer without naming any sovereign. That silence will keep the ulema talking for weeks.")
    L.add(NS + ".0001.a", "Amîn.", "Amin.")
    # 0.8.2 : ces changements sont des variables, invisibles sans ces lignes d'infobulle
    L.add(NS + ".0001.tt_ulema_2", "Faveur des oulémas : #P +2#!", "Ulema approval: #P +2#!")
    L.add(NS + ".0001.tt_caliph", "Légitimité du calife : #P +3#!, faveur des oulémas : #P +5#!", "Caliph's legitimacy: #P +3#!, ulema approval: #P +5#!")
    L.add(NS + ".0001.tt_self", "Légitimité du calife : #N -3#!, faveur des oulémas : #N -5#!", "Caliph's legitimacy: #N -3#!, ulema approval: #N -5#!")
    L.add(NS + ".0001.tt_none", "Faveur des oulémas : #N -3#!", "Ulema approval: #N -3#!")

    pulse("oumma_apa_tears", """		any_attending_character = {
			location = scope:province
			is_adult = yes
			has_activity_intent = oumma_listen_khutba_intent
		}
""", """		random_attending_character = {
			limit = {
				location = scope:province
				is_adult = yes
				has_activity_intent = oumma_listen_khutba_intent
			}
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_tears
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_piety = 15 add_stress = -10 }
		}
""", "[first.GetShortUIName|U] pleure pendant le prêche", "[first.GetShortUIName|U] weeps during the sermon", "stress_loss")
    pulse("oumma_apa_beggar", "", """		scope:host = { save_scope_as = first }
		add_activity_log_entry = {
			key = oumma_apa_beggar
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_piety = 10 }
		}
""", "[first.GetShortUIName|U] fait l'aumône aux pauvres sur les marches de la mosquée", "[first.GetShortUIName|U] gives alms to the poor on the mosque steps", "money")


###############################################################################
# Caravane du hajj
###############################################################################

def hajj_caravan():
    put(ATYPES, """activity_oumma_hajj_caravan = {
	is_shown = {
%(shown)s		exists = title:c_mecca.holder
	}
	can_start_showing_failures_only = {
		NOT = { is_activity_type_on_cooldown = activity_oumma_hajj_caravan }
		is_available_adult = yes # 0.8.2 : pas en voyage, comme le Vanilla
		is_at_war = no
	}
%(valid)s%(inval)s	wait_time_before_start = { months = 3 }
	max_guest_arrival_delay_time = { months = 8 }

	options = {
		oumma_caravan_style = {
			oumma_caravan_simple = {
				default = yes
			}
			oumma_caravan_lavish = {
				cost = {
					gold = {
						add = { value = 150 desc = oumma_caravan_lavish }
					}
				}
				ai_will_do = {
					value = 10
					if = { limit = { gold >= 600 } add = 40 }
				}
			}
		}
	}

	phases = {
		oumma_caravan_phase = {
			is_predefined = yes
			on_phase_active = {
				if = {
					limit = { this = scope:host }
					scope:activity = { progress_activity_phase_after = { weeks = 2 } }
					trigger_event = { id = %(ns)s.0201 days = 3 }
					%(log)s
				}
			}
		}
	}

	ai_will_do = {
		value = 15
		if = { limit = { ai_zeal >= 25 } add = 25 }
		if = { limit = { NOT = { has_trait = hajjaj } } add = 25 }
		if = { limit = { NOT = { can_make_expensive_purchase_trigger = { PRICE = oumma_hajj_caravan_cost } } } add = -100 }
		add = activity_general_ai_will_do_value
	}
%(tiers)s
	ai_will_select_province = { value = 10 }
	is_location_valid = {
		custom_tooltip = {
			text = oumma_v08_location_mecca_tt
			this = title:c_mecca.title_province
		}
	}
	province_description = {
		desc = activity_oumma_hajj_caravan_province_desc
	}
	province_filter = landed_title
	ai_province_filter = landed_title
	province_filter_target = c_mecca
	max_province_icons = 1
	cost = {
		gold = {
			add = {
				value = oumma_hajj_caravan_cost
				desc = hunt_base_cost
			}
		}
	}
	ui_predicted_cost = {
		gold = oumma_hajj_caravan_cost
	}
	cooldown = { years = 5 }

	pulse_actions = {
		entries = { oumma_apa_tawaf oumma_apa_zamzam }
		chance_of_no_event = 40
	}

	max_guests = 30
	guest_invite_rules = {
		defaults = {
			1 = activity_invite_rule_oumma_pilgrims
		}
		rules = {
			2 = activity_invite_rule_oumma_scholars
			3 = activity_invite_rule_close_family
			4 = activity_invite_rule_friends
		}
	}
	can_be_activity_guest = {
		oumma_is_muslim_trigger = yes
		is_adult = yes
		is_available = yes
		in_diplomatic_range = scope:host
	}

	host_intents = {
		intents = { oumma_caravan_leader_intent oumma_pilgrim_intent reduce_stress_intent }
		default = oumma_caravan_leader_intent
	}
	guest_intents = {
		intents = { oumma_pilgrim_intent reduce_stress_intent }
		default = oumma_pilgrim_intent
	}
	guest_join_chance = {
		base = 20
		base_activity_modifier = yes
		activity_guest_shared_ai_accept_modifier = yes
		modifier = { add = 30 NOT = { has_trait = hajjaj } }
		modifier = { add = 20 has_trait = zealous }
		modifier = { add = -30 is_at_war = yes }
	}

	on_complete = {
		if = {
			limit = {
				oumma_is_muslim_trigger = yes
				location = title:c_mecca.title_province
			}
			if = {
				limit = { NOT = { has_trait = hajjaj } }
				add_trait = hajjaj
			}
			add_piety = 100
			if = {
				limit = { has_activity_intent = oumma_pilgrim_intent }
				add_piety = 50
				add_stress = -20
			}
		}
		if = {
			limit = { this = scope:host }
			add_prestige = oumma_hajj_prestige_gain
			add_character_modifier = { modifier = oumma_hajj_patron_modifier years = 5 }
			oumma_v07_change_ulema_effect = { VALUE = 5 }
			if = {
				limit = { has_activity_intent = oumma_caravan_leader_intent }
				add_prestige = 100
			}
			# Retour du hajj (0.7) : l'événement de retour se déclenche à l'arrivée à la maison
			set_variable = { name = oumma_v07_hajj_route value = flag:caravan }
			set_variable = { name = oumma_v07_hajj_done value = yes }
			hidden_effect = {
				oumma_character_catalyst_effect = { CATALYST = oumma_catalyst_hajj_caravan }
				title:c_mecca.holder ?= {
					if = {
						limit = { this != root }
						add_gold = 25
						if = {
							limit = { scope:activity = { has_activity_option = { category = oumma_caravan_style option = oumma_caravan_lavish } } }
							add_gold = 75
						}
						add_opinion = { target = root modifier = grateful_opinion opinion = 10 }
					}
				}
			}
			%(log_done)s
		}
		else_if = {
			limit = { location = title:c_mecca.title_province }
			add_opinion = { target = scope:host modifier = oumma_v08_hajj_companion_opinion }
			scope:host = { add_opinion = { target = prev modifier = oumma_v08_hajj_companion_opinion } }
		}
	}

	map_entity = "building_mena_feast_01_entity"
	header_background = "gfx/interface/illustrations/activity_header_backgrounds/activity_pilgrimage.dds"
%(bg)s%(window)s}

""" % dict(shown=IS_SHOWN, valid=IS_VALID, inval=INVALIDATED, ns=NS, log=log("caravan_arrival"),
           log_done=log("caravan_done"), tiers=AI_TIERS % (0, 120, 96, 72, 72),
           bg=background("ep2_holysite_mecca", "environment_mecca", "event:/DLC/EP2/SFX/Events/Backgrounds/evn_background_holysite_mena"),
           window=WINDOW_CHARACTERS % dict(host_anim="personality_honorable", guest_anim="prayer")))
    L.add("activity_oumma_hajj_caravan_province_desc", "La Mecque, la ville sainte", "Mecca, the holy city")
    # 0.8.2 : le jeu affiche cette clé quand une province n'est pas le titre visé (le Vanilla ne la traduit pas)
    L.add("oumma_v08_location_capital_or_district_tt", "Dans votre capitale ou une province de votre domaine qui a le quartier requis", "In your capital or a province of your domain with the required quarter")
    L.add("oumma_v08_location_capital_tt", "Dans votre capitale", "In your capital")
    L.add("oumma_v08_location_mecca_tt", "À La Mecque", "In Mecca")
    L.add("activity_filter_landed_title_blocker",
          "@warning_icon! #X [Province.GetBaronyNameExplicitlyNoTooltip] n'est #bold pas#! le lieu de cette activité#!",
          "@warning_icon! #X [Province.GetBaronyNameExplicitlyNoTooltip] is #bold not#! the place of this activity#!")
    act_loc("oumma_hajj_caravan",
            dict(name="Caravane du hajj",
                 desc="Vous conduisez une grande caravane jusqu'à La Mecque. Vos courtisans, vos vassaux et leurs gens font le pèlerinage sous votre protection.",
                 dest="La caravane se rend à La Mecque.",
                 sel="Conduire la caravane du hajj\n\nRécompenses attendues :\n$BULLET_WITH_TAB$Trait [GetTrait('hajjaj').GetName( GetNullCharacter )] pour tous les musulmans arrivés à La Mecque\n$BULLET_WITH_TAB$[prestige_i] [prestige|E], [piety_i] [piety|E] et faveur des oulémas",
                 host="$BULLET_WITH_TAB$Tous les musulmans présents à La Mecque deviennent hajji\n$BULLET_WITH_TAB$Vous gagnez du [prestige|E] et le modificateur de mécène du hajj\n$BULLET_WITH_TAB$Le maître de La Mecque reçoit de l'or et vous en est reconnaissant",
                 guest="$BULLET_WITH_TAB$Les pèlerins deviennent hajji et gagnent de la [piety|E]\n$BULLET_WITH_TAB$Les compagnons de route se lient d'amitié avec l'hôte",
                 cost="Le coût de la caravane dépend de votre rang.",
                 travel="Caravane du hajj"),
            dict(name="Hajj Caravan",
                 desc="You lead a great caravan to Mecca. Your courtiers, your vassals and their people make the pilgrimage under your protection.",
                 dest="The caravan travels to Mecca.",
                 sel="Lead the hajj caravan\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$[GetTrait('hajjaj').GetName( GetNullCharacter )] trait for every Muslim who reaches Mecca\n$BULLET_WITH_TAB$[prestige_i] [prestige|E], [piety_i] [piety|E] and ulema favour",
                 host="$BULLET_WITH_TAB$Every Muslim present in Mecca becomes a hajji\n$BULLET_WITH_TAB$You gain [prestige|E] and the hajj patron modifier\n$BULLET_WITH_TAB$The master of Mecca receives gold and is grateful",
                 guest="$BULLET_WITH_TAB$Pilgrims become hajji and gain [piety|E]\n$BULLET_WITH_TAB$Travel companions grow close to the host",
                 cost="The caravan's cost depends on your rank.",
                 travel="Hajj Caravan"))
    option_loc("oumma_caravan_style", ("Train de la caravane",), ("Caravan Style",))
    option_loc("oumma_caravan_simple", ("Caravane simple", "$EFFECT_LIST_BULLET$ Le maître de La Mecque reçoit 25 [gold|E]"),
               ("Simple Caravan", "$EFFECT_LIST_BULLET$ The master of Mecca receives 25 [gold|E]"))
    option_loc("oumma_caravan_lavish", ("Caravane somptueuse", "$EFFECT_LIST_BULLET$ Dons aux Lieux saints : le maître de La Mecque reçoit 100 [gold|E]\n\n#weak Des chameaux chargés d'eau, d'étoffes et d'or pour les pauvres de La Mecque.#!"),
               ("Lavish Caravan", "$EFFECT_LIST_BULLET$ Gifts to the Holy Places: the master of Mecca receives 100 [gold|E]\n\n#weak Camels laden with water, cloth and gold for the poor of Mecca.#!"))
    phase_loc("oumma_caravan_phase", ("Les rites du hajj", "Le tawâf autour de la Kaaba, la station à ʿArafa, la lapidation à Mina."),
              ("The Rites of the Hajj", "The tawaf around the Kaaba, the standing at Arafat, the stoning at Mina."))

    put(EVENTS, """
# Caravane du hajj : la station à ʿArafa (scope = hôte ; scope:activity)
%(ns)s.0201 = {
	type = activity_event
	title = %(ns)s.0201.t
	desc = %(ns)s.0201.desc
	theme = pilgrimage_destination
	left_portrait = { character = root animation = admiration }
	immediate = {
		%(log)s
	}
	option = { # Prier pour l'Oumma
		name = %(ns)s.0201.a
		add_piety = 100
		oumma_v07_change_ulema_effect = { VALUE = 3 }
		ai_chance = { base = 50 }
	}
	option = { # Distribuer des aumônes
		name = %(ns)s.0201.b
		trigger = { gold >= 50 }
		remove_short_term_gold = 50
		add_prestige = 100
		title:c_mecca.holder ?= {
			if = {
				limit = { this != root }
				add_opinion = { target = root modifier = grateful_opinion opinion = 10 }
			}
		}
		ai_chance = { base = 30 }
	}
	option = { # Prier pour soi
		name = %(ns)s.0201.c
		add_stress = -30
		ai_chance = { base = 20 }
	}
}
""" % dict(ns=NS, log=log("caravan_arafat")))
    L.add(NS + ".0201.t", "La station à ʿArafa", "The Standing at Arafat")
    L.add(NS + ".0201.desc", "Au neuvième jour de dhû l-hijja, toute la caravane se tient sur la plaine d'ʿArafa, vêtue de blanc, parmi des milliers de pèlerins venus de tous les pays de l'Oumma. Le soleil frappe ; les prières montent jusqu'au soir.",
          "On the ninth day of Dhu al-Hijja, the whole caravan stands on the plain of Arafat, dressed in white, among thousands of pilgrims from every land of the Ummah. The sun beats down; prayers rise until evening.")
    L.add(NS + ".0201.a", "Je prie pour l'Oumma tout entière.", "I pray for the whole Ummah.")
    L.add(NS + ".0201.b", "Je distribue des aumônes aux pèlerins pauvres.", "I give alms to the poor pilgrims.")
    L.add(NS + ".0201.c", "Je demande pardon pour mes propres fautes.", "I ask forgiveness for my own sins.")

    pulse("oumma_apa_tawaf", """		any_attending_character = {
			location = scope:province
			is_adult = yes
		}
""", """		random_attending_character = {
			limit = { location = scope:province is_adult = yes }
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_tawaf
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_piety = 20 }
		}
""", "[first.GetShortUIName|U] accomplit le tawâf autour de la Kaaba", "[first.GetShortUIName|U] performs the tawaf around the Kaaba", "public")
    pulse("oumma_apa_zamzam", """		any_attending_character = {
			location = scope:province
			is_adult = yes
		}
""", """		random_attending_character = {
			limit = { location = scope:province is_adult = yes }
			save_scope_as = first
		}
		add_activity_log_entry = {
			key = oumma_apa_zamzam
			tags = { pulse_action }
			character = scope:first
			scope:first = { add_stress = -15 }
		}
""", "[first.GetShortUIName|U] boit l'eau du puits de Zamzam", "[first.GetShortUIName|U] drinks from the well of Zamzam", "stress_loss")


###############################################################################

def write():
    for rel, parts in OUT.items():
        path = MOD / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(parts)
        if rel.startswith("events/"):
            body = "namespace = %s\n\n%s%s" % (NS, HEAD, body)
        elif not body.startswith(HEAD):
            body = HEAD + body
        path.write_text("\ufeff" + body, encoding="utf-8")
        print("écrit", rel)
    write_loc(L, "oumma_v08")


if __name__ == "__main__":
    shared()
    exams()
    sulh()
    khutba()
    hajj_caravan()
    write()
