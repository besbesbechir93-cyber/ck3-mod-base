"""Chantier B (0.6.2) : examens islamiques, sans DLC.

Deux cursus sur un seul moteur : le majlis al-ʿilm (quartier des madrasas) et l'épreuve de furusiyya
(quartier du ribat). Jusqu'à 5 candidats de la cour, 3 épreuves, une note = compétence/3 + dé (0 à 6)
+ bonus de l'organisateur. Le total donne la mention et la récompense.

Écrit : mod/common/traits/oumma_v06_traits.txt, mod/common/scripted_triggers/oumma_v06_exam_triggers.txt,
mod/common/scripted_effects/oumma_v06_exam_effects.txt, mod/common/decisions/oumma_v06_exam_decisions.txt,
mod/events/oumma_v06_exam_events.txt, mod/common/secret_types/oumma_v06_secret_types.txt et les textes.
"""
import pathlib

from loc import Loc, write_loc

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_v06_b.py : ne pas modifier à la main.\n"
NS = "oumma_exam"

# Mentions sur le total des 3 épreuves
PASS, GOOD, EXCELLENT = 15, 21, 27

TRAITS = [
    # clé, icône vanilla, modificateurs, FR (nom, desc), EN (nom, desc)
    ("oumma_hafiz", "lifestyle_poet_1.dds", "\tlearning = 2\n\tmonthly_piety = 0.3\n",
     ("Hafiz", "Ce personnage connaît le Coran par cœur. On l'écoute avec respect dans toutes les mosquées. Il s'obtient par une récitation brillante au majlis, ou parfois à 16 ans après une éducation en érudition."),
     ("Hafiz", "This character knows the Quran by heart, and is heard with respect in every mosque. Gained by a brilliant recitation at the majlis, or sometimes at 16 after a learning education.")),
    ("oumma_talib", "scholarly_court_1.dds", "\tlearning = 1\n\tcharacter_max_merit_level_add = 1\n",
     ("Talib", "Étudiant reconnu par un majlis, ce personnage a reçu sa première ijâza."),
     ("Talib", "A student recognised by a majlis, this character has received a first ijaza.")),
    ("oumma_faqih", "scholarly_court_2.dds", "\tlearning = 2\n\tdiplomacy = 1\n\tmonthly_piety = 0.2\n\tcharacter_max_merit_level_add = 2\n",
     ("Faqih", "Juriste confirmé, ce personnage peut rendre des avis de droit et siéger comme cadi."),
     ("Faqih", "An accomplished jurist, this character may issue legal opinions and sit as a qadi.")),
    ("oumma_mujtahid", "lifestyle_scholar.dds", "\tlearning = 4\n\tdiplomacy = 2\n\tmonthly_piety = 0.5\n\tmonthly_prestige = 0.3\n\tcharacter_max_merit_level_add = 4\n",
     ("Mujtahid", "Maître du droit, ce personnage a le droit de raisonner par lui-même là où les textes se taisent."),
     ("Mujtahid", "A master of the law, this character may reason independently where the texts are silent.")),
    ("oumma_faris", "education_martial_prowess_2.dds", "\tmartial = 1\n\tprowess = 2\n\tcharacter_max_merit_level_add = 2\n",
     ("Faris", "Ce cavalier a passé l'épreuve de furusiyya : il monte, tire et commande comme un maître le lui a appris."),
     ("Faris", "This horseman has passed the furusiyya trial: he rides, shoots and commands as a master taught him.")),
    ("oumma_muallim", "education_martial_prowess_4.dds", "\tmartial = 2\n\tprowess = 4\n\tknight_effectiveness_mult = 0.1\n\tcharacter_max_merit_level_add = 4\n",
     ("Muʿallim", "Maître de furusiyya, ce personnage forme à son tour les cavaliers de la cour."),
     ("Mu'allim", "A master of furusiyya, this character now trains the court's horsemen in turn.")),
]

# Cursus : clé, décision, quartier exigé, compétence de chaque épreuve, trait de commandant de chaque épreuve
TRACKS = {
    "ilm": dict(
        district="oumma_madrasa_district", first=1,
        tests=[("learning", None, "oumma_v06_exam_hafiz_bonus"), ("learning", "diplomacy", "oumma_v06_exam_law_malus"), ("learning", "intrigue", None)],
        commanders=[None, None, None],
        cand="oumma_v06_ilm_candidate_trigger", order="learning"),
    "furu": dict(
        district="oumma_ribat_district", first=101,
        tests=[("martial", "prowess", None), ("prowess", None, None), ("martial", None, "oumma_v06_exam_tactics_bonus")],
        commanders=["open_terrain_expert", "aggressive_attacker", "organizer"],
        cand="oumma_v06_furu_candidate_trigger", order="martial"),
}

L = Loc()


def traits():
    o = [HEAD, "# Traits d'examen. Icônes du jeu de base (chemin), aucune image ajoutée.\n\n"]
    for key, icon, mods, fr, en in TRAITS:
        o.append(f"{key} = {{\n\tcategory = fame\n\tminimum_age = 14\n\ticon = {icon}\n{mods}"
                 "\tshown_in_ruler_designer = no\n}\n\n")
        L.add(f"trait_{key}", fr[0], en[0])
        L.add(f"trait_{key}_desc", fr[1], en[1])
        L.add(f"trait_{key}_character_desc", fr[1], en[1])
    (MOD / "common" / "traits").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "traits" / "oumma_v06_traits.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def triggers():
    o = [HEAD, """
# scope = personnage
oumma_v06_has_ijaza_trigger = {
	OR = { has_trait = oumma_talib has_trait = oumma_faqih has_trait = oumma_mujtahid }
}

oumma_v06_exam_base_candidate_trigger = {
	is_alive = yes
	age >= 14
	is_imprisoned = no
	# Les officiers et gouverneurs du Dar passent aussi les épreuves : leur rang de mérite en dépend.
	OR = {
		is_ruler = no
		oumma_caliphal_in_service_trigger = yes
	}
	oumma_is_muslim_trigger = yes
	NOT = { has_character_flag = oumma_exam_recent }
}

# Candidat au majlis : pas encore Mujtahid
oumma_v06_ilm_candidate_trigger = {
	oumma_v06_exam_base_candidate_trigger = yes
	NOT = { has_trait = oumma_mujtahid }
}

# Candidat à la furusiyya : peut combattre, pas encore Muʿallim. $OWNER$ = l'organisateur
oumma_v06_furu_candidate_trigger = {
	oumma_v06_exam_base_candidate_trigger = yes
	can_be_combatant_based_on_gender_trigger = { ARMY_OWNER = $OWNER$ }
	NOT = { has_trait = oumma_muallim }
}

# L'organisateur tient le quartier demandé dans son domaine
oumma_v06_has_district_trigger = {
	any_directly_owned_province = { province_has_district = $DISTRICT$ }
}
"""]
    (MOD / "common" / "scripted_triggers" / "oumma_v06_exam_triggers.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def cand_trigger(track):
    t = TRACKS[track]
    return f"{t['cand']} = {{ OWNER = root }}" if track == "furu" else f"{t['cand']} = yes"


def effects():
    o = [HEAD, """
# Une épreuve pour tous les candidats de la liste (scope = organisateur).
# Note = compétence principale / 3 (+ compétence secondaire / 6) + dé 0 à 6 + bonus de l'organisateur.
oumma_v06_exam_test_effect = {
	every_in_list = {
		variable = oumma_exam_cands
		limit = { is_alive = yes }
		save_temporary_scope_as = oumma_exam_c
		set_variable = {
			name = oumma_exam_t$N$
			value = {
				value = $SKILL$
				divide = 3
				add = { value = $SKILL2$ divide = 6 }
				add = { integer_range = { min = 0 max = 6 } }
				add = root.var:oumma_exam_bonus
				add = $EXTRA$
				round = yes
			}
		}
		change_variable = { name = oumma_exam_score add = var:oumma_exam_t$N$ }
	}
	ordered_in_list = {
		variable = oumma_exam_cands
		limit = { is_alive = yes }
		order_by = var:oumma_exam_score
		save_scope_as = oumma_exam_star
	}
}

# Mention d'un candidat (scope = candidat) : 0 échec, 1 passable, 2 bien, 3 excellent
oumma_v06_exam_grade_effect = {
	set_variable = { name = oumma_exam_grade value = 0 }
	if = { limit = { var:oumma_exam_score >= %(PASS)d } set_variable = { name = oumma_exam_grade value = 1 } }
	if = { limit = { var:oumma_exam_score >= %(GOOD)d } set_variable = { name = oumma_exam_grade value = 2 } }
	if = { limit = { var:oumma_exam_score >= %(EXCELLENT)d } set_variable = { name = oumma_exam_grade value = 3 } }
	if = { limit = { has_variable = oumma_exam_cheat var:oumma_exam_grade < 2 } set_variable = { name = oumma_exam_grade value = 2 } }
}

# Récompenses du majlis (scope = candidat ; scope:oumma_exam_host = organisateur)
oumma_v06_ilm_reward_effect = {
	oumma_v06_exam_grade_effect = yes
	if = {
		limit = { var:oumma_exam_grade >= 1 NOT = { oumma_v06_has_ijaza_trigger = yes } }
		add_trait = oumma_talib
	}
	else_if = {
		limit = { var:oumma_exam_grade >= 2 has_trait = oumma_talib }
		remove_trait = oumma_talib
		add_trait = oumma_faqih
	}
	else_if = {
		limit = { var:oumma_exam_grade >= 3 has_trait = oumma_faqih }
		remove_trait = oumma_faqih
		add_trait = oumma_mujtahid
	}
	if = {
		limit = { var:oumma_exam_t1 >= 10 NOT = { has_trait = oumma_hafiz } }
		add_trait = oumma_hafiz
	}
	if = {
		limit = { has_variable = oumma_exam_cheat }
		oumma_v06_false_ijaza_effect = yes
	}
	oumma_ijaza_merit_effect = yes
	if = {
		limit = { var:oumma_exam_grade >= 2 }
		hidden_effect = {
			scope:oumma_exam_host = { oumma_front_bonus_effect = { IND = authority VALUE = oumma_v06_exam_front_points } }
		}
	}
	oumma_v06_exam_host_reward_effect = yes
}

# Récompenses de la furusiyya (scope = candidat)
oumma_v06_furu_reward_effect = {
	oumma_v06_exam_grade_effect = yes
	if = {
		limit = { var:oumma_exam_grade >= 1 NOR = { has_trait = oumma_faris has_trait = oumma_muallim } }
		add_trait = oumma_faris
	}
	else_if = {
		limit = { var:oumma_exam_grade >= 3 has_trait = oumma_faris }
		remove_trait = oumma_faris
		add_trait = oumma_muallim
	}
	if = {
		limit = { var:oumma_exam_grade >= 2 }
		oumma_v06_commander_trait_effect = yes
		hidden_effect = {
			scope:oumma_exam_host = { oumma_front_bonus_effect = { IND = pressure VALUE = oumma_v06_exam_front_points_negative } }
		}
	}
	if = {
		limit = { has_variable = oumma_exam_cheat }
		oumma_v06_false_ijaza_effect = yes
	}
	oumma_ijaza_merit_effect = yes
	oumma_v06_exam_host_reward_effect = yes
}

# Trait de commandant de la meilleure épreuve ; s'il l'a déjà, +1 martial
oumma_v06_commander_trait_effect = {
	if = {
		limit = { var:oumma_exam_t1 >= var:oumma_exam_t2 var:oumma_exam_t1 >= var:oumma_exam_t3 }
		oumma_v06_give_commander_effect = { TRAIT = %(C1)s }
	}
	else_if = {
		limit = { var:oumma_exam_t2 >= var:oumma_exam_t3 }
		oumma_v06_give_commander_effect = { TRAIT = %(C2)s }
	}
	else = {
		oumma_v06_give_commander_effect = { TRAIT = %(C3)s }
	}
}

oumma_v06_give_commander_effect = {
	if = {
		limit = { has_trait = $TRAIT$ }
		add_martial_skill = 1
	}
	else = {
		add_trait = $TRAIT$
	}
}

# L'organisateur gagne du prestige pour chaque diplômé
oumma_v06_exam_host_reward_effect = {
	if = {
		limit = { var:oumma_exam_grade >= 1 }
		scope:oumma_exam_host = { add_prestige = oumma_v06_exam_host_prestige }
	}
}

# Fausse ijâza : un vrai secret du jeu (oumma_secret_false_ijaza). Le diplômé en est le propriétaire,
# l'organisateur qui a soudoyé les examinateurs en est la cible et le connaît dès le départ. Les maîtres
# espions peuvent le découvrir, s'en servir comme moyen de pression ou le révéler.
oumma_v06_false_ijaza_effect = {
	add_secret = { type = oumma_secret_false_ijaza target = scope:oumma_exam_host }
	random_secret = {
		limit = { secret_type = oumma_secret_false_ijaza }
		reveal_to = scope:oumma_exam_host
	}
	remove_variable = oumma_exam_cheat
}

# Nettoyage après les résultats (scope = organisateur)
oumma_v06_exam_cleanup_effect = {
	every_in_list = {
		variable = oumma_exam_cands
		add_character_flag = { flag = oumma_exam_recent years = 3 }
		remove_variable = oumma_exam_score
		remove_variable = oumma_exam_t1
		remove_variable = oumma_exam_t2
		remove_variable = oumma_exam_t3
		remove_variable = oumma_exam_grade
		if = { limit = { has_variable = oumma_exam_cheat } remove_variable = oumma_exam_cheat }
	}
	clear_variable_list = oumma_exam_cands
	remove_variable = oumma_exam_bonus
	if = { limit = { has_variable = oumma_exam_grand } remove_variable = oumma_exam_grand }
}

""" % dict(PASS=PASS, GOOD=GOOD, EXCELLENT=EXCELLENT, NS=NS,
           C1=TRACKS["furu"]["commanders"][0], C2=TRACKS["furu"]["commanders"][1], C3=TRACKS["furu"]["commanders"][2])]
    (MOD / "common" / "scripted_effects" / "oumma_v06_exam_effects.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")
    sv = [HEAD, """
# Points d'indicateur gagnés par diplômé (mention bien ou mieux), doublés au grand majlis du calife
oumma_v06_exam_front_points = {
	value = 1
	if = { limit = { scope:oumma_exam_c.var:oumma_exam_grade >= 3 } add = 1 }
	if = { limit = { scope:oumma_exam_host = { has_variable = oumma_exam_grand } } multiply = 2 }
}
oumma_v06_exam_front_points_negative = {
	value = oumma_v06_exam_front_points
	multiply = -1
}
# Récitation : un hafiz gagne 3 points (scope = candidat)
oumma_v06_exam_hafiz_bonus = {
	value = 0
	if = { limit = { has_trait = oumma_hafiz } add = 3 }
}
# Droit : -2 si le candidat n'a pas la foi de l'organisateur, -1 s'il suit un autre madhhab (scope = candidat)
oumma_v06_exam_law_malus = {
	value = 0
	if = { limit = { NOT = { faith = scope:oumma_exam_host.faith } } add = -2 }
	else_if = {
		limit = {
			has_variable = oumma_madhhab
			scope:oumma_exam_host = { has_variable = oumma_madhhab }
			NOR = { AND = { var:oumma_madhhab = flag:hanafi scope:oumma_exam_host.var:oumma_madhhab = flag:hanafi } AND = { var:oumma_madhhab = flag:maliki scope:oumma_exam_host.var:oumma_madhhab = flag:maliki } AND = { var:oumma_madhhab = flag:shafii scope:oumma_exam_host.var:oumma_madhhab = flag:shafii } AND = { var:oumma_madhhab = flag:hanbali scope:oumma_exam_host.var:oumma_madhhab = flag:hanbali } AND = { var:oumma_madhhab = flag:jafari scope:oumma_exam_host.var:oumma_madhhab = flag:jafari } }
		}
		add = -1
	}
}
# Tactique : +1 par trait de commandant déjà acquis, au plus 3 (scope = candidat)
oumma_v06_exam_tactics_bonus = {
	value = number_of_commander_traits
	max = 3
}
oumma_v06_exam_host_prestige = {
	value = 15
	if = { limit = { scope:oumma_exam_host = { has_variable = oumma_exam_grand } } multiply = 2 }
}
"""]
    (MOD / "common" / "script_values" / "oumma_v06_exam_values.txt").write_text("\ufeff" + "".join(sv), encoding="utf-8")


def decisions():
    o = [HEAD, "\n# Examens : majlis al-ʿilm et épreuve de furusiyya, plus le grand majlis du calife.\n\n"]
    specs = [
        ("ilm", "oumma_v06_hold_majlis_decision", "gfx/interface/illustrations/decisions/decision_erudition.dds", 5, 75, False),
        ("furu", "oumma_v06_hold_furusiyya_decision", "gfx/interface/illustrations/decisions/decision_invite_knights.dds", 5, 75, False),
        ("ilm", "oumma_v06_grand_majlis_decision", "gfx/interface/illustrations/decisions/decision_golden_age.dds", 10, 200, True),
    ]
    for track, key, pic, cd, gold, grand in specs:
        t = TRACKS[track]
        shown_extra = "\t\toumma_is_caliph_trigger = yes\n" if grand else ""
        valid_extra = ("\t\tany_directly_owned_province = {\n\t\t\tprovince_has_district = oumma_madrasa_district\n"
                       "\t\t\thas_building_or_higher = pb_oumma_madrasa_03\n\t\t}\n") if grand else ""
        o.append(f"""{key} = {{
	picture = {{ reference = "{pic}" }}
	decision_group_type = oumma
	sort_order = {60 if not grand else 70}
	ai_check_interval = 60
	cooldown = {{ years = {cd} }}
	is_shown = {{
		always = no # 0.8.0 : remplacée par une activité (menu Activités)
		is_ruler = yes
		oumma_is_muslim_trigger = yes
{shown_extra}		oumma_v06_has_district_trigger = {{ DISTRICT = {t['district']} }}
	}}
	is_valid = {{
		custom_tooltip = {{
			text = oumma_v06_exam_no_candidate_tt
			any_courtier = {{ {cand_trigger(track)} }}
		}}
		gold >= {gold}
{valid_extra}	}}
	is_valid_showing_failures_only = {{
		is_imprisoned = no
		is_capable_adult = yes
	}}
	cost = {{ gold = {gold} }}
	effect = {{
		custom_tooltip = {key}_effect_tt
		{"set_variable = { name = oumma_exam_grand value = yes }" if grand else ""}
		trigger_event = {NS}.{t['first']:04d}
	}}
	ai_potential = {{ is_ruler = yes }}
	ai_will_do = {{
		base = 20
		modifier = {{ factor = 0 gold < {gold * 3} }}
	}}
}}

""")
    (MOD / "common" / "decisions" / "oumma_v06_exam_decisions.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def events():
    o = ["\ufeffnamespace = " + NS + "\n\n" + HEAD + "\n"]
    for track, t in TRACKS.items():
        b = t["first"]
        cand = cand_trigger(track)
        theme = "learning" if track == "ilm" else "martial"
        def pick(it, n, intent):
            lim = cand + (" has_activity_intent = oumma_exam_candidate_intent" if intent else "")
            return ("%s = { limit = { %s } order_by = %s max = %d check_range_bounds = no "
                    "root = { add_to_variable_list = { name = oumma_exam_cands target = prev } } "
                    "set_variable = { name = oumma_exam_score value = 0 } }" % (it, lim, t["order"], n))
        pick_act10, pick_act5 = pick("ordered_attending_character", 10, True), pick("ordered_attending_character", 5, True)
        pick_court10, pick_court5 = pick("ordered_courtier", 10, False), pick("ordered_courtier", 5, False)
        # Ouverture
        o.append(f"""{NS}.{b:04d} = {{
	type = character_event
	title = {NS}.{b:04d}.t
	desc = {NS}.{b:04d}.desc
	theme = {theme}
	left_portrait = {{ character = root animation = personality_rational }}
	right_portrait = {{ character = scope:oumma_exam_star animation = happiness }}
	immediate = {{
		save_scope_as = oumma_exam_host
		clear_variable_list = oumma_exam_cands
		set_variable = {{ name = oumma_exam_bonus value = 0 }}
		# 0.8.0 : dans l'activité, l'hôte qui examine lui-même donne 1 point de plus par épreuve
		if = {{
			limit = {{ has_activity_intent = oumma_examiner_intent }}
			set_variable = {{ name = oumma_exam_bonus value = 1 }}
		}}
		# 0.8.0 : les candidats sont les invités de l'activité qui ont choisi « Passer l'examen »
		# (5 candidats, 10 au grand majlis ou à la grande furusiyya)
		if = {{
			limit = {{ exists = scope:activity has_variable = oumma_exam_grand }}
			scope:activity = {{ {pick_act10} }}
		}}
		else_if = {{
			limit = {{ exists = scope:activity }}
			scope:activity = {{ {pick_act5} }}
		}}
		# Sans candidat invité : les meilleurs courtisans, comme avant
		if = {{
			limit = {{ NOT = {{ has_variable_list = oumma_exam_cands }} has_variable = oumma_exam_grand }}
			{pick_court10}
		}}
		else_if = {{
			limit = {{ NOT = {{ has_variable_list = oumma_exam_cands }} }}
			{pick_court5}
		}}
		ordered_in_list = {{
			variable = oumma_exam_cands
			order_by = {t['order']}
			save_scope_as = oumma_exam_star
		}}
	}}
	option = {{
		name = {NS}.{b:04d}.a
		trigger_event = {{ id = {NS}.{b + 1:04d} days = 3 }}
		ai_chance = {{ base = 50 }}
	}}
	option = {{
		name = {NS}.{b:04d}.b
		trigger = {{ gold >= 100 }}
		remove_short_term_gold = 100
		set_variable = {{ name = oumma_exam_bonus value = 2 }}
		trigger_event = {{ id = {NS}.{b + 1:04d} days = 3 }}
		ai_chance = {{ base = 25 }}
	}}
}}

""")
        # Trois épreuves
        for i, (s1, s2, bonus_trait) in enumerate(t["tests"], 1):
            eid = b + i
            extra = bonus_trait or "0"  # nom de valeur scriptée : pas d'accolades dans un argument de macro
            nxt = f"trigger_event = {{ id = {NS}.{eid + 1:04d} days = 2 }}"
            cheat = ""
            if i == 3:
                cheat = f"""	option = {{
		name = {NS}.{eid:04d}.c
		trigger = {{
			gold >= 100
			any_in_list = {{ variable = oumma_exam_cands is_close_family_of = root }}
		}}
		remove_short_term_gold = 100
		random_in_list = {{
			variable = oumma_exam_cands
			limit = {{ is_close_family_of = root }}
			set_variable = {{ name = oumma_exam_cheat value = yes }}
		}}
		custom_tooltip = {NS}.{eid:04d}.c.tt
		{nxt}
		ai_chance = {{ base = 5 modifier = {{ add = 20 has_trait = deceitful }} }}
	}}
"""
            o.append(f"""{NS}.{eid:04d} = {{
	type = character_event
	title = {NS}.{eid:04d}.t
	desc = {NS}.{eid:04d}.desc
	theme = {theme}
	left_portrait = {{ character = root animation = personality_rational }}
	right_portrait = {{ character = scope:oumma_exam_star animation = {"thinking" if track == "ilm" else "marshal"} }}
	immediate = {{
		oumma_v06_exam_test_effect = {{ N = {i} SKILL = {s1} SKILL2 = {s2 or s1} EXTRA = {extra} }}
	}}
	option = {{
		name = {NS}.{eid:04d}.a
		{nxt}
		ai_chance = {{ base = 50 }}
	}}
	option = {{
		name = {NS}.{eid:04d}.b
		trigger = {{ {"piety >= 25" if track == "ilm" else "prestige >= 25"} }}
		{"add_piety = -25" if track == "ilm" else "add_prestige = -25"}
		every_in_list = {{ variable = oumma_exam_cands change_variable = {{ name = oumma_exam_score add = 1 }} }}
		custom_tooltip = {NS}.{eid:04d}.b.tt
		{nxt}
		ai_chance = {{ base = 15 }}
	}}
{cheat}}}

""")
        # Résultats
        rid = b + 4
        reward = "oumma_v06_ilm_reward_effect" if track == "ilm" else "oumma_v06_furu_reward_effect"
        o.append(f"""{NS}.{rid:04d} = {{
	type = character_event
	title = {NS}.{rid:04d}.t
	desc = {NS}.{rid:04d}.desc
	theme = {theme}
	left_portrait = {{ character = root animation = happiness }}
	right_portrait = {{ character = scope:oumma_exam_star animation = {"happiness" if track == "ilm" else "personality_bold"} }}
	immediate = {{
		save_scope_as = oumma_exam_host
		ordered_in_list = {{
			variable = oumma_exam_cands
			limit = {{ is_alive = yes }}
			order_by = var:oumma_exam_score
			save_scope_as = oumma_exam_star
		}}
		# 0.8.2 : la mention est calculée ici, avant l'option, sinon l'infobulle lit une variable absente
		hidden_effect = {{
			every_in_list = {{
				variable = oumma_exam_cands
				limit = {{ is_alive = yes }}
				oumma_v06_exam_grade_effect = yes
			}}
		}}
	}}
	option = {{
		name = {NS}.{rid:04d}.a
		every_in_list = {{
			variable = oumma_exam_cands
			limit = {{ is_alive = yes }}
			save_scope_as = oumma_exam_c
			{reward} = yes
		}}
		hidden_effect = {{ oumma_v06_exam_cleanup_effect = yes }}
		ai_chance = {{ base = 100 }}
	}}
}}

""")
    # Fausse ijâza révélée (scope = diplômé ; scope:secret sauvé par on_expose)
    o.append(f"""{NS}.0201 = {{
	type = character_event
	title = {NS}.0201.t
	desc = {NS}.0201.desc
	theme = intrigue
	left_portrait = {{ character = root animation = shame }}
	right_portrait = {{ character = scope:oumma_exam_host animation = worry }}
	immediate = {{
		scope:secret ?= {{ secret_target ?= {{ save_scope_as = oumma_exam_host }} }}
	}}
	option = {{
		name = {NS}.0201.a
		add_prestige = -100
		if = {{ limit = {{ has_trait = oumma_mujtahid }} remove_trait = oumma_mujtahid }}
		if = {{ limit = {{ has_trait = oumma_faqih }} remove_trait = oumma_faqih }}
		if = {{ limit = {{ has_trait = oumma_talib }} remove_trait = oumma_talib }}
		if = {{ limit = {{ has_trait = oumma_muallim }} remove_trait = oumma_muallim }}
		if = {{ limit = {{ has_trait = oumma_faris }} remove_trait = oumma_faris }}
		oumma_ijaza_merit_effect = yes
		scope:oumma_exam_host ?= {{ add_prestige = -150 }}
	}}
}}
""")
    (MOD / "events" / "oumma_v06_exam_events.txt").write_text("".join(o), encoding="utf-8")
    (MOD / "common" / "on_action" / "oumma_v06_b_on_actions.txt").unlink(missing_ok=True)  # remplacé par le secret
    sec = [HEAD, """
# Fausse ijâza ou fausse épreuve de furusiyya : diplôme obtenu en soudoyant les examinateurs.
oumma_secret_false_ijaza = {
	category = civil
	is_valid = {
		scope:secret_owner = {
			OR = {
				has_trait = oumma_talib
				has_trait = oumma_faqih
				has_trait = oumma_mujtahid
				has_trait = oumma_faris
				has_trait = oumma_muallim
			}
		}
	}
	is_shunned = { always = yes }
	is_criminal = { always = no }
	on_expose = {
		save_scope_as = secret
		scope:secret_owner = { trigger_event = """ + NS + """.0201 }
	}
}
"""]
    (MOD / "common" / "secret_types").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "secret_types" / "oumma_v06_secret_types.txt").write_text("\ufeff" + "".join(sec), encoding="utf-8")


def texts():
    L.add("oumma_v06_court_ijaza_bonus", "Ijâza (examens)", "Ijaza (examinations)")
    star = "[oumma_exam_star.GetShortUIName]"
    score = "[oumma_exam_star.MakeScope.Var('oumma_exam_score').GetValue|0]"
    L.add("oumma_v06_exam_no_candidate_tt", "Un courtisan musulman de 14 ans ou plus peut se présenter (pas d'examen pour lui depuis 3 ans)",
          "A Muslim courtier aged 14 or more can sit the examination (none for them in the last 3 years)")
    L.add("oumma_v06_hold_majlis_decision", "Tenir un majlis al-ʿilm", "Hold a Majlis al-'Ilm")
    L.add("oumma_v06_hold_majlis_decision_desc", "Les maîtres de la madrasa interrogent les étudiants de la cour. Les meilleurs reçoivent une ijâza qui les autorise à enseigner.",
          "The madrasa's masters examine the court's students. The best receive an ijaza that licenses them to teach.")
    L.add("oumma_v06_hold_majlis_decision_tooltip", "Jusqu'à 5 candidats, 3 épreuves : récitation, droit, débat.", "Up to 5 candidates, 3 trials: recitation, law, debate.")
    L.add("oumma_v06_hold_majlis_decision_confirm", "Ouvrir le majlis", "Open the majlis")
    L.add("oumma_v06_hold_majlis_decision_effect_tt",
          f"Jusqu'à 5 courtisans passent 3 épreuves. Mention bien : Talib puis Faqih ; excellent : Mujtahid. Chaque mention bien ou mieux renforce l'#V Autorité#! du front.",
          f"Up to 5 courtiers sit 3 trials. Good grade: Talib then Faqih; excellent: Mujtahid. Each good or better grade strengthens the front's #V Authority#!.")
    L.add("oumma_v06_hold_furusiyya_decision", "Tenir une épreuve de furusiyya", "Hold a Furusiyya Trial")
    L.add("oumma_v06_hold_furusiyya_decision_desc", "Sur le maydân, les jeunes cavaliers de la cour montrent ce que leurs maîtres leur ont appris.",
          "On the maydan, the court's young horsemen show what their masters have taught them.")
    L.add("oumma_v06_hold_furusiyya_decision_tooltip", "Jusqu'à 5 candidats, 3 épreuves : équitation, tir à l'arc, tactique.", "Up to 5 candidates, 3 trials: riding, archery, tactics.")
    L.add("oumma_v06_hold_furusiyya_decision_confirm", "Ouvrir l'épreuve", "Open the trial")
    L.add("oumma_v06_hold_furusiyya_decision_effect_tt",
          "Jusqu'à 5 courtisans passent 3 épreuves. Passable : Faris ; bien : un trait de commandant ; excellent : Muʿallim. Chaque mention bien ou mieux fait baisser la #V Pression#! du front.",
          "Up to 5 courtiers sit 3 trials. Pass: Faris; good: a commander trait; excellent: Mu'allim. Each good or better grade lowers the front's #V Pressure#!.")
    L.add("oumma_v06_grand_majlis_decision", "Tenir le grand majlis du calife", "Hold the Caliph's Grand Majlis")
    L.add("oumma_v06_grand_majlis_decision_desc", "Le calife convoque les savants de tout le monde musulman dans sa grande madrasa.",
          "The caliph summons scholars from the whole Muslim world to his great madrasa.")
    L.add("oumma_v06_grand_majlis_decision_tooltip", "Exige une madrasa de niveau III. Récompenses doublées.", "Requires a level III madrasa. Rewards doubled.")
    L.add("oumma_v06_grand_majlis_decision_confirm", "Convoquer les savants", "Summon the scholars")
    L.add("oumma_v06_grand_majlis_decision_effect_tt", "Comme un majlis al-ʿilm, mais le prestige et l'#V Autorité#! gagnés sont doublés.",
          "Like a Majlis al-'Ilm, but the prestige and #V Authority#! gained are doubled.")
    ev = {
        1: ("Le majlis s'ouvre", f"Les étudiants s'assoient en cercle devant les maîtres. Le plus en vue est {star}. Tout le monde attend de voir qui sortira avec une ijâza.",
            "The Majlis Opens", f"The students sit in a circle before the masters. The most promising is {star}. Everyone waits to see who will leave with an ijaza.",
            ("Que l'examen commence.", "Let the examination begin."), ("Faire venir un grand maître (100 or)", "Bring in a great master (100 gold)")),
        2: ("Première épreuve : la récitation", f"Chaque candidat récite une sourate entière sans regarder le texte. Ceux qui sont déjà hafiz ont un net avantage. Après cette épreuve, {star} est en tête.",
            "First Trial: Recitation", f"Each candidate recites a whole surah without looking at the text. Those who are already hafiz have a clear advantage. After this trial, {star} leads.",
            ("Écouter en silence.", "Listen in silence."), ("Prier pour les candidats (25 piété)", "Pray for the candidates (25 piety)")),
        3: ("Deuxième épreuve : le droit", f"Les maîtres posent des cas de droit : héritages, contrats, serments rompus. Un candidat d'une autre foi ou d'un autre madhhab que le vôtre perd des points. {star} est toujours en tête.",
            "Second Trial: Law", f"The masters set legal cases: inheritances, contracts, broken oaths. A candidate of another faith or madhhab than yours loses points. {star} still leads.",
            ("Écouter les réponses.", "Hear the answers."), ("Prier pour les candidats (25 piété)", "Pray for the candidates (25 piety)")),
        4: ("Troisième épreuve : la munâzara", f"Deux par deux, les candidats débattent devant l'assemblée. L'éloquence compte autant que le savoir. {star} mène le majlis.",
            "Third Trial: The Munazara", f"In pairs, the candidates debate before the assembly. Eloquence counts as much as learning. {star} leads the majlis.",
            ("Laisser les maîtres juger.", "Let the masters judge."), ("Prier pour les candidats (25 piété)", "Pray for the candidates (25 piety)")),
        5: ("Les ijâzas sont remises", f"Les maîtres rendent leur jugement. Le meilleur candidat, {star}, obtient un total de {score} points. Il faut {PASS} points pour passer, {GOOD} pour la mention bien et {EXCELLENT} pour l'excellence.",
            "The Ijazas Are Granted", f"The masters give their verdict. The best candidate, {star}, scores {score} points. {PASS} points are needed to pass, {GOOD} for a good grade and {EXCELLENT} for excellence.",
            ("Remettre les ijâzas.", "Grant the ijazas."), None),
        101: ("L'épreuve de furusiyya", f"Les cavaliers se rangent sur le maydân, chevaux sellés et arcs tendus. Le plus prometteur est {star}.",
              "The Furusiyya Trial", f"The horsemen line up on the maydan, horses saddled and bows strung. The most promising is {star}.",
              ("Que l'épreuve commence.", "Let the trial begin."), ("Engager un maître d'armes (100 or)", "Hire a master-at-arms (100 gold)")),
        102: ("Première épreuve : l'équitation", f"Au galop, les candidats ramassent une lance plantée au sol et la replantent plus loin. {star} est en tête.",
              "First Trial: Riding", f"At full gallop, the candidates pick up a lance from the ground and plant it further on. {star} leads.",
              ("Regarder la course.", "Watch the run."), ("Offrir un prix au vainqueur (25 prestige)", "Offer a prize to the winner (25 prestige)")),
        103: ("Deuxième épreuve : le tir à l'arc", f"Les cavaliers tirent au galop sur une cible de paille, puis se retournent en selle pour tirer en arrière. {star} reste en tête.",
              "Second Trial: Archery", f"The horsemen shoot at a straw target at full gallop, then turn in the saddle to shoot backwards. {star} still leads.",
              ("Compter les flèches.", "Count the arrows."), ("Offrir un prix au vainqueur (25 prestige)", "Offer a prize to the winner (25 prestige)")),
        104: ("Troisième épreuve : la tactique", f"Chaque candidat mène un petit escadron dans une bataille simulée. Les traits de commandant déjà acquis rapportent des points. {star} commande le mieux.",
              "Third Trial: Tactics", f"Each candidate leads a small squadron in a mock battle. Commander traits already earned are worth points. {star} commands best.",
              ("Laisser les maîtres juger.", "Let the masters judge."), ("Offrir un prix au vainqueur (25 prestige)", "Offer a prize to the winner (25 prestige)")),
        105: ("Les cavaliers sont jugés", f"Les maîtres de furusiyya rendent leur jugement. Le meilleur cavalier, {star}, obtient {score} points. Il faut {PASS} points pour passer, {GOOD} pour un trait de commandant et {EXCELLENT} pour devenir maître.",
              "The Horsemen Are Judged", f"The furusiyya masters give their verdict. The best horseman, {star}, scores {score} points. {PASS} points are needed to pass, {GOOD} for a commander trait and {EXCELLENT} to become a master.",
              ("Proclamer les résultats.", "Proclaim the results."), None),
    }
    for n, (tf, df, te, de, a, b) in ev.items():
        k = f"{NS}.{n:04d}"
        L.add(k + ".t", tf, te)
        L.add(k + ".desc", df, de)
        L.add(k + ".a", a[0], a[1])
        if b:
            L.add(k + ".b", b[0], b[1])
        if n in (2, 3, 4, 102, 103, 104):
            L.add(k + ".b.tt", "Tous les candidats : +1 point", "All candidates: +1 point")
    for n in (4, 104):
        k = f"{NS}.{n:04d}"
        L.add(k + ".c", "Glisser une bourse aux examinateurs pour un proche (100 or)", "Slip the examiners a purse for a relative (100 gold)")
        L.add(k + ".c.tt", "Votre proche obtient au moins la mention bien, mais porte désormais un secret : « Diplôme acheté ». Un maître espion peut le découvrir et s'en servir contre lui ou contre vous.",
              "Your relative gets at least a good grade, but now carries a secret: \"Bought Diploma\". A spymaster may discover it and use it against them or you.")
    L.add("oumma_secret_false_ijaza", "Diplôme acheté", "Bought Diploma")
    L.add("oumma_secret_false_ijaza_desc", "A obtenu son diplôme grâce aux pots-de-vin de [TARGET_CHARACTER.GetShortUIName]",
          "Earned their diploma through [TARGET_CHARACTER.GetShortUIName]'s bribes")
    L.add("oumma_secret_false_ijaza_tooltip_desc", "Ce personnage doit son ijâza ou son titre de cavalier à une bourse glissée aux examinateurs par [TARGET_CHARACTER.GetShortUIName].",
          "This character owes their ijaza or horseman's title to a purse that [TARGET_CHARACTER.GetShortUIName] slipped to the examiners.")
    L.add("oumma_secret_false_ijaza_type_desc", "Ce personnage a obtenu son diplôme en faisant soudoyer les examinateurs.",
          "This character earned their diploma by having the examiners bribed.")
    L.add(f"{NS}.0201.t", "Une ijâza achetée", "A Bought Ijaza")
    L.add(f"{NS}.0201.desc", "On murmure dans les mosquées que mon diplôme a été payé. Les maîtres l'ont annulé, et celui qui avait soudoyé les examinateurs est couvert de honte.",
          "Word in the mosques is that my diploma was paid for. The masters have revoked it, and the one who bribed the examiners is covered in shame.")
    L.add(f"{NS}.0201.a", "La honte retombe sur nous deux.", "The shame falls on us both.")
    write_loc(L, "oumma_v06_b")


if __name__ == "__main__":
    traits()
    triggers()
    effects()
    decisions()
    events()
    texts()
    print("chantier B écrit :", len(TRAITS), "traits, 3 décisions,", 11, "événements")
