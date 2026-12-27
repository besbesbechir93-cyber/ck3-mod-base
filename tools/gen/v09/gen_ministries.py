#!/usr/bin/env python3
"""Les neuf ministères du Dar, calqués sur le ministère céleste du jeu de base.

    python3 tools/gen/v09/gen_ministries.py

Chaque ministère est un titre de charge et un siège au conseil du calife. Cinq reprennent un siège
vanilla (copies de 00_council_positions.txt et de window_council.gui), quatre ont le leur. Le script écrit
aussi les tâches, les blasons et les effets qui énumèrent les ministères. À relancer à chaque mise à jour
du jeu : il s'arrête si un point d'accroche a bougé.
"""

import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MARK = "# Le Destin de l'Oumma"
SCENES = "gfx/interface/illustrations/event_scenes/"

# charge, siège au conseil, compétence, décor, blason (fond, meuble, émail)
MINISTRIES = (
    ("vizier", "councillor_chancellor", "diplomacy", "fp3_throneroom", ("green", "ce_mena_chalice_penbox", "yellow")),
    ("barid", "councillor_spymaster", "intrigue", "ep3_city_gate", ("black", "ce_horse_statant", "white")),
    ("amir", "oumma_minister_amir", "martial", "ep3_military_tent", ("red", "ce_swords_crossed", "yellow")),
    ("provinces", "oumma_minister_provinces", "diplomacy", "bp1_courtyard_mena", ("blue", "ce_tower", "white")),
    ("command", "councillor_marshal", "martial", "armory", ("red", "ce_mena_double_bow", "white")),
    ("kharaj", "councillor_steward", "stewardship", "market_east", ("yellow", "ce_three_bezants", "green")),
    ("justice", "oumma_minister_justice", "learning", "bp2_university_mena", ("white", "ce_scales", "green")),
    ("worship", "councillor_court_chaplain", "learning", "ep2_holysite_mena", ("green", "ce_mena_lamp", "white")),
    ("works", "oumma_minister_works", "stewardship", "gdp_artisans_street_mena", ("white", "ce_smith_hammer", "blue")),
)
OWN = [m for m in MINISTRIES if m[1].startswith("oumma_")]
VANILLA = [m for m in MINISTRIES if not m[1].startswith("oumma_")]

SCALE = {
    "diplomacy": ("chancellor", "monthly_diplomacy_lifestyle_xp_gain_mult"),
    "stewardship": ("steward", "monthly_stewardship_lifestyle_xp_gain_mult"),
    "martial": ("marshal", "monthly_martial_lifestyle_xp_gain_mult"),
    "learning": ("court_chaplain", "monthly_learning_lifestyle_xp_gain_mult"),
}
# Tâche du siège : (icône vanilla, animation du portrait, effets par point de compétence)
TASKS = {
    "amir": ("task_lead_troops", "marshal", ("men_at_arms_recruitment_cost = -0.005", "army_maintenance_mult = -0.005")),
    "provinces": ("task_manage_talent", "chancellor", ("vassal_opinion = 0.25", "monthly_control_change_when_below_baseline_add = 0.01")),
    "justice": ("task_justify_rule", "page_flipping", ("legitimacy_gain_mult = 0.005", "tyranny_loss_mult = 0.01")),
    "works": ("task_great_project", "steward", ("build_gold_cost = -0.003", "great_project_build_speed = -0.01")),
}


def base(path):
    with open(os.path.join(ROOT, "base", "game", path), encoding="utf-8-sig", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(path, text):
    out = os.path.join(ROOT, "mod", path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


def put(text, anchor, new):
    if text.count(anchor) != 1:
        raise SystemExit(f"Point d'accroche trouvé {text.count(anchor)} fois au lieu d'une :\n{anchor}")
    return text.replace(anchor, new)


def vanilla_positions():
    t = base("common/council_positions/00_council_positions.txt")
    for office, position, *_ in VANILLA:
        block = re.search(rf"^{position} = \{{\n.*?^\}}\n", t, re.M | re.S).group(0)
        new = put(
            block,
            "\tname = {\n\t\tfirst_valid = {\n",
            "\tname = {\n\t\tfirst_valid = {\n"
            f"\t\t\t{MARK}\n"
            "\t\t\ttriggered_desc = {\n"
            "\t\t\t\ttrigger = { oumma_caliphal_has_ministries_trigger = yes }\n"
            f"\t\t\t\tdesc = oumma_minister_{office}\n"
            "\t\t\t}\n",
        )
        new = put(
            new,
            "\tvalid_character = {\n",
            "\tvalid_character = {\n"
            f"\t\t{MARK}\n"
            f"\t\toumma_caliphal_council_seat_trigger = {{ OFFICE = {office} }}\n",
        )
        new, n = re.subn(
            rf"(\t\tgot_minister_position_effect = \{{[^\n]*MINISTER_POSITION = {position} \}}\n)",
            rf"\1\t\t{MARK}\n\t\toumma_caliphal_seated_minister_effect = {{ OFFICE = {office} }}\n",
            new,
        )
        if n != 1:
            raise SystemExit(f"{position} : entrée en charge introuvable")
        new = put(
            new,
            "\t\tfired_minister_position_effect = yes\n",
            "\t\tfired_minister_position_effect = yes\n"
            f"\t\t{MARK}\n"
            f"\t\toumma_caliphal_unseated_minister_effect = {{ OFFICE = {office} }}\n",
        )
        t = t.replace(block, new)
    write("common/council_positions/00_council_positions.txt", t)


def own_positions():
    out = ["# Écrit par tools/gen/v09/gen_ministries.py.\n"]
    for office, position, skill, *_ in OWN:
        prefix, xp = SCALE[skill]
        reform = "justice" if office == "justice" else "separation"
        out.append(f"""{position} = {{
	skill = {skill}

	name = {position}

	tooltip = {position}_desc

	valid_position = {{
		oumma_caliphal_has_ministries_trigger = yes
		oumma_caliphal_{reform}_active_trigger = yes
	}}

	modifier = {{
		name = {position}_modifier
		{xp} = 0.05
		scale = council_scaled_by_liege_tier
	}}

	modifier = {{
		name = {position}_modifier
		monthly_prestige = 1
		scale = council_scaled_monthly_income
	}}

	modifier = {{
		name = {position}_modifier
		monthly_influence = 1
		scale = council_scaled_admin_value
	}}

	council_owner_modifier = {{
		name = learn_on_the_job_modifier
		{skill} = 1
		scale = {prefix}_learn_on_the_job_scale
	}}

	council_owner_modifier = {{
		name = reliable_house_modifier
		{skill} = 1
		scale = {prefix}_reliable_house_scale
	}}

	valid_character = {{
		exists = root.liege_or_court_owner
		oumma_caliphal_council_seat_trigger = {{ OFFICE = {office} }}
	}}

	on_get_position = {{
		got_council_position_effect = yes
		oumma_caliphal_seated_minister_effect = {{ OFFICE = {office} }}
	}}

	on_fired_from_position = {{
		oumma_caliphal_unseated_minister_effect = {{ OFFICE = {office} }}
		fired_from_council_position_effect = yes
	}}

	portrait_animation = {TASKS[office][1]}

	barbershop_data = {{
		position = {{ 918.0 172.0 }}
		click_to_front = no
	}}
}}
""")
    write("common/council_positions/oumma_ministry_positions.txt", "\n".join(out))


def tasks():
    out = ["# Écrit par tools/gen/v09/gen_ministries.py.\n"]
    for office, position, skill, *_ in OWN:
        icon, _, effects = TASKS[office]
        lines = "\n".join("\t\t" + e for e in effects)
        out.append(f"""oumma_task_{office} = {{
	default_task = yes
	position = {position}
	skill = {skill}
	task_type = task_type_general
	task_progress = task_progress_infinite

	asset = {{
		icon = "gfx/interface/icons/council_task_types/{icon}.dds"
		background = "gfx/interface/buttons/button_round_bg.dds"
		frame = "gfx/interface/buttons/button_round_frame.dds"
		glow = "gfx/particles/halo.dds"
	}}

	effect_desc = oumma_task_{office}_effect_desc

	council_owner_modifier = {{
		name = oumma_task_{office}
{lines}
		scale = {skill}
	}}

	ai_will_do = {{ value = 1 }}
}}
""")
    write("common/council_tasks/oumma_ministry_tasks.txt", "\n".join(out))


def arms():
    out = ["# Écrit par tools/gen/v09/gen_ministries.py.\n"]
    for office, _, _, _, (field, charge, colour) in MINISTRIES:
        texture = f"gfx/coat_of_arms/colored_emblems/{charge}.dds"
        if not os.path.exists(os.path.join(ROOT, "base", "game", texture)):
            raise SystemExit(f"meuble absent du jeu : {charge}")
        out.append(f"""oumma_ministry_{office} = {{
	pattern = "pattern_solid.dds"
	color1 = "{field}"
	color2 = "{colour}"
	colored_emblem = {{
		texture = "ce_star_ibadi.dds"
		color1 = "{colour}"
		color2 = "{colour}"
		instance = {{ scale = {{ 1.1 1.1 }} }}
	}}
	colored_emblem = {{
		texture = "ce_star_ibadi.dds"
		color1 = "{field}"
		color2 = "{field}"
		instance = {{ scale = {{ 0.98 0.98 }} }}
	}}
	colored_emblem = {{
		texture = "{charge}.dds"
		color1 = "{colour}"
		color2 = "{colour}"
		instance = {{ scale = {{ 0.6 0.6 }} }}
	}}
}}
""")
    write("common/coat_of_arms/coat_of_arms/oumma_ministries.txt", "\n".join(out))


def dispatch():
    out = [
        "# Écrit par tools/gen/v09/gen_ministries.py.\n",
        "# Portée : le calife. Les titres suivent la réforme, puis chaque ministre prend son siège.",
        "oumma_caliphal_fill_ministries_effect = {",
    ]
    for office, position, skill, *_ in MINISTRIES:
        call = f"oumma_caliphal_fill_ministry_effect = {{ OFFICE = {office} POSITION = {position} SCORE = {skill} }}"
        if office == "justice":
            out += ["\tif = {", "\t\tlimit = { oumma_caliphal_justice_active_trigger = yes }", f"\t\t{call}", "\t}"]
        else:
            out.append("\t" + call)
    out += [
        "}",
        "",
        "# Portée : le titre d'un ministère, une fois son transfert réglé.",
        "oumma_caliphal_seat_title_holder_effect = {",
    ]
    for i, (office, position, *_) in enumerate(MINISTRIES):
        out += [
            "\tif = {" if i == 0 else "\telse_if = {",
            f"\t\tlimit = {{ var:oumma_caliphal_office_career = flag:{office} }}",
            f"\t\toumma_caliphal_seat_minister_effect = {{ POSITION = {position} }}",
            "\t}",
        ]
    out += [
        "}",
        "",
        "# Portée : le titre d'une charge, d'un ministère ou d'un ressort. Attend scope:oumma_office_grantee.",
        "oumma_caliphal_grant_office_title_effect = {",
        "\tsave_scope_as = oumma_granted_office",
    ]
    for i, (office, *_) in enumerate(MINISTRIES):
        out += [
            "\tif = {" if i == 0 else "\telse_if = {",
            f"\t\tlimit = {{ var:oumma_caliphal_office_career = flag:{office} }}",
            "\t\tvar:oumma_caliphal_territory = {",
            f"\t\t\toumma_caliphal_grant_office_effect = {{ OFFICE = {office} NOMINEE = scope:oumma_office_grantee "
            "REASON = flag:direct_choice AUTHORITY = title:h_dar_al_islam.holder TRACE = caliphal_office_granted }",
            "\t\t}",
            "\t}",
        ]
    out += [
        "\tif = {",
        "\t\tlimit = { scope:oumma_granted_office.var:oumma_caliphal_territory = title:h_dar_al_islam }",
        "\t\tscope:oumma_granted_office = { oumma_caliphal_seat_title_holder_effect = yes }",
        "\t}",
    ]
    out.append("}")
    write("common/scripted_effects/oumma_caliphal_ministries_dispatch_effects.txt", "\n".join(out) + "\n")


def council_window():
    t = base("gui/window_council.gui")
    t = put(
        t,
        "\t\tvbox_council_layout_ministry = {}\n",
        f"\t\tvbox_council_layout_ministry = {{}}\n\t\t{MARK}\n\t\toumma_council_layout_ministries = {{}}\n",
    )
    old = "Nor3( HasAccessToMinistry( CouncilWindow.GetCharacter ), IsPatrician( CouncilWindow.GetCharacter ), CouncilOwnerNomadic )"
    t = put(t, old, f"And( Not( OummaCaliphalMinistries( CouncilWindow.GetCharacter ) ), {old} )")
    write("gui/window_council.gui", t)

    def seat(position, scene):
        if not os.path.exists(os.path.join(ROOT, "base", "game", SCENES, scene + ".dds")):
            raise SystemExit(f"décor absent du jeu : {scene}")
        return f"""					widget_councillor_item = {{
						layoutpolicy_horizontal = expanding
						layoutpolicy_vertical = expanding
						datacontext = "[CouncilWindow.GetCouncillor('{position}')]"
						datacontext = "[GuiCouncilPosition.GetActiveCouncilTask]"
						datacontext = "[ActiveCouncilTask.GetPositionType]"
						datacontext = "[ActiveCouncilTask.GetCouncillor]"
						size = {{ -1 290 }}

						background = {{
							texture = "{SCENES}{scene}.dds"
							fittype = centercrop
							using = Mask_Rough_Edges
							alpha = 0.7
						}}

						background = {{
							texture = "gfx/interface/component_masks/mask_vignette.dds"
							color = {{ 0.15 0.15 0.15 1 }}
							alpha = 0.3
						}}
					}}
"""

    def header(key):
        return f"""				hbox = {{
					layoutpolicy_horizontal = expanding
					margin_top = 1
					margin_bottom = 8

					header_text = {{
						blockoverride "header_text" {{
							text = "{key}"
						}}
					}}
				}}
"""

    def row(seats):
        return (
            "\t\t\t\thbox = {\n\t\t\t\t\tlayoutpolicy_horizontal = expanding\n\t\t\t\t\tlayoutpolicy_vertical = expanding\n"
            "\t\t\t\t\tmargin = { 10 0 }\n\t\t\t\t\tmargin_bottom = 5\n\t\t\t\t\tspacing = 5\n\n"
            + "\n".join(seat(m[1], m[3]) for m in seats)
            + "\t\t\t\t}\n"
        )

    body = [header("oumma_council_departments")]
    body.append(
        "\t\t\t\tvbox = {\n\t\t\t\t\tlayoutpolicy_horizontal = expanding\n\t\t\t\t\tlayoutpolicy_vertical = expanding\n"
        "\t\t\t\t\tmargin = { 10 0 }\n\t\t\t\t\tspacing = 5\n\n"
        + "\n".join(seat(m[1], m[3]) for m in MINISTRIES[:3])
        + "\t\t\t\t}\n"
    )
    body.append("\t\t\t\twidget = {\n\t\t\t\t\tsize = { 0 15 }\n\t\t\t\t}\n")
    body.append(header("oumma_council_ministries"))
    body += [row(MINISTRIES[i : i + 2]) for i in (3, 5, 7)]
    # Le conseil céleste n'a pas de siège pour l'épouse ; celui du calife garde le sien.
    body.append(
        "\t\t\t\thbox = {\n\t\t\t\t\tlayoutpolicy_horizontal = expanding\n\t\t\t\t\tlayoutpolicy_vertical = expanding\n"
        "\t\t\t\t\tmargin = { 10 0 }\n\t\t\t\t\tspacing = 5\n\n"
        "\t\t\t\t\twidget_councillor_vizier = {}\n"
        "\t\t\t\t\twidget_spouse_councillor_item = {\n\t\t\t\t\t\tvisible = \"[Not( CouncilOwnerHasVizier )]\"\n\t\t\t\t\t}\n"
        "\t\t\t\t}\n"
    )
    write(
        "gui/oumma_council_ministries.gui",
        "# Écrit par tools/gen/v09/gen_ministries.py, d'après vbox_council_layout_ministry.\n"
        "types OummaCouncilMinistries\n{\n"
        "\ttype oumma_council_layout_ministries = vbox {\n"
        "\t\tvisible = \"[OummaCaliphalMinistries( CouncilWindow.GetCharacter )]\"\n"
        "\t\tlayoutpolicy_horizontal = expanding\n\t\tlayoutpolicy_vertical = expanding\n\n"
        "\t\tscrollbox = {\n\t\t\tlayoutpolicy_horizontal = expanding\n\t\t\tlayoutpolicy_vertical = expanding\n\n"
        "\t\t\tblockoverride \"scrollbox_margins\" {\n\t\t\t\tmargin = { 5 10 }\n\t\t\t\tmargin_bottom = 5\n\t\t\t}\n\n"
        "\t\t\tblockoverride \"scrollbox_content\" {\n"
        "\t\t\t\tlayoutpolicy_horizontal = expanding\n\t\t\t\tlayoutpolicy_vertical = expanding\n\n"
        + "\n".join(body)
        + "\n\t\t\t\tblockoverride \"scrollbox_expand\" {\n\t\t\t\t\texpand = {}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n",
    )


def councillor_names():
    t = base("common/customizable_localization/00_councillor_custom_loc.txt")
    head = "CouncilPosition = {\n\ttype = character\n\n"
    texts = [f"\t{MARK}\n"]
    for office, position, *_ in MINISTRIES:
        liege = "" if position.startswith("oumma_") else "\t\t\tliege ?= { oumma_caliphal_has_ministries_trigger = yes }\n"
        texts.append(
            f"\ttext = {{\n\t\ttrigger = {{\n\t\t\thas_council_position = {position}\n{liege}\t\t}}\n"
            f"\t\tlocalization_key = oumma_minister_{office}\n\t}}\n"
        )
    t = put(t, head, head + "".join(texts) + "\n")
    write("common/customizable_localization/00_councillor_custom_loc.txt", t)


def flavorization():
    """Un ministre porte le nom de son siège, pas celui d'un empereur."""
    out = ["# Écrit par tools/gen/v09/gen_ministries.py.\n"]
    for office, position, *_ in MINISTRIES:
        for gender in ("male", "female"):
            out.append(f"""oumma_minister_{office}_{gender} = {{
	type = character
	gender = {gender}
	priority = 500
	flavourization_rules = {{
		top_liege = no
		only_holder = yes
		spouse_takes_title = no
	}}
	council_position = {position}
	title_laws = {{ oumma_caliphal_office_succession_law }}
}}
""")
    write("common/flavorization/oumma_ministers.txt", "\n".join(out))


def main():
    vanilla_positions()
    own_positions()
    tasks()
    arms()
    dispatch()
    council_window()
    councillor_names()
    flavorization()


if __name__ == "__main__":
    main()
