"""Génère les événements de test (campagnes 1 et 2) et les décisions de débogage.

    python3 tools/gen/gen_tests.py

debug_log écrit des chaînes fixes dans logs/debug.log : les valeurs sont donc écrites par tranches
(une branche par valeur possible). Format d'une ligne : OUMMA|v=<version>|<clé>=<valeur>|...
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fronts import FRONTS as FRONT_TABLE  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
V = "0.4.10"
FRONTS = [f["key"] for f in FRONT_TABLE]
CORE = [f["key"] for f in FRONT_TABLE if f["core"]]
PHASES = ["caliphate", "coexistence", "fragmentation", "sultans", "crisis", "renewal"]


def bucket(var, name, scope="global_var", step=10, top=100):
    out = []
    first = True
    for lo in range(0, top, step):
        hi = lo + step
        kw = "if" if first else "else_if"
        first = False
        cond = f"{scope}:{var} < {hi}" if hi < top else f"{scope}:{var} <= {top}"
        out.append(f"\t\t\t{kw} = {{ limit = {{ {cond} }} error_log = \"OUMMA|v={V}|{name}={lo}\" }}\n")
    out.append(f"\t\t\telse = {{ error_log = \"OUMMA|v={V}|{name}=FAIL_RANGE\" }}\n")
    return "".join(out)


def counter(var, name, caps=(0, 1, 2, 3, 5, 10, 20, 50)):
    out = [f"\t\tif = {{ limit = {{ NOT = {{ has_global_variable = {var} }} }} error_log = \"OUMMA|v={V}|{name}=0\" }}\n"]
    caps = list(caps)
    for i, c in enumerate(caps[1:], 1):
        out.append(f"\t\telse_if = {{ limit = {{ global_var:{var} < {c} }} error_log = \"OUMMA|v={V}|{name}={caps[i-1]}+\" }}\n")
    out.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|{name}={caps[-1]}+\" }}\n")
    return "".join(out)


def main():
    e = ["﻿namespace = oumma_test\n\n"
         "# FICHIER GÉNÉRÉ par tools/gen/gen_tests.py : ne pas modifier à la main.\n"
         "# Campagne de tests 2 (mécaniques en observateur) : journal dans logs/debug.log.\n"
         "# Campagne de tests 1 (interface) : événements des décisions de débogage.\n\n"]
    # 0001 : en-tête
    e.append(f"""oumma_test.0001 = {{
	hidden = yes
	scope = none
	trigger = {{ oumma_test_log_on_trigger = yes }}
	immediate = {{
		error_log = "OUMMA|v={V}|event=RUN_START"
		oumma_log_date_effect = yes
		if = {{ limit = {{ exists = situation:oumma_situation }} error_log = "OUMMA|v={V}|check=situation_started|status=PASS" }}
		else_if = {{ limit = {{ has_game_rule = oumma_situation_off }} error_log = "OUMMA|v={V}|check=situation_started|status=SKIP_RULE_OFF" }}
		else = {{ error_log = "OUMMA|v={V}|check=situation_started|status=FAIL" }}
		if = {{
			limit = {{ has_global_variable = oumma_struggles_merged }}
			if = {{
				limit = {{ OR = {{ exists = struggle:iberian_struggle exists = struggle:persian_struggle }} }}
				error_log = "OUMMA|v={V}|check=struggles_stopped|status=FAIL"
			}}
			else = {{ error_log = "OUMMA|v={V}|check=struggles_stopped|status=PASS" }}
		}}
""")
    for f in FRONTS:
        e.append(f"\t\tif = {{ limit = {{ exists = situation:oumma_situation.situation_sub_region:oumma_front_{f} }} error_log = \"OUMMA|v={V}|check=front_{f}_exists|status=PASS\" }}\n")
        e.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|check=front_{f}_exists|status=FAIL\" }}\n")
    for f in CORE:
        e.append(f"\t\tif = {{ limit = {{ has_global_variable = oumma_awake_{f} }} error_log = \"OUMMA|v={V}|check=front_{f}_awake|status=PASS\" }}\n")
        e.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|check=front_{f}_awake|status=FAIL\" }}\n")
    for f in FRONTS:
        if f not in CORE:
            e.append(f"\t\tif = {{ limit = {{ has_global_variable = oumma_awake_{f} }} error_log = \"OUMMA|v={V}|front={f}|awake_at_start=yes\" }}\n")
    e.append("\t}\n}\n\n")

    # 0002 : journal annuel
    e.append(f"""oumma_test.0002 = {{
	hidden = yes
	scope = none
	trigger = {{
		oumma_test_log_on_trigger = yes
		exists = situation:oumma_situation
	}}
	immediate = {{
		error_log = "OUMMA|v={V}|event=YEAR"
		oumma_log_date_effect = yes
""")
    for f in FRONTS:
        e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_awake_%s }\n" % f)
        e.append(f"\t\t\terror_log = \"OUMMA|v={V}|front={f}|awake=yes\"\n")
        e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_phase_%s }\n" % f)
        first = True
        for i, p in enumerate(PHASES, 1):
            kw = "if" if first else "else_if"
            first = False
            e.append(f"\t\t\t{kw} = {{ limit = {{ global_var:oumma_phase_{f} = {i} }} error_log = \"OUMMA|v={V}|front={f}|phase={p}\" }}\n")
        e.append(f"\t\t\telse = {{ error_log = \"OUMMA|v={V}|front={f}|phase=FAIL_UNKNOWN\" }}\n\t\t}}\n")
        e.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|front={f}|phase=FAIL_MISSING\" }}\n")
        e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_stab_%s }\n" % f)
        e.append(bucket(f"oumma_stab_{f}", f"front={f}|stability"))
        e.append("\t\t}\n")
        for ind in ("cohesion", "authority", "prosperity", "pressure"):
            e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_%s_%s }\n" % (ind, f))
            e.append(bucket(f"oumma_{ind}_{f}", f"front={f}|{ind}", step=20))
            e.append("\t\t}\n")
        e.append("\t\t}\n")
    e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_unity }\n")
    e.append(bucket("oumma_unity", "unity"))
    e.append("\t\t}\n")
    e.append("\t\tif = {\n\t\t\tlimit = { has_global_variable = oumma_caliph_legitimacy }\n")
    e.append(bucket("oumma_caliph_legitimacy", "caliph_legitimacy"))
    e.append("\t\t}\n")
    e.append(f"\t\tif = {{ limit = {{ has_global_variable = oumma_united }} error_log = \"OUMMA|v={V}|united=yes\" }}\n")
    e.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|united=no\" }}\n")
    e.append(counter("oumma_united_years", "united_years", (0, 1, 5, 10, 15, 20, 25, 50)))
    e.append(f"\t\tif = {{ limit = {{ exists = title:h_dar_al_islam.holder }} error_log = \"OUMMA|v={V}|dar_al_islam=held\" }}\n")
    e.append(f"\t\telse = {{ error_log = \"OUMMA|v={V}|dar_al_islam=none\" }}\n")
    e.append(counter("oumma_phase_changes", "phase_changes_total", (0, 1, 5, 10, 20, 40, 80, 160)))
    e.append(counter("oumma_invasions_count", "invasions_total"))
    e.append(counter("oumma_fronts_woken", "fronts_woken_total", (0, 1, 2, 3, 5, 8, 12, 20)))
    e.append(counter("oumma_fronts_slept", "fronts_slept_total", (0, 1, 2, 3, 5, 8, 12, 20)))
    e.append(counter("oumma_waqfs_total", "waqfs_total"))
    e.append(counter("oumma_mamluk_revolts", "mamluk_revolts_total"))
    e.append(counter("oumma_dhimmi_unrests", "dhimmi_unrests_total"))
    # Usage par l'IA des mécaniques : comptage des souverains concernés
    for key, cond in [
        ("rulers_with_cadi", "employs_court_position = oumma_cadi_court_position"),
        ("rulers_with_mufti", "employs_court_position = oumma_mufti_court_position"),
        ("rulers_with_mamluks", "has_variable = oumma_mamluk_market"),
        ("rulers_with_madhhab", "has_variable = oumma_madhhab"),
        ("rulers_with_waqf", "has_variable = oumma_waqf_count"),
        ("patrons", "has_variable = oumma_patron_front"),
        ("mv_legitimists", "var:oumma_movement ?= flag:legitimists"),
        ("mv_emirs", "var:oumma_movement ?= flag:emirs"),
        ("mv_ghazis", "var:oumma_movement ?= flag:ghazis"),
        ("mv_ulema", "var:oumma_movement ?= flag:ulema"),
        ("mv_protected", "var:oumma_movement ?= flag:protected"),
        ("rulers_with_charter", "var:oumma_dhimma_policy ?= flag:charter"),
        ("rulers_strict_dhimma", "var:oumma_dhimma_policy ?= flag:strict"),
    ]:
        e.append(f"""		if = {{
			limit = {{ any_ruler = {{ count >= 10 {cond} }} }}
			error_log = "OUMMA|v={V}|{key}=10+"
		}}
		else_if = {{
			limit = {{ any_ruler = {{ count >= 1 {cond} }} }}
			error_log = "OUMMA|v={V}|{key}=1+"
		}}
		else = {{ error_log = "OUMMA|v={V}|{key}=0" }}
""")
    e.append("\t}\n}\n\n")

    # 0100+ : campagne 1, décisions de débogage
    e.append("""# Forcer la phase du front du joueur
oumma_test.0100 = {
	type = character_event
	title = oumma_test.0100.t
	desc = oumma_test.0100.desc
	theme = realm
	left_portrait = { character = root animation = thinking }
	immediate = {
		save_scope_as = oumma_tester
	}
""")
    for p in PHASES:
        e.append(f"""	option = {{
		name = oumma_test.0100.{p}
		situation:oumma_situation ?= {{
			every_situation_sub_region = {{
				limit = {{ situation_sub_region_has_county = scope:oumma_tester.capital_county }}
				change_phase = oumma_phase_{p}
			}}
		}}
	}}
""")
    e.append("""	option = {
		name = oumma_test.0100.all_caliphate
		situation:oumma_situation ?= {
			every_situation_sub_region = { change_phase = oumma_phase_caliphate }
		}
	}
	option = {
		name = oumma_test.0100.history
		situation:oumma_situation ?= { oumma_set_historical_phases_effect = yes }
	}
}

# Régler l'Unité
oumma_test.0110 = {
	type = character_event
	title = oumma_test.0110.t
	desc = oumma_test.0110.desc
	theme = realm
	left_portrait = { character = root animation = thinking }
	option = {
		name = oumma_test.0110.a
		set_global_variable = { name = oumma_unity value = 95 }
		situation:oumma_situation ?= { oumma_unity_yearly_effect = yes }
	}
	option = {
		name = oumma_test.0110.b
		set_global_variable = { name = oumma_unity value = 50 }
		situation:oumma_situation ?= { oumma_unity_yearly_effect = yes }
	}
	option = {
		name = oumma_test.0110.c
		set_global_variable = { name = oumma_unity value = 10 }
		situation:oumma_situation ?= { oumma_unity_yearly_effect = yes }
	}
	option = {
		name = oumma_test.0110.d
		set_global_variable = { name = oumma_united value = yes }
		set_global_variable = { name = oumma_united_years value = 30 }
	}
}

# Réveiller ou endormir le front de sa capitale
oumma_test.0130 = {
	type = character_event
	title = oumma_test.0130.t
	desc = oumma_test.0130.desc
	theme = realm
	left_portrait = { character = root animation = thinking }
	immediate = {
		save_scope_as = oumma_tester
	}
	option = {
		name = oumma_test.0130.a
		situation:oumma_situation ?= {
			every_situation_sub_region = {
				limit = {
					situation_sub_region_has_county = scope:oumma_tester.capital_county
					NOT = { has_variable = oumma_awake }
				}
				oumma_front_wake_effect = yes
			}
			oumma_mirror_globals_effect = yes
		}
	}
	option = {
		name = oumma_test.0130.b
		situation:oumma_situation ?= {
			every_situation_sub_region = {
				limit = {
					situation_sub_region_has_county = scope:oumma_tester.capital_county
					has_variable = oumma_awake
					NOT = { has_variable = oumma_core }
				}
				oumma_front_sleep_effect = yes
			}
			oumma_mirror_globals_effect = yes
		}
	}
	option = {
		name = oumma_test.0130.c
		situation:oumma_situation ?= {
			every_situation_sub_region = {
				limit = { NOT = { has_variable = oumma_core } }
				oumma_front_banner_check_effect = yes
			}
			oumma_mirror_globals_effect = yes
		}
	}
}
""")
    (ROOT / "mod/events/oumma_test_events.txt").write_text("".join(e), encoding="utf-8")

    # Décisions de débogage
    d = ["﻿# FICHIER GÉNÉRÉ par tools/gen/gen_tests.py : ne pas modifier à la main.\n"
         "# Campagne de tests 1 : décisions visibles seulement avec le lanceur en -debug_mode.\n"
         "# À retirer avant une publication sur le Workshop.\n\n"]
    decs = [
        ("oumma_debug_force_phase_decision", "trigger_event = oumma_test.0100"),
        ("oumma_debug_set_unity_decision", "trigger_event = oumma_test.0110"),
        ("oumma_debug_dashboard_decision", "trigger_event = oumma_sit.0200"),
        ("oumma_debug_wake_front_decision", "trigger_event = oumma_test.0130"),
        ("oumma_debug_rayonnement_decision", "oumma_change_rayonnement_effect = { VALUE = 50 }"),
        ("oumma_debug_yearly_tick_decision", "situation:oumma_situation ?= { oumma_situation_yearly_effect = yes }\n\t\toumma_caliph_yearly_effect = yes"),
        ("oumma_debug_invasion_decision",
         "save_scope_as = oumma_tester\n\t\tsituation:oumma_situation ?= {\n\t\t\tevery_situation_sub_region = {\n"
         "\t\t\t\tlimit = { situation_sub_region_has_county = scope:oumma_tester.capital_county }\n"
         "\t\t\t\toumma_steppe_invasion_effect = yes\n\t\t\t}\n\t\t}"),
        ("oumma_debug_caliph_low_decision",
         "global_var:oumma_main_caliph ?= {\n\t\t\tset_variable = { name = oumma_caliph_legitimacy value = 10 }\n\t\t\ttrigger_event = oumma_mech.0301\n\t\t}"),
        ("oumma_debug_mamluk_mutiny_decision",
         "set_variable = { name = oumma_mamluk_market value = yes }\n\t\tset_variable = { name = oumma_mamluk_loyalty value = 10 }\n\t\ttrigger_event = oumma_mech.0202"),
        ("oumma_debug_dhimmi_unrest_decision", "trigger_event = oumma_mech.0401"),
        ("oumma_debug_gold_decision", "add_gold = 2000\n\t\tadd_piety = 2000\n\t\tadd_prestige = 2000"),
    ]
    for i, (k, eff) in enumerate(decs):
        d.append(f"""{k} = {{
	picture = {{ reference = "gfx/interface/illustrations/decisions/decision_misc.dds" }}
	decision_group_type = oumma_debug
	sort_order = {100 - i}
	ai_check_interval = 0
	is_shown = {{
		debug_only = yes
		is_ai = no
	}}
	is_valid = {{ always = yes }}
	effect = {{
		{eff}
	}}
	ai_will_do = {{ base = 0 }}
}}

""")
    (ROOT / "mod/common/decisions/oumma_debug_decisions.txt").write_text("".join(d), encoding="utf-8")


if __name__ == "__main__":
    main()
