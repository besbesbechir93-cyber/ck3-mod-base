"""Génère mod/common/situation/situations/oumma_situation.txt et les valeurs des catalyseurs.

Relancer après toute modification des tableaux ci-dessous :
    python3 tools/gen/gen_situation.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fronts import FRONTS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PHASES = ["oumma_phase_caliphate", "oumma_phase_coexistence", "oumma_phase_fragmentation",
          "oumma_phase_sultans", "oumma_phase_crisis", "oumma_phase_renewal"]
SHORT = {p: p.replace("oumma_phase_", "") for p in PHASES}

# Points de bascule apportés par chaque catalyseur, par phase visée (avant le réglage de vitesse).
# Le bilan annuel du cycle (oumma_cycle_effects.txt) et les faits des souverains sont les seules sources.
CAT = {
    # Bilan annuel
    "oumma_catalyst_l03_order_caliphal": {"caliphate": 35},
    "oumma_catalyst_l03_order_sultanal": {"sultans": 35},
    "oumma_catalyst_l03_order_emiral": {"fragmentation": 25},
    "oumma_catalyst_l04_civ_crisis": {"crisis": 35},
    "oumma_catalyst_l04_civ_decline": {"crisis": 30},
    "oumma_catalyst_l04_civ_reconstruction": {"renewal": 35},
    "oumma_catalyst_l04_civ_flourish": {"coexistence": 35},
    # Phase favorable (Califat, Coexistence, Renouveau) avec deux domaines en déficit trois bilans de suite
    "oumma_catalyst_phase_unpaid": {"fragmentation": 50, "crisis": 50},
    # Âge d'or (E-093), d'après le cycle dynastique du jeu : la légitimité attendue monte avec les années.
    # En retard sur l'attente, l'usure pousse vers les Sultans ou la Crise ; à la hauteur, elle recule.
    "oumma_catalyst_golden_below_legitimacy": {"sultans": "oumma_golden_wear_points", "crisis": "oumma_golden_wear_crisis_points"},
    "oumma_catalyst_golden_above_legitimacy": {"sultans": -10, "crisis": -10},
    "oumma_catalyst_golden_treasury_debt": {"crisis": 35},
    "oumma_catalyst_golden_regency": {"sultans": 15},
    "oumma_catalyst_golden_defensive_war": {"crisis": 15},
    "oumma_catalyst_golden_emirs": {"sultans": 15, "fragmentation": 15},
    "oumma_catalyst_infidel_pressure": {"sultans": 25, "crisis": 10},
    "oumma_catalyst_unity_high": {"caliphate": 25, "renewal": 15},
    "oumma_catalyst_unity_low": {"fragmentation": 15, "crisis": 10},
    "oumma_catalyst_muslim_civil_war": {"fragmentation": 20, "crisis": 10},
    # Accords
    "oumma_catalyst_l03_pact_sealed": {"caliphate": 15, "coexistence": 5},
    "oumma_catalyst_l03_pact_defended": {"sultans": 15},
    "oumma_catalyst_l03_pact_broken": {"fragmentation": 20, "crisis": 10},
    # Faits
    "oumma_catalyst_holy_war_won": {"sultans": 15, "caliphate": 10},
    "oumma_catalyst_holy_war_lost": {"crisis": 12, "sultans": 10},
    "oumma_catalyst_conquest_by_outsider": {"crisis": 15, "sultans": 10},
    "oumma_catalyst_caliph_strong": {"caliphate": 10, "coexistence": 5},
    "oumma_catalyst_caliph_weak": {"fragmentation": 15, "sultans": 10},
    "oumma_catalyst_caliph_died": {"fragmentation": 10},
    "oumma_catalyst_dar_al_islam_founded": {"caliphate": 600},
    "oumma_catalyst_hegemon_lost": {"crisis": 360},
    "oumma_catalyst_waqf_founded": {"coexistence": 8, "renewal": 8},
    "oumma_catalyst_scholar_patronage": {"renewal": 10, "coexistence": 5},
    "oumma_catalyst_dhimmi_unrest": {"crisis": 5, "sultans": 5},
    "oumma_catalyst_dhimmi_charter": {"coexistence": 15},
    "oumma_catalyst_steppe_invasion": {"crisis": 60, "sultans": 10},
    "oumma_catalyst_mamluk_revolt": {"fragmentation": 15, "sultans": 15},
    "oumma_catalyst_hajj_caravan": {"renewal": 8, "caliphate": 5},
    "oumma_catalyst_trade_flourish": {"coexistence": 10, "caliphate": 5},
    "oumma_catalyst_front_aided": {"renewal": 15, "caliphate": 5},
    "oumma_catalyst_arbitration": {"coexistence": 10, "renewal": 10},
}
TAKEOVER = 600
MAX_DAYS = {"caliphate": 14600, "coexistence": 12775, "fragmentation": 10950,
            "sultans": 10950, "crisis": 5475, "renewal": 9125}
ICON = {  # icônes peintes des luttes ibérique et perse (jeu de base), une par phase
    "caliphate": "gfx/interface/icons/struggle_types/struggle_persia_ending_phase_abassid_soup.dds",
    "coexistence": "gfx/interface/icons/struggle_types/struggle_iberia_phase_compromise.dds",
    "fragmentation": "gfx/interface/icons/struggle_types/struggle_persia_ending_phase_sunder_caliphate.dds",
    "sultans": "gfx/interface/icons/struggle_types/struggle_iberia_phase_hostility.dds",
    "crisis": "gfx/interface/icons/struggle_types/struggle_persia_phase_unrest.dds",
    "renewal": "gfx/interface/icons/struggle_types/struggle_persia_phase_ending_foundation.dds",
}
# Illustration de chaque phase (scènes du jeu de base, sans DLC) : fond de la fenêtre.
ILLU = {
    "caliphate": "gfx/interface/illustrations/event_scenes/throneroom_east.dds",
    "coexistence": "gfx/interface/illustrations/event_scenes/market_east.dds",
    "fragmentation": "gfx/interface/illustrations/event_scenes/fp3_courtyard_night.dds",
    "sultans": "gfx/interface/illustrations/event_scenes/ep3_military_tent.dds",
    "crisis": "gfx/interface/illustrations/event_scenes/raid_burning.dds",
    "renewal": "gfx/interface/illustrations/event_scenes/fp4_study_physician_mena.dds",
}

# Effets de chaque phase : (groupe, type, {modificateur: valeur})
M = "character_modifier"
C = "county_modifier"
MUS = ["oumma_group_hegemon", "oumma_group_caliph", "oumma_group_sultans", "oumma_group_emirs"]
NONMUS = ["oumma_group_byzantium", "oumma_group_christians"]
EFFECTS = {
    "caliphate": {
        "oumma_set_politics": [(MUS, M, {"vassal_opinion": 5, "monthly_prestige_gain_mult": 0.05}),
                               (["oumma_group_caliph", "oumma_group_hegemon"], M, {"monthly_prestige": 1, "religious_vassal_opinion": 10})],
        "oumma_set_faith": [(MUS, M, {"monthly_piety_gain_mult": 0.10}),
                            (["oumma_group_protected"], M, {"general_opinion": -5})],
        "oumma_set_land": [(MUS, C, {"all_tax_mult": 0.05, "monthly_control_change": 0.1})],
    },
    "coexistence": {
        "oumma_set_politics": [(MUS + ["oumma_group_protected"], M, {"different_faith_opinion": 10})],
        "oumma_set_faith": [(MUS, M, {"faith_conversion_piety_cost_mult": 0.15})],
        "oumma_set_land": [(MUS + ["oumma_group_protected"], C, {"commerce_tax_mult": 0.10, "prosperity_growth_factor": 0.10}),
                           (NONMUS, C, {"commerce_tax_mult": 0.05})],
    },
    "fragmentation": {
        "oumma_set_politics": [(MUS, M, {"vassal_opinion": -10, "short_reign_duration_mult": 0.25}),
                               (["oumma_group_caliph"], M, {"monthly_prestige_gain_mult": -0.15})],
        "oumma_set_war": [(MUS, M, {"men_at_arms_recruitment_cost": -0.10, "mercenary_hire_cost_mult": -0.15})],
        "oumma_set_land": [(MUS, C, {"monthly_control_change": -0.1})],
    },
    "sultans": {
        "oumma_set_war": [(["oumma_group_sultans", "oumma_group_hegemon"], M, {"men_at_arms_maintenance": -0.10, "knight_effectiveness_mult": 0.10}),
                          (MUS, M, {"levy_size": 0.05}),
                          (NONMUS, M, {"levy_size": 0.05})],
        "oumma_set_politics": [(["oumma_group_emirs"], M, {"vassal_opinion": -5}),
                               (["oumma_group_caliph"], M, {"monthly_prestige_gain_mult": -0.10})],
        "oumma_set_faith": [(MUS, M, {"monthly_piety_gain_mult": 0.05})],
    },
    "crisis": {
        "oumma_set_war": [(MUS, M, {"levy_reinforcement_rate": -0.15}),
                          (["oumma_group_interlopers"], M, {"levy_size": 0.10})],
        "oumma_set_politics": [(MUS, M, {"vassal_opinion": -10, "stress_gain_mult": 0.10})],
        "oumma_set_land": [(MUS + ["oumma_group_protected"], C, {"all_tax_mult": -0.10, "prosperity_growth_factor": -0.10})],
    },
    "renewal": {
        "oumma_set_faith": [(MUS, M, {"monthly_piety_gain_mult": 0.10, "monthly_lifestyle_xp_gain_mult": 0.05})],
        "oumma_set_politics": [(MUS, M, {"vassal_opinion": 5})],
        "oumma_set_land": [(MUS, C, {"prosperity_growth_factor": 0.15, "build_speed": -0.10})],
    },
}

DECISIONS = ["oumma_aid_front_decision", "oumma_l03_call_jihad_decision",
             "oumma_l03_call_for_help_decision", "oumma_l03_union_truce_decision", "oumma_l03_hold_fair_decision"]

GROUPS = """
	participant_groups = {
		oumma_group_hegemon = {
			icon = "gfx/interface/icons/situations/situation_modifier_subject.dds"
			map_color = { 242 204 64 }
			is_character_valid = { has_title = title:h_dar_al_islam }
		}
		oumma_group_caliph = {
			icon = "gfx/interface/icons/situations/situation_modifier_faith.dds"
			map_color = { 26 140 76 }
			is_character_valid = { oumma_is_caliph_trigger = yes }
		}
		oumma_group_sultans = {
			icon = "gfx/interface/icons/situations/situation_modifier_military.dds"
			map_color = { 51 178 102 }
			is_character_valid = {
				oumma_is_muslim_trigger = yes
				is_independent_ruler = yes
				highest_held_title_tier >= tier_kingdom
			}
		}
		oumma_group_emirs = {
			icon = "gfx/interface/icons/situations/situation_modifier_subject.dds"
			map_color = { 115 204 128 }
			is_character_valid = {
				oumma_is_muslim_trigger = yes
				highest_held_title_tier >= tier_county
			}
		}
		oumma_group_protected = {
			icon = "gfx/interface/icons/situations/situation_modifier_character.dds"
			map_color = { 178 153 217 }
			is_character_valid = {
				oumma_is_muslim_trigger = no
				highest_held_title_tier >= tier_county
				top_liege = { oumma_is_muslim_trigger = yes }
			}
		}
		oumma_group_byzantium = {
			icon = "gfx/interface/icons/situations/situation_modifier_military.dds"
			map_color = { 140 38 140 }
			is_character_valid = {
				highest_held_title_tier >= tier_county
				top_liege = { has_title = title:e_byzantium }
			}
		}
		oumma_group_christians = {
			icon = "gfx/interface/icons/situations/situation_modifier_character.dds"
			map_color = { 51 89 204 }
			is_character_valid = {
				highest_held_title_tier >= tier_county
				has_religion = religion:christianity_religion
			}
		}
		oumma_group_interlopers = {
			icon = "gfx/interface/icons/situations/situation_modifier_herd.dds"
			map_color = { 140 140 140 }
			is_character_valid = {
				highest_held_title_tier >= tier_county
			}
		}
	}
"""

# Fronts : table unique tools/gen/fronts.py


def fmt_mods(d, ind):
    return "".join(f"{ind}{k} = {v}\n" for k, v in d.items())


def phase_block(p):
    s = SHORT[p]
    out = [f"\t\t{p} = {{\n"]
    out.append(f"\t\t\ticon = \"{ICON[s]}\"\n")
    out.append(f"\t\t\tillustration = \"{ILLU[s]}\"\n")
    out.append(f"\t\t\tparameters = {{ oumma_param_{s} = yes }}\n")
    out.append(f"\t\t\tmax_duration = {{ days = {MAX_DAYS[s]} }}  # littéral : valeur scriptée non prouvée ici (vitesse = points)\n")
    out.append("\t\t\tmax_duration_next_phase = highest_points\n")
    out.append("\t\t\ton_start = { oumma_on_phase_start_effect = { PHASE = " + s + " } }\n")
    out.append("\t\t\tfuture_phases = {\n")
    for q in PHASES:
        if q == p:
            continue
        t = SHORT[q]
        cats = {c: f"oumma_cat_{c.replace('oumma_catalyst_', '')}_to_{t}" for c, v in CAT.items()
                if t in v and (s in ("caliphate", "coexistence") or not c.startswith("oumma_catalyst_golden_"))}
        out.append(f"\t\t\t\t{q} = {{\n")
        out.append("\t\t\t\t\ttakeover_type = points\n")
        out.append(f"\t\t\t\t\ttakeover_points = {TAKEOVER}\n")
        out.append("\t\t\t\t\tcatalysts = {\n")
        for c, val in cats.items():
            out.append(f"\t\t\t\t\t\t{c} = {val}\n")
        out.append("\t\t\t\t\t}\n\t\t\t\t}\n")
    out.append("\t\t\t}\n")
    out.append("\t\t\tmodifier_sets = {\n")
    for setname, rows in EFFECTS[s].items():
        merged = {}
        for groups, kind, mods in rows:
            for g in groups:
                merged.setdefault(g, {}).setdefault(kind, {}).update(mods)
        out.append(f"\t\t\t\t{setname} = {{\n")
        icon = {"oumma_set_politics": "situation_modifier_subject", "oumma_set_faith": "situation_modifier_character",
                "oumma_set_war": "situation_modifier_military", "oumma_set_land": "situation_modifier_fertility"}[setname]
        out.append(f"\t\t\t\t\ticon = \"gfx/interface/icons/situations/{icon}.dds\"\n")
        for g, kinds in merged.items():
            out.append(f"\t\t\t\t\t{g} = {{\n")
            for kind, mods in kinds.items():
                out.append(f"\t\t\t\t\t\t{kind} = {{\n{fmt_mods(mods, chr(9)*7)}\t\t\t\t\t\t}}\n")
            out.append("\t\t\t\t\t}\n")
        out.append("\t\t\t\t}\n")
    out.append("\t\t\t}\n\t\t}\n")
    return "".join(out)


def main():
    # Le cycle : sous-région sans terre, en tête. Elle porte la phase, les points, les mouvements et l'histoire.
    subs = ("\t\toumma_cycle = {\n\t\t\ticon = \"gfx/interface/icons/situations/situation_modifier_faith.dds\"\n\t\t}\n"
            + "".join(
        f"\t\toumma_front_{f['key']} = {{\n\t\t\tmap_color = {{ {' '.join(map(str, f['color']))} }}\n"
        f"\t\t\ticon = \"gfx/interface/icons/situations/situation_modifier_{'faith' if f['core'] else 'subject'}.dds\"\n"
        f"\t\t\tgeographical_regions = {{ oumma_region_{f['key']} }}\n\t\t}}\n" for f in FRONTS))
    txt = "﻿# FICHIER GÉNÉRÉ par tools/gen/gen_situation.py : ne pas modifier à la main.\n"
    txt += "# Le Destin de l'Oumma : situation cyclique ; fronts de base et fronts en sommeil (table tools/gen/fronts.py).\n\n"
    txt += "oumma_situation = {\n"
    txt += "\twindow = situation\n\tgui_window_name = window_oumma\n"
    txt += "\tillustration = \"gfx/interface/illustrations/decisions/fp3/fp3_decision_foundation.dds\"\n"
    txt += "\tsituation_group_type = major\n\tsort_order = 50\n\treligion = islam_religion\n"
    txt += "\tmap_mode = sub_regions\n\tis_unique = yes\n\tkeep_full_history = yes\n"
    txt += "\tstart_phase = oumma_phase_fragmentation\n\n"
    txt += "\tsub_regions = {\n" + subs + "\t}\n"
    # Un souverain n'appartient qu'à la région de sa capitale : il reçoit les effets de phase une seule fois.
    # Les souverains musulmans suivent le cycle partout ; les autres seulement dans une région du cycle.
    groups = GROUPS.replace("is_character_valid = {", "require_capital_in_sub_region = yes\n\t\t\tis_character_valid = {")
    head, sep, tail = groups.partition("\t\toumma_group_protected = {")
    txt += head + sep + tail.replace(
        "is_character_valid = {", "is_character_valid = {\n\t\t\t\tscope:situation_sub_region ?= { has_variable = oumma_awake }")
    txt += "\n\ton_start = { oumma_on_situation_start_effect = yes }\n"
    txt += "\ton_yearly = { oumma_situation_yearly_effect = yes }\n"
    txt += "\n\tphases = {\n" + "".join(phase_block(p) for p in PHASES) + "\t}\n"
    txt += "\n\tsituation_decisions = {\n"
    for d in DECISIONS:
        txt += f"\t\t{d}\n"
    txt += "\t}\n}\n"
    (ROOT / "mod/common/situation/situations/oumma_situation.txt").write_text(txt, encoding="utf-8")

    sv = "﻿# FICHIER GÉNÉRÉ par tools/gen/gen_situation.py : ne pas modifier à la main.\n"
    sv += "# Points de bascule des catalyseurs, multipliés par la règle de vitesse (root = situation).\n\n"
    for c, v in CAT.items():
        for t, pts in v.items():
            sv += f"oumma_cat_{c.replace('oumma_catalyst_', '')}_to_{t} = {{ value = {pts} multiply = oumma_speed_mult }}\n"
    sv += "\n"
    for s, d in MAX_DAYS.items():
        sv += f"oumma_phase_max_days_{s} = {{ value = {d} divide = oumma_speed_mult }}\n"
    (ROOT / "mod/common/script_values/oumma_catalyst_values.txt").write_text(sv, encoding="utf-8")


if __name__ == "__main__":
    main()
