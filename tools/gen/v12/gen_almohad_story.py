"""Récit « Les Almohades » (0.14.0) : Ibn Tumart, Abd al-Mumin et les califes du Mahdi.

Le jeu de base fait surgir Ibn Tumart entre 1110 et 1150, avec ses guerres et sa mort. Ce récit s'y attache et suit
ensuite le siège d_masmudi : la montagne (phase 1), la conquête (phase 2), les héritiers (phase 3, aussi en 1178).
Deux jauges : la ferveur du credo et la loyauté des tribus. Deux fins : l'unité, ou les provinces qui se détachent.

    python3 tools/gen/v12/gen_almohad_story.py
"""
from story_lib import (Story, beat, can_pay, cycle, decision, legit, like, log, mods_file, opt, pay, pool, poor, pulse, stress, write_loc)

NS = "oumma_almohad"
KEY = "oumma_story_almohad"
S = Story(NS, "gen_almohad_story.py", {
    "creed": ("Ferveur du credo", "Fervor of the Creed", 1, ""),
    "clans": ("Loyauté des tribus", "Loyalty of the Tribes", 1, ""),
})
C = lambda n: S.g("creed", n)  # noqa: E731
T = lambda n: S.g("clans", n)  # noqa: E731
GT = "exists = scope:story\nscope:story.story_owner = root\n"
TOWN = "OR = {\n\thas_title = title:k_maghreb\n\tany_sub_realm_county = { this = title:c_marrakesh }\n}\n"
SPAIN = "any_sub_realm_county = { title_province = { geographical_region = oumma_grand_dar_hispania } }\n"


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def city(k, y, county="c_marrakesh"):
    return f"title:{county} = {{ add_county_modifier = {{ modifier = {k} years = {y} }} }}\n"


def army(key, n, foot, bows, fr, en):
    S.text("oumma_almohad_army", "Les hommes de la montagne", "Men of the Mountain")
    return S.tip(key, fr, en, "spawn_army = {\n\tname = oumma_almohad_army\n\tlevies = " + str(n) + f"\n\tmen_at_arms = {{ type = light_footmen stacks = {foot} }}\n"
                 f"\tmen_at_arms = {{ type = bowmen stacks = {bows} }}\n\tlocation = root.capital_province\n\tuses_supply = no\n\tinheritable = yes\n}}\n")


def person(role, name, age, edu, trait):
    return (f"hidden_effect = {{\n\tscope:story = {{\n\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ var:{role} ?= {{ is_alive = yes }} }} }}\n"
            f"\t\t\toumma_almohad_person_effect = {{ ROLE = {role} NAME = {name} AGE = {age} EDUCATION = {edu} TRAIT = {trait} }}\n\t\t}}\n\t}}\n}}\n" + ref(role))


def scripts():
    fig = cycle(S, KEY, "story_icon_conqueror", "mountains", [("creed", 60), ("clans", 50)], ("pupil", "sheikh", "philosopher"), "",
                "title:d_masmudi = { trigger_event = { id = oumma_almohad.9980 delayed = yes } }\n", "oumma_almohad_upkeep_effect = yes\n", [
                    # La montagne va vite : Ibn Tumart meurt à sa première défaite.
                    pulse("35 80", [("var:phase = 1", beat("oumma_almohad_mountain_events"))], "var:phase = 1\n"),
                    pulse("220 400", [
                        ("var:phase = 2", beat("oumma_almohad_founder_events")),
                        ("var:phase = 3\nvar:beats >= 11", "oumma_almohad_ending_effect = yes\n"),
                        ("var:phase = 3", beat("oumma_almohad_heir_events")),
                    ], "var:phase >= 2\n")])
    S.put("common/scripted_effects/oumma_almohad_effects.txt", fig + """
# Portée nulle : à la naissance du siège, au lancement, puis chaque année.
oumma_almohad_start_effect = {
	if = {
		limit = {
			NOT = { has_global_variable = oumma_almohad_done }
			title:d_masmudi.holder ?= { oumma_almohad_host_trigger = yes }
		}
		title:d_masmudi.holder = {
			save_scope_as = host
			create_story = {
				type = oumma_story_almohad
				save_scope_as = story
			}
			scope:story = {
				if = {
					limit = { scope:host = { any_owned_story = { story_type = story_almohad_invasion } } }
					scope:host = {
						random_owned_story = {
							limit = { story_type = story_almohad_invasion }
							var:al_mumin ?= { save_scope_as = pupil }
						}
					}
					if = {
						limit = {
							exists = scope:pupil
							scope:pupil != scope:host
						}
						set_variable = { name = pupil value = scope:pupil }
					}
					else = { set_variable = { name = phase value = 2 } }
				}
				# Un califat déjà établi (1178) commence avec les héritiers.
				else = { set_variable = { name = phase value = 3 } }
				oumma_almohad_figures_effect = yes
			}
			if = {
				limit = { scope:story.var:phase = 1 }
				trigger_event = { id = oumma_almohad.0001 days = 3 }
			}
			else_if = {
				limit = { scope:story.var:phase = 2 }
				trigger_event = { id = oumma_almohad.0100 days = 3 }
			}
			else = { trigger_event = { id = oumma_almohad.0200 days = 12 } }
			""" + log("almohad_story", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t\t\t").rstrip("\t") + """
		}
	}
}

# scope = récit. Le siège du Mahdi a changé de mains, ou n'existe plus.
oumma_almohad_transfer_effect = {
	save_scope_as = story
	if = {
		limit = { title:d_masmudi.holder ?= { oumma_almohad_host_trigger = yes } }
		title:d_masmudi.holder = { save_scope_as = new_host }
		make_story_owner = scope:new_host
		if = {
			limit = { var:phase = 1 }
			set_variable = { name = phase value = 2 }
			set_variable = { name = beats value = 0 }
			scope:new_host = { trigger_event = { id = oumma_almohad.0100 days = 6 } }
		}
		else_if = {
			limit = {
				var:phase = 2
				has_variable = founded
			}
			set_variable = { name = phase value = 3 }
			set_variable = { name = beats value = 0 }
			scope:new_host = { trigger_event = { id = oumma_almohad.0200 days = 10 } }
		}
		else = { scope:new_host = { trigger_event = { id = oumma_almohad.0090 days = 10 } } }
		oumma_almohad_figures_effect = yes
	}
	else = { end_story = yes }
}

# scope = récit, chaque mois.
oumma_almohad_upkeep_effect = {
	save_scope_as = story
	oumma_almohad_figures_effect = yes
	if = {
		limit = { NOT = { title:d_masmudi.holder ?= story_owner } }
		oumma_almohad_transfer_effect = yes
	}
	# Ibn Tumart lui-même a pris le royaume : la montagne est finie.
	else_if = {
		limit = {
			var:phase = 1
			story_owner = { oumma_almohad_town_trigger = yes }
		}
		set_variable = { name = phase value = 2 }
	}
	# Le royaume est pris : le calife entre à Marrakech, et l'histoire peut changer de héros.
	else_if = {
		limit = {
			NOT = { has_variable = founded }
			var:phase = 2
			story_owner = { oumma_almohad_town_trigger = yes }
		}
		set_variable = { name = founded value = yes }
		story_owner = {
			save_scope_as = victor
			trigger_event = { id = oumma_almohad.0101 days = 20 }
		}
		every_player = {
			limit = {
				this != scope:victor
				oumma_is_muslim_trigger = yes
			}
			trigger_event = { id = oumma_almohad.0410 days = 5 }
		}
	}
}

# scope = récit.
oumma_almohad_person_effect = {
	story_owner = { save_scope_as = host }
	create_character = {
		employer = scope:host
		name = $NAME$
		gender_female_chance = 0
		age = $AGE$
		faith = scope:host.faith
		rite = scope:host.rite
		culture = scope:host.culture
		dynasty = none
		trait = $EDUCATION$
		trait = $TRAIT$
		random_traits = yes
		save_scope_as = new_person
	}
	set_variable = { name = $ROLE$ value = scope:new_person }
	oumma_almohad_figures_effect = yes
}

# scope = récit. La somme des deux jauges décide.
oumma_almohad_ending_effect = {
	save_scope_as = story
	set_variable = { name = total value = var:creed }
	change_variable = { name = total add = var:clans }
	if = {
		limit = { var:total >= 110 }
		story_owner = { trigger_event = oumma_almohad.0900 }
		""" + log("almohad_end", "|how=unity").replace("\n", "\n\t\t").rstrip("\t") + """
	}
	else = {
		story_owner = { trigger_event = oumma_almohad.0901 }
		""" + log("almohad_end", "|how=breakup").replace("\n", "\n\t\t").rstrip("\t") + """
	}
}

# scope = calife. Les gouverneurs de Tunis, de Fès et de Tlemcen partent chacun de leur côté.
oumma_almohad_breakup_effect = {
	save_scope_as = last_caliph
	ordered_vassal = {
		limit = { highest_held_title_tier >= tier_duchy }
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
    S.put("common/scripted_triggers/oumma_almohad_triggers.txt", """
# scope = personnage : le chef des Almohades, sans récit en cours.
oumma_almohad_host_trigger = {
	is_alive = yes
	is_landed = yes
	NOT = { any_owned_story = { story_type = oumma_story_almohad } }
}

oumma_almohad_story_trigger = {
	any_owned_story = { story_type = oumma_story_almohad }
}

oumma_almohad_town_trigger = {
	OR = {
		has_title = title:k_maghreb
		any_sub_realm_county = { this = title:c_marrakesh }
	}
}
""")
    ds = "random_owned_story = {\n\tlimit = { story_type = oumma_story_almohad }\n\tsave_scope_as = story\n}\n"
    st = "oumma_almohad_story_trigger = yes\n"
    town = "custom_tooltip = {\n\ttext = oumma_almohad_town_tt\n\toumma_almohad_town_trigger = yes\n}\n"
    dec = decision(S, "oumma_almohad_council_decision", ("Réunir les Dix et les Cinquante", "Gather the Ten and the Fifty"),
                   ("Dix compagnons, cinquante anciens, et une seule marmite. On décide quand elle est vide.", "Ten companions, fifty elders, and a single pot. The decision is made when it is empty."),
                   ("Régler une querelle entre les tribus, et peut-être en créer une autre", "Settle a quarrel among the tribes, and perhaps start another"), ("Allumer le feu", "Light the Fire"),
                   st, ds + "trigger_event = oumma_almohad.0020\n", cost="prestige = 150", years=3, ai=50, picture="decision_realm", sort=93)
    dec += decision(S, "oumma_almohad_tinmal_decision", ("Monter à Tinmal", "Go Up to Tinmal"),
                    ("La route est étroite, et l'on n'y tient pas à deux chevaux de front. C'est le seul endroit où tout le monde marche derrière tout le monde.", "The road is narrow, and two horses cannot walk it side by side. It is the only place where everyone walks behind someone."),
                    ("Prier sur la tombe du Mahdi et raviver la ferveur", "Pray at the Mahdi's tomb and rekindle the fervor"), ("Partir avant l'aube", "Leave Before Dawn"),
                    st + "any_owned_story = {\n\tstory_type = oumma_story_almohad\n\tvar:phase >= 2\n}\n", ds + "trigger_event = oumma_almohad.0030\n", valid="short_term_gold >= medium_gold_value", cost="piety = 100", years=4, ai=50, picture="decision_personal_religious", sort=92)
    dec += decision(S, "oumma_almohad_strait_decision", ("Franchir le détroit", "Cross the Strait"),
                    ("Par temps clair, on voit l'autre rive. On y compte les feux, le soir, et l'on se demande à qui ils sont.", "On a clear day, the other shore is in sight. In the evening one can count its fires, and wonder whose they are."),
                    ("Revendiquer al-Andalus et lever une armée pour la prendre", "Claim al-Andalus and raise an army to take it"), ("À la mer", "To the Sea"),
                    st + "NOT = { has_title = title:k_andalusia }\nany_owned_story = {\n\tstory_type = oumma_story_almohad\n\tvar:phase >= 2\n}\n", ds + "trigger_event = oumma_almohad.0040\n",
                    valid=town + "short_term_gold >= major_gold_value\nis_at_war = no\nis_independent_ruler = yes\n", years=20, ai=70, picture="decision_siege_warfare", sort=95)
    dec += decision(S, "oumma_almohad_renounce_decision", ("Renoncer au Mahdi", "Renounce the Mahdi"),
                    ("Tout l'empire repose sur une phrase que je n'ai jamais crue. Il suffirait de monter en chaire, et de dire l'autre phrase.", "The whole empire rests on one sentence I have never believed. It would be enough to climb into the pulpit, and say the other one."),
                    ("Revenir au sunnisme, perdre le siège du Mahdi et la foi des tribus", "Return to Sunni Islam, and lose the seat of the Mahdi and the faith of the tribes"), ("Monter en chaire", "Climb into the Pulpit"),
                    st + "faith = faith:masmudi\nany_owned_story = {\n\tstory_type = oumma_story_almohad\n\tvar:phase = 3\n}\n", ds + "trigger_event = oumma_almohad.0050\n",
                    valid=town, cost="prestige = 1000", years=5, ai=0, picture="decision_major_religion", sort=60)
    S.put("common/decisions/oumma_almohad_decisions.txt", "\n" + dec)
    for k, fr, en in (
        (KEY, "Les Almohades", "The Almohads"),
        (KEY + "_desc", "Un homme est descendu de l'Orient en brisant les jarres de vin et les flûtes. Les montagnes l'ont écouté. Il n'a laissé ni palais ni fortune, seulement une phrase sur l'unicité de Dieu, et cinquante anciens prêts à mourir pour elle.",
         "A man came down from the East, breaking wine jars and flutes. The mountains listened to him. He left neither palace nor fortune, only a sentence about the oneness of God, and fifty elders ready to die for it."),
        (NS + "_story_info", "La ferveur du credo fait marcher les armées, la loyauté des tribus les empêche de rentrer chez elles. Les califes savants laissent s'éteindre l'une, les califes orgueilleux perdent l'autre. Quand viendra l'épreuve des héritiers, il faudra 110 pour les deux réunies. Sinon, Tunis, Fès et Tlemcen partiront chacune de leur côté.",
         "The fervor of the creed makes the armies march; the loyalty of the tribes keeps them from going home. Learned caliphs let the one die down, proud caliphs lose the other. When the heirs are put to the test, the two together must reach 110. If not, Tunis, Fez and Tlemcen will each go their own way."),
        (NS + "_figures_label", "Les compagnons", "The Companions"),
        (NS + "_creed_label", "Ferveur du credo", "Fervor of the Creed"),
        (NS + "_creed_label_tt", "La foi dans le Mahdi et dans sa phrase : Dieu est un, et rien ne Lui ressemble.", "Faith in the Mahdi and in his sentence: God is one, and nothing is like Him."),
        (NS + "_clans_label", "Loyauté des tribus", "Loyalty of the Tribes"),
        (NS + "_clans_label_tt", "Les gens de la montagne, leurs anciens, et leur longue mémoire.", "The people of the mountain, their elders, and their long memory."),
        (NS + "_town_tt", "Vous tenez Marrakech ou le royaume du Maghreb", "You hold Marrakesh or the Kingdom of the Maghreb"),
    ):
        S.text(k, fr, en)
    rows = (
        ("oumma_almohad_roll_modifier", "martial_positive", "levy_reinforcement_rate = 0.2\nmen_at_arms_maintenance = -0.1", "Les soldats du verset", "Soldiers of the Verse", "Chacun porte le nom d'un mot. L'appel du matin récite le credo.", "Each man bears a word for a name. The morning roll call recites the creed."),
        ("oumma_almohad_fear_modifier", "dread_positive", "dread_baseline_add = 20\nvassal_opinion = -10\nlevy_size = 0.1", "Le Tri", "The Sorting", "Les uns à droite, les autres à gauche. On ne parle pas de ceux de gauche.", "Some to the right, others to the left. No one speaks of those on the left."),
        ("oumma_almohad_council_modifier", "diplomacy_positive", "vassal_opinion = 10\nmonthly_legitimacy_add = 0.2", "Les Dix et les Cinquante", "The Ten and the Fifty", "Rien ne se décide sans eux, et tout se décide lentement.", "Nothing is decided without them, and everything is decided slowly."),
        ("oumma_almohad_students_modifier", "learning_positive", "stewardship = 1\nknight_effectiveness_mult = 0.2\nmonthly_piety_gain_mult = 0.1", "Les Trois Mille Élèves", "The Three Thousand Students", "Le matin le livre, le midi l'arc, le soir la nage dans un bassin où l'on a mis des barques.", "The book in the morning, the bow at noon, and in the evening swimming, in a pool where boats have been set."),
        ("oumma_almohad_survey_modifier", "stewardship_positive", "domain_tax_mult = 0.15\nall_tax_mult = 0.1", "La terre mesurée", "The Measured Land", "De Barqa à l'Atlantique, moins un tiers pour les montagnes et les rivières.", "From Barqa to the Atlantic, less one third for mountains and rivers."),
        ("oumma_almohad_arabs_modifier", "martial_positive", "men_at_arms_recruitment_cost = -0.15\nlevy_size = 0.1\npopular_opinion_add = -5", "Les cavaliers hilaliens", "The Hilali Riders", "Ils se battent pour vous parce que vous les avez battus, et que vous avez pleuré avec leurs femmes.", "They fight for you because you beat them, and wept with their women."),
        ("oumma_almohad_strict_modifier", "piety_positive", "monthly_piety_gain_mult = 0.15\ndifferent_faith_opinion = -25\ndomain_tax_mult = -0.05", "Une seule porte", "A Single Door", "La conversion ou le départ. Beaucoup sont partis avec leur métier.", "Conversion or departure. Many left, and took their craft with them."),
        ("oumma_almohad_philosophy_modifier", "learning_positive", "learning = 3\nmonthly_prestige_gain_mult = 0.1\nclergy_opinion = -10", "Le commentateur d'Aristote", "The Commentator on Aristotle", "Le calife trouvait le Grec obscur. On le lui a expliqué, trois fois, à trois profondeurs.", "The caliph found the Greek obscure. He has had him explained, three times over, at three depths."),
        ("oumma_almohad_giralda_modifier", "county_modifier_opinion_positive", "popular_opinion_add = 15\nprosperity_growth_factor = 0.15", "Le minaret que l'on gravit à cheval", "The Minaret One Climbs on Horseback", "Trente-cinq rampes, et tout en haut quatre pommes d'or.", "Thirty-five ramps, and at the very top four golden apples."),
        ("oumma_almohad_hospital_modifier", "county_modifier_prosperity_positive", "popular_opinion_add = 15\nprosperity_growth_factor = 0.1", "L'hôpital de Marrakech", "The Hospital of Marrakesh", "De l'eau dans chaque salle, des habits pour l'hiver et d'autres pour l'été, et le calife chaque vendredi.", "Water in every ward, clothes for winter and others for summer, and the caliph every Friday."),
        ("oumma_almohad_victory_modifier", "prestige_positive", "monthly_prestige_gain_mult = 0.2\ncontrolled_province_advantage = 3", "Le Jour d'Alarcos", "The Day of Alarcos", "Le roi de Castille avait envoyé une lettre insolente. On lui a répondu au dos.", "The king of Castile had sent an insolent letter. The reply was written on its back."),
        ("oumma_almohad_unity_modifier", "piety_positive", "monthly_dynasty_prestige_mult = 0.15\nmonthly_legitimacy_add = 0.5\nvassal_opinion = 5", "Les gens de l'Unicité", "The People of Oneness", "Un Dieu, une parole, un seul prêche de Tripoli à Séville.", "One God, one word, one sermon from Tripoli to Seville."),
    )
    S.put("common/modifiers/oumma_almohad_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)
    ids = lambda *n: [(100, f"oumma_almohad.{i:04d}") for i in n]  # noqa: E731
    S.put("common/on_action/oumma_almohad_on_actions.txt", """
on_game_start_after_lobby = { on_actions = { oumma_almohad_begin } }
yearly_global_pulse = { on_actions = { oumma_almohad_begin oumma_almohad_traveler } }
on_title_gain = { on_actions = { oumma_almohad_seat_born } }

oumma_almohad_begin = {
	effect = { oumma_almohad_start_effect = yes }
}

# Le jeu de base donne le siège à Ibn Tumart le jour de sa révolte : le récit commence aussitôt.
oumma_almohad_seat_born = {
	trigger = { scope:title = title:d_masmudi }
	events = { delay = { days = 1 } oumma_almohad.9981 }
}

# Avant la révolte, un voyageur traverse la capitale du Maghreb.
oumma_almohad_traveler = {
	trigger = {
		current_date >= 1100.1.1
		current_date <= 1145.1.1
		NOT = { has_global_variable = spawned_almohads }
		NOT = { has_global_variable = oumma_almohad_traveler_seen }
	}
	effect = {
		random = {
			chance = 25
			title:c_marrakesh.holder.top_liege ?= {
				if = {
					limit = {
						oumma_is_muslim_trigger = yes
						highest_held_title_tier >= tier_duchy
					}
					trigger_event = oumma_almohad.0010
				}
			}
		}
	}
}

""" + "\n".join((
        pool("oumma_almohad_mountain_events", (40, "0"), *ids(11, 12, 13, 14, 15)),
        pool("oumma_almohad_founder_events", (120, "0"), *ids(102, 103, 104, 105, 106, 107, 108, 109, 110, 111)),
        pool("oumma_almohad_heir_events", (60, "0"), *ids(201, 202, 203, 204, 205, 206, 207, 208, 209, 210)))))


def events():
    ev = S.ev
    SHEIKH = person("sheikh", "Umar", 55, "education_martial_4", "stubborn")
    PHILO = person("philosopher", "oumma_person_ibn_rushd", 42, "education_learning_4", "calm")
    PUPIL = ref("pupil")
    A1 = GT + "scope:story = { var:phase = 1 }"

    # Avant ----------------------------------------------------------------------------------
    ev(10, ("L'homme au bâton", "The Man with the Staff"),
       ("Il est entré dans la ville à pied, avec un bâton et une outre. Au marché, il a brisé les jarres de vin. Dans la rue des musiciens, il a brisé les tambourins. Puis il a croisé ma propre sœur, à cheval, le visage découvert selon l'usage de nos femmes, et il a frappé la croupe de sa monture. On me l'a amené. Il ne s'est pas incliné. Il m'a montré du doigt la natte sur laquelle je priais et m'a demandé à qui je l'avais volée.",
        "He entered the city on foot, with a staff and a waterskin. In the market, he broke the wine jars. In the musicians' street, he broke the tambourines. Then he came across my own sister, on horseback, her face uncovered as is the custom of our women, and he struck the rump of her mount. He was brought before me. He did not bow. He pointed at the mat I had been praying on, and asked me from whom I had stolen it."),
       [
           opt("Un débat, avec mes juristes. Je veux entendre cela.", "A debate, with my jurists. I want to hear this.",
               S.duel(10, "a", "learning", "high_skill_rating", ("Un juriste, enfin, trouve quoi lui répondre", "One jurist, at last, finds an answer", "add_piety = major_piety_gain\nadd_prestige = medium_prestige_gain\n"),
                      ("Il les écrase tous, et la ville en parle", "He crushes them all, and the city talks of it", S.tip("louder", "Si cet homme revient, il reviendra plus fort.", "If this man returns, he will return stronger.", "set_global_variable = { name = oumma_almohad_scorned value = yes }\n") + "add_piety = medium_piety_loss\n")), 45),
           opt("Hors de ma ville. Avant ce soir.", "Out of my city. Before nightfall.", S.tip("louder", "Si cet homme revient, il reviendra plus fort.", "If this man returns, he will return stronger.", "set_global_variable = { name = oumma_almohad_scorned value = yes }\n") + "add_stress = minor_stress_loss\n" + stress(just="minor"), 50),
           opt("Des chaînes. Mon vizir a peur, et mon vizir n'a jamais peur.", "Chains. My vizier is afraid, and my vizier is never afraid.",
               S.tip("chains", "Aucune révolte des montagnes avant douze ans.", "No revolt of the mountains for twelve years.", "set_global_variable = { name = spawned_almohads value = yes years = 12 }\n") + "add_dread = medium_dread_gain\nadd_piety = major_piety_loss\n" + legit("medium_legitimacy_loss") + stress(compassionate="medium", just="medium"), 5),
           opt("Rouler la natte, et la rendre.", "Roll up the mat, and return it.", "add_piety = major_piety_gain\nadd_prestige = medium_prestige_loss\n" + stress(arrogant="major", humble="-medium", zealous="-medium"), 20),
       ], left=("root", "disapproval"), theme="faith", bg="market",
       trigger="NOT = { has_global_variable = oumma_almohad_traveler_seen }", immediate="set_global_variable = { name = oumma_almohad_traveler_seen value = yes }\n")

    # La montagne ----------------------------------------------------------------------------
    ev(1, ("Sous le caroubier", "Beneath the Carob Tree"),
       ("J'ai été chassé de Bougie, de Fès, de Marrakech. Ici, la vallée se ferme derrière vous comme une main. J'ai décrit aux gens de la montagne l'homme qui doit venir remplir la terre de justice : son nom, son père, son visage. Je n'ai rien ajouté. Il y a eu un silence, puis dix hommes se sont levés, sous un caroubier, et ils ont dit que tout cela se trouvait déjà devant eux. [pupil.GetFirstName|U] a tendu la main le premier.",
        "I have been driven out of Béjaïa, out of Fez, out of Marrakesh. Here, the valley closes behind you like a hand. I described to the people of the mountain the man who must come to fill the earth with justice: his name, his father, his face. I added nothing. There was a silence, then ten men rose, beneath a carob tree, and said that all of this was already before them. [pupil.GetFirstName|U] was the first to hold out his hand."),
       [
           opt("Prendre leurs mains, une à une.", "Take their hands, one by one.", C(10) + T(10) + army("oath_army", "{ value = 800 }", 3, 2, "Huit cents montagnards vous rejoignent.", "Eight hundred mountain folk join you."), 60),
           opt("« Ce n'est pas moi que vous choisissez. C'est Dieu qui vous choisit. »", "\"It is not you who choose me. It is God who chooses you.\"", C(20) + "add_piety = major_piety_gain\n", 45),
       ], left=("root", "personality_zealous"), right=("scope:pupil", "prayer"), theme="faith", bg="wilderness_mountains", trigger=GT,
       immediate=PUPIL + "if = {\n\tlimit = { has_global_variable = oumma_almohad_scorned }\n\tspawn_army = {\n\t\tname = oumma_almohad_army\n\t\tlevies = { value = 1200 }\n\t\tmen_at_arms = { type = light_footmen stacks = 4 }\n\t\tlocation = root.capital_province\n\t\tuses_supply = no\n\t\tinheritable = yes\n\t}\n\tremove_global_variable = oumma_almohad_scorned\n}\n")

    ev(11, ("Les hommes qui étaient des mots", "The Men Who Were Words"),
       ("Ils ne parlent pas arabe, et le credo est en arabe. Alors j'ai aligné quarante hommes et j'ai donné à chacun un mot pour nom : toi, tu t'appelles « Louange » ; toi, « à Dieu » ; toi, « Seigneur ». Chaque matin, je fais l'appel. Chacun crie son nom, et la montagne récite. Ce matin, « Miséricordieux » avait la fièvre. Le verset boitait. On est allé le chercher sur un brancard.",
        "They speak no Arabic, and the creed is in Arabic. So I lined up forty men and gave each of them a word for a name: you are called \"Praise\"; you, \"be to God\"; you, \"Lord\". Every morning I call the roll. Each man shouts his name, and the mountain recites. This morning \"Merciful\" had a fever. The verse was limping. They went and fetched him on a stretcher."),
       [
           opt("Recommencer avec les quarante suivants.", "Start again with the next forty.", C(15) + cmod("oumma_almohad_roll_modifier", 15), 55),
           opt("Écrire le credo dans leur langue.", "Write the creed in their own tongue.", C(5) + T(20) + "add_learning_lifestyle_xp = 1000\n", 45),
       ], left=("root", "preaching"), theme="learning", bg="wilderness_mountains", trigger=A1, once=True)

    ev(12, ("Le Tri", "The Sorting"),
       ("Al-Bashir passait pour un simple d'esprit. Un matin, il s'est levé, il a récité le Coran entier, et il a déclaré que Dieu lui montrait qui, dans ces tribus, était du Paradis et qui était de l'Enfer. Il marche entre les rangs. À droite. À gauche. À gauche. Ceux de gauche ont commencé à comprendre. Je sais qui a appris le Coran à al-Bashir, en secret, pendant des mois. C'est moi.",
        "Al-Bashir was taken for a simpleton. One morning he rose, recited the entire Quran, and declared that God was showing him who, in these tribes, belonged to Paradise, and who to Hell. He walks between the ranks. To the right. To the left. To the left. Those on the left have begun to understand. I know who taught al-Bashir the Quran, in secret, for months. It was I."),
       [
           opt("Laisser les frères de droite s'occuper des frères de gauche.", "Let the brothers on the right deal with the brothers on the left.", C(25) + T(-20) + cmod("oumma_almohad_fear_modifier", 20) + stress(compassionate="major", callous="-minor"), 45, "ai_value_modifier = { ai_compassion = -0.4 }"),
           opt("Que ceux de gauche partent, avec leurs chèvres.", "Let those on the left leave, with their goats.", C(5) + T(-5) + stress(compassionate="-minor"), 40),
           opt("Descendre dans les rangs, et me mettre à gauche.", "Go down among the ranks, and stand on the left.", C(-10) + T(30) + "add_piety = major_piety_gain\n" + stress(arrogant="major", just="-medium"), 15),
       ], left=("root", "worry"), theme="faith", bg="wilderness_mountains", trigger=A1, once=True)

    ev(13, ("Dix et cinquante", "Ten and Fifty"),
       ("Au-dessus, les Dix, ceux qui ont prêté serment sous l'arbre. En dessous, les Cinquante, un ancien par tribu. En dessous encore, tout le monde, y compris les gardiens de chèvres et les faiseurs d'appels à la prière. Chaque homme sait derrière qui il marche. La seule dispute a duré quatre jours : deux tribus réclamaient la même place dans la file. Aucune ne savait plus pourquoi.",
        "At the top, the Ten, those who swore beneath the tree. Below them, the Fifty, one elder for each tribe. Below them again, everyone, goatherds and callers to prayer included. Each man knows whom he walks behind. The only quarrel lasted four days: two tribes claimed the same place in the line. Neither could remember why."),
       [
           opt("Tirer au sort. Dieu n'a pas de cousins.", "Draw lots. God has no cousins.", T(15) + C(5) + cmod("oumma_almohad_council_modifier", 20), 50),
           opt("La place à qui montera le premier à l'assaut.", "The place goes to whoever is first in the assault.", C(10) + "add_martial_lifestyle_xp = 1000\n" + army("line_army", "{ value = 400 }", 2, 1, "Quatre cents guerriers des deux tribus accourent.", "Four hundred warriors of the two tribes come running."), 45),
       ], left=("root", "thinking"), theme="stewardship", bg="wilderness_mountains", trigger=A1, once=True)

    ev(14, ("Les voix sous la terre", "The Voices Beneath the Earth"),
       ("Après le combat, les tribus doutent. Un des miens propose ceci : enterrer quelques compagnons parmi les morts, vivants, avec un roseau pour respirer. La nuit, on viendra interroger le champ de bataille, et le champ de bataille répondra que tout ce que j'ai promis est vrai. Il ajoute, plus bas, que les compagnons pourraient ensuite parler, et qu'il suffirait de boucher les roseaux.",
        "After the battle, the tribes begin to doubt. One of my men suggests this: bury a few companions among the dead, alive, with a reed to breathe through. At night we will come and question the battlefield, and the battlefield will answer that everything I promised is true. He adds, more quietly, that the companions might talk afterward, and that it would be enough to stop up the reeds."),
       [
           opt("Chasser cet homme. Dire aux tribus que j'ai eu tort, et pourquoi nous vaincrons.", "Drive the man away. Tell the tribes that I was wrong, and why we shall win.", S.duel(14, "a", "diplomacy", "high_skill_rating", ("Ils pleurent, et ils restent", "They weep, and they stay", C(15) + T(20)), ("Certains repassent le col", "Some go back over the pass", T(-15))) + stress(honest="-medium", compassionate="-minor"), 45),
           opt("Les roseaux. Et les déterrer avant l'aube.", "The reeds. And dig them up before dawn.", C(20) + "add_intrigue_lifestyle_xp = 1000\nadd_piety = medium_piety_loss\n" + stress(honest="major"), 35),
           opt("Les roseaux. Jusqu'au bout.", "The reeds. To the end.", C(30) + "add_piety = massive_piety_loss\nadd_dread = major_dread_gain\n" + stress(compassionate="massive", honest="major", just="major", callous="minor"), 8, "ai_value_modifier = { ai_compassion = -0.3 }"),
       ], left=("root", "fear"), theme="faith", bg="battlefield", trigger=A1, once=True)

    ev(15, ("La lampe", "The Lamp"),
       ("Quand je l'ai trouvé, il était en route pour l'Orient, avec son oncle, pour étudier. Je lui ai dit : « La science que tu vas chercher là-bas, elle est ici. » Il est resté. Je dors peu. Cette nuit, [pupil.GetFirstName] tenait la lampe pendant que je dictais, et il croyait que je ne le regardais pas. C'est un fils de potier. J'ai demandé aux autres de sortir.",
        "When I found him, he was on his way to the East, with his uncle, to study. I told him: \"The knowledge you are going there to seek is here.\" He stayed. I sleep little. Tonight, [pupil.GetFirstName] was holding the lamp while I dictated, and thought I was not watching him. He is a potter's son. I asked the others to leave."),
       [
           opt("« Cette affaire ne tiendra que par toi. »", "\"This cause will stand only through you.\"", T(10) + C(5) + like("pupil", "respect", 60) + flag("chosen") + "scope:pupil ?= { add_character_modifier = { modifier = oumma_almohad_council_modifier years = 20 } }\n", 60),
           opt("« Tu tiens la lampe trop haut. »", "\"You are holding the lamp too high.\"", C(10) + "add_stress = medium_stress_loss\n" + like("pupil", "respect", 20), 35),
       ], left=("root", "personality_content"), right=("scope:pupil", "obsequious_bow"), theme="friendly", bg="study", trigger=A1 + "\n" + alive("pupil"), immediate=PUPIL, once=True)

    ev(20, ("La marmite commune", "The Common Pot"),
       ("Les anciens mangent en silence. On sait que quelqu'un va parler, on ne sait pas qui, et l'on surveille le niveau de la soupe. C'est [sheikh.GetFirstName] qui pose sa cuillère. Sa tribu a donné trois cents morts, dit-il, et la tribu d'en face a donné des conseils. La tribu d'en face pose aussi ses cuillères. Toutes en même temps.",
        "The elders eat in silence. Everyone knows that someone will speak, no one knows who, and all eyes are on the level of the soup. It is [sheikh.GetFirstName] who lays down his spoon. His tribe has given three hundred dead, he says, and the tribe across from him has given advice. The tribe across from him lays down its spoons as well. All at once."),
       [
           opt("Donner aux morts leur dû : des terres pour les veuves.", "Give the dead their due: land for the widows.", pay("medium") + T(20) + like("sheikh", "grateful", 30), 50, poor("medium"), can_pay("medium")),
           opt("Raconter le premier serment, sous l'arbre.", "Tell the tale of the first oath, beneath the tree.", S.duel(20, "b", "diplomacy", "decent_skill_rating", ("On finit la soupe, et l'on chante", "They finish the soup, and sing", T(15) + C(10)), ("Ils connaissent l'histoire. Ils y étaient", "They know the story. They were there", T(-10))), 45),
           opt("Les faire marcher ensemble, contre quelqu'un d'autre.", "Have them march together, against someone else.", C(10) + T(5) + cmod("oumma_almohad_roll_modifier", 10) + "add_stress = minor_stress_gain\n", 35),
       ], left=("root", "worry"), right=("scope:sheikh", "anger"), theme="realm", bg="council_chamber", trigger=GT, immediate=SHEIKH)

    ev(30, ("La tombe dans la montagne", "The Tomb in the Mountain"),
       ("Une mosquée posée sur la pente comme un livre fermé. Le tombeau est tout simple. Les vieux du village parlent de lui comme d'un voisin difficile : il raccommodait ses habits, il ne mangeait qu'un pain avec un peu d'huile, il criait contre les flûtes. Ma suite de quatre cents personnes attend au bas du chemin avec les tentes de soie. Je crois qu'il aurait crié contre les tentes.",
        "A mosque set on the slope like a closed book. The tomb is very plain. The old people of the village speak of him as of a difficult neighbor: he mended his own clothes, he ate one loaf with a little oil, he shouted at flutes. My retinue of four hundred is waiting at the foot of the path with the silk tents. I believe he would have shouted at the tents."),
       [
           opt("Distribuer les tentes aux villages.", "Give the tents to the villages.", pay("medium") + T(15) + C(10) + stress(greedy="medium", generous="-medium"), 45, poor("medium"), can_pay("medium")),
           opt("Passer la nuit seul, sur la pierre.", "Spend the night alone, on the stone.", C(20) + "add_piety = major_piety_gain\nadd_stress = medium_stress_loss\n", 45),
           opt("Agrandir la mosquée.", "Enlarge the mosque.", pay("major") + C(20) + "add_prestige = major_prestige_gain\n" + city("oumma_cordoba_mosque_modifier", 80, "c_tinmallal"), 35, poor("major"), can_pay("major")),
       ], left=("root", "prayer"), theme="faith", bg="temple", trigger=GT)

    ev(40, ("La montagne de la victoire", "The Mountain of Victory"),
       ("Le détroit est plat comme une assiette. On a coupé des forêts pour la flotte, et bâti une ville sur le rocher, en face, avec des moulins à vent et des citernes. Un vieil Andalou m'a apporté les clés de sa maison de Cordoue, pour le cas où j'y arriverais avant lui. Il m'a aussi prévenu : tous ceux qui ont traversé pour nous sauver sont restés, et tous ont fini par aimer la poésie.",
        "The strait is as flat as a plate. Forests were felled for the fleet, and a city built on the rock across the water, with windmills and cisterns. An old Andalusian has brought me the keys to his house in Córdoba, in case I get there before he does. He also gave me a warning: everyone who ever crossed over to save them stayed, and every one of them ended up fond of poetry."),
       [
           opt("Embarquez.", "Board the ships.", pay("major") + S.tip("strait", "Vous revendiquez le royaume d'Andalousie, et 5 000 hommes traversent avec vous.", "You claim the Kingdom of Andalusia, and 5,000 men cross with you.", "add_pressed_claim = title:k_andalusia\nspawn_army = {\n\tname = oumma_almohad_army\n\tlevies = { value = 3500 }\n\tmen_at_arms = { type = light_horsemen stacks = 6 }\n\tmen_at_arms = { type = bowmen stacks = 6 }\n\tmen_at_arms = { type = pikemen_unit stacks = 5 }\n\tlocation = root.capital_province\n\tuses_supply = no\n\tinheritable = yes\n}\n"
                 "if = {\n\tlimit = {\n\t\tis_ai = yes\n\t\ttitle:k_andalusia.holder ?= { top_liege != root.top_liege }\n\t}\n\tstart_war = {\n\t\tcb = claim_cb\n\t\ttarget = title:k_andalusia.holder.top_liege\n\t\tclaimant = root\n\t\ttarget_title = title:k_andalusia\n\t}\n}\n") + C(10) + T(5), 60),
           opt("Garder les clés, et attendre l'année prochaine.", "Keep the keys, and wait for next year.", T(5) + "add_prestige = minor_prestige_loss\n", 5),
       ], left=("root", "personality_bold"), theme="war", bg="docks", trigger=GT)

    ev(50, ("L'autre phrase", "The Other Sentence"),
       ("Je suis monté en chaire à Marrakech. Dans les coffres, on avait déjà fondu les nouvelles monnaies, rondes, alors que les siennes étaient carrées. J'ai dit : « Ne l'appelez plus le Mahdi sans péché. Appelez-le le grand égaré. Il n'y a pas d'autre Mahdi que Jésus, fils de Marie. » Personne n'a crié. Au premier rang, un ancien de la montagne s'est levé avec peine, il a remis ses sandales, et il est parti à pied vers Tinmal.",
        "I climbed into the pulpit in Marrakesh. In the vaults the new coins had already been struck, round, where his had been square. I said: \"No longer call him the sinless Mahdi. Call him the one who went astray. There is no Mahdi but Jesus, son of Mary.\" Nobody cried out. In the front row, an elder from the mountain rose with difficulty, put his sandals back on, and set out on foot toward Tinmal."),
       [
           opt("Le laisser partir. C'est fait.", "Let him go. It is done.",
               S.tip("renounced", "#N Vous devenez sunnite, le siège du Mahdi disparaît et vos trois plus puissants vassaux partent.#! Le récit se termine.", "#N You become Sunni, the seat of the Mahdi disappears, and your three most powerful vassals break away.#! The story ends.",
                     "destroy_title = title:d_masmudi\nset_character_faith_with_conversion = faith:sunni\noumma_almohad_breakup_effect = yes\nset_global_variable = { name = oumma_almohad_done value = yes }\nscope:story = { end_story = yes }\n") + "add_piety = major_piety_gain\n" + legit("medium_legitimacy_loss") + "add_stress = major_stress_loss\n" + stress(honest="-major"), 60),
           opt("« … voilà ce que disent nos ennemis. »", "\"... such is what our enemies say.\"", C(-10) + "add_prestige = major_prestige_loss\n" + stress(honest="medium", craven="-minor"), 10),
       ], left=("root", "personality_honorable"), theme="faith", bg="temple", trigger=GT + "has_title = title:d_masmudi")

    ev(90, ("Le manteau du Mahdi", "The Mahdi's Cloak"),
       ("On me passe son manteau. Il est trop court, et il a été raccommodé aux coudes, par lui. Les Dix ne sont plus que quelques-uns. Ils serrent ma main sans me regarder : ils regardent le manteau.",
        "They put his cloak on my shoulders. It is too short, and mended at the elbows, by his own hand. Only a few of the Ten are left. They clasp my hand without looking at me: they are looking at the cloak."),
       [
           opt("Le garder pour les jours de prière.", "Keep it for days of prayer.", C(10) + "add_piety = medium_piety_gain\n", 50),
           opt("Le rendre à la tribu qui l'a tissé.", "Return it to the tribe that wove it.", T(15) + stress(humble="-minor"), 45),
       ], left=("root", "sadness"), theme="crown", bg="council_chamber", trigger=GT)

    # Le fondateur ----------------------------------------------------------------------------
    ev(100, ("Il est fatigué, il vous salue", "He Is Tired, and Sends His Greetings"),
       ("Il est mort. Nous sommes cinq à le savoir, avec sa sœur. Si les tribus l'apprennent ce soir, elles seront rentrées chez elles demain. Alors on entre dans sa chambre chaque matin, on en ressort avec des ordres, et l'on dit : « Il est fatigué, il vous salue. » Sa sœur prépare deux repas. Les anciens commencent à me demander, avec un drôle d'air, s'il a bien dormi.",
        "He is dead. Five of us know it, along with his sister. If the tribes learn of it tonight, they will have gone home by tomorrow. So every morning we go into his room, come out with orders, and say: \"He is tired, and sends you his greetings.\" His sister cooks two meals. The elders have begun to ask me, with an odd look, whether he slept well."),
       [
           opt("Se taire encore. Le temps de gagner quelque chose.", "Keep silent a while longer. Long enough to win something.",
               S.duel(100, "a", "intrigue", "decent_skill_rating", ("Trois ans. Personne ne pose plus la question", "Three years. Nobody asks anymore", C(20) + T(15) + "add_intrigue_lifestyle_xp = 1500\n"), ("La sœur a pleuré au puits", "His sister wept at the well", C(-10) + T(-15))) + stress(honest="medium"), 50),
           opt("Tout dire, et pleurer avec eux.", "Tell them everything, and weep with them.", C(-5) + T(20) + stress(honest="-medium"), 35),
           opt("« Il n'est pas mort. Il est caché. »", "\"He is not dead. He is hidden.\"", C(25) + T(-5) + "add_piety = medium_piety_loss\n" + stress(honest="major", cynical="-minor"), 20),
       ], left=("root", "grief"), theme="faith", bg="corridor_night", trigger=GT)

    ev(101, ("Les mosquées de travers", "The Crooked Mosques"),
       ("Marrakech est à nous, et mon armée reste dehors. Les docteurs ont mesuré : toutes les mosquées de la ville regardent un peu à côté de La Mecque. Pendant un siècle, on a prié de travers. Trois jours que la ville est ouverte et que personne n'y entre, sauf les chats. Les anciens attendent que je tranche. Le grand minaret, lui, est de toute beauté.",
        "Marrakesh is ours, and my army is staying outside. The scholars have taken measurements: every mosque in the city faces a little to one side of Mecca. For a hundred years, people have prayed crooked. For three days the city has stood open and nobody has entered, except the cats. The elders are waiting for me to decide. The great minaret, it must be said, is a thing of beauty."),
       [
           opt("Abattre, et rebâtir. Le minaret aura une sœur plus haute.", "Pull them down and rebuild. The minaret shall have a taller sister.", pay("major") + C(25) + city("oumma_cordoba_mosque_modifier", 100) + "add_piety = massive_piety_gain\n", 50, poor("major"), can_pay("major")),
           opt("Que les fidèles se tournent un peu.", "Let the faithful turn a little.", C(-10) + T(5) + "add_stress = medium_stress_loss\n" + stress(zealous="medium", lazy="-minor"), 30),
           opt("Entrer le premier, et prier dans la rue.", "Go in first, and pray in the street.", C(10) + T(15) + "add_piety = major_piety_gain\n", 45),
       ], left=("root", "survey"), theme="realm", bg="temple", trigger=GT + "oumma_almohad_town_trigger = yes")

    ev(102, ("Le lion et l'oiseau", "The Lion and the Bird"),
       ("L'assemblée devait désigner le successeur du maître. Un lion est entré dans la tente. Tout le monde a reculé ; il est venu s'allonger devant moi en remuant la queue. Au même instant, un oiseau a crié depuis le mât, en arabe et en berbère : « Victoire et puissance au calife, Prince des Croyants ! » L'assemblée est bouleversée. J'ai élevé ce lion. L'oiseau m'a pris onze mois.",
        "The assembly was to name the master's successor. A lion walked into the tent. Everyone drew back; it came and lay down at my feet, swishing its tail. At that very moment, a bird cried out from the tent pole, in Arabic and in Berber: \"Victory and power to the caliph, Commander of the Faithful!\" The assembly is overwhelmed. I raised that lion. The bird took me eleven months."),
       [
           opt("Lever les yeux vers le mât, l'air surpris.", "Look up at the tent pole, seeming surprised.", S.duel(102, "a", "intrigue", "decent_skill_rating", ("Les tribus jurent dans l'heure", "The tribes swear within the hour", C(15) + T(20) + legit("major_legitimacy_gain")), ("L'oiseau ajoute : « Donne la graine »", "The bird adds: \"Give the seed\"", T(-10) + "add_prestige = major_prestige_loss\n")) + stress(honest="medium"), 50),
           opt("Renvoyer l'oiseau, garder le lion, et parler moi-même.", "Send away the bird, keep the lion, and speak for myself.", S.duel(102, "b", "diplomacy", "decent_skill_rating", ("Un fils de potier, et ils se lèvent pour lui", "A potter's son, and they rise for him", T(25) + legit("major_legitimacy_gain")), ("Ils écoutent surtout le lion", "Mostly, they listen to the lion", T(5) + C(-5))) + stress(honest="-minor"), 45),
       ], left=("root", "personality_cynical"), theme="crown", bg="army_camp", trigger=GT, once=True)

    ev(103, ("Le cheval et le précipice", "The Horse and the Precipice"),
       ("Le dernier émir des hommes voilés tenait une forteresse au bord de la mer. Cette nuit, il a voulu passer à travers mes lignes, sa femme en croupe. Il connaissait mal la falaise. Au matin, on a trouvé le cheval, et la selle brodée, et les deux corps qui se tenaient encore. Mes officiers discutent de ce qu'il faut envoyer à Tinmal. J'ai connu son père. Il priait beaucoup, et gouvernait peu.",
        "The last emir of the veiled men was holding a fortress by the sea. Last night he tried to break through my lines, his wife behind him on the saddle. He did not know the cliff well. In the morning we found the horse, and the embroidered saddle, and the two bodies still holding on to each other. My officers are debating what should be sent to Tinmal. I knew his father. He prayed a great deal, and governed little."),
       [
           opt("Rien. Une tombe, face à la mer.", "Nothing. One grave, facing the sea.", T(5) + "add_piety = medium_piety_gain\n" + legit("minor_legitimacy_gain") + stress(compassionate="-medium"), 45),
           opt("Ce que la coutume exige.", "What custom demands.", C(15) + "add_dread = major_dread_gain\n" + stress(compassionate="medium"), 40),
           opt("Offrir la paix à ses officiers voilés.", "Offer peace to his veiled officers.", C(-10) + T(-5) + "add_prestige = major_prestige_gain\n" + army("veiled_army", "{ value = 600 }", 2, 0, "Six cents hommes voilés se rallient.", "Six hundred veiled men come over to you."), 35),
       ], left=("root", "sadness"), theme="war", bg="battlefield", trigger=GT + "scope:story = { NOT = { has_variable = founded } }", once=True)

    ev(104, ("De Barqa à l'océan", "From Barqa to the Ocean"),
       ("J'ai demandé qu'on mesure l'empire. En parasanges, en long et en large. On retirera un tiers pour les montagnes, les rivières, les marais et les routes, et l'on taxera le reste. Les arpenteurs sont partis avec des cordes, des chameaux et un poète, qu'ils n'avaient pas demandé. Les tribus de la montagne font remarquer que la montagne, justement, était dans le tiers.",
        "I have asked for the empire to be measured. In parasangs, lengthwise and widthwise. One third will be taken off for mountains, rivers, marshes and roads, and the rest will be taxed. The surveyors set out with ropes, camels and a poet, for whom they had not asked. The mountain tribes point out that the mountains, as it happens, were in that third."),
       [
           opt("Et elles y resteront.", "And so they shall remain.", T(15) + cmod("oumma_almohad_survey_modifier", 20) + "add_gold = medium_gold_value\n", 50),
           opt("Tout le monde paie. Même moi.", "Everyone pays. Even I.", T(-20) + C(5) + cmod("oumma_almohad_survey_modifier", 40) + "add_gold = major_gold_value\n" + stress(just="-medium"), 35),
           opt("Lire d'abord le poème.", "Read the poem first.", T(5) + "add_prestige = medium_prestige_gain\nadd_stress = medium_stress_loss\n", 25),
       ], left=("root", "steward"), theme="stewardship", bg="study", trigger=GT + "scope:story = { has_variable = founded }", once=True)

    ev(105, ("L'autre Mahdi", "The Other Mahdi"),
       ("Dans le Sous, un blanchisseur a raccroché son linge et annoncé qu'il était le Guide. En un mois, toutes les plaines l'ont suivi, et il ne me reste, dit-on, que Marrakech et Fès. On rit de lui dans mon conseil. Un blanchisseur ! Le fils du potier ne rit pas. [sheikh.GetFirstName] non plus : il a connu le premier quand il n'était, lui aussi, qu'un homme avec un bâton.",
        "In the Sus, a laundryman hung up his washing and announced that he was the Guide. Within a month all the plains had followed him, and they say I have only Marrakesh and Fez left. They laugh at him in my council. A laundryman! The potter's son is not laughing. Neither is [sheikh.GetFirstName]: he knew the first one, back when he too was only a man with a staff."),
       [
           opt("Marcher avant qu'il n'apprenne à faire la guerre.", "March before he learns how to wage war.", pay("medium") + S.duel(105, "a", "martial", "decent_skill_rating", ("Il tombe au milieu de son linge blanc", "He falls amid his white linen", C(20) + T(10) + "add_prestige = major_prestige_gain\n"), ("Deux campagnes, et beaucoup de veuves", "Two campaigns, and many widows", T(-15) + "add_stress = medium_stress_gain\n")), 50, poor("medium"), can_pay("medium")),
           opt("Lui envoyer trois docteurs, et une seule question.", "Send him three scholars, and a single question.", S.duel(105, "b", "learning", "decent_skill_rating", ("Il ne sait pas répondre. Les plaines rentrent chez elles", "He cannot answer. The plains go home", C(15) + "add_piety = major_piety_gain\n"), ("Il garde les docteurs", "He keeps the scholars", C(-20))), 40),
           opt("Dresser les listes de ceux qui l'ont suivi.", "Draw up lists of those who followed him.", C(10) + T(-20) + cmod("oumma_almohad_fear_modifier", 20) + stress(compassionate="major", vengeful="-medium"), 25, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
       ], left=("root", "worry"), right=("scope:sheikh", "worry"), theme="war", bg="army_camp", trigger=GT, immediate=SHEIKH, once=True)

    ev(106, ("La plaine de Sétif", "The Plain of Sétif"),
       ("Quatre jours de bataille contre les tribus arabes. Elles avaient entravé leurs chameaux et mis leurs femmes au centre, pour ne pas pouvoir fuir. Maintenant c'est fini. J'ai fait garder les tentes des vaincus, et l'on n'a touché ni à une femme ni à un collier. Leurs chefs viennent me voir, méfiants, l'un après l'autre. Ils demandent où est le piège. Ce sont les meilleurs cavaliers du monde, et ils n'ont plus de maître.",
        "Four days of battle against the Arab tribes. They had hobbled their camels and placed their women in the center, so that they could not flee. Now it is over. I have had the tents of the defeated guarded, and not a woman nor a necklace was touched. Their chiefs come to see me, wary, one after another. They ask where the trap is. They are the finest horsemen in the world, and they no longer have a master."),
       [
           opt("Des terres au Maroc, et la prochaine guerre sera la leur.", "Land by the ocean, and the next war shall be theirs.", T(-10) + cmod("oumma_almohad_arabs_modifier", 40) + "create_maa_regiment = {\n\ttype = light_horsemen\n\tcheck_can_recruit = no\n\tsize = 4\n}\n", 55),
           opt("Leurs familles à leurs frais, chez eux.", "Send them home, with their families and their goods.", C(5) + T(5) + "add_piety = major_piety_gain\n" + stress(compassionate="-medium"), 35),
           opt("Mes montagnards passent d'abord.", "My mountain folk come first.", T(20) + "add_gold = medium_gold_value\n", 35),
       ], left=("root", "marshal"), theme="war", bg="battlefield", trigger=GT, once=True)

    ev(107, ("Ceux du Livre", "The People of the Book"),
       ("La question revient à chaque ville prise. Les juifs et les chrétiens y vivaient avant nous, sous la protection de la Loi, contre un impôt. Le credo du maître ne parle pas d'eux ; mes docteurs parlent à sa place. « Une seule porte », disent-ils. Un juge de Cordoue attend dans la cour avec ses deux fils et des livres emballés. Il est poli. Il voudrait seulement savoir s'il doit les déballer.",
        "The question returns with every city we take. Jews and Christians lived there before us, under the protection of the Law, in return for a tax. The master's creed says nothing of them; my scholars speak in his place. \"A single door,\" they say. A judge from Córdoba is waiting in the courtyard with his two sons and his books all packed. He is polite. He would only like to know whether he should unpack them."),
       [
           opt("Une seule porte.", "A single door.", C(25) + cmod("oumma_almohad_strict_modifier", 40) + stress(compassionate="major", just="medium", zealous="-medium"), 45, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("Déballez. La Loi n'a pas changé.", "Unpack them. The Law has not changed.", C(-20) + "add_gold = medium_gold_value\nadd_piety = medium_piety_gain\n" + legit("minor_legitimacy_gain") + stress(just="-medium", zealous="medium"), 35),
           opt("Ne pas répondre, et lui donner une escorte jusqu'au Caire.", "Give no answer, and an escort as far as Cairo.", C(10) + "add_stress = medium_stress_gain\n" + stress(compassionate="-minor"), 30),
       ], left=("root", "thinking"), theme="faith", bg="courtyard", trigger=GT + "scope:story = { has_variable = founded }", once=True)

    ev(108, ("Le bassin des élèves", "The Students' Pool"),
       ("J'ai réuni trois mille garçons, des fils d'anciens et des fils de personne, presque tous du même âge, comme nés d'une seule nuit. Le vendredi, je les interroge moi-même. Ils récitent, ils tirent à l'arc, ils nagent, ils rament sur un bassin que j'ai fait creuser dans le jardin. Les vieux compagnons viennent regarder. Ils ont compris, je crois, que ces enfants vont prendre leurs places.",
        "I have gathered three thousand boys, the sons of elders and the sons of nobody, nearly all the same age, as if born on a single night. On Fridays I question them myself. They recite, they shoot, they swim, they row on a pool I had dug in the garden. The old companions come to watch. They have understood, I think, that these children are going to take their places."),
       [
           opt("Oui. Avec honneur, et une pension.", "Yes. With honor, and a pension.", pay("medium") + T(5) + C(10) + cmod("oumma_almohad_students_modifier", 40), 50, poor("medium"), can_pay("medium")),
           opt("Oui. Dès demain.", "Yes. As of tomorrow.", T(-20) + C(15) + cmod("oumma_almohad_students_modifier", 40) + legit("medium_legitimacy_gain"), 35),
           opt("Chaque élève aura un vieux compagnon pour maître.", "Every student shall have an old companion for a master.", T(20) + "add_stress = minor_stress_gain\n", 40),
       ], left=("root", "personality_content"), theme="learning", bg="garden", trigger=GT + "scope:story = { has_variable = founded }", once=True)

    ev(109, ("Les frères du Mahdi", "The Mahdi's Brothers"),
       ("Il avait des frères. On l'oublie. Eux, non. Ils portent son visage, ils mangent à ma table, et ils se demandent comment l'affaire de leur famille est devenue celle d'un fils de potier. Cette nuit, on a tué le gouverneur de Marrakech dans la rue, et l'on a retrouvé dans le palais une échelle qui n'était à personne. Les tribus me regardent. On ne touche pas au sang du Mahdi.",
        "He had brothers. People forget it. They do not. They wear his face, they eat at my table, and they wonder how their family's affair became that of a potter's son. Last night the governor of Marrakesh was killed in the street, and a ladder that belonged to nobody was found inside the palace. The tribes are watching me. One does not touch the blood of the Mahdi."),
       [
           opt("Le sang du Mahdi, c'est la Loi. Qu'elle s'applique.", "The blood of the Mahdi is the Law. Let it be applied.", C(-10) + T(-10) + legit("major_legitimacy_gain") + "add_dread = major_dread_gain\n" + stress(just="-minor", compassionate="minor"), 45),
           opt("L'exil. À Tinmal, près de sa tombe, avec des gardes.", "Exile. To Tinmal, by his tomb, under guard.", C(10) + "add_character_modifier = { modifier = oumma_claim_hunted_modifier years = 5 }\n" + stress(compassionate="-minor", paranoid="medium"), 45),
           opt("Rendre l'échelle, au dîner, sans un mot.", "Return the ladder, at dinner, without a word.", S.duel(109, "c", "intrigue", "decent_skill_rating", ("Le plus jeune se lève et avoue", "The youngest rises and confesses", T(15) + C(10) + "add_dread = medium_dread_gain\n"), ("Ils remercient pour le dîner", "They thank you for dinner", "add_stress = major_stress_gain\n")), 30),
       ], left=("root", "paranoia"), theme="intrigue", bg="corridor_night", trigger=GT + "scope:story = { has_variable = founded }", once=True)

    ev(110, ("Le livre du calife assassiné", "The Book of the Murdered Caliph"),
       ("On m'apporte de Cordoue un Coran si lourd qu'il faut deux hommes pour le porter. Il a appartenu, dit-on, au calife Uthman, et l'on montre sur quatre feuillets une tache brune qui serait son sang. J'ai fait bâtir pour lui un coffre d'or qui s'ouvre tout seul, avec des ressorts, quand on tourne une clé. En campagne, il marchera devant l'armée, sur une chamelle rouge.",
        "From Córdoba they have brought me a Quran so heavy that it takes two men to carry it. It belonged, they say, to the caliph Uthman, and on four of its leaves people point out a brown stain said to be his blood. I have had a golden chest made for it that opens by itself, on springs, at the turn of a key. On campaign it will walk ahead of the army, on a red she-camel."),
       [
           opt("Devant l'armée, là où tous le verront.", "Ahead of the army, where all can see it.", pay("medium") + C(15) + T(5) + cmod("oumma_almohad_roll_modifier", 20) + "add_prestige = major_prestige_gain\n", 55, poor("medium"), can_pay("medium")),
           opt("Le rendre à Cordoue. La ville pleure, là-bas.", "Return it to Córdoba. The city is in mourning over there.", C(-5) + legit("medium_legitimacy_gain") + "add_piety = major_piety_gain\n", 35),
           opt("Tourner la clé encore une fois, seul.", "Turn the key once more, alone.", "add_stress = major_stress_loss\nadd_learning_lifestyle_xp = 500\n", 25),
       ], left=("root", "admiration"), theme="faith", bg="study", trigger=GT + SPAIN, once=True)

    ev(111, ("Le fils du potier a des fils", "The Potter's Son Has Sons"),
       ("Le maître m'avait choisi parmi tous, moi, un étranger. Il n'a rien dit de mes enfants. Or voici que les gouverneurs m'écrivent, de toutes parts, pour me supplier de désigner mon fils. Les lettres sont émouvantes. Elles se ressemblent beaucoup ; c'est mon secrétaire qui les a dictées. Les vieux compagnons, eux, n'ont rien écrit. Ils attendent de voir si je vais oser les lire à voix haute.",
        "The master chose me from among them all, me, a stranger. He said nothing of my children. And now the governors are writing to me from all sides, begging me to name my own child. The letters are moving. They are very much alike; it was my secretary who dictated them. The old companions have written nothing. They are waiting to see whether I shall dare read them aloud."),
       [
           opt("Les lire. Toutes.", "Read them. All of them.", T(-15) + legit("major_legitimacy_gain") + cmod("oumma_almohad_council_modifier", 10) + stress(honest="medium", ambitious="-medium"), 50),
           opt("« Les Dix choisiront, comme ils m'ont choisi. »", "\"The Ten shall choose, as they chose me.\"", T(25) + C(10) + legit("medium_legitimacy_loss"), 30),
           opt("Donner à chaque fils une province, et à chaque fils un vieux compagnon.", "Give each child a province, and each child an old companion.", T(10) + "add_prestige = medium_prestige_gain\nadd_stress = minor_stress_gain\n", 45),
       ], left=("root", "writing"), theme="family", bg="study", trigger=GT + "scope:story = { has_variable = founded }\nany_child = { is_alive = yes }", once=True)

    # Les héritiers ----------------------------------------------------------------------------
    ev(200, ("L'empire en héritage", "An Empire to Inherit"),
       ("Je suis né dans un palais, moi. Je n'ai pas eu froid à Tinmal, je n'ai pas crié mon nom dans le rang du matin. Je lis le grec en traduction et je connais le prix du marbre. Quand les anciens parlent du temps des roseaux et des chèvres, ils finissent toujours par se tourner vers moi, puis par se taire. L'empire va de Tripoli au Tage. Tout le monde croit encore à la phrase. Je me demande souvent qui est tout le monde.",
        "I was born in a palace. I was never cold at Tinmal, I never shouted my name in the morning line. I read the Greeks in translation, and I know the price of marble. When the elders speak of the days of reeds and goats, they always end up turning toward me, and then falling silent. The empire runs from Tripoli to the Tagus. Everyone still believes in the sentence. I often wonder who everyone is."),
       [
           opt("Leur demander de raconter encore.", "Ask them to tell it again.", T(15) + C(5) + "add_stress = minor_stress_loss\n", 50),
           opt("Faire venir des livres.", "Send for books.", C(-10) + "add_learning_lifestyle_xp = 1500\nadd_prestige = medium_prestige_gain\n" + cmod("oumma_cordoba_open_modifier", 15), 40),
           opt("Demain, je crierai mon nom dans le rang.", "Tomorrow, I shall shout my name in the line.", C(20) + T(5) + "add_stress = minor_stress_gain\n" + stress(arrogant="medium", humble="-medium"), 40),
       ], left=("root", "thinking"), theme="crown", bg="throne_room", trigger=GT)

    ev(201, ("Le ciel est-il éternel ?", "Is the Sky Eternal?"),
       ("Mon médecin, le vieil Ibn Tufayl, m'a présenté un juge de Cordoue. J'ai demandé à ce juge, [philosopher.GetFirstName], ce que les philosophes pensent du ciel : est-il éternel, ou a-t-il commencé ? Il a pâli. Il a juré n'avoir jamais lu de philosophie. Alors je me suis tourné vers Ibn Tufayl et j'ai cité Aristote, Platon, et les réponses des théologiens. J'ai vu le juge reprendre couleur, lentement, comme quelqu'un qui rentre chez lui.",
        "My physician, old Ibn Tufayl, has introduced me to a judge from Córdoba. I asked this judge, [philosopher.GetFirstName], what the philosophers think of the sky: is it eternal, or did it have a beginning? He turned pale. He swore that he had never read any philosophy. So I turned to Ibn Tufayl and quoted Aristotle, Plato, and the theologians' replies. I watched the judge's color return, slowly, like a man coming home."),
       [
           opt("« Aristote est obscur. Explique-le-moi. Tout. »", "\"Aristotle is obscure. Explain him to me. All of him.\"", C(-10) + cmod("oumma_almohad_philosophy_modifier", 25) + like("philosopher", "grateful", 60) + "add_prestige = major_prestige_gain\n" + flag("averroes"), 55),
           opt("Le nommer juge à Séville. Il lira le soir.", "Make him a judge in Seville. He can read in the evenings.", C(5) + legit("minor_legitimacy_gain") + like("philosopher", "grateful", 30) + flag("averroes"), 40),
           opt("« Et qu'en dit le Mahdi ? »", "\"And what does the Mahdi say of it?\"", C(15) + like("philosopher", "scared", 10) + "add_dread = minor_dread_gain\n", 25, "ai_value_modifier = { ai_zeal = 0.4 }"),
       ], left=("root", "personality_rational"), right=("scope:philosopher", "fear"), theme="learning", bg="study", trigger=GT, immediate=PHILO, once=True)

    ev(202, ("Des charrettes devant la porte", "Carts at the Gate"),
       ("Un juriste m'a dit qu'il existait, sur une même question, quatre réponses malikites, parfois cinq. J'ai posé devant moi le Coran, les paroles du Prophète, et un sabre. « Il n'y a que ceci, ai-je dit, et ceci. » À Fès, les charrettes apportent les livres de droit devant la grande porte et l'on y met le feu. Certains juristes les savent par cœur. Ils regardent brûler en remuant les lèvres.",
        "A jurist told me that on any one question there exist four Maliki answers, sometimes five. I laid before me the Quran, the sayings of the Prophet, and a sword. \"There is only this,\" I said, \"and this.\" In Fez, the carts bring the law books to the great gate and they are set on fire. Some of the jurists know them by heart. They watch them burn, their lips moving."),
       [
           opt("Toutes les charrettes.", "Every cart.", C(25) + T(-5) + "add_piety = major_piety_gain\n" + cmod("oumma_almohad_strict_modifier", 20), 45, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("Assez. Payer les juristes pour qu'ils enseignent les sources.", "Enough. Pay the jurists to teach the sources.", pay("medium") + C(10) + legit("medium_legitimacy_gain"), 45, poor("medium"), can_pay("medium")),
           opt("Les laisser recopier, la nuit, ce qu'ils savent.", "Let them write down at night what they know.", C(-15) + T(10) + legit("minor_legitimacy_gain") + stress(compassionate="-minor"), 30),
       ], left=("root", "personality_zealous"), theme="faith", bg="burning_building", trigger=GT, once=True)

    ev(203, ("Le roi des Berbères", "King of the Berbers"),
       ("Les docteurs ont trouvé une phrase. Dans un livre sur les animaux, à l'article de la girafe, [philosopher.GetFirstName] a écrit qu'il en avait vu une « chez le roi des Berbères ». C'est moi. Il jure que c'est une faute du copiste : il avait écrit « le roi des deux rives ». La foule de Cordoue l'a chassé de la mosquée avec son fils. J'ai une guerre à mener contre la Castille, et besoin de tous les docteurs qui l'accusent.",
        "The scholars have found a sentence. In a book on animals, in the entry on the giraffe, [philosopher.GetFirstName] wrote that he had seen one \"at the court of the king of the Berbers\". That is me. He swears it is a copyist's error: he had written \"the king of the two shores\". The crowd in Córdoba drove him out of the mosque, along with his son. I have a war to wage against Castile, and need every scholar who is accusing him."),
       [
           opt("L'exil à Lucena, et ses livres au feu. Sauf la médecine.", "Exile to Lucena, and his books to the fire. Except the medicine.", C(25) + T(5) + "remove_character_modifier = oumma_almohad_philosophy_modifier\nscope:philosopher = { move_to_pool = yes }\n" + stress(just="medium", compassionate="minor"), 40),
           opt("« J'aime beaucoup les girafes. »", "\"I am very fond of giraffes.\"", C(-20) + like("philosopher", "grateful", 80) + "add_learning_lifestyle_xp = 1500\n" + stress(brave="-minor"), 35),
           opt("L'exil. Puis l'appeler à Marrakech, dans un an, sans bruit.", "Exile. Then call him to Marrakesh, a year from now, without fuss.", C(10) + like("philosopher", "disappointed", -20) + "add_intrigue_lifestyle_xp = 750\n", 45),
       ], left=("root", "eyeroll"), right=("scope:philosopher", "grief"), theme="learning", bg="council_chamber", trigger=GT + "scope:story = { has_variable = averroes }\n" + alive("philosopher"), immediate=ref("philosopher"), once=True)

    ev(204, ("Quatre pommes d'or", "Four Golden Apples"),
       ("À Séville, le nouveau minaret n'a pas d'escalier : des rampes, assez larges pour deux cavaliers, afin que le muezzin monte à cheval, car il est vieux. En haut, quatre sphères dorées, de plus en plus petites. Pour faire passer la plus grosse, il a fallu démonter la porte. On a gardé un voile dessus jusqu'à ce matin. Quand il est tombé, des gens ont mis la main devant leurs yeux, à une journée de marche d'ici.",
        "In Seville, the new minaret has no stairs: it has ramps, wide enough for two riders, so that the muezzin may go up on horseback, for he is old. At the top, four gilded spheres, each smaller than the last. To get the largest through, the gate had to be taken down. A veil was kept over them until this morning. When it fell, people shaded their eyes a full day's march away."),
       [
           opt("Monter le premier, à cheval.", "Ride up first.", pay("major") + C(10) + "add_prestige = massive_prestige_gain\n" + city("oumma_almohad_giralda_modifier", 150, "c_sevilla"), 50, poor("major"), can_pay("major")),
           opt("Faire monter le muezzin d'abord.", "Let the muezzin go first.", pay("major") + C(15) + T(5) + "add_piety = major_piety_gain\n" + city("oumma_almohad_giralda_modifier", 150, "c_sevilla"), 45, poor("major"), can_pay("major")),
           opt("Une seule pomme suffira.", "One apple will do.", T(5) + "add_stress = minor_stress_loss\nadd_prestige = minor_prestige_gain\n", 25),
       ], left=("root", "survey"), theme="stewardship", bg="courtyard", trigger=GT + "any_sub_realm_county = { this = title:c_sevilla }", once=True)

    ev(205, ("La réponse au dos", "The Reply on the Back"),
       ("Le roi de Castille m'écrit. Il me propose, puisque j'hésite à venir, de lui envoyer des bateaux, et il viendra me battre chez moi. Mes secrétaires ont préparé onze pages. J'ai retourné la feuille et j'ai écrit au dos : « Retourne vers eux ; nous viendrons avec des troupes auxquelles ils ne résisteront pas. La réponse est ce que tu verras, non ce que tu entendras. »",
        "The king of Castile has written to me. Since I am so slow to come, he suggests that I send him some ships, and he will come and beat me at home. My secretaries have prepared eleven pages. I turned the sheet over and wrote on the back: \"Go back to them; we shall come with troops they cannot withstand. The answer is what you will see, not what you will hear.\""),
       [
           opt("Et maintenant, les troupes.", "And now, the troops.", pay("medium") + S.duel(205, "a", "martial", "decent_skill_rating", ("Alarcos. Le roi s'enfuit sur un âne", "Alarcos. The king flees on a donkey", C(20) + T(15) + "add_prestige = massive_prestige_gain\n" + cmod("oumma_almohad_victory_modifier", 25) + "if = {\n\tlimit = { NOT = { has_nickname = nick_al_mansur } }\n\tgive_nickname = nick_al_mansur\n}\n"),
                      ("On ramène surtout la lettre", "They bring back the letter, and little else", C(-10) + T(-15) + "add_prestige = major_prestige_loss\n")), 55, poor("medium"), can_pay("medium")),
           opt("Envoyer aussi les onze pages.", "Send the eleven pages as well.", T(-5) + "add_diplomacy_lifestyle_xp = 1500\nadd_gold = medium_gold_value\n" + S.tip("truce", "Le Nord vous laisse tranquille quelque temps.", "The north leaves you in peace for a while.", cmod("oumma_almohad_council_modifier", 10)), 30),
       ], left=("root", "writing"), theme="war", bg="study", trigger=GT + SPAIN, once=True)

    ev(206, ("Le vendredi des malades", "The Friday of the Sick"),
       ("J'ai cherché dans Marrakech le terrain le plus plat, et j'y ai fait bâtir un hôpital : des arbres à fruits, de l'eau dans toutes les salles, de la laine l'hiver, du lin l'été. On y soigne tout le monde, et l'on donne au pauvre guéri de quoi vivre le temps de retrouver du travail. Le vendredi, après la prière, j'y vais. « Comment êtes-vous ? Comment vous soigne-t-on ? » Aujourd'hui, un vieux m'a pris la main et m'a demandé la même chose.",
        "I looked for the flattest ground in Marrakesh, and had a hospital built there: fruit trees, water in every ward, wool in winter, linen in summer. Everyone is treated there, and the poor who recover are given enough to live on until they find work. On Fridays, after prayers, I go. \"How are you? How are they treating you?\" Today an old man took my hand and asked me the same."),
       [
           opt("Lui répondre.", "Answer him.", pay("major") + T(10) + C(10) + "add_stress = massive_stress_loss\n" + city("oumma_almohad_hospital_modifier", 80), 50, poor("major"), can_pay("major")),
           opt("« Bien », et passer au lit suivant.", "\"Well,\" and move on to the next bed.", pay("major") + T(10) + legit("medium_legitimacy_gain") + city("oumma_almohad_hospital_modifier", 80), 45, poor("major"), can_pay("major")),
           opt("Tout cela coûte trois mosquées.", "All this costs as much as three mosques.", "add_gold = medium_gold_value\n" + T(-10), 15, "ai_value_modifier = { ai_greed = 0.4 }"),
       ], left=("root", "personality_compassionate"), theme="stewardship", bg="physicians_study", trigger=GT + TOWN, once=True)

    ev(207, ("Les anciens ne se lèvent plus", "The Elders No Longer Rise"),
       ("Ce matin, à mon entrée, [sheikh.GetFirstName] est resté assis. Il a dit que c'était le genou. Trois autres avaient mal au genou aussi. On les a oubliés pour les gouvernements, on a payé les Arabes avant eux, et mon vizir, qui a vingt-huit ans, leur a expliqué hier la tactique de la montagne avec des noisettes.",
        "This morning, when I came in, [sheikh.GetFirstName] stayed seated. He said it was his knee. Three others had trouble with their knees as well. They have been passed over for governorships, the Arabs were paid before them, and yesterday my vizier, who is twenty-eight, explained mountain tactics to them with hazelnuts."),
       [
           opt("M'asseoir par terre, avec eux.", "Sit down on the floor, with them.", T(25) + like("sheikh", "respect", 40) + stress(arrogant="major", humble="-medium"), 45),
           opt("Changer de vizir.", "Change viziers.", T(20) + C(5) + "add_prestige = minor_prestige_loss\nadd_stress = minor_stress_gain\n", 40),
           opt("Changer d'anciens.", "Change elders.", T(-30) + "add_dread = major_dread_gain\n" + legit("minor_legitimacy_gain"), 20, "ai_value_modifier = { ai_vengefulness = 0.3 }"),
       ], left=("root", "disapproval"), right=("scope:sheikh", "boredom"), theme="court", bg="throne_room", trigger=GT, immediate=SHEIKH, once=True)

    ev(208, ("Ceux qui apparaissent dans les cols", "Those Who Appear in the Passes"),
       ("Le pape a prêché la croisade. Des Francs, des Aragonais, des Castillans, des Navarrais, qui se détestent, marchent ensemble. Un berger leur a montré un passage que nous ne gardions pas. Dans ma tente rouge, je lis, assis sur mon bouclier, entouré de ma garde. Les volontaires ont chargé les premiers et ne sont pas revenus. Les Andalous, dont j'ai fait exécuter le gouverneur la semaine dernière, regardent la scène avec attention, sans bouger.",
        "The pope has preached a crusade. Franks, Aragonese, Castilians, Navarrese, who loathe one another, are marching together. A shepherd showed them a pass we were not guarding. In my red tent I am reading, seated on my shield, surrounded by my guard. The volunteers charged first and have not come back. The Andalusians, whose governor I had executed last week, are watching the scene attentively, without moving."),
       [
           opt("Fermer le livre, et monter à cheval.", "Close the book, and mount.", S.duel(208, "a", "martial", "high_skill_rating", ("Le col est à nous ce soir", "The pass is ours by evening", C(20) + T(20) + "add_prestige = massive_prestige_gain\n"), ("Une jument, trois cavaliers, et la route de Séville", "A mare, three riders, and the road to Seville", C(-20) + T(-20) + "add_prestige = massive_prestige_loss\n" + legit("major_legitimacy_loss"))) + stress(craven="major", brave="-medium"), 45),
           opt("Aller demander pardon aux Andalous. Maintenant.", "Go and ask the Andalusians for forgiveness. Now.", S.duel(208, "b", "diplomacy", "high_skill_rating", ("Ils chargent", "They charge", T(25) + C(5) + "add_prestige = major_prestige_gain\n"), ("Ils saluent, et s'en vont", "They salute, and leave", T(-25) + "add_prestige = major_prestige_loss\n")) + stress(arrogant="major", humble="-minor"), 40),
           opt("Reculer jusqu'à la plaine, sans gloire, avec tout le monde.", "Fall back to the plain, without glory, with everyone.", C(-15) + T(10) + "add_prestige = medium_prestige_loss\n" + legit("minor_legitimacy_loss"), 45),
       ], left=("root", "reading"), theme="war", bg="battlefield", trigger=GT + SPAIN + "scope:story = { var:beats >= 5 }", once=True)

    ev(209, ("Les cavaliers des hauts plateaux", "Riders of the High Plains"),
       ("Les Banu Marin ne montaient jamais plus au nord que l'oued, sauf l'été, pour vendre de la laine et acheter du grain. Cet été, ils ont trouvé les villages sans soldats. Ils ont écrit à leurs cousins. Ils ne savent rien du Mahdi ni de l'unicité de Dieu. Ils ont simplement remarqué que personne ne garde la porte.",
        "The Banu Marin never used to come farther north than the river, except in summer, to sell wool and buy grain. This summer, they found the villages without soldiers. They have written to their cousins. They know nothing of the Mahdi, or of the oneness of God. They have simply noticed that nobody is guarding the door."),
       [
           opt("La porte, donc. Tout l'or qu'il faudra.", "The door, then. Whatever gold it takes.", pay("major") + T(20) + "add_prestige = medium_prestige_gain\n", 50, poor("major"), can_pay("major")),
           opt("Les engager. Contre leurs cousins.", "Hire them. Against their cousins.", T(-10) + "create_maa_regiment = {\n\ttype = light_horsemen\n\tcheck_can_recruit = no\n\tsize = 3\n}\n" + "add_intrigue_lifestyle_xp = 1000\n", 40),
           opt("Leur envoyer des docteurs.", "Send them scholars.", C(15) + T(-10), 30),
       ], left=("root", "worry"), theme="war", bg="wilderness_desert", trigger=GT + "scope:story = { var:beats >= 4 }", once=True)

    ev(210, ("Une question d'enfant", "A Child's Question"),
       ("Je donnais la leçon à l'un des enfants du palais. Nous en étions au Mahdi, qui ne pouvait pas se tromper. « Jamais ? » « Jamais. » « Même quand il dormait ? » J'ai ouvert la bouche. Dans le couloir, un garde a cessé de marcher. Il y a dans cet empire des milliers de gens qui, depuis cent ans, ouvrent la bouche à cet endroit précis, et la referment.",
        "I was giving one of the palace children a lesson. We had come to the Mahdi, who could not be mistaken. \"Never?\" \"Never.\" \"Not even when he was asleep?\" I opened my mouth. In the corridor, a guard stopped walking. There are thousands of people in this empire who, for a hundred years, have opened their mouths at this very point, and closed them again."),
       [
           opt("« Même quand il dormait. »", "\"Not even when he was asleep.\"", C(15) + stress(honest="medium", zealous="-minor"), 50),
           opt("« C'était un homme, et il avait un bâton. »", "\"He was a man, and he had a staff.\"", C(-20) + T(5) + "add_stress = major_stress_loss\n" + stress(honest="-medium", zealous="medium"), 25),
           opt("« Demande-le au garde. »", "\"Ask the guard.\"", C(-5) + T(10) + "add_stress = minor_stress_loss\n", 30),
       ], left=("root", "shock"), theme="learning", bg="study", trigger=GT, once=True)

    # Les autres, et la fin -----------------------------------------------------------------------
    ev(410, ("La phrase a pris Marrakech", "The Sentence Has Taken Marrakesh"),
       ("La nouvelle arrive avec les marchands de cuir : [victor.GetFirstName] est maître de Marrakech, et le Maghreb prie derrière les gens de la montagne. Ils étaient dix sous un arbre. Ils ont maintenant un empire à remplir, des tribus qui se jalousent, des livres qu'ils voudraient brûler et d'autres qu'ils vont aimer. L'autre rive est en vue.",
        "The news arrives with the leather merchants: [victor.GetFirstName] is master of Marrakesh, and the Maghreb prays behind the people of the mountain. They were ten beneath a tree. Now they have an empire to fill, tribes who envy one another, books they would like to burn, and others they are going to love. The far shore is in sight."),
       [
           opt("Je continue ma propre histoire.", "I continue my own story.", "", 100),
           opt("Devenir [victor.GetFirstName].", "Become [victor.GetFirstName].", "custom_tooltip = oumma_almohad_become_tt\nset_player_character = scope:victor\n", 0, "", "scope:victor ?= {\n\tis_alive = yes\n\tis_ai = yes\n\tis_landed = yes\n}"),
       ], left=("scope:victor", "personality_zealous"), theme="faith", bg="market", trigger="scope:victor ?= {\n\tis_alive = yes\n\tis_landed = yes\n}\nis_ai = no")
    S.text("oumma_almohad_become_tt", "Vous jouez désormais [victor.GetFirstName] et sa maison. Votre personnage actuel passe à l'ordinateur.", "You now play as [victor.GetFirstName] and the victor's house. Your current character is handed to the computer.")

    END = "hidden_effect = {\n\tset_global_variable = { name = oumma_almohad_done value = yes }\n\tscope:story = { end_story = yes }\n}\n"
    ev(900, ("La phrase tient toujours", "The Sentence Still Holds"),
       ("Un voyageur parti de Tripoli est arrivé à Séville. Il a dormi chaque soir dans une ville où l'on disait mon nom, payé partout avec la même pièce carrée, et personne ne lui a pris sa mule. Il me le raconte comme un prodige. J'ai fait monter le plus vieux des anciens, celui qui a connu ceux qui avaient connu l'arbre, pour qu'il l'entende aussi. Il a demandé si le vin était toujours interdit. Puis il s'est rendormi, content.",
        "A traveler who set out from Tripoli has reached Seville. Every night he slept in a town where my name was spoken, everywhere he paid with the same square coin, and nobody took his mule. He tells me of it as if it were a miracle. I had the oldest of the elders brought up, the one who knew those who had known the tree, so that he might hear it too. He asked whether wine was still forbidden. Then he fell asleep again, content."),
       [
           opt("Que l'on plante un caroubier dans chaque ville.", "Let a carob tree be planted in every city.", cmod("oumma_almohad_unity_modifier", 100) + "house ?= { add_house_modifier = { modifier = oumma_almohad_unity_modifier years = 100 } }\nadd_piety = massive_piety_gain\n" + legit("major_legitimacy_gain") + END, 50),
           opt("Offrir au voyageur une seconde mule.", "Give the traveler a second mule.", "house ?= { add_house_modifier = { modifier = oumma_almohad_unity_modifier years = 200 } }\nadd_prestige = massive_prestige_gain\nadd_stress = major_stress_loss\n" + END, 50),
       ], left=("root", "personality_content"), theme="crown", bg="throne_room", trigger=GT)

    ev(901, ("Trois lettres de félicitations", "Three Letters of Congratulation"),
       ("Le gouverneur de Tunis m'écrit qu'il est désormais plus fidèle au Mahdi que moi, et qu'à ce titre il gouvernera seul. Celui de Tlemcen se dit très malade et garde les impôts pour ses remèdes. Le troisième n'a pas écrit ; ce sont ses cavaliers qui sont venus. À Marrakech, les anciens de deux tribus ont chacun un calife de rechange. L'un des deux a neuf ans.",
        "The governor of Tunis writes that he is now more faithful to the Mahdi than I am, and on that account will govern alone. The one in Tlemcen says he is very ill, and is keeping the taxes to pay for his medicine. The third did not write; it was his horsemen who came. In Marrakesh, the elders of two tribes each have a spare caliph. One of the two is nine years old."),
       [
           opt("Garder la capitale, et la tombe.", "Keep the capital, and the tomb.", S.tip("breakup", "#N Vos trois plus puissants vassaux deviennent indépendants.#!", "#N Your three most powerful vassals become independent.#!", "oumma_almohad_breakup_effect = yes\n") + legit("medium_legitimacy_loss") + END, 55),
           opt("Remonter à Tinmal, et redescendre comme la première fois.", "Go back up to Tinmal, and come down again as we did the first time.",
               S.duel(901, "b", "martial", "high_skill_rating", ("La montagne descend. Les trois lettres sont retirées", "The mountain comes down. The three letters are withdrawn", "add_prestige = massive_prestige_gain\nadd_piety = major_piety_gain\n" + legit("major_legitimacy_gain")),
                      ("La montagne écoute poliment", "The mountain listens politely", "oumma_almohad_breakup_effect = yes\n" + legit("major_legitimacy_loss") + "add_prestige = major_prestige_loss\n"), base=45) + END, 40),
           opt("Trois réponses, trois coffres.", "Three replies, three chests.", "remove_short_term_gold = massive_gold_value\n" + legit("minor_legitimacy_loss") + "add_prestige = major_prestige_loss\n" + END, 40, "", "short_term_gold >= massive_gold_value"),
       ], left=("root", "reading"), theme="realm", bg="throne_room", trigger=GT)

    S.hidden(9980, "scope:story = { oumma_almohad_transfer_effect = yes }\n", trigger="exists = scope:story", scope="landed_title")
    S.hidden(9981, "oumma_almohad_start_effect = yes\n")


def main():
    scripts()
    events()
    S.write_events("events/oumma_almohad_events.txt")
    write_loc(S.L, NS)
    print("Almohades écrits :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
