#!/usr/bin/env python3
"""Vues « Dar al-Islam » et « Mes accords » de la fenêtre de l'Oumma.

    python3 tools/gen/v09/gen_politics_view.py

Écrit mod/gui/oumma_politics_view.gui. Les lignes d'accord ont toutes la même forme (portrait, titre,
texte, blason, rupture en deux temps) : seuls changent le titre lu, la clé et les textes. Les conditions
et les effets sont dans common/scripted_guis/oumma_politics_sgui.txt, un script par ligne.
"""

import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "mod", "gui", "oumma_politics_view.gui")

PLAYER = "GuiScope.SetRoot( GetPlayer.MakeScope ).End"
ROW = "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'oumma_row_title', Title.MakeScope ).End"
DAR = "GetTitleByKey( 'h_dar_al_islam' )"
MINE = "GetPlayer.GetPrimaryTitle"


def shown(key, scope=PLAYER):
    return f"GetScriptedGui( 'oumma_politics_{key}' ).IsShown( {scope} )"


def var(title, name):
    return f"{title}.MakeScope.Var( '{name}' )"


def indent(text, depth):
    return "\n".join("\t" * depth + line if line else line for line in text.strip("\n").split("\n"))


# clé, titre affiché, bouton de rupture. Le texte et l'intitulé viennent de OUMMA_POL_<CLÉ> et _DESC,
# la conséquence de la rupture de _END_TT.
OWN_ROWS = (
    ("recognition", var(MINE, "oumma_l01_recognition_partner") + ".Title", True),
    ("recognition_suspended", MINE, False),
    ("investiture", var(MINE, "oumma_l01_recognition_partner") + ".Title", True),
    ("mandate", var(MINE, "oumma_l01_protected_seat") + ".Title", True),
    ("mandate_suspended", var(MINE, "oumma_l01_suspended_seat") + ".Title", False),
    ("sunni", var("GetTitleByKey( 'd_sunni' )", "oumma_l01_protection_partner") + ".Title", True),
    ("sunni_suspended", "GetTitleByKey( 'd_sunni' )", False),
    ("shiite", var("GetTitleByKey( 'd_shiite' )", "oumma_l01_protection_partner") + ".Title", True),
    ("shiite_suspended", "GetTitleByKey( 'd_shiite' )", False),
    ("support", var(MINE, "oumma_l01_support_partner") + ".Title", True),
    ("project", MINE, True),
)
PATHS = ("religious", "diplomatic", "military", "dynastic")


def buttons(key):
    """Rupture en deux temps : le premier clic affiche la conséquence, le second l'exécute."""
    asked = f"GetVariableSystem.HasValue( 'oumma_politics_confirm', '{key}' )"
    return f"""
vbox = {{
	ignoreinvisible = yes
	spacing = 4
	button_standard_small = {{
		name = "oumma_politics_end_{key}"
		visible = "[Not( {asked} )]"
		size = {{ 112 26 }}
		text = "OUMMA_POL_END"
		tooltip = "OUMMA_POL_{key.upper()}_END_TT"
		onclick = "[GetVariableSystem.Set( 'oumma_politics_confirm', '{key}' )]"
	}}
	button_standard_small = {{
		name = "oumma_politics_confirm_{key}"
		visible = "[{asked}]"
		size = {{ 112 26 }}
		text = "OUMMA_POL_CONFIRM"
		tooltip = "OUMMA_POL_{key.upper()}_END_TT"
		onclick = "[GetScriptedGui( 'oumma_politics_{key}' ).Execute( {PLAYER} )]"
		onclick = "[GetVariableSystem.Clear( 'oumma_politics_confirm' )]"
	}}
	button_standard_small = {{
		visible = "[{asked}]"
		size = {{ 112 26 }}
		text = "OUMMA_POL_CANCEL"
		onclick = "[GetVariableSystem.Clear( 'oumma_politics_confirm' )]"
	}}
}}"""


def row_text(key, asked=True):
    """Texte de la ligne, remplacé par la conséquence pendant la confirmation."""
    if not asked:
        return f"""
oumma_politics_row_text = {{ text = "OUMMA_POL_{key.upper()}_DESC" }}"""
    seen = f"GetVariableSystem.HasValue( 'oumma_politics_confirm', '{key}' )"
    return f"""
oumma_politics_row_text = {{ visible = "[Not( {seen} )]" text = "OUMMA_POL_{key.upper()}_DESC" }}
oumma_politics_row_text = {{ visible = "[{seen}]" text = "OUMMA_POL_{key.upper()}_END_TT" default_format = "#high" }}"""


def own_row(key, title, can_end):
    body = f"""
oumma_politics_row = {{
	name = "oumma_politics_row_{key}"
	visible = "[{shown(key)}]"
	datacontext = "[{title}]"
	blockoverride "row_heading" {{ text = "OUMMA_POL_{key.upper()}" }}
	blockoverride "row_text" {{
{indent(row_text(key, can_end), 2)}
	}}
"""
    if can_end:
        body += f"""	blockoverride "row_actions" {{
{indent(buttons(key), 2)}
	}}
"""
    return body + "}"


def title_list(key, source, heading, desc):
    """Une ligne par titre du registre qui remplit encore la condition."""
    return f"""
vbox = {{
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	spacing = 4
	datamodel = "[{source}]"
	item = {{
		oumma_politics_row = {{
			datacontext = "[Scope.Title]"
			visible = "[{shown(key, ROW)}]"
			blockoverride "row_heading" {{ {heading} }}
			blockoverride "row_text" {{ oumma_politics_row_text = {{ {desc} }} }}
		}}
	}}
}}"""


def section(text, visible=None):
    seen = f'\n\tvisible = "[{visible}]"' if visible else ""
    return f"""
hbox = {{{seen}
	layoutpolicy_horizontal = expanding
	margin = {{ 8 3 }}
	background = {{ using = Background_Area_Dark }}
	text_single = {{ text = "{text}" align = left|nobaseline using = Font_Size_Medium default_format = "#high" }}
	expand = {{}}
}}"""


def gauge(label, value, maximum, visible=None, tooltip=None):
    seen = f'\n\tvisible = "[{visible}]"' if visible else ""
    bound = maximum if isinstance(maximum, int) else f'"[{maximum}]"'
    tip = f'\n\ttooltip = "{tooltip}"' if tooltip else ""
    return f"""
hbox = {{{seen}{tip}
	layoutpolicy_horizontal = expanding
	margin = {{ 8 2 }}
	spacing = 10
	text_single = {{ text = "{label}" align = left|nobaseline max_width = 330 }}
	expand = {{}}
	progressbar_standard = {{
		size = {{ 180 16 }}
		min = 0
		max = {bound}
		value = "[{value}]"
	}}
}}"""


def path(key):
    done = var(DAR, f"oumma_dar_used_{key}") + ".IsSet"
    return f"""
hbox = {{
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	margin = {{ 8 1 }}
	spacing = 6
	tooltip = "OUMMA_POL_PATH_{key.upper()}_TT"
	icon = {{ size = {{ 20 20 }} texture = "gfx/interface/icons/symbols/icon_check.dds" alpha = "[Select_float( {done}, '(float)1.0', '(float)0.15' )]" }}
	text_single = {{ visible = "[{done}]" text = "OUMMA_POL_PATH_{key.upper()}" align = left|nobaseline }}
	text_single = {{ visible = "[Not( {done} )]" text = "OUMMA_POL_PATH_{key.upper()}" align = left|nobaseline default_format = "#weak" }}
	expand = {{}}
}}"""


def note(text, visible):
    return f"""
text_multi = {{
	visible = "[{visible}]"
	layoutpolicy_horizontal = expanding
	max_width = 520
	autoresize = yes
	align = left|nobaseline
	text = "{text}"
}}"""


def dar_view():
    founded, project = shown("dar_founded"), shown("dar_project")
    value = "GetPlayer.MakeScope.ScriptValue( '{}' )".format
    seen = "GetPlayer.MakeScope.Var( '{}' ).GetValue".format
    parts = [
        f"""
widget = {{
	name = "oumma_politics_dar_banner"
	layoutpolicy_horizontal = expanding
	size = {{ 0 112 }}
	background = {{ using = Background_Area }}
	background = {{
		texture = "gfx/interface/colors/gold.dds"
		alpha = 0.15
		using = Mask_Rough_Edges
		modify_texture = {{ texture = "gfx/interface/component_masks/patterns/mask_pattern_mena.dds" spriteType = Corneredtiled blend_mode = alphamultiply }}
		modify_texture = {{ texture = "gfx/interface/component_masks/mask_fade_horizontal_right.dds" blend_mode = alphamultiply }}
	}}
	coa_title_big = {{ parentanchor = left|vcenter position = {{ 8 0 }} datacontext = "[{DAR}]" }}
	text_single = {{ position = {{ 122 14 }} max_width = 300 text = "OUMMA_POL_DAR" align = left|nobaseline using = Font_Type_Flavor fontsize = 22 }}
	text_multi = {{ visible = "[{founded}]" position = {{ 122 44 }} size = {{ 310 60 }} align = left|nobaseline datacontext = "[{DAR}.GetHolder]" text = "OUMMA_POL_DAR_RULED" }}
	text_multi = {{ visible = "[Not( {founded} )]" position = {{ 122 44 }} size = {{ 310 60 }} align = left|nobaseline text = "OUMMA_POL_DAR_NONE" }}
	portrait_head_small = {{ parentanchor = right|vcenter position = {{ -10 0 }} visible = "[{founded}]" datacontext = "[{DAR}.GetHolder]" }}
}}""",
        note("OUMMA_POL_DAR_PROCLAIMED", shown("dar_proclaimed")),
        note("OUMMA_POL_DAR_FRACTURED", shown("dar_fractured")),
        note("OUMMA_POL_DAR_HOW", f"Not( Or( {founded}, {project} ) )"),
        section("OUMMA_POL_DAR_PROJECT", project),
        gauge("OUMMA_POL_SUPPORTERS", value("oumma_l01_project_support_value"),
              value("oumma_l02_supporters_needed"), project, "oumma_l02_found_supporters_tt"),
        gauge("OUMMA_POL_COVERED", seen("oumma_politics_covered"), seen("oumma_politics_needed"),
              project, "oumma_l02_found_coverage_tt"),
        section("OUMMA_POL_DAR_STATE", founded),
        gauge("OUMMA_POL_CORES", seen("oumma_politics_cores"), 4, founded, "OUMMA_POL_CORES_TT"),
        gauge("OUMMA_POL_WEIGHT", seen("oumma_politics_weight"), 3, founded, "OUMMA_POL_WEIGHT_TT"),
        gauge("OUMMA_POL_MEMBERS", seen("oumma_politics_members"), value("oumma_l02_members_minimum"),
              founded, "OUMMA_POL_MEMBERS_TT"),
        gauge("OUMMA_POL_STRAIN", var(DAR, "oumma_l02_strain") + ".GetValue", value("oumma_l02_strain_years_max"),
              f"And( {founded}, {var(DAR, 'oumma_l02_strain')}.IsSet )", "OUMMA_POL_STRAIN_TT"),
        note("OUMMA_POL_DAR_NO_FOOTING", shown("dar_no_footing")),
        note("OUMMA_POL_DAR_FRACTURE_LEFT", shown("dar_fracture_left")),
        note("OUMMA_POL_DAR_REFUSALS", shown("dar_refusals")),
        note("OUMMA_POL_DAR_APOSTASY", shown("dar_apostasy")),
        note("OUMMA_POL_DAR_UNCONFIRMED", shown("dar_unconfirmed")),
        section("OUMMA_POL_PATHS", founded),
        f"""
vbox = {{
	visible = "[{founded}]"
	layoutpolicy_horizontal = expanding
{indent("".join(path(p) for p in PATHS), 1)}
}}""",
        section("OUMMA_POL_MY_PLACE", f"Or( {shown('dar_hegemon')}, Or( {shown('member')}, {shown('member_suspended')} ) )"),
        note("OUMMA_POL_HEGEMON_SELF", shown("dar_hegemon")),
        own_row("member", DAR, True),
        own_row("member_suspended", DAR, False),
        section("OUMMA_POL_SIGNATORIES", founded),
        title_list("dar_member_row", f"{DAR}.GetHolder.MakeScope.GetList( 'oumma_l01_dar_member_titles' )",
                   'text = "[Title.GetNameNoTooltip]"',
                   f"""text = "[SelectLocalization( {shown('dar_member_active', ROW)}, 'OUMMA_POL_SIGNATORY_ACTIVE', 'OUMMA_POL_SIGNATORY_SUSPENDED' )]\""""),
        note("OUMMA_POL_SIGNATORIES_NONE", f"And( {founded}, Not( {shown('dar_has_members')} ) )"),
    ]
    return "".join(parts)


def pacts_view():
    parts = [
        note("OUMMA_POL_PACTS_HOW", "GetPlayer.IsValid"),
        "".join(own_row(*r) for r in OWN_ROWS),
        note("OUMMA_POL_PACTS_NONE", f"Not( {shown('has_pact')} )"),
        section("OUMMA_POL_SUPPORT_RECEIVED", shown("has_supporters")),
        title_list("supporter_row", "GetPlayer.MakeScope.GetList( 'oumma_l01_support_titles' )",
                   'text = "[Title.GetNameNoTooltip]"', 'text = "OUMMA_POL_SUPPORTER_DESC"'),
        section("OUMMA_POL_RECOGNITION_RECEIVED", shown("has_recognizers")),
        title_list("recognizer_row", "GetPlayer.MakeScope.GetList( 'oumma_l01_recognition_titles' )",
                   'text = "[Title.GetNameNoTooltip]"', 'text = "OUMMA_POL_RECOGNIZER_DESC"'),
    ]
    return "".join(parts)


def tab(key, label):
    active = ("Not( GetVariableSystem.Exists( 'oumma_politics' ) )" if key == "cycle"
              else f"GetVariableSystem.HasValue( 'oumma_politics', '{key}' )")
    click = ("GetVariableSystem.Clear( 'oumma_politics' )" if key == "cycle"
             else f"GetVariableSystem.Set( 'oumma_politics', '{key}' )")
    visible = f'\n\tvisible = "[{shown("pacts_tab")}]"' if key == "pacts" else ""
    refresh = "" if key == "cycle" else (
        f"\n\tonclick = \"[GetScriptedGui( 'oumma_politics_refresh' ).Execute( {PLAYER} )]\"")
    return f"""
button_tab = {{
	name = "oumma_politics_tab_{key}"{visible}
	layoutpolicy_horizontal = expanding
	down = "[{active}]"
	onclick = "[GetVariableSystem.Clear( 'oumma_politics_confirm' )]"
	onclick = "[{click}]"{refresh}
	blockoverride "tab_label" {{ text = "{label}" }}
}}"""


def view(key, content):
    return f"""
# Le défilement est un enfant : le moteur n'applique pas "scrollbox_content" sur le type lui-même.
type oumma_politics_{key} = vbox {{
	name = "oumma_politics_{key}"
	visible = "[GetVariableSystem.HasValue( 'oumma_politics', '{key}' )]"
	layoutpolicy_horizontal = expanding
	layoutpolicy_vertical = expanding
	scrollbox = {{
		layoutpolicy_horizontal = expanding
		layoutpolicy_vertical = expanding
		blockoverride "scrollbox_content" {{
			vbox = {{
				layoutpolicy_horizontal = expanding
				ignoreinvisible = yes
				margin = {{ 2 6 }}
				spacing = 6
{indent(content, 4)}
			}}
		}}
	}}
}}"""


COMMON = f"""
# Rangée du haut de la fenêtre : le cycle, le Dar, les accords du joueur.
type oumma_politics_tabs = hbox {{
	layoutpolicy_horizontal = expanding
	ignoreinvisible = yes
	spacing = 2
{indent(tab("cycle", "OUMMA_POL_TAB_CYCLE") + tab("dar", "OUMMA_POL_TAB_DAR") + tab("pacts", "OUMMA_POL_TAB_PACTS"), 1)}
}}

type oumma_politics_row_text = text_multi {{
	max_width = 235
	autoresize = yes
	align = left|nobaseline
	using = Font_Size_Small
}}

# Une ligne : titulaire, intitulé, texte, action et blason du titre concerné.
type oumma_politics_row = widget {{
	layoutpolicy_horizontal = expanding
	size = {{ 0 100 }}
	background = {{ using = Background_Area }}
	hbox = {{
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
		margin = {{ 5 4 }}
		spacing = 8
		portrait_head_small = {{ visible = "[Title.HasHolder]" datacontext = "[Title.GetHolder]" }}
		vbox = {{
			layoutpolicy_horizontal = expanding
			layoutpolicy_vertical = expanding
			ignoreinvisible = yes
			hbox = {{
				layoutpolicy_horizontal = expanding
				margin = {{ 5 3 }}
				background = {{ using = Background_Area_Dark }}
				text_single = {{ align = left|nobaseline max_width = 330 fontsize_min = 13 block "row_heading" {{}} }}
				expand = {{}}
			}}
			hbox = {{
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding
				ignoreinvisible = yes
				margin = {{ 5 2 }}
				block "row_text" {{}}
				expand = {{}}
				block "row_actions" {{}}
			}}
		}}
		coa_title_small = {{}}
	}}
}}
"""


def main():
    text = ("# Généré par tools/gen/v09/gen_politics_view.py. Ne pas modifier à la main.\n"
            "types OummaPoliticsView\n{\n"
            + indent(COMMON + view("dar", dar_view()) + "\n" + view("pacts", pacts_view()), 1)
            + "\n}\n")
    with open(OUT, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


if __name__ == "__main__":
    main()
