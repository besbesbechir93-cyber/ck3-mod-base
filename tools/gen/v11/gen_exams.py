"""Examens (0.11.0) : majlis al-'ilm et furusiyya, calqués sur les examens impériaux du jeu de base.

Modèles lus dans base/game :
- common/activities/activity_types/local_examination.txt et imperial_examination.txt : phases (réunion,
  préparation, épreuves, épreuve finale), sous-groupes d'invités, options de sévérité, open_invite, greffons ;
- events/activities/imperial_examination_activity/imperial_examination_events.txt : type activity_event,
  duels, avantages, tricheries, toasts et journal ;
- common/scripted_effects/tgp_imperial_examination_scripted_effects.txt : tableau des scores, récompenses ;
- gui/activity_window_widgets/imperial_examination_*.gui : tableau des scores et progression.
Les variables du jeu (imperial_examination_score, has_exam_advantage, has_bribed_examiner...) sont reprises
telles quelles : les valeurs et l'interface vanilla les lisent déjà.

Propre au mod : les trois degrés de l'ijâza et de la furusiyya, la chaîne des maîtres (isnad), la prise de
risque dans chaque épreuve, la dispute finale, la fausse ijâza.

Remplace tools/gen/v06/gen_v06_b.py et la partie « examens » de tools/gen/v08/gen_v08.py.

    python3 tools/gen/v11/gen_exams.py
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "v06"))
sys.path.insert(0, str(HERE.parent / "v08"))
from loc import Loc, write_loc  # noqa: E402
import gen_v08 as g8  # noqa: E402
import exam_events  # noqa: E402

ROOT = HERE.parents[2]
MOD = ROOT / "mod"
BASE = ROOT / "base" / "game"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v11/gen_exams.py : ne pas modifier à la main.\n"
L = Loc()
g8.L = L  # act_loc, option_loc et phase_loc écrivent dans nos textes

# Degré visé -> points demandés (sur 120 aux trois épreuves, 160 avec la dispute finale)
REQUIRED = {1: 50, 2: 60, 3: 80}
SEVERITY = {"lenient": -10, "usual": 0, "severe": 15}

# Les trois degrés de chaque cursus. Plafonds de mérite cumulés identiques à ceux des trois examens du jeu
# de base (tgp_passed_provincial/metropolitan/palace_exam_modifier : +2, +2, +3).
LADDER = {
    "ilm": ["oumma_talib", "oumma_faqih", "oumma_mujtahid"],
    "furu": ["oumma_faris", "oumma_muallim", "oumma_ustadh"],
}
TRAITS = [
    ("oumma_hafiz", "lifestyle_poet_1.dds", "\tlearning = 2\n\tmonthly_piety = 0.3\n",
     ("Hafiz", "Ce personnage connaît le Coran par cœur. On l'écoute avec respect dans toutes les mosquées. Il s'obtient par une récitation parfaite au majlis, ou parfois à 16 ans après une éducation en érudition."),
     ("Hafiz", "This character knows the Quran by heart, and is heard with respect in every mosque. Gained by a flawless recitation at the majlis, or sometimes at 16 after a learning education.")),
    ("oumma_talib", "scholarly_court_1.dds", "\tlearning = 1\n\tcharacter_max_merit_level_add = 2\n",
     ("Talib", "Premier degré : un majlis a remis à ce personnage sa première ijâza. Au service du Dar, son mérite peut atteindre le rang d'une charge de royaume."),
     ("Talib", "First degree: a majlis has granted this character a first ijaza. In the service of the Dar, their merit may reach the rank of a kingdom office.")),
    ("oumma_faqih", "scholarly_court_2.dds", "\tlearning = 2\n\tdiplomacy = 1\n\tmonthly_piety = 0.2\n\tcharacter_max_merit_level_add = 4\n",
     ("Faqih", "Deuxième degré : juriste confirmé, ce personnage rend des avis de droit et siège comme cadi. Au service du Dar, son mérite peut atteindre le rang d'une charge d'empire."),
     ("Faqih", "Second degree: an accomplished jurist, this character issues legal opinions and sits as a qadi. In the service of the Dar, their merit may reach the rank of an empire office.")),
    ("oumma_mujtahid", "lifestyle_scholar.dds", "\tlearning = 4\n\tdiplomacy = 2\n\tmonthly_piety = 0.5\n\tmonthly_prestige = 0.3\n\tcharacter_max_merit_level_add = 7\n",
     ("Mujtahid", "Troisième degré, accordé seulement après la dispute finale d'un grand majlis : ce maître du droit raisonne par lui-même là où les textes se taisent. Rien ne limite plus son mérite."),
     ("Mujtahid", "Third degree, granted only after the final disputation of a grand majlis: this master of the law reasons independently where the texts are silent. Nothing limits their merit any more.")),
    ("oumma_faris", "education_martial_prowess_2.dds", "\tmartial = 1\n\tprowess = 2\n\tpursue_efficiency = 0.1\n\tcharacter_max_merit_level_add = 2\n",
     ("Faris", "Premier degré : ce cavalier a passé l'épreuve de furusiyya et peut mener un escadron. Au service du Dar, son mérite peut atteindre le rang d'une charge de royaume."),
     ("Faris", "First degree: this horseman has passed the furusiyya trial and may lead a squadron. In the service of the Dar, their merit may reach the rank of a kingdom office.")),
    ("oumma_muallim", "education_martial_prowess_4.dds", "\tmartial = 2\n\tprowess = 4\n\tmin_combat_roll = 1\n\tpursue_efficiency = 0.15\n\tknight_effectiveness_mult = 0.1\n\tcharacter_max_merit_level_add = 4\n",
     ("Mu'allim", "Deuxième degré : maître de furusiyya, ce personnage forme les cavaliers et peut mener l'armée d'un royaume. Au service du Dar, son mérite peut atteindre le rang d'une charge d'empire."),
     ("Mu'allim", "Second degree: a master of furusiyya, this character trains horsemen and may lead the army of a kingdom. In the service of the Dar, their merit may reach the rank of an empire office.")),
    ("oumma_ustadh", "blademaster_3.dds", "\tmartial = 4\n\tprowess = 5\n\tmin_combat_roll = 2\n\tmax_combat_roll = 2\n\tpursue_efficiency = 0.2\n\tknight_effectiveness_mult = 0.2\n\tmonthly_prestige = 0.3\n\tcharacter_max_merit_level_add = 7\n",
     ("Ustadh", "Troisième degré, accordé seulement après la bataille finale d'une grande furusiyya : les armées de tout l'islam suivraient ce maître de guerre. Rien ne limite plus son mérite."),
     ("Ustadh", "Third degree, granted only after the final battle of a grand furusiyya: the armies of all Islam would follow this master of war. Nothing limits their merit any more.")),
]
ALL_DEGREES = LADDER["ilm"] + LADDER["furu"]


def put(rel, body, head=True):
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\ufeff" + (HEAD if head else "") + body, encoding="utf-8")


###############################################################################
# Traits, déclencheurs, valeurs
###############################################################################

def traits():
    o = ["# Diplômes. Icônes du jeu de base (chemin), aucune image ajoutée.\n\n"]
    for key, icon, mods, fr, en in TRAITS:
        o.append(f"{key} = {{\n\tcategory = fame\n\tminimum_age = 14\n\ticon = {icon}\n{mods}"
                 "\tshown_in_ruler_designer = no\n}\n\n")
        L.add(f"trait_{key}", fr[0], en[0])
        L.add(f"trait_{key}_desc", fr[1], en[1])
        L.add(f"trait_{key}_character_desc", fr[1], en[1])
    put("common/traits/oumma_v06_traits.txt", "".join(o))


MADHHABS = ["hanafi", "maliki", "shafii", "hanbali", "jafari"]


def triggers():
    same = "\n".join(f"\t\tAND = {{ var:oumma_madhhab = flag:{m} scope:host.var:oumma_madhhab = flag:{m} }}" for m in MADHHABS)
    put("common/scripted_triggers/oumma_v06_exam_triggers.txt", f"""
# scope = personnage
oumma_v06_has_ijaza_trigger = {{
	OR = {{ has_trait = oumma_talib has_trait = oumma_faqih has_trait = oumma_mujtahid }}
}}

oumma_v06_exam_base_candidate_trigger = {{
	is_alive = yes
	age >= 14
	is_imprisoned = no
	# Courtisans, officiers et gouverneurs du Dar (leur rang de mérite en dépend) et joueurs.
	# Comtes et ducs qui ont déjà le deuxième degré visent le troisième : en 947, 27 des
	# 36 muallim étaient souverains et ne pouvaient plus se présenter nulle part (E-114).
	OR = {{
		is_ruler = no
		is_ai = no
		oumma_caliphal_in_service_trigger = yes
		AND = {{
			highest_held_title_tier <= tier_duchy
			OR = {{ has_trait = oumma_faqih has_trait = oumma_muallim }}
		}}
	}}
	oumma_is_muslim_trigger = yes
	NOT = {{ has_character_flag = oumma_exam_recent }}
	NAND = {{
		has_trait = oumma_mujtahid
		has_trait = oumma_ustadh
	}}
}}

# scope = hôte IA : il tient le grand examen sans bâtiment (E-108)
oumma_exam_ai_grand_host_trigger = {{
	is_ai = yes
	OR = {{
		oumma_is_caliph_trigger = yes
		highest_held_title_tier >= tier_empire
	}}
}}

# scope = activité
oumma_exam_is_grand_trigger = {{
	OR = {{
		AND = {{
			has_activity_type = activity_oumma_majlis
			has_activity_option = {{ category = oumma_majlis_scale option = oumma_majlis_grand }}
		}}
		AND = {{
			has_activity_type = activity_oumma_furusiyya
			has_activity_option = {{ category = oumma_furusiyya_scale option = oumma_furusiyya_grand }}
		}}
	}}
}}
oumma_exam_is_severe_trigger = {{
	has_activity_option = {{ category = oumma_exam_severity option = oumma_exam_severe }}
}}
oumma_exam_is_lenient_trigger = {{
	has_activity_option = {{ category = oumma_exam_severity option = oumma_exam_lenient }}
}}

# scope = personnage présent. Un examen ordinaire mène aux deux premiers degrés, le troisième se gagne au grand.
oumma_exam_can_stand_trigger = {{
	oumma_v06_exam_base_candidate_trigger = yes
	this != scope:host
	oumma_exam_serious_candidate_trigger = yes
	trigger_if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		NOT = {{ has_trait = oumma_mujtahid }}
		trigger_if = {{
			limit = {{ scope:activity = {{ oumma_exam_is_grand_trigger = no }} }}
			NOT = {{ has_trait = oumma_faqih }}
		}}
	}}
	trigger_else = {{
		can_be_combatant_based_on_gender_trigger = {{ ARMY_OWNER = scope:host }}
		NOT = {{ has_trait = oumma_ustadh }}
		trigger_if = {{
			limit = {{ scope:activity = {{ oumma_exam_is_grand_trigger = no }} }}
			NOT = {{ has_trait = oumma_muallim }}
		}}
	}}
}}

# scope = personnage présent. Un joueur se présente s'il le veut ; les autres doivent avoir une chance réelle,
# et la famille du souverain ne remplit pas les rangs : les conjoints de souverains assistent, sans concourir.
oumma_exam_serious_candidate_trigger = {{
	trigger_if = {{
		limit = {{ is_ai = yes }}
		trigger_if = {{
			limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
			learning >= mediocre_skill_rating
		}}
		trigger_else = {{
			OR = {{
				martial >= mediocre_skill_rating
				prowess >= decent_skill_rating
			}}
		}}
		trigger_if = {{
			limit = {{ is_ruler = no }}
			NOT = {{ any_consort = {{ is_ruler = yes }} }}
		}}
	}}
}}

# scope = personnage présent : digne de siéger parmi les maîtres
oumma_exam_can_examine_trigger = {{
	is_adult = yes
	oumma_is_muslim_trigger = yes
	this != scope:host
	# Un diplômé qui n'a plus rien à passer ici juge, même s'il était venu en candidat.
	NAND = {{
		has_activity_intent = oumma_exam_candidate_intent
		oumma_exam_can_stand_trigger = yes
	}}
	trigger_if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		OR = {{
			has_trait = oumma_faqih
			has_trait = oumma_mujtahid
			learning >= very_high_skill_rating
		}}
	}}
	trigger_else = {{
		OR = {{
			has_trait = oumma_muallim
			has_trait = oumma_ustadh
			martial >= very_high_skill_rating
		}}
	}}
}}

# scope = candidat
oumma_exam_passed_trigger = {{
	NOT = {{ has_variable = been_caught_cheating_longterm }}
	has_variable = imperial_examination_score
	var:imperial_examination_score >= oumma_exam_required_score
	trigger_if = {{
		limit = {{ oumma_exam_degree_sought >= 3 }}
		has_variable = oumma_exam_finalist
	}}
}}

oumma_exam_same_madhhab_trigger = {{
	has_variable = oumma_madhhab
	scope:host = {{ has_variable = oumma_madhhab }}
	OR = {{
{same}
	}}
}}

# L'organisateur tient le quartier demandé dans son domaine
oumma_v06_has_district_trigger = {{
	any_directly_owned_province = {{ province_has_district = $DISTRICT$ }}
}}
""")
    L.add("oumma_v06_court_ijaza_bonus", "Ijâza (examens)", "Ijaza (examinations)")


def values():
    put("common/script_values/oumma_v06_exam_values.txt", f"""
# scope = candidat. Degré visé : 1, 2 ou 3.
oumma_exam_degree_sought = {{
	value = 1
	if = {{
		limit = {{ involved_activity ?= {{ has_activity_type = activity_oumma_majlis }} }}
		if = {{ limit = {{ has_trait = oumma_talib }} value = 2 }}
		else_if = {{ limit = {{ OR = {{ has_trait = oumma_faqih has_trait = oumma_mujtahid }} }} value = 3 }}
	}}
	else_if = {{
		limit = {{ involved_activity ?= {{ has_activity_type = activity_oumma_furusiyya }} }}
		if = {{ limit = {{ has_trait = oumma_faris }} value = 2 }}
		else_if = {{ limit = {{ OR = {{ has_trait = oumma_muallim has_trait = oumma_ustadh }} }} value = 3 }}
	}}
}}

# scope = candidat. Points à atteindre pour le degré visé.
oumma_exam_required_score = {{
	value = {REQUIRED[1]}
	if = {{ limit = {{ oumma_exam_degree_sought = 2 }} value = {REQUIRED[2]} }}
	else_if = {{ limit = {{ oumma_exam_degree_sought = 3 }} value = {REQUIRED[3]} }}
	if = {{
		limit = {{ involved_activity ?= {{ oumma_exam_is_severe_trigger = yes }} }}
		add = {SEVERITY['severe']}
	}}
	else_if = {{
		limit = {{ involved_activity ?= {{ oumma_exam_is_lenient_trigger = yes }} }}
		add = {SEVERITY['lenient']}
	}}
}}

# Affiché à côté des avantages : seulement pour un candidat.
oumma_exam_required_score_shown = {{
	value = 0
	if = {{
		limit = {{
			involved_activity ?= {{
				OR = {{
					has_activity_type = activity_oumma_majlis
					has_activity_type = activity_oumma_furusiyya
				}}
			}}
			is_in_guest_subset = {{ name = entrants }}
		}}
		add = oumma_exam_required_score
	}}
}}

# Une mention : vingt points de plus que demandé, comme une grande réussite de plus.
oumma_exam_distinction_score = {{
	value = oumma_exam_required_score
	add = imperial_examination_great_success_value
}}

# Compétence à dominer dans une épreuve : elle monte avec le degré visé.
oumma_exam_duel_difficulty = {{
	value = decent_skill_rating
	add = {{ value = oumma_exam_degree_sought subtract = 1 multiply = 2 }}
}}

oumma_exam_advantage_mult = {{
	value = 1
	if = {{
		limit = {{ has_variable = has_exam_advantage }}
		add = {{ value = var:has_exam_advantage multiply = 0.5 max = 1 }}
	}}
}}

# Aptitude avant la première épreuve, comme imperial_examination_entry_value.
oumma_exam_aptitude = {{
	value = 0
	if = {{
		limit = {{ involved_activity ?= {{ has_activity_type = activity_oumma_majlis }} }}
		add = learning
		add = {{ value = diplomacy divide = 3 }}
		if = {{ limit = {{ has_trait = oumma_hafiz }} add = 5 }}
	}}
	else = {{
		add = martial
		add = {{ value = prowess divide = 2 }}
		add = number_of_commander_traits
	}}
	add = {{ value = oumma_exam_degree_sought multiply = 2 }}
	round = yes
}}

oumma_exam_score_value = {{
	value = 0
	if = {{
		limit = {{ has_variable = imperial_examination_score }}
		add = var:imperial_examination_score
	}}
	else = {{ add = oumma_exam_aptitude }}
}}

# Domination pour choisir l'examinateur qui signe l'ijâza
oumma_exam_master_order = {{
	value = learning
	if = {{ limit = {{ scope:activity = {{ has_activity_type = activity_oumma_furusiyya }} }} value = martial }}
	if = {{ limit = {{ OR = {{ has_trait = oumma_mujtahid has_trait = oumma_ustadh }} }} add = 20 }}
	else_if = {{ limit = {{ OR = {{ has_trait = oumma_faqih has_trait = oumma_muallim }} }} add = 10 }}
}}

# Points pour la région, lus sur l'hôte
oumma_exam_region_points_value = {{ value = scope:host.var:oumma_exam_region_points }}

# scope = hôte. Sévérité : comme les notes de passation du jeu de base (x0,5 / x1 / x2).
oumma_exam_severity_mult = {{
	value = 1
	if = {{ limit = {{ scope:activity = {{ oumma_exam_is_severe_trigger = yes }} }} value = 2 }}
	else_if = {{ limit = {{ scope:activity = {{ oumma_exam_is_lenient_trigger = yes }} }} value = 0.5 }}
	if = {{ limit = {{ scope:activity = {{ oumma_exam_is_grand_trigger = yes }} }} multiply = 2 }}
}}
oumma_exam_host_prestige = {{
	value = scope:activity.var:oumma_exam_graduates
	multiply = 20
	add = 40
	multiply = oumma_exam_severity_mult
	max = 1000
}}
oumma_exam_host_legitimacy = {{
	value = minor_legitimacy_gain
	multiply = oumma_exam_severity_mult
}}

# scope = candidat. Mérite du service, comme local_examination_merit_base_reward_value.
oumma_exam_merit_reward = {{
	value = var:imperial_examination_score
	multiply = 3
}}

oumma_exam_candidates_missing = {{
	value = 4
	subtract = scope:activity.var:num_initial_entrants
	min = 0
}}
oumma_exam_finalists_max = 5
# Seule la finale donne le troisième degré : à points égaux, qui vise plus haut a passé des épreuves plus dures.
oumma_exam_finalist_order = {{
	value = oumma_exam_score_value
	add = {{ value = oumma_exam_degree_sought subtract = 1 multiply = 15 }}
}}
""")
    L.add("oumma_exam_required_score_label", "Points demandés", "Points Required")


###############################################################################
# Effets
###############################################################################

def promote(track):
    o = []
    steps = LADDER[track]
    trace = ('\t\tif = {\n\t\t\tlimit = { oumma_test_log_on_trigger = yes }\n\t\t\terror_log = '
             '"OUMMA|v=0.11.0|event=exam_third_degree|who=[THIS.Char.GetLogName]"\n\t\t}\n')
    for i, tr in enumerate(steps, 1):
        kw = "if" if i == 1 else "else_if"
        rem = "".join(f"\t\tif = {{ limit = {{ has_trait = {t} }} remove_trait = {t} }}\n" for t in steps[:i - 1])
        o.append(f"\t{kw} = {{\n\t\tlimit = {{ var:oumma_exam_degree = {i} }}\n{rem}\t\tadd_trait = {tr}\n{trace if i == 3 else ''}\t}}\n")
    return "".join(o)


CLEAN = """	remove_variable ?= oumma_exam_degree
	remove_variable ?= oumma_exam_result
	remove_variable ?= oumma_exam_finalist
	remove_variable ?= oumma_exam_recitation_perfect
	remove_variable ?= oumma_exam_best_test
	remove_variable ?= oumma_exam_best_points
	remove_variable ?= oumma_exam_final_done
	remove_character_flag ?= oumma_exam_wager
	remove_character_flag ?= oumma_exam_cheated
	remove_character_flag ?= oumma_exam_met
	remove_character_flag ?= oumma_exam_for_sale
"""


def effects():
    tests_done = "".join(f"\tremove_variable ?= oumma_exam_had_{t}\n" for t in exam_events.TESTS)
    put("common/scripted_effects/oumma_v06_exam_effects.txt", f"""
# Répartition des présents au début de la réunion (scope = hôte), d'après local_examination_phase_assembly.
oumma_exam_gather_effect = {{
	scope:activity = {{
		set_variable = {{ name = num_initial_entrants value = 0 }}
		set_variable = {{ name = num_final_failees value = 0 }}
		set_variable = {{ name = oumma_exam_graduates value = 0 }}
		every_attending_character = {{
			limit = {{
				oumma_exam_can_stand_trigger = yes
				oumma_exam_can_examine_trigger = no
				OR = {{
					has_activity_intent = oumma_exam_candidate_intent
					AND = {{ is_ai = yes is_ruler = no }}
				}}
			}}
			oumma_exam_add_entrant_effect = yes
		}}
		# Trop peu de monde : des élèves pauvres de la ville se présentent.
		while = {{
			count = 4
			limit = {{ oumma_exam_candidates_missing >= 1 }}
			scope:host = {{ oumma_exam_create_entrant_effect = yes }}
		}}
		every_attending_character = {{
			limit = {{
				NOT = {{ is_in_guest_subset = {{ name = entrants }} }}
				oumma_exam_can_examine_trigger = yes
			}}
			oumma_exam_add_examiner_effect = yes
		}}
		while = {{
			count = 3
			limit = {{
				NOT = {{
					any_guest_subset = {{ name = imperial_examiners is_ai = yes count >= 3 }}
				}}
			}}
			scope:host = {{ oumma_exam_create_examiner_effect = yes }}
		}}
		every_attending_character = {{
			limit = {{
				this != scope:host
				NOR = {{
					is_in_guest_subset = {{ name = entrants }}
					is_in_guest_subset = {{ name = imperial_examiners }}
				}}
			}}
			save_temporary_scope_as = temp_character
			scope:activity = {{ add_to_guest_subset = {{ name = guests target = scope:temp_character }} }}
		}}
		# Tableau des scores : le joueur qui concourt y figure toujours, puis les dix plus aptes
		every_guest_subset = {{
			name = entrants
			limit = {{ is_ai = no }}
			save_temporary_scope_as = temp_character
			scope:activity = {{ add_to_guest_subset = {{ name = oumma_scoreboard target = scope:temp_character }} }}
		}}
		ordered_guest_subset = {{
			name = entrants
			limit = {{ is_ai = yes }}
			order_by = oumma_exam_aptitude
			max = 10
			check_range_bounds = no
			save_temporary_scope_as = temp_character
			scope:activity = {{ add_to_guest_subset = {{ name = oumma_scoreboard target = scope:temp_character }} }}
		}}
	}}
}}

# scope = candidat
oumma_exam_add_entrant_effect = {{
	imperial_examination_clean_up_variables_effect = yes
	oumma_exam_clean_character_effect = yes
	save_temporary_scope_as = temp_character
	scope:activity = {{
		add_to_guest_subset = {{ name = entrants target = scope:temp_character }}
		change_variable = {{ name = num_initial_entrants add = 1 }}
	}}
}}

oumma_exam_add_examiner_effect = {{
	save_temporary_scope_as = temp_character
	scope:activity = {{ add_to_guest_subset = {{ name = imperial_examiners target = scope:temp_character }} }}
}}

# L'activité peut être complète : un simple spectateur cède sa place à l'élève ou au maître qui manque.
oumma_exam_free_seat_effect = {{
	scope:activity = {{
		random_attending_character = {{
			limit = {{
				is_ai = yes
				this != scope:host
				NOR = {{
					is_in_guest_subset = {{ name = entrants }}
					is_in_guest_subset = {{ name = imperial_examiners }}
					is_in_guest_subset = {{ name = failees }}
					is_close_family_of = scope:host
				}}
				oumma_exam_can_examine_trigger = no
			}}
			save_scope_as = freed_guest
			remove_from_activity = scope:activity
		}}
	}}
}}

# scope = hôte
oumma_exam_create_entrant_effect = {{
	oumma_exam_free_seat_effect = yes
	scope:activity.activity_location = {{ save_temporary_scope_as = exam_location }}
	if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		create_character = {{
			template = oumma_exam_poor_student_template
			location = scope:exam_location
			save_scope_as = new_entrant
		}}
	}}
	else = {{
		create_character = {{
			template = oumma_exam_young_rider_template
			location = scope:exam_location
			save_scope_as = new_entrant
		}}
	}}
	scope:new_entrant ?= {{
		add_to_activity = scope:activity
		if = {{
			limit = {{ involved_activity ?= scope:activity }}
			oumma_exam_add_entrant_effect = yes
		}}
		else = {{ silent_disappearance_effect = yes }}
	}}
}}

oumma_exam_create_examiner_effect = {{
	clear_saved_scope = freed_guest
	oumma_exam_free_seat_effect = yes
	# Un maître n'arrive que si une place s'est libérée, ou s'il n'y en a aucun.
	if = {{
		limit = {{
			OR = {{
				exists = scope:freed_guest
				scope:activity = {{
					NOT = {{ any_guest_subset = {{ name = imperial_examiners }} }}
				}}
			}}
		}}
		scope:activity.activity_location = {{ save_temporary_scope_as = exam_location }}
		if = {{
			limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
			create_character = {{
				template = oumma_exam_master_of_law_template
				location = scope:exam_location
				save_scope_as = new_examiner
			}}
		}}
		else = {{
			create_character = {{
				template = oumma_exam_master_of_arms_template
				location = scope:exam_location
				save_scope_as = new_examiner
			}}
		}}
		scope:new_examiner ?= {{
			add_to_activity = scope:activity
			if = {{
				limit = {{ involved_activity ?= scope:activity }}
				oumma_exam_add_examiner_effect = yes
			}}
			else = {{ silent_disappearance_effect = yes }}
		}}
	}}
}}

# scope = candidat : exclu, il quitte la liste (comme les failees du jeu de base). Un joueur reste présent.
oumma_exam_expel_effect = {{
	custom_tooltip = oumma_exam_expelled_tt
	hidden_effect = {{
		set_variable = {{ name = oumma_exam_result value = 3 }}
		save_temporary_scope_as = temp_character
		scope:activity = {{
			remove_from_guest_subset = {{ name = entrants target = scope:temp_character }}
			if = {{
				limit = {{ scope:temp_character = {{ is_in_guest_subset = {{ name = oumma_scoreboard }} }} }}
				remove_from_guest_subset = {{ name = oumma_scoreboard target = scope:temp_character }}
			}}
			add_to_guest_subset = {{ name = failees target = scope:temp_character }}
		}}
	}}
}}

# scope = hôte. Trace d'essai : échelle choisie, et droit au grand examen quand l'IA ne l'a pas pris.
# scope = souverain IA qui tient le grand examen, une fois par an (E-137). Le jeu de base pousse de même son
# empereur : ai_attempt_to_host_activity dans yearly_on_actions.txt et tgp_dynastic_cycle.txt.
oumma_exam_ai_host_grand_effect = {{
	if = {{
		limit = {{ oumma_test_log_on_trigger = yes }}
		error_log = "OUMMA|v=0.16.0|event=exam_grand_attempt|host=[THIS.Char.GetLogName]"
	}}
	if = {{
		limit = {{ is_activity_type_on_cooldown = activity_oumma_majlis }}
		ai_attempt_to_host_activity = activity_oumma_furusiyya
	}}
	else_if = {{
		limit = {{ is_activity_type_on_cooldown = activity_oumma_furusiyya }}
		ai_attempt_to_host_activity = activity_oumma_majlis
	}}
	else = {{
		random_list = {{
			50 = {{ ai_attempt_to_host_activity = activity_oumma_majlis }}
			50 = {{ ai_attempt_to_host_activity = activity_oumma_furusiyya }}
		}}
	}}
}}

oumma_exam_log_scale_effect = {{
	if = {{
		limit = {{ oumma_test_log_on_trigger = yes }}
		if = {{
			limit = {{ scope:activity = {{ oumma_exam_is_grand_trigger = yes }} }}
			error_log = "OUMMA|v=0.11.0|event=exam_scale|scale=grand|host=[THIS.Char.GetLogName]"
		}}
		else_if = {{
			limit = {{ oumma_exam_ai_grand_host_trigger = yes }}
			error_log = "OUMMA|v=0.11.0|event=exam_scale|scale=modest_could_grand|host=[THIS.Char.GetLogName]"
		}}
		else = {{ error_log = "OUMMA|v=0.11.0|event=exam_scale|scale=modest_no_right" }}
	}}
}}

# Phase finale (scope = hôte) : les meilleurs seulement, comme palace_examination_scoreboard_setup_effect.
oumma_exam_pick_finalists_effect = {{
	if = {{
		limit = {{ oumma_test_log_on_trigger = yes }}
		error_log = "OUMMA|v=0.11.0|event=exam_grand_final|host=[THIS.Char.GetLogName]"
	}}
	scope:activity = {{
		every_guest_subset = {{
			name = oumma_scoreboard
			save_temporary_scope_as = temp_character
			scope:activity = {{ remove_from_guest_subset = {{ name = oumma_scoreboard target = scope:temp_character }} }}
		}}
		ordered_guest_subset = {{
			name = entrants
			limit = {{
				is_alive = yes
				NOT = {{ has_variable = been_caught_cheating_longterm }}
			}}
			order_by = oumma_exam_finalist_order
			max = oumma_exam_finalists_max
			check_range_bounds = no
			set_variable = oumma_exam_finalist
			save_temporary_scope_as = temp_character
			scope:activity = {{ add_to_guest_subset = {{ name = oumma_scoreboard target = scope:temp_character }} }}
		}}
	}}
}}

# Fin des épreuves, une seule fois (scope = hôte)
oumma_exam_conclude_effect = {{
	# La liste garde encore les invités déjà repartis (note du jeu de base sur on_end) : d'où involved_activity
	# Traces nommées : lues par les résultats et par le tableau
	scope:activity = {{
		every_guest_subset = {{
			name = entrants
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			set_variable = {{ name = oumma_exam_degree value = oumma_exam_degree_sought }}
			if = {{
				limit = {{ oumma_exam_passed_trigger = yes }}
				set_variable = {{ name = oumma_exam_result value = 1 }}
				if = {{
					limit = {{ var:imperial_examination_score >= oumma_exam_distinction_score }}
					set_variable = {{ name = oumma_exam_result value = 2 }}
				}}
				scope:activity = {{ change_variable = {{ name = oumma_exam_graduates add = 1 }} }}
			}}
			else = {{
				set_variable = {{ name = oumma_exam_result value = 0 }}
				scope:activity = {{ change_variable = {{ name = num_final_failees add = 1 }} }}
			}}
		}}
		every_guest_subset = {{
			name = failees
			scope:activity = {{ change_variable = {{ name = num_final_failees add = 1 }} }}
		}}
		ordered_guest_subset = {{
			name = entrants
			limit = {{
				is_alive = yes
				has_variable = oumma_exam_result
				var:oumma_exam_result >= 1
			}}
			order_by = oumma_exam_score_value
			position = 0
			check_range_bounds = no
			save_scope_as = first_place_entrant
		}}
		ordered_guest_subset = {{
			name = imperial_examiners
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			order_by = oumma_exam_master_order
			position = 0
			check_range_bounds = no
			save_scope_as = signing_master
		}}
		if = {{
			limit = {{ exists = scope:first_place_entrant }}
			set_variable = {{ name = first_place_entrant value = scope:first_place_entrant }}
		}}
	}}
	set_variable = {{ name = oumma_exam_region_points value = scope:activity.var:oumma_exam_graduates }}
	if = {{
		limit = {{ var:oumma_exam_region_points > 8 }}
		set_variable = {{ name = oumma_exam_region_points value = 8 }}
	}}
	if = {{
		limit = {{ scope:activity = {{ oumma_exam_is_grand_trigger = yes }} }}
		change_variable = {{ name = oumma_exam_region_points multiply = 2 }}
	}}
	hidden_effect = {{
		if = {{
			limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
			oumma_front_bonus_effect = {{ D = kno VALUE = oumma_exam_region_points_value }}
		}}
		else = {{ oumma_front_bonus_effect = {{ D = mil VALUE = oumma_exam_region_points_value }} }}
	}}
	remove_variable = oumma_exam_region_points
	oumma_exam_host_rewards_effect = yes
	scope:activity = {{
		every_guest_subset = {{
			name = entrants
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			oumma_exam_candidate_rewards_effect = yes
		}}
		every_guest_subset = {{
			name = failees
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			oumma_exam_candidate_rewards_effect = yes
		}}
		every_guest_subset = {{
			name = imperial_examiners
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			oumma_exam_examiner_rewards_effect = yes
		}}
		every_guest_subset = {{
			name = guests
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			oumma_exam_audience_rewards_effect = yes
		}}
		# Les résultats, à l'intérieur de la fenêtre de l'activité
		every_attending_character = {{
			limit = {{
				is_alive = yes
				involved_activity ?= scope:activity
			}}
			trigger_event = oumma_exam.0300
		}}
	}}
}}

oumma_exam_host_rewards_effect = {{
	scope:activity = {{
		add_activity_log_entry = {{
			key = oumma_exam_host_rewards_log
			score = 100
			tags = {{ completed }}
			show_in_conclusion = yes
			character = scope:host
			location = scope:host.location
			scope:host = {{
				add_prestige = oumma_exam_host_prestige
				if = {{
					limit = {{ has_legitimacy = yes }}
					add_legitimacy = oumma_exam_host_legitimacy
				}}
			}}
		}}
	}}
}}

oumma_exam_examiner_rewards_effect = {{
	if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		add_piety = minor_piety_gain
	}}
	else = {{ add_prestige = minor_prestige_gain }}
	add_opinion = {{ modifier = respect_opinion target = scope:host opinion = 10 }}
}}

oumma_exam_audience_rewards_effect = {{
	if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		add_piety = 25
		add_learning_lifestyle_xp = 100
		add_opinion = {{ target = scope:host modifier = oumma_v08_attended_majlis_opinion }}
		oumma_l05_majlis_guest_effect = yes # L05 : auditeur venu d'un autre front
	}}
	else = {{
		add_prestige = 25
		add_martial_lifestyle_xp = 100
		add_opinion = {{ target = scope:host modifier = oumma_v08_attended_furusiyya_opinion }}
	}}
}}

# scope = candidat ou exclu. Un joueur garde la trace dans la conclusion, comme les examens du jeu de base.
oumma_exam_candidate_rewards_effect = {{
	save_scope_as = entrant
	if = {{
		limit = {{ is_ai = no }}
		scope:activity = {{
			add_activity_log_entry = {{
				key = oumma_exam_entrant_rewards_log
				score = 80
				tags = {{ completed }}
				show_in_conclusion = yes
				character = scope:entrant
				location = scope:entrant.location
				scope:entrant = {{ oumma_exam_candidate_result_effect = yes }}
			}}
		}}
	}}
	else = {{ oumma_exam_candidate_result_effect = yes }}
	add_character_flag = {{ flag = oumma_exam_recent years = 3 }}
}}

oumma_exam_candidate_result_effect = {{
	if = {{
		limit = {{ var:oumma_exam_result >= 3 }}
		add_prestige = medium_prestige_loss
		hidden_effect = {{ create_character_memory = {{ type = oumma_exam_failed_memory }} }}
	}}
	else_if = {{
		limit = {{ var:oumma_exam_result >= 1 }}
		if = {{
			limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
			oumma_exam_grant_ilm_effect = yes
		}}
		else = {{ oumma_exam_grant_furu_effect = yes }}
		# La chaîne des maîtres : qui a signé le diplôme
		if = {{
			limit = {{ exists = scope:signing_master }}
			set_variable = {{ name = oumma_exam_master value = scope:signing_master }}
			add_opinion = {{ target = scope:signing_master modifier = grateful_opinion opinion = 25 }}
			reverse_add_opinion = {{ target = scope:signing_master modifier = pleased_opinion opinion = 15 }}
		}}
		if = {{
			limit = {{ has_character_flag = oumma_exam_cheated }}
			oumma_v06_false_ijaza_effect = yes
		}}
		oumma_ijaza_merit_effect = yes
		if = {{
			limit = {{ government_allows = merit }}
			change_merit = oumma_exam_merit_reward
		}}
		if = {{
			limit = {{ has_character_flag = oumma_exam_wager }}
			add_prestige = major_prestige_gain
		}}
		hidden_effect = {{
			create_character_memory = {{ type = oumma_exam_passed_memory }}
			every_close_family_member = {{
				limit = {{ is_ai = no }}
				send_interface_message = {{
					type = event_msg_merit_effect_good
					title = oumma_exam_family_passed_title
					right_icon = scope:entrant
					desc = oumma_exam_family_passed_desc
				}}
			}}
		}}
	}}
	else = {{
		add_stress = minor_stress_gain
		if = {{
			limit = {{ has_character_flag = oumma_exam_wager }}
			add_prestige = major_prestige_loss
		}}
		hidden_effect = {{
			create_character_memory = {{ type = oumma_exam_failed_memory }}
			every_close_family_member = {{
				limit = {{ is_ai = no }}
				send_interface_message = {{
					type = event_msg_merit_effect_bad
					title = oumma_exam_family_failed_title
					right_icon = scope:entrant
					desc = oumma_exam_family_failed_desc
				}}
			}}
		}}
	}}
	if = {{
		limit = {{ scope:activity = {{ has_activity_type = activity_oumma_majlis }} }}
		add_learning_lifestyle_xp = 250
	}}
	else = {{ add_martial_lifestyle_xp = 250 }}
}}

oumma_exam_grant_ilm_effect = {{
{promote("ilm")}	if = {{
		limit = {{
			has_variable = oumma_exam_recitation_perfect
			NOT = {{ has_trait = oumma_hafiz }}
		}}
		add_trait = oumma_hafiz
	}}
	if = {{
		limit = {{ var:oumma_exam_result = 2 }}
		add_piety = medium_piety_gain
	}}
}}

oumma_exam_grant_furu_effect = {{
{promote("furu")}	if = {{
		limit = {{ var:oumma_exam_result = 2 }}
		add_prestige = medium_prestige_gain
		oumma_exam_commander_trait_effect = yes
	}}
}}

# Avec mention, la meilleure épreuve donne son trait de commandant ; s'il l'a déjà, +1 martial
oumma_exam_commander_trait_effect = {{
	if = {{
		limit = {{ var:oumma_exam_best_test ?= flag:archery }}
		oumma_v06_give_commander_effect = {{ TRAIT = aggressive_attacker }}
	}}
	else_if = {{
		limit = {{ var:oumma_exam_best_test ?= flag:command }}
		oumma_v06_give_commander_effect = {{ TRAIT = organizer }}
	}}
	else = {{ oumma_v06_give_commander_effect = {{ TRAIT = open_terrain_expert }} }}
}}

oumma_v06_give_commander_effect = {{
	if = {{
		limit = {{ has_trait = $TRAIT$ }}
		add_martial_skill = 1
	}}
	else = {{ add_trait = $TRAIT$ }}
}}

# Fausse ijâza : un vrai secret du jeu, connu de l'hôte s'il a lui-même couvert la fraude.
oumma_v06_false_ijaza_effect = {{
	add_secret = {{ type = oumma_secret_false_ijaza target = scope:host }}
}}

oumma_exam_clean_character_effect = {{
{CLEAN}{tests_done}}}

# Nettoyage après les résultats : l'évènement 0301 le fait pour chacun, ceci pour une activité annulée (scope = activité)
oumma_exam_clean_activity_effect = {{
	every_attending_character = {{
		limit = {{
			OR = {{
				is_in_guest_subset = {{ name = entrants }}
				is_in_guest_subset = {{ name = failees }}
			}}
		}}
		imperial_examination_clean_up_variables_effect = yes
		oumma_exam_clean_character_effect = yes
	}}
}}
""")
    L.add("oumma_exam_expelled_tt", "Est exclu des épreuves", "Is expelled from the trials")
    L.add("oumma_exam_host_rewards_log_title", "Épreuves organisées", "Trials Held")
    L.add("oumma_exam_host_rewards_log", "Récompenses de l'hôte", "Host Rewards")
    L.add("oumma_exam_entrant_rewards_log_title", "Épreuves passées", "Trials Undertaken")
    L.add("oumma_exam_entrant_rewards_log", "Résultat du candidat", "Candidate's Result")
    L.add("oumma_exam_family_passed_title", "Un proche a réussi ses épreuves", "A Relative Passed the Trials")
    L.add("oumma_exam_family_passed_desc", "[entrant.GetShortUIName|U] a reçu son diplôme des mains des maîtres.",
          "[entrant.GetShortUIName|U] received a diploma from the masters' hands.")
    L.add("oumma_exam_family_failed_title", "Un proche a échoué à ses épreuves", "A Relative Failed the Trials")
    L.add("oumma_exam_family_failed_desc", "[entrant.GetShortUIName|U] rentre sans diplôme.",
          "[entrant.GetShortUIName|U] returns without a diploma.")


def templates():
    def tpl(key, age, edu, skill, lo, extra=""):
        rows = "".join(f"\t\t{e} = {{}}\n" for e in edu)
        return f"""{key} = {{
	age = {{ {age[0]} {age[1]} }}
	dynasty = none
	random_traits_list = {{
		count = 1
{rows}	}}
	{skill} = {{
		min_template_{lo[0]}_skill
		max_template_{lo[1]}_skill
	}}
	random_traits = yes
	faith = scope:host.faith
	rite = scope:host.rite
	culture = scope:host.culture
	gender_female_chance = 0
{extra}}}

"""
    after = "\tafter_creation = {{ add_trait = {0} }}\n"
    put("common/scripted_character_templates/oumma_exam_templates.txt",
        "# D'après tgp_learning_exam_entrant_template et tgp_examiner_learning_template.\n\n"
        + tpl("oumma_exam_poor_student_template", (16, 27), ["education_learning_2", "education_learning_3"], "learning", ("average", "average"))
        + tpl("oumma_exam_young_rider_template", (16, 27), ["education_martial_2", "education_martial_3"], "martial", ("average", "average"), "\tprowess = { 8 14 }\n")
        + tpl("oumma_exam_master_of_law_template", (38, 60), ["education_learning_3", "education_learning_4"], "learning", ("decent", "high"), after.format("oumma_faqih"))
        + tpl("oumma_exam_master_of_arms_template", (35, 55), ["education_martial_3", "education_martial_4"], "martial", ("decent", "high"), after.format("oumma_muallim")))


def memories():
    o = []
    for key, cat, fr, en in (
            ("oumma_exam_passed_memory", "positive", ("Diplôme reçu", "réussi les épreuves devant les maîtres"), ("Diploma Earned", "passed the trials before the masters")),
            ("oumma_exam_failed_memory", "negative", ("Épreuves manquées", "échoué aux épreuves devant les maîtres"), ("Trials Failed", "failed the trials before the masters"))):
        o.append(f"""{key} = {{
	categories = {{ {cat} education }}
	icon = "activity_imperial_examination.dds"

	description = {{
		random_valid = {{ desc = {key}_desc }}
	}}
	second_perspective_description = {{
		random_valid = {{ desc = {key}_desc_second_perspective }}
	}}
	third_perspective_description = {{
		random_valid = {{ desc = {key}_desc_third_perspective }}
	}}
	duration = {{ years = memory_default_duration }}
}}

""")
        L.add(key, fr[0], en[0])
        L.add(key + "_desc", "j'ai " + fr[1], "I " + en[1])
        L.add(key + "_desc_second_perspective", "vous avez " + fr[1], "you " + en[1])
        L.add(key + "_desc_third_perspective", "[owner.GetTitledFirstName] a " + fr[1], "[owner.GetTitledFirstName] " + en[1])
    put("common/character_memory_types/oumma_exam_memories.txt", "".join(o))


###############################################################################
# Activités
###############################################################################

def option(key, body):
    return f"\t\t\t{key} = {{\n{body}\t\t\t}}\n"


# E-137 : gratuit pour l'IA qui tient le grand examen, comme l'examen impérial du jeu de base (is_ai = no, sinon 0).
# Le trésor d'une cour administrative est à part : son hégémon avait trop peu d'or à lui pour payer.
def gold(key, n):
    return (f"\t\t\t\tcost = {{\n\t\t\t\t\tgold = {{\n\t\t\t\t\t\tif = {{\n\t\t\t\t\t\t\tlimit = {{ oumma_exam_ai_grand_host_trigger = no }}\n"
            f"\t\t\t\t\t\t\tadd = {{ value = {n} desc = {key} }}\n\t\t\t\t\t\t}}\n\t\t\t\t\t}}\n\t\t\t\t}}\n")


COST = """	cost = {
		gold = {
			if = {
				limit = { oumma_exam_ai_grand_host_trigger = no }
				add = {
					value = 50
					desc = hunt_base_cost
				}
			}
		}
	}
	ui_predicted_cost = {
		gold = {
			if = {
				limit = { oumma_exam_ai_grand_host_trigger = no }
				add = 50
			}
		}
	}
"""


WINDOW = """	window_characters = {
		player_entrant = {
			camera = camera_event_left
			effect = {
				scope:player ?= {
					if = {
						limit = {
							this != scope:activity.activity_host
							location = scope:activity.activity_location
							is_in_guest_subset = { name = entrants }
						}
						add_to_list = characters
					}
				}
			}
			scripted_animation = { animation = %(player)s }
		}
		host = {
			camera = camera_event_left
			effect = {
				if = {
					limit = { scope:host.location = scope:activity.activity_location }
					scope:host = { add_to_list = characters }
				}
			}
			scripted_animation = { animation = personality_content }
		}
		travel_host = {
			camera = camera_activity_horse
			effect = {
				if = {
					limit = { NOT = { scope:host.location = scope:activity.activity_location } }
					scope:host = { add_to_list = characters }
				}
			}
			scripted_animation = horse_camel_activity_travel_animation
		}
		entrant = {
			camera = camera_event_left_forward
			effect = {
				every_attending_character = {
					limit = {
						is_in_guest_subset = { name = entrants }
						location = scope:activity.activity_location
					}
					add_to_list = characters
				}
			}
			scripted_animation = {
				# Une liste n'est lue que dans triggered_animation (local_examination.txt)
				triggered_animation = {
					trigger = { always = yes }
					animation = { %(entrant)s }
				}
				animation = pondering
			}
		}
		guest = {
			camera = camera_event_left_forward
			effect = {
				every_attending_character = {
					limit = {
						is_in_guest_subset = { name = guests }
						location = scope:activity.activity_location
					}
					add_to_list = characters
				}
			}
			scripted_animation = { animation = pondering }
		}
		examiner = {
			camera = camera_event_very_right_activity
			effect = {
				every_attending_character = {
					limit = {
						is_in_guest_subset = { name = imperial_examiners }
						location = scope:activity.activity_location
					}
					add_to_list = characters
				}
			}
			scripted_animation = { animation = happy_teacher }
		}
	}
"""


def activity(key, track, district, scale, scale_opts, header, bg, pulses, anims, district_desc):
    p = key  # préfixe des phases
    final_opt = f"{key}_grand"
    a = "activity_" + key
    sev = (option("oumma_exam_lenient", """				ai_will_do = {
					value = 60
					if = { limit = { has_trait = lazy } add = 60 }
					if = { limit = { has_trait = compassionate } add = 30 }
				}
""") + option("oumma_exam_usual", "\t\t\t\tdefault = yes\n\t\t\t\tai_will_do = { value = 100 }\n")
           + option("oumma_exam_severe", """				ai_will_do = {
					value = 60
					if = { limit = { has_trait = ambitious } add = 30 }
					if = { limit = { has_trait = diligent } add = 30 }
					if = { limit = { has_legitimacy = yes legitimacy_level < 3 } add = 40 }
				}
"""))
    war = "\t\tai_activity_war_check = yes\n"
    assert war in g8.IS_SHOWN
    shown = g8.IS_SHOWN.replace(war, "\t\ttrigger_if = {\n\t\t\tlimit = { oumma_exam_ai_grand_host_trigger = no }\n\t\t\tai_activity_war_check = yes\n\t\t}\n")
    body = f"""{a} = {{
	notify_player_can_join_activity = yes

	is_shown = {{
{shown}	}}
	can_start_showing_failures_only = {{
		NOT = {{ is_activity_type_on_cooldown = {a} }}
		# D'après activity_imperial_examination : un souverain IA qui tient le grand examen le tient même en guerre.
		trigger_if = {{
			limit = {{ oumma_exam_ai_grand_host_trigger = yes }}
			is_available_quick = {{
				adult = yes
				alive = yes
				travel = no
				imprisoned = no
				incapable = no
			}}
			is_in_activity = no
		}}
		trigger_else = {{ is_available_adult = yes }}
	}}
	is_valid = {{
		scope:host = {{
			is_playable_character = yes
			is_physically_able_adult = yes
		}}
		trigger_if = {{
			limit = {{ is_current_phase_active = yes }}
			has_attending_activity_guests = yes
		}}
	}}
	on_invalidated = {{
		scope:activity = {{ oumma_exam_clean_activity_effect = yes }}
		invalidation_incapable_effect = yes
		invalidation_unlanded_effect = yes
		invalidation_imprisoned_effect = yes
		invalidation_nobody_present_effect = yes
		invalidation_host_isolated_effect = yes
	}}
	on_host_death = {{
		scope:activity = {{ oumma_exam_clean_activity_effect = yes }}
		invalidation_host_death_effect = yes
	}}

	wait_time_before_start = {{ months = 3 }}
	max_guest_arrival_delay_time = {{ months = 1 }}
	is_single_location = yes

	options = {{
		{scale} = {{
{scale_opts}		}}
		oumma_exam_severity = {{
{sev}		}}
	}}

	phases = {{
		# Réunion : maîtres, candidats et familles arrivent et se jaugent
		{p}_phase_assembly = {{
			order = 1
			is_predefined = yes
			on_phase_active = {{
				if = {{
					limit = {{ this = scope:host }}
					oumma_exam_gather_effect = yes
					trigger_event = {{ on_action = oumma_exam_opening }}
					{g8.log(key.replace("oumma_", "") + "_start").replace("v=" + g8.V, "v=0.11.0")}
					oumma_exam_log_scale_effect = yes
					if = {{
						limit = {{ oumma_exam_ai_grand_host_trigger = yes }}
						set_variable = {{ name = oumma_exam_grand_wait value = yes years = 4 }}
					}}
				}}
			}}
			on_phase_active_activity = {{
				progress_activity_phase_after = {{ days = imperial_examination_assembly_days }}
			}}
			on_weekly_pulse = {{
				trigger_event = {{ on_action = oumma_exam_assembly_pulse }}
			}}
		}}

		# Préparation : révisions, intrigues, tentations
		{p}_phase_preparation = {{
			order = 2
			is_predefined = yes
			on_enter_phase = {{
				scope:activity = {{ progress_activity_phase_after = {{ days = 1 }} }}
			}}
			on_phase_active = {{
				scope:activity = {{ progress_activity_phase_after = {{ days = imperial_examination_prep_days }} }}
			}}
			on_weekly_pulse = {{
				trigger_event = {{ on_action = oumma_exam_preparation_pulse }}
			}}
		}}

		# Les trois épreuves
		{p}_phase = {{
			order = 3
			is_predefined = yes
			on_enter_phase = {{
				scope:activity = {{ progress_activity_phase_after = {{ days = 1 }} }}
			}}
			on_phase_active = {{
				scope:activity = {{ progress_activity_phase_after = {{ weeks = 5 }} }}
			}}
			on_weekly_pulse = {{
				if = {{
					limit = {{ is_in_guest_subset = {{ name = entrants }} }}
					trigger_event = {{ on_action = oumma_exam_trial_candidate_pulse }}
				}}
				else = {{ trigger_event = {{ on_action = oumma_exam_trial_other_pulse }} }}
			}}
			on_end = {{
				if = {{
					limit = {{
						this = scope:host
						scope:activity = {{ oumma_exam_is_grand_trigger = no }}
					}}
					oumma_exam_conclude_effect = yes
				}}
			}}
		}}

		# Grand examen seulement : la dispute finale des meilleurs, comme l'examen du palais
		{p}_phase_final = {{
			order = 4
			is_predefined = yes
			on_enter_phase = {{
				scope:activity = {{ progress_activity_phase_after = {{ days = 1 }} }}
				if = {{
					limit = {{ this = scope:host }}
					oumma_exam_pick_finalists_effect = yes
				}}
			}}
			on_phase_active = {{
				scope:activity = {{ progress_activity_phase_after = {{ weeks = 3 }} }}
				if = {{
					limit = {{ this = scope:host }}
					trigger_event = oumma_exam.0200
				}}
				else_if = {{
					limit = {{
						is_in_guest_subset = {{ name = entrants }}
						has_variable = oumma_exam_finalist
					}}
					trigger_event = {{ id = oumma_exam.0201 days = {{ 7 10 }} }}
				}}
				else_if = {{
					limit = {{ is_in_guest_subset = {{ name = entrants }} }}
					trigger_event = oumma_exam.0202
				}}
			}}
			on_end = {{
				if = {{
					limit = {{ this = scope:host }}
					oumma_exam_conclude_effect = yes
				}}
			}}
		}}
	}}

	ai_will_do = {{
		value = 20
		if = {{ limit = {{ any_courtier = {{ oumma_v06_exam_base_candidate_trigger = yes }} }} add = 20 }}
		if = {{ limit = {{ any_vassal = {{ oumma_caliphal_in_service_trigger = yes oumma_v06_exam_base_candidate_trigger = yes }} }} add = 20 }}
		if = {{ limit = {{ has_legitimacy = yes legitimacy_level < 3 }} add = 20 }}
		if = {{ limit = {{ NOT = {{ can_make_expensive_purchase_trigger = {{ PRICE = 50 }} }} }} add = -50 }}
		# E-137 : comme l'empereur du jeu de base, 100 sans les malus généraux (peste, voyages), et un grand
		# examen tous les quatre ans au plus, qu'il soit demandé par oumma_exam_grand_host_yearly ou non.
		if = {{
			limit = {{ oumma_exam_ai_grand_host_trigger = yes }}
			value = 100
			if = {{ limit = {{ has_variable = oumma_exam_grand_wait }} add = -100 }}
		}}
		else = {{ add = activity_general_ai_will_do_value }}
	}}
{g8.AI_TIERS % (120, 96, 72, 60, 60)}
	ai_will_select_province = {{
		value = 10
		if = {{
			limit = {{ province_has_district = {district} }}
			add = {{ value = 40 desc = {a}_province_district_desc }}
		}}
	}}
	is_location_valid = {{
		custom_tooltip = {{
			text = oumma_v08_location_capital_or_district_tt
			OR = {{
				this = scope:host.capital_province
				oumma_v08_host_district_province_trigger = {{ DISTRICT = {district} }}
			}}
		}}
	}}
	province_description = {{
		first_valid = {{
			triggered_desc = {{
				trigger = {{ province_has_district = {district} }}
				desc = {a}_province_district_desc
			}}
			triggered_desc = {{
				trigger = {{ this = scope:host.capital_province }}
				desc = {a}_province_capital_desc
			}}
		}}
	}}
	province_filter = domain
	ai_province_filter = capital
	max_province_icons = 5
{COST}	cooldown = {{ years = 3 }}

	pulse_actions = {{
		entries = {{ {pulses} }}
		chance_of_no_event = 20
	}}

	open_invite = yes
	max_guests = {{
		value = 40
		if = {{
			limit = {{ scope:{scale} ?= flag:{key}_grand }}
			add = 40
		}}
	}}
	guest_invite_rules = {{
		defaults = {{
			1 = activity_invite_rule_oumma_students
			2 = {"activity_invite_rule_oumma_scholars" if track == "ilm" else "activity_invite_rule_knights"}
			3 = activity_invite_rule_oumma_foreign_masters
			4 = activity_invite_rule_close_family
		}}
		rules = {{
			5 = activity_invite_rule_oumma_muslim_vassals
			6 = activity_invite_rule_friends
		}}
	}}
	can_be_activity_guest = {{
		oumma_is_muslim_trigger = yes
		age >= 14
		is_available = yes
		in_diplomatic_range = scope:host
	}}
	guest_subsets = {{
		entrants
		imperial_examiners
		oumma_scoreboard
		failees
		guests
	}}

	host_intents = {{
		intents = {{ oumma_examiner_intent oumma_exam_recruit_intent reduce_stress_intent }}
		default = oumma_examiner_intent
	}}
	guest_intents = {{
		intents = {{ oumma_exam_candidate_intent oumma_exam_support_intent oumma_exam_audience_intent }}
		default = oumma_exam_audience_intent
	}}
	guest_join_chance = {{
		base = 15
		base_activity_modifier = yes
		activity_guest_shared_ai_accept_modifier = yes
		modifier = {{ add = 40 is_courtier_of = scope:host }}
	}}

	conclusion_description = {{
		desc = {a}_conclusion.intro
		desc = oumma_exam_conclusion.numbers
		desc = {{
			first_valid = {{
				triggered_desc = {{
					trigger = {{ scope:activity = {{ exists = var:first_place_entrant }} }}
					desc = oumma_exam_conclusion.first
				}}
				desc = oumma_exam_conclusion.nobody
			}}
		}}
	}}

	on_complete = {{
		if = {{
			limit = {{ this = scope:host }}
			{g8.log(key.replace("oumma_", "") + "_done").replace("v=" + g8.V, "v=0.11.0")}
		}}
	}}

	activity_window_widgets = {{
		oumma_examination_scoreboard_widget = "window_activity_contestants_right_bar_container"
		oumma_examination_progress_widget = "activity_plugin_widgets_summary"
	}}

{g8.MAP_ENTITY}	header_background = "gfx/interface/illustrations/activity_header_backgrounds/{header}.dds"
{bg}{WINDOW % anims}}}

"""
    L.add(a + "_province_district_desc", district_desc[0], district_desc[1])
    L.add(a + "_province_capital_desc", "C'est votre [capital|E]", "This is your [capital|E]")
    return body


# Les examens impériaux du jeu de base n'exigent aucun bâtiment de l'empereur : calife et empereur en sont dispensés.
# E-112 : l'IA qui a le droit et l'or du grand examen le choisit presque toujours, sinon le troisième degré n'existe pas.
AI_GRAND = """				ai_will_do = {
					value = 1000
					if = {
						limit = {
							oumma_exam_ai_grand_host_trigger = no
							NOT = { can_make_expensive_purchase_trigger = { PRICE = 150 } }
						}
						add = -1000
					}
				}
"""
BLOCK_FINAL = "\t\t\t\tblocked_phases = {{ {0}_phase_final }}\n"


def activities():
    majlis_opts = (option("oumma_majlis_modest", "\t\t\t\tdefault = yes\n" + BLOCK_FINAL.format("oumma_majlis") + "\t\t\t\tai_will_do = { value = 50 }\n")
                   + option("oumma_majlis_grand", """				is_shown = {
					OR = {
						oumma_is_caliph_trigger = yes
						highest_held_title_tier >= tier_kingdom
					}
				}
				is_valid = {
					custom_tooltip = {
						text = oumma_majlis_grand_needs_madrasa_tt
						OR = {
							oumma_is_caliph_trigger = yes
							highest_held_title_tier >= tier_empire
							any_directly_owned_province = { has_building_or_higher = pb_oumma_madrasa_03 }
						}
					}
				}
""" + gold("oumma_majlis_grand", 100) + AI_GRAND))
    furu_opts = (option("oumma_furusiyya_modest", "\t\t\t\tdefault = yes\n" + BLOCK_FINAL.format("oumma_furusiyya") + "\t\t\t\tai_will_do = { value = 50 }\n")
                 + option("oumma_furusiyya_grand", """				is_shown = {
					OR = {
						oumma_is_caliph_trigger = yes
						highest_held_title_tier >= tier_kingdom
					}
				}
				is_valid = {
					custom_tooltip = {
						text = oumma_furusiyya_grand_needs_ribat_tt
						OR = {
							oumma_is_caliph_trigger = yes
							highest_held_title_tier >= tier_empire
							any_directly_owned_province = { province_has_district = oumma_ribat_district }
						}
					}
				}
""" + gold("oumma_furusiyya_grand", 100) + AI_GRAND))
    body = activity(
        "oumma_majlis", "ilm", "oumma_madrasa_district", "oumma_majlis_scale", majlis_opts, "activity_adult_education",
        g8.background("bp2_university_mena", "environment_bp2_university_mena", "event:/SFX/Events/Backgrounds/meetingchamber_western"),
        "oumma_apa_recitation oumma_apa_dispute oumma_apa_night_lamp oumma_apa_master_smiles oumma_apa_nerves",
        dict(player="page_flipping", entrant="holding_scrolls reading throne_room_writer"),
        ("Un quartier des madrasas s'élève ici", "A Madrasa Quarter stands here"))
    body += activity(
        "oumma_furusiyya", "furu", "oumma_ribat_district", "oumma_furusiyya_scale", furu_opts, "activity_tournament",
        g8.background("ep2_tournament_mena", "environment_event_bp1_desert", "event:/DLC/EP2/SFX/Events/Backgrounds/evn_background_feast_mena"),
        "oumma_apa_horse_bolts oumma_apa_archery oumma_apa_night_lamp oumma_apa_master_smiles oumma_apa_nerves",
        dict(player="inspect_weapon", entrant="marshal bow_idle inspect_weapon"),
        ("Un ribat s'élève ici", "A Ribat stands here"))
    put("common/activities/activity_types/oumma_exam_activities.txt", body)

    g8.act_loc("oumma_majlis",
               dict(name="Majlis al-'ilm",
                    desc="Les maîtres de la madrasa interrogent les étudiants venus de toute la région : récitation, droit, débat. Les meilleurs reçoivent une ijâza, l'autorisation d'enseigner à leur tour.",
                    dest="Un majlis se tient dans votre [capital|E] ou dans une province de votre domaine qui a un quartier des madrasas.",
                    sel="Ouvrir la madrasa aux candidats\n\nRécompenses attendues :\n$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] pour chaque diplômé\n$BULLET_WITH_TAB$Des savants formés, dont un que vous pouvez prendre à votre service",
                    host="$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] pour chaque diplômé\n$BULLET_WITH_TAB$Vous pouvez prendre le meilleur diplômé à votre service",
                    guest="$BULLET_WITH_TAB$Un candidat peut gagner le degré suivant : Talib, Faqih, puis Mujtahid au grand majlis\n$BULLET_WITH_TAB$Une récitation parfaite fait de lui un Hafiz\n$BULLET_WITH_TAB$Au service du Dar, chaque degré relève la limite de son [merit|E]",
                    cost="Le coût d'un majlis est fixe ; un grand majlis coûte plus cher.",
                    travel="Voyage vers le majlis"),
               dict(name="Majlis al-'Ilm",
                    desc="The masters of the madrasa examine students who come from the whole region: recitation, law, debate. The best receive an ijaza, the license to teach in their turn.",
                    dest="A majlis is held in your [capital|E] or in a province of your domain with a Madrasa Quarter.",
                    sel="Open the madrasa to candidates\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] for each graduate\n$BULLET_WITH_TAB$Trained scholars, one of whom you may take into your service",
                    host="$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] for each graduate\n$BULLET_WITH_TAB$You may take the best graduate into your service",
                    guest="$BULLET_WITH_TAB$A candidate may earn the next degree: Talib, Faqih, then Mujtahid at a grand majlis\n$BULLET_WITH_TAB$A flawless recitation makes them a Hafiz\n$BULLET_WITH_TAB$In the service of the Dar, each degree raises their [merit|E] limit",
                    cost="A majlis has a fixed cost; a grand majlis costs more.",
                    travel="Travel to the Majlis"))
    g8.act_loc("oumma_furusiyya",
               dict(name="Épreuve de furusiyya",
                    desc="Sur le maydân, les cavaliers montrent ce que leurs maîtres leur ont appris : monter, tirer à l'arc, commander. C'est là que se forment les chefs d'armée.",
                    dest="L'épreuve se tient dans votre [capital|E] ou dans une province de votre domaine qui a un ribat.",
                    sel="Ouvrir le maydân aux cavaliers\n\nRécompenses attendues :\n$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] pour chaque diplômé\n$BULLET_WITH_TAB$Des commandants formés, dont un que vous pouvez prendre à votre service",
                    host="$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] pour chaque diplômé\n$BULLET_WITH_TAB$Vous pouvez prendre le meilleur cavalier à votre service",
                    guest="$BULLET_WITH_TAB$Un candidat peut gagner le degré suivant : Faris, Mu'allim, puis Ustadh à la grande épreuve\n$BULLET_WITH_TAB$Une mention donne un trait de commandant\n$BULLET_WITH_TAB$Au service du Dar, chaque degré relève la limite de son [merit|E]",
                    cost="Le coût de l'épreuve est fixe ; une grande épreuve coûte plus cher.",
                    travel="Voyage vers le maydân"),
               dict(name="Furusiyya Trial",
                    desc="On the maydan, horsemen show what their masters taught them: riding, archery, command. This is where army leaders are made.",
                    dest="The trial is held in your [capital|E] or in a province of your domain with a Ribat.",
                    sel="Open the maydan to riders\n\nAnticipated Rewards:\n$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] for each graduate\n$BULLET_WITH_TAB$Trained commanders, one of whom you may take into your service",
                    host="$BULLET_WITH_TAB$[legitimacy_i] [legitimacy|E]\n$BULLET_WITH_TAB$[prestige_i] [prestige|E] for each graduate\n$BULLET_WITH_TAB$You may take the best rider into your service",
                    guest="$BULLET_WITH_TAB$A candidate may earn the next degree: Faris, Mu'allim, then Ustadh at a grand trial\n$BULLET_WITH_TAB$A distinction grants a commander trait\n$BULLET_WITH_TAB$In the service of the Dar, each degree raises their [merit|E] limit",
                    cost="The trial has a fixed cost; a grand trial costs more.",
                    travel="Travel to the Maydan"))
    o = g8.option_loc
    B = "$EFFECT_LIST_BULLET$ "
    o("oumma_majlis_scale", ("Ampleur du majlis",), ("Scale of the Majlis",))
    o("oumma_majlis_modest", ("Majlis ordinaire", B + "Mène aux degrés de Talib et de Faqih"), ("Ordinary Majlis", B + "Leads to the degrees of Talib and Faqih"))
    o("oumma_majlis_grand", ("Grand majlis", B + "Deux fois plus d'invités, et des maîtres venus des royaumes voisins\n" + B + "Une dispute finale entre les cinq meilleurs : elle seule fait un Mujtahid\n" + B + "Récompenses de l'hôte doublées\n\n#weak Les savants de tout le monde musulman se mettent en route.#!"),
      ("Grand Majlis", B + "Twice as many guests, and masters from neighboring realms\n" + B + "A final disputation among the best five: it alone makes a Mujtahid\n" + B + "Host rewards are doubled\n\n#weak The scholars of the whole Muslim world take to the road.#!"))
    L.add("oumma_majlis_grand_needs_madrasa_tt", "Être calife ou empereur, ou avoir une madrasa de niveau III dans son domaine",
          "Be a caliph or an emperor, or have a level III madrasa in your domain")
    o("oumma_furusiyya_scale", ("Ampleur de l'épreuve",), ("Scale of the Trial",))
    o("oumma_furusiyya_modest", ("Épreuve ordinaire", B + "Mène aux degrés de Faris et de Mu'allim"), ("Ordinary Trial", B + "Leads to the degrees of Faris and Mu'allim"))
    o("oumma_furusiyya_grand", ("Grande épreuve", B + "Deux fois plus d'invités, et des maîtres venus des royaumes voisins\n" + B + "Une bataille finale entre les cinq meilleurs : elle seule fait un Ustadh\n" + B + "Récompenses de l'hôte doublées"),
      ("Grand Trial", B + "Twice as many guests, and masters from neighboring realms\n" + B + "A final battle among the best five: it alone makes an Ustadh\n" + B + "Host rewards are doubled"))
    L.add("oumma_furusiyya_grand_needs_ribat_tt", "Être calife ou empereur, ou avoir un ribat dans son domaine", "Be a caliph or an emperor, or have a ribat in your domain")
    o("oumma_exam_severity", ("Sévérité des maîtres",), ("Severity of the Masters",))
    pts = lambda d: " / ".join(str(REQUIRED[i] + d) for i in (1, 2, 3))
    o("oumma_exam_lenient", ("Maîtres indulgents", B + f"Points demandés pour les trois degrés : {pts(-10)}\n" + B + "Récompenses de l'hôte réduites de moitié"),
      ("Lenient Masters", B + f"Points required for the three degrees: {pts(-10)}\n" + B + "Host rewards are halved"))
    o("oumma_exam_usual", ("Maîtres justes", B + f"Points demandés pour les trois degrés : {pts(0)}"),
      ("Fair Masters", B + f"Points required for the three degrees: {pts(0)}"))
    o("oumma_exam_severe", ("Maîtres redoutés", B + f"Points demandés pour les trois degrés : {pts(15)}\n" + B + "La triche est bien plus souvent découverte\n" + B + "Récompenses de l'hôte doublées"),
      ("Dreaded Masters", B + f"Points required for the three degrees: {pts(15)}\n" + B + "Cheating is discovered far more often\n" + B + "Host rewards are doubled"))
    ph = g8.phase_loc
    for k in ("oumma_majlis", "oumma_furusiyya"):
        il = k == "oumma_majlis"
        ph(k + "_phase_assembly", ("Temps des retrouvailles", "Maîtres, candidats et familles arrivent et se jaugent."), ("The Arrival", "Masters, candidates and families arrive and size each other up."))
        ph(k + "_phase_preparation", ("Temps des révisions", "Derniers jours pour réviser, se lier ou tricher.") if il else ("Temps de l'entraînement", "Derniers jours pour s'entraîner, se lier ou tricher."),
           ("The Vigils", "The last days to study, make friends or cheat.") if il else ("The Training", "The last days to train, make friends or cheat."))
        ph(k + "_phase", ("Temps des trois épreuves", "Récitation, droit et débat devant les maîtres.") if il else ("Maydân", "Équitation, tir à l'arc et commandement."),
           ("The Three Trials", "Recitation, law and debate before the masters.") if il else ("The Maydan", "Riding, archery and command."))
        ph(k + "_phase_final", ("Débat final", "Les cinq meilleurs débattent devant l'hôte.") if il else ("Combat final", "Les cinq meilleurs s'affrontent à la tête de deux troupes."),
           ("The Final Disputation", "The best five debate before the host.") if il else ("The Final Battle", "The best five clash at the head of two troops."))
    L.add("activity_oumma_majlis_conclusion.intro", "Les maîtres ferment leurs livres : le majlis est terminé.", "The masters close their books: the majlis is over.")
    L.add("activity_oumma_furusiyya_conclusion.intro", "La poussière retombe sur le maydân : l'épreuve est terminée.", "The dust settles on the maydan: the trial is over.")
    act = "activity.MakeScope.Var"
    L.add("oumma_exam_conclusion.numbers", f"\n\n#BOL [{act}('num_initial_entrants').GetValue|0]#! candidats se sont présentés. #BOL [{act}('oumma_exam_graduates').GetValue|0]#! ont reçu un diplôme.",
          f"\n\n#BOL [{act}('num_initial_entrants').GetValue|0]#! candidates came forward. #BOL [{act}('oumma_exam_graduates').GetValue|0]#! received a diploma.")
    L.add("oumma_exam_conclusion.first", f"\n\nLe premier d'entre eux est [{act}('first_place_entrant').Char.GetShortUIName].", f"\n\nThe first among them is [{act}('first_place_entrant').Char.GetShortUIName].")
    L.add("oumma_exam_conclusion.nobody", "\n\nPersonne n'a convaincu les maîtres cette fois.", "\n\nNobody convinced the masters this time.")


def intents():
    out = []

    def intent(key, icon, body, fr, en):
        out.append(f"{key} = {{\n\ticon = {icon}\n\tauto_complete = yes\n{body}}}\n\n")
        L.add(key, fr[0], en[0])
        L.add(key + "_desc", fr[1], en[1])
    intent("oumma_examiner_intent", "intent_knowledge", """	ai_will_do = { value = 60 }
	scripted_animation = { animation = personality_rational }
""", ("Interroger soi-même", "Pendant les épreuves, vous pouvez poser vos propres questions aux candidats et y gagner du renom."),
           ("Question in Person", "During the trials, you may put your own questions to the candidates and gain renown."))
    intent("oumma_exam_recruit_intent", "recruit_courtiers_intent", """	ai_will_do = {
		value = 40
		if = { limit = { is_landed = yes } add = 20 }
	}
	scripted_animation = { animation = scheme }
""", ("Chercher des talents", "Vous prenez plus facilement les meilleurs diplômés à votre service, et vous remarquez les élèves pauvres."),
           ("Look for Talent", "You take the best graduates into your service more easily, and you notice poor students."))
    intent("oumma_exam_candidate_intent", "intent_study_hard", """	on_invalidated = { trigger_event = activity_system.0090 }
	# Le résultat rend le candidat inéligible pour trois ans : l'intention reste valable jusqu'au départ.
	is_valid = {
		OR = {
			has_variable = oumma_exam_result
			oumma_v06_exam_base_candidate_trigger = yes
		}
	}
	ai_will_do = { value = 1000 }
	scripted_animation = { animation = thinking }
""", ("Passer les épreuves", "Se présenter devant les maîtres et tenter d'obtenir le degré suivant. Il faut attendre trois ans avant de se représenter."),
           ("Sit the Trials", "Stand before the masters and try for the next degree. One must wait three years before trying again."))
    intent("oumma_exam_support_intent", "intent_support_family", """	is_shown = { is_ruler = yes }
	ai_will_do = {
		value = 20
		if = { limit = { any_courtier = { oumma_v06_exam_base_candidate_trigger = yes } } add = 40 }
	}
	scripted_animation = { animation = admiration }
""", ("Soutenir un proche", "Encourager un parent ou un courtisan qui se présente, ou l'aider moins honnêtement."),
           ("Support a Relative", "Encourage a relative or courtier who is a candidate, or help them less honestly."))
    intent("oumma_exam_audience_intent", "intent_curiosity", """	ai_will_do = { value = 30 }
	scripted_animation = { animation = admiration }
""", ("Écouter les maîtres", "Assister aux épreuves : expérience, piété ou prestige, et l'estime de l'hôte."),
           ("Listen to the Masters", "Watch the trials: experience, piety or prestige, and the host's esteem."))
    text = "".join(out)
    icons = {"recruit_courtiers_intent": "exam_recruit_courtiers_intent", "intent_support_family": "local_exam_support_entrants_intent"}
    src = (BASE / "common/activities/intents/imperial_examination_intents.txt").read_text(encoding="utf-8-sig")
    for ph, vanilla in icons.items():  # icônes des intentions vanilla correspondantes
        block = src.split(vanilla + " = {", 1)[1]
        text = text.replace(ph, re.search(r"icon = (\S+)", block).group(1))
    put("common/activities/intents/oumma_exam_intents.txt", text)


def rules():
    put("common/activities/guest_invite_rules/oumma_exam_invite_rules.txt", """activity_invite_rule_oumma_students = {
	effect = {
		every_courtier = {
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
				OR = {
					oumma_caliphal_in_service_trigger = yes
					AND = {
						OR = { has_trait = oumma_faqih has_trait = oumma_muallim }
						OR = {
							scope:oumma_majlis_scale ?= flag:oumma_majlis_grand
							scope:oumma_furusiyya_scale ?= flag:oumma_furusiyya_grand
						}
					}
				}
				oumma_v06_exam_base_candidate_trigger = yes
			}
			add_to_list = characters
		}
	}
}

# Grand examen : les diplômés des royaumes musulmans voisins viennent juger ou se présenter
activity_invite_rule_oumma_foreign_masters = {
	effect = {
		if = {
			limit = {
				OR = {
					scope:oumma_majlis_scale ?= flag:oumma_majlis_grand
					scope:oumma_furusiyya_scale ?= flag:oumma_furusiyya_grand
				}
			}
			every_neighboring_top_liege_realm_owner = {
				limit = { oumma_is_muslim_trigger = yes }
				every_courtier = {
					limit = {
						is_adult = yes
						OR = {
							has_trait = oumma_faqih
							has_trait = oumma_mujtahid
							has_trait = oumma_muallim
							has_trait = oumma_ustadh
						}
					}
					add_to_list = characters
				}
			}
		}
	}
}
""")
    L.add("activity_invite_rule_oumma_students", "Étudiants et jeunes cavaliers", "Students and Young Riders")
    L.add("activity_invite_rule_oumma_foreign_masters", "Maîtres des royaumes voisins", "Masters from Neighboring Realms")


def pulse_actions():
    out = []

    def pulse(key, icon, who, extra, effect, fr, en, second=False):
        lim = f"is_in_guest_subset = {{ name = {who} }} is_ai = yes{extra}"
        cnt = " count >= 2" if second else ""
        sec = f"""		random_attending_character = {{
			limit = {{ {lim} this != scope:first }}
			save_scope_as = second
		}}
""" if second else ""
        tgt = "\t\t\ttarget = scope:second\n" if second else ""
        out.append(f"""{key} = {{
	icon = {icon}
	is_valid = {{
		is_current_phase_active = yes
		any_attending_character = {{ {lim}{cnt} }}
	}}
	weight = {{ value = 1 }}
	effect = {{
		random_attending_character = {{
			limit = {{ {lim} }}
			save_scope_as = first
		}}
{sec}		add_activity_log_entry = {{
			key = {key}
			tags = {{ pulse_action }}
			character = scope:first
{tgt}{effect}		}}
	}}
}}

""")
        L.add(key + "_title", fr, en)
    F, S = "[first.GetShortUIName|U]", "[second.GetShortUIName]"
    adv = "\t\t\tscope:first = { imperial_examination_adjust_advantage_variable_effect = yes }\n"
    pulse("oumma_apa_recitation", "learning", "entrants", "", "\t\t\tscope:first = { add_piety = 10 }\n",
          f"{F} récite une sourate sans faute", f"{F} recites a surah flawlessly")
    pulse("oumma_apa_dispute", "learning", "entrants", "", "\t\t\tscope:first = { add_learning_lifestyle_xp = 50 }\n\t\t\tscope:second = { add_learning_lifestyle_xp = 50 }\n",
          f"{F} et {S} débattent d'un point de droit", f"{F} and {S} debate a point of law", second=True)
    pulse("oumma_apa_night_lamp", "learning", "entrants", " has_trait = diligent", "\t\t\tscope:first = {\n\t\t\t\tadd_stress = minor_stress_gain\n\t\t\t\timperial_examination_adjust_advantage_variable_effect = yes\n\t\t\t}\n",
          f"{F} travaille encore quand tous dorment", f"{F} is still at work when everyone sleeps")
    pulse("oumma_apa_master_smiles", "positive", "entrants", " is_in_guest_subset = { name = oumma_scoreboard }", adv,
          f"Un maître hoche la tête en écoutant [first.GetShortUIName]", f"A master nods while listening to [first.GetShortUIName]")
    pulse("oumma_apa_nerves", "stress_gain", "entrants", " stress_level >= 1", "\t\t\tscope:first = { add_stress = minor_stress_gain }\n",
          f"{F} ne mange plus depuis deux jours", f"{F} has not eaten for two days")
    pulse("oumma_apa_horse_bolts", "martial", "entrants", "", "\t\t\tscope:first = { add_prestige = -10 add_martial_lifestyle_xp = 50 }\n",
          "Le cheval de [first.GetShortUIName] s'emballe devant la foule", f"{F}'s horse bolts in front of the crowd")
    pulse("oumma_apa_archery", "martial", "entrants", "", "\t\t\tscope:first = { add_prestige = 15 }\n",
          f"{F} fend une flèche au galop", f"{F} splits an arrow at full gallop")
    put("common/activities/pulse_actions/oumma_exam_pulse_actions.txt", "".join(out))


def secrets():
    ors = "".join(f"\t\t\t\thas_trait = {t}\n" for t in ALL_DEGREES)
    put("common/secret_types/oumma_v06_secret_types.txt", f"""
# Diplôme obtenu par fraude.
oumma_secret_false_ijaza = {{
	category = civil
	is_valid = {{
		scope:secret_owner = {{
			OR = {{
{ors}			}}
		}}
	}}
	is_shunned = {{ always = yes }}
	is_criminal = {{ always = no }}
	on_expose = {{
		save_scope_as = secret
		scope:secret_owner = {{ trigger_event = oumma_exam.0900 }}
	}}
}}
""")
    L.add("oumma_secret_false_ijaza", "Diplôme volé", "Stolen Diploma")
    L.add("oumma_secret_false_ijaza_desc", "A triché aux épreuves tenues par [TARGET_CHARACTER.GetShortUIName]",
          "Cheated in the trials held by [TARGET_CHARACTER.GetShortUIName]")
    L.add("oumma_secret_false_ijaza_tooltip_desc", "Ce personnage doit son diplôme à une fraude commise pendant les épreuves tenues par [TARGET_CHARACTER.GetShortUIName].",
          "This character owes their diploma to a fraud committed during the trials held by [TARGET_CHARACTER.GetShortUIName].")
    L.add("oumma_secret_false_ijaza_type_desc", "Ce personnage a obtenu son diplôme en trichant.", "This character earned their diploma by cheating.")


###############################################################################
# Interface : copies des greffons vanilla, avec nos clés
###############################################################################

def widgets():
    src = BASE / "gui" / "activity_window_widgets"
    read = lambda n: (src / n).read_text(encoding="utf-8-sig")
    out = MOD / "gui" / "activity_window_widgets"
    out.mkdir(parents=True, exist_ok=True)
    head = "# FICHIER GÉNÉRÉ par tools/gen/v11/gen_exams.py d'après %s (jeu de base).\n"

    def phase_or(suffix):
        eq = "EqualTo_string( ActivityPhase.GetKey, '%s' )"
        return "Or( %s, %s )" % (eq % ("oumma_majlis_phase_" + suffix), eq % ("oumma_furusiyya_phase_" + suffix))

    def write(name, text):
        (out / name).write_text("\ufeff" + text, encoding="utf-8")

    def swap(t, a, b):
        assert a in t, a
        return t.replace(a, b)

    # Tableau des scores
    t = read("imperial_examination_scoreboard_widget.gui")
    t = swap(t, "EqualTo_string( ActivityPhase.GetKey, 'imperial_examination_phase_assembly' )", phase_or("assembly"))
    t = swap(t, "EqualTo_string( ActivityPhase.GetKey, 'imperial_examination_phase_palace_examination' )", phase_or("final"))
    t = swap(t, "'imperial_examination_score_value'", "'oumma_exam_score_value'")
    # Notre propre liste : le widget du jeu de base s'affiche dans toute activité qui a une liste « scoreboard ».
    t = swap(t, "'scoreboard'", "'oumma_scoreboard'")
    t = swap(t, "vbox_examination_scoreboard", "vbox_oumma_examination_scoreboard")
    t = swap(t, '"imperial_examination_scoreboard_widget"', '"oumma_examination_scoreboard_widget"')
    write("oumma_examination_scoreboard_widget.gui", head % "imperial_examination_scoreboard_widget.gui" + t)

    # Types : les diplômes à la place de l'éducation confucéenne
    t = read("imperial_examination_widget_types.gui")
    t = swap(t, "types ImperialExaminationWidgetTypes", "types OummaExaminationWidgetTypes")
    t = swap(t, "type vbox_examination_scoreboard", "type vbox_oumma_examination_scoreboard")
    t = swap(t, "widget_scoreboard_item", "widget_oumma_scoreboard_item")
    t = swap(t, "EqualTo_string( ActivityPhase.GetKey, 'imperial_examination_phase_assembly' )", phase_or("assembly"))
    # Le jeu de base masque les points à partir de la quatrième place une fois l'activité terminée : on les garde.
    t, n = re.subn(r"\t+visible = [^\n]*Not\( Activity\.IsComplete \) \)\]\"\n(?=\t+raw_text = )", "", t)
    assert n == 1, n
    icon = re.search(r"\t+icon_trait = \{.*?\n\t\t\t\t\t\}\n", t, re.S).group(0)
    t = t.replace(icon, "\n".join(icon.replace("confucian_education", tr) for tr in ["oumma_hafiz"] + ALL_DEGREES))
    any_degree = "Character.HasTrait( GetTrait( '%s' ) )" % ALL_DEGREES[0]
    for tr in ALL_DEGREES[1:]:
        any_degree = "Or( %s, Character.HasTrait( GetTrait( '%s' ) ) )" % (any_degree, tr)
    t = swap(t, "Character.HasTrait( GetTrait( 'confucian_education' ) )", any_degree)
    write("oumma_examination_widget_types.gui", head % "imperial_examination_widget_types.gui" + t)

    # Progression : avantages, tricheries, et les points demandés
    t = read("imperial_examination_progress_widget.gui")
    vis = re.search(r'\tvisible = "\[And\(Or\(.*?\n', t).group(0)
    need = "NotZero_CFixedPoint( Character.MakeScope().ScriptValue( 'oumma_exam_required_score_shown' ) )"
    t = t.replace(vis, '\tvisible = "[%s]"\n' % need)
    t = swap(t, '"imperial_examination_progress_widget"', '"oumma_examination_progress_widget"')
    line = """\t\tvbox = {

			text_single = {
				text = "oumma_exam_required_score_text"
				align = nobaseline
				min_width = 200
			}
"""
    t = swap(t, "\t\tvbox = {\n", line)
    write("oumma_examination_progress_widget.gui", head % "imperial_examination_progress_widget.gui" + t)
    v = "[Character.MakeScope().ScriptValue( 'oumma_exam_required_score_shown' )|0]"
    s = "[Character.MakeScope().Var('imperial_examination_score').GetValue|0]"
    L.add("oumma_exam_required_score_text", f"Points : {s} sur {v}", f"Points: {s} of {v}")


def main():
    traits()
    triggers()
    values()
    effects()
    templates()
    memories()
    activities()
    intents()
    rules()
    pulse_actions()
    secrets()
    widgets()
    ev, oa, fx = exam_events.build(L)
    put("events/oumma_v06_exam_events.txt", "namespace = oumma_exam\n\n" + ev, head=True)
    put("common/on_action/oumma_exam_on_actions.txt", oa)
    put("common/scripted_effects/oumma_exam_trials_effects.txt", fx)
    put("common/scripted_triggers/oumma_exam_trials_triggers.txt", exam_events.TRIGGERS)
    write_loc(L, "oumma_exams")
    print("examens écrits :", len(TRAITS), "traits,", ev.count("\ttype = activity_event"), "évènements d'activité,", len(L.rows), "textes")


if __name__ == "__main__":
    main()
