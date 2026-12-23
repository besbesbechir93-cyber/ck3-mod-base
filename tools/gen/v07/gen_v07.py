"""Version 0.7.0 : finir les mécaniques du plan, sans DLC.

Conception : document « Oumma 0.7 : finir les mécaniques » (https://claude.ai/artifact/USPnJxJYxnCW2s9uMpAhCZ).

1. Oulémas : jauge d'approbation 0-100 (var oumma_ulema_approval sur chaque souverain musulman), cible
   calculée chaque année, paliers « Soutenu » (>= 80) et « Contesté » (< 30), fatwa hostile sous 10.
2. Califat : investiture, protecteur du calife, anti-calife, guerre de légitimité (casus belli).
3. Mamelouks : achat de jeunes garçons, formation annuelle, coup d'État à la mort du maître.
4. Hajj : choix de la caravane, 8 événements de route (3 au plus), retour.
5. Communautés protégées : part par comté (var oumma_dhimmi_share), recul selon la politique.
6. Waqfs : confiscation ; lien coût du changement d'école juridique / phase.

Écrit les fichiers oumma_v07_* de mod/ (voir write()) et les textes oumma_v07_l_<langue>.yml.
Les modifications des fichiers 0.5.4 passent par tools/gen/v06/patch_054.py.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v06"))
from loc import Loc, write_loc  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
V = "0.8.4"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v07/gen_v07.py : ne pas modifier à la main.\n"
L = Loc()
OUT = {}


def put(rel, text):
    OUT.setdefault(rel, []).append(text)


def log(event):
    return ('if = { limit = { oumma_test_log_on_trigger = yes } error_log = "OUMMA|v=%s|event=%s" debug_log_scopes = yes }'
            % (V, event))


def decision(key, body, name, desc, tt, confirm):
    """body = texte du bloc sans accolades extérieures ; name/desc/tt/confirm = (fr, en)."""
    put("common/decisions/oumma_v07_decisions.txt", "%s = {\n%s}\n\n" % (key, body))
    L.add(key, *name)
    L.add(key + "_desc", *desc)
    L.add(key + "_tooltip", *tt)
    L.add(key + "_confirm", *confirm)


def modifier(key, body, fr, en, rel="common/modifiers/oumma_v07_modifiers.txt"):
    """fr = (nom, description) en français, en = (nom, description) en anglais."""
    put(rel, "%s = {\n%s}\n\n" % (key, body))
    L.add(key, fr[0], en[0])
    L.add(key + "_desc", fr[1], en[1])


ULEMA_TRAITS = "OR = { has_trait = oumma_hafiz has_trait = oumma_talib has_trait = oumma_faqih has_trait = oumma_mujtahid }"
FRONT_FRAG_OR_CRISIS = ("OR = { oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_fragmentation } "
                        "oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_crisis } }")


###############################################################################
# 1. Oulémas
###############################################################################
def ulema():
    put("common/script_values/oumma_v07_values.txt", """
############################
# Oulémas (ULE-02), scope : personnage
############################

oumma_v07_ulema_waqf_part = {
	value = 0
	every_held_title = {
		limit = { tier = tier_county has_county_modifier = oumma_waqf_modifier }
		add = 5
	}
	max = 20
}

oumma_v07_ulema_target = {
	value = 50
	if = { limit = { employs_court_position = oumma_cadi_court_position } add = 10 }
	if = { limit = { employs_court_position = oumma_mufti_court_position } add = 10 }
	add = oumma_v07_ulema_waqf_part
	if = { limit = { has_variable = oumma_madhhab } add = 5 }
	if = { limit = { %s } add = 5 }
	if = { limit = { has_trait = hajjaj } add = 10 }
	if = { limit = { var:oumma_dhimma_policy ?= flag:strict } add = 10 }
	add = { value = piety_level multiply = 3 }
	if = { limit = { oumma_v07_muslim_war_trigger = yes } add = -15 }
	if = { limit = { has_character_modifier = oumma_v07_waqf_confiscated_modifier } add = -25 }
	if = { limit = { has_variable = oumma_v07_anticaliph } add = -15 }
	min = 0
	max = 100
}

oumma_v07_ulema_approval = {
	value = 50
	if = { limit = { has_variable = oumma_ulema_approval } value = var:oumma_ulema_approval }
}

# Chaque année la jauge parcourt un quart de l'écart avec sa cible.
oumma_v07_ulema_step = {
	value = oumma_v07_ulema_target
	subtract = oumma_v07_ulema_approval
	divide = 4
}
""" % ULEMA_TRAITS)

    put("common/scripted_triggers/oumma_v07_triggers.txt", """
# En guerre contre un autre musulman (les deux chefs de guerre sont musulmans).
oumma_v07_muslim_war_trigger = {
	is_at_war = yes
	any_character_war = {
		primary_attacker = { oumma_is_muslim_trigger = yes }
		primary_defender = { oumma_is_muslim_trigger = yes }
	}
}
""")

    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Oulémas (ULE-02)
############################

oumma_v07_ulema_init_effect = {
	if = {
		limit = { NOT = { has_variable = oumma_ulema_approval } }
		set_variable = { name = oumma_ulema_approval value = 50 }
	}
}

oumma_v07_ulema_tier_effect = {
	hidden_effect = { oumma_v07_ulema_tier_inner_effect = yes }
}

oumma_v07_ulema_tier_inner_effect = {
	remove_character_modifier = oumma_v07_ulema_supported_modifier
	remove_character_modifier = oumma_v07_ulema_contested_modifier
	if = {
		limit = { var:oumma_ulema_approval >= 80 }
		add_character_modifier = { modifier = oumma_v07_ulema_supported_modifier }
	}
	else_if = {
		limit = { var:oumma_ulema_approval < 30 }
		add_character_modifier = { modifier = oumma_v07_ulema_contested_modifier }
	}
}

# VALUE = un nombre ou le nom d'une valeur (jamais d'accolades)
oumma_v07_change_ulema_effect = {
	oumma_v07_ulema_init_effect = yes
	change_variable = { name = oumma_ulema_approval add = $VALUE$ }
	clamp_variable = { name = oumma_ulema_approval min = 0 max = 100 }
	oumma_v07_ulema_tier_effect = yes
}

# Une fois par an, chaque souverain musulman.
oumma_v07_ulema_yearly_effect = {
	oumma_v07_ulema_init_effect = yes
	# La fatwa juge l'année écoulée : on regarde la jauge AVANT qu'elle remonte vers sa cible.
	if = {
		limit = {
			var:oumma_ulema_approval < 10
			NOT = { has_character_flag = oumma_v07_hostile_fatwa_cd }
		}
		add_character_flag = { flag = oumma_v07_hostile_fatwa_cd years = 5 }
		trigger_event = oumma_ulema.0001
	}
	change_variable = { name = oumma_ulema_approval add = oumma_v07_ulema_step }
	clamp_variable = { name = oumma_ulema_approval min = 0 max = 100 }
	oumma_v07_ulema_tier_effect = yes
}
""")

    modifier("oumma_v07_ulema_supported_modifier",
             "\ticon = piety_positive\n\tmonthly_legitimacy_add = 0.5\n\tmonthly_piety_gain_mult = 0.1\n",
             ("Soutenu par les oulémas", "Les savants prêchent votre nom le vendredi. Votre pouvoir paraît juste."),
             ("Backed by the Ulema", "The scholars preach your name at Friday prayer. Your rule seems just."))
    modifier("oumma_v07_ulema_contested_modifier",
             "\ticon = piety_negative\n\tvassal_opinion = -10\n",
             ("Contesté par les oulémas", "Les savants murmurent contre vous. Vos vassaux les écoutent."),
             ("Contested by the Ulema", "The scholars murmur against you, and your vassals listen."))
    modifier("oumma_v07_hostile_fatwa_modifier",
             "\ticon = prestige_negative\n\tvassal_opinion = -20\n\tmonthly_prestige = -1\n",
             ("Fatwa hostile", "Une fatwa vous déclare indigne de gouverner. Elle circule dans tout le royaume."),
             ("Hostile Fatwa", "A fatwa declares you unfit to rule. It circulates throughout the realm."))

    put("events/oumma_v07_ulema_events.txt", """namespace = oumma_ulema

# Fatwa hostile : l'approbation des oulémas est tombée sous 10.
oumma_ulema.0001 = {
	type = character_event
	title = oumma_ulema.0001.t
	desc = oumma_ulema.0001.desc
	theme = faith
	left_portrait = { character = root animation = worry }
	immediate = {
		%s
	}
	option = {
		name = oumma_ulema.0001.a
		add_piety = -200
		oumma_v07_change_ulema_effect = { VALUE = 15 }
		ai_chance = { base = 60 modifier = { add = 30 ai_zeal >= 25 } }
	}
	option = {
		name = oumma_ulema.0001.b
		add_character_modifier = { modifier = oumma_v07_hostile_fatwa_modifier years = 10 }
		ai_chance = { base = 40 modifier = { add = 30 ai_boldness >= 25 } }
	}
}

""" % log("hostile_fatwa"))
    L.add("oumma_ulema.0001.t", "Une fatwa contre le prince", "A Fatwa Against the Prince")
    L.add("oumma_ulema.0001.desc",
          "Les oulémas de [ROOT.Char.GetPrimaryTitle.GetName] se sont réunis dans la grande mosquée. Leur avis est tombé : un prince qui méprise la Loi ne mérite pas l'obéissance des croyants.\n\nApprobation des oulémas : [ROOT.Char.MakeScope.ScriptValue('oumma_v07_ulema_approval')|0] sur 100.",
          "The ulema of [ROOT.Char.GetPrimaryTitle.GetName] have gathered in the great mosque. Their opinion is clear: a prince who scorns the Law does not deserve the obedience of the faithful.\n\nUlema approval: [ROOT.Char.MakeScope.ScriptValue('oumma_v07_ulema_approval')|0] out of 100.")
    L.add("oumma_ulema.0001.a", "Faire pénitence publiquement.", "Do public penance.")
    L.add("oumma_ulema.0001.b", "Je n'ai de comptes à rendre qu'à Dieu.", "I answer to God alone.")

    # Textes utilisés par le patch de la décision de fatwa (0.5.4)
    L.add("oumma_v07_fatwa_needs_ulema_tt",
          "Approbation des oulémas d'au moins 40 (actuelle : [GetPlayer.MakeScope.ScriptValue('oumma_v07_ulema_approval')|0])",
          "Ulema approval of at least 40 (now: [GetPlayer.MakeScope.ScriptValue('oumma_v07_ulema_approval')|0])")


###############################################################################
# 2. Califat
###############################################################################
def caliphate():
    put("common/script_values/oumma_v07_values.txt", """
############################
# Califat (CAL-02)
############################

oumma_v07_investiture_gold = 100
oumma_v07_protector_prestige = 500
oumma_v07_anticaliph_piety = 1000
""")
    put("common/scripted_triggers/oumma_v07_triggers.txt", """
oumma_v07_caliph_exists_trigger = {
	has_global_variable = oumma_main_caliph
	global_var:oumma_main_caliph ?= { is_alive = yes }
}

oumma_v07_is_protector_trigger = {
	trigger_if = {
		limit = { oumma_l01_enabled_trigger = yes }
		oumma_l01_is_protector_trigger = yes
	}
	trigger_else = {
		has_global_variable = oumma_v07_protector
		global_var:oumma_v07_protector ?= { this = root }
	}
}
""")
    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Califat (CAL-02)
############################

# Change la légitimité du calife principal : sa variable de personnage (celle que lit l'effet annuel) et la variable globale.
oumma_v07_change_legitimacy_effect = {
	if = {
		limit = {
			has_global_variable = oumma_main_caliph
			global_var:oumma_main_caliph ?= { is_alive = yes has_variable = oumma_caliph_legitimacy }
		}
		global_var:oumma_main_caliph = {
			change_variable = { name = oumma_caliph_legitimacy add = $VALUE$ }
			clamp_variable = { name = oumma_caliph_legitimacy min = 0 max = 100 }
			set_global_variable = { name = oumma_caliph_legitimacy value = var:oumma_caliph_legitimacy }
		}
	}
	else_if = {
		limit = { has_global_variable = oumma_caliph_legitimacy }
		change_global_variable = { name = oumma_caliph_legitimacy add = $VALUE$ }
		clamp_global_variable = { name = oumma_caliph_legitimacy min = 0 max = 100 }
	}
}

oumma_v07_end_anticaliph_effect = {
	remove_variable = oumma_v07_anticaliph
	remove_character_modifier = oumma_v07_anticaliph_modifier
}

# Une fois par an : contrôle du protecteur et des anti-califes devenus califes.
oumma_v07_caliphate_yearly_effect = {
	if = {
		limit = {
			has_global_variable = oumma_v07_protector
			NOT = { global_var:oumma_v07_protector ?= { is_alive = yes } }
		}
		remove_global_variable = oumma_v07_protector
	}
	else_if = {
		limit = {
			has_global_variable = oumma_v07_protector
			oumma_v07_caliph_exists_trigger = yes
			global_var:oumma_v07_protector = {
				OR = {
					is_at_war_with = global_var:oumma_main_caliph
					NOT = { faith = global_var:oumma_main_caliph.faith }
					is_independent_ruler = no
				}
			}
		}
		global_var:oumma_v07_protector = {
			remove_character_modifier = oumma_v07_caliph_protector_modifier
			oumma_v07_change_ulema_effect = { VALUE = -30 }
			trigger_event = oumma_cal.0001
		}
		remove_global_variable = oumma_v07_protector
	}
	every_living_character = {
		limit = { has_variable = oumma_v07_anticaliph oumma_is_caliph_trigger = yes }
		oumma_v07_end_anticaliph_effect = yes
	}
}

# Fin d'une guerre de légitimité. WINNER et LOSER = scope:attacker / scope:defender.
oumma_v07_legitimacy_war_end_effect = {
	if = {
		limit = { $WINNER$ = { has_variable = oumma_v07_anticaliph } }
		if = {
			limit = {
				$WINNER$ = { faith = $LOSER$.faith }
				$LOSER$ = { OR = { has_title = title:d_sunni has_title = title:d_shiite } }
			}
			if = {
				limit = { $LOSER$ = { has_title = title:d_sunni } }
				title:d_sunni = { save_scope_as = oumma_v07_caliph_title }
			}
			else = {
				title:d_shiite = { save_scope_as = oumma_v07_caliph_title }
			}
			create_title_and_vassal_change = {
				type = usurped
				save_scope_as = change
				add_claim_on_loss = yes
			}
			scope:oumma_v07_caliph_title = {
				change_title_holder = { holder = $WINNER$ change = scope:change }
			}
			resolve_title_and_vassal_change = scope:change
			$WINNER$ = {
				oumma_v07_end_anticaliph_effect = yes
				add_prestige = 500
			}
		}
		else = {
			oumma_v07_change_legitimacy_effect = { VALUE = -40 }
			$WINNER$ = { add_prestige = 300 add_piety = 300 }
		}
		$LOSER$ = { add_prestige = -300 }
	}
	else_if = {
		limit = { $LOSER$ = { has_variable = oumma_v07_anticaliph } }
		$LOSER$ = {
			oumma_v07_end_anticaliph_effect = yes
			add_piety = -500
		}
		$WINNER$ = { add_piety = 300 }
		oumma_v07_change_legitimacy_effect = { VALUE = 10 }
	}
	%s
}
""" % log("legitimacy_war_end"))

    common_shown = ("\t\toumma_muslim_ruler_trigger = yes\n\t\toumma_is_caliph_trigger = no\n"
                    "\t\tis_independent_ruler = yes\n\t\toumma_v07_caliph_exists_trigger = yes\n")
    failures = "\tis_valid_showing_failures_only = {\n\t\tis_imprisoned = no\n\t\tis_capable_adult = yes\n\t}\n"
    same_faith = ("\t\tcustom_tooltip = {\n\t\t\ttext = oumma_v07_same_faith_caliph_tt\n"
                  "\t\t\tfaith = global_var:oumma_main_caliph.faith\n\t\t}\n")
    no_war = ("\t\tcustom_tooltip = {\n\t\t\ttext = oumma_v07_not_at_war_caliph_tt\n"
              "\t\t\tNOT = { is_at_war_with = global_var:oumma_main_caliph }\n\t\t}\n")

    decision("oumma_v07_seek_investiture_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
	decision_group_type = oumma
	sort_order = 79
	ai_check_interval = 60
	is_shown = {
		oumma_l01_enabled_trigger = no
%s		highest_held_title_tier >= tier_duchy
		NOT = { has_character_modifier = oumma_v07_invested_modifier }
	}
	is_valid = {
		gold >= oumma_v07_investiture_gold
%s%s		custom_tooltip = {
			text = oumma_v07_caliph_opinion_tt
			global_var:oumma_main_caliph = { opinion = { target = root value >= -25 } }
		}
	}
%s	effect = {
		global_var:oumma_main_caliph = { save_scope_as = oumma_v07_caliph }
		pay_short_term_gold = { target = scope:oumma_v07_caliph gold = oumma_v07_investiture_gold }
		add_character_modifier = { modifier = oumma_v07_invested_modifier years = 20 }
		scope:oumma_v07_caliph = {
			add_prestige = 100
			add_opinion = { target = root modifier = respect_opinion opinion = 20 }
		}
		oumma_v07_change_legitimacy_effect = { VALUE = 2 }
		oumma_v07_change_ulema_effect = { VALUE = 5 }
		custom_tooltip = oumma_v07_seek_investiture_decision_effect_tt
		hidden_effect = { %s }
	}
	ai_potential = { is_independent_ruler = yes }
	ai_will_do = {
		base = 15
		modifier = { add = 20 ai_zeal >= 25 }
		modifier = { add = 15 oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_caliphate } }
		modifier = { factor = 0 gold < 250 }
	}
""" % (common_shown, same_faith, no_war, failures, log("investiture")),
        ("Demander l'investiture du calife", "Ask the Caliph for Investiture"),
        ("Le calife envoie un diplôme et une robe d'honneur : vos titres sont reconnus au nom de la communauté des croyants. Le calife y gagne de l'or et de la légitimité.",
         "The Caliph sends a diploma and a robe of honour: your titles are recognised in the name of the community of believers. The Caliph gains gold and legitimacy."),
        ("Souverain musulman indépendant, duc ou plus, de la foi du calife.", "Independent Muslim ruler, duke or above, of the Caliph's faith."),
        ("Demander l'investiture", "Ask for investiture"))
    L.add("oumma_v07_seek_investiture_decision_effect_tt",
          "Vous versez #V 100#! or au calife. Il gagne #V 100#! prestige et #V +2#! légitimité. Oulémas #V +5#!.",
          "You pay #V 100#! gold to the Caliph. He gains #V 100#! prestige and #V +2#! legitimacy. Ulema #V +5#!.")

    decision("oumma_v07_become_protector_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_realm.dds" }
	decision_group_type = oumma
	sort_order = 78
	ai_check_interval = 120
	is_shown = {
		oumma_l01_enabled_trigger = no
%s		highest_held_title_tier >= tier_kingdom
		NOT = { global_var:oumma_v07_protector ?= { is_alive = yes } }
	}
	is_valid = {
		prestige >= oumma_v07_protector_prestige
%s%s		custom_tooltip = {
			text = oumma_v07_stronger_than_caliph_tt
			max_military_strength > global_var:oumma_main_caliph.max_military_strength
		}
	}
%s	cost = { prestige = oumma_v07_protector_prestige }
	effect = {
		set_global_variable = { name = oumma_v07_protector value = root }
		add_character_modifier = { modifier = oumma_v07_caliph_protector_modifier }
		if = {
			limit = { NOT = { has_character_modifier = oumma_v07_invested_modifier } }
			add_character_modifier = { modifier = oumma_v07_invested_modifier years = 20 }
		}
		oumma_v07_change_legitimacy_effect = { VALUE = -10 }
		custom_tooltip = oumma_v07_become_protector_decision_effect_tt
		save_scope_as = oumma_v07_rival
		hidden_effect = {
			global_var:oumma_main_caliph = { trigger_event = oumma_cal.0003 }
			%s
		}
	}
	ai_potential = { highest_held_title_tier >= tier_kingdom }
	ai_will_do = {
		base = 10
		modifier = { add = 20 ai_ambition? = 0 }
		modifier = { factor = 0 is_at_war = yes }
	}
""".replace("		modifier = { add = 20 ai_ambition? = 0 }\n", "		modifier = { add = 20 ai_greed >= 25 }\n")
        % (common_shown, same_faith, no_war, failures, log("protector")),
        ("Devenir protecteur du calife", "Become Protector of the Caliph"),
        ("Le calife règne, mais c'est votre épée qui le garde. Les croyants vous voient comme le bras du califat, au prix de son autorité.",
         "The Caliph reigns, but your sword guards him. The faithful see you as the arm of the Caliphate, at the cost of his authority."),
        ("Roi ou plus, indépendant, plus fort que le calife. Un seul protecteur à la fois.", "King or above, independent, stronger than the Caliph. One protector at a time."),
        ("Prendre le calife sous ma garde", "Take the Caliph under my guard"))
    L.add("oumma_v07_become_protector_decision_effect_tt",
          "Vous recevez l'investiture si vous ne l'avez pas. Légitimité du calife #N -10#!. Si vous attaquez le calife, vous perdez ce statut et #N 30#! d'approbation des oulémas.",
          "You receive investiture if you lack it. Caliph legitimacy #N -10#!. If you attack the Caliph, you lose this status and #N 30#! ulema approval.")

    decision("oumma_v07_renounce_protector_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_realm.dds" }
	decision_group_type = oumma
	sort_order = 77
	ai_check_interval = 0
	is_shown = { oumma_l01_enabled_trigger = no oumma_v07_is_protector_trigger = yes }
	is_valid = { always = yes }
	effect = {
		remove_character_modifier = oumma_v07_caliph_protector_modifier
		remove_global_variable = oumma_v07_protector
	}
	ai_will_do = { base = 0 }
""",
        ("Renoncer à la protection du calife", "Renounce the Caliph's Protection"),
        ("Vous rendez au calife la garde de sa personne.", "You hand the Caliph back the keeping of his person."),
        ("Vous êtes protecteur du calife.", "You are Protector of the Caliph."),
        ("Renoncer", "Renounce"))

    decision("oumma_v07_proclaim_anticaliph_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_major_religion.dds" }
	decision_group_type = oumma
	sort_order = 76
	ai_check_interval = 120
	is_shown = {
%s		highest_held_title_tier >= tier_kingdom
		NOT = { has_variable = oumma_v07_anticaliph }
		oumma_v07_is_protector_trigger = no
	}
	is_valid = {
		piety >= oumma_v07_anticaliph_piety
		custom_tooltip = {
			text = oumma_v07_anticaliph_phase_tt
			%s
		}
	}
%s	cost = { piety = oumma_v07_anticaliph_piety }
	effect = {
		set_variable = { name = oumma_v07_anticaliph value = yes }
		add_character_modifier = { modifier = oumma_v07_anticaliph_modifier }
		oumma_v07_change_legitimacy_effect = { VALUE = -15 }
		if = {
			limit = { has_global_variable = oumma_unity }
			change_global_variable = { name = oumma_unity add = -15 }
			clamp_global_variable = { name = oumma_unity min = 0 max = 100 }
		}
		if = {
			limit = { has_global_variable = oumma_united_years }
			set_global_variable = { name = oumma_united_years value = 0 }
		}
		custom_tooltip = oumma_v07_proclaim_anticaliph_decision_effect_tt
		save_scope_as = oumma_v07_rival
		global_var:oumma_main_caliph = {
			add_opinion = { target = root modifier = angry_opinion opinion = -50 }
			hidden_effect = { trigger_event = oumma_cal.0002 }
		}
		hidden_effect = { %s }
	}
	ai_potential = { highest_held_title_tier >= tier_kingdom }
	ai_will_do = {
		base = 0
		modifier = { add = 15 ai_zeal >= 50 }
		modifier = { add = 10 ai_boldness >= 50 }
		modifier = { factor = 0 is_at_war = yes }
		modifier = { factor = 0 max_military_strength < global_var:oumma_main_caliph.max_military_strength }
	}
""" % (common_shown, FRONT_FRAG_OR_CRISIS, failures, log("anticaliph")),
        ("Se proclamer calife", "Proclaim Yourself Caliph"),
        ("Le calife de Bagdad n'est plus qu'une ombre. Vous montez en chaire et faites dire la khutba en votre nom : un second calife se dresse face au premier.",
         "The Caliph in Baghdad is but a shadow. You climb the minbar and have the khutba said in your name: a second Caliph rises against the first."),
        ("Roi ou plus, indépendant, pendant une Fragmentation ou une Crise de votre front.", "King or above, independent, while your front is in Fragmentation or Crisis."),
        ("Je suis le commandeur des croyants", "I am the Commander of the Faithful"))
    L.add("oumma_v07_proclaim_anticaliph_decision_effect_tt",
          "Unité de l'Oumma #N -15#!, années d'unité remises à zéro, légitimité du calife #N -15#!. Vous et le calife pouvez vous déclarer une #V guerre de légitimité#!. Oulémas #N -15#! tant que dure votre titre.",
          "Unity of the Ummah #N -15#!, years of unity reset, Caliph legitimacy #N -15#!. You and the Caliph may declare a #V war of legitimacy#! on each other. Ulema #N -15#! while you keep the title.")

    decision("oumma_v07_renounce_anticaliph_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_major_religion.dds" }
	decision_group_type = oumma
	sort_order = 75
	ai_check_interval = 120
	is_shown = { has_variable = oumma_v07_anticaliph }
	is_valid = { is_at_war = no }
	effect = {
		oumma_v07_end_anticaliph_effect = yes
		add_prestige = -200
	}
	ai_will_do = {
		base = 0
		modifier = { add = 20 global_var:oumma_main_caliph ?= { max_military_strength > root.max_military_strength } }
	}
""",
        ("Renoncer au titre de calife", "Renounce the Caliphal Title"),
        ("Vous reconnaissez le calife de Bagdad. Vos prétentions s'éteignent.", "You recognise the Caliph in Baghdad. Your claims fade away."),
        ("Vous êtes anti-calife et vous n'êtes pas en guerre.", "You are an anti-caliph and not at war."),
        ("Se soumettre", "Submit"))

    for k, fr, en in [
        ("oumma_v07_same_faith_caliph_tt", "Vous partagez la foi du calife", "You share the Caliph's faith"),
        ("oumma_v07_not_at_war_caliph_tt", "Vous n'êtes pas en guerre contre le calife", "You are not at war with the Caliph"),
        ("oumma_v07_caliph_opinion_tt", "Le calife ne vous déteste pas (opinion d'au moins -25)", "The Caliph does not hate you (opinion of at least -25)"),
        ("oumma_v07_stronger_than_caliph_tt", "Votre armée est plus forte que celle du calife", "Your army is stronger than the Caliph's"),
        ("oumma_v07_anticaliph_phase_tt", "Votre front est en Fragmentation ou en Crise", "Your front is in Fragmentation or Crisis"),
    ]:
        L.add(k, fr, en)

    modifier("oumma_v07_invested_modifier", "\ticon = prestige_positive\n\tvassal_opinion = 10\n\tmonthly_legitimacy_add = 0.3\n",
             ("Investi par le calife", "Le diplôme du calife confirme vos titres. Vos vassaux le savent."),
             ("Invested by the Caliph", "The Caliph's diploma confirms your titles. Your vassals know it."))
    modifier("oumma_v07_caliph_protector_modifier", "\ticon = martial_positive\n\tmonthly_prestige = 1\n\tvassal_opinion = 10\n",
             ("Protecteur du calife", "Votre épée garde le commandeur des croyants."),
             ("Protector of the Caliph", "Your sword guards the Commander of the Faithful."))
    modifier("oumma_v07_anticaliph_modifier", "\ticon = piety_positive\n\tmonthly_piety = 1\n\tsame_faith_opinion = -5\n",
             ("Anti-calife", "Vous vous dites commandeur des croyants. Une partie de la communauté vous suit, l'autre vous maudit."),
             ("Anti-Caliph", "You claim to be Commander of the Faithful. Part of the community follows you, the rest curses you."))

    # Événements de notification
    ev = []
    for eid, theme, anim, fr, en in [
        ("0001", "faith", "anger", ("Le protecteur déchu", "Vous avez porté les armes contre le calife que vous deviez protéger. Les oulémas parlent de trahison et votre titre de protecteur vous est retiré.", "Le serment est rompu."),
         ("The Fallen Protector", "You took up arms against the Caliph you swore to protect. The ulema speak of treason and your title of protector is withdrawn.", "The oath is broken.")),
        ("0002", "faith", "anger", ("Un second calife", "[oumma_v07_rival.GetTitledFirstName] fait dire la khutba en son nom et se dit commandeur des croyants. La communauté se déchire.", "Il paiera cette insolence."),
         ("A Second Caliph", "[oumma_v07_rival.GetTitledFirstName] has the khutba said in their name and claims to be Commander of the Faithful. The community is torn.", "They will pay for this insolence.")),
        ("0003", "faith", "worry", ("Un protecteur à la cour", "[oumma_v07_rival.GetTitledFirstName] se déclare protecteur du califat. Sa garde entoure désormais votre palais.", "Que Dieu nous garde de nos gardiens."),
         ("A Protector at Court", "[oumma_v07_rival.GetTitledFirstName] declares themselves protector of the Caliphate. Their guard now surrounds your palace.", "May God guard us from our guardians.")),
    ]:
        rival = ""
        ev.append("""oumma_cal.%s = {
	type = character_event
	title = oumma_cal.%s.t
	desc = oumma_cal.%s.desc
	theme = %s
	left_portrait = { character = root animation = %s }
%s	option = { name = oumma_cal.%s.a }
}

""" % (eid, eid, eid, theme, anim, rival, eid))
        L.add("oumma_cal.%s.t" % eid, fr[0], en[0])
        L.add("oumma_cal.%s.desc" % eid, fr[1], en[1])
        L.add("oumma_cal.%s.a" % eid, fr[2], en[2])
    put("events/oumma_v07_caliph_events.txt", "namespace = oumma_cal\n\n" + "".join(ev))

    # Casus belli
    put("common/casus_belli_types/oumma_v07_casus_belli.txt", """
# Guerre de légitimité : entre le calife principal et un anti-calife, dans les deux sens. Aucun titre visé.
oumma_v07_legitimacy_war = {
	icon = excommunication
	group = religious
	allow_hostages = no
	target_titles = none
	ignore_effect = change_title_holder

	allowed_for_character = {
		OR = {
			has_variable = oumma_v07_anticaliph
			oumma_is_caliph_trigger = yes
		}
	}
	allowed_against_character = {
		has_global_variable = oumma_main_caliph
		OR = {
			AND = {
				scope:attacker = { has_variable = oumma_v07_anticaliph }
				scope:defender = global_var:oumma_main_caliph
			}
			AND = {
				scope:attacker = global_var:oumma_main_caliph
				scope:defender = { has_variable = oumma_v07_anticaliph }
			}
		}
	}
	valid_to_start = { always = yes }
	should_invalidate = {
		NOR = {
			scope:attacker = { has_variable = oumma_v07_anticaliph }
			scope:defender = { has_variable = oumma_v07_anticaliph }
		}
	}
	on_invalidated_desc = oumma_v07_legitimacy_war_invalidated

	cost = {
		piety = {
			add = {
				value = 200
				desc = CB_BASE_COST
			}
		}
	}

	on_declaration = {
		on_declared_war = yes
	}

	on_victory_desc = oumma_v07_legitimacy_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		oumma_v07_legitimacy_war_end_effect = { WINNER = scope:attacker LOSER = scope:defender }
	}

	on_white_peace_desc = oumma_v07_legitimacy_war_white_peace_desc
	on_white_peace = {
		on_white_peace_effect = yes
	}

	on_defeat_desc = oumma_v07_legitimacy_war_defeat_desc
	on_defeat = {
		on_defeat_aggressive_war_effect = yes
		oumma_v07_legitimacy_war_end_effect = { WINNER = scope:defender LOSER = scope:attacker }
	}

	transfer_behavior = transfer
	on_primary_attacker_death = invalidate
	on_primary_defender_death = invalidate
	attacker_allies_inherit = no
	defender_allies_inherit = no

	war_name = "OUMMA_V07_LEGITIMACY_WAR_NAME"
	war_name_base = "OUMMA_V07_LEGITIMACY_WAR_NAME_BASE"
	cb_name = "OUMMA_V07_LEGITIMACY_WAR_NAME"
	interface_priority = 80
	attacker_wargoal_percentage = 0.8
}
""")
    for k, fr, en in [
        ("oumma_v07_legitimacy_war", "Guerre de légitimité", "War of Legitimacy"),
        ("oumma_v07_legitimacy_war_desc", "Le calife et l'anti-calife s'affrontent pour le titre de commandeur des croyants.", "The Caliph and the anti-caliph fight for the title of Commander of the Faithful."),
        ("OUMMA_V07_LEGITIMACY_WAR_NAME", "$oumma_v07_legitimacy_war$", "$oumma_v07_legitimacy_war$"),
        ("OUMMA_V07_LEGITIMACY_WAR_NAME_BASE", "$oumma_v07_legitimacy_war$", "$oumma_v07_legitimacy_war$"),
        ("oumma_v07_legitimacy_war_invalidated", "Guerre de légitimité annulée : plus d'anti-calife.", "War of legitimacy invalidated: no anti-caliph left."),
        ("oumma_v07_legitimacy_war_victory_desc", "Si l'anti-calife gagne et partage la foi du calife, il prend le titre califal ; sinon le calife perd 40 de légitimité. Si le calife gagne, l'anti-calife perd son titre et 500 piété.",
         "If the anti-caliph wins and shares the Caliph's faith, they take the caliphal title; otherwise the Caliph loses 40 legitimacy. If the Caliph wins, the anti-caliph loses the title and 500 piety."),
        ("oumma_v07_legitimacy_war_white_peace_desc", "Les deux califes restent face à face.", "Both caliphs remain face to face."),
        ("oumma_v07_legitimacy_war_defeat_desc", "L'agresseur est vaincu : s'il était anti-calife, il perd son titre et 500 piété.", "The aggressor is defeated: if they were the anti-caliph, they lose the title and 500 piety."),
    ]:
        L.add(k, fr, en)


###############################################################################
# 3. Mamelouks
###############################################################################
MAM_CULTURES = [("turkish", 30), ("kipchak", 25), ("cuman", 15), ("alan", 15), ("georgian", 15)]


def mamluks():
    put("common/script_values/oumma_v07_values.txt", """
############################
# Mamelouks (MAM-02)
############################

oumma_v07_mamluk_boys_cost = {
	value = 75
	multiply = oumma_link_mamluk_cost_mult
}

oumma_v07_mamluk_count = {
	value = 0
	every_courtier = {
		limit = { oumma_v07_coup_candidate_trigger = yes }
		add = 1
	}
}

oumma_v07_mamluk_power = {
	value = martial
	add = prowess
}

# Risque de coup en pourcentage (scope : héritier devenu souverain)
oumma_v07_coup_chance = {
	value = oumma_v07_mamluk_count
	multiply = 5
	if = { limit = { OR = { age < 16 martial < 8 } } add = 20 }
	if = { limit = { has_trait = oumma_mamluk_origin } add = -20 }
	min = 0
	max = 60
}

# 0.8.4 : prix de la loyauté des mamelouks (scope : héritier)
oumma_v07_coup_bribe_cost = {
	value = oumma_v07_mamluk_count
	multiply = 50
	min = 100
}

# 0.8.4 : chance de réussir la purge (scope : héritier)
oumma_v07_purge_chance = {
	value = 50
	add = martial
	add = intrigue
	subtract = scope:oumma_v07_usurper.martial
	min = 20
	max = 85
}
oumma_v07_purge_fail_chance = {
	value = oumma_v07_purge_chance
	multiply = -1
}

# 0.8.4 : armée de la révolte (scope : héritier, avant le départ des mamelouks)
oumma_v07_revolt_levies = {
	value = oumma_v07_mamluk_count
	multiply = 150
	add = 300
	max = 2000
}
oumma_v07_revolt_heavy = {
	value = oumma_v07_mamluk_count
	multiply = 20
	min = 20
	max = 200
}
oumma_v07_revolt_light = {
	value = oumma_v07_mamluk_count
	multiply = 30
	min = 30
	max = 300
}
""")
    put("common/scripted_triggers/oumma_v07_triggers.txt", """
oumma_v07_coup_candidate_trigger = {
	has_trait = oumma_mamluk_origin
	is_adult = yes
	is_ruler = no
	is_imprisoned = no
	is_alive = yes
}
""")
    branches = "".join("\t\t%d = { oumma_v07_create_mamluk_boy_effect = { CULTURE = %s } }\n" % (w, c) for c, w in MAM_CULTURES)
    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Mamelouks (MAM-02)
############################

oumma_v07_buy_mamluk_boy_effect = {
	random_list = {
%s	}
}

oumma_v07_create_mamluk_boy_effect = {
	create_character = {
		employer = root
		age = { 10 12 }
		gender_female_chance = 0
		faith = root.faith
		culture = culture:$CULTURE$
		dynasty = none
		martial = { 4 8 }
		prowess = { 4 8 }
		random_traits = yes
		save_scope_as = oumma_v07_new_mamluk
	}
	scope:oumma_v07_new_mamluk = {
		add_character_flag = oumma_v07_mamluk_trainee
	}
	add_to_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_v07_new_mamluk }
}

# Une fois par an, sur le maître : +1 prouesse ou martial, et à 16 ans le trait Mamelouk d'origine.
oumma_v07_mamluk_training_effect = {
	if = {
		limit = { has_variable_list = oumma_v07_mamluk_trainees }
		every_in_list = {
			variable = oumma_v07_mamluk_trainees
			if = {
				limit = {
					OR = {
						is_alive = no
						NOT = { employer ?= root }
					}
				}
				add_to_temporary_list = oumma_v07_mam_done
			}
			else = {
				random_list = {
					50 = { add_prowess_skill = 1 }
					50 = { add_martial_skill = 1 }
				}
				if = {
					limit = { age >= 16 }
					if = {
						limit = { NOT = { has_trait = oumma_mamluk_origin } }
						add_trait = oumma_mamluk_origin
					}
					remove_character_flag = oumma_v07_mamluk_trainee
					add_opinion = { target = root modifier = oumma_v07_mamluk_bond_opinion }
					add_to_temporary_list = oumma_v07_mam_done
				}
			}
		}
		every_in_list = {
			list = oumma_v07_mam_done
			root = { remove_list_variable = { name = oumma_v07_mamluk_trainees target = prev } }
		}
	}
}

oumma_v07_try_coup_effect = {
	ordered_courtier = {
		limit = { oumma_v07_coup_candidate_trigger = yes }
		order_by = oumma_v07_mamluk_power
		save_scope_as = oumma_v07_usurper
	}
	if = {
		limit = { exists = scope:oumma_v07_usurper }
		# 0.8.4 : l'héritier est d'abord prévenu et choisit (oumma_mam.0004)
		trigger_event = oumma_mam.0004
	}
}

# root = héritier devenu souverain, scope:oumma_v07_usurper = le mamelouk le plus fort.
oumma_v07_mamluk_coup_effect = {
	save_scope_as = oumma_v07_deposed
	capital_county = { save_scope_as = oumma_v07_coup_county }
	primary_title = { save_scope_as = oumma_v07_coup_title }
	scope:oumma_v07_usurper = {
		if = {
			limit = { is_lowborn = yes }
			create_dynasty = { spread_to_descendants = yes }
		}
	}
	create_title_and_vassal_change = {
		type = usurped
		save_scope_as = change
		add_claim_on_loss = yes
	}
	scope:oumma_v07_coup_county = {
		change_title_holder = { holder = scope:oumma_v07_usurper change = scope:change take_baronies = yes }
	}
	if = {
		limit = { scope:oumma_v07_coup_title.tier > tier_county }
		scope:oumma_v07_coup_title = {
			change_title_holder_include_vassals = { holder = scope:oumma_v07_usurper change = scope:change }
		}
	}
	resolve_title_and_vassal_change = scope:change
	scope:oumma_v07_usurper = {
		add_gold = 100
		add_prestige = 200
		add_character_modifier = { modifier = oumma_v07_mamluk_sultan_modifier years = 10 }
		trigger_event = oumma_mam.0002
	}
	trigger_event = oumma_mam.0003
	%s
}

# 0.8.4 : révolte armée. root = héritier, scope:oumma_v07_usurper = chef des mamelouks.
# Un seul comté : pas de guerre possible sans le perdre, le mamelouk s'impose comme atabeg.
oumma_v07_mamluk_revolt_effect = {
	if = {
		limit = { NOT = { any_held_title = { tier = tier_county count >= 2 } } }
		add_character_modifier = { modifier = oumma_v07_atabeg_ward_modifier years = 10 }
		scope:oumma_v07_usurper = {
			add_gold = 100
			add_prestige = 150
			add_character_modifier = { modifier = oumma_v07_atabeg_modifier years = 10 }
		}
	}
	else = {
		save_scope_as = oumma_v07_deposed
		capital_county = { save_scope_as = oumma_v07_coup_county }
		primary_title = { save_scope_as = oumma_v07_coup_title }
		save_scope_value_as = { name = oumma_v07_revolt_levies value = oumma_v07_revolt_levies }
		save_scope_value_as = { name = oumma_v07_revolt_heavy value = oumma_v07_revolt_heavy }
		save_scope_value_as = { name = oumma_v07_revolt_light value = oumma_v07_revolt_light }
		scope:oumma_v07_usurper = {
			if = {
				limit = { is_lowborn = yes }
				create_dynasty = { spread_to_descendants = yes }
			}
		}
		create_title_and_vassal_change = {
			type = usurped
			save_scope_as = change
			add_claim_on_loss = yes
		}
		scope:oumma_v07_coup_county = {
			change_title_holder = { holder = scope:oumma_v07_usurper change = scope:change take_baronies = yes }
		}
		resolve_title_and_vassal_change = scope:change
		if = {
			limit = { scope:oumma_v07_usurper = { is_independent_ruler = no } }
			create_title_and_vassal_change = {
				type = independency
				save_scope_as = change
			}
			scope:oumma_v07_usurper = {
				becomes_independent = { change = scope:change }
			}
			resolve_title_and_vassal_change = scope:change
		}
		scope:oumma_v07_usurper = {
			set_variable = { name = oumma_v07_revolt_title value = scope:oumma_v07_coup_title }
			set_variable = { name = oumma_v07_revolt_county value = scope:oumma_v07_coup_county }
			add_gold = 100
			add_character_modifier = { modifier = oumma_v07_mamluk_sultan_modifier years = 10 }
			spawn_army = {
				levies = scope:oumma_v07_revolt_levies
				men_at_arms = { type = armored_horsemen men = scope:oumma_v07_revolt_heavy }
				men_at_arms = { type = light_horsemen men = scope:oumma_v07_revolt_light }
				location = scope:oumma_v07_coup_county.title_province
				name = oumma_v07_mamluk_army
			}
			start_war = {
				casus_belli = oumma_v07_mamluk_revolt_war
				target = root
			}
			trigger_event = oumma_mam.0005
		}
		trigger_event = oumma_mam.0006
		%s
	}
}
""" % (branches, log("mamluk_coup"), log("mamluk_revolt")))

    put("common/opinion_modifiers/oumma_v07_opinions.txt", HEAD + """
oumma_v07_mamluk_bond_opinion = {
	opinion = 40
}

oumma_v07_mamluk_paid_opinion = {
	opinion = 25
	decaying = yes
	years = 10
}

oumma_v07_mamluk_purge_opinion = {
	opinion = -30
	decaying = yes
	years = 10
}
""")
    L.add("oumma_v07_mamluk_bond_opinion", "A formé ce mamelouk", "Trained this mamluk")
    L.add("oumma_v07_mamluk_paid_opinion", "A payé notre loyauté", "Paid for our loyalty")
    L.add("oumma_v07_mamluk_purge_opinion", "A purgé nos frères mamelouks", "Purged our mamluk brothers")

    modifier("oumma_v07_mamluk_sultan_modifier", "\ticon = martial_positive\n\tmartial = 2\n\tlevy_size = 0.1\n\tgeneral_opinion = -10\n",
             ("Sultan mamelouk", "Esclave hier, maître aujourd'hui : l'armée vous a porté au pouvoir, la noblesse ne vous le pardonne pas."),
             ("Mamluk Sultan", "A slave yesterday, a master today: the army raised you to power, and the nobility will not forgive it."))
    modifier("oumma_v07_atabeg_ward_modifier", "\ticon = prestige_negative\n\tdomain_tax_mult = -0.2\n\tmonthly_prestige_gain_mult = -0.2\n\tlevy_size = -0.1\n",
             ("Sous la tutelle d'un atabeg", "Un régent mamelouk gouverne en votre nom : une part de vos revenus et de vos troupes passe par ses mains."),
             ("Under an Atabeg's Tutelage", "A mamluk regent governs in your name: part of your income and your troops pass through his hands."))
    modifier("oumma_v07_atabeg_modifier", "\ticon = martial_positive\n\tmartial = 2\n\tprowess = 2\n\tmonthly_prestige = 1\n",
             ("Atabeg", "Régent mamelouk du jeune souverain, maître de l'armée et de la citadelle."),
             ("Atabeg", "Mamluk regent of the young ruler, master of the army and the citadel."))

    decision("oumma_v07_buy_mamluk_boys_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_recruitment.dds" }
	decision_group_type = oumma
	sort_order = 58
	ai_check_interval = 60
	cooldown = { years = 3 }
	is_shown = {
		oumma_muslim_ruler_trigger = yes
		highest_held_title_tier >= tier_duchy
		has_variable = oumma_mamluk_market
	}
	is_valid = { gold >= oumma_v07_mamluk_boys_cost }
	is_valid_showing_failures_only = {
		is_imprisoned = no
		is_capable_adult = yes
	}
	cost = { gold = oumma_v07_mamluk_boys_cost }
	effect = {
		custom_tooltip = oumma_v07_buy_mamluk_boys_decision_effect_tt
		hidden_effect = {
			oumma_v07_buy_mamluk_boy_effect = yes
			oumma_v07_buy_mamluk_boy_effect = yes
			oumma_v07_buy_mamluk_boy_effect = yes
			%s
		}
	}
	ai_potential = { highest_held_title_tier >= tier_duchy }
	ai_will_do = {
		base = 10
		modifier = { add = 20 oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_fragmentation } }
		modifier = { add = 20 oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_sultans } }
		modifier = { factor = 0 gold < 300 }
	}
""" % log("mamluk_boys"),
        ("Acheter de jeunes mamelouks", "Buy Young Mamluks"),
        ("Les marchands du Caucase et de la steppe amènent des garçons de dix à douze ans. Élevés à votre cour, formés aux armes, ils ne connaîtront que vous.",
         "Merchants from the Caucasus and the steppe bring boys aged ten to twelve. Raised at your court and trained in arms, they will know no one but you."),
        ("Duc ou plus, marché aux mamelouks ouvert.", "Duke or above, with the mamluk market open."),
        ("Les acheter", "Buy them"))
    L.add("oumma_v07_buy_mamluk_boys_decision_effect_tt",
          "#V 3#! garçons turcs, kiptchaks, coumans, alains ou géorgiens rejoignent votre cour. Chaque année ils gagnent #V +1#! en prouesse ou en martial. À 16 ans ils deviennent #V Mamelouk d'origine#! et vous sont très attachés. Attention : à votre mort, des mamelouks puissants peuvent se soulever contre votre héritier, qui pourra les acheter, les purger, accepter un régent ou les combattre.",
          "#V 3#! Turkic, Kipchak, Cuman, Alan or Georgian boys join your court. Each year they gain #V +1#! prowess or martial. At 16 they become #V Mamluk Born#! and are deeply attached to you. Beware: at your death, powerful mamluks may rise against your heir, who can buy them, purge them, accept a regent or fight them.")

    put("events/oumma_v07_mamluk_events.txt", """namespace = oumma_mam

# Un jour après la mort d'un souverain musulman : ses mamelouks tentent-ils un coup ? (root = héritier)
oumma_mam.0001 = {
	hidden = yes
	trigger = {
		is_ruler = yes
		exists = capital_county
		oumma_v07_mamluk_count >= 1
	}
	immediate = {
		if = {
			limit = { has_character_flag = oumma_v07_debug_force_coup }
			remove_character_flag = oumma_v07_debug_force_coup
			oumma_v07_try_coup_effect = yes
		}
		else = {
			random = {
				chance = oumma_v07_coup_chance
				oumma_v07_try_coup_effect = yes
			}
		}
	}
}

oumma_mam.0002 = {
	type = character_event
	title = oumma_mam.0002.t
	desc = oumma_mam.0002.desc
	theme = war
	left_portrait = { character = root animation = personality_bold }
	right_portrait = { character = scope:oumma_v07_deposed animation = fear }
	option = { name = oumma_mam.0002.a }
}

oumma_mam.0003 = {
	type = character_event
	title = oumma_mam.0003.t
	desc = oumma_mam.0003.desc
	theme = war
	left_portrait = { character = root animation = anger }
	right_portrait = { character = scope:oumma_v07_usurper animation = personality_bold }
	option = { name = oumma_mam.0003.a }
}

# 0.8.4 : l'héritier est prévenu et choisit. root = héritier, scope:oumma_v07_usurper = chef des mamelouks.
oumma_mam.0004 = {
	type = character_event
	title = oumma_mam.0004.t
	desc = oumma_mam.0004.desc
	theme = war
	left_portrait = { character = root animation = worry }
	right_portrait = { character = scope:oumma_v07_usurper animation = scheme }
	trigger = {
		exists = scope:oumma_v07_usurper
		scope:oumma_v07_usurper = {
			is_alive = yes
			is_imprisoned = no
			employer ?= root
		}
	}

	# Acheter leur loyauté
	option = {
		name = oumma_mam.0004.a
		trigger = { gold >= oumma_v07_coup_bribe_cost }
		remove_short_term_gold = oumma_v07_coup_bribe_cost
		every_courtier = {
			limit = { oumma_v07_coup_candidate_trigger = yes }
			add_opinion = { target = root modifier = oumma_v07_mamluk_paid_opinion }
		}
		scope:oumma_v07_usurper = { add_gold = 50 }
		custom_tooltip = oumma_mam.0004.a.tt
		hidden_effect = { %s }
		ai_chance = {
			base = 50
			modifier = { add = 20 ai_greed < 0 }
		}
	}

	# Les purger
	option = {
		name = oumma_mam.0004.b
		custom_tooltip = oumma_mam.0004.b.tt
		random_list = {
			0 = {
				modifier = { add = oumma_v07_purge_chance }
				desc = oumma_mam.0004.b.success
				show_chance = yes
				imprison = { target = scope:oumma_v07_usurper type = dungeon }
				add_dread = 15
				every_courtier = {
					limit = {
						oumma_v07_coup_candidate_trigger = yes
						NOT = { this = scope:oumma_v07_usurper }
					}
					add_opinion = { target = root modifier = oumma_v07_mamluk_purge_opinion }
				}
			}
			100 = {
				modifier = { add = oumma_v07_purge_fail_chance }
				desc = oumma_mam.0004.b.failure
				show_chance = yes
				oumma_v07_mamluk_revolt_effect = yes
			}
		}
		hidden_effect = { %s }
		ai_chance = {
			base = 20
			modifier = { add = 30 ai_boldness >= 25 }
			modifier = { add = 20 ai_vengefulness >= 25 }
		}
	}

	# Accepter un atabeg
	option = {
		name = oumma_mam.0004.c
		add_character_modifier = { modifier = oumma_v07_atabeg_ward_modifier years = 10 }
		scope:oumma_v07_usurper = {
			add_gold = 100
			add_prestige = 150
			add_character_modifier = { modifier = oumma_v07_atabeg_modifier years = 10 }
			add_opinion = { target = root modifier = oumma_v07_mamluk_paid_opinion }
		}
		hidden_effect = { %s }
		ai_chance = {
			base = 20
			modifier = { add = 40 age < 16 }
			modifier = { add = 20 martial < 8 }
			modifier = { add = 20 ai_boldness < 0 }
		}
	}

	# Refuser
	option = {
		name = oumma_mam.0004.d
		custom_tooltip = oumma_mam.0004.d.tt
		oumma_v07_mamluk_revolt_effect = yes
		ai_chance = {
			base = 5
			modifier = { add = 20 ai_boldness >= 50 }
		}
	}
}

oumma_mam.0005 = {
	type = character_event
	title = oumma_mam.0005.t
	desc = oumma_mam.0005.desc
	theme = war
	left_portrait = { character = root animation = personality_bold }
	right_portrait = { character = scope:oumma_v07_deposed animation = anger }
	option = { name = oumma_mam.0005.a }
}

oumma_mam.0006 = {
	type = character_event
	title = oumma_mam.0006.t
	desc = oumma_mam.0006.desc
	theme = war
	left_portrait = { character = root animation = anger }
	right_portrait = { character = scope:oumma_v07_usurper animation = personality_bold }
	option = { name = oumma_mam.0006.a }
}
""" % (log("mamluk_bribe"), log("mamluk_purge"), log("mamluk_atabeg")))
    for k, fr, en in [
        ("oumma_mam.0002.t", "Le coup des mamelouks", "The Mamluk Coup"),
        ("oumma_mam.0002.desc", "Le vieux maître est mort. Ses mamelouks se sont tournés vers vous : vous êtes le plus fort d'entre eux. Avant l'aube, la citadelle était à vous, et [oumma_v07_deposed.GetTitledFirstName] fuyait.",
         "The old master is dead. His mamluks turned to you: you are the strongest of them. Before dawn the citadel was yours, and [oumma_v07_deposed.GetTitledFirstName] was fleeing."),
        ("oumma_mam.0002.a", "L'épée ne connaît pas de naissance.", "The sword knows no birth."),
        ("oumma_mam.0003.t", "Trahis par les mamelouks", "Betrayed by the Mamluks"),
        ("oumma_mam.0003.desc", "Le corps de votre prédécesseur était à peine froid que ses mamelouks ont pris la citadelle. [oumma_v07_usurper.GetTitledFirstName] tient votre capitale et votre titre principal. Il vous reste vos prétentions.",
         "Your predecessor's body was barely cold when his mamluks seized the citadel. [oumma_v07_usurper.GetTitledFirstName] holds your capital and your primary title. You still have your claims."),
        ("oumma_mam.0003.a", "Je reprendrai ce qui est à moi.", "I will take back what is mine."),
        ("oumma_mam.0004.t", "Les mamelouks s'agitent", "The Mamluks Stir"),
        ("oumma_mam.0004.desc", "Votre prédécesseur est mort, et ses mamelouks ne vous doivent rien. Un fidèle vous prévient : [oumma_v07_usurper.GetTitledFirstName], le plus fort d'entre eux, rassemble ses frères d'armes et parle de prendre la citadelle. Il faut agir avant qu'ils ne le fassent.",
         "Your predecessor is dead, and his mamluks owe you nothing. A loyal servant warns you: [oumma_v07_usurper.GetTitledFirstName], the strongest of them, is gathering his brothers in arms and talks of seizing the citadel. You must act before they do."),
        ("oumma_mam.0004.a", "Acheter leur loyauté.", "Buy their loyalty."),
        ("oumma_mam.0004.a.tt", "Les mamelouks restent à votre service et vous en sont reconnaissants.", "The mamluks stay in your service and are grateful to you."),
        ("oumma_mam.0004.b", "Les faire arrêter avant qu'ils ne frappent.", "Arrest them before they strike."),
        ("oumma_mam.0004.b.tt", "Vos chances dépendent de votre #V martial#! et de votre #V intrigue#!, face au martial de leur chef.", "Your odds depend on your #V martial#! and #V intrigue#!, against their leader's martial."),
        ("oumma_mam.0004.b.success", "Le chef est jeté au cachot, les autres mamelouks vous craignent et vous en veulent.", "Their leader is thrown in the dungeon; the other mamluks fear and resent you."),
        ("oumma_mam.0004.b.failure", "Prévenus, les mamelouks se soulèvent : ils prennent votre capitale et vous font la guerre.", "Forewarned, the mamluks rise: they seize your capital and wage war on you."),
        ("oumma_mam.0004.c", "Le nommer atabeg, régent à mes côtés.", "Name him atabeg, regent at my side."),
        ("oumma_mam.0004.d", "Qu'ils viennent, s'ils l'osent !", "Let them come, if they dare!"),
        ("oumma_mam.0004.d.tt", "Les mamelouks se soulèvent : ils prennent votre capitale et vous font la guerre. Vainquez-les pour la reprendre ; s'ils gagnent, ils prennent votre titre principal.",
         "The mamluks rise: they seize your capital and wage war on you. Defeat them to take it back; if they win, they take your primary title."),
        ("oumma_mam.0005.t", "La révolte des mamelouks", "The Mamluk Revolt"),
        ("oumma_mam.0005.desc", "[oumma_v07_deposed.GetTitledFirstName] a refusé de nous entendre. Vos frères mamelouks vous ont suivi : la citadelle est à vous, l'armée aussi. Il reste à gagner la guerre pour prendre le reste.",
         "[oumma_v07_deposed.GetTitledFirstName] would not listen. Your mamluk brothers followed you: the citadel is yours, and so is the army. Now win the war to take the rest."),
        ("oumma_mam.0005.a", "L'épée ne connaît pas de naissance.", "The sword knows no birth."),
        ("oumma_mam.0006.t", "Les mamelouks se soulèvent", "The Mamluks Rise"),
        ("oumma_mam.0006.desc", "[oumma_v07_usurper.GetTitledFirstName] et ses mamelouks ont pris la citadelle et votre capitale. Leur armée marche contre vous. Battez-les et la capitale vous reviendra, avec leur chef dans vos cachots ; perdez, et ils prendront votre titre principal.",
         "[oumma_v07_usurper.GetTitledFirstName] and his mamluks have seized the citadel and your capital. Their army marches against you. Defeat them and the capital returns to you, with their leader in your dungeon; lose, and they take your primary title."),
        ("oumma_mam.0006.a", "Aux armes !", "To arms!"),
        ("oumma_v07_mamluk_army", "Armée mamelouke", "Mamluk Army"),
    ]:
        L.add(k, fr, en)

    # 0.8.4 : guerre de la révolte mamelouke (lancée par script, jamais déclarable)
    put("common/casus_belli_types/oumma_v07_mamluk_casus_belli.txt", """
# Attaquant = chef mamelouk devenu indépendant avec la capitale ; défenseur = l'héritier.
# Variables sur l'attaquant : oumma_v07_revolt_title (titre principal visé), oumma_v07_revolt_county (capitale prise).
oumma_v07_mamluk_revolt_war = {
	icon = independence_faction_war
	group = event
	allow_hostages = no
	target_titles = none
	ignore_effect = change_title_holder
	allowed_for_character = { always = yes }
	allowed_against_character = { always = yes }
	target_top_liege_if_outside_realm = no
	valid_to_start = { always = no }
	should_invalidate = {
		scope:attacker = { NOT = { has_variable = oumma_v07_revolt_county } }
	}
	on_invalidated_desc = oumma_v07_mamluk_revolt_war_invalidated
	# 0.8.5 : si le chef de la révolte meurt, la révolte s'effondre et la capitale revient au défenseur
	on_invalidated = {
		scope:attacker.var:oumma_v07_revolt_county ?= {
			save_scope_as = oumma_v07_revolt_county
			if = {
				limit = {
					exists = scope:defender
					scope:defender = { is_alive = yes }
					NOT = { holder ?= scope:defender }
				}
				create_title_and_vassal_change = {
					type = conquest
					save_scope_as = change
				}
				change_title_holder = { holder = scope:defender change = scope:change take_baronies = yes }
				resolve_title_and_vassal_change = scope:change
			}
		}
	}

	cost = {}

	on_declaration = {
		on_declared_war = yes
	}

	on_victory_desc = oumma_v07_mamluk_revolt_war_victory_desc
	on_victory = {
		on_victory_effect = yes
		create_title_and_vassal_change = {
			type = usurped
			save_scope_as = change
			add_claim_on_loss = yes
		}
		scope:attacker.var:oumma_v07_revolt_title = {
			if = {
				limit = {
					tier > tier_county
					holder ?= scope:defender
				}
				change_title_holder_include_vassals = { holder = scope:attacker change = scope:change }
			}
		}
		resolve_title_and_vassal_change = scope:change
		scope:attacker = {
			add_prestige = 300
			remove_variable = oumma_v07_revolt_title
			remove_variable = oumma_v07_revolt_county
		}
		%s
	}

	on_white_peace_desc = oumma_v07_mamluk_revolt_war_white_peace_desc
	on_white_peace = {
		on_white_peace_effect = yes
		scope:attacker = {
			remove_variable = oumma_v07_revolt_title
			remove_variable = oumma_v07_revolt_county
		}
	}

	on_defeat_desc = oumma_v07_mamluk_revolt_war_defeat_desc
	on_defeat = {
		on_defeat_aggressive_war_effect = yes
		scope:attacker.var:oumma_v07_revolt_county = { save_scope_as = oumma_v07_revolt_county }
		scope:attacker = {
			remove_variable = oumma_v07_revolt_title
			remove_variable = oumma_v07_revolt_county
			hard_imprison_character_effect = {
				TARGET = this
				IMPRISONER = scope:defender
			}
		}
		create_title_and_vassal_change = {
			type = conquest
			save_scope_as = change
		}
		scope:oumma_v07_revolt_county = {
			if = {
				limit = { holder ?= scope:attacker }
				change_title_holder = { holder = scope:defender change = scope:change take_baronies = yes }
			}
		}
		resolve_title_and_vassal_change = scope:change
		%s
	}

	transfer_behavior = transfer
	on_primary_attacker_death = invalidate
	on_primary_defender_death = inherit
	attacker_allies_inherit = no
	defender_allies_inherit = yes

	war_name = "OUMMA_V07_MAMLUK_REVOLT_WAR_NAME"
	war_name_base = "OUMMA_V07_MAMLUK_REVOLT_WAR_NAME_BASE"
	cb_name = "OUMMA_V07_MAMLUK_REVOLT_WAR_NAME"
	interface_priority = 80
	attacker_wargoal_percentage = 0.8
	max_defender_score_from_occupation = 150
	max_attacker_score_from_occupation = 150
}
""" % (log("mamluk_revolt_won"), log("mamluk_revolt_lost")))
    for k, fr, en in [
        ("oumma_v07_mamluk_revolt_war", "Révolte des mamelouks", "Mamluk Revolt"),
        ("oumma_v07_mamluk_revolt_war_desc", "Les mamelouks du défunt souverain se sont soulevés contre son héritier.", "The late ruler's mamluks have risen against his heir."),
        ("OUMMA_V07_MAMLUK_REVOLT_WAR_NAME", "$oumma_v07_mamluk_revolt_war$", "$oumma_v07_mamluk_revolt_war$"),
        ("OUMMA_V07_MAMLUK_REVOLT_WAR_NAME_BASE", "$oumma_v07_mamluk_revolt_war$", "$oumma_v07_mamluk_revolt_war$"),
        ("oumma_v07_mamluk_revolt_war_invalidated", "La révolte des mamelouks a pris fin.", "The mamluk revolt has ended."),
        ("oumma_v07_mamluk_revolt_war_victory_desc", "Les mamelouks prennent le titre principal de l'héritier et ses vassaux.", "The mamluks take the heir's primary title and its vassals."),
        ("oumma_v07_mamluk_revolt_war_white_peace_desc", "Le chef mamelouk garde la capitale qu'il a prise.", "The mamluk leader keeps the capital he seized."),
        ("oumma_v07_mamluk_revolt_war_defeat_desc", "La capitale revient à l'héritier et le chef mamelouk est jeté en prison.", "The capital returns to the heir and the mamluk leader is imprisoned."),
    ]:
        L.add(k, fr, en)

    put("common/on_action/oumma_v07_on_actions.txt", """
oumma_v07_on_death = {
	trigger = {
		is_ruler = yes
		oumma_is_muslim_trigger = yes
		exists = primary_heir
		any_courtier = { oumma_v07_coup_candidate_trigger = yes }
	}
	effect = {
		primary_heir = { trigger_event = { id = oumma_mam.0001 days = 1 } }
	}
}
""")


###############################################################################
# 4. Hajj
###############################################################################
ROUTES = [("desert", 0), ("damascus", 25), ("cairo", 40)]
# id, route (None = toutes), danger, effets option a, option b, (fr t, desc, a, b), (en ...)
HAJJ_EVENTS = [
    ("0101", None, True,
     "trigger = { gold >= 30 }\n\t\tremove_short_term_gold = 30",
     "random_list = {\n\t\t\t50 = { modifier = { add = { value = prowess multiply = 3 } } add_prestige = 75 }\n\t\t\t50 = { add_character_modifier = { modifier = oumma_v07_hajj_wounded_modifier years = 2 } }\n\t\t}",
     ("Les pillards du désert", "Une troupe de Bédouins barre la piste. Leur chef réclame un droit de passage pour chaque chameau de la caravane.", "Payer le passage (30 or).", "Charger !"),
     ("Desert Raiders", "A band of Bedouin blocks the track. Their chief demands a toll for every camel in the caravan.", "Pay the toll (30 gold).", "Charge!")),
    ("0102", "desert", True,
     "add_piety = 40\n\t\tadd_stress = 15",
     "add_piety = -20\n\t\tadd_stress = -10",
     ("Les puits taris", "Les puits de la route sont presque à sec. Vos gens ont encore de l'eau ; les pèlerins pauvres qui vous suivent n'en ont plus.", "Partager notre eau.", "Nos outres d'abord."),
     ("Dry Wells", "The wells along the road are nearly dry. Your people still have water; the poor pilgrims following you have none.", "Share our water.", "Our own skins first.")),
    ("0103", "damascus", False,
     "add_learning_skill = 1",
     "trigger = { gold >= 50 }\n\t\tremove_short_term_gold = 50\n\t\toumma_v07_hajj_scholar_effect = yes",
     ("Un savant de Damas", "Dans la grande mosquée des Omeyyades, un vieux savant commente le Sahih devant une foule attentive.", "M'asseoir parmi ses élèves.", "L'inviter à ma cour (50 or)."),
     ("A Scholar of Damascus", "In the great Umayyad Mosque, an old scholar comments on the Sahih before an attentive crowd.", "Sit among his students.", "Invite him to my court (50 gold).")),
    ("0104", "damascus", False,
     "trigger = { gold >= 30 }\n\t\tremove_short_term_gold = 30\n\t\tadd_prestige = 60",
     "add_stress = -5",
     ("Les souks de Damas", "Les marchands de Damas proposent soieries, lames et parfums aux pèlerins qui partent pour La Mecque.", "Acheter des présents dignes de mon rang (30 or).", "Passer son chemin."),
     ("The Souks of Damascus", "The merchants of Damascus offer silks, blades and perfumes to pilgrims bound for Mecca.", "Buy gifts worthy of my rank (30 gold).", "Walk on.")),
    ("0105", "cairo", True,
     "add_piety = 30\n\t\tadd_stress = 10",
     "trigger = { gold >= 20 }\n\t\tremove_short_term_gold = 20",
     ("Tempête sur la mer Rouge", "Le boutre danse sur les vagues et le capitaine parle de jeter la cargaison par-dessus bord.", "Prier jusqu'à l'aube.", "Jeter la cargaison (20 or)."),
     ("Storm on the Red Sea", "The dhow pitches on the waves and the captain talks of throwing the cargo overboard.", "Pray until dawn.", "Throw the cargo overboard (20 gold).")),
    ("0106", "cairo", False,
     "if = {\n\t\t\tlimit = { learning >= 12 }\n\t\t\tadd_prestige = 75\n\t\t}\n\t\telse = { add_prestige = -25 }",
     "add_piety = 30",
     ("Les maîtres d'al-Azhar", "Au Caire, les maîtres d'al-Azhar vous invitent à une dispute sur le droit du pèlerinage.", "Débattre avec eux.", "Écouter en silence."),
     ("The Masters of al-Azhar", "In Cairo, the masters of al-Azhar invite you to a disputation on the law of pilgrimage.", "Debate them.", "Listen in silence.")),
    ("0107", None, False,
     "trigger = { gold >= 20 }\n\t\tremove_short_term_gold = 20\n\t\tadd_piety = 50",
     "add_piety = -10",
     ("Les pèlerins pauvres", "Des familles entières marchent pieds nus vers La Mecque. Elles tendent la main au passage de votre escorte.", "Distribuer l'aumône (20 or).", "Continuer."),
     ("The Poor Pilgrims", "Whole families walk barefoot to Mecca. They hold out their hands as your escort passes.", "Give alms (20 gold).", "Keep going.")),
    ("0108", None, True,
     "add_stress = 10",
     "random = {\n\t\t\tchance = 40\n\t\t\tadd_character_modifier = { modifier = oumma_v07_hajj_fatigue_modifier years = 1 }\n\t\t}",
     ("La fièvre dans la caravane", "Une fièvre court parmi les pèlerins. Le médecin conseille une halte de plusieurs jours.", "Faire halte.", "Continuer malgré tout."),
     ("Fever in the Caravan", "A fever runs through the pilgrims. The physician advises a halt of several days.", "Halt.", "Press on regardless.")),
]


def hajj():
    put("common/scripted_triggers/oumma_v07_triggers.txt", """
oumma_v07_hajj_event_ok_trigger = {
	is_on_a_hajj_trigger = yes
	has_variable = oumma_v07_hajj_route
	OR = {
		NOT = { has_variable = oumma_v07_hajj_events }
		var:oumma_v07_hajj_events < 3
	}
}
""")
    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Hajj (HAJ-02)
############################

oumma_v07_hajj_count_effect = {
	if = {
		limit = { NOT = { has_variable = oumma_v07_hajj_events } }
		set_variable = { name = oumma_v07_hajj_events value = 0 }
	}
	change_variable = { name = oumma_v07_hajj_events add = 1 }
}

oumma_v07_hajj_cleanup_effect = {
	remove_variable = oumma_v07_hajj_route
	remove_variable = oumma_v07_hajj_events
	remove_variable = oumma_v07_hajj_done
}

oumma_v07_hajj_scholar_effect = {
	create_character = {
		employer = root
		age = { 30 55 }
		gender_female_chance = 10
		faith = root.faith
		culture = root.culture
		learning = { 12 18 }
		random_traits_list = {
			count = 1
			education_learning_3 = {}
			education_learning_4 = {}
		}
		save_scope_as = oumma_v07_hajj_scholar
	}
	oumma_l05_hajj_scholar_effect = yes # L05 : savant venu du front de La Mecque
}
""")
    modifier("oumma_v07_hajj_wounded_modifier", "\ticon = martial_negative\n\tprowess = -2\n\thealth = -0.5\n",
             ("Blessé sur la route du hajj", "Un coup de lance bédouine, mal soigné dans le désert."),
             ("Wounded on the Hajj Road", "A Bedouin spear-thrust, badly tended in the desert."))
    modifier("oumma_v07_hajj_fatigue_modifier", "\ticon = piety_negative\n\thealth = -0.5\n",
             ("Fièvre du voyage", "La fièvre attrapée dans la caravane tarde à partir."),
             ("Travel Fever", "The fever caught in the caravan is slow to leave."))

    ev = ["namespace = oumma_hajj\n\n"]
    # 0001 choix de la caravane
    opts = []
    letters = "abc"
    for i, (route, cost) in enumerate(ROUTES):
        pay = "" if not cost else "\t\ttrigger = { gold >= %d }\n\t\tremove_short_term_gold = %d\n" % (cost, cost)
        extra = {"desert": "\t\tadd_piety = 20\n", "damascus": "\t\tadd_prestige = 15\n", "cairo": "\t\tadd_prestige = 10\n"}[route]
        opts.append("""	option = {
		name = oumma_hajj.0001.%s
%s		set_variable = { name = oumma_v07_hajj_route value = flag:%s }
%s		ai_chance = { base = %d }
	}
""" % (letters[i], pay, route, extra, [40, 30, 30][i]))
    ev.append("""# Choix de la caravane, au premier pas du hajj.
oumma_hajj.0001 = {
	type = character_event
	title = oumma_hajj.0001.t
	desc = oumma_hajj.0001.desc
	theme = travel
	left_portrait = { character = root animation = thinking }
	trigger = {
		is_on_a_hajj_trigger = yes
		oumma_is_muslim_trigger = yes
		NOT = { has_variable = oumma_v07_hajj_route }
	}
	immediate = { %s }
%s}

""" % (log("hajj_route"), "".join(opts)))
    L.add("oumma_hajj.0001.t", "Le chef de caravane", "The Caravan Master")
    L.add("oumma_hajj.0001.desc",
          "Avant le départ, le chef de caravane déroule ses cartes. Trois routes mènent à La Mecque : la piste du désert, la plus courte et la plus dangereuse ; la grande caravane de Damas, sûre mais coûteuse ; ou Le Caire et la traversée de la mer Rouge.",
          "Before setting out, the caravan master unrolls his maps. Three roads lead to Mecca: the desert track, shortest and most dangerous; the great Damascus caravan, safe but costly; or Cairo and the crossing of the Red Sea.")
    for (a, fr, en) in [("a", "La piste du désert.", "The desert track."),
                        ("b", "La caravane de Damas (25 or).", "The Damascus caravan (25 gold)."),
                        ("c", "Par Le Caire et la mer Rouge (40 or).", "Through Cairo and the Red Sea (40 gold).")]:
        L.add("oumma_hajj.0001." + a, fr, en)

    for eid, route, danger, opt_a, opt_b, fr, en in HAJJ_EVENTS:
        route_t = "" if route is None else "\t\tvar:oumma_v07_hajj_route = flag:%s\n" % route
        weight = ""
        if danger:
            weight = """	weight_multiplier = {
		base = 1
		modifier = { factor = 2 oumma_character_front_in_phase_trigger = { PHASE = oumma_phase_crisis } }
		modifier = { factor = 1.5 var:oumma_v07_hajj_route ?= flag:desert }
	}
"""
        ev.append("""oumma_hajj.%s = {
	type = character_event
	title = oumma_hajj.%s.t
	desc = oumma_hajj.%s.desc
	theme = %s
	left_portrait = { character = root animation = %s }
	trigger = {
		oumma_v07_hajj_event_ok_trigger = yes
%s		NOT = { has_character_flag = oumma_v07_hajj_seen_%s }
	}
%s	immediate = {
		oumma_v07_hajj_count_effect = yes
		add_character_flag = { flag = oumma_v07_hajj_seen_%s years = 1 }
	}
	option = {
		name = oumma_hajj.%s.a
		%s
		ai_chance = { base = 50 }
	}
	option = {
		name = oumma_hajj.%s.b
		%s
		ai_chance = { base = 50 }
	}
}

""" % (eid, eid, eid, "travel_danger" if danger else "travel", "worry" if danger else "thinking",
            route_t, eid, weight, eid, eid, opt_a, eid, opt_b))
        L.add("oumma_hajj.%s.t" % eid, fr[0], en[0])
        L.add("oumma_hajj.%s.desc" % eid, fr[1], en[1])
        L.add("oumma_hajj.%s.a" % eid, fr[2], en[2])
        L.add("oumma_hajj.%s.b" % eid, fr[3], en[3])

    ev.append("""# Retour du hajj
oumma_hajj.0010 = {
	type = character_event
	title = oumma_hajj.0010.t
	desc = oumma_hajj.0010.desc
	theme = pilgrimage_return
	left_portrait = { character = root animation = happiness }
	immediate = {
		oumma_v07_change_ulema_effect = { VALUE = 5 }
		oumma_change_rayonnement_effect = { VALUE = 3 }
		random = {
			chance = 25
			oumma_v07_hajj_scholar_effect = yes
		}
		oumma_l05_hajj_return_effect = yes # L05 : flux de pèlerins (avant le nettoyage de la route)
		oumma_v07_hajj_cleanup_effect = yes
		%s
	}
	option = {
		name = oumma_hajj.0010.a
		custom_tooltip = oumma_hajj.0010.tt
	}
}
""" % log("hajj_return"))
    L.add("oumma_hajj.0010.t", "Retour de La Mecque", "Home from Mecca")
    L.add("oumma_hajj.0010.desc",
          "La ville entière est sortie pour accueillir le pèlerin. Les oulémas vous saluent du titre de hajji, et l'on raconte déjà votre voyage dans les souks.",
          "The whole city has come out to greet the pilgrim. The ulema hail you as hajji, and the souks already tell the tale of your journey.")
    L.add("oumma_hajj.0010.a", "Louange à Dieu.", "Praise be to God.")
    L.add("oumma_hajj.0010.tt", "Oulémas #V +5#!, rayonnement #V +3#!. Un savant rencontré en chemin vous suit parfois jusqu'à votre cour.",
          "Ulema #V +5#!, influence #V +3#!. A scholar met on the way sometimes follows you to your court.")
    put("events/oumma_v07_hajj_events.txt", "".join(ev))

    put("common/on_action/oumma_v07_on_actions.txt", """
oumma_v07_hajj_journey = {
	trigger = {
		is_on_a_hajj_trigger = yes
		oumma_is_muslim_trigger = yes
	}
	first_valid = {
		oumma_hajj.0001
	}
	random_events = {
		chance_of_no_event = { value = 50 }
%s	}
}

oumma_v07_hajj_arrival = {
	effect = {
		if = {
			limit = { has_variable = oumma_v07_hajj_route }
			set_variable = { name = oumma_v07_hajj_done value = yes }
		}
	}
}

oumma_v07_travel_complete = {
	trigger = { has_variable = oumma_v07_hajj_route }
	effect = {
		if = {
			limit = {
				OR = {
					has_variable = oumma_v07_hajj_done
					var:has_completed_pilgrimage ?= flag:hajj
				}
				is_on_a_hajj_trigger = no
			}
			trigger_event = oumma_hajj.0010
		}
		else_if = {
			limit = { is_on_a_hajj_trigger = no NOT = { exists = involved_activity } }
			oumma_v07_hajj_cleanup_effect = yes
		}
	}
}

oumma_v07_travel_abort = {
	trigger = { has_variable = oumma_v07_hajj_route }
	effect = { oumma_v07_hajj_cleanup_effect = yes }
}
""" % "".join("\t\t100 = oumma_hajj.%s\n" % e[0] for e in HAJJ_EVENTS))


###############################################################################
# 5. Communautés protégées
###############################################################################
COMMUNITIES = [
    ("copt", "copte", "Coptic"), ("christian", "chrétienne", "Christian"), ("syriac", "syriaque", "Syriac"),
    ("zoroastrian", "zoroastrienne", "Zoroastrian"), ("mozarab", "mozarabe", "Mozarabic"), ("jewish", "juive", "Jewish"),
]
# (portée, part en 867, communauté) — les plus précis d'abord, un comté déjà rempli est ignoré.
DHIMMI_TABLE = [
    ("title:k_egypt", 60, "copt"),
    ("title:k_armenia", 50, "christian"),
    ("title:k_anatolia", 50, "christian"),
    ("title:k_syria", 50, "christian"),
    ("title:k_jazira", 45, "syriac"),
    ("title:k_mesopotamia", 40, "christian"),
    ("title:k_persia", 40, "zoroastrian"),
    ("world_middle_east_persia", 35, "zoroastrian"),
    ("world_europe_west_iberia", 40, "mozarab"),
    ("world_africa_north_west", 15, "christian"),
    ("world_middle_east_arabia", 5, "jewish"),
]
TIERS = [("large", 40, "\tall_tax_mult = 0.15\n\tprosperity_growth_factor = 0.1\n", "Grande communauté %s", "Large %s community", "40 %% et plus"),
         ("medium", 20, "\tall_tax_mult = 0.1\n\tprosperity_growth_factor = 0.05\n", "Communauté %s", "%s community", "20 à 39 %%"),
         ("small", 5, "\tall_tax_mult = 0.05\n", "Petite communauté %s", "Small %s community", "5 à 19 %%")]


def dhimmis():
    put("common/script_values/oumma_v07_values.txt", """
############################
# Communautés protégées (DHI-02), scope : comté
############################

# Recul de la part depuis 867 : environ 2/3 en 1066, 1/2 en 1178.
oumma_v07_dhimmi_date_factor = {
	value = 1
	if = { limit = { current_year >= 1178 } value = 0.5 }
	else_if = { limit = { current_year >= 1066 } value = 0.67 }
}

oumma_v07_dhimmi_decay = {
	value = -1
	if = { limit = { holder ?= { var:oumma_dhimma_policy ?= flag:charter } } value = -0.5 }
	else_if = { limit = { holder ?= { var:oumma_dhimma_policy ?= flag:strict } } value = -3 }
	else_if = { limit = { holder.top_liege ?= { var:oumma_dhimma_policy ?= flag:charter } } value = -0.5 }
	else_if = { limit = { holder.top_liege ?= { var:oumma_dhimma_policy ?= flag:strict } } value = -3 }
}
""")
    removes = "".join("\tremove_county_modifier = oumma_v07_dhimmi_%s_%s_modifier\n" % (t[0], c[0]) for c in COMMUNITIES for t in TIERS)
    refresh = []
    for c in COMMUNITIES:
        inner = []
        for i, t in enumerate(TIERS):
            kw = "if" if i == 0 else "else_if"
            inner.append("\t\t%s = {\n\t\t\tlimit = { var:oumma_dhimmi_share >= %d }\n\t\t\tadd_county_modifier = { modifier = oumma_v07_dhimmi_%s_%s_modifier }\n\t\t}\n"
                         % (kw, t[1], t[0], c[0]))
        refresh.append("\tif = {\n\t\tlimit = { var:oumma_dhimmi_faith = flag:%s }\n%s\t}\n" % (c[0], "".join(inner)))
    init = []
    for scope, share, comm in DHIMMI_TABLE:
        body = "\t\tlimit = { faith.religion = religion:islam_religion NOT = { has_variable = oumma_dhimmi_share } }\n\t\toumma_v07_dhimmi_set_effect = { SHARE = %d FAITH = %s }\n" % (share, comm)
        if scope.startswith("title:"):
            init.append("\t%s = {\n\t\tevery_de_jure_county = {\n\t%s\t\t}\n\t}\n" % (scope, body.replace("\n\t\t", "\n\t\t\t")))
        else:
            init.append("\tevery_county_in_region = {\n\t\tregion = %s\n%s\t}\n" % (scope, body))
    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Communautés protégées (DHI-02), scope : comté
############################

oumma_v07_dhimmi_set_effect = {
	set_variable = { name = oumma_dhimmi_share value = $SHARE$ }
	change_variable = { name = oumma_dhimmi_share multiply = oumma_v07_dhimmi_date_factor }
	set_variable = { name = oumma_dhimmi_faith value = flag:$FAITH$ }
	oumma_v07_dhimmi_refresh_effect = yes
}

oumma_v07_dhimmi_clear_effect = {
	remove_variable = oumma_dhimmi_share
	remove_variable = oumma_dhimmi_faith
%s	remove_county_modifier = oumma_v07_dhimmi_strict_modifier
}

oumma_v07_dhimmi_refresh_effect = {
%s	remove_county_modifier = oumma_v07_dhimmi_strict_modifier
%s	if = {
		limit = {
			var:oumma_dhimmi_share >= 40
			holder ?= { var:oumma_dhimma_policy ?= flag:strict }
		}
		add_county_modifier = { modifier = oumma_v07_dhimmi_strict_modifier }
	}
}

# Une fois, au début de la partie (ou à la première année d'une ancienne sauvegarde).
oumma_v07_dhimmi_init_effect = {
	set_global_variable = { name = oumma_v07_dhimmi_init value = yes }
%s}

# Une fois par an, pour chaque comté qui a une communauté.
oumma_v07_dhimmi_yearly_effect = {
	if = {
		limit = { NOT = { faith.religion = religion:islam_religion } }
		oumma_v07_dhimmi_clear_effect = yes
	}
	else = {
		change_variable = { name = oumma_dhimmi_share add = oumma_v07_dhimmi_decay }
		if = {
			limit = { var:oumma_dhimmi_share < 5 }
			oumma_v07_dhimmi_clear_effect = yes
		}
		else = {
			oumma_v07_dhimmi_refresh_effect = yes
		}
	}
}
""" % (removes, removes, "".join(refresh), "".join(init)))
    for c in COMMUNITIES:
        for t in TIERS:
            modifier("oumma_v07_dhimmi_%s_%s_modifier" % (t[0], c[0]),
                     "\ticon = county_modifier_prosperity_positive\n" + t[2],
                     (t[3] % c[1], "Une communauté %s protégée vit ici (%s de la population). Elle paie la jizya et fait vivre artisans et marchés. Elle recule chaque année, plus vite sous une politique stricte." % (c[1], t[5].replace("%%", "%"))),
                     (t[4] % c[2], "A protected %s community lives here (%s of the population). It pays the jizya and keeps craftsmen and markets alive. It shrinks every year, faster under a strict policy." % (c[2], t[5].replace("%%", "%").replace("à", "to").replace("et plus", "or more"))))
    modifier("oumma_v07_dhimmi_strict_modifier", "\ticon = county_modifier_opinion_negative\n\tpopular_opinion_add = -5\n",
             ("Communauté inquiète", "Les règles strictes de la dhimma pèsent sur une communauté nombreuse."),
             ("Anxious Community", "The strict rules of the dhimma weigh on a large community."))


###############################################################################
# 6. Waqfs et liens
###############################################################################
def waqf_links():
    put("common/script_values/oumma_v07_values.txt", """
############################
# Waqfs et liens (WAQ-02, LIEN-01)
############################

oumma_v07_waqf_confiscation_gold = {
	value = oumma_waqf_gold_cost
	multiply = 0.5
}

# Coût en piété du choix d'école juridique : plus bas quand les écoles fleurissent (Coexistence, Renouveau).
oumma_v07_madhhab_cost = {
	value = 50
	divide = oumma_link_school_speed_mult
	round = yes
}
""")
    modifier("oumma_v07_waqf_confiscated_modifier", "\ticon = piety_negative\n\tsame_faith_opinion = -5\n\tmonthly_piety = -0.5\n",
             ("Waqf confisqué", "Vous avez mis la main sur les biens d'une fondation pieuse. Les oulémas ne l'oublient pas."),
             ("Confiscated Waqf", "You seized the property of a pious foundation. The ulema will not forget it."))
    decision("oumma_v07_confiscate_waqf_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_spend_money.dds" }
	decision_group_type = oumma
	sort_order = 69
	ai_check_interval = 120
	cooldown = { years = 10 }
	is_shown = {
		oumma_muslim_ruler_trigger = yes
		any_held_title = { tier = tier_county has_county_modifier = oumma_waqf_modifier }
	}
	is_valid = { always = yes }
	is_valid_showing_failures_only = {
		is_imprisoned = no
		is_capable_adult = yes
	}
	effect = {
		if = {
			limit = { capital_county ?= { has_county_modifier = oumma_waqf_modifier } }
			capital_county = { save_scope_as = oumma_v07_waqf_county }
		}
		else = {
			random_held_title = {
				limit = { tier = tier_county has_county_modifier = oumma_waqf_modifier }
				save_scope_as = oumma_v07_waqf_county
			}
		}
		scope:oumma_v07_waqf_county = { remove_county_modifier = oumma_waqf_modifier }
		add_gold = oumma_v07_waqf_confiscation_gold
		add_piety = -200
		add_character_modifier = { modifier = oumma_v07_waqf_confiscated_modifier years = 10 }
		oumma_v07_change_ulema_effect = { VALUE = -25 }
		custom_tooltip = oumma_v07_confiscate_waqf_decision_effect_tt
		hidden_effect = {
			if = {
				limit = { has_variable = oumma_waqf_count var:oumma_waqf_count >= 1 }
				change_variable = { name = oumma_waqf_count add = -1 }
			}
			if = {
				limit = { has_global_variable = oumma_waqfs_total }
				change_global_variable = { name = oumma_waqfs_total add = -1 }
			}
			%s
		}
	}
	ai_potential = { gold < 0 }
	ai_will_do = {
		base = 0
		modifier = { add = 20 gold < -100 }
		modifier = { add = 10 is_at_war = yes }
		modifier = { factor = 0 ai_zeal >= 25 }
	}
""" % log("waqf_confiscated"),
        ("Confisquer un waqf", "Confiscate a Waqf"),
        ("Les revenus d'une fondation pieuse rejoindraient bien votre trésor. Les oulémas crieront au sacrilège.",
         "A pious foundation's revenue would sit well in your treasury. The ulema will cry sacrilege."),
        ("Vous tenez un comté qui a un waqf.", "You hold a county with a waqf."),
        ("Saisir ses biens", "Seize its property"))
    L.add("oumma_v07_confiscate_waqf_decision_effect_tt",
          "Le waqf de [oumma_v07_waqf_county.GetName] disparaît. Vous récupérez la moitié de son coût. Piété #N -200#!, oulémas #N -25#!, et #N -25#! sur leur cible pendant 10 ans.",
          "The waqf of [oumma_v07_waqf_county.GetName] is dissolved. You recover half its cost. Piety #N -200#!, ulema #N -25#!, and #N -25#! on their target for 10 years.")


def district_slot():
    """0.7.3 (choix de Malek) : une ville pleine reçoit un emplacement de quartier en plus,
    pour bâtir madrasa, souk, mosquée ou ribat sans détruire un quartier vanilla."""
    modifier("oumma_v07_islamic_quarter_slot_modifier", "\ticon = stewardship_positive\n\tdistrict_slot_add = 1\n",
             ("Terrain du quartier islamique", "Le souverain a cédé un terrain dans la ville pour y bâtir un quartier islamique."),
             ("Islamic Quarter Grounds", "The ruler has granted land in the city to build an Islamic quarter."))
    decision("oumma_v07_islamic_quarter_slot_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_spend_money.dds" }
	decision_group_type = oumma
	sort_order = 70
	ai_check_interval = 120
	is_shown = {
		oumma_muslim_ruler_trigger = yes
		exists = capital_province
		capital_province = {
			NOT = { has_province_modifier = oumma_v07_islamic_quarter_slot_modifier }
		}
	}
	is_valid = {
		capital_province = {
			custom_tooltip = {
				text = oumma_v07_islamic_quarter_slot_full_tt
				has_free_district_slot = no
			}
		}
	}
	is_valid_showing_failures_only = {
		is_imprisoned = no
		is_capable_adult = yes
	}
	cost = { gold = 150 }
	effect = {
		capital_province = {
			add_province_modifier = { modifier = oumma_v07_islamic_quarter_slot_modifier }
		}
		hidden_effect = {
			%s
		}
	}
	ai_will_do = { base = 0 }
""" % log("islamic_quarter_slot"),
        ("Céder un terrain pour un quartier islamique", "Grant Land for an Islamic Quarter"),
        ("Votre capitale n'a plus de place. Céder un terrain permet d'y bâtir une madrasa, un souk, une mosquée et ses waqfs, ou un ribat.",
         "Your capital has no room left. Granting land lets you build a madrasa, a souk, a mosque with its waqfs, or a ribat there."),
        ("Ajoute un emplacement de quartier à votre capitale, une seule fois.", "Adds one district slot to your capital, once."),
        ("Céder le terrain", "Grant the land"))
    L.add("oumma_v07_islamic_quarter_slot_full_tt",
          "Votre capitale n'a plus d'emplacement de quartier libre",
          "Your capital has no free district slot")


###############################################################################
# 7. Mouvements : membres visibles (0.7.1) et allégeance au calife sans DLC
###############################################################################
MOVEMENTS = ["legitimists", "emirs", "ghazis", "ulema", "protected"]


def movements_allegiance():
    blocks = []
    for m in MOVEMENTS:
        blocks.append("""	clear_variable_list = oumma_mv_members_%(m)s
	clear_variable_list = oumma_mv_tmp_%(m)s
	every_situation_sub_region_participant = {
		limit = {
			highest_held_title_tier >= tier_county
			var:oumma_movement ?= flag:%(m)s
			exists = capital_county
			scope:oumma_v07_mv_front = { situation_sub_region_has_county = prev.capital_county }
		}
		scope:oumma_v07_mv_front = { add_to_variable_list = { name = oumma_mv_tmp_%(m)s target = prev } }
	}
	# 0.8.5 : liste triée par puissance, comme la fenêtre des mouvements du cycle dynastique
	set_variable = { name = oumma_mv_rank value = 0 }
	while = {
		limit = { has_variable_list = oumma_mv_tmp_%(m)s }
		ordered_in_list = {
			variable = oumma_mv_tmp_%(m)s
			order_by = oumma_v08_mv_power
			max = 1
			save_scope_as = oumma_mv_next
		}
		add_to_variable_list = { name = oumma_mv_members_%(m)s target = scope:oumma_mv_next }
		remove_list_variable = { name = oumma_mv_tmp_%(m)s target = scope:oumma_mv_next }
		change_variable = { name = oumma_mv_rank add = 1 }
		if = { limit = { var:oumma_mv_rank = 1 } set_variable = { name = oumma_leader_%(m)s value = scope:oumma_mv_next } }
		if = { limit = { var:oumma_mv_rank = 2 } set_variable = { name = oumma_top2_%(m)s value = scope:oumma_mv_next } }
		if = { limit = { var:oumma_mv_rank = 3 } set_variable = { name = oumma_top3_%(m)s value = scope:oumma_mv_next } }
	}
	if = { limit = { var:oumma_mv_rank < 1 exists = var:oumma_leader_%(m)s } remove_variable = oumma_leader_%(m)s }
	if = { limit = { var:oumma_mv_rank < 2 exists = var:oumma_top2_%(m)s } remove_variable = oumma_top2_%(m)s }
	if = { limit = { var:oumma_mv_rank < 3 exists = var:oumma_top3_%(m)s } remove_variable = oumma_top3_%(m)s }
	remove_variable = oumma_mv_rank
""" % {"m": m})
    put("common/script_values/oumma_v07_values.txt", """
# 0.8.5 : puissance d'un membre dans son mouvement (tri, chef, affichage)
oumma_v08_mv_power = {
	value = 0
	if = { # L03-2 : comtés attribués au membre, sans double comptage
		limit = {
			oumma_l01_enabled_trigger = yes
			has_variable = oumma_l03_mv_counties
		}
		add = {
			value = var:oumma_l03_mv_counties
			desc = OUMMA_L03_POWER_COUNTIES
		}
	}
	else_if = {
		limit = { oumma_l01_enabled_trigger = no }
		add = {
			value = realm_size
			desc = OUMMA_V08_POWER_REALM
		}
	}
	add = {
		value = highest_held_title_tier
		multiply = 10
		desc = OUMMA_V08_POWER_TIER
	}
	add = {
		value = prestige_level
		multiply = 5
		desc = OUMMA_V08_POWER_PRESTIGE
	}
	add = {
		value = piety_level
		multiply = 5
		desc = OUMMA_V08_POWER_PIETY
	}
}
""")
    put("common/scripted_effects/oumma_v07_effects.txt", """
############################
# Mouvements : membres et chefs (0.7.1)
############################

# scope = front. Liste des membres de chaque mouvement triée par puissance (0.8.5) ; chef = le plus puissant.
oumma_v07_mv_refresh_effect = {
	save_scope_as = oumma_v07_mv_front
%s}

# scope = personnage : rafraîchit le front de sa capitale (appelé quand on rejoint ou quitte un mouvement).
oumma_v07_mv_refresh_player_effect = {
	# 0.8.7 : caché, sinon l'infobulle lit oumma_mv_rank avant qu'il soit posé (milliers d'erreurs)
	hidden_effect = {
		if = {
			limit = { exists = capital_county }
			capital_county = { save_scope_as = oumma_v07_mv_county }
			situation:oumma_situation ?= {
				every_situation_sub_region = {
					limit = { has_variable = oumma_awake situation_sub_region_has_county = scope:oumma_v07_mv_county }
					oumma_v07_mv_refresh_effect = yes
				}
			}
		}
	}
}

############################
# Allégeance au calife (0.7.1), sans DLC : traits partisan et détracteur du jeu
############################

oumma_v07_become_supporter_effect = {
	if = {
		limit = { has_trait = fp3_struggle_detractor }
		remove_trait = fp3_struggle_detractor
	}
	add_trait_force_tooltip = fp3_struggle_supporter
}

oumma_v07_become_detractor_effect = {
	if = {
		limit = { has_trait = fp3_struggle_supporter }
		remove_trait = fp3_struggle_supporter
	}
	add_trait_force_tooltip = fp3_struggle_detractor
}
""" % "".join(blocks))

    put("common/scripted_guis/oumma_v07_scripted_guis.txt", """
# Bouton « Membres » des cartes de mouvement : recalcule la liste avant de l'afficher.
oumma_v07_refresh_members_sgui = {
	scope = character
	saved_scopes = { oumma_view }
	effect = {
		scope:oumma_view ?= { oumma_v07_mv_refresh_effect = yes }
	}
}
""")
    L.add("OUMMA_V07_MEMBERS_BUTTON", "Membres", "Members")
    L.add("OUMMA_V07_MEMBERS_TT", "Ouvrir la liste des membres de ce mouvement sur ce front, triés par puissance. Le chef est le plus puissant.",
          "Open the list of this movement's members on this front, sorted by power. The leader is the most powerful.")
    L.add("OUMMA_V08_MEMBERS_SORT", "Trié par : #high Puissance du mouvement#!", "Sorted by: #high Movement Power#!")
    L.add("OUMMA_V08_MEMBER_POWER", "Puissance : #V [Character.MakeScope.ScriptValue('oumma_v08_mv_power')|0]#!", "Power: #V [Character.MakeScope.ScriptValue('oumma_v08_mv_power')|0]#!")
    L.add("OUMMA_V08_TOP_POWER", "#V [Character.MakeScope.ScriptValue('oumma_v08_mv_power')|0]#!", "#V [Character.MakeScope.ScriptValue('oumma_v08_mv_power')|0]#!")
    L.add("OUMMA_V08_MEMBERS_CHARS", "personnages", "Characters")
    L.add("OUMMA_V08_MOVEMENT_LEADER", "Chef du mouvement", "Movement Leader")
    L.add("OUMMA_V08_POWER_REALM", "Taille du royaume", "Realm size")
    L.add("OUMMA_V08_POWER_TIER", "Rang du titre principal", "Primary title rank")
    L.add("OUMMA_V08_POWER_PRESTIGE", "Niveau de prestige", "Prestige level")
    L.add("OUMMA_V08_POWER_PIETY", "Niveau de piété", "Piety level")
    L.add("OUMMA_V07_YOU_ARE_MEMBER", "Vous êtes membre de ce mouvement", "You are a member of this movement")
    L.add("OUMMA_V07_YOU_ARE_NOT_MEMBER", "Vous n'êtes pas membre", "You are not a member")
    L.add("OUMMA_V07_NO_MEMBERS", "Aucun membre sur ce front.", "No members on this front.")

    # Interaction « Changer d'allégeance »
    put("common/character_interactions/oumma_v07_interactions.txt", """
# Comme l'interaction du jeu de base (DLC Legacy of Persia, lutte persane active), mais sans DLC :
# entre musulmans d'un front éveillé, convaincre un souverain de rejoindre votre camp envers le calife.
oumma_v07_change_allegiance_interaction = {
	interface_priority = 30
	category = interaction_category_diplomacy
	common_interaction = yes
	desc = oumma_v07_change_allegiance_interaction_desc
	icon = change_allegiance
	greeting = positive
	notification_text = oumma_v07_change_allegiance_notification
	send_options_exclusive = no
	ai_maybe = yes

	is_shown = {
		scope:recipient != scope:actor
		oumma_v07_caliph_exists_trigger = yes
		scope:actor = {
			oumma_is_muslim_trigger = yes
			OR = {
				has_trait = fp3_struggle_supporter
				has_trait = fp3_struggle_detractor
			}
		}
		scope:recipient = {
			is_ruler = yes
			oumma_is_muslim_trigger = yes
			oumma_character_in_awake_front_trigger = yes
			NOT = { this = global_var:oumma_main_caliph }
		}
		OR = {
			AND = {
				scope:actor = { has_trait = fp3_struggle_detractor }
				scope:recipient = { NOT = { has_trait = fp3_struggle_detractor } }
			}
			AND = {
				scope:actor = { has_trait = fp3_struggle_supporter }
				scope:recipient = { NOT = { has_trait = fp3_struggle_supporter } }
			}
		}
	}

	is_valid_showing_failures_only = {
		scope:recipient = {
			is_at_war = no
			custom_tooltip = {
				text = oumma_v07_change_allegiance_recent_tt
				NOT = { has_character_flag = oumma_v07_allegiance_cooldown }
			}
			custom_tooltip = {
				text = oumma_v07_change_allegiance_refused_tt
				NOT = { has_character_flag = oumma_v07_allegiance_refused }
			}
			trigger_if = {
				limit = { has_trait = fp3_struggle_supporter }
				NOT = { is_allied_to = global_var:oumma_main_caliph }
			}
		}
		scope:actor = { is_available_adult = yes }
	}

	auto_accept = {
		custom_description = {
			text = "spending_hook"
			subject = scope:actor
			object = scope:recipient
			scope:hook = yes
		}
	}

	ai_accept = {
		base = 0
		modifier = {
			add = -25
			scope:actor = { has_trait = fp3_struggle_supporter }
			scope:recipient = { has_trait = fp3_struggle_detractor }
			desc = INTERACTION_DETRACTOR
		}
		modifier = {
			add = -25
			scope:actor = { has_trait = fp3_struggle_detractor }
			scope:recipient = { has_trait = fp3_struggle_supporter }
			desc = INTERACTION_SUPPORTER
		}
		opinion_modifier = {
			who = scope:recipient
			opinion_target = scope:actor
		}
		opinion_modifier = {
			who = scope:recipient
			opinion_target = global_var:oumma_main_caliph
			multiplier = {
				value = 0.5
				if = {
					limit = { scope:actor = { has_trait = fp3_struggle_detractor } }
					multiply = -1
				}
			}
		}
		modifier = {
			add = 25
			desc = ASK_FOR_CONVERSION_RECIPIENT_IS_ZEALOUS
			scope:actor = { has_trait = fp3_struggle_supporter }
			scope:recipient = { has_trait = zealous }
		}
		modifier = {
			add = 25
			desc = ASK_FOR_CONVERSION_RECIPIENT_IS_CYNICAL
			scope:actor = { has_trait = fp3_struggle_detractor }
			scope:recipient = { has_trait = cynical }
		}
		modifier = {
			add = 25
			desc = ASK_FOR_CONVERSION_RECIPIENT_IS_FICKLE
			scope:recipient = { has_trait = fickle }
		}
		modifier = {
			add = -25
			desc = ASK_FOR_CONVERSION_RECIPIENT_IS_STUBBORN
			scope:recipient = { has_trait = stubborn }
		}
		modifier = {
			add = { value = scope:actor.diplomacy multiply = 5 }
			desc = INTERACTION_DIPLOMACY_ACTOR
		}
		modifier = {
			add = { value = scope:recipient.diplomacy multiply = -3 }
			desc = INTERACTION_DIPLOMACY_RECIPIENT
		}
	}

	cost = {
		prestige = 100
	}

	send_option = {
		flag = hook
		is_valid = {
			scope:actor = { has_usable_hook = scope:recipient }
		}
		localization = GENERIC_SPEND_A_HOOK
	}

	on_send = {
		if = {
			limit = { has_game_rule = oumma_qa_observer_on }
			error_log = "OUMMA_QA_AI|interaction=oumma_v07_change_allegiance_interaction|stage=sent"
			oumma_log_date_effect = yes
			debug_log_scopes = yes
		}
	}

	on_accept = {
		if = {
			limit = { has_game_rule = oumma_qa_observer_on }
			error_log = "OUMMA_QA_AI|interaction=oumma_v07_change_allegiance_interaction|stage=accepted"
			oumma_log_date_effect = yes
			debug_log_scopes = yes
		}
		if = {
			limit = { always = scope:hook }
			scope:actor = { use_hook = scope:recipient }
		}
		scope:recipient = {
			add_character_flag = { flag = oumma_v07_allegiance_cooldown years = 5 }
			if = {
				limit = { scope:actor = { has_trait = fp3_struggle_detractor } }
				oumma_v07_become_detractor_effect = yes
			}
			else = {
				oumma_v07_become_supporter_effect = yes
			}
		}
		scope:actor = {
			send_interface_toast = {
				type = event_toast_effect_good
				title = oumma_v07_change_allegiance_accepted
				left_icon = scope:recipient
			}
		}
		hidden_effect = { %s }
	}

	on_decline = {
		if = {
			limit = { has_game_rule = oumma_qa_observer_on }
			error_log = "OUMMA_QA_AI|interaction=oumma_v07_change_allegiance_interaction|stage=declined"
			oumma_log_date_effect = yes
			debug_log_scopes = yes
		}
		scope:recipient = {
			add_character_flag = { flag = oumma_v07_allegiance_refused years = 2 }
		}
		scope:actor = {
			send_interface_toast = {
				type = event_toast_effect_bad
				title = oumma_v07_change_allegiance_declined
				left_icon = scope:recipient
			}
		}
	}

	ai_frequency = 24
	ai_potential = {
		highest_held_title_tier >= tier_duchy
		OR = {
			has_trait = fp3_struggle_supporter
			has_trait = fp3_struggle_detractor
		}
	}
	ai_targets = { ai_recipients = neighboring_rulers }
	ai_will_do = {
		modifier = { add = 100 has_game_rule = oumma_qa_observer_on }
		base = 10
		modifier = { add = 20 oumma_is_caliph_trigger = yes }
	}
}
""" % log("change_allegiance"))
    for k, fr, en in [
        ("oumma_v07_change_allegiance_interaction", "Changer d'allégeance", "Change Allegiance"),
        ("oumma_v07_change_allegiance_interaction_desc",
         "Convaincre [recipient.GetTitledFirstName] de rejoindre votre camp envers le calife : partisan si vous l'êtes, détracteur si vous l'êtes.",
         "Convince [recipient.GetTitledFirstName] to join your side towards the Caliph: supporter if you are one, detractor if you are one."),
        ("oumma_v07_change_allegiance_notification", "[actor.GetTitledFirstName] vous demande de changer de camp envers le calife.",
         "[actor.GetTitledFirstName] asks you to change sides towards the Caliph."),
        ("oumma_v07_change_allegiance_recent_tt", "A changé de camp il y a moins de 5 ans", "Changed sides less than 5 years ago"),
        ("oumma_v07_change_allegiance_refused_tt", "A refusé une demande il y a moins de 2 ans", "Refused a request less than 2 years ago"),
        ("oumma_v07_change_allegiance_accepted", "Il rejoint votre camp", "They join your side"),
        ("oumma_v07_change_allegiance_declined", "Il refuse de changer de camp", "They refuse to change sides"),
    ]:
        L.add(k, fr, en)

    decision("oumma_v07_change_own_allegiance_decision", """	picture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
	decision_group_type = oumma
	sort_order = 81
	ai_check_interval = 120
	cooldown = { years = 10 }
	is_shown = {
		oumma_muslim_ruler_trigger = yes
		oumma_is_caliph_trigger = no
		oumma_v07_caliph_exists_trigger = yes
		oumma_character_in_awake_front_trigger = yes
	}
	is_valid = {
		is_at_war = no
		trigger_if = {
			limit = { has_trait = fp3_struggle_detractor }
			piety >= 150
		}
		trigger_else = {
			prestige >= 150
		}
	}
	is_valid_showing_failures_only = {
		is_imprisoned = no
		is_capable_adult = yes
	}
	effect = {
		if = {
			limit = { has_trait = fp3_struggle_detractor }
			add_piety = -150
			oumma_v07_become_supporter_effect = yes
			global_var:oumma_main_caliph = { add_opinion = { target = root modifier = respect_opinion opinion = 15 } }
		}
		else = {
			add_prestige = -150
			oumma_v07_become_detractor_effect = yes
			global_var:oumma_main_caliph = { add_opinion = { target = root modifier = angry_opinion opinion = -15 } }
		}
		hidden_effect = { %s }
	}
	ai_potential = { highest_held_title_tier >= tier_duchy }
	ai_will_do = {
		base = 0
		modifier = { add = 10 has_trait = fp3_struggle_supporter global_var:oumma_main_caliph = { opinion = { target = root value <= -25 } } }
		modifier = { add = 10 has_trait = fp3_struggle_detractor global_var:oumma_main_caliph = { opinion = { target = root value >= 40 } } }
	}
""" % log("change_own_allegiance"),
        ("Changer de camp envers le calife", "Change Sides towards the Caliph"),
        ("Partisan, vous rompez avec le calife ; détracteur, vous faites dire la prière du vendredi en son nom.",
         "As a supporter you break with the Caliph; as a detractor you have the Friday prayer said in his name."),
        ("Détracteur : 150 piété pour devenir partisan. Partisan ou sans camp : 150 prestige pour devenir détracteur.",
         "Detractor: 150 piety to become a supporter. Supporter or neutral: 150 prestige to become a detractor."),
        ("Changer de camp", "Change sides"))


###############################################################################
# Branchements annuels, début de partie et décisions de test
###############################################################################
def hooks():
    put("common/on_action/oumma_v07_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_v07_on_game_start } }
yearly_global_pulse = { on_actions = { oumma_v07_yearly_global } }
yearly_playable_pulse = { on_actions = { oumma_v07_yearly_playable } }
on_death = { on_actions = { oumma_v07_on_death } }
pilgrimage_journey_events = { on_actions = { oumma_v07_hajj_journey } }
hajj_arrival_events = { on_actions = { oumma_v07_hajj_arrival } }
on_travel_plan_complete = { on_actions = { oumma_v07_travel_complete } }
on_travel_plan_abort = { on_actions = { oumma_v07_travel_abort } }

oumma_v07_on_game_start = {
	effect = {
		oumma_v07_dhimmi_init_effect = yes
	}
}

oumma_v07_yearly_global = {
	effect = {
		if = {
			limit = { NOT = { has_global_variable = oumma_v07_dhimmi_init } }
			oumma_v07_dhimmi_init_effect = yes
		}
		else = {
			every_county = {
				limit = { has_variable = oumma_dhimmi_share }
				oumma_v07_dhimmi_yearly_effect = yes
			}
		}
		oumma_v07_caliphate_yearly_effect = yes
	}
}

oumma_v07_yearly_playable = {
	trigger = { oumma_muslim_ruler_trigger = yes }
	effect = {
		oumma_v07_ulema_yearly_effect = yes
		oumma_v07_mamluk_training_effect = yes
	}
}
""")
    dbg = []
    for key, eff, fr, en in [
        ("oumma_v07_debug_ulema_low_decision",
         "set_variable = { name = oumma_ulema_approval value = 5 }\n\t\tremove_character_flag = oumma_v07_hostile_fatwa_cd\n\t\toumma_v07_ulema_tier_effect = yes\n\t\toumma_v07_ulema_yearly_effect = yes",
         ("Test : oulémas à 5", "L'approbation passe à 5 ; le bilan des oulémas est fait tout de suite : la fatwa hostile tombe."),
         ("Test: ulema at 5", "Approval drops to 5; the ulema review runs at once and the hostile fatwa falls.")),
        ("oumma_v07_debug_adult_mamluks_decision",
         "create_character = {\n\t\t\temployer = root\n\t\t\tage = 16\n\t\t\tgender_female_chance = 0\n\t\t\tfaith = root.faith\n\t\t\tculture = culture:kipchak\n\t\t\tdynasty = none\n\t\t\tmartial = 12\n\t\t\tprowess = 14\n\t\t\ttrait = oumma_mamluk_origin\n\t\t}\n\t\tcreate_character = {\n\t\t\temployer = root\n\t\t\tage = 17\n\t\t\tgender_female_chance = 0\n\t\t\tfaith = root.faith\n\t\t\tculture = culture:turkish\n\t\t\tdynasty = none\n\t\t\tmartial = 8\n\t\t\tprowess = 10\n\t\t\ttrait = oumma_mamluk_origin\n\t\t}",
         ("Test : deux mamelouks adultes", "Deux mamelouks adultes (16 et 17 ans) rejoignent la cour."),
         ("Test: two adult mamluks", "Two adult mamluks (16 and 17) join the court.")),
        ("oumma_v07_debug_force_coup_decision",
         "primary_heir ?= { add_character_flag = { flag = oumma_v07_debug_force_coup days = 30 } }",
         ("Test : coup assuré à ma mort", "Pendant 30 jours, votre héritier subira un coup mamelouk si vous mourez (il faut un mamelouk adulte à la cour)."),
         ("Test: coup certain at my death", "For 30 days, your heir will suffer a mamluk coup if you die (an adult mamluk is needed at court).")),
        ("oumma_v07_debug_piety_decision",
         "add_piety = 1000\n\t\tadd_prestige = 1000\n\t\tadd_gold = 500",
         ("Test : 1000 piété, 1000 prestige, 500 or", "Pour tester l'investiture, le protecteur et l'anti-calife."),
         ("Test: 1000 piety, 1000 prestige, 500 gold", "To test investiture, protector and anti-caliph.")),
        # 0.8.4 : préparation des tests (demande de Malek)
        ("oumma_v08_debug_prepare_all_decision",
         "add_gold = 5000\n\t\tadd_piety = 2000\n\t\tadd_prestige = 2000\n\t\toumma_change_rayonnement_effect = { VALUE = 60 }\n\t\tset_variable = { name = oumma_mamluk_market value = yes }\n\t\tadd_oumma_din_lifestyle_perk_points = 9\n\t\tculture = { join_era = culture_era_early_medieval join_era = culture_era_high_medieval }",
         ("Test : tout préparer", "5000 or, 2000 piété, 2000 prestige, 60 de rayonnement, marché aux mamelouks ouvert, 9 points Dîn, et votre culture passe au Haut Moyen Âge (château III et madrasa III constructibles)."),
         ("Test: prepare everything", "5000 gold, 2000 piety, 2000 prestige, 60 influence, mamluk market open, 9 Din perk points, and your culture enters the High Medieval era (castle III and madrasa III can be built).")),
        ("oumma_v08_debug_yearly_now_decision",
         "oumma_v07_ulema_yearly_effect = yes\n\t\toumma_v07_mamluk_training_effect = yes\n\t\toumma_v07_caliphate_yearly_effect = yes\n\t\tevery_county = {\n\t\t\tlimit = { has_variable = oumma_dhimmi_share }\n\t\t\toumma_v07_dhimmi_yearly_effect = yes\n\t\t}",
         ("Test : bilan annuel maintenant", "Lance tout de suite le bilan annuel : oulémas, formation des mamelouks, califat et communautés protégées."),
         ("Test: yearly review now", "Runs the yearly review at once: ulema, mamluk training, caliphate and protected communities.")),
        ("oumma_v08_debug_win_war_decision",
         "every_character_war = {\n\t\t\tif = {\n\t\t\t\tlimit = { primary_attacker = root }\n\t\t\t\tend_war = attacker\n\t\t\t}\n\t\t\telse_if = {\n\t\t\t\tlimit = { primary_defender = root }\n\t\t\t\tend_war = defender\n\t\t\t}\n\t\t}",
         ("Test : gagner mes guerres", "Toutes les guerres que vous menez s'achèvent sur votre victoire."),
         ("Test: win my wars", "Every war you lead ends in your victory.")),
        ("oumma_v08_debug_lose_war_decision",
         "every_character_war = {\n\t\t\tif = {\n\t\t\t\tlimit = { primary_attacker = root }\n\t\t\t\tend_war = defender\n\t\t\t}\n\t\t\telse_if = {\n\t\t\t\tlimit = { primary_defender = root }\n\t\t\t\tend_war = attacker\n\t\t\t}\n\t\t}",
         ("Test : perdre mes guerres", "Toutes les guerres que vous menez s'achèvent sur votre défaite."),
         ("Test: lose my wars", "Every war you lead ends in your defeat.")),
        ("oumma_v08_debug_mamluk_revolt_decision",
         "if = {\n\t\t\tlimit = { NOT = { any_courtier = { oumma_v07_coup_candidate_trigger = yes } } }\n\t\t\tcreate_character = {\n\t\t\t\temployer = root\n\t\t\t\tage = 25\n\t\t\t\tgender_female_chance = 0\n\t\t\t\tfaith = root.faith\n\t\t\t\tculture = culture:kipchak\n\t\t\t\tdynasty = none\n\t\t\t\tmartial = 14\n\t\t\t\tprowess = 14\n\t\t\t\ttrait = oumma_mamluk_origin\n\t\t\t}\n\t\t}\n\t\toumma_v07_try_coup_effect = yes",
         ("Test : les mamelouks s'agitent", "Crée un mamelouk adulte si besoin, puis vous envoie l'avertissement du coup (acheter, purger, atabeg, refuser)."),
         ("Test: the mamluks stir", "Creates an adult mamluk if needed, then sends you the coup warning (buy, purge, atabeg, refuse).")),
    ]:
        dbg.append("""%s = {
	picture = { reference = "gfx/interface/illustrations/decisions/decision_misc.dds" }
	decision_group_type = oumma_debug
	sort_order = 80
	ai_check_interval = 0
	is_shown = {
		debug_only = yes
		is_ai = no
	}
	is_valid = { always = yes }
	effect = {
		%s
	}
	ai_will_do = { base = 0 }
}

""" % (key, eff))
        L.add(key, *([fr[0], en[0]]))
        L.add(key + "_desc", fr[1], en[1])
        L.add(key + "_tooltip", fr[1], en[1])
        L.add(key + "_confirm", "OK", "OK")
    put("common/decisions/oumma_v07_debug_decisions.txt", "".join(dbg))


def write():
    for rel, parts in OUT.items():
        path = MOD / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(parts)
        if not body.startswith(HEAD):
            body = HEAD + body
        path.write_text("\ufeff" + body, encoding="utf-8")
        print("écrit", rel)
    write_loc(L, "oumma_v07")


if __name__ == "__main__":
    ulema()
    caliphate()
    mamluks()
    hajj()
    dhimmis()
    waqf_links()
    district_slot()
    movements_allegiance()
    hooks()
    write()
