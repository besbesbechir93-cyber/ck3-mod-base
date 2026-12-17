"""Génère les indicateurs pilotant les phases, les mouvements et les actions de phase (tables : tools/gen/movements.py).

    python3 tools/gen/gen_movements.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from movements import ACTIONS, INDICATORS, MOVEMENTS, PHASE_RULES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
HEAD = "\ufeff# FICHIER GÉNÉRÉ par tools/gen/gen_movements.py depuis tools/gen/movements.py : ne pas modifier à la main.\n\n"
IND = [i[0] for i in INDICATORS]

# Membre d'un mouvement dont la capitale est dans le front (scope:oumma_mv_front doit être sauvé avant)
def member(m):
    return (f"highest_held_title_tier >= tier_county\n\t\t\tvar:oumma_movement ?= flag:{m}\n\t\t\texists = capital_county\n"
            "\t\t\tscope:oumma_mv_front = { situation_sub_region_has_county = prev.capital_county }")


def values():
    o = [HEAD, "# scope = front. scope:oumma_mv_front est sauvé par l'effet qui lit ces valeurs.\n\n"]
    o.append("oumma_mv_power_total = {\n\tvalue = 0\n\tevery_situation_sub_region_participant = {\n\t\tlimit = {\n"
             "\t\t\thighest_held_title_tier >= tier_county\n\t\t\texists = capital_county\n"
             "\t\t\tscope:oumma_mv_front = { situation_sub_region_has_county = prev.capital_county }\n"
             "\t\t}\n\t\tadd = realm_size\n\t}\n}\n\n")
    for m in MOVEMENTS:
        k = m["key"]
        o.append(f"oumma_mv_power_{k} = {{\n\tvalue = 0\n\tevery_situation_sub_region_participant = {{\n\t\tlimit = {{\n\t\t\t{member(k)}\n\t\t}}\n"
                 "\t\tadd = realm_size\n\t}\n}\n\n")
        o.append(f"oumma_mv_share_{k} = {{ value = 0 if = {{ limit = {{ exists = var:oumma_mv_share_{k} }} value = var:oumma_mv_share_{k} }} }}\n\n")
    o.append("# Poussée des mouvements sur la cible de chaque indicateur (coefficient x part du mouvement).\n")
    for i in IND:
        o.append(f"oumma_mv_push_{i} = {{\n\tvalue = 0\n")
        for m in MOVEMENTS:
            if i in m["push"]:
                o.append(f"\tadd = {{ value = oumma_mv_share_{m['key']} multiply = {m['push'][i]} }}\n")
        o.append("}\n\n")
    for m in MOVEMENTS:
        for ind, factor in m["push"].items():
            k = m["key"]
            o.append(f"oumma_contribution_{k}_{ind} = {{ value = oumma_mv_share_{k} multiply = {factor} }}\n")
    return "".join(o)


def effects():
    o = [HEAD]
    # Mise à jour des mouvements d'un front
    o.append("# scope = front. Parts, chefs et adhésions de l'IA.\noumma_mv_front_update_effect = {\n"
             "\tsave_scope_as = oumma_mv_front\n")
    o.append("\t# L'IA rejoint ou quitte les mouvements\n\tevery_situation_sub_region_participant = {\n\t\tlimit = {\n"
             "\t\t\tis_ai = yes\n\t\t\thighest_held_title_tier >= tier_county\n\t\t\texists = capital_county\n"
             "\t\t\tscope:oumma_mv_front = { situation_sub_region_has_county = prev.capital_county }\n\t\t}\n"
             "\t\tif = {\n\t\t\tlimit = { NOT = { has_variable = oumma_movement } }\n"
             "\t\t\trandom = { chance = 25 oumma_mv_ai_pick_effect = yes }\n\t\t}\n"
             "\t\telse = {\n\t\t\trandom = { chance = 5 remove_variable = oumma_movement }\n\t\t}\n\t}\n")
    o.append("\tset_variable = { name = oumma_mv_total value = oumma_mv_power_total }\n")
    for m in MOVEMENTS:
        k = m["key"]
        o.append(f"\tif = {{\n\t\tlimit = {{ var:oumma_mv_total > 0 }}\n\t\tset_variable = {{ name = oumma_mv_share_{k} value = {{ value = oumma_mv_power_{k} divide = var:oumma_mv_total }} }}\n\t}}\n"
                 f"\telse = {{ set_variable = {{ name = oumma_mv_share_{k} value = 0 }} }}\n")
        o.append(f"\tif = {{\n\t\tlimit = {{\n\t\t\tany_situation_sub_region_participant = {{\n\t\t\t\t{member(k).replace(chr(9)*3, chr(9)*4)}\n\t\t\t}}\n\t\t}}\n"
                 f"\t\tordered_situation_sub_region_participant = {{\n\t\t\tlimit = {{\n\t\t\t\t{member(k).replace(chr(9)*3, chr(9)*4)}\n\t\t\t}}\n"
                 f"\t\t\torder_by = realm_size\n\t\t\tscope:oumma_mv_front = {{ set_variable = {{ name = oumma_leader_{k} value = prev }} }}\n\t\t}}\n\t}}\n"
                 f"\telse_if = {{\n\t\tlimit = {{ exists = var:oumma_leader_{k} }}\n\t\tremove_variable = oumma_leader_{k}\n\t}}\n")
    o.append("}\n\n")
    # Choix de l'IA
    o.append("# scope = personnage IA sans mouvement\noumma_mv_ai_pick_effect = {\n\trandom_list = {\n")
    for m in MOVEMENTS:
        mods = "".join(f"\t\t\tmodifier = {{ {a} }}\n" for a in m["ai"])
        o.append(f"\t\t10 = {{\n\t\t\ttrigger = {{\n\t\t\t\t{m['elig']}\n\t\t\t}}\n{mods}"
                 f"\t\t\tset_variable = {{ name = oumma_movement value = flag:{m['key']} }}\n\t\t}}\n")
    o.append("\t\t5 = {}\n\t}\n}\n\n")
    # Récompenses
    o.append("# scope = front, var:oumma_last_phase = phase qui commence. Les membres du mouvement qui la visait sont récompensés.\n"
             "oumma_mv_phase_rewards_effect = {\n\tsave_scope_as = oumma_mv_front\n")
    for m in MOVEMENTS:
        k = m["key"]
        o.append(f"\tif = {{\n\t\tlimit = {{ var:oumma_last_phase ?= flag:{m['phase']} }}\n"
                 f"\t\tevery_situation_sub_region_participant = {{\n\t\t\tlimit = {{\n\t\t\t\t{member(k).replace(chr(9)*3, chr(9)*4)}\n\t\t\t}}\n"
                 f"\t\t\tadd_character_modifier = {{ modifier = oumma_mv_{k}_victory_modifier years = 15 }}\n\t\t\t{m['reward']}\n"
                 f"\t\t\tif = {{\n\t\t\t\tlimit = {{ is_ai = no }}\n\t\t\t\tsend_interface_toast = {{\n\t\t\t\t\ttitle = oumma_mv_victory_toast_{k}\n"
                 f"\t\t\t\t\tleft_icon = this\n\t\t\t\t}}\n\t\t\t}}\n\t\t}}\n\t}}\n")
    o.append("}\n\n")
    # Mise à jour des indicateurs et conditions de phase
    o.append("# scope = front. Les indicateurs se rapprochent de leur cible ; la stabilité est leur moyenne.\n"
             "oumma_front_indicators_update_effect = {\n")
    for i in IND:
        o.append(f"\tset_variable = {{\n\t\tname = oumma_{i}\n\t\tvalue = {{\n\t\t\tvalue = oumma_front_{i}\n"
                 f"\t\t\tadd = {{\n\t\t\t\tvalue = var:oumma_soc_goal_{i}\n\t\t\t\tsubtract = oumma_front_{i}\n"
                 f"\t\t\t\tmultiply = oumma_indicator_smoothing\n\t\t\t}}\n\t\t\tmin = 0\n\t\t\tmax = 100\n\t\t}}\n\t}}\n")
    o.append("\tset_variable = { name = oumma_stability value = oumma_front_stability_from_indicators }\n")
    for i in IND:
        o.append(f"\tif = {{\n\t\tlimit = {{ exists = var:oumma_bonus_{i} }}\n"
                 f"\t\tif = {{\n\t\t\tlimit = {{ var:oumma_bonus_{i} > 3 }}\n\t\t\tchange_variable = {{ name = oumma_bonus_{i} subtract = 3 }}\n\t\t}}\n"
                 f"\t\telse_if = {{\n\t\t\tlimit = {{ var:oumma_bonus_{i} < -3 }}\n\t\t\tchange_variable = {{ name = oumma_bonus_{i} add = 3 }}\n\t\t}}\n"
                 f"\t\telse = {{ remove_variable = oumma_bonus_{i} }}\n\t}}\n")
    o.append("}\n\n# scope = front. Mise en place des indicateurs (départ, réveil) : directement à leur cible.\n"
             "oumma_front_indicators_init_effect = {\n")
    for i in IND:
        o.append(f"\tset_variable = {{ name = oumma_{i} value = oumma_front_{i}_target }}\n")
    o.append("\tset_variable = { name = oumma_stability value = oumma_front_stability_from_indicators }\n"
             "\tset_variable = { name = oumma_banner_share value = oumma_front_banner_share }\n}\n\n")
    o.append("# scope = front. Chaque phase dont la condition tient gagne des points cette année.\noumma_front_phase_conditions_effect = {\n")
    for p, (code, _, _) in PHASE_RULES.items():
        o.append(f"\tif = {{\n\t\tlimit = {{\n\t\t\t{code}\n\t\t}}\n\t\ttrigger_sub_region_catalyst = oumma_catalyst_cond_{p}\n\t}}\n")
    o.append("}\n\n")
    # Bonus d'action
    o.append("# scope = personnage. Ajoute un bonus à l'indicateur $IND$ du front de sa capitale.\n"
             "oumma_front_bonus_effect = {\n\tsave_scope_as = oumma_bonus_actor\n\tsituation:oumma_situation ?= {\n"
             "\t\tevery_situation_sub_region = {\n\t\t\tlimit = {\n\t\t\t\thas_variable = oumma_awake\n"
             "\t\t\t\tsituation_sub_region_has_county = scope:oumma_bonus_actor.capital_county\n\t\t\t}\n"
             "\t\t\tif = {\n\t\t\t\tlimit = { NOT = { exists = var:oumma_bonus_$IND$ } }\n\t\t\t\tset_variable = { name = oumma_bonus_$IND$ value = 0 }\n\t\t\t}\n"
             "\t\t\tchange_variable = { name = oumma_bonus_$IND$ add = $VALUE$ }\n"
             "\t\t\tclamp_variable = { name = oumma_bonus_$IND$ min = -30 max = 30 }\n\t\t}\n\t}\n}\n")
    return "".join(o)


def catalysts():
    return HEAD + "# Conditions de phase tenues pendant le bilan annuel (indicateurs).\n" + \
        "".join(f"oumma_catalyst_cond_{p} = {{}}\n" for p in PHASE_RULES)


def modifiers():
    o = [HEAD]
    for m in MOVEMENTS:
        o.append(f"oumma_mv_{m['key']}_victory_modifier = {{\n\ticon = prestige_positive\n")
        o.extend(f"\t{k} = {v}\n" for k, v in m["mods"].items())
        o.append("}\n\n")
    return "".join(o)


def events():
    o = [HEAD, "namespace = oumma_mv\n\n# Rejoindre ou quitter un mouvement du front de sa capitale\noumma_mv.0001 = {\n"
         "\ttype = character_event\n\ttitle = oumma_mv.0001.t\n\tdesc = oumma_mv.0001.desc\n\ttheme = diplomacy\n"
         "\tleft_portrait = { character = root animation = thinking }\n"]
    for m in MOVEMENTS:
        k = m["key"]
        o.append(f"\toption = {{\n\t\tname = oumma_mv.0001.{k}\n\t\ttrigger = {{\n\t\t\t{m['elig']}\n"
                 f"\t\t\tNOT = {{ var:oumma_movement ?= flag:{k} }}\n\t\t}}\n"
                 f"\t\tset_variable = {{ name = oumma_movement value = flag:{k} }}\n\t\tcustom_tooltip = oumma_mv.0001.{k}.tt\n\t}}\n")
    o.append("\toption = {\n\t\tname = oumma_mv.0001.leave\n\t\ttrigger = { has_variable = oumma_movement }\n"
             "\t\tremove_variable = oumma_movement\n\t}\n\toption = {\n\t\tname = oumma_mv.0001.stay\n\t}\n}\n")
    return "".join(o)


def decisions():
    o = [HEAD, """oumma_join_movement_decision = {
	picture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
	decision_group_type = oumma
	sort_order = 95
	ai_check_interval = 0
	is_shown = {
		is_ai = no
		highest_held_title_tier >= tier_county
		oumma_character_in_awake_front_trigger = yes
	}
	effect = {
		custom_tooltip = oumma_join_movement_decision_effect_tt
		trigger_event = oumma_mv.0001
	}
	ai_will_do = { base = 0 }
}

"""]
    for i, a in enumerate(ACTIONS):
        bonus = "\n\t\t".join(f"oumma_front_bonus_effect = {{ IND = {k} VALUE = {v} }}" for k, v in a["bonus"].items())
        o.append(f"""oumma_{a['key']}_decision = {{
	picture = {{ reference = "gfx/interface/illustrations/decisions/decision_realm.dds" }}
	decision_group_type = oumma
	sort_order = {90 - i}
	ai_check_interval = 60
	cooldown = {{ years = 5 }}
	is_shown = {{
		oumma_muslim_ruler_trigger = yes
		oumma_character_front_in_phase_trigger = {{ PHASE = oumma_phase_{a['phase']} }}
	}}
	is_valid = {{ {a['valid']} }}
	is_valid_showing_failures_only = {{
		is_imprisoned = no
		is_capable_adult = yes
	}}
	cost = {{ {a['cost']} }}
	effect = {{
		custom_tooltip = oumma_{a['key']}_decision_effect_tt
		hidden_effect = {{
		{bonus}
		}}
		oumma_change_rayonnement_effect = {{ VALUE = 3 }}
	}}
	ai_potential = {{ highest_held_title_tier >= tier_duchy }}
	ai_will_do = {{
		base = 15
		modifier = {{ add = 15 highest_held_title_tier >= tier_kingdom }}
	}}
}}

""")
    return "".join(o)


def guis():
    return HEAD + """# Bouton « Rejoindre un mouvement » de la fenêtre de la situation
oumma_join_movement_sgui = {
	scope = character
	saved_scopes = { oumma_view }
	is_shown = {
		highest_held_title_tier >= tier_county
		oumma_character_in_awake_front_trigger = yes
		exists = capital_county
		exists = scope:oumma_view
		scope:oumma_view = { situation_sub_region_has_county = root.capital_county }
	}
	effect = { trigger_event = oumma_mv.0001 }
}

# Ouverture de la fenêtre : pose les blasons des médaillons s'ils manquent (anciennes sauvegardes)
oumma_refresh_coa_sgui = {
	scope = character
	effect = {
		situation:oumma_situation ?= { oumma_set_front_coa_effect = yes }
	}
}
"""


from gen_situation import ICON as PHASE_ICON

GUI = ROOT / "tools/gen/oumma_gui"
METERS = {
    "cohesion": ("situation_modifier_subject", "blue"),
    "authority": ("situation_modifier_character", "purple"),
    "prosperity": ("situation_modifier_fertility", "green"),
    "pressure": ("situation_modifier_military", "red"),
}
MOVEMENT_COLORS = {"legitimists": "standard", "emirs": "purple", "ghazis": "red",
                   "ulema": "green", "protected": "blue"}


def render_part(name, **fields):
    src = (GUI / (name + ".in")).read_text(encoding="utf-8")
    for key, value in fields.items():
        src = src.replace("@@" + key + "@@", value)
    if "@@" in src:
        raise ValueError("Champ d’interface non résolu dans " + name)
    return src.rstrip()


def window():
    from textwrap import indent as pad
    rows = []
    indent = "\t" * 8
    for i in range(0, len(IND), 2):
        cells = []
        for k in IND[i:i+2]:
            icon, color = METERS[k]
            cells.append(pad(render_part("meter", key=k, icon=icon, color=color), indent+"\t"))
        rows.append(indent + "hbox = {\n" + indent + "\tlayoutpolicy_horizontal = expanding\n"
                    + indent + "\tspacing = 8\n" + "\n".join(cells) + "\n" + indent + "}")
    groups = [render_part("movement", key=m["key"], icon=PHASE_ICON[m["phase"]],
                          color=MOVEMENT_COLORS.get(m["key"], "blue")) for m in MOVEMENTS]
    return "\ufeff" + render_part("window", meters="\n".join(rows).lstrip(), movements=pad("\n".join(groups),indent).lstrip()) + "\n"


def main():
    from gen_oumma_society import generate
    generate()
    files = {
        "mod/common/script_values/oumma_movement_values.txt": values(),
        "mod/common/scripted_effects/oumma_movement_effects.txt": effects(),
        "mod/common/situation/catalysts/oumma_phase_condition_catalysts.txt": catalysts(),
        "mod/common/modifiers/oumma_movement_modifiers.txt": modifiers(),
        "mod/events/oumma_movement_events.txt": events(),
        "mod/common/decisions/oumma_phase_decisions.txt": decisions(),
        "mod/common/scripted_guis/oumma_scripted_guis.txt": guis(),
    }
    files["mod/gui/window_oumma.gui"] = window()
    for p, txt in files.items():
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_text(txt, encoding="utf-8")
    print(len(MOVEMENTS), "mouvements,", len(ACTIONS), "actions ->", len(files), "fichiers")


if __name__ == "__main__":
    main()
