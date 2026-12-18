"""0.8.4 : décision de test « Test : lancer toutes les vérifications ».

Malek (2026-12-18) : piloter le jeu à la souris est trop lent ; une décision lance chaque mécanique
par `execute_decision` (effet moteur, scope personnage), vérifie le résultat et écrit dans logs/debug.log :

    OUMMA_TEST|<id>|OK|<texte>   ou   OUMMA_TEST|<id>|KO|<texte>   ou   OUMMA_TEST|<id>|INFO|<texte>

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
    "set_variable = { name = oumma_waqf_count value = 2 }",  # comme si 2 waqfs existaient déjà
    run("A5.4a", "oumma_found_waqf_decision", "found waqf 3"),
    # La décision a 5 ans d'attente : un seul waqf par essai.
    check("A5.4", "has_variable = oumma_waqf_count var:oumma_waqf_count >= 3", "waqf count >= 3"),
    check("A5.4t", "has_trait = oumma_waqf_patron", "trait Waqf Patron at the 3rd waqf"),
    check("A5.4m", "any_held_title = { tier = tier_county has_county_modifier = oumma_waqf_modifier }", "a county has the waqf modifier"),
    # A6.3 confiscation
    run("A6.3", "oumma_v07_confiscate_waqf_decision", "confiscate waqf"),
    check("A6.3", "has_character_modifier = oumma_v07_waqf_confiscated_modifier", "confiscation modifier"),
    check("A6.3c", "var:oumma_waqf_count = 2", "waqf count back to 2"),
    # A6.4 école juridique
    check("A6.4", "can_execute_decision = oumma_choose_madhhab_decision", "school of law decision valid"),
    # A7.1 marché et achat
    "if = { limit = { NOT = { has_variable = oumma_mamluk_market } } %s }" % run("A7.0", "oumma_open_mamluk_market_decision", "open mamluk market"),
    check("A7.0", "has_variable = oumma_mamluk_market", "mamluk market open"),
    run("A7.1", "oumma_v07_buy_mamluk_boys_decision", "buy young mamluks"),
    check("A7.1", "variable_list_size = { name = oumma_v07_mamluk_trainees value >= 3 }", "3 trainees in list"),
    # A7.2 formation : on mémorise martial + prouesse d'un élève puis on lance le bilan annuel
    "create_character = { employer = root age = 20 gender_female_chance = 0 faith = root.faith culture = root.culture dynasty = none martial = 5 prowess = 5 save_scope_as = oumma_st_trainee }",
    "add_to_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_st_trainee }",
    "if = { limit = { exists = scope:oumma_st_trainee } set_variable = { name = oumma_st_skill value = scope:oumma_st_trainee.martial } change_variable = { name = oumma_st_skill add = scope:oumma_st_trainee.prowess } }",
    "oumma_v07_mamluk_training_effect = yes",
    "if = { limit = { exists = scope:oumma_st_trainee } set_variable = { name = oumma_st_skill2 value = scope:oumma_st_trainee.martial } change_variable = { name = oumma_st_skill2 add = scope:oumma_st_trainee.prowess } }",
    check("A7.2e", "scope:oumma_st_trainee = { employer ?= root }", "trainee employed by me"),
    check("A7.2l", "is_target_in_variable_list = { name = oumma_v07_mamluk_trainees target = scope:oumma_st_trainee }", "trainee still in list (should be removed after graduating)"),
    check("A7.2s", "var:oumma_st_skill2 > var:oumma_st_skill", "trainee gains +1 skill"),
    check("A7.2t", "scope:oumma_st_trainee = { has_trait = oumma_mamluk_origin }", "trainee graduates with Mamluk Born"),
    # A7.3 affranchir
    "set_variable = { name = oumma_st_mam value = 0 } every_courtier = { limit = { has_trait = oumma_mamluk_origin } root = { change_variable = { name = oumma_st_mam add = 1 } } }",
    run("A7.3", "oumma_v06_free_mamluk_decision", "free a mamluk"),
    "set_variable = { name = oumma_st_mam2 value = 0 } every_courtier = { limit = { has_trait = oumma_mamluk_origin } root = { change_variable = { name = oumma_st_mam2 add = 1 } } }",
    check("A7.3", "var:oumma_st_mam2 > var:oumma_st_mam", "new courtier with Mamluk Born"),
    # A8 communautés protégées
    check("A8.0", "any_county = { has_variable = oumma_dhimmi_share }", "counties have a dhimmi share"),
    check("A8.1", "title:c_alexandria = { has_variable = oumma_dhimmi_share }", "Alexandria has a community"),
    check("A8.2", "any_county = { has_variable = oumma_dhimmi_share var:oumma_dhimmi_share >= 20 }", "a large community exists (>= 20%)"),
    run("A8.3", "oumma_dhimma_strict_decision", "strict dhimma policy"),
    check("A8.3", "has_character_modifier = oumma_dhimma_strict_modifier", "strict policy modifier"),
    # A3.1 emplacement de quartier
    run("A3.1", "oumma_v07_islamic_quarter_slot_decision", "grant land for an Islamic quarter"),
    # A2.1 allégeance
    run("A2.1", "oumma_v07_change_own_allegiance_decision", "change own allegiance"),
    # B2 investiture (si on n'est pas le calife)
    log("B0", "INFO", "main caliph var set") if False else "",
    "if = { limit = { NOT = { has_global_variable = oumma_main_caliph } } %s }" % log("B0", "INFO", "no main caliph global var yet"),
    "if = { limit = { oumma_is_caliph_trigger = no has_global_variable = oumma_main_caliph } %s %s }" % (
        run("B2", "oumma_v07_seek_investiture_decision", "seek investiture"),
        check("B2", "has_character_modifier = oumma_v07_invested_modifier", "invested modifier")),
    # B3 protecteur puis B4 renoncer
    "if = { limit = { oumma_is_caliph_trigger = no has_global_variable = oumma_main_caliph } %s %s %s %s }" % (
        run("B3", "oumma_v07_become_protector_decision", "become protector"),
        check("B3", "has_global_variable = oumma_v07_protector global_var:oumma_v07_protector = root", "global protector = me"),
        run("B4", "oumma_v07_renounce_protector_decision", "renounce protector"),
        check("B4", "NOT = { has_character_modifier = oumma_v07_caliph_protector_modifier }", "protector modifier removed")),
    "trigger_event = { id = oumma_selftest.0002 days = 1 }",
])

STEP2 = "\n\t\t".join([
    # B5 anti-calife puis B6 guerre de légitimité
    "if = { limit = { oumma_is_caliph_trigger = no has_global_variable = oumma_main_caliph } %s %s }" % (
        run("B5", "oumma_v07_proclaim_anticaliph_decision", "proclaim anti-caliph"),
        check("B5", "has_variable = oumma_v07_anticaliph has_character_modifier = oumma_v07_anticaliph_modifier", "anti-caliph var and modifier")),
    "if = { limit = { has_variable = oumma_v07_anticaliph } "
    "start_war = { casus_belli = oumma_v07_legitimacy_war target = global_var:oumma_main_caliph } "
    + check("B6a", "any_character_war = { using_cb = oumma_v07_legitimacy_war }", "legitimacy war started") + " }",
    "set_variable = { name = oumma_st_legit value = global_var:oumma_main_caliph.var:oumma_caliph_legitimacy }",
    "trigger_event = { id = oumma_selftest.0003 days = 1 }",
])

STEP3 = "\n\t\t".join([
    "every_character_war = { limit = { using_cb = oumma_v07_legitimacy_war primary_attacker = root } end_war = attacker }",
    check("B6", "OR = { oumma_is_caliph_trigger = yes NOT = { global_var:oumma_main_caliph.var:oumma_caliph_legitimacy >= var:oumma_st_legit } }",
          "legitimacy war won: I am caliph or caliph lost legitimacy"),
    # A6.1-A6.2 oulémas
    "set_variable = { name = oumma_ulema_approval value = 5 } remove_character_flag = oumma_v07_hostile_fatwa_cd oumma_v07_ulema_tier_effect = yes",
    check("A6.0", "has_character_modifier = oumma_v07_ulema_contested_modifier", "ulema contested modifier under 30"),
    "set_variable = { name = oumma_ulema_approval value = 50 } oumma_v07_ulema_tier_effect = yes",
    # Fin
    "remove_variable = oumma_st_skill remove_variable = oumma_st_skill2 remove_variable = oumma_st_mam remove_variable = oumma_st_mam2 remove_variable = oumma_st_legit",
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
      "Lance chaque mécanique du mod (waqf, mamelouks, communautés, investiture, protecteur, anti-calife, guerre de légitimité, oulémas) et écrit OK ou KO dans logs/debug.log. À utiliser avec un souverain musulman qui n'est pas le calife. Modifie la partie : à faire dans une partie de test.",
      "Runs every mod mechanic (waqf, mamluks, communities, investiture, protector, anti-caliph, war of legitimacy, ulema) and writes OK or KO in logs/debug.log. Use it with a Muslim ruler who is not the caliph. It changes the game: use a test game.")
L.add("oumma_v08_debug_run_checks_decision_tooltip",
      "Les résultats arrivent en 2 jours ; un message annonce la fin.",
      "Results come within 2 days; a message announces the end.")
L.add("oumma_v08_debug_run_checks_decision_confirm", "Lancer", "Run")
L.add("oumma_selftest.0004.t", "Vérifications terminées", "Checks Finished")
L.add("oumma_selftest.0004.desc",
      "Toutes les vérifications du mod sont faites. Les résultats sont dans logs/debug.log (lignes OUMMA_TEST).",
      "All mod checks are done. Results are in logs/debug.log (OUMMA_TEST lines).")
L.add("oumma_selftest.0004.a", "Bien.", "Good.")

for rel, body in [("common/decisions/oumma_v08_selftest_decisions.txt", DECISION),
                  ("events/oumma_v08_selftest_events.txt", EVENTS)]:
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\ufeff" + HEAD + body, encoding="utf-8")
    print("écrit", rel)
write_loc(L, "oumma_v08_selftest")
