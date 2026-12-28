"""0.8.4 : décision de test « Test : lancer toutes les vérifications ».

Malek (2026-12-18) : piloter le jeu à la souris est trop lent ; une décision lance chaque mécanique
par `execute_decision` (effet moteur, scope personnage), vérifie le résultat et écrit dans logs/debug.log :

    OUMMA_TEST|<id>|OK|<texte>   ou   OUMMA_TEST|<id>|KO|<texte>   ou   OUMMA_TEST|<id>|INFO|<texte>   ou   OUMMA_TEST|<id>|SKIP|<texte>

Lecture : grep OUMMA_TEST debug.log. Les essais en plusieurs temps passent par des événements cachés
(namespace oumma_selftest) espacés d'un jour.

    python3 tools/gen/v08/gen_selftest.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v06"))
from loc import Loc, write_loc  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v08/gen_selftest.py : ne pas modifier à la main.\n"
L = Loc()


def log(tid, status, text):
    return 'debug_log = "OUMMA_TEST|%s|%s|%s"' % (tid, status, text)


def check(tid, cond, text):
    """Écrit OK si cond est vraie, sinon KO."""
    return "if = { limit = { %s } %s } else = { %s }" % (cond, log(tid, "OK", text), log(tid, "KO", text))


def run(tid, decision, text):
    """Note si la décision est valide (INFO), puis l'exécute quand même pour tester ses effets."""
    return ("if = { limit = { can_execute_decision = %s } %s } else = { %s }\n\t\texecute_decision = %s"
            % (decision, log(tid, "INFO", "valid " + text), log(tid, "INFO", "NOT valid (forced) " + text), decision))


STEP1 = "\n\t\t".join([
    log("start", "INFO", "selftest 0.8.4 begins"),
    # Préparation
    "add_gold = 5000 add_piety = 3000 add_prestige = 3000",
    # A5.4 / waqf : trois fondations -> compteur, modificateur, trait
    "set_variable = { name = oumma_waqf_count value = 2 }",  # deux fondations personnelles antérieures
    "save_scope_value_as = { name = oumma_waqfs_before value = oumma_active_waqfs }",
    "save_scope_value_as = { name = oumma_waqfs_after_found value = { value = oumma_active_waqfs add = 1 } }",
    run("A5.4a", "oumma_found_waqf_decision", "found waqf 3"),
    # La décision a 5 ans d'attente : un seul waqf par essai.
    check("A5.4", "has_variable = oumma_waqf_count var:oumma_waqf_count >= 3", "waqf count >= 3"),
    check("A5.4t", "has_trait = oumma_waqf_patron", "trait Waqf Patron at the 3rd waqf"),
    check("A5.4m", "oumma_active_waqfs = scope:oumma_waqfs_after_found", "one active county waqf added"),
    # A6.3 confiscation
    run("A6.3", "oumma_v07_confiscate_waqf_decision", "confiscate waqf"),
    check("A6.3", "has_character_modifier = oumma_v07_waqf_confiscated_modifier", "confiscation modifier"),
    check("A6.3c", "oumma_active_waqfs = scope:oumma_waqfs_before", "active waqfs back to baseline"),
    check("A6.3p", "var:oumma_waqf_count = 3", "confiscation does not undo the founder's credit"),
    # A6.4 école juridique
    check("A6.4", "can_execute_decision = oumma_choose_madhhab_decision", "school of law decision valid"),
    # A7.1 marché et achat dans un royaume qui autorise la garde.
    "if = { limit = { NOT = { oumma_mamluk_guard_authorized_trigger = yes } } add_realm_law_skip_effects = oumma_mamluk_guard_household }",
    "if = { limit = { can_execute_decision = oumma_establish_house_mamluk_guard_decision } "
    "execute_decision = oumma_establish_house_mamluk_guard_decision "
    + check("A7.0", "house ?= { has_variable = oumma_house_mamluk_guard }", "house guard charter stored on house")
    + " } else = { " + log("A7.0", "SKIP", "house guard charter unavailable for this ruler") + " }",
    run("A7.1", "oumma_v07_buy_mamluk_boys_decision", "buy young mamluks"),
    check("A7.1", "variable_list_size = { name = oumma_v07_mamluk_trainees value >= 3 }", "3 trainees in list"),
    # Un adulte vérifie la sortie de formation ; un autre a déjà le trait,
    # pour isoler le point d'entraînement des bonus de la remise du titre.
    "create_character = { employer = root age = 20 gender_female_chance = 0 faith = root.faith culture = root.culture dynasty = none martial = 10 prowess = 10 save_scope_as = oumma_st_trainee }",
    "create_character = { employer = root age = 20 gender_female_chance = 0 faith = root.faith culture = root.culture dynasty = none martial = 10 prowess = 10 trait = oumma_mamluk_origin save_scope_as = oumma_st_training_point }",
    "add_to_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_st_trainee }",
    "add_to_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_st_training_point }",
    "scope:oumma_st_training_point = { save_scope_value_as = { name = oumma_st_skill_expected value = { value = martial add = prowess add = 1 if = { limit = { root = { oumma_mamluk_guard_instructor_trigger = yes } } add = 1 } } } }",
    "oumma_v07_mamluk_training_effect = yes",
    check("A7.2e", "scope:oumma_st_trainee ?= { employer ?= root }", "trainee employed by me"),
    check("A7.2l", "exists = scope:oumma_st_trainee NOT = { is_target_in_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_st_trainee } }", "graduated trainee removed from list"),
    check("A7.2t", "scope:oumma_st_trainee ?= { has_trait = oumma_mamluk_origin }", "trainee graduates with Mamluk Born"),
    # A7.3 affranchir
    "set_variable = { name = oumma_st_mam value = 0 } every_courtier = { limit = { has_trait = oumma_mamluk_origin } root = { change_variable = { name = oumma_st_mam add = 1 } } }",
    run("A7.3", "oumma_v06_free_mamluk_decision", "free a mamluk"),
    "set_variable = { name = oumma_st_mam2 value = 0 } every_courtier = { limit = { has_trait = oumma_mamluk_origin } root = { change_variable = { name = oumma_st_mam2 add = 1 } } }",
    check("A7.3", "var:oumma_st_mam2 > var:oumma_st_mam", "new courtier with Mamluk Born"),
    # A3.1 emplacement de quartier
    "if = { limit = { can_execute_decision = oumma_v07_islamic_quarter_slot_decision } "
    "execute_decision = oumma_v07_islamic_quarter_slot_decision "
    + log("A3.1", "INFO", "Islamic quarter decision executed")
    + " } else = { " + log("A3.1", "SKIP", "Islamic quarter decision unavailable") + " }",
    "trigger_event = { id = oumma_selftest.0002 days = 1 }",
])

STEP2 = "\n\t\t".join([
    # Le moteur met à jour les compétences et termine l'initialisation du monde entre les deux événements.
    "scope:oumma_st_training_point ?= { save_scope_value_as = { name = oumma_st_skill_actual value = { value = martial add = prowess } } }",
    "if = { limit = { exists = scope:oumma_st_training_point } %s }" % check(
        "A7.2s", "scope:oumma_st_skill_actual = scope:oumma_st_skill_expected", "training adds exactly the expected skill points")
    + " else = { " + log("A7.2s", "KO", "training test character missing") + " }",
    # A8 communautés protégées
    check("A8.0", "any_county = { has_variable = oumma_dhimmi_share }", "counties have a dhimmi share"),
    check("A8.1", "title:k_egypt = { any_de_jure_county = { faith.religion = religion:islam_religion var:oumma_dhimmi_faith ?= flag:copt } }",
          "a Muslim county in Egypt has a Coptic community"),
    check("A8.2", "any_county = { has_variable = oumma_dhimmi_share var:oumma_dhimmi_share >= 20 }", "a large community exists (>= 20%)"),
    "if = { limit = { oumma_community_laws_ruler_trigger = yes } "
    "add_realm_law_skip_effects = oumma_dhimma_strict "
    + check("A8.3", "has_realm_law = oumma_dhimma_strict", "strict dhimma realm law")
    + " } else = { " + log("A8.3", "SKIP", "strict dhimma policy unavailable for this ruler") + " }",
    # Garder le titulaire et le siège de la foi du candidat, même si le calife principal est ailleurs.
    "if = { limit = { faith.religious_head ?= { oumma_l01_caliph_trigger = yes is_landed = yes } "
    "can_execute_decision = oumma_v07_proclaim_anticaliph_decision } "
    "faith.religious_head = { save_scope_as = oumma_st_war_opponent } "
    "faith.religious_head_title = { save_scope_as = oumma_st_war_seat } "
    "primary_title = { save_scope_as = oumma_st_rival_crown } "
    "execute_decision = oumma_v07_proclaim_anticaliph_decision "
    + check("B5", "oumma_l01_rival_caliph_trigger = yes", "rival caliph office")
    + " " + check("B5t", "primary_title = scope:oumma_st_rival_crown", "rival keeps the original primary title")
    + " } else = { " + log("B5", "SKIP", "ruler cannot challenge a landed head of their faith") + " }",
    "if = { limit = { oumma_l01_rival_caliph_trigger = yes exists = scope:oumma_st_war_opponent "
    "NOT = { is_at_war_with = scope:oumma_st_war_opponent } "
    "can_declare_war = { defender = scope:oumma_st_war_opponent casus_belli = oumma_v07_legitimacy_war } } "
    "start_war = { casus_belli = oumma_v07_legitimacy_war target = scope:oumma_st_war_opponent } "
    "random_character_war = { limit = { using_cb = oumma_v07_legitimacy_war primary_attacker = root primary_defender = scope:oumma_st_war_opponent } save_scope_as = oumma_st_test_war } "
    + check("B6a", "exists = scope:oumma_st_test_war", "legitimacy war started")
    + " } else = { " + log("B6a", "SKIP", "no eligible rival and opponent for the war") + " }",
    "trigger_event = { id = oumma_selftest.0003 days = 1 }",
])

STEP3 = "\n\t\t".join([
    "if = { limit = { exists = scope:oumma_st_war_seat exists = scope:oumma_st_test_war } "
    "scope:oumma_st_test_war = { end_war = attacker } "
    + check("B6", "scope:oumma_st_war_seat ?= { holder = root } oumma_l01_rival_caliph_trigger = no", "winner holds the faith seat and no longer holds a rival office")
    + " } else = { " + log("B6", "SKIP", "no test war reached resolution") + " }",
    # A6.1-A6.2 oulémas
    "set_variable = { name = oumma_ulema_approval value = 5 } remove_character_flag = oumma_v07_hostile_fatwa_cd oumma_v07_ulema_tier_effect = yes",
    check("A6.0", "has_character_modifier = oumma_v07_ulema_contested_modifier", "ulema contested modifier under 30"),
    "set_variable = { name = oumma_ulema_approval value = 50 } oumma_v07_ulema_tier_effect = yes",
    # Fin
    "remove_variable = oumma_st_mam remove_variable = oumma_st_mam2",
    log("end", "INFO", "selftest 0.8.4 finished"),
    "trigger_event = oumma_selftest.0004",
])

EVENTS = """namespace = oumma_selftest

oumma_selftest.0001 = {
	hidden = yes
	immediate = {
		%s
	}
}

oumma_selftest.0002 = {
	hidden = yes
	immediate = {
		%s
	}
}

oumma_selftest.0003 = {
	hidden = yes
	immediate = {
		%s
	}
}

oumma_selftest.0004 = {
	type = character_event
	title = oumma_selftest.0004.t
	desc = oumma_selftest.0004.desc
	theme = learning
	left_portrait = { character = root animation = personality_rational }
	option = { name = oumma_selftest.0004.a }
}
""" % (STEP1, STEP2, STEP3)

DECISION = """oumma_v08_debug_run_checks_decision = {
	picture = { reference = "gfx/interface/illustrations/decisions/decision_misc.dds" }
	decision_group_type = oumma_debug
	sort_order = 81
	ai_check_interval = 0
	is_shown = {
		debug_only = yes
		is_ai = no
	}
	is_valid = { always = yes }
	effect = {
		custom_tooltip = oumma_v08_debug_run_checks_decision_tooltip
		hidden_effect = { trigger_event = oumma_selftest.0001 }
	}
	ai_will_do = { base = 0 }
}
"""

L.add("oumma_v08_debug_run_checks_decision", "Test : lancer toutes les vérifications", "Test: run all checks")
L.add("oumma_v08_debug_run_checks_decision_desc",
      "Vérifie les waqfs, les mamelouks, les communautés, le calife rival, la guerre de légitimité et les oulémas. Renvoie OK, KO ou SKIP dans logs/debug.log. Utiliser un souverain musulman qui peut contester le calife de sa foi pour couvrir la guerre. À lancer dans une partie de test.",
      "Checks waqfs, mamluks, communities, the rival caliph, the war of legitimacy and the ulema. Reports OK, KO or SKIP in logs/debug.log. Use a Muslim ruler who can challenge their head of faith to cover the war. Run this in a test game.")
L.add("oumma_v08_debug_run_checks_decision_tooltip",
      "Les résultats arrivent en 2 jours ; un message annonce la fin.",
      "Results come within 2 days; a message announces the end.")
L.add("oumma_v08_debug_run_checks_decision_confirm", "Lancer", "Run")
L.add("oumma_selftest.0004.t", "Vérifications terminées", "Checks Finished")
L.add("oumma_selftest.0004.desc",
      "La série de vérifications est terminée. Les résultats sont dans logs/debug.log (lignes OUMMA_TEST).",
      "The checks have finished. Results are in logs/debug.log (OUMMA_TEST lines).")
L.add("oumma_selftest.0004.a", "Bien.", "Good.")

for rel, body in [("common/decisions/oumma_v08_selftest_decisions.txt", DECISION),
                  ("events/oumma_v08_selftest_events.txt", EVENTS)]:
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\ufeff" + HEAD + body, encoding="utf-8")
    print("écrit", rel)
write_loc(L, "oumma_v08_selftest")
