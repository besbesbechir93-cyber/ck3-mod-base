"""Récit « Le calife de Cordoue » (0.14.0) : les Omeyyades d'Occident et leurs savants malikites.

Émirs assiégés par les rebelles, califes d'une ville qui éblouit, puis un enfant sur le trône et un secrétaire
trop doué. Deux jauges qui se contrarient : la faveur des malikites et l'éclat de Cordoue. Deux fins : le siècle
d'or ou la fitna, où les provinces partent vraiment. Le récit suit le souverain omeyyade de Cordoue
(dynastie 597), émir, roi ou empereur : k_andalusia peut passer à un vassal (E-138).

    python3 tools/gen/v12/gen_cordoba_story.py
"""
from story_lib import (Story, artifact, beat, block, can_pay, cycle, decision, later, legit, like, log, mods_file, opt, pay, pool, poor,
                       pulse, stress, write_loc)

NS = "oumma_cordoba"
S = Story(NS, "gen_cordoba_story.py", {
    "fuqaha": ("Faveur des malikites", "Favor of the Malikis", 1, ""),
    "splendor": ("Éclat de Cordoue", "Splendor of Córdoba", 1, ""),
})
J = lambda n: S.g("fuqaha", n)    # noqa: E731
E = lambda n: S.g("splendor", n)  # noqa: E731
GT = "exists = scope:story\nscope:story.story_owner = root\n"
KEY = "oumma_story_cordoba"


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def city(k, y):
    return f"title:c_cordoba = {{ add_county_modifier = {{ modifier = {k} years = {y} }} }}\n"


def scripts():
    fig = cycle(S, KEY, "story_icon_palace_politics", "fp2_courtyard", [("fuqaha", 50), ("splendor", 35)], ("cadi", "physician", "clerk", "rebel"), "",
                "title:c_cordoba = { trigger_event = { id = oumma_cordoba.9980 delayed = yes } }\n", "oumma_cordoba_upkeep_effect = yes\n", [
                    pulse("240 420", [
                        ("var:phase = 1\nvar:beats = 0", beat("oumma_cordoba.0010")),
                        ("var:phase = 1", beat("oumma_cordoba_emir_events")),
                        ("var:phase = 2\nvar:beats = 0", beat("oumma_cordoba.0100")),
                        # Le secrétaire entre au palais quand le calife est enfant, ou après 970.
                        ("var:phase = 2\nOR = {\n\tstory_owner = { is_adult = no }\n\tAND = {\n\t\tvar:beats >= 9\n\t\tcurrent_date >= 970.1.1\n\t}\n}",
                         "set_variable = { name = phase value = 3 }\nset_variable = { name = beats value = 0 }\nstory_owner = { trigger_event = oumma_cordoba.0200 }\n"),
                        ("var:phase = 2", beat("oumma_cordoba_caliph_events")),
                        ("var:phase = 3\nvar:beats >= 7", "oumma_cordoba_ending_effect = yes\n"),
                        ("always = yes", beat("oumma_cordoba_clerk_events")),
                    ])])
    S.put("common/scripted_effects/oumma_cordoba_effects.txt", fig + """
# L'Omeyyade qui règne : à Cordoue d'abord, sinon sur al-Andalus ou sur l'empire d'Espagne. En jeu, l'émir devenu
# empereur avait confié k_andalusia à un vassal, et le récit s'éteignait avant le califat.
oumma_cordoba_find_host_effect = {
	if = {
		limit = { title:c_cordoba.holder.top_liege ?= { oumma_cordoba_host_trigger = yes } }
		title:c_cordoba.holder.top_liege = { save_scope_as = new_host }
	}
	else_if = {
		limit = { title:k_andalusia.holder.top_liege ?= { oumma_cordoba_host_trigger = yes } }
		title:k_andalusia.holder.top_liege = { save_scope_as = new_host }
	}
	else_if = {
		limit = { title:e_spain.holder.top_liege ?= { oumma_cordoba_host_trigger = yes } }
		title:e_spain.holder.top_liege = { save_scope_as = new_host }
	}
}

# Portée nulle, au lancement puis chaque année.
oumma_cordoba_start_effect = {
	if = {
		limit = {
			current_date < 1031.1.1
			NOT = { has_global_variable = oumma_cordoba_done }
			oumma_cordoba_no_story_trigger = yes
		}
		oumma_cordoba_find_host_effect = yes
		scope:new_host ?= {
			save_scope_as = host
			create_story = {
				type = oumma_story_cordoba
				save_scope_as = story
			}
			trigger_event = { id = oumma_cordoba.0001 days = 12 }
			""" + log("cordoba_story", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t\t\t").rstrip("\t") + """
		}
	}
}

# scope = récit. Le trône est passé à un autre Omeyyade, ou à une autre maison.
oumma_cordoba_transfer_effect = {
	save_scope_as = story
	oumma_cordoba_find_host_effect = yes
	if = {
		limit = { exists = scope:new_host }
		make_story_owner = scope:new_host
		oumma_cordoba_figures_effect = yes
		scope:new_host = { trigger_event = { id = oumma_cordoba.0090 days = 15 } }
	}
	else = { end_story = yes }
}

# scope = récit, chaque mois.
oumma_cordoba_upkeep_effect = {
	save_scope_as = story
	oumma_cordoba_figures_effect = yes
	if = {
		limit = { NOT = { story_owner ?= { oumma_cordoba_reigns_trigger = yes } } }
		oumma_cordoba_transfer_effect = yes
	}
	else_if = {
		limit = {
			var:phase = 1
			story_owner = { oumma_is_caliph_trigger = yes }
		}
		set_variable = { name = phase value = 2 }
		set_variable = { name = beats value = 0 }
	}
	else_if = {
		limit = {
			var:phase = 1
			current_date >= 1040.1.1
		}
		end_story = yes
	}
}

# scope = récit. Un personnage de la cour : $ROLE$ cadi, physician, clerk ou rebel.
oumma_cordoba_person_effect = {
	story_owner = { save_scope_as = host }
	create_character = {
		employer = scope:host
		name = $NAME$
		gender_female_chance = 0
		age = $AGE$
		faith = $FAITH$
		rite = $RITE$
		culture = $CULTURE$
		dynasty = none
		trait = $EDUCATION$
		trait = $TRAIT$
		random_traits = yes
		save_scope_as = new_person
	}
	set_variable = { name = $ROLE$ value = scope:new_person }
	oumma_cordoba_figures_effect = yes
}

# scope = récit. La somme des deux jauges décide : 110 ouvre le siècle d'or.
oumma_cordoba_ending_effect = {
	save_scope_as = story
	set_variable = { name = total value = var:fuqaha }
	change_variable = { name = total add = var:splendor }
	if = {
		limit = { has_variable = clerk_king }
		change_variable = { name = total add = -30 }
	}
	if = {
		limit = { var:total >= 110 }
		story_owner = { trigger_event = oumma_cordoba.0900 }
		""" + log("cordoba_end", "|how=golden").replace("\n", "\n\t\t").rstrip("\t") + """
	}
	else = {
		story_owner = { trigger_event = oumma_cordoba.0901 }
		""" + log("cordoba_end", "|how=fitna").replace("\n", "\n\t\t").rstrip("\t") + """
	}
}

# scope = calife. Les royaumes des taïfas : ses trois plus forts vassaux d'Hispanie partent.
oumma_cordoba_taifas_effect = {
	save_scope_as = last_caliph
	ordered_vassal = {
		limit = {
			highest_held_title_tier >= tier_duchy
			capital_province ?= { geographical_region = oumma_grand_dar_hispania }
		}
		order_by = max_military_strength
		max = 3
		check_range_bounds = no
		create_title_and_vassal_change = {
			type = independency
			save_scope_as = change
			add_claim_on_loss = no
		}
		becomes_independent = { change = scope:change }
		resolve_title_and_vassal_change = scope:change
	}
}
""")
    S.put("common/scripted_triggers/oumma_cordoba_triggers.txt", """
# scope = personnage : l'Omeyyade qui tient al-Andalus.
oumma_cordoba_host_trigger = {
	is_alive = yes
	is_landed = yes
	is_independent_ruler = yes
	oumma_is_muslim_trigger = yes
	dynasty ?= dynasty:597
	highest_held_title_tier >= tier_kingdom
	NOT = { any_owned_story = { story_type = oumma_story_cordoba } }
}

# scope = porteur du récit : règne-t-il encore, même si k_andalusia est passé à un vassal ?
oumma_cordoba_reigns_trigger = {
	is_alive = yes
	is_landed = yes
	dynasty ?= dynasty:597
	OR = {
		has_title = title:k_andalusia
		has_title = title:e_spain
		title:c_cordoba.holder.top_liege ?= this
	}
}

# Portée nulle. Aucun des trois trônes ne porte déjà le récit.
oumma_cordoba_no_story_trigger = {
	NOR = {
		title:c_cordoba.holder.top_liege ?= { oumma_cordoba_story_trigger = yes }
		title:k_andalusia.holder ?= { oumma_cordoba_story_trigger = yes }
		title:e_spain.holder ?= { oumma_cordoba_story_trigger = yes }
	}
}

oumma_cordoba_story_trigger = {
	any_owned_story = { story_type = oumma_story_cordoba }
}
""")
    ds = "random_owned_story = {\n\tlimit = { story_type = oumma_story_cordoba }\n\tsave_scope_as = story\n}\n"
    dec = decision(S, "oumma_cordoba_scholars_decision", ("Recevoir les malikites", "Receive the Maliki Scholars"),
                   ("Ils arrivent ensemble et repartent ensemble. À Cordoue, on peut régner sans armée pendant un mois, et sans eux pendant une semaine.",
                    "They arrive together and leave together. In Córdoba, one can reign without an army for a month, and without them for a week."),
                   ("Gagner la faveur des malikites, parfois au prix de l'éclat de la ville", "Win the favor of the Malikis, sometimes at the cost of the city's splendor"), ("Les faire asseoir", "Have Them Sit Down"),
                   "oumma_cordoba_story_trigger = yes\n", ds + "trigger_event = oumma_cordoba.0020\n", cost="piety = 100", years=3, ai=40, picture="decision_erudition", sort=93)
    dec += decision(S, "oumma_cordoba_works_decision", ("Embellir Cordoue", "Embellish Córdoba"),
                    ("Des rues pavées, éclairées la nuit, trois cents bains. Un voyageur du Nord a demandé quel jour de fête c'était.",
                     "Paved streets, lit at night, three hundred baths. A traveler from the north asked what feast day it was."),
                    ("Choisir une grande œuvre, une seule fois chacune", "Choose a great work, each of them only once"), ("Appeler les architectes", "Summon the Architects"),
                    "oumma_cordoba_story_trigger = yes\n", ds + "trigger_event = oumma_cordoba.0030\n", valid="short_term_gold >= major_gold_value", years=5, ai=50, picture="decision_castle_view", sort=92)
    dec += decision(S, "oumma_cordoba_proclaim_decision", ("Reprendre le titre des ancêtres", "Reclaim the Title of My Ancestors"),
                    ("Mes pères étaient califes à Damas quand ceux de Bagdad n'étaient que leurs assassins. Il ne me manque qu'un vendredi et un prêcheur qui n'ait pas peur.",
                     "My forefathers were caliphs in Damascus when those of Baghdad were merely their murderers. All I lack is a Friday, and a preacher who is not afraid."),
                    ("Devenir calife à Cordoue sans attendre", "Become caliph in Córdoba without waiting"), ("Que l'on dise mon nom", "Let My Name Be Spoken"),
                    "oumma_cordoba_story_trigger = yes\noumma_is_caliph_trigger = no\nexists = faith.religious_head_title\n",
                    ds + "trigger_event = oumma_cordoba.0040\n",
                    valid="custom_tooltip = {\n\ttext = oumma_cordoba_ready_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_cordoba\n\t\tvar:fuqaha >= 65\n\t\tvar:splendor >= 50\n\t}\n}\n",
                    cost="prestige = 500", years=3, ai=0, picture="decision_major_religion", sort=96)
    S.put("common/decisions/oumma_cordoba_decisions.txt", "\n" + dec)
    for k, fr, en in (
        (KEY, "Le calife de Cordoue", "The Caliph of Córdoba"),
        (KEY + "_desc", "Un prince traqué a jadis traversé la mer et planté un palmier. Ses descendants tiennent la plus belle ville d'Occident, au milieu de montagnes qui ne leur obéissent pas et de juristes qui ne leur pardonnent rien.",
         "A hunted prince once crossed the sea and planted a palm tree. His descendants hold the finest city of the West, amid mountains that do not obey them and jurists who forgive them nothing."),
        (NS + "_story_info", "Les malikites tiennent la rue et la loi, l'éclat de la ville tient le monde en respect, et ce qui sert l'un déplaît souvent à l'autre. Un jour, un secrétaire trop doué se rendra indispensable. Si la somme des deux jauges atteint alors 110, Cordoue entre dans son siècle d'or. Sinon, ses provinces partent.",
         "The Malikis hold the street and the law, the splendor of the city holds the world in awe, and what serves one often displeases the other. One day, a gifted secretary will make himself indispensable. If the two gauges then add up to 110, Córdoba enters its golden century. If not, its provinces break away."),
        (NS + "_figures_label", "Autour du trône", "Around the Throne"),
        (NS + "_fuqaha_label", "Faveur des malikites", "Favor of the Malikis"),
        (NS + "_fuqaha_label_tt", "Juges et juristes de l'école de Malik. Ils jugent les héritages, les marchés, et vous.", "Judges and jurists of the school of Malik. They judge inheritances, markets, and you."),
        (NS + "_splendor_label", "Éclat de Cordoue", "Splendor of Córdoba"),
        (NS + "_splendor_label_tt", "Livres, jardins, ambassades, et la crainte admirative des voisins.", "Books, gardens, embassies, and the awed respect of neighbors."),
        (NS + "_ready_tt", "Les malikites vous soutiennent (65) et l'éclat de Cordoue atteint 50", "The Malikis support you (65) and the splendor of Córdoba is at least 50"),
    ):
        S.text(k, fr, en)
    rows = (
        ("oumma_cordoba_library_modifier", "county_modifier_prosperity_positive", "prosperity_growth_factor = 0.2\nall_tax_mult = 0.1", "Quatre cent mille livres", "Four Hundred Thousand Books", "Le catalogue à lui seul remplit quarante-quatre cahiers.", "The catalogue alone fills forty-four notebooks."),
        ("oumma_cordoba_mosque_modifier", "county_modifier_opinion_positive", "popular_opinion_add = 20\nprosperity_growth_factor = 0.1", "La forêt de colonnes", "The Forest of Columns", "On y entre par un verger, et l'on continue sous les arcs comme si le verger n'avait pas de fin.", "One enters through an orchard and walks on under the arches, as if the orchard had no end."),
        ("oumma_cordoba_zahra_modifier", "prestige_positive", "court_grandeur_baseline_add = 5\nmonthly_prestige_gain_mult = 0.15\ndomain_tax_mult = -0.05", "Madinat al-Zahra", "Madinat al-Zahra", "Quatre mille colonnes, un bassin de mercure, et un ministère pour nourrir les poissons.", "Four thousand columns, a basin of quicksilver, and a ministry to feed the fish."),
        ("oumma_cordoba_water_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.15\npopular_opinion_add = 10", "Les canaux de la plaine", "Canals of the Plain", "L'eau arrive à l'heure, et un tribunal juge ceux qui la font attendre.", "The water arrives on time, and a court judges those who keep it waiting."),
        ("oumma_cordoba_school_modifier", "piety_positive", "clergy_opinion = 15\nmonthly_piety_gain_mult = 0.1\ndifferent_faith_opinion = -10", "La Loi de Malik", "The Law of Malik", "Une seule école, un seul livre, et des juges qui se ressemblent.", "One school, one book, and judges who look alike."),
        ("oumma_cordoba_open_modifier", "learning_positive", "learning = 2\ndifferent_faith_opinion = 10\nclergy_opinion = -10", "La ville des curieux", "City of the Curious", "On y traduit la nuit ce que l'on condamne le jour.", "What is condemned there by day is translated by night."),
        ("oumma_cordoba_clerk_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nlevy_size = 0.1\nmonthly_legitimacy_add = -0.3", "Le secrétaire s'occupe de tout", "The Secretary Sees to Everything", "Les dossiers avancent. On ne sait plus très bien qui les signe.", "The files move along. Nobody is quite sure who signs them anymore."),
        ("oumma_cordoba_slavs_modifier", "martial_positive", "men_at_arms_maintenance = -0.1\nknight_effectiveness_mult = 0.15\nvassal_opinion = -5", "Les gardes muets", "The Silent Guards", "Des esclaves venus du Nord, qui ne parlent pas arabe et n'ont donc pas d'amis.", "Slaves from the north, who speak no Arabic and so have no friends."),
        ("oumma_cordoba_golden_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.15\nmonthly_legitimacy_add = 0.5\ndomain_tax_mult = 0.05", "Le siècle d'or", "The Golden Century", "L'ornement du monde, a écrit une nonne qui n'y était jamais venue.", "The ornament of the world, wrote a nun who had never been there."),
        ("oumma_cordoba_bobastro_modifier", "martial_negative", "vassal_opinion = -5\nlevy_reinforcement_rate = -0.15", "Le rocher de Bobastro", "The Rock of Bobastro", "Une forteresse sur une montagne, et dedans un homme qui rit.", "A fortress on a mountain, and in it a man who laughs."),
        ("oumma_cordoba_dioscorides_modifier", "learning_positive", "learning = 1\nmonthly_prestige = 0.3", "Le Dioscoride de Constantinople", "The Dioscorides of Constantinople", "", ""),
    )
    S.put("common/modifiers/oumma_cordoba_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr or fr, den or en)
    S.put("common/on_action/oumma_cordoba_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_cordoba_begin } }
yearly_global_pulse = { on_actions = { oumma_cordoba_begin } }

oumma_cordoba_begin = {
	effect = { oumma_cordoba_start_effect = yes }
}

""" + "\n".join((
        pool("oumma_cordoba_emir_events", (150, "0"), *((100, f"oumma_cordoba.{n:04d}") for n in (11, 12, 13, 14, 15, 16))),
        pool("oumma_cordoba_caliph_events", (150, "0"), *((100, f"oumma_cordoba.{n:04d}") for n in (101, 102, 103, 104, 105, 106, 107, 108, 109))),
        pool("oumma_cordoba_clerk_events", (30, "0"), *((100, f"oumma_cordoba.{n:04d}") for n in (201, 202, 203, 204, 205, 206))))))


def person(role, name, age, faith, rite, culture, edu, trait):
    return (f"hidden_effect = {{\n\tscope:story = {{\n\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ var:{role} ?= {{ is_alive = yes }} }} }}\n"
            f"\t\t\toumma_cordoba_person_effect = {{ ROLE = {role} NAME = {name} AGE = {age} FAITH = {faith} RITE = {rite} CULTURE = {culture} EDUCATION = {edu} TRAIT = {trait} }}\n\t\t}}\n\t}}\n}}\n" + ref(role))


def events():
    ev = S.ev
    CADI = person("cadi", "oumma_person_mundhir_al_balluti", 48, "scope:host.faith", "scope:host.rite", "scope:host.culture", "education_learning_4", "just")
    DOC = person("physician", "oumma_person_hasdai_ibn_shaprut", 32, "faith:rabbinic_faith", "rite:rabbinism", "scope:host.culture", "education_diplomacy_4", "gregarious")
    CLERK = person("clerk", "Muhammad", 28, "scope:host.faith", "scope:host.rite", "scope:host.culture", "education_intrigue_4", "ambitious")
    REBEL = person("rebel", "Umar", 30, "scope:host.faith", "scope:host.rite", "scope:host.culture", "education_martial_3", "brave")
    # Il tient Bobastro : hors de la cour, au-dessus de Malaga.
    REBEL += "hidden_effect = {\n\tscope:rebel ?= {\n\t\tif = {\n\t\t\tlimit = { is_courtier_of = root }\n\t\t\tmove_to_pool_at = title:c_malaga.title_province\n\t\t}\n\t}\n}\n"

    ev(1, ("Le palmier", "The Palm Tree"),
       ("Il y a dans le jardin un palmier que mon ancêtre a planté de ses mains. Il était le dernier de sa famille ; on avait tué tous les autres à un banquet, et il avait traversé l'Euphrate à la nage pendant que son petit frère faisait demi-tour. Il disait à l'arbre : « Toi aussi, tu es loin de chez toi. » L'arbre est énorme à présent. À Bagdad, les petits-fils des assassins se font appeler califes. Ici, on dit seulement : l'émir.",
        "In the garden stands a palm tree that my ancestor planted with his own hands. He was the last of his family; all the others had been killed at a banquet, and he had swum the Euphrates while his little brother turned back. He used to tell the tree: \"You too are far from home.\" The tree is enormous now. In Baghdad, the grandsons of the murderers call themselves caliphs. Here, people merely say: the emir."),
       [
           opt("Un jour, on dira autre chose.", "One day, they will say something else.", E(5) + "add_prestige = medium_prestige_gain\n" + stress(ambitious="-medium"), 50),
           opt("Émir, c'est déjà beaucoup d'ennuis.", "Emir is trouble enough.", J(5) + "add_stress = minor_stress_loss\n", 40),
       ], left=("root", "sadness"), theme="family", bg="garden", trigger=GT,
       variants=(("oumma_is_caliph_trigger = yes",
                  "Il y a dans le jardin un palmier que mon ancêtre a planté de ses mains. Il était le dernier de sa famille ; on avait tué tous les autres à un banquet, et il avait traversé l'Euphrate à la nage pendant que son petit frère faisait demi-tour. Il disait à l'arbre : « Toi aussi, tu es loin de chez toi. » Aujourd'hui, c'est ici que l'on dit : le calife. L'arbre n'a pas l'air surpris.",
                  "In the garden stands a palm tree that my ancestor planted with his own hands. He was the last of his family; all the others had been killed at a banquet, and he had swum the Euphrates while his little brother turned back. He used to tell the tree: \"You too are far from home.\" Today it is here that people say: the caliph. The tree does not seem surprised."),))

    ev(90, ("Le serment du matin", "The Morning Oath"),
       ("La famille d'abord, par rang d'âge, puis les juges, puis les généraux. Quelques oncles serrent ma main un peu trop longtemps. Les malikites m'observent : ils ont enterré plusieurs princes et se souviennent des dettes de chacun. Dehors, l'appel à la prière monte de trois cents minarets, jamais tout à fait ensemble.",
        "The family first, in order of age, then the judges, then the generals. A few uncles hold my hand a little too long. The Malikis watch me: they have buried several princes, and remember what each of them owed. Outside, the call to prayer rises from three hundred minarets, never quite together."),
       [
           opt("Baiser la main du plus vieux des juges.", "Kiss the hand of the oldest judge.", J(15) + stress(arrogant="minor", humble="-minor"), 50),
           opt("Ouvrir le palais au peuple pendant trois jours.", "Open the palace to the people for three days.", pay("medium") + E(15) + legit("minor_legitimacy_gain"), 45, poor("medium"), can_pay("medium")),
           opt("Compter les oncles.", "Count the uncles.", "add_dread = medium_dread_gain\nadd_intrigue_lifestyle_xp = 500\n", 30),
       ], left=("root", "personality_honorable"), theme="crown", bg="throne_room", trigger=GT)

    # Les émirs --------------------------------------------------------------------------
    ev(10, ("Le rire sur la montagne", "Laughter on the Mountain"),
       ("Ses ancêtres étaient chrétiens, son père est musulman, et lui, cela dépend des saisons. [rebel.GetFirstName] a tué un homme dans une querelle, il a passé la mer, il est revenu. Il tient maintenant un nid d'aigle au-dessus de Malaga, et les villages montent à lui avec leurs plaintes contre mes percepteurs. On me dit qu'une femme peut y voyager seule, couverte de bijoux. Je n'en dirais pas autant de mes routes.",
        "His forefathers were Christians, his father is a Muslim, and he himself depends on the season. [rebel.GetFirstName] killed a man in a quarrel, fled across the sea, and came back. He now holds an eagle's nest above Malaga, and the villages climb up to him with their complaints against my tax collectors. They say a woman can travel there alone, covered in jewels. I could not say as much for my own roads."),
       [
           opt("Une armée, avant qu'il n'y ait une histoire à raconter.", "An army, before there is a story to tell.",
               pay("medium") + S.duel(10, "a", "martial", "scope:rebel", ("Il descend, enchaîné, et il plaisante", "He comes down, in chains, and makes jokes", E(15) + "add_prestige = major_prestige_gain\nhard_imprison_character_effect = {\n\tTARGET = scope:rebel\n\tIMPRISONER = root\n}\n"),
                      ("L'armée revient sans ses chevaux", "The army comes back without its horses", E(-10) + cmod("oumma_cordoba_bobastro_modifier", 15) + flag("bobastro"))), 45, poor("medium"), can_pay("medium")),
           opt("Lui offrir une charge dans ma garde.", "Offer him a post in my guard.", S.duel(10, "b", "diplomacy", "scope:rebel",
                      ("Il sert deux ans, et c'est votre meilleur officier", "He serves for two years, and is your finest officer", E(10) + "add_courtier = scope:rebel\n" + like("rebel", "respect", 40) + flag("rebel_served")),
                      ("Il part au bout d'une semaine. On lui servait du pain rassis", "He leaves within the week. They were serving him stale bread", E(-5) + cmod("oumma_cordoba_bobastro_modifier", 15) + flag("bobastro"))), 40),
           opt("Juger mes percepteurs.", "Put my tax collectors on trial.", "remove_short_term_gold = minor_gold_value\n" + J(15) + legit("minor_legitimacy_gain") + stress(just="-medium", greedy="minor"), 35),
       ], left=("root", "anger"), right=("scope:rebel", "laugh"), theme="war", bg="wilderness_mountains", trigger=GT, immediate=REBEL)

    ev(11, ("Le livre venu d'Orient", "The Book from the East"),
       ("Baqi est revenu de Bagdad avec un âne chargé de traditions du Prophète que personne ici n'avait lues. Il les enseigne, et l'on se bouscule. Les malikites sont à ma porte, tous, et ils veulent sa tête. Leur argument est simple : si l'on commence à lire les sources, chacun voudra juger par lui-même. J'ai fait apporter le livre. Je le feuillette depuis une heure, et ils attendent debout.",
        "Baqi has come back from Baghdad with a donkey laden with traditions of the Prophet that nobody here had read. He teaches them, and people jostle to listen. The Malikis are at my door, all of them, and they want his head. Their argument is simple: if people begin to read the sources, everyone will want to judge alone. I have had the book brought to me. I have been turning its pages for an hour, and they are waiting on their feet."),
       [
           opt("« Qu'on m'en fasse une copie. Et toi, Baqi, continue. »", "\"Have a copy made for me. And you, Baqi, carry on.\"", E(20) + J(-20) + cmod("oumma_cordoba_open_modifier", 20) + stress(zealous="medium"), 45, "ai_value_modifier = { ai_rationality = 0.4 }"),
           opt("Le livre au feu, l'homme en exil.", "The book to the fire, the man into exile.", J(25) + E(-15) + cmod("oumma_cordoba_school_modifier", 20), 35, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("Un débat. Que chacun apporte ses preuves et un coussin.", "A debate. Let everyone bring proofs, and a cushion.",
               S.duel(11, "c", "learning", "decent_skill_rating", ("Ils sortent fâchés, mais ensemble", "They leave angry, but together", J(10) + E(10)), ("On se jette les coussins", "The cushions fly", J(-10) + "add_prestige = minor_prestige_loss\n")), 35),
       ], left=("root", "page_flipping"), theme="debate", bg="study", trigger=GT + "current_date < 889.1.1", once=True)

    ev(12, ("L'homme aux plumes", "The Man with Feathers"),
       ("Ibn Firnas a cousu des plumes de vautour sur de la soie, il est monté sur la colline, et il a sauté. Je l'ai vu voler. Je le jure devant Dieu : il a volé, le temps de dire une prière. Puis il a rencontré le sol. Il a soixante-cinq ans et deux côtes cassées, et il dicte déjà : il avait oublié la queue. « Les oiseaux se posent sur leur queue », répète-t-il, furieux.",
        "Ibn Firnas sewed vulture feathers onto silk, climbed the hill, and jumped. I saw him fly. I swear it before God: he flew, for the length of a prayer. Then he met the ground. He is sixty-five, with two broken ribs, and he is already dictating: he had forgotten the tail. \"Birds land on their tails,\" he keeps repeating, furious."),
       [
           opt("De la soie, des plumes, et tout ce qu'il voudra.", "Silk, feathers, and anything he likes.", pay("minor") + E(20) + J(-5), 50, "", can_pay("minor")),
           opt("Interdire le ciel aux vieillards.", "Forbid the sky to old men.", J(10) + E(-5) + stress(compassionate="-minor"), 30),
           opt("Lui demander ce qu'il a vu.", "Ask him what he saw.", E(10) + "add_stress = major_stress_loss\nadd_learning_lifestyle_xp = 750\n" + stress(patient="-minor"), 40),
       ], left=("root", "admiration"), theme="learning", bg="garden", trigger=GT + "current_date >= 870.1.1\ncurrent_date < 888.1.1", once=True)

    ev(13, ("Le tapis de l'exécution", "The Execution Rug"),
       ("Mon frère a comploté, dit la lettre. Mon frère n'a pas comploté, dit mon frère. Dans ma famille, on déroule un certain tapis de cuir, et la question ne se pose plus. L'usage est ancien. Il a épargné bien des guerres civiles à ce pays, m'explique le vizir, et il ajoute que les princes qui ne l'ont pas suivi n'ont malheureusement pas laissé de mémoires.",
        "My kinsman plotted, says the letter. My kinsman did not plot, says my kinsman. In my family, a certain leather rug is unrolled, and the question no longer arises. It is an old custom. It has spared this country many a civil war, the vizier explains, adding that the princes who failed to follow it have, sadly, left no memoirs."),
       [
           opt("Ranger ce tapis. Pour toujours.", "Put that rug away. For good.", J(10) + legit("medium_legitimacy_gain") + "add_character_modifier = { modifier = oumma_claim_hunted_modifier years = 5 }\n" + stress(compassionate="-major", paranoid="major"), 50),
           opt("Le dérouler devant lui. Et l'écouter encore une fois.", "Unroll it before him. And hear him once more.",
               S.duel(13, "b", "intrigue", "decent_skill_rating", ("Il donne trois noms, et garde sa tête", "He gives three names, and keeps his head", "add_dread = medium_dread_gain\nadd_prestige = medium_prestige_gain\n"), ("Il se tait, et vous ne saurez jamais", "He keeps silent, and you will never know", "add_stress = major_stress_gain\n")), 40),
       ], left=("root", "paranoia"), theme="family", bg="corridor_night", trigger=GT, once=True)

    ev(14, ("Le chemin de Saragosse", "The Road to Zaragoza"),
       ("À la frontière du Nord, les seigneurs portent mes robes d'honneur et font ce qu'ils veulent. Le vieux Musa, de la famille des Banu Qasi, se faisait appeler « le troisième roi d'Espagne ». Il est mort, mais ses fils ont gardé la formule. Ils envoient l'impôt quand il a plu. Cette année, ils ont envoyé un cheval.",
        "On the northern frontier, the lords wear my robes of honor and do as they please. Old Musa, of the Banu Qasi, used to have himself called \"the third king of Spain\". He is dead, but his sons have kept the phrase. They send the taxes when it has rained. This year they sent a horse."),
       [
           opt("Aller les voir, avec dix mille hommes, pour les remercier du cheval.", "Pay them a visit, with ten thousand men, to thank them for the horse.", pay("medium") + E(15) + "add_dread = medium_dread_gain\nadd_prestige = medium_prestige_gain\n", 45, poor("medium"), can_pay("medium")),
           opt("Garder un de leurs fils à ma cour. Il aime les études.", "Keep one of their sons at my court. The boy loves his studies.", E(5) + legit("minor_legitimacy_gain") + stress(compassionate="minor"), 45),
           opt("C'est un très beau cheval.", "It is a very fine horse.", E(10) + "add_stress = medium_stress_loss\nadd_prestige = minor_prestige_loss\n", 25),
       ], left=("root", "eyeroll"), theme="realm", bg="courtyard", trigger=GT, once=True)

    ev(15, ("Une prière sous la fenêtre", "A Prayer Beneath the Window"),
       ("La sécheresse dure depuis dix-huit mois. Les malikites conduisent la prière pour la pluie sur le parvis, sous mes fenêtres, et leur sermon parle beaucoup de la responsabilité des princes. Le grenier du palais est plein. Tout le monde le sait. Le sermon ne le mentionne pas : il mentionne qu'il ne le mentionne pas.",
        "The drought has lasted eighteen months. The Malikis are leading the prayer for rain on the square, beneath my windows, and their sermon has a good deal to say about the duties of princes. The palace granary is full. Everyone knows it. The sermon does not mention it: it mentions that it is not mentioning it."),
       [
           opt("Ouvrir le grenier, et prier au dernier rang.", "Open the granary, and pray in the last row.", pay("medium") + J(25) + "add_piety = major_piety_gain\n" + stress(arrogant="medium", humble="-medium", greedy="medium"), 50, "", can_pay("medium")),
           opt("Creuser. Des puits, des canaux, dix ans de travaux.", "Dig. Wells, canals, ten years of works.", pay("major") + E(20) + J(5) + city("oumma_cordoba_water_modifier", 50), 45, poor("major"), can_pay("major")),
           opt("Fermer la fenêtre.", "Close the window.", J(-20) + E(-5), 15),
       ], left=("root", "shame"), theme="faith", bg="courtyard", trigger=GT, once=True)

    ev(16, ("Le retour de Bobastro", "Back to Bobastro"),
       ("[rebel.GetFirstName|U] est toujours sur son rocher. Il s'est fait baptiser, dit-on, et la moitié de ses hommes sont rentrés chez eux dans la nuit. Il a grossi. Il a fait savoir, par un berger, qu'il jouerait bien aux échecs avec moi un de ces jours, s'il n'y avait pas cette histoire de guerre.",
        "[rebel.GetFirstName|U] is still on his rock. He has had himself baptized, they say, and half his men went home overnight. He has grown fat. He has let it be known, through a shepherd, that he would enjoy a game of chess with me one of these days, were it not for this business of the war."),
       [
           opt("Monter, avec un échiquier et une armée.", "Climb up, with a chessboard and an army.",
               S.duel(16, "a", "martial", "scope:rebel", ("Mat. Il descend avec vous, et rit encore", "Checkmate. He comes down with you, still laughing", E(25) + J(10) + "add_prestige = massive_prestige_gain\nremove_character_modifier = oumma_cordoba_bobastro_modifier\n"), ("Il gagne la partie, et garde le rocher", "He wins the game, and keeps the rock", E(-5) + "add_stress = medium_stress_gain\n"), base=60), 60),
           opt("Attendre. Les rochers ne vieillissent pas, les hommes si.", "Wait. Rocks do not age; men do.", J(5) + "add_stress = minor_stress_loss\n", 35),
       ], left=("root", "personality_bold"), right=("scope:rebel", "personality_content"), theme="war", bg="wilderness_mountains", trigger=GT + alive("rebel") + "scope:story = { has_variable = bobastro }", immediate=ref("rebel"), once=True)

    ev(20, ("Les malikites sont assis", "The Malikis Are Seated"),
       ("Ils sont neuf, ils ont l'âge de leurs manteaux. L'agneau refroidit. Ils ont une liste : les vendeurs de vin près de la mosquée, un philosophe, l'héritage d'une veuve, le prix du pain, et la longueur de mes manches. Je les soupçonne d'avoir mis les manches pour que je puisse céder sur quelque chose.",
        "There are nine of them, each as old as his coat. The lamb is getting cold. They have a list: the wine sellers near the mosque, a philosopher, a widow's inheritance, the price of bread, and the length of my sleeves. I suspect they added the sleeves so that I could give way on something."),
       [
           opt("Le pain et la veuve. Aujourd'hui.", "The bread and the widow. Today.", pay("minor") + J(15) + stress(just="-minor", generous="-minor"), 50, "", can_pay("minor")),
           opt("Le philosophe.", "The philosopher.", J(20) + E(-15) + cmod("oumma_cordoba_school_modifier", 10), 30),
           opt("Les manches.", "The sleeves.", S.duel(20, "c", "diplomacy", "decent_skill_rating", ("Un silence, puis neuf vieillards rient aux larmes", "A silence, then nine old men laugh until they cry", J(20) + "add_stress = medium_stress_loss\n"), ("Personne ne rit", "Nobody laughs", J(-10))), 35),
       ], left=("root", "obsequious_bow"), theme="faith", bg="council_chamber", trigger=GT)

    done = lambda v: f"scope:story = {{ NOT = {{ has_variable = {v} }} }}\nshort_term_gold >= major_gold_value"  # noqa: E731
    ev(30, ("Les plans sur la table", "Plans on the Table"),
       ("L'architecte a apporté quatre rouleaux et une orange. L'orange sert à tenir le quatrième, qui se referme tout seul. « Chacun est possible, dit-il. Chacun est ruineux. On se souviendra de vous pour l'un d'eux, et l'on vous reprochera les trois autres. »",
        "The architect has brought four scrolls and an orange. The orange is there to hold down the fourth, which keeps rolling itself up. \"Each of them is possible,\" he says. \"Each of them is ruinous. You will be remembered for one, and blamed for the other three.\""),
       [
           opt("La bibliothèque. Tous les livres du monde, et un chat contre les souris.", "The library. Every book in the world, and a cat for the mice.", pay("major") + E(20) + J(-5) + city("oumma_cordoba_library_modifier", 150) + flag("library"), 50, "", done("library")),
           opt("La mosquée. Vingt arcs de plus, et de l'or autour du mihrab.", "The mosque. Twenty more arches, and gold around the prayer niche.", pay("major") + J(20) + E(10) + city("oumma_cordoba_mosque_modifier", 150) + flag("mosque") + "add_piety = major_piety_gain\n", 50, "", done("mosque")),
           opt("L'eau. Des canaux, des roues, un tribunal pour les gouttes.", "The water. Canals, wheels, a court for the drops.", pay("major") + E(10) + J(10) + city("oumma_cordoba_water_modifier", 100) + flag("water"), 40, "", done("water")),
           opt("Les gardes du Nord. Une beauté d'un autre genre.", "The guards from the north. Beauty of another kind.", pay("major") + E(5) + cmod("oumma_cordoba_slavs_modifier", 30) + flag("slavs") + "create_maa_regiment = {\n\ttype = armored_footmen\n\tcheck_can_recruit = no\n\tsize = 3\n}\n", 35, "", done("slavs")),
           opt("Garder l'orange.", "Keep the orange.", "add_stress = minor_stress_loss\n", 5),
       ], left=("root", "survey"), theme="stewardship", bg="study", trigger=GT)

    ev(40, ("Le mot de trop", "The Word Too Many"),
       ("Le prêcheur est monté en chaire avec, dans sa manche, un papier plié en huit. Il l'a lu si bas que les premiers rangs se sont penchés. Puis il l'a relu, plus fort, et le mot est parti sous les arcs, de colonne en colonne : calife. Il n'y a eu ni foudre ni tremblement de terre. Quelqu'un, tout au fond, a toussé. Un vieux malikite m'a demandé, en sortant, si j'avais prévenu Bagdad.",
        "The preacher climbed into the pulpit with a paper folded eight times in his sleeve. He read it so softly that the front rows leaned forward. Then he read it again, louder, and the word went off beneath the arches, from column to column: caliph. There was no lightning, no earthquake. Someone, far at the back, coughed. An old Maliki asked me on the way out whether I had told Baghdad."),
       [
           opt("Bagdad l'apprendra. Par une ambassade, avec un cadeau.", "Baghdad will hear of it. From an embassy, bearing a gift.", S.tip("proclaimed", "Vous devenez calife à Cordoue, rival de celui de Bagdad.", "You become caliph in Córdoba, rival to the one in Baghdad.", "set_global_variable = { name = oumma_rival_umayyad_done value = yes }\noumma_rival_proclaim_effect = yes\n") + E(15) + J(5) + "add_prestige = major_prestige_gain\n", 60),
           opt("Le papier était une plaisanterie. Repliez-le.", "The paper was a joke. Fold it up again.", J(-10) + "add_prestige = medium_prestige_loss\nadd_stress = medium_stress_loss\n", 5),
       ], left=("root", "personality_bold"), theme="crown", bg="temple", trigger=GT + "oumma_is_caliph_trigger = no\nexists = faith.religious_head_title")

    # Les califes ------------------------------------------------------------------------
    ev(100, ("Une ville pour al-Zahra", "A City for al-Zahra"),
       ("Une concubine est morte en laissant une fortune pour racheter des captifs. On a cherché des captifs dans tout le Nord, et l'on n'en a pas trouvé : j'avais trop bien gagné mes guerres. Alors al-Zahra m'a dit : « Bâtis-moi une ville. » Elle riait. J'ai regardé la montagne, à une lieue d'ici. J'ai cessé de l'écouter rire ; je comptais les colonnes.",
        "A concubine died, leaving a fortune to ransom captives. They searched the whole north for captives, and found none: I had won my wars too well. So al-Zahra said to me: \"Build me a city.\" She was laughing. I looked at the mountain, a league from here. I stopped hearing her laugh; I was counting columns."),
       [
           opt("Dix mille ouvriers. Demain.", "Ten thousand workmen. Tomorrow.", pay("major") + E(30) + J(-10) + cmod("oumma_cordoba_zahra_modifier", 60) + flag("zahra"), 60, poor("major"), can_pay("major")),
           opt("Un pavillon, et un jardin d'amandiers.", "A pavilion, and a garden of almond trees.", pay("minor") + E(10) + "add_stress = medium_stress_loss\n", 45, "", can_pay("minor")),
           opt("Que cette fortune aille aux orphelins.", "Let the fortune go to the orphans.", J(20) + "add_piety = major_piety_gain\n" + stress(generous="-medium"), 35),
       ], left=("root", "survey"), theme="crown", bg="garden", trigger=GT)

    ev(101, ("Trois vendredis", "Three Fridays"),
       ("J'ai manqué la prière trois vendredis de suite. Il y avait le plafond de la grande salle à surveiller, avec des tuiles d'or et d'argent. [cadi.GetFirstName|U] est monté en chaire devant toute la ville et il a récité : « Bâtirez-vous sur chaque colline un monument par vanité ? » Il l'a récité en me regardant. Tout Cordoue s'est mise à pleurer, et le pire est que moi aussi.",
        "I missed prayers three Fridays in a row. There was the ceiling of the great hall to watch over, with its tiles of gold and silver. [cadi.GetFirstName|U] climbed into the pulpit before the whole city and recited: \"Will you build on every hill a monument to your vanity?\" He recited it looking at me. All of Córdoba began to weep, and the worst of it is that so did I."),
       [
           opt("Faire recouvrir le plafond d'argile.", "Have the ceiling covered with clay.", J(30) + E(-10) + "add_piety = major_piety_gain\n" + like("cadi", "respect", 40) + stress(arrogant="major", humble="-major"), 45),
           opt("Ne plus jamais prier derrière lui. Mais le garder.", "Never again pray behind him. But keep him.", J(10) + like("cadi", "respect", 20) + stress(just="-medium", stubborn="-minor"), 45),
           opt("Changer de juge.", "Change judges.", J(-30) + E(10) + "scope:cadi = { move_to_pool = yes }\n" + "add_dread = minor_dread_gain\n", 20, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
       ], left=("root", "shame"), right=("scope:cadi", "preaching"), theme="faith", bg="temple", trigger=GT + "scope:story = { has_variable = zahra }", immediate=CADI, once=True)

    ev(102, ("Le bassin de mercure", "The Basin of Quicksilver"),
       ("L'ambassadeur des Francs a traversé onze salles. Dans chacune, il a pris un officier pour moi et s'est prosterné. Dans la douzième, il n'y a qu'un homme assis par terre, avec un livre, un sabre et un feu. C'est moi. Sur un geste, un esclave remue le bassin de mercure, et le soleil se met à courir sur les murs comme un animal. L'ambassadeur croit que le palais bouge.",
        "The Frankish ambassador has walked through eleven halls. In each, he took some officer for me, and threw himself to the ground. In the twelfth there is only one person, sitting on the floor with a book, a sword and a fire. It is I. At a sign, a slave stirs the basin of quicksilver, and the sun begins to run along the walls like an animal. The ambassador believes the palace is moving."),
       [
           opt("Le laisser le croire.", "Let him believe it.", E(20) + "add_prestige = major_prestige_gain\nadd_dread = minor_dread_gain\n", 50),
           opt("L'inviter à s'asseoir par terre, et parler de ses enfants.", "Invite him to sit on the floor, and ask about his children.", E(10) + "add_prestige = medium_prestige_gain\nadd_diplomacy_lifestyle_xp = 1000\n" + stress(gregarious="-medium", shy="minor"), 45),
       ], left=("root", "personality_cynical"), theme="diplomacy", bg="throne_room", trigger=GT, once=True)

    ev(103, ("Un livre en grec", "A Book in Greek"),
       ("L'empereur de Constantinople m'envoie un traité des plantes, avec des images si justes que mon jardinier a salué la mandragore. Personne ici ne lit le grec. [physician.GetFirstName], qui est juif, médecin, et connaît tout le monde, propose de faire venir un moine. Il le traduirait en latin ; un autre, du latin en arabe ; et lui goûterait les plantes, pour vérifier.",
        "The emperor in Constantinople has sent me a treatise on plants, with pictures so true that my gardener greeted the mandrake. Nobody here reads Greek. [physician.GetFirstName], who is a Jew, a physician, and knows everyone, suggests sending for a monk. The monk would turn it into Latin; another, from Latin into Arabic; and he himself would taste the plants, to make sure."),
       [
           opt("Faites venir le moine. Et prévoyez un second médecin.", "Send for the monk. And have a second physician at hand.", pay("minor") + E(20) + J(-5) + like("physician", "grateful", 30) +
               S.tip("book", "Vous gardez le livre.", "You keep the book.", artifact(S, "oumma_cordoba_dioscorides", "miscellaneous", "book", 70, ("Le Dioscoride de Constantinople", "The Dioscorides of Constantinople"),
                     ("Six cents plantes peintes. Dans la marge, trois écritures en trois langues se disputent au sujet du pavot.", "Six hundred painted plants. In the margin, three hands in three languages are arguing about the poppy."))), 60, "", can_pay("minor")),
           opt("[physician.GetFirstName|U] fera mieux : il sera mon ambassadeur.", "[physician.GetFirstName|U] will do better: he will be my ambassador.", E(15) + "add_prestige = medium_prestige_gain\n" + like("physician", "grateful", 60) + J(-10) + flag("jewish_vizier"), 40),
           opt("Le livre de Dieu suffit aux malades.", "God's book is enough for the sick.", J(15) + E(-10), 15, "ai_value_modifier = { ai_zeal = 0.5 }"),
       ], left=("root", "page_flipping"), right=("scope:physician", "personality_rational"), theme="learning", bg="study", trigger=GT, immediate=DOC, once=True)

    ev(104, ("Le roi trop gros", "The King Who Was Too Fat"),
       ("Le roi du León a perdu son trône parce qu'il ne pouvait plus monter à cheval. Sa grand-mère, qui gouverne la Navarre et qui n'a peur de rien, l'amène à Cordoue, à pied, pour qu'on le fasse maigrir. [physician.GetFirstName] le regarde comme un architecte regarde une montagne. « Quarante jours, dit-il. Il me maudira les trente premiers. »",
        "The king of León has lost his throne because he could no longer mount a horse. His grandmother, who rules Navarre and fears nothing, is bringing him to Córdoba, on foot, to be made thin. [physician.GetFirstName] looks at him the way an architect looks at a mountain. \"Forty days,\" he says. \"He will curse me for the first thirty.\""),
       [
           opt("Soignez-le. Puis nous lui rendrons son trône, contre dix forteresses.", "Cure him. Then we will give him back his throne, in return for ten fortresses.", E(25) + "add_gold = major_gold_value\nadd_prestige = major_prestige_gain\n", 60),
           opt("Soignez-le. C'est tout.", "Cure him. That is all.", E(15) + J(5) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium"), 35),
           opt("Le peser en public.", "Weigh him in public.", E(5) + "add_dread = minor_dread_gain\nadd_stress = medium_stress_loss\n" + stress(compassionate="medium", sadistic="-medium"), 15),
       ], left=("root", "disbelief"), right=("scope:physician", "interested"), theme="diplomacy", bg="throne_room", trigger=GT, immediate=DOC, once=True)

    ev(105, ("Les gens de la montagne", "The People on the Mountain"),
       ("Ibn Masarra est mort depuis longtemps, mais ses disciples vivent toujours dans l'ermitage, jeûnent, étudient, et ne demandent rien à personne. C'est cela qui inquiète les malikites. On a trouvé chez eux des livres où l'âme remonte vers Dieu sans passer par un juge. On les accuse de penser. On me demande un décret.",
        "Ibn Masarra has been dead for a long time, but his disciples still live in the hermitage, fast, study, and ask nothing of anyone. That is what worries the Malikis. Books have been found there in which the soul climbs back to God without going through a judge. They are accused of thinking. I am asked for a decree."),
       [
           opt("Le décret. Lu dans chaque mosquée.", "The decree. Read in every mosque.", J(25) + E(-15) + cmod("oumma_cordoba_school_modifier", 25) + stress(compassionate="minor", zealous="-minor"), 45, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("Qu'ils brûlent leurs livres eux-mêmes, et qu'on les laisse vivre.", "Let them burn their own books, and be left to live.", J(10) + E(-5), 40),
           opt("Monter les voir, un soir, sans escorte.", "Go up to see them, one evening, without an escort.", J(-20) + E(10) + "add_stress = major_stress_loss\nadd_learning_lifestyle_xp = 1500\n" + stress(zealous="medium", cynical="-minor"), 25),
       ], left=("root", "thinking"), theme="faith", bg="council_chamber", trigger=GT, once=True)

    ev(106, ("Le catalogue", "The Catalogue"),
       ("J'ai des agents en Égypte, à Damas, à Bagdad, et ils ont ordre de payer n'importe quel prix. Un livre écrit en Perse m'est arrivé avant d'être lu en Perse. Le bibliothécaire, une femme nommée Lubna, tient le catalogue de mémoire et me reprend sur mes citations. Ce matin, je me suis aperçu que j'avais passé la nuit à annoter une généalogie, et qu'une délégation de généraux dormait dans l'antichambre.",
        "I have agents in Egypt, in Damascus, in Baghdad, with orders to pay any price. A book written in Persia reached me before it was read in Persia. The librarian, a woman named Lubna, knows the catalogue by heart and corrects my quotations. This morning I realized that I had spent the night annotating a genealogy, and that a delegation of generals was asleep in the antechamber."),
       [
           opt("Encore une page.", "One more page.", E(25) + "add_learning_lifestyle_xp = 2000\nadd_prestige = medium_prestige_loss\n" + stress(diligent="-minor"), 45),
           opt("Ouvrir vingt-sept écoles gratuites pour les pauvres.", "Open twenty-seven free schools for the poor.", pay("major") + E(20) + J(15) + city("oumma_cordoba_library_modifier", 80) + flag("library"), 45, poor("major"), can_pay("major")),
           opt("Recevoir les généraux, avec de l'encre sur le nez.", "Receive the generals, with ink on my nose.", E(5) + "add_martial_lifestyle_xp = 750\nadd_stress = minor_stress_gain\n", 35),
       ], left=("root", "reading"), theme="learning", bg="study", trigger=GT, once=True)

    ev(107, ("La vigne du calife", "The Caliph's Vines"),
       ("J'ai voulu arracher toutes les vignes du pays, par piété. Le conseil m'a fait remarquer qu'on fait aussi du vin avec les figues. Et avec les dattes, le miel, le blé. À la fin, un vieux malikite a suggéré, la mort dans l'âme, que l'on commence peut-être par la cave du palais.",
        "I wanted to uproot every vine in the country, out of piety. My council pointed out that wine is also made from figs. And from dates, honey, wheat. In the end an old Maliki suggested, with a heavy heart, that we might perhaps begin with the palace cellar."),
       [
           opt("La cave, alors. Entièrement.", "The cellar, then. All of it.", J(20) + "add_piety = major_piety_gain\n" + stress(drunkard="major", temperate="-medium", gluttonous="medium"), 45),
           opt("Les vignes restent. Les ivrognes paieront une amende pour les hôpitaux.", "The vines stay. Drunkards will pay a fine to the hospitals.", E(5) + J(-5) + "add_gold = medium_gold_value\n", 45),
           opt("Inviter le vieux malikite à goûter, avant qu'on jette.", "Invite the old Maliki to a tasting, before it is poured away.", S.chances(107, "c", (30, "", "Il goûte, et n'en parlera jamais", "He tastes, and will never speak of it", J(20) + "add_stress = medium_stress_loss\n"), (70, "", "Il en parle vendredi", "He speaks of it on Friday", J(-20) + "add_prestige = minor_prestige_loss\n")), 15),
       ], left=("root", "drink_goblet"), theme="faith", bg="garden", trigger=GT, once=True)

    ev(108, ("Ceux qui ne parlent pas", "Those Who Do Not Speak"),
       ("On les achète enfants aux marchands du Nord. Blonds, muets faute d'arabe, ils gardent mes portes, mes caisses et mes secrets. Ils sont maintenant des milliers, ils ont des palais et des clients, et quelques-uns ont écrit de fort bons vers. Un cousin me rappelle qu'à Samarra, les Turcs aussi avaient commencé par garder les portes.",
        "They are bought as children from the merchants of the north. Fair-haired, mute for want of Arabic, they guard my doors, my coffers and my secrets. There are thousands of them now, with palaces and clients, and a few have written very good verse. A kinsman reminds me that in Samarra, the Turks also began by guarding doors."),
       [
           opt("Ils n'ont que moi. Cela me suffit.", "They have only me. That is enough.", cmod("oumma_cordoba_slavs_modifier", 25) + E(5) + stress(trusting="-minor", paranoid="medium"), 45),
           opt("Partager les portes : un Slave, un Berbère, un Arabe.", "Share the doors: one Slav, one Berber, one Arab.", legit("minor_legitimacy_gain") + J(5) + "add_stress = minor_stress_gain\n", 45),
           opt("Publier leurs vers.", "Publish their verse.", E(15) + "add_prestige = minor_prestige_gain\n", 30),
       ], left=("root", "worry"), theme="court", bg="corridor_day", trigger=GT, once=True)

    ev(109, ("Le nom de l'autre", "The Other One's Name"),
       ("De l'autre côté de la mer, un homme qui se dit descendant de Fatima se fait appeler calife, lui aussi. Ses missionnaires passent le détroit avec des sacs d'épices et des questions. Il m'écrit pour m'insulter. Je lui ai fait répondre, en une ligne : « Tu nous connais, c'est pourquoi tu nous insultes. Si nous te connaissions, nous te répondrions. »",
        "Across the sea, a man who claims descent from Fatima is calling himself caliph as well. His missionaries cross the strait with sacks of spices and questions. He writes to insult me. I have sent him a one-line reply: \"You know who we are, and so you insult us. If we knew who you were, we would answer.\""),
       [
           opt("Et j'envoie de l'or aux Berbères qui ne l'aiment pas.", "And I am sending gold to the Berbers who dislike him.", pay("medium") + E(10) + J(10) + "add_prestige = medium_prestige_gain\n", 50, poor("medium"), can_pay("medium")),
           opt("Que les malikites réfutent ses missionnaires, un par un.", "Let the Malikis refute his missionaries, one by one.", J(20) + E(-5) + "add_piety = medium_piety_gain\n", 45),
           opt("La phrase était assez bonne. N'ajoutons rien.", "It was a good enough line. Let us add nothing.", E(10) + "add_stress = minor_stress_loss\n", 30),
       ], left=("root", "personality_cynical"), theme="diplomacy", bg="study", trigger=GT + "title:d_shiite.holder ?= { is_landed = yes }", once=True)

    # Le secrétaire -----------------------------------------------------------------------
    ev(200, ("Un secrétaire doué", "A Gifted Secretary"),
       ("Il écrivait des lettres pour les illettrés, à la porte du palais. Puis on lui a confié un domaine, puis la monnaie, puis l'héritage d'une princesse. [clerk.GetFirstName] n'oublie aucun nom. Il a offert à la mère du calife un petit palais en argent, si beau que la rue s'est arrêtée pour le voir passer. Il dit à ses amis, pour rire, quelle charge il leur donnera quand il gouvernera. Ils se souviendront d'avoir ri.",
        "He used to write letters for the illiterate, at the palace gate. Then he was given an estate to run, then the mint, then a princess's inheritance. [clerk.GetFirstName] never forgets a name. He gave the caliph's mother a small palace made of silver, so lovely that the street stood still to watch it go by. For a joke, he tells his friends which post he will give them when he rules. They will remember having laughed."),
       [
           opt("Le laisser travailler. Tout marche mieux depuis qu'il est là.", "Let him work. Everything runs better since he came.", cmod("oumma_cordoba_clerk_modifier", 20) + E(10) + like("clerk", "grateful", 30) + flag("clerk_trusted"), 55),
           opt("L'envoyer compter les chevaux au Maroc.", "Send him to count horses across the strait.", E(-5) + J(5) + like("clerk", "annoyed", -20), 30),
           opt("Demander d'où vient l'argent du petit palais.", "Ask where the silver for the little palace came from.",
               S.duel(200, "c", "stewardship", "scope:clerk", ("Du mien. Il s'excuse avec beaucoup d'élégance", "From me. He apologizes with great elegance", E(5) + "add_gold = medium_gold_value\n" + like("clerk", "scared", 10) + flag("clerk_checked")), ("Les comptes sont parfaits. C'est bien cela qui m'inquiète", "The accounts are perfect. That is precisely what worries me", like("clerk", "insult", -20))), 35),
       ], left=("root", "interested"), right=("scope:clerk", "obsequious_bow"), theme="court", bg="courtyard", trigger=GT, immediate=CLERK)

    ev(201, ("Le bûcher de la bibliothèque", "The Library Pyre"),
       ("[clerk.GetFirstName|U] a besoin des malikites, et les malikites ont besoin d'un feu. Il propose de leur ouvrir la bibliothèque : qu'ils en retirent ce qui leur déplaît. Astronomie, logique, un traité sur les ombres. Il a copié le Coran entier de sa propre main, et il porte cette copie avec lui en campagne. Il connaît aussi, je crois, tous les livres de la liste. Il les a lus.",
        "[clerk.GetFirstName|U] needs the Malikis, and the Malikis need a fire. He proposes to open the library to them: let them remove whatever displeases them. Astronomy, logic, a treatise on shadows. He has copied out the whole Quran in his own hand, and carries it with him on campaign. I believe he also knows every book on the list. He has read them."),
       [
           opt("Allumez.", "Light it.", J(35) + E(-30) + cmod("oumma_cordoba_school_modifier", 30) + "add_stress = medium_stress_gain\n", 40),
           opt("Jamais. Fermez les portes et donnez-moi la clé.", "Never. Close the doors and give me the key.", J(-20) + E(20) + like("clerk", "annoyed", -20) + stress(brave="-minor"), 35),
           opt("Brûlez les reliures. Sauvez les pages.", "Burn the bindings. Save the pages.",
               S.duel(201, "c", "intrigue", "scope:clerk", ("Il a compris, et ne dit rien", "He understood, and says nothing", J(15) + E(5)), ("Il a compris, et l'a dit", "He understood, and said so", J(-15) + E(-10))), 35),
       ], left=("root", "grief"), right=("scope:clerk", "personality_callous"), theme="learning", bg="burning_building", trigger=GT + alive("clerk"), immediate=ref("clerk"), once=True)

    ev(202, ("Les cloches de Compostelle", "The Bells of Compostela"),
       ("Il fait deux campagnes par an, et il n'en a perdu aucune. Cette fois, il est allé jusqu'au bout du monde, à Saint-Jacques. La ville était vide, sauf un moine assis près du tombeau. « Que fais-tu là ? » « Je tiens compagnie à Jacques. » [clerk.GetFirstName|U] a fait garder le tombeau et a tout brûlé alentour. Les cloches rentrent à Cordoue sur les épaules des captifs. La foule crie son nom. Pas le mien.",
        "He leads two campaigns a year, and has yet to lose one. This time he went to the end of the world, to Santiago. The city was empty but for a monk sitting by the tomb. \"What are you doing here?\" \"Keeping James company.\" [clerk.GetFirstName|U] set a guard on the tomb and burned everything around it. The bells are coming back to Córdoba on the shoulders of captives. The crowd is shouting his name. Not mine."),
       [
           opt("Les pendre dans la mosquée, comme lampes.", "Hang them in the mosque, as lamps.", J(20) + E(10) + "add_prestige = major_prestige_gain\n" + flag("clerk_victor"), 50),
           opt("Partir avec lui, la prochaine fois. Devant.", "Go with him next time. In front.",
               S.duel(202, "b", "martial", "decent_skill_rating", ("On crie deux noms", "They shout two names", "add_prestige = massive_prestige_gain\n" + legit("medium_legitimacy_gain") + flag("clerk_checked")), ("On vous ramène, avec beaucoup d'égards", "They bring you home, with great courtesy", "add_stress = medium_stress_gain\n" + E(-5))), 35, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Renvoyer les cloches. Un jour, d'autres épaules les porteraient.", "Send the bells back. One day, other shoulders would carry them.", J(-20) + E(5) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium"), 10),
       ], left=("root", "disbelief"), right=("scope:clerk", "war_over_win"), theme="war", bg="temple", trigger=GT + alive("clerk"), immediate=ref("clerk"), once=True)

    ev(203, ("La poussière des campagnes", "The Dust of the Campaigns"),
       ("Après chaque bataille, [clerk.GetFirstName] fait secouer son manteau et recueillir la poussière dans un coffret. Il veut qu'on la répande sur lui dans sa tombe. Je l'ai trouvé seul, hier, qui regardait Madinat al-Zahra depuis la terrasse. « Un jour, on paissera des chèvres ici », a-t-il dit. Puis il s'est excusé, et il m'a parlé du budget.",
        "After every battle, [clerk.GetFirstName] has his cloak shaken out and the dust gathered in a small chest. He wants it scattered over him in his grave. Yesterday I found him alone, looking at the palace city from the terrace. \"One day, goats will graze here,\" he said. Then he apologized, and talked to me about the budget."),
       [
           opt("Rester avec lui jusqu'au soir.", "Stay with him until evening.", like("clerk", "trust", 40) + "add_stress = medium_stress_loss\n" + E(5) + flag("clerk_friend"), 45),
           opt("« Et que faudrait-il faire, pour les chèvres ? »", "\"And what would you do about the goats?\"", J(10) + E(10) + "add_stewardship_lifestyle_xp = 1500\n", 45),
           opt("Le budget, justement.", "Speaking of the budget.", "add_gold = medium_gold_value\n", 30),
       ], left=("root", "sadness"), right=("scope:clerk", "thinking"), theme="realm", bg="garden", trigger=GT + alive("clerk"), immediate=ref("clerk"), once=True)

    ev(204, ("Les Berbères du détroit", "The Berbers from the Strait"),
       ("[clerk.GetFirstName|U] n'aime pas les armées qui ont des cousins. Il a dissous les vieux régiments arabes et fait venir des cavaliers du Maghreb, par milliers, avec leurs tentes. Ils sont excellents. Ils plantent leurs piquets dans les vergers. Au marché, on ne comprend pas ce qu'ils disent et l'on suppose le pire. L'un d'eux a demandé le prix d'une maison, et la rue entière a fermé ses volets.",
        "[clerk.GetFirstName|U] dislikes armies that have cousins. He has disbanded the old Arab regiments and brought riders over from the Maghreb, by the thousand, tents and all. They are excellent. They drive their pegs into the orchards. In the market nobody understands what they say, and everybody assumes the worst. One of them asked the price of a house, and the whole street closed its shutters."),
       [
           opt("Des terres pour eux, loin de la ville.", "Land for them, far from the city.", pay("medium") + E(5) + cmod("oumma_guard_new_army_modifier", 20), 50, poor("medium"), can_pay("medium")),
           opt("Rappeler les vieux régiments.", "Recall the old regiments.", J(15) + legit("medium_legitimacy_gain") + like("clerk", "annoyed", -30) + flag("clerk_checked"), 35),
           opt("La ville s'habituera.", "The city will get used to it.", E(-15) + J(-10) + cmod("oumma_guard_new_army_modifier", 20), 30),
       ], left=("root", "worry"), right=("scope:clerk", "marshal"), theme="martial", bg="market", trigger=GT + alive("clerk"), immediate=ref("clerk"), once=True)

    ev(205, ("Le sceau dans l'autre main", "The Seal in the Other Hand"),
       ("Il a bâti sa propre ville, à l'est, et les ministères ont déménagé un par un, avec leurs encriers. Au palais, il ne reste que moi et les poissons. [clerk.GetFirstName|U] m'a rendu visite aujourd'hui, en grand respect. Il voudrait que l'on dise son nom au prêche après le mien, que l'on porte son titre sur la monnaie, et que mon sceau dorme chez lui. « C'est plus commode », dit-il. C'est vrai que c'est plus commode.",
        "He has built his own city, to the east, and the ministries have moved there one by one, inkwells and all. In the palace, only I remain, with the fish. [clerk.GetFirstName|U] visited me today, with great respect. He would like his name spoken in the sermon after mine, his title struck on the coins, and my seal to sleep at his house. \"It is more convenient,\" he says. It is indeed more convenient."),
       [
           opt("Prenez le sceau.", "Take the seal.", cmod("oumma_cordoba_clerk_modifier", 30) + E(15) + legit("major_legitimacy_loss") + flag("clerk_king") + "add_stress = medium_stress_loss\n" + stress(ambitious="major", content="-medium"), 40),
           opt("Le nom, oui. Le sceau, non.", "The name, yes. The seal, no.", E(5) + legit("minor_legitimacy_loss"), 45),
           opt("Sortir à cheval, en grand costume, et traverser Cordoue.", "Ride out in full regalia, and cross Córdoba.",
               S.duel(205, "c", "diplomacy", "scope:clerk", ("Des femmes pleurent aux fenêtres : elles vous croyaient mort", "Women weep at their windows: they thought you were dead", legit("major_legitimacy_gain") + J(15) + E(10) + flag("clerk_checked")), ("On vous salue bien bas, et l'on vous ramène", "They bow very low, and escort you home", legit("medium_legitimacy_loss") + flag("clerk_king"))) + stress(craven="major", brave="-medium"), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "boredom"), right=("scope:clerk", "obsequious_bow"), theme="crown", bg="throne_room", trigger=GT + alive("clerk"), immediate=ref("clerk"), once=True)

    ev(206, ("Le fils du secrétaire", "The Secretary's Son"),
       ("Le père avait le génie de ne jamais demander le titre. Le fils n'a hérité que du reste. Il est venu avec un notaire. Il voudrait être mon héritier, par écrit : le prochain calife de Cordoue, lui, dont le père copiait des lettres à la porte du palais. Le notaire est malikite. Il a rédigé l'acte dans un arabe irréprochable, et il a l'air de vouloir disparaître.",
        "The father's genius was never to ask for the title. The son inherited only the rest. He has come with a notary. He would like to be my heir, in writing: the next caliph of Córdoba, he, whose father copied out letters at the palace gate. The notary is a Maliki. He has drafted the deed in flawless Arabic, and looks as if he would like to vanish."),
       [
           opt("Déchirer l'acte.", "Tear up the deed.", J(15) + legit("medium_legitimacy_gain") + "add_character_modifier = { modifier = oumma_claim_hunted_modifier years = 5 }\n" + stress(brave="-minor", craven="medium"), 55),
           opt("Signer.", "Sign.", J(-30) + E(-10) + legit("major_legitimacy_loss") + "add_gold = major_gold_value\n" + flag("clerk_king"), 10),
           opt("Demander au notaire de lire à voix haute, lentement, devant la cour.", "Ask the notary to read it aloud, slowly, before the court.",
               S.duel(206, "c", "intrigue", "decent_skill_rating", ("À la troisième ligne, quelqu'un rit. À la dixième, c'est fini pour lui", "By the third line, someone laughs. By the tenth, he is finished", J(20) + E(10) + flag("clerk_checked")), ("Personne n'ose rire", "Nobody dares to laugh", J(-10))), 40),
       ], left=("root", "shock"), theme="crown", bg="council_chamber", trigger=GT + "scope:story = {\n\tOR = {\n\t\thas_variable = clerk_king\n\t\thas_variable = clerk_trusted\n\t}\n}", once=True)

    END = "hidden_effect = {\n\tset_global_variable = { name = oumma_cordoba_done value = yes }\n\tscope:story = { end_story = yes }\n}\n"
    ev(900, ("L'ornement du monde", "The Ornament of the World"),
       ("Un voyageur a mis une journée entière à traverser la ville, et il s'est perdu deux fois. Il a compté les lampes, puis il a renoncé. Sur la place, un malikite et un astronome se disputent l'heure de la prière, et c'est un marchand juif qui les départage avec son astrolabe. J'écoute de ma fenêtre. Rien de tout cela ne tient à moi. Tout cela tient, pourtant, et il a fallu que quelqu'un y veille.",
        "A traveler took a whole day to cross the city, and got lost twice. He counted the lamps, then gave up. On the square, a Maliki and an astronomer are quarreling over the hour of prayer, and a Jewish merchant settles it with his astrolabe. I listen from my window. None of this depends on me. And yet it all holds, and someone had to watch over it."),
       [
           opt("Descendre leur donner l'heure.", "Go down and tell them the time.", cmod("oumma_cordoba_golden_modifier", 100) + "house ?= { add_house_modifier = { modifier = oumma_cordoba_golden_modifier years = 100 } }\nadd_prestige = massive_prestige_gain\n" + legit("major_legitimacy_gain") + "add_stress = major_stress_loss\n" + END, 50),
           opt("Planter un second palmier.", "Plant a second palm tree.", "house ?= { add_house_modifier = { modifier = oumma_cordoba_golden_modifier years = 200 } }\nadd_piety = massive_piety_gain\n" + legit("medium_legitimacy_gain") + stress(patient="-medium") + END, 50),
       ], left=("root", "personality_content"), theme="crown", bg="garden", trigger=GT)

    ev(901, ("Fitna", "Fitna"),
       ("On pille Madinat al-Zahra depuis trois jours. Les Berbères contre les gens de la ville, les Slaves contre les Berbères, et chacun avec un calife sous le bras. On a jeté le mercure dans la rue. Les gouverneurs m'écrivent des lettres désolées, sur un très beau papier, pour m'annoncer qu'en attendant mieux ils frappent leur propre monnaie. Il en arrive une par jour. Le palmier est toujours debout.",
        "They have been looting the palace city for three days. The Berbers against the townspeople, the Slavs against the Berbers, and each with a caliph tucked under one arm. The quicksilver was poured into the street. The governors write me sorrowful letters, on very fine paper, to announce that until things improve they are striking their own coins. One arrives every day. The palm tree is still standing."),
       [
           opt("Laisser partir ceux qui partent. Sauver Cordoue.", "Let those go who are going. Save Córdoba.", S.tip("taifas", "#N Vos trois plus puissants vassaux d'Hispanie deviennent indépendants.#!", "#N Your three most powerful vassals in Hispania become independent.#!", "oumma_cordoba_taifas_effect = yes\n") + legit("medium_legitimacy_loss") + "add_stress = medium_stress_gain\n" + END, 60),
           opt("Je suis le calife. Qu'on selle.", "I am the caliph. Saddle the horses.",
               S.duel(901, "b", "martial", "high_skill_rating", ("Trois mois à cheval. Ils rentrent dans le rang, et le mercure dans le bassin", "Three months in the saddle. They fall back into line, and the quicksilver into its basin", legit("major_legitimacy_gain") + "add_prestige = massive_prestige_gain\nadd_dread = major_dread_gain\n"),
                      ("Trois mois à cheval, et trois royaumes de moins", "Three months in the saddle, and three kingdoms fewer", "oumma_cordoba_taifas_effect = yes\n" + legit("major_legitimacy_loss") + "add_prestige = major_prestige_loss\n"), base=45) + stress(craven="major", brave="-medium") + END, 35, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Vider le trésor, lettre par lettre.", "Empty the treasury, letter by letter.", "remove_short_term_gold = massive_gold_value\n" + legit("minor_legitimacy_loss") + "add_prestige = major_prestige_loss\n" + END, 40, "", "short_term_gold >= massive_gold_value"),
       ], left=("root", "grief"), theme="war", bg="burning_building", trigger=GT)

    S.hidden(9980, "scope:story = { oumma_cordoba_transfer_effect = yes }\n", trigger="exists = scope:story", scope="landed_title")


def main():
    scripts()
    events()
    S.write_events("events/oumma_cordoba_events.txt")
    write_loc(S.L, NS)
    print("Cordoue écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
