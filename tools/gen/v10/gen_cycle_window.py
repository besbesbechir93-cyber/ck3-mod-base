"""Fenêtre du cycle unique de l'Oumma : mod/gui/window_oumma.gui et ses textes oumma_cycle_l_<langue>.yml.

    python3 tools/gen/v10/gen_cycle_window.py

Cadre, onglets, blasons et portraits repris de base/game/gui/window_tgp_dynastic_cycle.gui (cycle dynastique).
Tout ce qui parle du cycle lit Situation.GetTopSubRegion (oumma_cycle) ; seul le détail d'une région lit
SituationWindow.GetSelectedSubRegion. Voir docs/dev/CYCLE_CONCEPTION.md.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/gen"))
from fronts import FRONTS  # noqa: E402

VAR = "SituationSubRegion.MakeScope.Var('%s')"
CYCLE = "GetSituation('oumma_situation').GetTopSubRegion"

PHASES = ["fragmentation", "crisis", "renewal", "coexistence", "sultans", "caliphate"]
PHASE_ICON = {
    "caliphate": "struggle_persia_ending_phase_abassid_soup",
    "coexistence": "struggle_iberia_phase_compromise",
    "fragmentation": "struggle_persia_ending_phase_sunder_caliphate",
    "sultans": "struggle_iberia_phase_hostility",
    "crisis": "struggle_persia_phase_unrest",
    "renewal": "struggle_persia_phase_ending_foundation",
}
# Mouvement : phase visée, scène, poussée sur les domaines à plein soutien (oumma_cycle_push_* des script_values)
MOVEMENTS = {
    "legitimists": ("caliphate", "throneroom_east.dds", [("adm", "+10"), ("soc", "+10")]),
    "emirs": ("fragmentation", "councilchamber.dds", [("soc", "-20")]),
    "ghazis": ("sultans", "ep3_military_tent.dds", [("mil", "+15")]),
    "ulema": ("renewal", "mosque.dds", [("kno", "+10"), ("rel", "+10")]),
    "protected": ("coexistence", "market_east.dds", [("eco", "+15")]),
}
DOMAINS = {
    "adm": "gfx/interface/icons/kingdom_crown.dds",
    "mil": "gfx/interface/icons/character_interactions/declare_war_interaction.dds",
    "eco": "gfx/interface/icons/modifiers/county_modifier_prosperity_positive.dds",
    "kno": "gfx/interface/icons/lifestyles/learning_lifestyle.dds",
    "rel": "gfx/interface/icons/modifiers/icon_piety_islam_01.dds",
    "soc": "gfx/interface/icons/currencies/house_unity/harmonious.dds",
}
# Trois actions par phase : décision (clé) ou renvoi vers l'endroit où l'action se fait.
ACTIONS = {
    "fragmentation": [("caliph", "recognize"), ("decision", "oumma_l03_union_truce_decision"), ("dar", "join")],
    "crisis": [("decision", "oumma_l03_call_for_help_decision"), ("decision", "oumma_aid_front_decision"),
               ("info", "ally")],
    "renewal": [("info", "madrasa"), ("decision", "oumma_found_waqf_decision"), ("info", "qadis")],
    "coexistence": [("decision", "oumma_l03_hold_fair_decision"), ("decision", "oumma_dhimma_charter_decision"),
                    ("decision", "oumma_protect_caravans_decision")],
    "sultans": [("decision", "oumma_l03_call_jihad_decision"), ("info", "defend"), ("caliph", "mandate")],
    "caliphate": [("caliph", "support"), ("caliph", "investiture"),
                  ("decision", "oumma_l02_found_dar_decision")],
}
# Une fois le Dar fondé, l'objectif et l'action de fondation de l'ère du Califat changent.
DAR_FOUNDED = "GetScriptedGui( 'oumma_politics_dar_founded' ).IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
STATES = ["expansion", "apogee", "decline", "crisis", "reconstruction"]


def var(name):
    return VAR % name


def is_phase(key):
    return f"EqualTo_string( SituationPhase.GetType.GetKey, 'oumma_phase_{key}' )"


def tab_is(key):
    return f"GetVariableSystem.HasValue( 'oumma_tab', '{key}' )"


def frieze(text, tooltip=""):
    tip = f'tooltip = "{tooltip}"' if tooltip else ""
    return f"""
widget = {{
	size = {{ 496 32 }}
	{tip}
	background = {{ texture = "gfx/interface/oumma/frieze.dds" }}
	text_single = {{ parentanchor = center max_width = 300 using = Font_Type_Flavor fontsize = 19 default_format = "#high" alwaystransparent = yes text = "{text}" }}
}}"""


COA = """
coat_of_arms_icon = {
	parentanchor = center
	size = { 39 39 }
	coat_of_arms = "[Title.GetTitleCoA.GetTexture('(int32)124','(int32)124')]"
	coat_of_arms_slot = "[Title.GetTitleCoA.GetSlot('(int32)124','(int32)124')]"
	coat_of_arms_mask = "gfx/interface/coat_of_arms/title_mask.dds"
	coat_of_arms_offset = "[DefaultCoATitleMaskOffset]"
	coat_of_arms_scale = "[DefaultCoATitleMaskScale]"
}
icon = { parentanchor = center size = { 44 44 } alwaystransparent = yes texture = "gfx/interface/coat_of_arms/title_62.dds" }"""


def bar(value, size="{ 100 12 }", policy="expanding", top="100"):
    return f"""
progressbar_standard = {{
	layoutpolicy_horizontal = {policy}
	size = {size}
	min = 0
	max = {top}
	value = "[{value}]"
	blockoverride "progress_textures" {{
		progresstexture = "gfx/interface/progressbars/progress_standard.dds"
		noprogresstexture = "gfx/interface/progressbars/progress_black.dds"
	}}
}}"""


UNITY = """
### Unité de l'Oumma, lisible depuis tous les onglets
widget = {
	name = "oumma_unity"
	layoutpolicy_horizontal = expanding
	size = { 0 58 }
	background = { texture = "gfx/interface/colors/green.dds" alpha = 0.24 using = Mask_Rough_Edges }
	background = {
		texture = "gfx/interface/colors/gold.dds"
		alpha = 0.15
		using = Mask_Rough_Edges
		modify_texture = { texture = "gfx/interface/component_masks/patterns/mask_pattern_mena.dds" spriteType = Corneredtiled blend_mode = alphamultiply }
		modify_texture = { texture = "gfx/interface/component_masks/mask_fade_horizontal_right.dds" blend_mode = alphamultiply }
	}
	background = { using = Background_Area }
	widget = {
		size = { 50 50 }
		parentanchor = left|vcenter
		position = { 9 0 }
		tooltip = "OUMMA_UNITY_TT"
		using = tooltip_ne
		icon_round_button_base = {}
		icon = { texture = "gfx/interface/progressbars/action_progress_frame.dds" parentanchor = center size = { 50 50 } alwaystransparent = yes }
		icon = { texture = "gfx/interface/icons/situation_types/oumma_situation.dds" parentanchor = center size = { 35 35 } alwaystransparent = yes }
		progresspie = {
			alwaystransparent = yes
			size = { 44 44 }
			parentanchor = center
			texture = "gfx/interface/progressbars/action_progress_thin_gold.dds"
			framesize = { 128 128 }
			frame = 2
			min = 0
			max = 100
			value = "[EmptyScope.ScriptValue('oumma_unity')]"
		}
	}
	text_single = { parentanchor = top|left position = { 69 7 } max_width = 400 text = "OUMMA_UNITY_LABEL" tooltip = "OUMMA_UNITY_TT" align = left|nobaseline using = Font_Type_Flavor fontsize = 20 }
	text_single = { parentanchor = bottom|left position = { 69 -7 } max_width = 400 text = "OUMMA_UI_CALIPH" tooltip = "OUMMA_UI_CALIPH_TT" align = left|nobaseline using = Font_Size_Small }
}"""


def scene():
    states = "".join(f"""
text_single = {{
	parentanchor = bottom|left
	position = {{ 20 -11 }}
	max_width = 235
	visible = "[EqualTo_string( {var('oumma_l04_state')}.GetFlagName, '{s}' )]"
	text = "OUMMA_UI_L04_STATE_{s.upper()}"
	tooltip = "OUMMA_UI_L04_CIV_TT"
	align = left|nobaseline
}}""" for s in STATES)
    return f"""
### Phase commune
widget = {{
	name = "oumma_cycle_area"
	layoutpolicy_horizontal = expanding
	size = {{ 0 150 }}
	scissor = yes
	background = {{ texture = "[SituationPhase.GetType.GetIllustration]" fittype = centercrop using = Mask_Rough_Edges }}
	icon = {{
		texture = "gfx/interface/colors/black.dds" parentanchor = left|vcenter size = {{ 85% 100% }} alwaystransparent = yes alpha = 0.84
		modify_texture = {{ texture = "gfx/interface/component_masks/mask_fade_horizontal_right.dds" blend_mode = alphamultiply }}
	}}
	icon = {{
		texture = "gfx/interface/colors/black.dds" parentanchor = bottom|hcenter size = {{ 100% 56 }} alwaystransparent = yes alpha = 0.93
		modify_texture = {{ texture = "gfx/interface/component_masks/mask_fade_vertical_up.dds" blend_mode = alphamultiply }}
	}}
	widget = {{
		size = {{ 100 100 }}
		parentanchor = top|left
		position = {{ 4 3 }}
		icon = {{ parentanchor = center size = {{ 100 100 }} texture = "gfx/interface/oumma/seal.dds" alwaystransparent = yes }}
		icon = {{ size = {{ 59 59 }} parentanchor = center alwaystransparent = yes texture = "[SituationPhase.GetType.GetIcon]" }}
	}}
	text_single = {{ parentanchor = top|left position = {{ 111 18 }} max_width = 424 text = "[SituationPhase.GetType.GetNameNoTooltip]" align = left|nobaseline using = Font_Type_Flavor fontsize = 25 }}
	text_single = {{ parentanchor = top|left position = {{ 111 54 }} max_width = 424 text = "OUMMA_PERIOD" align = left|nobaseline using = Font_Size_Small }}
	text_single = {{ parentanchor = top|left position = {{ 111 76 }} max_width = 424 text = "SITUATION_CURRENT_PHASE_ENDS" align = left|nobaseline using = Font_Size_Small }}
	{states}
	text_single = {{ parentanchor = bottom|right position = {{ -20 -11 }} max_width = 280 text = "OUMMA_C_HELD" tooltip = "OUMMA_UI_L03_ORDER_TT" align = right|nobaseline }}
}}"""


def tabs():
    out = ""
    for key in ("cycle", "regions", "movements", "causes", "history"):
        out += f"""
button_tab = {{
	name = "oumma_tab_{key}"
	layoutpolicy_horizontal = expanding
	down = "[{tab_is(key)}]"
	onclick = "[GetVariableSystem.Set( 'oumma_tab', '{key}' )]"
	blockoverride "tab_label" {{ text = "OUMMA_TAB_{key.upper()}" max_width = 103 fontsize = 14 }}
}}"""
    return f"""
hbox = {{
	name = "oumma_tabs"
	layoutpolicy_horizontal = expanding
	spacing = 2
	{out}
}}"""


SUCCESSORS = f"""
### Ce qui peut suivre
hbox = {{
	name = "oumma_successors"
	layoutpolicy_horizontal = expanding
	tooltip = "OUMMA_TIDE_TT"
	margin = {{ 10 1 }}
	background = {{ using = Background_Area }}
	expand = {{}}
	hbox = {{
		spacing = 4
		datamodel = "[SituationPhase.GetFuturePhases]"
		item = {{
			widget = {{
				size = {{ 102 85 }}
				icon = {{
					visible = "[ObjectsEqual( SituationWindow.GetSelectedFuturePhaseType().Self, FutureSituationPhase.GetType.Self )]"
					texture = "gfx/interface/colors/gold_darker.dds" size = {{ 96 20 }} parentanchor = bottom|hcenter alpha = 0.52 alwaystransparent = yes
				}}
				text_single = {{ parentanchor = top|hcenter position = {{ 0 44 }} text = "[Localize( Concatenate( 'OUMMA_SHORT_', FutureSituationPhase.GetType.GetKey ) )]" max_width = 100 fontsize = 14 alwaystransparent = yes }}
				button_round = {{
					size = {{ 44 44 }}
					parentanchor = top|hcenter
					tooltip = "OUMMA_FUTURE_PHASE_TT"
					using = tooltip_ne
					down = "[ObjectsEqual( SituationWindow.GetSelectedFuturePhaseType().Self, FutureSituationPhase.GetType.Self )]"
					onclick = "[SituationWindow.ToggleSelectedFuturePhaseType( FutureSituationPhase.GetType.Self )]"
					onclick = "[GetVariableSystem.Set( 'oumma_tab', 'causes' )]"
					icon = {{ texture = "gfx/interface/progressbars/action_progress_frame.dds" parentanchor = center size = {{ 44 44 }} alwaystransparent = yes }}
					icon = {{ texture = "[FutureSituationPhase.GetType.GetIcon]" size = {{ 32 32 }} alwaystransparent = yes parentanchor = center }}
					progresspie = {{
						alwaystransparent = yes
						size = {{ 40 40 }}
						parentanchor = center
						texture = "gfx/interface/progressbars/action_progress_thin_gold.dds"
						framesize = {{ 128 128 }}
						frame = 2
						min = 0
						max = 100
						value = "[FutureSituationPhase.GetRelativeProgressPercent]"
					}}
				}}
				text_single = {{ parentanchor = bottom|hcenter max_width = 98 text = "OUMMA_SHORT_SCORE" align = center|nobaseline using = Font_Size_Small alwaystransparent = yes }}
			}}
		}}
	}}
	expand = {{}}
}}"""


def action_card(title, text, extra="", visible=""):
    vis = f' visible = "[{visible}]"' if visible else ""
    return f"""
widget = {{
	{vis}
	layoutpolicy_horizontal = expanding
	size = {{ 0 62 }}
	background = {{ using = Background_Area }}
	text_single = {{ parentanchor = top|left position = {{ 12 6 }} max_width = 360 text = "{title}" default_format = "#high" align = left|nobaseline }}
	text_multi = {{ parentanchor = top|left position = {{ 12 26 }} size = {{ 370 34 }} max_width = 370 text = "{text}" using = Font_Size_Small align = left|nobaseline }}
	{extra}
}}"""


def small_button(text, clicks, visible="", tooltip=""):
    vis = f' visible = "[{visible}]"' if visible else ""
    tip = f'tooltip = "{tooltip}"' if tooltip else ""
    return f"""
button_standard_small = {{
	parentanchor = right|vcenter
	position = {{ -10 0 }}
	size = {{ 96 30 }}
	{vis}
	{tip}
	text = "{text}"
	{" ".join(f'onclick = "[{c}]"' for c in clicks)}
}}"""


def action(kind, key):
    if kind == "decision":
        shown = "Decision.IsShownForPlayer"
        return f"""
vbox = {{
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	datacontext = "[GetDecisionWithKey( '{key}' )]"
	button_decision_entry = {{
		visible = "[{shown}]"
		layoutpolicy_horizontal = expanding
		onclick = "[OpenGameViewData( 'decision_detail', Decision.Self )]"
	}}
	{action_card(key, f"OUMMA_C_CLOSED_{key}", visible=f"Not( {shown} )")}
}}"""
    button = ""
    if kind == "caliph":
        # Les demandes au calife passent par le menu de son personnage, comme toute interaction de vanilla.
        button = (small_button("OUMMA_C_SEE_CALIPH",
                               ["DefaultOnCharacterClick( GetPlayer.MakeScope.Var('oumma_view_caliph').Char.GetID )"],
                               "GetPlayer.MakeScope.Var('oumma_view_caliph').IsSet"))
    elif kind == "dar":
        button = small_button("OUMMA_C_SEE_DAR", ["GetVariableSystem.Set( 'oumma_politics', 'dar' )"])
    return action_card(f"OUMMA_C_ACT_{key}", f"OUMMA_C_ACT_{key}_desc", button)


def goal_line(text, visible=""):
    vis = f' visible = "[{visible}]"' if visible else ""
    return (f'text_multi = {{{vis} text = "{text}" layoutpolicy_horizontal = expanding max_width = 470 autoresize = yes'
            ' using = Font_Size_Medium align = left|nobaseline }\n')


def cycle_tab():
    phases = ""
    for key in PHASES:
        acts = "".join(action(*a) for a in ACTIONS[key])
        # Âge d'or : années et légitimité attendue, comme l'attente envers l'hégémon chinois.
        golden = ('text_multi = { text = "OUMMA_C_GOLDEN" tooltip = "OUMMA_C_GOLDEN_TT" layoutpolicy_horizontal = expanding'
                  ' max_width = 470 autoresize = yes align = left|nobaseline }') if key in ("caliphate", "coexistence") else ""
        goal = goal_line(f"OUMMA_C_GOAL_{key}")
        if key == "caliphate":
            goal = goal_line("OUMMA_C_GOAL_caliphate", f"Not( {DAR_FOUNDED} )") + goal_line("OUMMA_C_GOAL_caliphate_dar", DAR_FOUNDED)
            acts = "".join(action(*a) for a in ACTIONS[key][:-1])
            acts += f"""
vbox = {{
	visible = "[Not( {DAR_FOUNDED} )]"
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	{action(*ACTIONS[key][-1])}
}}
vbox = {{
	visible = "[{DAR_FOUNDED}]"
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	{action("dar", "strengthen")}
}}"""
        phases += f"""
vbox = {{
	name = "oumma_goal_{key}"
	visible = "[{is_phase(key)}]"
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	spacing = 6
	{frieze("OUMMA_C_GOAL")}
	vbox = {{
		layoutpolicy_horizontal = expanding
		margin = {{ 12 8 }}
		spacing = 5
		background = {{ using = Background_Area }}
		{goal}
		text_multi = {{ text = "OUMMA_C_MEASURE_{key}" layoutpolicy_horizontal = expanding max_width = 470 autoresize = yes align = left|nobaseline }}
		{golden}
		text_multi = {{ text = "OUMMA_C_FAIL_{key}" layoutpolicy_horizontal = expanding max_width = 470 autoresize = yes align = left|nobaseline }}
	}}
	{frieze("OUMMA_C_ACTIONS", "OUMMA_C_ACTIONS_TT")}
	{acts}
}}"""
    return f"""
### ONGLET CYCLE : objectif, trois actions, suite, effets
vbox = {{
	visible = "[{tab_is('cycle')}]"
	using = Animation_Tab_Switch
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	margin = {{ 2 8 }}
	spacing = 8
	{phases}
	{frieze("OUMMA_C_NEXT", "OUMMA_TIDE_TT")}
	{SUCCESSORS}
	{frieze("OUMMA_IN_FORCE")}
	vbox = {{
		datacontext = "[SituationWindow.GetSituation.GetParticipantGroupByCharacter( GetPlayer )]"
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
		margin = {{ 12 6 }}
		background = {{ using = Background_Area }}
		text_multi = {{
			visible = "[SituationParticipantGroup.IsValid]"
			layoutpolicy_horizontal = expanding
			max_width = 470
			autoresize = yes
			using = Font_Size_Small
			align = left|nobaseline
			text = "[SituationPhase.GetType.GetParticipantGroupEffectTooltipBreakdown( SituationParticipantGroup.GetType )]"
		}}
		text_multi = {{ visible = "[Not( SituationParticipantGroup.IsValid )]" text = "OUMMA_C_NOT_IN_CYCLE" layoutpolicy_horizontal = expanding max_width = 470 autoresize = yes default_format = "#weak" }}
	}}
	button_standard = {{
		size = {{ 292 32 }}
		text = "OUMMA_C_ALL_DECISIONS"
		onclick = "[GetVariableSystem.Toggle( 'oumma_all_decisions' )]"
	}}
	vbox = {{
		visible = "[GetVariableSystem.Exists( 'oumma_all_decisions' )]"
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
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
}}"""


def region_row():
    states = "".join(f"""
text_single = {{
	parentanchor = top|left
	position = {{ 66 26 }}
	max_width = 220
	visible = "[EqualTo_string( {var('oumma_l04_state')}.GetFlagName, '{s}' )]"
	text = "OUMMA_UI_L04_STATE_{s.upper()}"
	align = left|nobaseline
	using = Font_Size_Small
	alwaystransparent = yes
}}""" for s in STATES)
    selected = "ObjectsEqual( SituationWindow.GetSelectedSubRegion.Self, SituationSubRegion.Self )"
    return f"""
button_standard = {{
	visible = "[And( {var('oumma_awake')}.IsSet, Not( {var('oumma_is_cycle')}.IsSet ) )]"
	size = {{ 496 76 }}
	down = "[{selected}]"
	onclick = "[SituationWindow.SetSelectedSubRegion( SituationSubRegion.Self )]"
	tooltip = "OUMMA_C_REGION_TT"
	using = tooltip_ws
	icon = {{ parentanchor = left|vcenter size = {{ 3 66 }} texture = "gfx/interface/colors/gold.dds" alwaystransparent = yes visible = "[{selected}]" }}
	widget = {{
		size = {{ 44 44 }}
		parentanchor = left|vcenter
		position = {{ 12 0 }}
		alwaystransparent = yes
		visible = "[{var('oumma_coa')}.IsSet]"
		datacontext = "[{var('oumma_coa')}.Title]"
		{COA}
	}}
	text_single = {{ parentanchor = top|left position = {{ 66 6 }} max_width = 250 text = "[SituationSubRegion.GetNameNoTooltip]" using = Font_Type_Flavor fontsize = 18 align = left|nobaseline alwaystransparent = yes }}
	{states}
	text_single = {{ parentanchor = top|right position = {{ -86 8 }} max_width = 130 text = "OUMMA_C_STABILITY" align = right|nobaseline alwaystransparent = yes }}
	widget = {{
		size = {{ 340 12 }}
		parentanchor = bottom|left
		position = {{ 66 -9 }}
		alwaystransparent = yes
		{bar("SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')", "{ 340 12 }", "fixed")}
	}}
	widget = {{
		size = {{ 64 64 }}
		parentanchor = right|vcenter
		position = {{ -10 0 }}
		visible = "[{var('oumma_guardian')}.IsSet]"
		portrait_head_tiny = {{ parentanchor = center datacontext = "[{var('oumma_guardian')}.Char]" }}
	}}
}}"""


def domain(d, icon):
    v = var("oumma_l04_score_" + d)
    return f"""
vbox = {{
	layoutpolicy_horizontal = expanding
	margin = {{ 8 5 }}
	spacing = 3
	background = {{ using = Background_Area }}
	tooltip = "OUMMA_C_DOM_{d}_TT"
	hbox = {{
		layoutpolicy_horizontal = expanding
		spacing = 5
		icon = {{ size = {{ 24 24 }} texture = "{icon}" }}
		text_single = {{ text = "OUMMA_C_DOM_{d}" max_width = 150 align = left|nobaseline using = Font_Size_Small }}
		expand = {{}}
		text_single = {{ text = "[{v}.GetValue|0]" max_width = 40 default_format = "#high" align = right|nobaseline }}
	}}
	{bar(v + ".GetValue")}
}}"""


def regions_tab():
    doms = list(DOMAINS.items())
    rows = "".join(f"""
hbox = {{
	layoutpolicy_horizontal = expanding
	spacing = 6
	{domain(*doms[i])}
	{domain(*doms[i + 1])}
}}""" for i in (0, 2, 4))
    return f"""
### ONGLET RÉGIONS : la liste, puis le détail de la région choisie (elle est aussi montrée sur la carte)
vbox = {{
	visible = "[{tab_is('regions')}]"
	using = Animation_Tab_Switch
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	margin = {{ 2 8 }}
	spacing = 8
	vbox = {{
		name = "oumma_regions"
		ignoreinvisible = yes
		spacing = 3
		datamodel = "[Situation.GetSubRegions]"
		item = {{
			{region_row()}
		}}
	}}
	vbox = {{
		name = "oumma_region_detail"
		datacontext = "[SituationWindow.GetSelectedSubRegion]"
		visible = "[And( SituationSubRegion.IsValid, Not( {var('oumma_is_cycle')}.IsSet ) )]"
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
		spacing = 6
		{frieze("OUMMA_C_REGION_TITLE")}
		text_multi = {{ text = "[SelectLocalization( {var('oumma_guardian')}.IsSet, 'OUMMA_C_GUARDIAN', 'OUMMA_C_NO_GUARDIAN' )]" tooltip = "OUMMA_C_GUARDIAN_TT" max_width = 470 layoutpolicy_horizontal = expanding autoresize = yes }}
		{rows}
		text_single = {{ visible = "[{var('oumma_l04_tier_adm')}.IsSet]" text = "OUMMA_UI_L04_NEEDS" tooltip = "OUMMA_UI_L04_NEEDS_TT" max_width = 470 using = Font_Size_Small }}
		text_single = {{ visible = "[{var('oumma_l05_links')}.IsSet]" text = "OUMMA_UI_L05_NETWORK" tooltip = "OUMMA_UI_L05_NETWORK_TT" max_width = 470 using = Font_Size_Small }}
	}}
	text_multi = {{
		datacontext = "[SituationWindow.GetSelectedSubRegion]"
		visible = "[{var('oumma_is_cycle')}.IsSet]"
		text = "OUMMA_C_PICK_REGION"
		layoutpolicy_horizontal = expanding
		max_width = 470
		autoresize = yes
		default_format = "#weak"
	}}
}}"""


def mv_button(mv):
    icon = f"gfx/interface/icons/struggle_types/{PHASE_ICON[MOVEMENTS[mv][0]]}.dds"
    down = f"GetVariableSystem.HasValue( 'oumma_bloc', '{mv}' )"
    return f"""
button_tab = {{
	name = "oumma_banner_{mv}"
	layoutpolicy_horizontal = fixed
	size = {{ 98 88 }}
	down = "[{down}]"
	onclick = "[GetVariableSystem.Set( 'oumma_bloc', '{mv}' )]"
	tooltip = "OUMMA_PICK_{mv}"
	using = tooltip_sw
	icon = {{ parentanchor = top|hcenter position = {{ 0 4 }} size = {{ 40 40 }} texture = "gfx/interface/icons/struggle_banners/icon_background_dark.dds" alwaystransparent = yes }}
	icon = {{ parentanchor = top|hcenter position = {{ 0 7 }} size = {{ 34 34 }} texture = "{icon}" alwaystransparent = yes }}
	text_single = {{ parentanchor = top|hcenter position = {{ 0 44 }} text = "OUMMA_FLAG_{mv}" max_width = 94 fontsize = 14 alwaystransparent = yes }}
	text_single = {{ parentanchor = bottom|hcenter position = {{ 0 -4 }} text = "[{var('oumma_mv_share_' + mv)}.GetValue|0%]" max_width = 91 default_format = "#high" alwaystransparent = yes }}
	icon = {{ texture = "gfx/interface/colors/gold.dds" parentanchor = bottom|hcenter size = {{ 92 3 }} visible = "[{down}]" alwaystransparent = yes }}
}}"""


def mv_block(mv):
    phase, scene_file, pushes = MOVEMENTS[mv]
    icon = f"gfx/interface/icons/struggle_types/{PHASE_ICON[phase]}.dds"
    leader = var("oumma_leader_" + mv)
    push = "".join(f"""
widget = {{
	size = {{ 230 44 }}
	tooltip = "OUMMA_INFLUENCE_{mv}"
	background = {{ using = Background_Area }}
	icon = {{ parentanchor = left|vcenter position = {{ 8 0 }} size = {{ 30 30 }} texture = "{DOMAINS[d]}" alwaystransparent = yes }}
	text_single = {{ parentanchor = left|vcenter position = {{ 46 0 }} max_width = 125 text = "OUMMA_C_DOM_{d}" using = Font_Size_Small alwaystransparent = yes }}
	text_single = {{ parentanchor = right|vcenter position = {{ -9 0 }} max_width = 50 text = "OUMMA_C_PUSH_{mv}_{d}" using = Font_Type_Flavor fontsize = 19 alwaystransparent = yes }}
}}""" for d, _ in pushes)
    faces = "".join(f"""
widget = {{ size = {{ 64 64 }} visible = "[{var(f'oumma_soc_delegate_{mv}_{n}')}.IsSet]" portrait_head_tiny = {{ parentanchor = center datacontext = "[{var(f'oumma_soc_delegate_{mv}_{n}')}.Char]" }} }}"""
                    for n in (1, 2, 3))
    member = f"EqualTo_string( GetPlayer.MakeScope.Var('oumma_movement').GetFlagName, '{mv}' )"
    return f"""
vbox = {{
	name = "oumma_bloc_{mv}"
	layoutpolicy_horizontal = expanding
	visible = "[GetVariableSystem.HasValue( 'oumma_bloc', '{mv}' )]"
	spacing = 7
	ignoreinvisible = yes
	using = Animation_Tab_Switch
	widget = {{
		size = {{ 0 126 }}
		layoutpolicy_horizontal = expanding
		scissor = yes
		background = {{ texture = "gfx/interface/illustrations/event_scenes/{scene_file}" fittype = centercrop using = Mask_Rough_Edges }}
		icon = {{
			size = {{ 100% 100% }} texture = "gfx/interface/colors/black.dds" alpha = 0.93 alwaystransparent = yes
			modify_texture = {{ texture = "gfx/interface/component_masks/mask_fade_horizontal_right.dds" blend_mode = alphamultiply }}
		}}
		portrait_head_small = {{ parentanchor = left|vcenter position = {{ 12 0 }} visible = "[{leader}.IsSet]" datacontext = "[{leader}.Char]" }}
		icon = {{ parentanchor = left|vcenter position = {{ 20 0 }} size = {{ 68 68 }} texture = "{icon}" visible = "[Not( {leader}.IsSet )]" alwaystransparent = yes }}
		text_single = {{ parentanchor = top|left position = {{ 112 15 }} text = "OUMMA_UI_NAME_{mv}" using = Font_Type_Flavor fontsize = 22 max_width = 374 }}
		text_single = {{ parentanchor = top|left position = {{ 112 53 }} text = "OUMMA_MV_LEADER_LINE_{mv}" max_width = 374 default_format = "#high" }}
		icon = {{ parentanchor = top|left position = {{ 111 79 }} size = {{ 31 31 }} texture = "{icon}" tooltip = "OUMMA_UI_AIM_{mv}" }}
		text_single = {{ parentanchor = top|left position = {{ 147 85 }} text = "OUMMA_UI_AIM_{mv}" max_width = 328 }}
	}}
	vbox = {{
		background = {{ using = Background_Area }}
		layoutpolicy_horizontal = expanding
		margin = {{ 10 6 }}
		spacing = 4
		tooltip = "OUMMA_C_POWER_TT"
		hbox = {{
			layoutpolicy_horizontal = expanding
			text_single = {{ text = "OUMMA_WEIGHT_{mv}" default_format = "#high" max_width = 240 }}
			expand = {{}}
			text_single = {{ text = "OUMMA_SHIFT_{mv}" tooltip = "OUMMA_SHIFT_TT" max_width = 211 visible = "[{var('oumma_soc_mv_change_' + mv)}.IsSet]" }}
		}}
		{bar(var('oumma_mv_share_' + mv) + ".GetValue", top="1")}
	}}
	text_multi = {{ text = "OUMMA_STORY_{mv}" tooltip = "OUMMA_MV_TT_{mv}" autoresize = yes layoutpolicy_horizontal = expanding max_width = 474 align = center|nobaseline }}
	{frieze("OUMMA_CONTRIBUTION", f"OUMMA_INFLUENCE_{mv}")}
	hbox = {{
		spacing = 10
		{push}
	}}
	hbox = {{
		visible = "[{var(f'oumma_soc_delegate_{mv}_1')}.IsSet]"
		spacing = 12
		ignoreinvisible = yes
		text_single = {{ text = "OUMMA_FACES" max_width = 205 using = Font_Size_Small }}
		{faces}
	}}
	hbox = {{
		layoutpolicy_horizontal = expanding
		spacing = 8
		ignoreinvisible = yes
		text_single = {{ text = "OUMMA_V07_YOU_ARE_MEMBER" default_format = "#positive" max_width = 300 visible = "[{member}]" }}
		text_single = {{ text = "OUMMA_V07_YOU_ARE_NOT_MEMBER" default_format = "#weak" max_width = 300 visible = "[Not( {member} )]" }}
		expand = {{}}
		button_round = {{
			size = {{ 48 48 }}
			tooltip = "OUMMA_V07_MEMBERS_TT"
			onclick = "[GetVariableSystem.Set( 'oumma_members', '{mv}' )]"
			icon_round_button_base = {{}}
			icon_flat_standard_gold = {{ size = {{ 46 46 }} position = {{ 1 0 }} parentanchor = center widgetanchor = center alwaystransparent = yes texture = "gfx/interface/icons/flat_icons/three_people.dds" }}
			text_single = {{ position = {{ 0 2 }} parentanchor = bottom|hcenter default_format = "#glow_color:{{0.1,0.1,0.1,1.0}}" text = "[GetDataModelSize( SituationSubRegion.MakeScope.GetList('oumma_mv_members_{mv}') )|V]" background = {{ margin = {{ 6 4 }} margin_top = -2 using = Background_Area_Dark }} }}
		}}
	}}
}}"""


def movements_tab():
    join = ("GetScriptedGui('oumma_join_movement_sgui').%s( GuiScope.SetRoot( GetPlayer.MakeScope ).End )")
    return f"""
### ONGLET MOUVEMENTS
vbox = {{
	visible = "[{tab_is('movements')}]"
	using = Animation_Tab_Switch
	layoutpolicy_horizontal = expanding
	margin = {{ 2 8 }}
	spacing = 8
	ignoreinvisible = yes
	hbox = {{
		name = "oumma_choices"
		spacing = 2
		{"".join(mv_button(m) for m in MOVEMENTS)}
	}}
	{"".join(mv_block(m) for m in MOVEMENTS)}
	divider_light = {{ layoutpolicy_horizontal = expanding }}
	button_standard = {{
		size = {{ 292 34 }}
		tooltip = "OUMMA_HOME_NOTE"
		text = "OUMMA_WINDOW_JOIN_MOVEMENT"
		visible = "[{join % 'IsShown'}]"
		onclick = "[{join % 'Execute'}]"
	}}
}}"""


CAUSES = f"""
### ONGLET CAUSES : ce qui fait avancer chaque issue
vbox = {{
	visible = "[{tab_is('causes')}]"
	using = Animation_Tab_Switch
	layoutpolicy_horizontal = expanding
	margin = {{ 2 8 }}
	spacing = 8
	ignoreinvisible = yes
	{SUCCESSORS}
	vbox = {{
		layoutpolicy_horizontal = expanding
		datamodel = "[SituationPhase.GetFuturePhases]"
		ignoreinvisible = yes
		item = {{
			vbox = {{
				layoutpolicy_horizontal = expanding
				visible = "[ObjectsEqual( SituationWindow.GetSelectedOrLeadingFuturePhaseType.Self, FutureSituationPhase.GetType.Self )]"
				spacing = 3
				hbox = {{
					layoutpolicy_horizontal = expanding
					margin = {{ 8 2 }}
					spacing = 9
					icon = {{ size = {{ 36 36 }} texture = "[FutureSituationPhase.GetType.GetIcon]" alwaystransparent = yes }}
					text_single = {{ text = "[FutureSituationPhase.GetType.GetNameNoTooltip]" using = Font_Type_Flavor fontsize = 20 max_width = 282 }}
					expand = {{}}
					text_single = {{ text = "OUMMA_SCORE" default_format = "#high" max_width = 144 }}
				}}
				{bar("FutureSituationPhase.GetRelativeProgressPercent", "{ 486 12 }", "fixed")}
			}}
		}}
	}}
	text_multi = {{ text = "OUMMA_C_CAUSES_RULE" autoresize = yes layoutpolicy_horizontal = expanding max_width = 476 using = Font_Size_Small default_format = "#weak" }}
	widget = {{
		size = {{ 498 30 }}
		background = {{ using = Background_Area_Dark }}
		tooltip = "OUMMA_CATALYST_HINT"
		text_single = {{ text = "OUMMA_FACT" parentanchor = left|vcenter position = {{ 12 0 }} max_width = 292 default_format = "#high" }}
		text_single = {{ text = "OUMMA_PTS" parentanchor = right|vcenter position = {{ -93 0 }} max_width = 70 default_format = "#high" }}
		text_single = {{ text = "OUMMA_COUNT" parentanchor = right|vcenter position = {{ -15 0 }} max_width = 70 default_format = "#high" }}
	}}
	text_multi = {{ text = "OUMMA_EMPTY" autoresize = yes layoutpolicy_horizontal = expanding max_width = 486 visible = "[IsDataModelEmpty( SituationWindow.GetCatalystsForSelectedPhase )]" }}
	vbox = {{
		name = "oumma_causes"
		layoutpolicy_horizontal = expanding
		datamodel = "[SituationWindow.GetCatalystsForSelectedPhase]"
		spacing = 3
		item = {{
			widget = {{
				size = {{ 498 40 }}
				background = {{ using = Background_Area }}
				tooltip = "[SituationCatalystEntry.GetCatalystDescription]"
				using = tooltip_ne
				icon = {{ parentanchor = left|vcenter size = {{ 3 34 }} texture = "gfx/interface/colors/gold.dds" visible = "[GreaterThan_int32( SituationPhase.GetNumCompletionsOfCatalystForPhase( SituationWindow.GetSelectedOrLeadingFuturePhaseType, SituationCatalystEntry.GetCatalyst ), '(int32)0' )]" alwaystransparent = yes }}
				text_single = {{ text = "[SituationCatalystEntry.GetCatalyst.GetNameNoTooltip]" parentanchor = left|vcenter position = {{ 10 0 }} max_width = 325 alwaystransparent = yes }}
				text_single = {{ text = "[SituationCatalystEntry.GetPoints|+=]" parentanchor = right|vcenter position = {{ -96 0 }} max_width = 60 alwaystransparent = yes using = Font_Type_Flavor fontsize = 18 }}
				text_single = {{ text = "OUMMA_TIMES" parentanchor = right|vcenter position = {{ -18 0 }} max_width = 58 alwaystransparent = yes }}
			}}
		}}
	}}
}}"""


def history_tab():
    rows = ""
    for n in range(1, 9):
        to = var(f"oumma_soc_to{n}")
        icons = "".join(f"""
icon = {{ parentanchor = center size = {{ 31 31 }} texture = "gfx/interface/icons/struggle_types/{f}.dds" visible = "[EqualTo_string( {to}.GetFlagName, '{k}' )]" alwaystransparent = yes }}"""
                        for k, f in PHASE_ICON.items())
        rows += f"""
widget = {{
	visible = "[{var(f'oumma_soc_year{n}')}.IsSet]"
	layoutpolicy_horizontal = expanding
	size = {{ 0 54 }}
	background = {{ using = Background_Area }}
	text_single = {{ parentanchor = left|vcenter position = {{ 8 0 }} text = "OUMMA_YEAR_{n}" max_width = 55 using = Font_Type_Flavor fontsize = 18 }}
	widget = {{
		size = {{ 42 42 }}
		parentanchor = left|vcenter
		position = {{ 67 0 }}
		icon = {{ parentanchor = center size = {{ 42 42 }} texture = "gfx/interface/progressbars/action_progress_frame.dds" alwaystransparent = yes }}
		{icons}
	}}
	text_single = {{ parentanchor = left|vcenter position = {{ 119 0 }} text = "OUMMA_LOG_{n}" max_width = 371 using = Font_Size_Small tooltip = "OUMMA_LOG_{n}" }}
}}"""
    return f"""
### ONGLET CHRONIQUE : phases passées, puis faits de la phase
vbox = {{
	visible = "[{tab_is('history')}]"
	using = Animation_Tab_Switch
	layoutpolicy_horizontal = expanding
	margin = {{ 2 8 }}
	spacing = 8
	ignoreinvisible = yes
	{frieze("OUMMA_ANNALS")}
	text_single = {{ text = "OUMMA_NO_HISTORY" max_width = 476 visible = "[Not( {var('oumma_soc_year1')}.IsSet )]" default_format = "#weak" }}
	{rows}
	{frieze("OUMMA_RECENT_REGION")}
	text_multi = {{ text = "OUMMA_NO_FACTS" layoutpolicy_horizontal = expanding autoresize = yes max_width = 476 visible = "[IsDataModelEmpty( SituationPhase.GetLatestCatalystHistory )]" }}
	vbox = {{
		name = "oumma_records"
		layoutpolicy_horizontal = expanding
		datamodel = "[SituationPhase.GetLatestCatalystHistory]"
		item = {{
			widget = {{
				size = {{ 498 65 }}
				background = {{ using = Background_Area }}
				icon = {{ parentanchor = left|vcenter position = {{ 33 0 }} size = {{ 2 65 }} texture = "gfx/interface/colors/gold_darker.dds" alpha = 0.6 alwaystransparent = yes }}
				icon = {{ parentanchor = left|vcenter position = {{ 10 0 }} size = {{ 48 48 }} texture = "gfx/interface/progressbars/action_progress_frame.dds" alwaystransparent = yes }}
				icon = {{ parentanchor = left|vcenter position = {{ 16 0 }} size = {{ 36 36 }} texture = "[SituationCatalystHistory.GetPhase.GetIcon]" tooltip = "[SituationCatalystHistory.GetPhase.GetNameNoTooltip]" }}
				text_single = {{ parentanchor = top|left position = {{ 72 7 }} max_width = 355 text = "[SituationCatalystHistory.GetCatalystType.GetNameNoTooltip]" default_format = "#high" tooltip = "[SituationCatalystHistory.GetCatalystType.GetName]" }}
				text_single = {{ parentanchor = bottom|left position = {{ 72 -7 }} max_width = 358 text = "OUMMA_RECORD_AT" using = Font_Size_Small }}
				text_single = {{ parentanchor = right|vcenter position = {{ -14 0 }} max_width = 57 text = "[SituationCatalystHistory.GetValue|+=]" using = Font_Type_Flavor fontsize = 19 }}
			}}
		}}
	}}
}}"""


def big_face(v, title=""):
    lead = 'text_single = { text = "OUMMA_V08_MOVEMENT_LEADER" parentanchor = bottom|hcenter position = { 0 -34 } default_format = "#high" }' if title else ""
    return f"""
widget = {{
	size = {{ 150 150 }}
	visible = "[{var(v)}.IsSet]"
	datacontext = "[{var(v)}.Char]"
	portrait_button = {{
		size = {{ 150 150 }}
		using = portrait_base
		portrait_texture = "[Character.GetPortrait('environment_torso', 'camera_torso', 'idle', PdxGetWidgetScreenSize(PdxGuiWidget.Self))]"
		mask = "gfx/portraits/portrait_mask_torso.dds"
		effectname = "NoHighlight"
	}}
	{lead}
	text_single = {{ parentanchor = bottom|hcenter position = {{ 0 -6 }} text = "OUMMA_V08_TOP_POWER" background = {{ using = Background_Area_Dark margin = {{ 6 0 }} }} }}
}}"""


def members(mv):
    lst = f"SituationSubRegion.MakeScope.GetList('oumma_mv_members_{mv}')"
    return f"""
vbox = {{
	visible = "[GetVariableSystem.HasValue( 'oumma_members', '{mv}' )]"
	layoutpolicy_horizontal = expanding
	layoutpolicy_vertical = expanding
	header_pattern = {{
		layoutpolicy_horizontal = expanding
		blockoverride "header_text" {{ text = "OUMMA_UI_NAME_{mv}" }}
		blockoverride "button_close" {{ onclick = "[GetVariableSystem.Clear( 'oumma_members' )]" }}
	}}
	hbox = {{
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
		spacing = 20
		{big_face('oumma_leader_' + mv, 'chef')}
		{big_face(f'oumma_soc_delegate_{mv}_1')}
		{big_face(f'oumma_soc_delegate_{mv}_2')}
	}}
	hbox = {{
		layoutpolicy_horizontal = expanding
		margin = {{ 15 5 }}
		text_single = {{ text = "OUMMA_V08_MEMBERS_SORT" }}
		expand = {{}}
	}}
	scrollbox = {{
		layoutpolicy_horizontal = expanding
		layoutpolicy_vertical = expanding
		blockoverride "scrollbox_content" {{
			text_single = {{ text = "OUMMA_V07_NO_MEMBERS" visible = "[IsDataModelEmpty( {lst} )]" }}
			fixedgridbox = {{
				addcolumn = 640
				addrow = 94
				datamodel_reuse_widgets = yes
				datamodel = "[{lst}]"
				item = {{ oumma_member_row = {{}} }}
			}}
		}}
	}}
	hbox = {{
		layoutpolicy_horizontal = expanding
		margin = {{ 15 8 }}
		expand = {{}}
		text_single = {{ raw_text = "[GetDataModelSize( {lst} )] [Localize('OUMMA_V08_MEMBERS_CHARS')]" default_format = "#weak" }}
	}}
}}"""


MEMBER_ROW = """
types OummaCycleTypes
{
	type oumma_member_row = widget {
		size = { 640 94 }
		datacontext = "[Scope.Char]"
		hbox = {
			spacing = 6
			vbox = {
				layoutpolicy_vertical = expanding
				margin_top = 4
				portrait_head_small = {}
				expand = {}
			}
			vbox = {
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding
				margin_top = 5
				hbox = {
					layoutpolicy_horizontal = expanding
					margin = { 5 3 }
					background = { using = Background_Area_Dark }
					text_single = { using = Font_Size_Medium align = nobaseline text = "[Character.GetUINameNoTooltip|U]" fontsize_min = 14 max_width = 300 }
					expand = {}
					text_single = {
						align = nobaseline
						margin_right = 8
						text = "[Character.GetOpinionOf( GetPlayer )|=]"
						tooltip = "[Character.GetOpinionBreakdownText( GetPlayer )]"
						visible = "[Not( Character.IsPlayer )]"
					}
					hbox_skills_grid_character_model = {}
				}
				hbox = {
					layoutpolicy_horizontal = expanding
					layoutpolicy_vertical = expanding
					widget = {
						size = { 45 40 }
						coa_house_small = { datacontext = "[Character.GetHouse]" parentanchor = center scale = 0.7 }
					}
					text_multi = {
						max_width = 260
						autoresize = yes
						default_format = "#weak"
						text = "[Character.GetRelationToString( GetPlayer )]"
						visible = "[Character.HasRelationTo( GetPlayer )]"
					}
					expand = {}
					text_single = { align = nobaseline margin_right = 10 text = "OUMMA_V08_MEMBER_POWER" tooltip = "[Character.MakeScope.GetScriptValueDesc( 'oumma_v08_mv_power' )]" }
					button_round = {
						size = { 36 36 }
						tooltip = "DYNASTIC_CYCLE_WINDOW_PARTICIPANT_INTERACTIONS_BUTTON_TOOLTIP"
						onclick = "[DefaultOnCharacterClick( Character.GetID )]"
						button_icon = { alwaystransparent = yes parentanchor = center size = { 26 26 } texture = "gfx/interface/icons/flat_icons/character_interactions.dds" }
					}
				}
			}
		}
	}
}"""

SGUI = "[GetScriptedGui( '%s' ).Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"


def window():
    return f"""
window = {{
	name = "window_oumma"
	widgetid = "window_oumma"
	datacontext = "[SituationWindow.GetSituation]"
	datacontext = "[Situation.GetTopSubRegion]"
	datacontext = "[Situation.GetTopCurrentPhase]"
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
		on_start = "[GetVariableSystem.Set( 'oumma_bloc', 'legitimists' )]"
		on_start = "[GetVariableSystem.Set( 'oumma_tab', 'cycle' )]"
		on_start = "[GetVariableSystem.Clear( 'oumma_politics' )]"
		on_start = "[GetVariableSystem.Clear( 'oumma_politics_confirm' )]"
		on_start = "[GetVariableSystem.Clear( 'oumma_members' )]"
	}}
	state = {{
		name = _show
		using = Animation_FadeIn_Quick
		using = Sound_WindowShow_Standard
		using = Window_Position_MainTab
		on_start = "[SetMapMode( 'situation' )]"
		on_start = "{SGUI % 'oumma_refresh_coa_sgui'}"
		on_start = "{SGUI % 'oumma_politics_refresh'}"
		on_start = "[SituationWindow.SetSelectedSubRegion( {CYCLE}.Self )]"
	}}
	state = {{
		name = _hide
		using = Animation_FadeOut_Quick
		using = Sound_WindowHide_Standard
		using = Window_Position_MainTab_Hide
		on_start = "[GetVariableSystem.Clear( 'oumma_members' )]"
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
				ignoreinvisible = yes
				layoutpolicy_vertical = expanding
				layoutpolicy_horizontal = expanding
				spacing = 4
				header_pattern = {{
					layoutpolicy_horizontal = expanding
					blockoverride "header_text" {{ text = "[Situation.GetNameNoTooltip]" }}
					blockoverride "button_back" {{ onclick = "[OpenGameView( 'situations' )]" }}
					blockoverride "button_close" {{ onclick = "[SituationWindow.Close]" }}
				}}
				{UNITY}
				oumma_politics_tabs = {{}}
				oumma_politics_dar = {{}}
				oumma_politics_pacts = {{}}
				vbox = {{
					name = "oumma_cycle_view"
					visible = "[Not( GetVariableSystem.Exists( 'oumma_politics' ) )]"
					ignoreinvisible = yes
					layoutpolicy_horizontal = expanding
					layoutpolicy_vertical = expanding
					{scene()}
					{tabs()}
					scrollbox = {{
						name = "oumma_tab_contents"
						layoutpolicy_horizontal = expanding
						layoutpolicy_vertical = expanding
						blockoverride "scrollbox_content" {{
							layoutpolicy_horizontal = expanding
							ignoreinvisible = yes
							{cycle_tab()}
							{regions_tab()}
							{movements_tab()}
							{CAUSES}
							{history_tab()}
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
		blockoverride "header_text" {{ text = "[SituationWindow.GetParticipationWindowHeader]" }}
	}}
	# Membres d'un mouvement : même cadre que dynastic_cycle_participant_groups de vanilla
	window = {{
		name = "oumma_members_window"
		visible = "[GetVariableSystem.Exists( 'oumma_members' )]"
		widgetanchor = right
		position = {{ 30 100 }}
		size = {{ 740 82% }}
		layer = middle
		movable = yes
		using = Window_Background
		using = Window_Decoration_Spike
		using = Window_Size_CharacterList
		state = {{ name = _show using = Animation_FadeIn_Quick }}
		state = {{ name = _hide using = Animation_FadeOut_Quick }}
		vbox = {{
			using = Window_Margins
			ignoreinvisible = yes
			{"".join(members(m) for m in MOVEMENTS)}
		}}
	}}
}}"""


def tidy(text):
    """Réindente selon les accolades (hors chaînes et commentaires) et retire les lignes vides."""
    out, depth = [], 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        code, quoted = "", False
        for c in line:
            if c == '"':
                quoted = not quoted
            elif c == "#" and not quoted:
                break
            elif not quoted:
                code += c
        lead = len(code) - len(code.lstrip("}"))
        out.append("\t" * (depth - lead) + line)
        depth += code.count("{") - code.count("}")
    assert depth == 0, f"accolades : {depth}"
    return "\n".join(out) + "\n"


def loc():
    from cycle_texts import TEXTS  # noqa: PLC0415
    for lang, i in (("french", 0), ("english", 1)):
        rows = {k: v[i] for k, v in TEXTS.items()}
        for f in FRONTS:
            name, desc = (f["fr"], f["dfr"]) if i == 0 else (f["en"], f["den"])
            base = f"oumma_situation_sub_region_oumma_front_{f['key']}"
            rows[base] = name
            rows[base + "_desc"] = desc
            rows[f"oumma_sit.0100.{f['key']}"] = f"Aider la région : {name}" if i == 0 else f"Aid the region: {name}"
        for mv, (_, _, pushes) in MOVEMENTS.items():
            for d, val in pushes:
                rows[f"OUMMA_C_PUSH_{mv}_{d}"] = f"#{'P' if val[0] == '+' else 'N'} {val.replace('-', '−')}#!"
        body = "".join(f' {k}:0 "{v}"\n' for k, v in sorted(rows.items()))
        (ROOT / f"mod/localization/{lang}/oumma_cycle_l_{lang}.yml").write_text(
            f"\ufeffl_{lang}:\n # Généré par tools/gen/v10/gen_cycle_window.py (textes : tools/gen/v10/cycle_texts.py)\n{body}",
            encoding="utf-8", newline="\n")


def main():
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    head = "\ufeff# Généré par tools/gen/v10/gen_cycle_window.py. Ne pas modifier à la main.\n"
    (ROOT / "mod/gui/window_oumma.gui").write_text(head + tidy(window() + MEMBER_ROW), encoding="utf-8", newline="\n")
    loc()


if __name__ == "__main__":
    main()
