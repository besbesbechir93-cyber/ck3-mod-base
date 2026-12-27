"""Récit « La chute d'une maison » (0.16.0) : une dynastie musulmane à sa troisième génération.

Le fil est celui que tirera Ibn Khaldoun : le premier bâtit, le second se souvient, le troisième hérite, le quatrième
perd. En 867 il commence à Nichapour chez les Tahirides, déjà en guerre contre Yaqub le chaudronnier (guerre du jeu).
Plus tard, chez toute maison musulmane souveraine depuis trois règnes et affaiblie.

Deux jauges : la cohésion (ceux qui mourraient pour la maison) et l'emprise (ce que les provinces envoient encore).
Quatre temps : le jardin, les provinces muettes, l'homme de la frontière (vraie guerre), puis le renouveau, la survie ou
l'exil, avec une chance de revenir. Les vassaux joueurs vivent la chute depuis le bas.

    python3 tools/gen/v12/gen_fall_story.py
"""
from story_lib import (Story, artifact, beat, can_pay, cycle, decision, ind, legit, like, log, mods_file, opt, pay, pool, poor, pulse,
                       stress, write_loc)

NS, KEY = "oumma_fall", "oumma_story_fall"
S = Story(NS, "gen_fall_story.py", {
    "bond": ("Cohésion", "Fellowship", 1, ""),
    "grip": ("Emprise", "Grip", 1, ""),
})
B = lambda n: S.g("bond", n)  # noqa: E731
G = lambda n: S.g("grip", n)  # noqa: E731
E = lambda n: f"{NS}.{n:04d}"  # noqa: E731
GT = "exists = scope:story\nscope:story.story_owner = root\n"
DS = f"random_owned_story = {{\n\tlimit = {{ story_type = {KEY} }}\n\tsave_scope_as = story\n}}\n"


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def has(v):
    return f"scope:story = {{ has_variable = {v} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def tr(name, extra="", n=1):
    return ind(log(name, extra), n)


WHO = "|who=[THIS.Char.GetLogName]"
MODS = (
    ("oumma_fall_garden_modifier", "stewardship_negative", "monthly_income_mult = -0.1\nstress_loss_mult = 0.15", "Le jardin", "The Garden", "Quatre-vingts jardiniers, et un seul homme pour lire les dépêches.", "Eighty gardeners, and one man to read the dispatches."),
    ("oumma_fall_founder_modifier", "legitimacy_positive", "monthly_dynasty_prestige_mult = 0.15\nmonthly_legitimacy_add = 0.4", "Une maison refondée", "A House Refounded", "Elle a eu deux premiers hommes.", "It had two first men."),
    ("oumma_fall_reprieve_modifier", "legitimacy_mixed", "monthly_prestige_gain_mult = -0.1\nlevy_size = -0.1", "Une maison en sursis", "A House on Borrowed Time", "Elle tient debout. On évite de claquer les portes.", "It stands. People avoid slamming the doors."),
    ("oumma_fall_exile_modifier", "prestige_mixed", "monthly_prestige_gain_mult = -0.25\nstress_gain_mult = -0.1\nlearning = 1", "Un nom sans terre", "A Name Without Its Land", "On vous sert encore le premier. Le plat est plus petit.", "You are still served first. The dish is smaller."),
    ("oumma_fall_heir_modifier", "martial_positive", "levy_size = 0.15\nmonthly_prestige = 1\nmonthly_legitimacy_add = 0.2", "Celui qui a ramassé la couronne", "The One Who Picked Up the Crown", "Elle traînait par terre, dit-on toujours.", "It was lying on the ground, they always say."),
    ("oumma_fall_sober_modifier", "stewardship_positive", "monthly_income_mult = 0.05\ndirect_vassal_opinion = 5", "Le pain de l'aïeul", "The Forefather's Bread", "On mange ce que mangeait le premier de la maison. C'est très dur.", "The household eats what its first man ate. It is very hard bread."),
    ("oumma_fall_cup_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.05\nmonthly_prestige = 0.3", "Le bol du fondateur", "The Founder's Bowl", "", ""),
)


def scripts():
    fig = cycle(S, KEY, "story_icon_palace_politics", "bp1_garden_mena_day", [("bond", 45), ("grip", 45)], ("general", "cousin", "challenger"), "",
                f"""if = {{
	limit = {{
		story_owner.primary_heir ?= {{
			is_alive = yes
			oumma_is_muslim_trigger = yes
			NOT = {{ any_owned_story = {{ story_type = {KEY} }} }}
		}}
	}}
	make_story_owner = story_owner.primary_heir
	change_variable = {{ name = bond add = -5 }}
	clamp_variable = {{ name = bond min = 0 max = 100 }}
	story_owner = {{ trigger_event = {{ id = {E(90)} days = 20 }} }}
}}
else = {{ end_story = yes }}
""", "oumma_fall_upkeep_effect = yes\n", [
                    pulse("120 220", [
                        ("var:phase = 5\nvar:beats >= 4\nstory_owner = { is_at_war = no }", f"story_owner = {{ trigger_event = {E(590)} }}\n"),
                        ("var:phase = 5", beat("oumma_fall_exile_events")),
                        ("var:phase = 3\nhas_variable = war_started", beat("oumma_fall_war_events")),
                        ("var:phase = 3\nvar:beats >= 2", "if = {\n\tlimit = { var:challenger ?= { is_ai = no } }\n\tremove_variable = challenger\n}\nstory_owner = { oumma_fall_challenge_effect = yes }\n"),
                        ("var:phase = 3", beat(E(301))),
                        ("var:phase = 2\nvar:beats >= 5", f"set_variable = {{ name = phase value = 3 }}\nset_variable = {{ name = beats value = 0 }}\noumma_fall_find_challenger_effect = yes\nstory_owner = {{ trigger_event = {E(300)} }}\n"),
                        ("var:phase = 2", beat("oumma_fall_silence_events")),
                        ("var:beats >= 5", f"set_variable = {{ name = phase value = 2 }}\nset_variable = {{ name = beats value = 0 }}\nstory_owner = {{ trigger_event = {E(200)} }}\n"),
                        ("always = yes", beat("oumma_fall_garden_events")),
                    ])])
    S.put("common/scripted_effects/oumma_fall_effects.txt", fig + f"""
# scope = souverain. Ouvre le récit.
oumma_fall_start_effect = {{
	save_scope_as = host
	create_story = {{
		type = {KEY}
		save_scope_as = story
	}}
	scope:story ?= {{
		set_variable = {{ name = seat value = scope:host.primary_title }}
		set_variable = {{ name = city value = scope:host.capital_county }}
	}}
	create_character = {{
		employer = scope:host
		gender_female_chance = 0
		age = 58
		faith = scope:host.faith
		rite = scope:host.rite
		culture = scope:host.culture
		dynasty = none
		trait = education_martial_3
		random_traits = yes
		save_scope_as = general
	}}
	scope:story ?= {{ set_variable = {{ name = general value = scope:general }} }}
	random_close_or_extended_family_member = {{
		limit = {{
			is_alive = yes
			is_adult = yes
			is_imprisoned = no
			house ?= scope:host.house
			this != scope:host.primary_heir
		}}
		scope:story = {{ set_variable = {{ name = cousin value = prev }} }}
	}}
	# 867 : Muhammad ibn Tahir à Nichapour, Yaqub ibn al-Layth déjà en marche.
	if = {{
		limit = {{
			this = character:163100
			character:163101 ?= {{ is_alive = yes }}
			is_at_war_with = character:163101
		}}
		scope:story = {{
			set_variable = {{ name = tahirid value = yes }}
			set_variable = {{ name = phase value = 3 }}
			set_variable = {{ name = war_started value = yes }}
			set_variable = {{ name = challenger value = character:163101 }}
			set_variable = {{ name = city value = title:c_nishapur }}
		}}
	}}
	scope:story ?= {{ oumma_fall_figures_effect = yes }}
	set_global_variable = {{ name = oumma_fall_recent value = yes years = 25 }}
	trigger_event = {{ id = {E(1)} days = 6 }}
{tr("fall_start", WHO)}}}

# scope = récit. Qui viendra ? Le voisin le plus proche en force, sinon un grand vassal.
oumma_fall_find_challenger_effect = {{
	story_owner = {{
		save_scope_as = host
		random_neighboring_top_liege_realm_owner = {{
			limit = {{
				is_ai = yes
				oumma_fall_challenger_trigger = yes
				max_military_strength >= scope:host.oumma_fall_half_strength
			}}
			weight = {{
				base = 1
				modifier = {{ add = 5 has_trait = ambitious }}
				modifier = {{ add = 5 is_at_war = no }}
			}}
			save_scope_as = challenger
		}}
		if = {{
			limit = {{ NOT = {{ exists = scope:challenger }} }}
			ordered_vassal = {{
				limit = {{
					is_ai = yes
					highest_held_title_tier >= tier_county
					oumma_fall_challenger_trigger = yes
				}}
				order_by = max_military_strength
				save_scope_as = challenger
			}}
		}}
	}}
	if = {{
		limit = {{ exists = scope:challenger }}
		set_variable = {{ name = challenger value = scope:challenger }}
	}}
	oumma_fall_figures_effect = yes
	# Un joueur vassal reçoit la visite de ceux qui cherchent un maître.
	story_owner = {{
		every_vassal = {{
			limit = {{
				is_ai = no
				oumma_is_muslim_trigger = yes
				is_adult = yes
			}}
			trigger_event = {{ id = {E(700)} days = 20 }}
		}}
	}}
}}

# scope = souverain menacé. La guerre, ou la fin de la menace.
oumma_fall_challenge_effect = {{
	save_scope_as = host
	random_owned_story = {{
		limit = {{ story_type = {KEY} }}
		save_scope_as = story
	}}
	if = {{
		limit = {{
			is_independent_ruler = yes
			scope:story.var:challenger ?= {{
				is_alive = yes
				is_landed = yes
				is_at_war = no
				is_imprisoned = no
				oumma_fall_challenger_trigger = yes
			}}
			has_title = scope:story.var:seat
		}}
		scope:story = {{
			var:challenger = {{ save_scope_as = challenger }}
			var:seat = {{ save_scope_as = seat }}
			set_variable = {{ name = war_started value = yes }}
		}}
		scope:challenger = {{
			if = {{
				limit = {{ is_independent_ruler = no }}
				create_title_and_vassal_change = {{
					type = independency
					save_scope_as = change
					add_claim_on_loss = no
				}}
				becomes_independent = {{ change = scope:change }}
				resolve_title_and_vassal_change = scope:change
			}}
			add_pressed_claim = scope:seat
			start_war = {{
				cb = claim_cb
				target = scope:host
				claimant = scope:challenger
				target_title = scope:seat
			}}
			spawn_army = {{
				name = oumma_fall_army
				levies = oumma_fall_army_levies
				men_at_arms = {{ type = light_horsemen stacks = 4 }}
				location = scope:challenger.capital_province
				uses_supply = no
				inheritable = yes
			}}
		}}
		trigger_event = {{ id = {E(310)} days = 2 }}
{tr("fall_war", WHO, 2)}	}}
	else = {{
		# Personne n'est venu : la maison est jugée sur ce qu'elle a gardé.
		oumma_fall_judge_effect = yes
	}}
}}

# scope = souverain qui tient encore son siège. Renouveau ou sursis.
oumma_fall_judge_effect = {{
	if = {{
		limit = {{ NOT = {{ exists = scope:story }} }}
		random_owned_story = {{
			limit = {{ story_type = {KEY} }}
			save_scope_as = story
		}}
	}}
	scope:story = {{ set_variable = {{ name = phase value = 4 }} }}
	if = {{
		limit = {{ scope:story.oumma_fall_total >= 100 }}
		trigger_event = {{ id = {E(400)} days = 5 }}
	}}
	else = {{ trigger_event = {{ id = {E(410)} days = 5 }} }}
}}

# scope = récit, chaque mois.
oumma_fall_upkeep_effect = {{
	save_scope_as = story
	if = {{
		limit = {{
			story_owner = {{
				OR = {{
					oumma_is_muslim_trigger = no
					AND = {{
						is_landed = no
						is_landless_adventurer = no
					}}
				}}
			}}
		}}
		end_story = yes
	}}
	# La maison a perdu son titre ou sa ville.
	else_if = {{
		limit = {{
			var:phase < 5
			OR = {{
				# Un souverain passé à un titre plus grand n'est pas tombé.
				story_owner = {{
					NOT = {{ has_title = scope:story.var:seat }}
					highest_held_title_tier < scope:story.var:seat.tier
				}}
				AND = {{
					has_variable = war_started
					OR = {{
						NOT = {{ story_owner = {{ has_title = scope:story.var:seat }} }}
						NOT = {{ var:city.holder = {{ target_is_same_character_or_above = scope:story.story_owner }} }}
					}}
				}}
			}}
		}}
		set_variable = {{ name = phase value = 5 }}
		set_variable = {{ name = beats value = 0 }}
		oumma_fall_figures_effect = yes
		var:seat.holder ?= {{ save_scope_as = victor }}
		story_owner = {{
			save_scope_as = fallen
			add_character_modifier = {{ modifier = oumma_fall_exile_modifier years = 25 }}
			trigger_event = {{ id = {E(500)} days = 4 }}
{tr("fall_end", "|how=fallen" + WHO, 3)}		}}
		if = {{
			limit = {{
				has_variable = tahirid
				character:163101 ?= {{ is_alive = yes }}
				title:c_nishapur.holder ?= {{ target_is_same_character_or_above = character:163101 }}
			}}
			character:163101 = {{ trigger_event = {{ id = {E(610)} days = 15 }} }}
		}}
		else_if = {{
			limit = {{
				exists = scope:victor
				scope:victor != story_owner
			}}
			scope:victor = {{ trigger_event = {{ id = {E(600)} days = 15 }} }}
		}}
	}}
	# L'exil est fini : la maison a repris son siège.
	else_if = {{
		limit = {{
			var:phase = 5
			has_variable = returning
			story_owner = {{ has_title = scope:story.var:seat }}
		}}
		remove_variable = returning
		story_owner = {{ trigger_event = {E(595)} }}
	}}
	# La guerre est finie et le siège tient.
	else_if = {{
		limit = {{
			var:phase = 3
			has_variable = war_started
			story_owner = {{ is_at_war = no }}
		}}
		remove_variable = war_started
		if = {{
			limit = {{ has_variable = tahirid }}
			remove_variable = tahirid
			set_variable = {{ name = phase value = 1 }}
			set_variable = {{ name = beats value = 0 }}
			story_owner = {{ trigger_event = {E(390)} }}
		}}
		else = {{ story_owner = {{ oumma_fall_judge_effect = yes }} }}
	}}
}}

# scope = maison en exil. Revenir, avec la guerre de revendication du jeu.
oumma_fall_return_effect = {{
	custom_tooltip = oumma_fall_return_tt
	hidden_effect = {{
		save_scope_as = host
		scope:story.var:seat = {{ save_scope_as = seat }}
		scope:seat.holder.top_liege = {{ save_scope_as = victor }}
		scope:story = {{ set_variable = {{ name = returning value = yes }} }}
		add_pressed_claim = scope:seat
		start_war = {{
			cb = claim_cb
			target = scope:victor
			claimant = scope:host
			target_title = scope:seat
		}}
		spawn_army = {{
			name = oumma_fall_return_army
			levies = oumma_fall_return_levies
			men_at_arms = {{ type = light_horsemen stacks = 3 }}
			location = scope:host.location
			uses_supply = no
			inheritable = yes
		}}
{tr("fall_return", WHO, 2)}	}}
}}

oumma_fall_end_effect = {{
{tr("fall_end", "|how= $HOW$ |who=[THIS.Char.GetLogName]")}	hidden_effect = {{ scope:story ?= {{ end_story = yes }} }}
}}
""")
    S.put("common/script_values/oumma_fall_values.txt", """
oumma_fall_half_strength = {
	value = max_military_strength
	multiply = 0.5
}

# scope = récit.
oumma_fall_total = {
	value = var:bond
	add = var:grip
}

# Les hommes qui suivent le challenger : plus la maison est creuse, plus ils sont nombreux.
oumma_fall_army_levies = {
	value = 0
	if = {
		limit = {
			exists = scope:host
			exists = scope:story
		}
		add = {
			value = 130
			subtract = scope:story.oumma_fall_total
			divide = 200
			multiply = scope:host.max_military_strength
		}
	}
	min = 600
	max = 8000
	round = yes
}

oumma_fall_loyal_levies = {
	value = 400
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:bond
			multiply = 30
		}
	}
	round = yes
}

oumma_fall_return_levies = {
	value = 800
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:bond
			multiply = 60
		}
	}
	round = yes
}
""")
    S.put("common/scripted_triggers/oumma_fall_triggers.txt", f"""
# scope = souverain indépendant. Une maison musulmane à son troisième règne au moins, hors du califat et du Dar.
oumma_fall_host_trigger = {{
	is_independent_ruler = yes
	highest_held_title_tier >= tier_duchy
	is_landed = yes
	oumma_is_muslim_trigger = yes
	is_available_adult = yes
	exists = house
	oumma_is_caliph_trigger = no
	NOT = {{
		any_owned_story = {{
			OR = {{
				story_type = {KEY}
				story_type = oumma_story_claimant
				story_type = oumma_story_cordoba
				story_type = oumma_story_almohad
				story_type = oumma_story_mahdi
				story_type = oumma_story_guard
				story_type = oumma_story_steppe
				story_type = oumma_story_franks
				story_type = oumma_story_thughur
			}}
		}}
	}}
	oumma_story_room_trigger = yes
	any_vassal = {{ count >= 2 }}
	save_temporary_scope_as = fall_host
	primary_title = {{
		any_past_holder = {{
			count >= 2
			house ?= scope:fall_host.house
		}}
	}}
}}

# scope:host = souverain menacé.
oumma_fall_challenger_trigger = {{
	oumma_is_muslim_trigger = yes
	is_available_adult = yes
	NOT = {{ house ?= scope:host.house }}
	oumma_is_caliph_trigger = no
	NOT = {{ is_allied_to = scope:host }}
	NOT = {{ has_truce = scope:host }}
}}
""")
    S.put("common/on_action/oumma_fall_on_actions.txt", f"""
on_game_start_after_lobby = {{ on_actions = {{ oumma_fall_game_start }} }}
yearly_global_pulse = {{ on_actions = {{ oumma_fall_yearly }} }}

# 867 : les Tahirides de Nichapour, dont la guerre contre Yaqub est commencée.
oumma_fall_game_start = {{
	effect = {{
		if = {{
			limit = {{
				current_date < 870.1.1
				title:c_nishapur.holder ?= character:163100
				character:163100 = {{ is_independent_ruler = yes }}
			}}
			character:163100 = {{ oumma_fall_start_effect = yes }}
		}}
	}}
}}

# Un tirage par an. Une maison menée par un joueur est regardée d'abord ; celles de l'IA, tous les 25 ans au plus.
oumma_fall_yearly = {{
	effect = {{
		random_player = {{
			limit = {{
				NOT = {{ has_character_flag = oumma_fall_lived }}
				oumma_fall_host_trigger = yes
			}}
			random = {{
				chance = 12
				modifier = {{
					add = 15
					has_legitimacy = yes
					legitimacy_level <= 2
				}}
				add_character_flag = oumma_fall_lived
				oumma_fall_start_effect = yes
			}}
		}}
		if = {{
			limit = {{ NOT = {{ has_global_variable = oumma_fall_recent }} }}
			random = {{
				chance = 25
				random_independent_ruler = {{
					limit = {{
						is_ai = yes
						highest_held_title_tier >= tier_duchy
						has_legitimacy = yes
						legitimacy_level <= 2
						oumma_fall_host_trigger = yes
					}}
					oumma_fall_start_effect = yes
				}}
			}}
		}}
	}}
}}

""" + "\n".join((
        pool("oumma_fall_garden_events", *((100, E(n)) for n in (100, 101, 102, 103, 104, 105, 106))),
        pool("oumma_fall_silence_events", *((100, E(n)) for n in (210, 211, 212, 213, 214, 215, 216))),
        pool("oumma_fall_war_events", *((100, E(n)) for n in (320, 321, 322, 323)), (300, E(330)), (300, E(331))),
        pool("oumma_fall_exile_events", *((100, E(n)) for n in (510, 511, 512, 513, 514))),
    )))
    own = f"any_owned_story = {{\n\tstory_type = {KEY}\n\tvar:phase = $P\n}}\n"
    pot = f"ai_potential = {{ any_owned_story = {{ story_type = {KEY} }} }}"
    d1 = decision(S, "oumma_fall_bread_decision", ("Manger le pain de l'aïeul", "Eat the Forefather's Bread"),
                  ("Le premier de la maison mangeait debout, avec ses hommes, un pain que l'on entendait casser de loin. La recette n'est pas perdue. Personne ne l'a réclamée.",
                   "The first man of the house ate standing, with his men, a bread one could hear breaking from afar. The recipe is not lost. Nobody has asked for it."),
                  ("Renoncer au faste pour rassembler les vôtres", "Give up splendor to gather your people"), ("Debout, donc", "Standing, Then"),
                  own.replace("var:phase = $P", "var:phase <= 3"), DS + B(15) + "add_prestige = medium_prestige_loss\n" + cmod("oumma_fall_sober_modifier", 5) + stress(gluttonous="major", temperate="-medium", arrogant="minor"), years=5, ai=30, picture="decision_dynasty_house", sort=96)
    d2 = decision(S, "oumma_fall_tour_decision", ("Paraître dans les provinces", "Be Seen in the Provinces"),
                  ("Il y a des gouverneurs qui ne connaissent de vous que votre profil, sur les pièces, et encore : elles sont usées.", "There are governors who know only your profile, from the coins, and the coins are worn."),
                  ("Faire sentir votre autorité, à vos frais", "Make your authority felt, at your own expense"), ("En selle", "To Horse"),
                  own.replace("var:phase = $P", "var:phase <= 3"), DS + G(15) + "every_vassal = {\n\tlimit = { highest_held_title_tier >= tier_county }\n\tcustom = oumma_fall_vassals_tt\n\tadd_opinion = { target = root modifier = respect_opinion opinion = 5 }\n}\n",
                  valid="is_at_war = no\n", cost="gold = medium_gold_value", years=5, ai=30, picture="decision_castle_view", sort=95)
    d3 = decision(S, "oumma_fall_return_decision", ("Revenir", "Return"),
                  ("On vous a gardé une clé. La serrure a changé, mais celui qui l'a posée était de vos gens.", "A key was kept for you. The lock has been changed, but the man who fitted it was one of yours."),
                  ("Réclamer votre siège par les armes", "Claim back your seat by force"), ("La clé", "The Key"),
                  own.replace("$P", "5"), DS + "oumma_fall_return_effect = yes\n",
                  valid=f"is_at_war = no\nis_independent_ruler = yes\ncustom_tooltip = {{\n\ttext = oumma_fall_return_bond_tt\n\tany_owned_story = {{\n\t\tstory_type = {KEY}\n\t\tvar:bond >= 50\n\t}}\n}}\n"
                        f"custom_tooltip = {{\n\ttext = oumma_fall_return_seat_tt\n\tany_owned_story = {{\n\t\tstory_type = {KEY}\n\t\tvar:seat.holder ?= {{\n\t\t\tthis != root\n\t\t\tNOT = {{ top_liege = {{ has_truce = root }} }}\n\t\t\tNOT = {{ target_is_liege_or_above = root }}\n\t\t}}\n\t}}\n}}\n",
                  cost="gold = medium_gold_value", years=5, ai=80, picture="decision_siege_warfare", sort=97)
    S.put("common/decisions/oumma_fall_decisions.txt", "\n" + "\n".join(d.replace("ai_potential = { always = yes }", pot) for d in (d1, d2, d3)))
    S.put("common/modifiers/oumma_fall_modifiers.txt", "\n" + mods_file(MODS))
    for k, _, _, fr, en, dfr, den in MODS:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr or fr, den or en)
    for k, fr, en in (
        (KEY, "La chute d'une maison", "The Fall of a House"),
        (KEY + "_desc", "Le premier bâtit, le deuxième se souvient, le troisième hérite. Les vieux des tribus s'arrêtent là, et servent à boire.",
         "The first builds, the second remembers, the third inherits. The old men of the tribes stop there, and pour the drinks."),
        (NS + "_story_info", "Deux forces tiennent une maison : ceux qui mourraient pour elle, et ce que les provinces lui envoient encore. Ce qui flatte l'une coûte souvent à l'autre. Un jour quelqu'un viendra, avec une armée d'autant plus grande que les deux sont basses. Si vous gardez votre siège avec un total de 100 ou plus, la maison est refondée ; en dessous, elle vit en sursis. Si vous le perdez, l'histoire continue sans lui, et l'on peut revenir avec 50 de cohésion.",
         "Two forces hold up a house: those who would die for it, and what the provinces still send. What flatters one often costs the other. One day someone will come, with an army all the larger as the two are low. Keep your seat with a total of 100 or more, and the house is refounded; below that, it lives on borrowed time. Lose it, and the story goes on without it; you may return with 50 fellowship."),
        (NS + "_figures_label", "Les visages du récit", "Faces of the Story"),
        (NS + "_bond_label", "Cohésion", "Fellowship"), (NS + "_bond_label_tt", "Parents, affranchis, vieux soldats : ceux qui ne demanderaient pas combien.", "Kinsmen, freedmen, old soldiers: those who would not ask how much."),
        (NS + "_grip_label", "Emprise", "Grip"), (NS + "_grip_label_tt", "Les gouverneurs qui répondent aux lettres.", "The governors who answer letters."),
        (NS + "_vassals_tt", "Vos grands vassaux vous revoient en personne", "Your great vassals see you in person again"),
        (NS + "_return_tt", "Vos fidèles se rassemblent et vous réclamez votre ancien siège par la guerre.", "Your followers gather and you claim your former seat by war."),
        (NS + "_return_bond_tt", "La cohésion de votre maison atteint 50", "Your house's fellowship is at least 50"),
        (NS + "_return_seat_tt", "Votre ancien siège est tenu par un autre, sans trêve avec vous", "Your former seat is held by another, with no truce between you"),
        (NS + "_army", "Les hommes de la frontière", "Men of the Frontier"), (NS + "_loyal_army", "Les fils des affranchis", "Sons of the Freedmen"), (NS + "_return_army", "Ceux qui ont gardé la clé", "Those Who Kept the Key"),
        (NS + "_loyal_army_tt", "Une troupe fidèle se lève pour vous, d'autant plus nombreuse que la cohésion est haute.", "A loyal host rises for you, larger the higher your fellowship."),
        (NS + "_join_tt", "Vous quittez votre suzerain et devenez son challenger.", "You leave your liege and become the challenger."),
    ):
        S.text(k, fr, en)


def events():
    opening()
    garden()
    silence()
    frontier()
    verdict()
    exile()
    from_below()


def opening():
    ev = S.ev
    ev(1, ("La troisième porte", "The Third Door"),
       ("Le palais a trois portes. La première est l'œuvre du fondateur : du bois brut, une barre de fer. La deuxième, de son fils : du cèdre, avec son nom. La troisième est la mienne. Elle est en ivoire et ne ferme pas très bien. [general.GetFirstName|U], qui a connu les trois, s'est arrêté devant ce matin. Il a passé la main dans l'interstice. « Un courant d'air », a-t-il dit. Il n'a rien ajouté, et c'est ce qui m'ennuie.",
        "The palace has three doors. The first is the founder's work: rough wood, an iron bar. The second is his son's: cedar, with his name on it. The third is mine. It is ivory, and does not close very well. [general.GetFirstName|U], who has known all three, stopped in front of it this morning. He passed a hand through the gap. \"A draft,\" he said. He added nothing, and that is what bothers me."),
       [
           opt("Raconte-moi la première porte.", "Tell me about the first door.", B(10) + stress(humble="-minor"), 50),
           opt("Que l'on répare la mienne.", "Have mine repaired.", G(5) + "remove_short_term_gold = minor_gold_value\n", 45),
           opt("Il fait chaud. Un courant d'air est agréable.", "It is hot. A draft is pleasant.", B(-5) + "add_stress = medium_stress_loss\n", 30),
       ], left=("root", "thinking"), right=("scope:general", "worry"), theme="family", bg="corridor_day", trigger=GT, immediate=ref("general") + ref("challenger"),
       variants=((has("tahirid"),
                  "Mon arrière-grand-père prit Bagdad avec une épée dans chaque main, dit-on, et reçut le Khorasan pour sa peine. Son fils y creusa des canaux et fit écrire un livre sur l'eau. J'ai le Khorasan, les canaux et le livre. À l'est, un chaudronnier du Sistan nommé Yaqub, qui mange des oignons assis sur son bouclier, a pris les armes et marche sur Hérat. À Nichapour, la nouvelle est arrivée pendant que je dormais. On a préféré ne pas me réveiller. [general.GetFirstName|U] l'a appris en même temps que moi, et n'a pas aimé cela du tout.",
                  "My great-grandfather took Baghdad with a sword in each hand, they say, and received Khorasan for his trouble. His son dug channels there and had a book written about water. I have Khorasan, the channels and the book. In the east, a coppersmith from Sistan named Yaqub, who eats onions sitting on his shield, has taken up arms and is marching on Herat. In Nishapur the news arrived while I slept. It was thought better not to wake me. [general.GetFirstName|U] learned it when I did, and did not like that at all."),))
    ev(90, ("Le suivant", "The Next One"),
       ("On m'a mis du blanc, puis d'autre chose. On m'a fait asseoir. La maison entière défilait, et chacun, en se baissant, regardait si mes pieds touchaient le sol. Dans la chambre du mort, j'ai trouvé une liste, écrite à la hâte : ceux qui tiennent encore, ceux qui font semblant. La première colonne est courte. Je connais presque tout le monde, dans la seconde.",
        "They dressed me in white, then in something else. They sat me down. The whole house filed past, and each, on bowing, checked whether my feet reached the floor. In the late ruler's room I found a list, hastily written: those who still hold, those who pretend. The first column is short. I know nearly everyone in the second."),
       [
           opt("Dîner avec la première colonne.", "Dine with the first column.", B(10), 50),
           opt("Dîner avec la seconde.", "Dine with the second.", G(10) + stress(paranoid="medium"), 45),
       ], left=("root", "grief"), theme="crown", bg="throne_room", trigger=GT)


def garden():
    ev = S.ev
    GE = GT + alive("general")
    I = ref("general") + ref("cousin")
    ev(100, ("La boue parfumée", "The Perfumed Mud"),
       ("Depuis la terrasse, nous avons vu des laitières rire, les jambes dans la boue jusqu'aux genoux. Quelqu'un, à côté de moi, a dit : « Comme cela doit être bon. » On ne peut pas envoyer la maison régnante dans la boue. Alors l'intendant propose de faire venir la boue : du camphre, du musc et de l'ambre, pétris dans l'eau de rose, sur le sol de la grande cour. Il a déjà le devis. Il le tenait derrière son dos.",
        "From the terrace we saw milkmaids laughing, up to their knees in mud. Someone beside me said: \"How good that must feel.\" One cannot send the ruling house into the mud. So the steward proposes bringing the mud in: camphor, musk and ambergris, kneaded with rose water, over the floor of the great courtyard. He already has the estimate. He was holding it behind his back."),
       [
           opt("Oui. Une fois dans sa vie, oui.", "Yes. Once in a lifetime, yes.", pay("medium") + "add_stress = major_stress_loss\nadd_prestige = medium_prestige_gain\n" + G(-10) + flag("mud"), 40, poor("medium"), can_pay("medium")),
           opt("Descendre dans la vraie.", "Go down into the real one.", B(10) + "add_prestige = minor_prestige_loss\nadd_stress = medium_stress_loss\n" + stress(arrogant="medium", humble="-medium"), 45),
           opt("Donner le devis aux laitières.", "Give the money to the milkmaids.", "remove_short_term_gold = minor_gold_value\n" + G(5) + "add_piety = minor_piety_gain\n", 35),
       ], left=("root", "survey"), theme="court", bg="garden", trigger=GE, immediate=I, once=True)
    ev(101, ("Les soldats de grand-père", "Grandfather's Soldiers"),
       ("Ils sont dix-neuf. Ils étaient quatre cents. Chaque printemps, ils demandent une audience et on leur donne des dattes. Cette année, le chambellan les a mis dans le couloir parce que leurs sandales marquent le marbre. [general.GetFirstName|U] m'a dit combien de fois chacun d'eux avait saigné pour cette maison. Il n'avait pas de papier. Il comptait sur ses doigts, puis il n'a plus eu assez de doigts.",
        "There are nineteen of them. There were four hundred. Each spring they ask for an audience and are given dates. This year the chamberlain put them in the corridor because their sandals mark the marble. [general.GetFirstName|U] told me how many times each of them had bled for this house. He had no paper. He counted on his fingers, and then he ran out of fingers."),
       [
           opt("Sortir le trône dans le couloir.", "Bring the throne out into the corridor.", B(20) + "add_prestige = minor_prestige_gain\n" + stress(arrogant="minor"), 55),
           opt("Des terres pour leurs fils.", "Land for their sons.", pay("medium") + B(20) + flag("freedmen") + G(-5), 45, poor("medium"), can_pay("medium")),
           opt("De meilleures dattes.", "Better dates.", B(-10) + stress(callous="-minor", compassionate="medium"), 25),
       ], left=("root", "shame"), right=("scope:general", "sadness"), theme="martial", bg="corridor_day", trigger=GE, immediate=I, once=True)
    ev(102, ("Celui qui lit pour moi", "The One Who Reads for Me"),
       ("Il me résume les dépêches. Il fait cela très bien : cent lettres en dix phrases, sans jamais un mot triste. Je n'ai pas ouvert un sceau depuis un an. Hier, par ennui, j'en ai ouvert un. La province dont il me disait « rien à signaler » signalait, sur quatre pages, une famine.",
        "He summarizes the dispatches for me. He does it very well: a hundred letters in ten sentences, and never a sad word. I had not broken a seal in a year. Yesterday, out of boredom, I broke one. The province of which he had told me \"nothing to report\" was reporting, over four pages, a famine."),
       [
           opt("Toutes les lettres, sur ma table, chaque matin.", "Every letter, on my table, every morning.", G(20) + "add_stress = medium_stress_gain\n" + stress(diligent="-minor", lazy="major"), 50),
           opt("Du blé pour la province. Et un autre lecteur.", "Wheat for the province. And another reader.", pay("minor") + G(10) + B(5), 45, poor("minor"), can_pay("minor")),
           opt("Il voulait m'épargner. C'est gentil.", "He wanted to spare me. That is kind.", G(-15) + "add_stress = medium_stress_loss\n" + stress(lazy="-minor", just="medium"), 20),
       ], left=("root", "reading"), theme="stewardship", bg="study", trigger=GE, immediate=I, once=True)
    ev(103, ("Le bol du fondateur", "The Founder's Bowl"),
       ("Dans la réserve, sous des tapis, un bol en bois fendu, réparé avec du fil de cuivre. Le premier de la maison y mangeait. Un marchand de curiosités en offre un prix absurde. [general.GetFirstName|U], lui, a bu dedans une fois, avant une bataille ; ils étaient six à se le passer, et il est le dernier des six.",
        "In the storeroom, beneath some carpets, a cracked wooden bowl, mended with copper wire. The first man of the house ate from it. A dealer in curiosities offers an absurd price. [general.GetFirstName|U] drank from it once, before a battle; six men passed it around, and he is the last of the six."),
       [
           opt("Le mettre sur ma table, à la place de la vaisselle d'or.", "Put it on my table, in place of the gold plate.", B(15) + artifact(S, "oumma_fall_cup", "goblet", "goblet", 30, ("Le bol du fondateur", "The Founder's Bowl"), ("Du bois fendu, réparé au fil de cuivre. Six hommes y ont bu avant une bataille.", "Cracked wood, mended with copper wire. Six men drank from it before a battle.")), 60),
           opt("Le donner au général.", "Give it to the general.", B(10) + like("general", "grateful", 50), 45),
           opt("Le vendre. C'est un bol.", "Sell it. It is a bowl.", "add_gold = medium_gold_value\n" + B(-15) + stress(greedy="-minor"), 20),
       ], left=("root", "interested"), right=("scope:general", "drink"), theme="family", bg="armory", trigger=GE, immediate=I, once=True)
    ev(104, ("Le poème de la rivière", "The Poem of the River"),
       ("Quatre ans que la cour campe ici, parce que l'air est bon et les melons meilleurs. Les capitaines ont des enfants qu'ils n'ont jamais vus. N'osant rien dire, ils ont payé un poète aveugle, comme on le fit jadis, paraît-il, pour un émir de Boukhara. Il a chanté l'odeur de la rivière, chez nous, et les cailloux du gué, si doux sous le pied. À la fin il n'y avait plus un bruit, et je cherchais mes bottes des yeux.",
        "For four years the court has camped here, because the air is good and the melons are better. The captains have children they have never seen. Not daring to speak, they paid a blind poet, as was once done, so they say, for an emir of Bukhara. He sang the smell of the river back home, and the pebbles of the ford, so soft beneath the foot. By the end there was not a sound, and I was looking around for my boots."),
       [
           opt("Sans les bottes. À cheval, tout de suite.", "Never mind the boots. To horse, now.", B(20) + G(5) + "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n" + stress(impatient="-minor"), 60),
           opt("Après les melons.", "After the melons.", B(-10) + "add_stress = minor_stress_loss\n" + stress(gluttonous="-minor"), 25),
           opt("Faire venir leurs familles ici.", "Bring their families here.", pay("medium") + B(10) + G(-10), 35, poor("medium"), can_pay("medium")),
       ], left=("root", "personality_compassionate"), right=("scope:general", "sadness"), theme="court", bg="army_camp", trigger=GE + "current_date >= 940.1.1", immediate=I, once=True)
    ev(105, ("Le cousin utile", "The Useful Cousin"),
       ("[cousin.GetFirstName|U] a mon nez, mon nom et beaucoup plus d'énergie. Trois fois ce mois-ci, on m'a dit « c'est déjà fait, votre famille s'en est occupée ». Les routes, les soldes, une querelle de tribus. Tout était bien fait. J'ai demandé à [general.GetFirstName] ce qu'il en pensait. Il pense que c'est une chance, et qu'il en a vu tuer pour moins.",
        "[cousin.GetFirstName|U] has my nose, my name and a great deal more energy. Three times this month I was told \"it is done already, your family saw to it.\" The roads, the payroll, a tribal quarrel. All of it done well. I asked [general.GetFirstName] what he made of it. He thinks it is a stroke of luck, and that he has seen people killed for less."),
       [
           opt("Lui donner une province. Une vraie.", "Give out a province. A real one.", G(20) + like("cousin", "grateful", 40) + flag("cousin_trusted") + stress(paranoid="major", trusting="-minor"), 50),
           opt("Une robe d'honneur, et un jardin loin d'ici.", "A robe of honor, and a garden far from here.", "remove_short_term_gold = minor_gold_value\n" + G(-5) + B(5) + like("cousin", "disappointed", -20), 35),
           opt("Faire surveiller.", "Order a watch kept.", B(-15) + flag("cousin_watched") + "add_dread = minor_dread_gain\n" + stress(paranoid="-medium"), 25),
       ], left=("root", "thinking"), right=("scope:cousin", "personality_bold"), theme="family", bg="council_chamber", trigger=GE + alive("cousin"), immediate=I, once=True)
    ev(106, ("Ce que dit le vieux des tribus", "What the Old Man of the Tribes Says"),
       ("Il est venu vendre des chevaux. Il a regardé le bassin, les paons, la troisième porte. « Mon grand-père connaissait le vôtre, dit-il. Ils avaient faim ensemble. » Puis il m'a expliqué, sans méchanceté, comme on explique le temps qu'il fera, que ceux qui ont eu faim ensemble sont une corde, que leurs enfants sont des brins, et que leurs petits-enfants sont de la laine. « Très jolie laine », a-t-il ajouté.",
        "He came to sell horses. He looked at the pool, the peacocks, the third door. \"My grandfather knew yours,\" he said. \"They were hungry together.\" Then he explained to me, without malice, the way one explains what the weather will do, that those who have been hungry together are a rope, that their children are strands, and that their grandchildren are wool. \"Very pretty wool,\" he added."),
       [
           opt("Et comment refait-on une corde ?", "And how does one make a rope again?", B(15) + "add_stress = minor_stress_gain\n" + flag("rope"), 55),
           opt("Acheter les chevaux, et garder deux de ses fils à la cour.", "Buy the horses, and keep two of his sons at court.", pay("minor") + B(10) + G(5) + flag("tribe"), 45, poor("minor"), can_pay("minor")),
           opt("Lui offrir un paon.", "Offer him a peacock.", B(-5) + "add_prestige = minor_prestige_gain\n", 25),
       ], left=("root", "personality_rational"), theme="friendly", bg="garden", trigger=GE, immediate=I, once=True)


def silence():
    ev = S.ev
    GE = GT + alive("general")
    I = ref("general") + ref("cousin")
    ev(200, ("Le sac de courrier", "The Mailbag"),
       ("Le sac de la poste arrive toujours le jeudi. Il est de plus en plus léger. [general.GetFirstName|U] l'a retourné sur la table : quatre lettres, dont une facture. Il y avait onze provinces, autrefois. Elles sont toujours là, je les vois sur la carte. Elles ont seulement cessé de parler.",
        "The mailbag always comes on Thursday. It grows lighter and lighter. [general.GetFirstName|U] turned it upside down on the table: four letters, one of them a bill. There used to be eleven provinces. They are still there; I can see them on the map. They have simply stopped talking."),
       [
           opt("Leur envoyer des inspecteurs.", "Send them inspectors.", G(10) + "add_dread = minor_dread_gain\n", 50),
           opt("Leur envoyer mes propres enfants, avec des cadeaux.", "Send them my own children, with gifts.", pay("minor") + G(10) + B(5), 45, poor("minor"), can_pay("minor")),
           opt("Ils écriront quand ils auront besoin de quelque chose.", "They will write when they need something.", G(-10) + "add_stress = minor_stress_loss\n", 20),
       ], left=("root", "worry"), right=("scope:general", "disapproval"), theme="realm", bg="study", trigger=GE, immediate=I)
    ev(210, ("Un impôt en compliments", "A Tax Paid in Compliments"),
       ("Le gouverneur le plus riche du royaume a envoyé, au lieu de l'impôt, un poème sur ma générosité, douze faucons et le récit très émouvant d'une inondation. Il n'y a pas de rivière, là-bas.",
        "The richest governor in the realm has sent, instead of the tax, a poem on my generosity, twelve falcons, and a most moving account of a flood. There is no river there."),
       [
           opt("Lui répondre que je viens l'aider. Avec trois mille hommes.", "Reply that I am coming to help. With three thousand men.", S.duel(210, "a", "martial", "decent_skill_rating",
               ("L'impôt arrive avant vous", "The tax arrives before you do", G(20) + "add_gold = medium_gold_value\n"), ("Il vous attend, avec quatre mille", "He is waiting for you, with four thousand", G(-10) + "add_prestige = medium_prestige_loss\n")), 45),
           opt("Accepter la moitié, et faire semblant pour le reste.", "Accept half, and pretend about the rest.", "add_gold = minor_gold_value\n" + G(-5), 45),
           opt("Garder les faucons.", "Keep the falcons.", G(-10) + "add_stress = medium_stress_loss\n", 25),
       ], left=("root", "disbelief"), theme="stewardship", bg="council_chamber", trigger=GE, immediate=I, once=True)
    ev(211, ("Acheter des soldats", "Buying Soldiers"),
       ("Mes parents savent chasser, danser et se vexer. Pour la guerre, le vizir propose autre chose : des jeunes gens de la steppe, achetés au marché, sans cousins ni opinions, qui ne devront tout qu'à moi. [general.GetFirstName|U] sait ce qui s'est passé à Samarra. Il demande qui les tiendra, eux. Le vizir demande qui, à ce jour, tient mes parents.",
        "My kinsmen know how to hunt, dance and take offense. For war, the vizier proposes something else: young men from the steppe, bought at market, with no cousins and no opinions, who will owe everything to me alone. [general.GetFirstName|U] knows what happened in Samarra. He asks who will hold them. The vizier asks who, at present, is holding my kinsmen."),
       [
           opt("Mille cavaliers. Bien payés.", "A thousand horsemen. Well paid.", pay("major") + G(25) + B(-15) + flag("mamluks"), 40, poor("major"), can_pay("major")),
           opt("Des soldats de chez nous, et qu'ils aient des cousins.", "Soldiers of our own, cousins and all.", B(15) + "add_prestige = minor_prestige_gain\n" + G(-5), 50),
           opt("Louer, quand il faudra.", "Hire, when the time comes.", G(-10) + "add_stress = minor_stress_loss\n", 25),
       ], left=("root", "thinking"), right=("scope:general", "disapproval"), theme="martial", bg="council_chamber", trigger=GE, immediate=I, once=True)
    ev(212, ("Une monnaie plus légère", "A Lighter Coin"),
       ("Le maître de la monnaie a une idée. Un peu moins d'argent, un peu plus de cuivre ; personne ne verra rien pendant deux ans. Il a posé trois pièces devant moi et m'a demandé de trouver la bonne. J'ai choisi la fausse. Il en était très fier. [general.GetFirstName|U], sans regarder, les a laissées tomber une à une sur le marbre, et n'a rien dit : on entendait très bien.",
        "The master of the mint has an idea. A little less silver, a little more copper; nobody will notice for two years. He set three coins before me and asked me to pick out the good one. I chose the false one. He was very proud. [general.GetFirstName|U], without looking, dropped them one by one on the marble, and said nothing: one could hear it perfectly well."),
       [
           opt("Fondre l'argenterie du palais, et garder le poids juste.", "Melt the palace silver, and keep the true weight.", G(15) + B(5) + "add_prestige = medium_prestige_loss\n" + legit("medium_legitimacy_gain") + stress(greedy="medium"), 50),
           opt("Deux ans, dites-vous ?", "Two years, you say?", "add_gold = major_gold_value\n" + G(-20) + flag("bad_coin") + stress(honest="medium", greedy="-medium"), 30),
           opt("Renvoyer cet homme à ses balances.", "Send the man back to his scales.", G(5), 40),
       ], left=("root", "interested"), right=("scope:general", "personality_honorable"), theme="stewardship", bg="study", trigger=GE, immediate=I, once=True)
    ev(213, ("La pièce au marché", "The Coin in the Market"),
       ("Un boulanger a refusé ma monnaie. Il ne savait pas à qui il parlait ; j'avais mis un manteau ordinaire et cela m'amusait. Il a pris la pièce, l'a fait sonner sur la pierre, et me l'a rendue avec beaucoup de pitié. « On vous a volé, mon pauvre monde. » Mon nom était écrit dessus, en très beaux caractères.",
        "A baker refused my coin. He did not know whom he was talking to; I had put on an ordinary cloak and was enjoying myself. He took the coin, rang it on the stone, and handed it back with great pity. \"You have been robbed, friend.\" My name was written on it, in very fine lettering."),
       [
           opt("Racheter les mauvaises pièces. Toutes.", "Buy back the bad coins. All of them.", pay("major") + G(20) + legit("medium_legitimacy_gain"), 45, "", can_pay("major")),
           opt("Remercier le boulanger. Et payer autrement.", "Thank the baker. And pay some other way.", "add_stress = medium_stress_gain\n" + G(-5) + B(5), 45),
           opt("Obliger les boulangers à l'accepter.", "Compel the bakers to accept it.", G(-15) + "add_tyranny = minor_tyranny_gain\nadd_dread = medium_dread_gain\n", 20),
       ], left=("root", "shame"), theme="stewardship", bg="market_east", trigger=GE + has("bad_coin"), immediate=I, once=True)
    ev(214, ("L'ami puissant", "The Powerful Friend"),
       ("Un grand prince offre son aide. Il a des troupes, il les prête, il les enverra même sans qu'on les lui demande. Mon vizir a trouvé la phrase : mieux vaut garder les chameaux de celui-ci que les cochons d'un autre. C'est une très belle phrase. Elle ne dit pas ce que l'on devient quand on garde ses propres moutons.",
        "A great prince offers his help. He has troops, he lends them, he will even send them without being asked. My vizier has found the words for it: better to herd this one's camels than another's pigs. It is a very fine phrase. It does not say what becomes of those who keep their own sheep."),
       [
           opt("Accepter ses troupes, et son ambassadeur.", "Accept his troops, and his ambassador.", G(20) + B(-20) + "add_prestige = medium_prestige_loss\n", 35),
           opt("Accepter son or, et perdre la lettre sur les troupes.", "Accept his gold, and mislay the letter about the troops.", S.duel(214, "b", "diplomacy", "medium_skill_rating",
               ("Il a l'air de trouver cela normal", "He seems to find this normal", "add_gold = major_gold_value\n"), ("Il envoie une seconde lettre. Et un tuteur.", "He sends a second letter. And a tutor.", G(-5) + B(-10))), 40),
           opt("Garder mes propres moutons.", "Keep my own sheep.", B(15) + stress(arrogant="-minor"), 45),
       ], left=("root", "reading"), right=("scope:general", "personality_honorable"), theme="diplomacy", bg="throne_room", trigger=GE, immediate=I, once=True)
    ev(215, ("Le cousin attend une réponse", "The Cousin Awaits an Answer"),
       ("[cousin.GetFirstName|U] tient la seule province qui paie encore. Dans la même lettre, on m'annonce le versement de l'impôt, la réparation du pont, et l'on me demande, sans changer d'encre, si j'ai pensé à désigner quelqu'un de capable. [general.GetFirstName|U] dit que c'est soit la meilleure lettre de l'année, soit la pire.",
        "[cousin.GetFirstName|U] holds the only province that still pays. In a single letter I am informed that the tax has been sent and the bridge repaired, and I am asked, with no change of ink, whether I have considered naming someone capable. [general.GetFirstName|U] says it is either the best letter of the year or the worst."),
       [
           opt("Le commandement de l'armée. Par écrit.", "Command of the army. In writing.", B(20) + G(10) + like("cousin", "trust", 40) + stress(paranoid="major", arrogant="medium") + flag("cousin_general"), 50),
           opt("Remercier pour le pont.", "Give thanks for the bridge.", G(5) + "add_stress = minor_stress_gain\n", 40),
           opt("Reprendre la province, avant qu'il soit trop tard.", "Take back the province, before it is too late.", G(-15) + B(-10) + like("cousin", "betrayed_me", -60), 20),
       ], left=("root", "reading"), right=("scope:cousin", "writing"), theme="family", bg="study", trigger=GE + alive("cousin") + has("cousin_trusted"), immediate=I, once=True)
    ev(216, ("Une histoire de chandelles", "A Matter of Candles"),
       ("Le palais brûle trois cents chandelles de cire par nuit. J'ai demandé pourquoi. Parce que l'an dernier on en brûlait trois cents. Et avant ? Avant, l'aïeul avait demandé, une nuit de siège, que l'on en mette partout, pour que l'ennemi croie la garnison nombreuse. Personne n'a jamais donné l'ordre d'arrêter. Il y a soixante-dix ans que nous faisons peur à une armée partie.",
        "The palace burns three hundred wax candles a night. I asked why. Because last year it burned three hundred. And before that? Before that, the forefather had asked, on a night of siege, that they be put everywhere, so the enemy would think the garrison large. Nobody ever gave the order to stop. For seventy years we have been frightening an army that has gone home."),
       [
           opt("Éteindre. Et chercher ce que l'on fait d'autre depuis soixante-dix ans.", "Put them out. And find out what else we have been doing for seventy years.", G(15) + "add_gold = minor_gold_value\n" + stress(diligent="-minor"), 55),
           opt("En garder une, à la fenêtre où il l'avait posée.", "Keep one, at the window where he had placed it.", B(15) + "add_stress = minor_stress_loss\n", 50),
           opt("Laisser. C'est joli, de loin.", "Leave them. It is pretty, from a distance.", G(-5) + "add_prestige = minor_prestige_gain\n", 25),
       ], left=("root", "laugh"), theme="court", bg="corridor_night", trigger=GE, immediate=I, once=True)


def frontier():
    ev = S.ev
    GE = GT + alive("general")
    I = ref("general") + ref("cousin") + ref("challenger")
    C = ("scope:challenger", "personality_bold")
    ev(300, ("L'homme de la frontière", "The Man from the Frontier"),
       ("Il y a toujours quelqu'un, là-bas, au bord de la carte, qui n'a pas de jardin. Au printemps, personne ne prononçait son nom. À présent on le prononce chez le barbier. Il paie ses hommes le jour dit, il mange ce qu'ils mangent, et quand on lui demande de qui il tient son droit, il demande de quoi l'on parle. [general.GetFirstName|U] a posé une question que je n'attendais pas : « Il vous rappelle quelqu'un ? » Il regardait la première porte.",
        "There is always someone out there, at the edge of the map, who has no garden. In the spring nobody spoke his name. Now it is spoken at the barber's. He pays his men on the appointed day, he eats what they eat, and when asked where he gets his right from, he asks what they are talking about. [general.GetFirstName|U] put a question I was not expecting: \"Does he remind you of someone?\" He was looking at the first door.",),
       [
           opt("Oui. Alors je sais ce qu'il craint.", "Yes. Then I know what he fears.", B(10) + G(5) + stress(craven="medium", brave="-minor"), 50),
           opt("Lui envoyer une robe, un titre et beaucoup d'or.", "Send him a robe, a title and a great deal of gold.", pay("major") + G(15) + "scope:challenger ?= { add_opinion = { target = root modifier = pleased_opinion opinion = 30 } }\n", 40, poor("major"), can_pay("major")),
           opt("Fermer les portes, même la mienne.", "Close the doors, even mine.", G(10) + "add_stress = medium_stress_gain\n", 40),
       ], left=("root", "worry"), right=C, theme="war", bg="wilderness_mountains", trigger=GE + alive("challenger"), immediate=I)
    ev(301, ("Ceux qui partent la nuit", "Those Who Leave at Night"),
       ("Chaque matin il manque quelqu'un. Un secrétaire, deux cavaliers, le maître des écuries avec les écuries. Ils laissent leurs clés en évidence, ce qui est courtois. On ne claque plus les portes, dans ce palais : on les trouve ouvertes.",
        "Every morning someone is missing. A secretary, two horsemen, the master of the stables along with the stables. They leave their keys in plain sight, which is courteous. Nobody slams doors any more in this palace: one finds them open."),
       [
           opt("Réunir ceux qui restent, et partager la réserve.", "Gather those who remain, and share out the storeroom.", pay("minor") + B(15), 50, poor("minor"), can_pay("minor")),
           opt("Dire que quiconque veut partir le peut, au grand jour, avec sa solde.", "Say that whoever wishes to leave may do so, in daylight, with full pay.", B(10) + G(-5) + stress(trusting="-minor", paranoid="medium"), 45),
           opt("Doubler la garde, vers l'intérieur.", "Double the guard, facing inward.", G(10) + B(-10) + "add_dread = minor_dread_gain\n", 30),
       ], left=("root", "paranoia"), right=("scope:general", "worry"), theme="intrigue", bg="corridor_night", trigger=GE, immediate=I)
    ev(310, ("Ils ont passé le gué", "They Have Crossed the Ford"),
       ("Le messager est tombé de cheval, on l'a relevé, on lui a donné à boire, et la salle s'est tue. [challenger.GetTitledFirstName|U] est en marche. Pas pour une ville, ni pour un tribut : pour tout. « Il dit que la maison est vide, a répété le messager. Il dit qu'il ne vient rien prendre. Qu'il vient fermer la porte. »",
        "The messenger fell from his horse, was helped up, was given a drink, and the hall went silent. [challenger.GetTitledFirstName|U] is on the march. Not for a town, nor for tribute: for everything. \"He says the house is empty,\" the messenger repeated. \"He says he is not coming to take anything. That he is coming to close the door.\""),
       [
           opt("Descendre dans la cour. Les fils des vieux soldats y sont peut-être.", "Go down to the courtyard. The old soldiers' sons may be there.", "custom_tooltip = oumma_fall_loyal_army_tt\nhidden_effect = {\n\tspawn_army = {\n\t\tname = oumma_fall_loyal_army\n\t\tlevies = oumma_fall_loyal_levies\n\t\tmen_at_arms = { type = armored_footmen stacks = 3 }\n\t\tlocation = root.capital_province\n\t\tuses_supply = no\n\t\tinheritable = yes\n\t}\n}\n", 70),
           opt("Vendre la vaisselle, et louer tout ce qui porte une lance.", "Sell the plate, and hire everything that carries a spear.", "add_gold = major_gold_value\nadd_prestige = major_prestige_loss\n" + B(-10), 40),
       ], left=("root", "war_defender"), right=C, theme="war", bg="throne_room", trigger=GT, immediate=I)
    ev(320, ("Le dîner de la veille", "The Dinner the Night Before"),
       ("[general.GetFirstName|U] a demandé la permission de mal parler. Je l'ai donnée. Il a mal parlé pendant une heure, de tout le monde, de moi surtout, avec une précision remarquable. Puis il a mis son casque et m'a demandé si je venais.",
        "[general.GetFirstName|U] asked for permission to speak ill. I gave it. He spoke ill for an hour, of everyone, of me above all, with remarkable accuracy. Then he put on his helmet and asked whether I was coming."),
       [
           opt("Je viens.", "I am coming.", B(15) + "add_prestige = medium_prestige_gain\n" + stress(brave="-medium", craven="major"), 55),
           opt("Prenez mon cheval. Je tiendrai la ville.", "Take my horse. I will hold the city.", G(10) + like("general", "respect", 20), 45),
           opt("Vous oubliez à qui vous parlez.", "You forget whom you are speaking to.", B(-15) + stress(arrogant="-minor"), 15),
       ], left=("root", "marshal"), right=("scope:general", "anger"), theme="war", bg="army_camp", trigger=GE, immediate=I, once=True)
    ev(321, ("Une lettre glissée sous la porte", "A Letter Slipped Under the Door"),
       ("Elle n'est pas pour moi. Le notable à qui elle était destinée habitait cette chambre jusqu'à hier. [challenger.GetFirstName|U] lui promet de ne toucher ni aux biens, ni aux juges, ni aux jardins, « qui sont, me dit-on, admirables ». Il y a au bas de la feuille onze noms qui ont déjà répondu oui. Je dîne avec sept d'entre eux.",
        "It is not for me. The notable it was meant for occupied this room until yesterday. [challenger.GetFirstName|U] promises him to touch neither property, nor judges, nor gardens, \"which are, I am told, admirable.\" At the foot of the page are eleven names that have already answered yes. I am dining with seven of them."),
       [
           opt("Lire la lettre à voix haute, au dessert.", "Read the letter aloud, over dessert.", S.duel(321, "a", "intrigue", "medium_skill_rating",
               ("Quatre pleurent, trois jurent, et tous restent", "Four weep, three swear oaths, and all of them stay", G(15) + B(10)), ("Deux chaises sont vides avant les fruits", "Two chairs are empty before the fruit", G(-10))), 45),
           opt("La remettre sous la porte, avec un nom de plus : le mien.", "Slip it back, with one more name: mine.", G(-5) + "add_stress = medium_stress_loss\n" + stress(honest="medium", deceitful="-medium") + "add_prestige = minor_prestige_loss\n", 25),
           opt("Arrêter les sept.", "Arrest the seven.", G(10) + B(-10) + "add_tyranny = medium_tyranny_gain\nadd_dread = medium_dread_gain\n", 30),
       ], left=("root", "reading"), theme="intrigue", bg="bedchamber", trigger=GT + alive("challenger"), immediate=I, once=True)
    ev(322, ("L'âne et le trésor", "The Donkey and the Treasury"),
       ("Le trésor quitte la ville de nuit, par précaution, sur quarante mulets et un âne. À l'aube il est revenu un âne. Il porte les archives : les reçus, tous, depuis le premier jour. Quelqu'un, quelque part, a pris le temps de trier.",
        "The treasury left the city by night, as a precaution, on forty mules and one donkey. At dawn one donkey came back. It carries the archives: the receipts, all of them, since the first day. Someone, somewhere, took the time to sort."),
       [
           opt("Poursuivre les mulets.", "Go after the mules.", S.duel(322, "a", "martial", "decent_skill_rating",
               ("Trente-huit sur quarante", "Thirty-eight out of forty", B(5) + "add_gold = medium_gold_value\n"), ("Ils ont eu une nuit d'avance", "They had a night's head start", "remove_short_term_gold = medium_gold_value\n")), 50),
           opt("Lire les reçus. Il y a là des gens qui nous doivent quelque chose.", "Read the receipts. There are people in there who owe us something.", G(15) + "remove_short_term_gold = minor_gold_value\n", 50),
       ], left=("root", "disbelief"), theme="stewardship", bg="courtyard", trigger=GT, immediate=I, once=True)
    ev(323, ("Les tribus regardent", "The Tribes Are Watching"),
       ("Ils sont sur la crête, mille cavaliers peut-être, ni pour lui ni pour moi. Ils attendent de voir. Le vieux marchand de chevaux est au milieu, sur la plus laide de ses bêtes. Deux jeunes gens de ma maison sont sortis lui parler sans demander la permission : ses fils, que je nourris depuis des années.",
        "They are up on the ridge, a thousand horsemen perhaps, neither for him nor for me. They are waiting to see. The old horse dealer is in the middle, on the ugliest of his animals. Two young men of my household rode out to speak to him without asking permission: his sons, whom I have fed for years."),
       [
           opt("Attendre qu'ils reviennent.", "Wait for them to come back.", S.chances(323, "a", (65, "", "Ils reviennent. Tous les mille.", "They come back. All thousand of them.",
               B(15) + "spawn_army = {\n\tname = oumma_fall_loyal_army\n\tlevies = 200\n\tmen_at_arms = { type = light_horsemen stacks = 8 }\n\tlocation = root.capital_province\n\tuses_supply = no\n\tinheritable = yes\n}\n"),
               (35, "", "La crête est vide au matin", "In the morning the ridge is empty", B(-5))), 60),
           opt("Y aller, avec le bol de bois.", "Go up there, with the wooden bowl.", B(15) + G(5) + "add_prestige = medium_prestige_gain\n", 45),
       ], left=("root", "survey"), theme="war", bg="wilderness_desert", trigger=GT + has("tribe"), immediate=I, once=True)
    # Nichapour, 867-873
    ev(330, ("On ne dérange pas l'émir", "The Emir Is Not to Be Disturbed"),
       ("Deux de mes cousins sont passés dans le camp du chaudronnier. Leur message demande pourquoi l'on a renvoyé, l'autre jour, l'envoyé de Yaqub venu pour discuter. « L'émir dort », lui avait dit le chambellan. Et l'envoyé aurait répondu : « Voici venir quelqu'un qui le réveillera. » Toute la ville répète la phrase. On me l'a apprise avec beaucoup de détours.",
        "Two of my cousins have gone over to the coppersmith's camp. Their message asks why Yaqub's envoy, come to talk, was turned away the other day. \"The emir is asleep,\" the chamberlain had told him. And the envoy is said to have replied: \"Someone is coming who will wake him.\" The whole city is repeating it. I was told in a very roundabout way."),
       [
           opt("Des chevaux. Et que plus personne ne me laisse dormir.", "Horses. And let nobody allow me to sleep again.", B(15) + "add_stress = medium_stress_gain\n" + stress(lazy="major", diligent="-medium"), 50),
           opt("Rappeler l'envoyé, avec des excuses.", "Call the envoy back, with apologies.", S.duel(330, "b", "diplomacy", "medium_skill_rating",
               ("Yaqub écoute. Il mange un oignon et il écoute.", "Yaqub listens. He eats an onion, and he listens.", G(15)), ("Yaqub fait dire qu'il est réveillé, lui", "Yaqub sends word that he, for one, is awake", G(-5))), 45),
           opt("Quelle insolence. Tirez les rideaux.", "What insolence. Draw the curtains.", B(-15) + "add_stress = medium_stress_loss\n", 25),
       ], left=("root", "shock"), right=("scope:challenger", "personality_cynical"), theme="war", bg="bedchamber", trigger=GT + has("tahirid") + alive("challenger"), immediate=I, once=True)
    ev(331, ("Le brevet du calife", "The Caliph's Diploma"),
       ("Nous gouvernons le Khorasan par écrit. Le brevet du calife est dans un étui de cèdre, renouvelé à chaque génération. On l'a relu en conseil, et tout le monde s'est senti mieux : Yaqub n'en a pas. Il n'a rien, pas une ligne. [general.GetFirstName|U] a voulu savoir s'il était prévu de le lui lire avant ou après qu'il aurait franchi la porte.",
        "We govern Khorasan in writing. The caliph's diploma lies in a cedar case, renewed with every generation. It was read again in council, and everyone felt better: Yaqub has none. He has nothing, not a single line. [general.GetFirstName|U] wished to know whether the plan was to read it to him before or after he came through the gate."),
       [
           opt("Le faire lire dans toutes les mosquées. Cela compte encore.", "Have it read in every mosque. It still counts for something.", G(15) + legit("medium_legitimacy_gain"), 45),
           opt("Le ranger, et compter les archers.", "Put it away, and count the archers.", B(15), 50),
           opt("Demander des troupes à Bagdad.", "Ask Baghdad for troops.", S.chances(331, "c", (25, "", "De l'or, et une lettre très ferme", "Gold, and a very firm letter", "add_gold = medium_gold_value\n" + G(5)), (75, "", "Bagdad a ses propres soucis", "Baghdad has troubles of its own", G(-5))), 35),
       ], left=("root", "reading"), right=("scope:general", "eyeroll"), theme="crown", bg="council_chamber", trigger=GT + has("tahirid") + alive("general"), immediate=I, once=True)
    ev(390, ("Le chaudronnier s'en retourne", "The Coppersmith Turns Back"),
       ("Yaqub est reparti vers son désert, avec ses hommes et ses oignons. Nichapour a sonné tout ce qui pouvait sonner. Pendant une semaine, chaque homme de la ville a sauvé la dynastie en personne. [general.GetFirstName|U] a fait remettre la barre de fer à la première porte. « Il connaît le chemin, maintenant », a-t-il dit.",
        "Yaqub has gone back to his desert, with his men and his onions. Nishapur rang everything that could be rung. For a week every man in the city had personally saved the dynasty. [general.GetFirstName|U] had the iron bar put back on the first door. \"He knows the way now,\" he said."),
       [
           opt("Laisser la barre.", "Leave the bar there.", B(10) + G(10) + "add_prestige = major_prestige_gain\n", 60),
           opt("Une fête. Trois jours. Nous l'avons bien gagnée.", "A feast. Three days. We have earned it.", pay("minor") + "add_stress = major_stress_loss\n" + B(5) + cmod("oumma_fall_garden_modifier", 5), 40, "", can_pay("minor")),
       ], left=("root", "personality_content"), right=("scope:general", "worry"), theme="war", bg="ep3_city_gate", trigger=GT, immediate=I)


def verdict():
    ev = S.ev
    I = ref("general") + ref("cousin")
    HM = "house = { add_house_modifier = { modifier = oumma_fall_founder_modifier years = 80 } }\n"
    ev(400, ("La quatrième porte", "The Fourth Door"),
       ("Nous tenons toujours. J'ai fait enlever la porte d'ivoire ; elle ira très bien quelque part, à plat, en table. À sa place le menuisier a posé du bois brut, et m'a demandé quel nom y graver. [general.GetFirstName|U] a poussé le battant de l'épaule. Pas un souffle. Il a souri, ce que personne de ma génération n'avait encore vu.",
        "We still stand. I had the ivory door taken down; it will do very well somewhere, laid flat, as a table. In its place the carpenter fitted rough wood, and asked me what name to carve on it. [general.GetFirstName|U] put a shoulder to the leaf. Not a breath of air. He smiled, which nobody of my generation had ever seen."),
       [
           opt("Aucun nom. Une barre de fer.", "No name. An iron bar.", HM + legit("major_legitimacy_gain") + "dynasty ?= { add_dynasty_prestige = major_dynasty_prestige_gain }\n" + stress(humble="-medium") + "oumma_fall_end_effect = { HOW = refounded }\n", 55),
           opt("Le nom du fondateur. Et le mien dessous.", "The founder's name. And mine beneath it.", HM + "add_prestige = massive_prestige_gain\n" + legit("medium_legitimacy_gain") + stress(arrogant="-medium") + "oumma_fall_end_effect = { HOW = refounded }\n", 50),
       ], left=("root", "personality_bold"), right=("scope:general", "personality_content"), theme="family", bg="corridor_day", trigger=GT, immediate=I)
    ev(410, ("Un étai", "A Prop"),
       ("Nous tenons. C'est le mot exact : on tient quelque chose qui, lâché, tomberait. Il y a un étai sous la grande poutre, posé pour la durée des travaux. Les travaux n'ont pas commencé. J'ai vu hier que quelqu'un y avait sculpté des fleurs.",
        "We are holding. That is the exact word: one holds something which, if let go, would fall. There is a prop under the great beam, placed there for the duration of the works. The works have not begun. Yesterday I noticed that someone had carved flowers on it."),
       [
           opt("Laisser les fleurs, et commencer les travaux.", "Leave the flowers, and begin the works.", pay("major") + "add_prestige = major_prestige_gain\n" + legit("medium_legitimacy_gain") + "oumma_fall_end_effect = { HOW = repaired }\n", 45, "", can_pay("major")),
           opt("Il tiendra bien jusqu'à mes enfants.", "It will surely last until my children.", cmod("oumma_fall_reprieve_modifier", 20) + "add_stress = medium_stress_loss\n" + "oumma_fall_end_effect = { HOW = reprieve }\n", 50),
       ], left=("root", "worry"), theme="family", bg="throne_room", trigger=GT, immediate=I)


def exile():
    ev = S.ev
    I = ref("general") + ref("cousin") + ref("challenger")
    ev(500, ("La porte d'ivoire", "The Ivory Door"),
       ("Trois malles, pas une de plus. J'ai pris des livres, un tapis d'enfant, et je ne sais pourquoi une clé qui n'ouvre plus rien. Dehors, les gens se tenaient sur les toits, sans un cri ; ils n'étaient pas contents, ni tristes, ils regardaient, comme on regarde passer une rivière. À la sortie de la ville, un vieil homme a baissé la tête. Il devait être sourd : il n'avait pas compris que c'était fini.",
        "Three trunks, not one more. I took some books, a child's carpet and, I do not know why, a key that no longer opens anything. Outside, people stood on the roofs without a cry; they were neither glad nor sad, they watched, the way one watches a river go by. At the edge of the city an old man bowed his head. He must have been deaf: he had not understood that it was over."),
       [
           opt("Garder la clé.", "Keep the key.", B(10) + stress(stubborn="-minor", ambitious="-minor"), 55),
           opt("La donner au vieil homme.", "Give it to the old man.", "add_piety = medium_piety_gain\nadd_stress = medium_stress_loss\n", 45),
       ], left=("root", "grief"), theme="crown", bg="ep3_city_gate", trigger=GT, immediate=I,
       variants=((has("tahirid"),
                  "Il n'y a pas eu de bataille pour Nichapour. Les notables sont sortis à sa rencontre, comme pour un beau-frère. Yaqub est entré à pied, tenant son cheval par la bride, a trouvé ma chambre et s'est assis au bord du lit. Il sentait l'oignon et le fer. Il a fait le compte de mes ancêtres à voix haute, un par un, avec respect, et quand il est arrivé à moi il s'est arrêté de compter. « Prenez des livres », m'a-t-il conseillé. « On s'ennuie, en route. »",
                  "There was no battle for Nishapur. The notables went out to meet him, as one would a brother-in-law. Yaqub came in on foot, leading his horse by the bridle, found my chamber and sat on the edge of the bed. He smelled of onions and iron. He went through my ancestors aloud, one by one, respectfully, and when he came to me he stopped counting. \"Take some books,\" he advised. \"It is dull on the road.\""),))
    ev(510, ("On file la laine", "Spinning Wool"),
       ("Elles ne m'en ont rien dit ; je l'ai appris par le bruit du rouet, tard, derrière la cloison. Les femmes de ma maison filent la laine, la nuit, pour une cliente. J'ai demandé qui. La fille de notre ancien chef de la garde. Elle paie bien, paraît-il, et elle demande de nos nouvelles.",
        "They told me nothing of it; I learned from the sound of the wheel, late, behind the partition. The women of my house are spinning wool at night, for a customer. I asked who. The daughter of our former captain of the guard. She pays well, it seems, and she asks after us."),
       [
           opt("M'asseoir à côté d'elles, et tenir l'écheveau.", "Sit down beside them, and hold the skein.", B(15) + "add_stress = medium_stress_loss\n" + stress(humble="-medium", arrogant="major"), 55),
           opt("Vendre le tapis, et arrêter le rouet.", "Sell the carpet, and stop the wheel.", "add_gold = minor_gold_value\n" + B(5) + "add_stress = medium_stress_gain\n", 45),
           opt("Écrire un poème là-dessus. Le meilleur que j'aie écrit.", "Write a poem about it. The best I have ever written.", "add_prestige = major_prestige_gain\nadd_stress = medium_stress_loss\n", 40),
       ], left=("root", "sadness"), theme="family", bg="bp1_relaxing_room_mena", trigger=GT, immediate=I, once=True)
    ev(511, ("Un cavalier de l'ancien pays", "A Rider from the Old Country"),
       ("Il avait vingt ans, un accent de chez nous, et dans sa manche une poignée de terre enveloppée dans un mouchoir. Son grand-père tenait à ce que je la sente. Elle sent la terre. « Il dit que les nouveaux ne sont pas pires, a récité le garçon, très droit. Il dit que ce n'est pas la question. »",
        "He was twenty, with an accent from home, and in his sleeve a handful of earth wrapped in a handkerchief. His grandfather was anxious that I should smell it. It smells of earth. \"He says the new ones are no worse,\" the boy recited, standing very straight. \"He says that is not the point.\""),
       [
           opt("Lui demander combien ils sont.", "Ask how many they are.", B(25) + "add_stress = minor_stress_gain\n" + stress(content="medium", ambitious="-medium"), 55),
           opt("Planter quelque chose dedans.", "Plant something in it.", "add_stress = major_stress_loss\nadd_piety = minor_piety_gain\n", 45),
       ], left=("root", "interested"), theme="friendly", bg="bp1_courtyard_mena", trigger=GT, immediate=I, once=True)
    ev(512, ("Une place à table", "A Place at Table"),
       ("Un seigneur du voisinage nous invite souvent. Il nous place au bout, près des musiciens, et il aime dire aux autres qui nous étions. Ce soir, il m'a demandé de raconter la chute. « Vous la racontez si bien. » Les convives avaient déjà posé leurs couteaux.",
        "A lord of the neighborhood often invites us. He seats us at the end, near the musicians, and he likes to tell the others who we used to be. Tonight he asked me to tell the story of the fall. \"You tell it so well.\" The guests had already put down their knives."),
       [
           opt("Raconter la première porte, plutôt.", "Tell them about the first door, instead.", B(15) + "add_prestige = medium_prestige_gain\n", 55),
           opt("La raconter très bien.", "Tell it very well.", "add_gold = medium_gold_value\nadd_prestige = medium_prestige_loss\n" + stress(arrogant="medium"), 35),
           opt("Me lever.", "Get up.", B(5) + "add_prestige = minor_prestige_gain\n" + stress(arrogant="-medium"), 40),
       ], left=("root", "storyteller"), theme="court", bg="feast", trigger=GT, immediate=I, once=True)
    ev(513, ("Le dernier des six", "The Last of the Six"),
       ("[general.GetFirstName|U] ne marche plus beaucoup. Il m'a fait asseoir près de lui et m'a dit la vérité sur le fondateur : il avait peur, avant chaque bataille, une peur terrible, et il buvait dans le bol le dernier pour que l'on ne voie pas sa main. « Je voulais que vous le sachiez avant, a-t-il dit. J'ai mal choisi le moment. »",
        "[general.GetFirstName|U] does not walk much any more. He had me sit beside him and told me the truth about the founder: he was afraid before every battle, terribly afraid, and he drank from the bowl last so that nobody would see his hand. \"I meant you to know that before,\" he said. \"I chose my moment badly.\""),
       [
           opt("Non. C'est exactement le bon moment.", "No. It is exactly the right moment.", B(20) + "add_stress = medium_stress_loss\n" + stress(craven="-major"), 55),
           opt("Boire avec lui. En dernier.", "Drink with him. Last.", B(10) + "add_stress = major_stress_loss\n" + like("general", "trust", 30), 50),
       ], left=("root", "sadness"), right=("scope:general", "storyteller"), theme="friendly", bg="bp1_relaxing_room_mena", trigger=GT + alive("general"), immediate=I, once=True)
    ev(514, ("Le nom sur le registre", "The Name in the Register"),
       ("Le percepteur des nouveaux maîtres est passé. Très poli, très jeune. Il devait m'inscrire, et ne savait pas dans quelle colonne : il n'y en a pas pour les anciens rois. Il a proposé « propriétaire », puis « lettré ». Il a rougi. J'ai compris qu'il avait appris à lire dans une école que nous avions fondée.",
        "The new masters' tax collector came by. Very polite, very young. He was to enter my name, and did not know in which column: there is none for former rulers. He suggested \"landowner,\" then \"scholar.\" He blushed. I realized that he had learned to read in a school we had founded."),
       [
           opt("« Débiteur », et payer d'avance.", "\"Debtor,\" and pay in advance.", "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\nadd_stress = medium_stress_loss\n", 40),
           opt("« Absent ».", "\"Absent.\"", B(15) + "add_prestige = minor_prestige_gain\n" + stress(ambitious="-minor"), 50),
           opt("Lui demander si l'école est toujours ouverte.", "Ask whether the school is still open.", "add_stress = major_stress_loss\n" + B(5), 45),
       ], left=("root", "personality_cynical"), theme="stewardship", bg="study", trigger=GT, immediate=I, once=True)
    ev(590, ("Une maison ordinaire", "An Ordinary House"),
       ("On ne nous montre plus du doigt. Le marchand de légumes me fait crédit à cause de ma mine, pas de mon nom. Les enfants jouent à la guerre dans la cour, et j'écoute, par habitude, de quel côté est notre nom. Ils se battent pour savoir qui sera le chaudronnier.",
        "Nobody points at us any more. The greengrocer gives me credit on account of my face, not my name. The children play at war in the courtyard, and out of habit I listen for which side our name is on. They are fighting over who gets to be the coppersmith."),
       [
           opt("Rentrer. Il fait bon, ici.", "Go inside. It is pleasant here.", "add_stress = massive_stress_loss\nadd_piety = medium_piety_gain\n" + "remove_character_modifier = oumma_fall_exile_modifier\n" + "oumma_fall_end_effect = { HOW = peace }\n", 45),
           opt("Reprendre la clé dans le coffre.", "Take the key back out of the chest.", B(15) + "hidden_effect = { scope:story = { set_variable = { name = beats value = 1 } } }\n" + "add_stress = medium_stress_gain\n" + stress(ambitious="-medium", content="medium"), 40),
       ], left=("root", "personality_content"), theme="family", bg="bp1_courtyard_mena", trigger=GT, immediate=I)
    ev(595, ("La clé ouvre encore", "The Key Still Opens It"),
       ("La porte d'ivoire est toujours là. Personne ne l'a réparée. Les nouveaux avaient accroché un rideau devant, contre le courant d'air. J'ai essayé la clé, pour voir. Elle a tourné. Dans la cour, il y a dix-neuf vieillards qui ne sont pas les mêmes, et qui attendent qu'on leur dise où se mettre.",
        "The ivory door is still there. Nobody ever repaired it. The new people had hung a curtain in front of it, against the draft. I tried the key, to see. It turned. In the courtyard there are nineteen old men, not the same ones, waiting to be told where to stand."),
       [
           opt("Dans la salle. Avec leurs sandales.", "In the hall. With their sandals on.", "house = { add_house_modifier = { modifier = oumma_fall_founder_modifier years = 80 } }\nadd_prestige = massive_prestige_gain\n" + legit("major_legitimacy_gain") + "if = {\n\tlimit = { has_character_modifier = oumma_fall_exile_modifier }\n\tremove_character_modifier = oumma_fall_exile_modifier\n}\n" + "oumma_fall_end_effect = { HOW = returned }\n", 60),
       ], left=("root", "personality_bold"), theme="crown", bg="corridor_day", trigger=GT, immediate=I)


def from_below():
    ev = S.ev
    HO = "liege = { save_scope_as = host }\n"
    ev(600, ("Ce qui traînait par terre", "What Was Lying on the Ground"),
       ("On m'a fait visiter. Le bassin, les paons, une porte en ivoire qui ferme mal. Dans une remise, des chandelles par milliers. « À qui était tout cela ? », a demandé un de mes hommes, un garçon de la frontière qui n'avait jamais vu de vitre. Je lui ai répondu que c'était à nous. Il a posé la main sur la vitre, très doucement, et j'ai vu le moment où il commençait à y tenir.",
        "I was shown around. The pool, the peacocks, an ivory door that closes badly. In a shed, candles by the thousand. \"Whose was all this?\" asked one of my men, a boy from the frontier who had never seen a pane of glass. I told him it was ours. He laid his hand on the glass, very gently, and I saw the moment when he began to care for it."),
       [
           opt("Dormir sous la tente, encore un an.", "Sleep in the tent, one more year.", cmod("oumma_fall_heir_modifier", 20) + "add_prestige = medium_prestige_gain\n" + stress(content="-minor", greedy="minor"), 55),
           opt("Garder les paons.", "Keep the peacocks.", "add_gold = major_gold_value\nadd_stress = medium_stress_loss\n" + cmod("oumma_fall_heir_modifier", 5), 40),
           opt("Donner une pension à ceux qui vivaient ici.", "Grant a pension to those who lived here.", "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n" + legit("medium_legitimacy_gain") + cmod("oumma_fall_heir_modifier", 10), 40),
       ], left=("root", "survey"), theme="war", bg="garden", trigger="is_alive = yes\nis_landed = yes")
    ev(610, ("L'épée de Yaqub", "Yaqub's Sword"),
       ("Les juristes de Nichapour sont venus en corps, très dignes, me demander à quel titre je gouverne. Où est le brevet du calife ? Ils avaient raison de demander. J'ai dit au chambellan d'aller le chercher. Il est revenu avec un plateau, et sur le plateau une étoffe, et sous l'étoffe quelque chose de long. Les juristes se sont penchés pour lire.",
        "The jurists of Nishapur came in a body, most dignified, to ask me by what title I govern. Where is the caliph's diploma? They were right to ask. I told the chamberlain to go and fetch it. He came back with a tray, and on the tray a cloth, and beneath the cloth something long. The jurists leaned in to read."),
       [
           opt("Tirer l'épée. « Est-ce autre chose qui a installé le calife à Bagdad ? »", "Draw the sword. \"Was it anything else that seated the caliph in Baghdad?\"", "add_dread = major_dread_gain\nadd_prestige = major_prestige_gain\n" + cmod("oumma_fall_heir_modifier", 25) + stress(humble="minor", arrogant="-minor"), 70),
           opt("Laisser l'étoffe. Écrire à Bagdad, demain, avec un cadeau.", "Leave the cloth in place. Write to Baghdad tomorrow, with a gift.", "remove_short_term_gold = medium_gold_value\n" + legit("major_legitimacy_gain") + cmod("oumma_fall_heir_modifier", 10), 30),
           opt("Leur montrer mes mains. Un chaudronnier sait ce que valent les choses.", "Show them my hands. A coppersmith knows what things are worth.", "add_piety = medium_piety_gain\n" + legit("medium_legitimacy_gain") + cmod("oumma_fall_heir_modifier", 15) + stress(humble="-minor"), 40),
       ], left=("root", "throne_room_ruler"), theme="crown", bg="throne_room", trigger="is_alive = yes\nis_landed = yes")
    ev(700, ("Des visiteurs sans nom", "Visitors Without Names"),
       ("Ils sont quatre, ils ont laissé leurs chevaux loin et ne disent pas qui les envoie. Un officier, un marchand, un juge, et quelqu'un de la propre maison de [host.GetFirstName]. « La maison est creuse, dit le juge. Ce n'est plus une question de loyauté, c'est une question de toiture : on voudrait savoir qui sera dessous, et qui sera dessus. » Ils ont visité deux autres seigneurs avant moi. Ils me l'ont dit, ce qui est habile.",
        "There are four of them; they left their horses far off and will not say who sends them. An officer, a merchant, a judge, and someone from [host.GetFirstName]'s own house. \"The house is hollow,\" says the judge. \"It is no longer a question of loyalty, it is a question of roofing: people would like to know who will be under it, and who will be on top.\" They called on two other lords before me. They told me so, which is clever."),
       [
           opt("Je serai dessus.", "I will be on top.", "custom_tooltip = oumma_fall_join_tt\nhidden_effect = {\n\tscope:story ?= {\n\t\tset_variable = { name = challenger value = root }\n\t\tset_variable = { name = beats value = 0 }\n\t\toumma_fall_figures_effect = yes\n\t}\n\ttrigger_event = { id = oumma_fall.0701 days = 90 }\n}\n" + stress(ambitious="-medium", content="medium", honest="medium"), 40, "", "exists = scope:story\nis_at_war = no\noumma_fall_challenger_trigger = yes\n"),
           opt("Prévenir mon suzerain. Cette nuit.", "Warn my liege. Tonight.", "scope:host = { add_opinion = { target = root modifier = trust_opinion opinion = 50 } }\nscope:story ?= {\n\thidden_effect = {\n\t\tchange_variable = { name = grip add = 15 }\n\t\tclamp_variable = { name = grip min = 0 max = 100 }\n\t}\n}\nif = {\n\tlimit = {\n\t\tcan_add_hook = {\n\t\t\ttarget = scope:host\n\t\t\ttype = favor_hook\n\t\t}\n\t}\n\tadd_hook = {\n\t\ttype = favor_hook\n\t\ttarget = scope:host\n\t}\n}\n", 50),
           opt("Du lait, des dattes, et aucune réponse.", "Milk, dates, and no answer.", "add_gold = minor_gold_value\nadd_stress = minor_stress_gain\n", 40),
       ], left=("root", "thinking"), theme="intrigue", bg="bp1_courtyard_mena", trigger="exists = liege\nliege = { any_owned_story = { story_type = " + KEY + " } }",
       immediate=HO + f"scope:host = {{\n\trandom_owned_story = {{\n\t\tlimit = {{ story_type = {KEY} }}\n\t\tsave_scope_as = story\n\t}}\n}}\n")
    ev(701, ("Trois mois", "Three Months"),
       ("Trois mois que je paie des gens à ne rien dire. Les lances sont sous le foin, le foin est très cher cette année, et j'ai serré ce matin la main de l'envoyé de [host.GetFirstName] en lui demandant des nouvelles de sa toux. L'officier est revenu, seul cette fois. « Maintenant, a-t-il dit, ou jamais. On commence à se demander pourquoi vous achetez du foin. »",
        "For three months I have been paying people to say nothing. The spears are under the hay, hay is very expensive this year, and this morning I shook the hand of [host.GetFirstName]'s envoy and asked after his cough. The officer has come back, alone this time. \"Now,\" he said, \"or never. People are beginning to wonder why you are buying hay.\""),
       [
           opt("Maintenant.", "Now.", "custom_tooltip = oumma_fall_join_tt\nhidden_effect = { scope:host = { oumma_fall_challenge_effect = yes } }\n", 50, "", "is_at_war = no\nscope:host = { is_alive = yes }\n"),
           opt("Donner le foin aux chevaux.", "Give the hay to the horses.", "add_prestige = medium_prestige_loss\nadd_stress = medium_stress_loss\nhidden_effect = {\n\tscope:story ?= {\n\t\tremove_variable = challenger\n\t\toumma_fall_figures_effect = yes\n\t}\n}\n", 50),
       ], left=("root", "scheme"), theme="war", bg="armory", trigger=f"scope:host ?= {{\n\tis_alive = yes\n\tany_owned_story = {{ story_type = {KEY} var:phase = 3 }}\n}}")


def main():
    events()
    scripts()
    S.write_events("events/oumma_fall_events.txt")
    write_loc(S.L, NS)
    print("chute écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
