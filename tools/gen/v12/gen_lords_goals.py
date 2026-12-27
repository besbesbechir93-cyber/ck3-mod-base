"""Récit « Le dessein » (0.16.0) : un but pour les comtes et les ducs musulmans, dans le Dar et hors du Dar.

Cinq desseins au choix, dans la liste d'options native des décisions (decision_option_list_controller) :
le gouvernorat héréditaire, la ville, la justice, la maison d'en face, la route des caravanes.
Deux jauges : l'avancement et l'ombrage (ce que le suzerain et les voisins en pensent). Chaque étape demande un état
réel du jeu (or, prospérité, contrôle, opinion, armée), vérifié par une décision qui montre ce qui manque.

L'IA n'évalue rien chaque jour (E-121) : un tirage par an, au plus un vassal.

    python3 tools/gen/v12/gen_lords_goals.py
"""
from story_lib import beat, cycle, decision, ind, log, mods_file, pool, pulse, write_loc
from lords_common import AT, GOALS, KEY, NS, S
import lords_goal_events

E = lambda n: f"{NS}.{n:04d}"  # noqa: E731


def scripts():
    first = [
        ("var:phase >= 4", "oumma_goal_war_watch_effect = yes\n"),
        ("var:envy >= 70\nNOT = { has_variable = envy_quiet }",
         "set_variable = { name = envy_quiet value = yes years = 4 }\nstory_owner = { trigger_event = { on_action = oumma_goal_envy_events } }\n"),
        ("var:beats >= 34", f"story_owner = {{ trigger_event = {E(72)} }}\n"),
    ]
    first += [(f"has_variable = goal_{g}", beat(f"oumma_goal_{g}_events")) for g in GOALS]
    fig = cycle(S, KEY, "story_icon_palace_politics", "bp1_courtyard_mena", [("work", 10), ("envy", 10)], ("helper", "rival"), "",
                f"""if = {{
	limit = {{
		var:phase < 4
		story_owner.player_heir ?= {{
			is_alive = yes
			oumma_goal_lord_trigger = yes
			NOT = {{ any_owned_story = {{ story_type = {KEY} }} }}
		}}
	}}
	make_story_owner = story_owner.player_heir
	change_variable = {{ name = work add = -10 }}
	clamp_variable = {{ name = work min = 5 max = 100 }}
	set_variable = {{ name = envy value = 10 }}
	story_owner = {{ trigger_event = {{ id = {E(70)} days = 25 }} }}
}}
else = {{ end_story = yes }}
""", "oumma_goal_upkeep_effect = yes\n", [pulse("150 270", first)])
    helper = {"governor": (41, 0, "education_stewardship_3"), "city": (38, 0, "education_learning_3"), "justice": (57, 0, "education_learning_4"),
              "house": (63, 100, "education_intrigue_2"), "road": (45, 0, "education_stewardship_4")}
    chain = ""
    for i, g in enumerate(GOALS):
        age, fem, edu = helper[g]
        chain += (("else_if" if i else "if") + f" = {{\n\tlimit = {{ scope:{NS}_{g} = yes }}\n"
                  f"\tcustom_tooltip = oumma_goal_start_{g}_tt\n\toumma_goal_start_effect = {{ GOAL = {g} AGE = {age} FEMALE = {fem} EDUCATION = {edu} }}\n}}\n")
    ai = "".join(f"\t\t{w} = {{\n\t\t\tmodifier = {{ factor = 3 {t} }}\n\t\t\toumma_goal_start_effect = {{ GOAL = {g} AGE = {helper[g][0]} FEMALE = {helper[g][1]} EDUCATION = {helper[g][2]} }}\n\t\t}}\n"
                 for g, w, t in (("city", 30, "has_trait = generous"), ("justice", 25, "has_trait = just"), ("road", 20, "has_trait = greedy")))
    ai += ("\t\t25 = {\n\t\t\ttrigger = { oumma_goal_has_liege_trigger = yes }\n\t\t\tmodifier = { factor = 3 has_trait = ambitious }\n"
           "\t\t\toumma_goal_start_effect = { GOAL = governor AGE = 41 FEMALE = 0 EDUCATION = education_stewardship_3 }\n\t\t}\n"
           "\t\t20 = {\n\t\t\ttrigger = { oumma_goal_has_rival_trigger = yes }\n\t\t\tmodifier = { factor = 3 has_trait = vengeful }\n"
           "\t\t\toumma_goal_start_effect = { GOAL = house AGE = 63 FEMALE = 100 EDUCATION = education_intrigue_2 }\n\t\t}\n")
    ends = "".join(f"""
# scope = seigneur. L'étape suivante du dessein « {g} ».
oumma_goal_{g}_step_effect = {{
	if = {{
		limit = {{ scope:story.var:phase = 1 }}
		trigger_event = {E(b + 81)}
	}}
	else_if = {{
		limit = {{ scope:story.var:phase = 2 }}
		trigger_event = {E(b + 82)}
	}}
	else = {{ trigger_event = {E(b + 83)} }}
}}
""" for g, b in GOALS.items())
    S.put("common/scripted_effects/oumma_goal_effects.txt", fig + f"""
# scope = seigneur. GOAL, puis AGE, FEMALE et EDUCATION du compagnon.
oumma_goal_start_effect = {{
	save_scope_as = lord
	hidden_effect = {{
		create_story = {{
			type = {KEY}
			save_scope_as = story
		}}
		scope:story ?= {{
			set_variable = {{ name = goal_$GOAL$ value = yes }}
			set_variable = {{ name = target_level value = scope:lord.capital_county.prosperity_level }}
			change_variable = {{ name = target_level add = 1 }}
		}}
		if = {{
			limit = {{ scope:story ?= {{ has_variable = goal_house }} }}
			oumma_goal_pick_stake_effect = yes
		}}
		create_character = {{
			employer = scope:lord
			gender_female_chance = $FEMALE$
			age = $AGE$
			faith = scope:lord.faith
			rite = scope:lord.rite
			culture = scope:lord.capital_county.culture
			dynasty = none
			trait = $EDUCATION$
			random_traits = yes
			save_scope_as = helper
		}}
		scope:story ?= {{
			set_variable = {{ name = helper value = scope:helper }}
			oumma_goal_figures_effect = yes
		}}
		oumma_goal_open_effect = yes
	}}
{ind(log("goal_start", "|goal= $GOAL$ |who=[THIS.Char.GetLogName]"), 1)}}}

# scope = seigneur. La scène d'ouverture de chaque dessein.
oumma_goal_open_effect = {{
""" + "".join(f"\tif = {{\n\t\tlimit = {{ scope:story = {{ has_variable = goal_{g} }} }}\n\t\ttrigger_event = {{ id = {E(10 * (i + 1))} days = 3 }}\n\t}}\n" for i, g in enumerate(GOALS)) + f"""}}

# scope = seigneur, sur la décision : lit l'option choisie dans la liste.
oumma_goal_choose_effect = {{
{chr(10).join(chr(9) + x for x in chain.strip().split(chr(10)))}
}}

# scope = vassal choisi par le tirage annuel.
oumma_goal_ai_start_effect = {{
	random_list = {{
{ai}	}}
}}

# scope = seigneur. La ville d'en face : un comté voisin tenu par une autre maison musulmane.
oumma_goal_pick_stake_effect = {{
	save_scope_as = lord
	capital_county = {{
		random_neighboring_county = {{
			limit = {{ holder = {{ oumma_goal_rival_trigger = yes }} }}
			weight = {{
				base = 1
				modifier = {{ add = 20 holder.top_liege = scope:lord.top_liege }}
			}}
			scope:story = {{ set_variable = {{ name = stake value = prev }} }}
			holder = {{ save_scope_as = rival }}
		}}
	}}
	scope:story = {{ set_variable = {{ name = rival value = scope:rival }} }}
}}
{ends}
# scope = récit, chaque mois.
oumma_goal_upkeep_effect = {{
	save_scope_as = story
	change_variable = {{ name = envy add = -0.4 }}
	clamp_variable = {{ name = envy min = 0 max = 100 }}
	if = {{
		limit = {{
			story_owner = {{
				OR = {{
					is_landed = no
					oumma_is_muslim_trigger = no
				}}
			}}
		}}
		end_story = yes
	}}
	# Un gouverneur devenu souverain n'a plus de gouvernorat à rendre héréditaire.
	else_if = {{
		limit = {{
			has_variable = goal_governor
			story_owner = {{ is_independent_ruler = yes }}
		}}
		var:helper ?= {{ save_scope_as = helper }}
		story_owner = {{ trigger_event = {E(190)} }}
		end_story = yes
	}}
	else_if = {{
		limit = {{
			has_variable = goal_house
			NOT = {{ has_variable = stake_won }}
		}}
		if = {{
			limit = {{ var:stake.holder = {{ target_is_same_character_or_above = scope:story.story_owner }} }}
			set_variable = {{ name = stake_won value = yes }}
			story_owner = {{ trigger_event = {E(490)} }}
		}}
		# Le seigneur d'en face change : la querelle, non.
		else_if = {{
			limit = {{ NOT = {{ var:rival ?= var:stake.holder }} }}
			set_variable = {{ name = rival value = var:stake.holder }}
		}}
	}}
	# Un compagnon mort est remplacé par l'un de ses élèves, au bout d'un temps de deuil.
	if = {{
		limit = {{
			NOT = {{ var:helper ?= {{ is_alive = yes }} }}
			NOT = {{ has_variable = mourning }}
			story_owner = {{ is_alive = yes }}
		}}
		set_variable = {{ name = mourning value = yes years = 1 }}
		story_owner = {{
			save_scope_as = lord
			create_character = {{
				employer = scope:lord
				gender_female_chance = 0
				age = 30
				faith = scope:lord.faith
				rite = scope:lord.rite
				culture = scope:lord.capital_county.culture
				dynasty = none
				trait = education_stewardship_2
				random_traits = yes
				save_scope_as = helper
			}}
			trigger_event = {{ id = {E(71)} days = 10 }}
		}}
		set_variable = {{ name = helper value = scope:helper }}
	}}
	oumma_goal_figures_effect = yes
}}

# scope = seigneur. Marcher contre la maison d'en face avec la guerre de revendication du jeu.
oumma_goal_house_war_effect = {{
	custom_tooltip = oumma_goal_house_war_tt
	hidden_effect = {{
		save_scope_as = lord
		scope:story = {{
			var:stake = {{ save_scope_as = stake }}
			var:rival = {{ save_scope_as = rival }}
			set_variable = {{ name = phase value = 4 }}
		}}
		add_pressed_claim = scope:stake
		start_war = {{
			cb = claim_cb
			target = scope:rival
			claimant = scope:lord
			target_title = scope:stake
		}}
{ind(log("goal_house_war", "|who=[THIS.Char.GetLogName]"), 2)}	}}
}}

# scope = récit. La guerre des deux maisons est finie sans que la ville change de main.
oumma_goal_war_watch_effect = {{
	save_scope_as = story
	if = {{
		limit = {{
			NOT = {{ has_variable = stake_won }}
			story_owner = {{ is_at_war = no }}
		}}
		story_owner = {{ trigger_event = {E(491)} }}
		end_story = yes
	}}
}}

# scope = seigneur. Le suzerain reconnaît la terre comme un émirat : départ sans guerre, effet du jeu.
oumma_goal_free_emir_effect = {{
	custom_tooltip = oumma_goal_free_emir_tt
	hidden_effect = {{
		save_scope_as = lord
		liege = {{ save_scope_as = former_liege }}
		create_title_and_vassal_change = {{
			type = independency
			save_scope_as = change
			add_claim_on_loss = no
		}}
		becomes_independent = {{ change = scope:change }}
		resolve_title_and_vassal_change = scope:change
		add_truce_both_ways = {{
			character = scope:former_liege
			years = 10
			name = oumma_goal_free_emir_truce
		}}
	}}
}}

# scope = seigneur. Fin du récit. $HOW$ : une clé pour le journal.
oumma_goal_end_effect = {{
{ind(log("goal_end", "|how= $HOW$ |who=[THIS.Char.GetLogName]"), 1)}	hidden_effect = {{ scope:story ?= {{ end_story = yes }} }}
}}
""")
    S.put("common/scripted_triggers/oumma_goal_triggers.txt", f"""
# scope = personnage. Comte ou duc musulman, vassal ou indépendant.
oumma_goal_lord_trigger = {{
	is_landed = yes
	highest_held_title_tier >= tier_county
	highest_held_title_tier <= tier_duchy
	is_adult = yes
	oumma_is_muslim_trigger = yes
	exists = capital_county
}}

oumma_goal_has_liege_trigger = {{
	is_independent_ruler = no
	exists = liege
}}

# scope = récit d'un seigneur. Où en est-il ?
oumma_goal_at_trigger = {{
	any_owned_story = {{
		story_type = {KEY}
		has_variable = goal_$GOAL$
		var:phase = $PHASE$
	}}
}}

# scope = seigneur, scope:lord = celui qui cherche querelle.
oumma_goal_rival_trigger = {{
	this != scope:lord
	oumma_is_muslim_trigger = yes
	is_landed = yes
	highest_held_title_tier <= tier_duchy
	NOT = {{ house ?= scope:lord.house }}
	NOT = {{ target_is_liege_or_above = scope:lord }}
	NOT = {{ scope:lord = {{ target_is_liege_or_above = prev }} }}
	OR = {{
		is_independent_ruler = yes
		top_liege = scope:lord.top_liege
	}}
}}

oumma_goal_has_rival_trigger = {{
	save_temporary_scope_as = lord
	capital_county = {{
		any_neighboring_county = {{
			holder = {{ oumma_goal_rival_trigger = yes }}
		}}
	}}
}}

# scope = seigneur. Une séparation à l'amiable n'existe ni dans le Dar ni dans une administration.
oumma_goal_may_leave_trigger = {{
	oumma_goal_has_liege_trigger = yes
	NOT = {{ government_has_flag = government_is_administrative }}
	NOT = {{ top_liege = {{ has_title = title:h_dar_al_islam }} }}
	liege = {{ is_independent_ruler = yes }}
}}
""")
    # Les conditions réelles de chaque étape, avec la phrase que le joueur lit.
    need = {
        "governor": (("Vous avez de quoi avancer l'impôt d'une année (or moyen), et votre suzerain ne vous déteste pas (opinion 0)",
                      "You can advance a year's tax (medium gold), and your liege does not hate you (opinion 0)",
                      "gold >= medium_gold_value\nliege ?= {\n\topinion = {\n\t\ttarget = root\n\t\tvalue >= 0\n\t}\n}\n"),
                     ("Vous tenez un duché, ou trois comtés", "You hold a duchy, or three counties",
                      "OR = {\n\thighest_held_title_tier >= tier_duchy\n\tany_held_title = {\n\t\tcount >= 3\n\t\ttitle_tier = county\n\t}\n}\n"),
                     ("Votre armée vaut au moins le quart de celle de votre suzerain, et vous êtes en paix", "Your army is worth at least a quarter of your liege's, and you are at peace",
                      "is_at_war = no\nmax_military_strength >= oumma_goal_quarter_of_liege\n")),
        "city": (("La prospérité de votre capitale a gagné un niveau depuis le début, et vous avez un or moyen", "Your capital has gained a level of prosperity since the start, and you have medium gold",
                  "gold >= medium_gold_value\n" + AT("var:target_level <= story_owner.capital_county.prosperity_level")),
                 ("La prospérité de votre capitale a encore gagné deux niveaux", "Your capital has gained two more levels of prosperity",
                  AT("var:target_level <= story_owner.capital_county.prosperity_level")),
                 ("La prospérité de votre capitale a encore gagné deux niveaux, et son contrôle atteint 80", "Your capital has gained two more levels of prosperity, and its control is at least 80",
                  "capital_county.county_control >= 80\n" + AT("var:target_level <= story_owner.capital_county.prosperity_level"))),
        "justice": (("Chacun de vos comtés a un contrôle de 60 ou plus", "Each of your counties has at least 60 control",
                     "NOT = {\n\tany_held_title = {\n\t\ttitle_tier = county\n\t\tcounty_control < 60\n\t}\n}\n"),
                    ("Vous n'avez aucune tyrannie, et l'opinion populaire de votre capitale est d'au moins 10", "You have no tyranny, and popular opinion in your capital is at least 10",
                     "tyranny <= 0\ncapital_county.popular_opinion >= 10\n"),
                    ("L'opinion populaire de votre capitale est d'au moins 30, et vous n'avez aucune tyrannie", "Popular opinion in your capital is at least 30, and you have no tyranny",
                     "tyranny <= 0\ncapital_county.popular_opinion >= 30\n")),
        "house": (("Vous avez un allié, ou cinq chevaliers", "You have an ally, or five knights",
                   "OR = {\n\tany_ally = { count >= 1 }\n\tnumber_of_knights >= 5\n}\n"),
                  ("Votre armée vaut celle de la maison d'en face, ou vous tenez un moyen de pression sur son chef", "Your army matches that of the house across the way, or you have a hook on its head",
                   AT("save_temporary_scope_as = goal_story\nvar:rival ?= { save_temporary_scope_as = goal_rival }\nstory_owner = {\n\tOR = {\n\t\tmax_military_strength >= scope:goal_rival.max_military_strength\n\t\thas_hook = scope:goal_rival\n\t}\n}")),
                  ("Vous êtes en paix, et la maison d'en face tient encore sa ville", "You are at peace, and the house across the way still holds its town", "is_at_war = no\n" + AT("var:rival ?= { is_alive = yes is_landed = yes }"))),
        "road": (("Vous avez un or moyen à prêter", "You have medium gold to lend", "gold >= medium_gold_value\n"),
                 ("Vous avez deux régiments d'hommes d'armes, et votre capitale un contrôle de 70", "You have two men-at-arms regiments, and your capital has 70 control",
                  "number_of_maa_regiments >= 2\ncapital_county.county_control >= 70\n"),
                 ("Vos caisses contiennent un or important", "Your coffers hold major gold", "gold >= major_gold_value\n")),
    }
    valid = ""
    for p, w in ((1, 35), (2, 70), (3, 100)):
        S.text(f"oumma_goal_work_{p}_tt", f"L'avancement atteint {w}", f"Progress is at least {w}")
        valid += (f"trigger_if = {{\n\tlimit = {{ any_owned_story = {{ story_type = {KEY} var:phase = {p} }} }}\n\tcustom_tooltip = {{\n\t\ttext = oumma_goal_work_{p}_tt\n"
                  f"\t\tany_owned_story = {{\n\t\t\tstory_type = {KEY}\n\t\t\tvar:work >= {w}\n\t\t}}\n\t}}\n}}\n")
    for g, rows in need.items():
        for p, (fr, en, trig) in enumerate(rows, 1):
            S.text(f"oumma_goal_{g}_{p}_tt", fr, en)
            body = "\n".join("\t\t" + ln for ln in trig.strip().split("\n"))
            valid += (f"trigger_if = {{\n\tlimit = {{ oumma_goal_at_trigger = {{ GOAL = {g} PHASE = {p} }} }}\n\tcustom_tooltip = {{\n\t\ttext = oumma_goal_{g}_{p}_tt\n{body}\n\t}}\n}}\n")
    ds = f"random_owned_story = {{\n\tlimit = {{ story_type = {KEY} }}\n\tsave_scope_as = story\n}}\n"
    icons = {"governor": "icon_skill_stewardship", "city": "icon_culture", "justice": "icon_skill_learning", "house": "icon_skill_intrigue", "road": "icon_gold"}
    names = {
        "governor": ("La terre de mes enfants", "Land for My Children", "Vous gouvernez une terre qui n'est pas à vous. Prendre l'impôt à ferme, puis le rendre indispensable, puis héréditaire. Fins : maison reconnue, pilier du trône, ou émirat libre.",
                     "You govern a land that is not yours. Farm its taxes, make yourself indispensable, then hereditary. Endings: a recognized house, a pillar of the throne, or a free emirate."),
        "city": ("La ville", "The City", "Eau, marchés, hôpital : faire de votre capitale un lieu où l'on vient. Demande une prospérité qui monte vraiment.",
                 "Water, markets, a hospital: make your capital a place people come to. Requires prosperity that truly rises."),
        "justice": ("Le banc des plaignants", "The Petitioners' Bench", "Siéger en personne et rendre ce qui a été pris, y compris par les vôtres. Demande du contrôle, aucune tyrannie et l'affection du peuple.",
                    "Sit in person and give back what was taken, even by your own people. Requires control, no tyranny, and the love of the people."),
        "house": ("La maison d'en face", "The House Across the Way", "Une vieille querelle avec la maison qui tient la ville voisine. Fins : mariage, jugement ou guerre.",
                  "An old quarrel with the house that holds the next town. Endings: a marriage, a judgment or a war."),
        "road": ("La route", "The Road", "Relais, escortes, lettres de crédit : faire passer les caravanes par chez vous. Demande de l'or et des soldats.",
                 "Halts, escorts, letters of credit: bring the caravans through your land. Requires gold and soldiers."),
    }
    items = ""
    for g, (fr, en, dfr, den) in names.items():
        v = f"{NS}_{g}"
        S.text(v, fr, en)
        S.text(v + "_choice_desc", dfr, den)
        S.text(f"oumma_goal_start_{g}_tt", f"Votre dessein : #V {fr}#!. Un récit commence.", f"Your purpose: #V {en}#!. A story begins.")
        extra = {"governor": "\tis_valid = { oumma_goal_has_liege_trigger = yes }\n", "house": "\tis_valid = {\n\t\tcustom_tooltip = {\n\t\t\ttext = oumma_goal_no_rival_tt\n\t\t\toumma_goal_has_rival_trigger = yes\n\t\t}\n\t}\n"}.get(g, "")
        items += (f"item = {{\n\tvalue = {v}\n{extra}\tcurrent_description = {v}_choice_desc\n\tlocalization = {v}\n"
                  f"\ticon = \"gfx/interface/icons/{icons[g]}.dds\"\n" + ("\tis_default = yes\n" if g == "city" else "") + f"\tai_chance = {{ value = {10 if g != 'city' else 20} }}\n}}\n")
    S.text("oumma_goal_no_rival_tt", "Une autre maison musulmane, de rang ducal ou moins, tient un comté voisin de votre capitale, dans votre royaume ou en souveraine", "Another Muslim house, of ducal rank or less, holds a county next to your capital, in your realm or as a sovereign")
    S.text("OUMMA_GOAL_CHOOSE", "Choisir un dessein", "Choose a Purpose")
    widget = ('widget = {\n\tgui = "decision_view_widget_option_list_generic"\n\tcontroller = decision_option_list_controller\n'
              '\tdecision_to_second_step_button = "OUMMA_GOAL_CHOOSE"\n\tshow_from_start = yes\n' + "\n".join("\t" + ln for ln in items.strip().split("\n")) + "\n}\n")
    d1 = decision(S, "oumma_goal_choose_decision", ("Se donner un dessein", "Set Yourself a Purpose"),
                  ("Un seigneur de province peut passer sa vie à compter des sacs et à répondre à des lettres. Beaucoup l'ont fait, et l'on ne sait plus leurs noms. Quelques-uns ont voulu une seule chose, longtemps.",
                   "A provincial lord can spend a lifetime counting sacks and answering letters. Many have, and nobody remembers their names. A few wanted one thing, for a long time."),
                  ("Choisir un but de longue haleine parmi cinq", "Choose one of five long-term goals"), ("Je m'y tiendrai", "I Will Hold to It"),
                  f"oumma_goal_lord_trigger = yes\nis_ai = no\nNOT = {{ any_owned_story = {{ story_type = {KEY} }} }}\n", "oumma_goal_choose_effect = yes\n", years=3, ai=0,
                  picture="decision_destiny_goal", sort=97)
    d1 = d1.replace("ai_check_interval = 24", "ai_check_interval = 0").replace("\teffect = {", "".join("\t" + ln + "\n" for ln in widget.strip().split("\n")) + "\teffect = {", 1)
    step = "".join(("else_" if i else "") + f"if = {{\n\tlimit = {{ scope:story = {{ has_variable = goal_{g} }} }}\n\toumma_goal_{g}_step_effect = yes\n}}\n" for i, g in enumerate(GOALS))
    own = f"any_owned_story = {{\n\tstory_type = {KEY}\n\tvar:phase <= 3\n}}\n"
    d2 = decision(S, "oumma_goal_step_decision", ("Franchir l'étape", "Take the Next Step"),
                  ("Il y a un moment où l'on cesse de préparer. Personne ne vous le dira.", "There is a moment when one stops preparing. Nobody will tell you when."),
                  ("Faire avancer votre dessein d'une étape", "Bring your purpose one stage further"), ("Maintenant", "Now"),
                  own, ds + "custom_tooltip = oumma_goal_step_tt\n" + "hidden_effect = {\n" + "\n".join("\t" + ln for ln in step.strip().split("\n")) + "\n}\n", valid=valid, years=1, ai=100, picture="decision_realm", sort=98)
    S.text("oumma_goal_step_tt", "Une scène décidera de la suite.", "A scene will decide what comes next.")
    d3 = decision(S, "oumma_goal_leave_decision", ("Renoncer à votre dessein", "Give Up Your Purpose"),
                  ("On peut aussi vivre sans.", "One can also live without one."), ("Terminer le récit", "End the story"), ("Tourner la page", "Turn the Page"),
                  own, ds + "add_prestige = medium_prestige_loss\nadd_stress = minor_stress_gain\noumma_goal_end_effect = { HOW = given_up }\n", years=0, ai=0, picture="decision_misc", sort=70)
    d2 = d2.replace("ai_potential = { always = yes }", f"ai_potential = {{ any_owned_story = {{ story_type = {KEY} }} }}")
    d3 = d3.replace("ai_check_interval = 24", "ai_check_interval = 0")
    S.put("common/decisions/oumma_goal_decisions.txt", "\n" + d1 + "\n" + d2 + "\n" + d3)
    S.put("common/script_values/oumma_goal_values.txt", """
oumma_goal_quarter_of_liege = {
	value = 0
	if = {
		limit = { exists = liege }
		add = liege.max_military_strength
	}
	multiply = 0.25
}
""")
    S.put("common/on_action/oumma_goal_on_actions.txt", f"""
yearly_global_pulse = {{ on_actions = {{ oumma_goal_yearly }} }}

# Une fois par an, un seul vassal du monde musulman peut se donner un but.
oumma_goal_yearly = {{
	effect = {{
		random = {{
			chance = 40
			random_independent_ruler = {{
				limit = {{
					highest_held_title_tier >= tier_duchy
					oumma_is_muslim_trigger = yes
					any_vassal = {{ is_ai = yes }}
				}}
				random_vassal = {{
					limit = {{
						is_ai = yes
						oumma_goal_lord_trigger = yes
						NOT = {{ any_owned_story = {{ always = yes }} }}
					}}
					oumma_goal_ai_start_effect = yes
				}}
			}}
		}}
	}}
}}

""" + "\n".join([pool("oumma_goal_envy_events", *((100, E(n)) for n in lords_goal_events.ENVY))]
                + [pool(f"oumma_goal_{g}_events", *((100, E(n)) for n in lords_goal_events.POOLS[g]), (40, E(80)), (40, E(81)), (40, E(82))) for g in GOALS]))
    rows = lords_goal_events.MODIFIERS
    S.put("common/modifiers/oumma_goal_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)
    for k, fr, en in (
        (KEY, "Le dessein", "The Purpose"),
        (KEY + "_desc", "Une province, une vie, une seule idée. Le reste du monde a ses califes et ses batailles ; ici, on compte en saisons.",
         "One province, one life, one idea. The rest of the world has its caliphs and its battles; here, time is counted in seasons."),
        (NS + "_story_info", "Trois étapes, à 35, 70 puis 100 d'avancement. À chaque seuil, la décision « Franchir l'étape » montre ce qu'il vous faut encore : de l'or, des hommes, une ville prospère. Plus vous montez vite, plus on s'inquiète de vous : à 70 d'ombrage, on vous demande des comptes. L'ombrage baisse avec le temps. Le récit passe à votre héritier.",
         "Three stages, at 35, 70 and 100 progress. At each threshold the decision \"Take the Next Step\" shows what you still need: gold, men, a prosperous town. The faster you rise, the more people worry about you: at 70 suspicion, you will be called to account. Suspicion fades with time. The story passes to your heir."),
        (NS + "_figures_label", "Votre compagnon et votre rival", "Your Companion and Your Rival"),
        (NS + "_work_label", "Avancement", "Progress"), (NS + "_work_label_tt", "Ce qui tient debout quand vous tournez le dos.", "What still stands when you turn your back."),
        (NS + "_envy_label", "Ombrage", "Suspicion"), (NS + "_envy_label_tt", "Ce que l'on dit de vous dans les bureaux et chez vos voisins.", "What is said about you in the offices and among your neighbors."),
        (NS + "_house_war_tt", "Vous attaquez la maison d'en face pour lui prendre sa ville.", "You attack the house across the way to take its town."),
        (NS + "_free_emir_tt", "Vous devenez indépendant sans guerre, avec dix ans de trêve.", "You become independent without a war, with a ten-year truce."),
        (NS + "_free_emir_truce", "Séparation à l'amiable", "Amicable Separation"),
    ):
        S.text(k, fr, en)


def main():
    lords_goal_events.events()
    scripts()
    S.write_events("events/oumma_goal_events.txt")
    write_loc(S.L, NS)
    print("desseins écrits :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
