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
    return (f"var:oumma_movement ?= flag:{m}\n\t\t\texists = capital_county\n"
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
                 f"\t\t\tadd = {{\n\t\t\t\tvalue = oumma_front_{i}_target\n\t\t\t\tsubtract = oumma_front_{i}\n"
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
	is_shown = {
		highest_held_title_tier >= tier_county
		oumma_character_in_awake_front_trigger = yes
	}
	effect = { trigger_event = oumma_mv.0001 }
}
"""


def vanilla_details():
    """Bloc « sous-région choisie » de la fenêtre de situation du jeu (phase actuelle et future, effets, catalyseurs)."""
    src = (ROOT / "base/game/gui/window_situation.gui").read_text(encoding="utf-8-sig").split("\n")
    body = "\n".join(src[105:718])  # lignes 106 à 718 : les deux vbox et l'expand de fin
    return "\n".join("\t\t\t\t" + line if line.strip() else line for line in body.split("\n"))


from gen_situation import ICON as PHASE_ICON  # le mouvement porte l'icône de la phase qu'il vise
IND_ICON = {"cohesion": "situation_modifier_subject", "authority": "situation_modifier_character",
            "prosperity": "situation_modifier_fertility", "pressure": "situation_modifier_military"}
IND_BAR = {"cohesion": "progress_blue", "authority": "progress_blue", "prosperity": "progress_blue", "pressure": "progress_red"}
IND_RING = {"cohesion": "blue", "authority": "blue", "prosperity": "blue", "pressure": "red"}
MV_ICON = {"legitimists": "situation_modifier_character", "emirs": "situation_modifier_subject",
           "ghazis": "situation_modifier_military", "ulema": "situation_modifier_faith", "protected": "situation_modifier_diplomacy"}
TABS = [("front", "OUMMA_TAB_FRONT", "dynastic_cycle"), ("movements", "OUMMA_TAB_MOVEMENTS", "group_power"),
        ("details", "OUMMA_TAB_DETAILS", "history")]
SIT_ICON = "gfx/interface/icons/situations"


def ring_button(t, icon, value, ring, tooltip, size=48):
    """Bouton rond du jeu (fond d'activité, cadre, icône bleue, anneau de progression), comme la légitimité du cycle dynastique."""
    return f"""
{t}button_normal = {{
{t}	size = {{ {size} {size} }}
{t}	tooltip = "{tooltip}"
{t}	using = tooltip_ne
{t}	icon = {{
{t}		texture = "gfx/interface/icons/activity_phases/button_activity_base.dds"
{t}		size = {{ 100% 100% }}
{t}	}}
{t}	icon = {{
{t}		texture = "gfx/interface/progressbars/action_progress_frame.dds"
{t}		size = {{ 100% 100% }}
{t}	}}
{t}	icon = {{
{t}		parentanchor = center
{t}		size = {{ {size - 14} {size - 14} }}
{t}		texture = "{icon}"
{t}	}}
{t}	progresspie = {{
{t}		size = {{ {size - 6} {size - 6} }}
{t}		parentanchor = center
{t}		texture = "gfx/interface/progressbars/action_progress_thin_{ring}.dds"
{t}		framesize = {{ 128 128 }}
{t}		frame = 2
{t}		min = 0
{t}		max = 100
{t}		value = "{value}"
{t}	}}
{t}}}"""


def window():
    T8 = "\t" * 8
    ind_rows = """
								hbox = {
									layoutpolicy_horizontal = expanding
									margin_top = 6
									expand = {}""" + "".join(f"""
									vbox = {{
										spacing = 4
										minimumsize = {{ 100 0 }}
										tooltip = "OUMMA_IND_TT_{k}"
										text_single = {{
											text = "[SituationSubRegion.MakeScope.Var('oumma_{k}').GetValue|0]"
											using = Font_Type_Flavor
											fontsize = 22
											align = center|nobaseline
										}}
										widget = {{
											size = {{ 26 120 }}
											tooltip = "OUMMA_IND_TT_{k}"
											icon = {{
												size = {{ 100% 100% }}
												texture = "gfx/interface/progressbars/progress_black.dds"
											}}
											progressbar_standard = {{
												size = {{ 20 114 }}
												parentanchor = center
												direction = vertical
												progresstexture = "gfx/interface/progressbars/{IND_BAR[k]}.dds"
												noprogresstexture = "gfx/interface/progressbars/progress_black.dds"
												min = 0
												max = 100
												value = "[SituationSubRegion.MakeScope.Var('oumma_{k}').GetValue]"
											}}
										}}
{ring_button(chr(9) * 10, f"{SIT_ICON}/{IND_ICON[k]}.dds", f"[SituationSubRegion.MakeScope.Var('oumma_{k}').GetValue]", IND_RING[k], f"OUMMA_IND_TT_{k}", 52)}
										text_single = {{
											text = "OUMMA_IND_NAME_{k}"
											default_format = "#high"
											align = center|nobaseline
										}}
									}}""" for k, *_ in INDICATORS) + """
									expand = {}
								}"""
    mv_rows = "".join(f"""
							hbox = {{
								layoutpolicy_horizontal = expanding
								spacing = 10
								tooltip = "OUMMA_MV_TT_{m['key']}"
								widget = {{
									size = {{ 56 56 }}
									portrait_head_tiny = {{
										parentanchor = center
										visible = "[SituationSubRegion.MakeScope.Var('oumma_leader_{m['key']}').IsSet]"
										datacontext = "[SituationSubRegion.MakeScope.Var('oumma_leader_{m['key']}').Char]"
									}}
									icon = {{
										visible = "[Not( SituationSubRegion.MakeScope.Var('oumma_leader_{m['key']}').IsSet )]"
										size = {{ 48 48 }}
										parentanchor = center
										texture = "{PHASE_ICON[m['phase']]}"
									}}
								}}
								vbox = {{
									layoutpolicy_horizontal = expanding
									spacing = 2
									text_single = {{
										layoutpolicy_horizontal = expanding
										text = "OUMMA_MV_ROW_{m['key']}"
										default_format = "#high"
										align = nobaseline
									}}
									text_single = {{
										layoutpolicy_horizontal = expanding
										text = "OUMMA_MV_LEADER_LINE_{m['key']}"
										default_format = "#weak"
										align = nobaseline
									}}
									progressbar_standard = {{
										layoutpolicy_horizontal = expanding
										size = {{ 300 8 }}
										max = 1
										value = "[SituationSubRegion.MakeScope.Var('oumma_mv_share_{m['key']}').GetValue]"
										progresstexture = "gfx/interface/progressbars/progress_blue.dds"
									}}
								}}
							}}""" for m in MOVEMENTS)
    tabs = "".join(f"""
					button_tab = {{
						name = "oumma_tab_{k}"
						down = "[GetVariableSystem.HasValue( 'oumma_tab', '{k}' )]"
						onclick = "[GetVariableSystem.Set( 'oumma_tab', '{k}' )]"
						alwaystransparent = "[GetVariableSystem.HasValue( 'oumma_tab', '{k}' )]"
						blockoverride "tab_label"
						{{
							text = "{lbl}"
							max_width = 160
						}}
						blockoverride "icon_visible" {{}}
						blockoverride "tab_icon"
						{{
							texture = "gfx/interface/icons/flat_icons/{ico}.dds"
							down = "[GetVariableSystem.HasValue( 'oumma_tab', '{k}' )]"
						}}
					}}""" for k, lbl, ico in TABS)
    return f"""\ufeff# FICHIER GÉNÉRÉ par tools/gen/gen_movements.py : ne pas modifier à la main.
# Le Destin de l'Oumma : fenêtre de la situation (window = situation, gui_window_name = window_oumma).
# Sur le modèle du cycle dynastique : une seule ligne pour l'Unité, la liste des fronts, puis pour le front choisi
# une zone illustrée (phase actuelle et boutons ronds des phases suivantes avec anneau de progression),
# et trois onglets : Front (indicateurs, actions), Mouvements, Détails (vue du jeu de base).
# Icônes : uniquement les icônes bleues des situations du jeu. La carte des fronts s'allume à l'ouverture.
window = {{
	name = "window_oumma"
	widgetid = "window_oumma"
	datacontext = "[SituationWindow.GetSituation]"
	datacontext = "[GetVariableSystem]"
	datacontext = "[GetPlayer]"
	parentanchor = top|right
	layer = windows_layer
	movable = no
	allow_outside = yes

	using = Window_Size_MainTab

	state = {{
		name = on_create
		trigger_on_create = yes
		on_start = "[GetVariableSystem.Set( 'oumma_tab', 'front' )]"
	}}

	state = {{
		name = _show
		using = Animation_FadeIn_Quick
		using = Sound_WindowShow_Standard
		using = Window_Position_MainTab
		on_start = "[SetMapMode( 'situation' )]"
	}}

	state = {{
		name = _hide
		using = Animation_FadeOut_Quick
		using = Sound_WindowHide_Standard
		using = Window_Position_MainTab_Hide
		on_start = "[SetMapMode( 'realms' )]"
	}}

	margin_widget = {{
		size = {{ 100% 100% }}
		margin_top = 32
		margin_bottom = 25
		margin_right = 13

		widget = {{
			size = {{ 100% 100% }}

			vbox = {{
				using = Window_Margins
				layoutpolicy_vertical = expanding
				layoutpolicy_horizontal = expanding
				spacing = 6

				header_pattern = {{
					layoutpolicy_horizontal = expanding
					blockoverride "header_text"
					{{
						text = "[Situation.GetNameNoTooltip]"
					}}
					blockoverride "button_back"
					{{
						onclick = "[OpenGameView( 'situations' )]"
					}}
					blockoverride "button_close"
					{{
						onclick = "[SituationWindow.Close]"
					}}
				}}

				### UNITÉ DE L'OUMMA : une ligne, comme la légitimité du cycle dynastique ###
				hbox = {{
					name = "oumma_unity"
					layoutpolicy_horizontal = expanding
					margin = {{ 15 4 }}
					spacing = 10
{ring_button(chr(9) * 5, "gfx/interface/icons/situation_types/oumma_situation.dds", "[EmptyScope.ScriptValue('oumma_unity')]", "gold", "OUMMA_UNITY_TT")}
					vbox = {{
						layoutpolicy_horizontal = expanding
						text_single = {{
							layoutpolicy_horizontal = expanding
							text = "OUMMA_UNITY_LABEL"
							default_format = "#high"
							align = nobaseline
						}}
						text_single = {{
							layoutpolicy_horizontal = expanding
							text = "OUMMA_BANNER_LINE"
							max_width = 470
							align = nobaseline
						}}
					}}
				}}

				### FRONTS ÉVEILLÉS : bandeau de médaillons qui défile, s'adapte au nombre de fronts ###
				scrollarea = {{
					name = "oumma_fronts"
					layoutpolicy_horizontal = expanding
					minimumsize = {{ 0 128 }}
					scrollbarpolicy_vertical = always_off
					scrollbarpolicy_horizontal = as_needed
					scrollbar_horizontal = {{
						using = Scrollbar_Horizontal
					}}
					scrollwidget = {{
						hbox = {{
							spacing = 4
							margin = {{ 4 2 }}
							ignoreinvisible = yes
							datamodel = "[Situation.GetSubRegions]"
							item = {{
								button_tab = {{
									visible = "[SituationSubRegion.MakeScope.Var('oumma_awake').IsSet]"
									size = {{ 92 116 }}
									down = "[ObjectsEqual( SituationWindow.GetSelectedSubRegion.Self, SituationSubRegion.Self )]"
									onclick = "[SituationWindow.SetSelectedSubRegion( SituationSubRegion.Self )]"
									tooltip = "OUMMA_WINDOW_FRONT_TT"
									using = tooltip_se
									icon = {{
										size = {{ 56 56 }}
										parentanchor = top|hcenter
										position = {{ 0 8 }}
										texture = "[SituationSubRegion.GetCurrentPhase.GetType.GetIcon]"
									}}
									text_multi = {{
										parentanchor = top|hcenter
										position = {{ 0 66 }}
										size = {{ 86 30 }}
										max_width = 86
										text = "[SituationSubRegion.GetNameNoTooltip]"
										using = Font_Size_Small
										align = center|nobaseline
									}}
									text_single = {{
										parentanchor = bottom|hcenter
										position = {{ 0 -4 }}
										text = "OUMMA_FRONT_TILE_STABILITY"
										using = Font_Size_Small
										align = center|nobaseline
									}}
								}}
							}}
						}}
					}}
				}}

				### FRONT CHOISI ###
				vbox = {{
					name = "oumma_selected_front"
					layoutpolicy_horizontal = expanding
					layoutpolicy_vertical = expanding
					datacontext = "[SituationWindow.GetSelectedSubRegion]"
					datacontext = "[SituationSubRegion.GetCurrentPhase]"
					visible = "[SituationSubRegion.IsValid]"

					### ZONE ILLUSTRÉE : phase actuelle et évolution du cycle ###
					widget = {{
						name = "oumma_cycle_area"
						layoutpolicy_horizontal = expanding
						size = {{ 0 268 }}
						scissor = yes

						background = {{
							texture = "[SituationPhase.GetType.GetIllustration]"
							fittype = centercrop
							alpha = 0.55
							using = Mask_Rough_Edges
							modify_texture = {{
								texture = "gfx/interface/colors/blue.dds"
								blend_mode = normal
								alpha = 0.5
							}}
						}}

						vbox = {{
							size = {{ 100% 100% }}
							margin = {{ 10 8 }}
							margin_bottom = 18
							spacing = 4

							text_single = {{
								text = "OUMMA_SELECTED_FRONT_TITLE"
								using = Font_Type_Flavor
								fontsize = 24
								align = center|nobaseline
								max_width = 520
							}}
							text_single = {{
								text = "OUMMA_WINDOW_FRONT_STATE"
								align = center|nobaseline
								max_width = 520
							}}

							### PHASE ACTUELLE ###
							widget = {{
								size = {{ 88 88 }}
								tooltip = "[SituationPhase.GetType.GetDesc]"
								using = tooltip_ne
								icon_round_button_base = {{}}
								icon = {{
									parentanchor = center
									size = {{ 100% 100% }}
									texture = "gfx/interface/progressbars/action_progress_frame.dds"
								}}
								icon = {{
									parentanchor = center
									size = {{ 72 72 }}
									texture = "[SituationPhase.GetType.GetIcon]"
								}}
							}}
							text_single = {{
								text = "OUMMA_SELECTED_FRONT_PHASE"
								default_format = "#high"
								align = center|nobaseline
							}}

							expand = {{}}

							### PHASES SUIVANTES : boutons ronds avec anneau de progression ###
							hbox = {{
								spacing = 8
								tooltip = "OUMMA_WINDOW_PHASE_RULES_TT"
								datamodel = "[SituationPhase.GetFuturePhases]"
								item = {{
									button_normal = {{
										size = {{ 60 60 }}
										tooltip = "OUMMA_FUTURE_PHASE_TT"
										using = tooltip_ne
										icon_round_button_base = {{}}
										icon = {{
											parentanchor = center
											size = {{ 100% 100% }}
											texture = "gfx/interface/progressbars/action_progress_frame.dds"
											alpha = 0.5
										}}
										progresspie = {{
											size = {{ 52 52 }}
											parentanchor = center
											texture = "gfx/interface/progressbars/action_progress_thin_gold.dds"
											framesize = {{ 128 128 }}
											frame = 2
											min = 0
											max = 100
											value = "[FutureSituationPhase.GetRelativeProgressPercent]"
										}}
										icon = {{
											parentanchor = center
											size = {{ 44 44 }}
											texture = "[FutureSituationPhase.GetType.GetIcon]"
										}}
									}}
								}}
							}}
						}}

						icon = {{
							texture = "gfx/interface/colors/black.dds"
							size = {{ 100% 24 }}
							parentanchor = bottom|hcenter
							alpha = 0.6
							modify_texture = {{
								texture = "gfx/interface/component_masks/mask_fade_vertical_up.dds"
								blend_mode = alphamultiply
							}}
						}}
					}}

					divider_light = {{
						layoutpolicy_horizontal = expanding
					}}

					widget = {{ size = {{ 0 4 }} }}

					hbox = {{
						name = "oumma_tabs"
						layoutpolicy_horizontal = expanding
{tabs}
					}}

					scrollbox = {{
						name = "oumma_tab_contents"
						layoutpolicy_horizontal = expanding
						layoutpolicy_vertical = expanding
						blockoverride "scrollbox_content"
						{{
							layoutpolicy_horizontal = expanding

							### ONGLET FRONT : indicateurs puis actions ###
							vbox = {{
								visible = "[GetVariableSystem.HasValue( 'oumma_tab', 'front' )]"
								using = Animation_Tab_Switch
								layoutpolicy_horizontal = expanding
								margin = {{ 10 8 }}
								spacing = 8
{ind_rows}
								divider_light = {{
									layoutpolicy_horizontal = expanding
								}}
								vbox = {{
									layoutpolicy_horizontal = expanding
									spacing = 2
									datamodel = "[SituationWindow.GetSituationDecisions]"
									item = {{
										button_decision_entry = {{
											visible = "[Decision.IsShownForPlayer]"
											layoutpolicy_horizontal = expanding
											onclick = "[SituationWindow.OnDecisionClick( Decision.Self )]"
										}}
									}}
								}}
							}}

							### ONGLET MOUVEMENTS ###
							vbox = {{
								visible = "[GetVariableSystem.HasValue( 'oumma_tab', 'movements' )]"
								using = Animation_Tab_Switch
								layoutpolicy_horizontal = expanding
								margin = {{ 10 8 }}
								spacing = 8
{mv_rows}
								button_standard = {{
									size = {{ 260 34 }}
									text = "OUMMA_WINDOW_JOIN_MOVEMENT"
									visible = "[GetScriptedGui('oumma_join_movement_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"
									onclick = "[GetScriptedGui('oumma_join_movement_sgui').Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"
								}}
							}}

							### ONGLET PHASE : phase en cours, effets par groupe, phases suivantes ###
							vbox = {{
								visible = "[GetVariableSystem.HasValue( 'oumma_tab', 'details' )]"
								using = Animation_Tab_Switch
								layoutpolicy_horizontal = expanding
								margin = {{ 10 8 }}
								spacing = 8

								hbox = {{
									layoutpolicy_horizontal = expanding
									spacing = 12
									widget = {{
										size = {{ 84 84 }}
										icon_round_button_base = {{}}
										icon = {{
											parentanchor = center
											size = {{ 100% 100% }}
											texture = "gfx/interface/progressbars/action_progress_frame.dds"
										}}
										icon = {{
											parentanchor = center
											size = {{ 68 68 }}
											texture = "[SituationPhase.GetType.GetIcon]"
										}}
									}}
									vbox = {{
										layoutpolicy_horizontal = expanding
										spacing = 2
										text_single = {{
											layoutpolicy_horizontal = expanding
											text = "[SituationPhase.GetType.GetNameNoTooltip]"
											using = Font_Type_Flavor
											fontsize = 22
											align = nobaseline
										}}
										text_single = {{
											layoutpolicy_horizontal = expanding
											text = "SITUATION_CURRENT_PHASE_ENDS"
											default_format = "#weak"
											align = nobaseline
										}}
									}}
								}}
								text_multi = {{
									layoutpolicy_horizontal = expanding
									autoresize = yes
									max_width = 500
									text = "[SituationPhase.GetType.GetDesc]"
								}}

								divider_light = {{ layoutpolicy_horizontal = expanding }}

								vbox = {{
									layoutpolicy_horizontal = expanding
									datacontext = "[SituationPhase.GetType]"
									spacing = 6
									text_single = {{
										layoutpolicy_horizontal = expanding
										text = "SITUATION_PHASE_TYPE_MODIFIERS_LABEL"
										default_format = "#bold;italic"
										align = nobaseline
									}}
									fixedgridbox = {{
										layoutpolicy_horizontal = expanding
										addcolumn = 56
										addrow = 48
										setitemsizefromcell = yes
										datamodel_wrap = 9
										flipdirection = yes
										datamodel = "[SituationPhaseType.GetModifierNamedSets]"
										item = {{
											icon_situation_phase_effect_item = {{}}
										}}
									}}
								}}

								divider_light = {{ layoutpolicy_horizontal = expanding }}

								text_single = {{
									layoutpolicy_horizontal = expanding
									text = "OUMMA_NEXT_PHASES"
									default_format = "#bold;italic"
									align = nobaseline
								}}
								vbox = {{
									layoutpolicy_horizontal = expanding
									spacing = 6
									datamodel = "[SituationPhase.GetFuturePhases]"
									item = {{
										hbox = {{
											layoutpolicy_horizontal = expanding
											spacing = 10
											tooltip = "OUMMA_FUTURE_PHASE_TT"
											using = tooltip_ne
											widget = {{
												size = {{ 52 52 }}
												icon_round_button_base = {{}}
												progresspie = {{
													size = {{ 46 46 }}
													parentanchor = center
													texture = "gfx/interface/progressbars/action_progress_thin_gold.dds"
													framesize = {{ 128 128 }}
													frame = 2
													min = 0
													max = 100
													value = "[FutureSituationPhase.GetRelativeProgressPercent]"
												}}
												icon = {{
													parentanchor = center
													size = {{ 40 40 }}
													texture = "[FutureSituationPhase.GetType.GetIcon]"
												}}
											}}
											vbox = {{
												layoutpolicy_horizontal = expanding
												text_single = {{
													layoutpolicy_horizontal = expanding
													text = "OUMMA_FUTURE_PHASE_ROW"
													align = nobaseline
												}}
												progressbar_standard = {{
													layoutpolicy_horizontal = expanding
													size = {{ 300 8 }}
													value = "[FutureSituationPhase.GetRelativeProgressPercent]"
													progresstexture = "gfx/interface/progressbars/progress_gold.dds"
												}}
											}}
										}}
									}}
								}}
							}}
						}}
					}}
				}}
			}}
		}}
	}}

	window_situation_participant_groups = {{
		datacontext = "[SituationWindow.AccessParticipantCharacterList]"
		datacontext = "[SituationParticipantCharacterList.AccessCharacterList]"
		visible = "[SituationParticipantCharacterList.IsVisible]"
		datacontext = "[SituationWindow.GetSelectedSubRegion]"
		blockoverride "header_text"
		{{
			text = "[SituationWindow.GetParticipationWindowHeader]"
		}}
	}}
}}
"""


def main():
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
