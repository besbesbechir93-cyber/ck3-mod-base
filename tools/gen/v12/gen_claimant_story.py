"""Récit « Le rêve du califat » (0.14.0) : n'importe qui peut vouloir devenir calife, et y arriver.

Aventurier, comte, duc ou roi. Cinq manières d'y prétendre (sang du Prophète, savoir, attente du Mahdi, choix des
croyants, héritier caché), qui changent les épreuves. Deux jauges : la renommée et le droit. Trois temps : la rumeur,
l'étendard, le jeune califat. Un aventurier prend sa terre par l'invasion du jeu, un vassal par l'indépendance.
La proclamation passe par oumma_rival_proclaim_effect : le nouveau calife entre dans la concurrence des califats.

    python3 tools/gen/v12/gen_claimant_story.py
"""
from story_lib import (Story, artifact, beat, block, can_pay, cycle, decision, later, legit, like, log, mods_file, opt, pay, pool, poor,
                       pulse, stress, write_loc)

NS = "oumma_claim"
S = Story(NS, "gen_claimant_story.py", {
    "renown": ("Renommée", "Renown", 1, ""),
    "right": ("Droit au califat", "Right to the Caliphate", 1, ""),
})
R = lambda n: S.g("renown", n)  # noqa: E731
Q = lambda n: S.g("right", n)   # noqa: E731
GT = "exists = scope:story\nscope:story.story_owner = root\n"
KEY = "oumma_story_claimant"
PATHS = ("blood", "learning", "awaited", "chosen", "hidden")


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def path(p):
    return f"scope:story = {{ has_variable = path_{p} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def scripts():
    fig = cycle(S, KEY, "story_icon_palace_politics", "desert", [("renown", 10), ("right", 10)], ("friend", "preacher", "hidden_heir"),
                "set_variable = { name = banners_lost value = 0 }\n",
                """if = {
	limit = { story_owner.player_heir ?= { is_alive = yes oumma_is_muslim_trigger = yes } }
	make_story_owner = story_owner.player_heir
	change_variable = { name = renown add = -20 }
	clamp_variable = { name = renown min = 5 max = 100 }
	story_owner = { trigger_event = { id = oumma_claim.0090 days = 20 } }
}
else = { end_story = yes }
""", "oumma_claim_upkeep_effect = yes\n", [
                    pulse("150 260", [
                        ("var:phase = 3\nvar:beats >= 6", "story_owner = { trigger_event = oumma_claim.0390 }\n"),
                        ("var:phase = 3", beat("oumma_claim_caliph_events")),
                        ("var:phase = 1\nvar:beats = 0", beat("oumma_claim.0010")),
                        ("var:phase = 1\nvar:beats = 2", beat("oumma_claim.0011")),
                        ("var:phase = 1\nvar:renown >= 50\nvar:beats >= 5",
                         "set_variable = { name = phase value = 2 }\nset_variable = { name = beats value = 0 }\nstory_owner = { trigger_event = oumma_claim.0200 }\n"),
                        ("var:phase = 1", beat("oumma_claim_rumor_events")),
                        ("always = yes", beat("oumma_claim_banner_events")),
                    ])])
    S.put("common/scripted_effects/oumma_claim_effects.txt", fig + """
# scope = personnage. $PATH$ : blood, learning, awaited, chosen ou hidden.
oumma_claim_start_effect = {
	save_scope_as = claimant
	custom_tooltip = oumma_claim_start_tt
	# Le récit n'existe pas encore quand le jeu affiche l'infobulle.
	hidden_effect = {
		create_story = {
			type = oumma_story_claimant
			save_scope_as = story
		}
		scope:story ?= { set_variable = { name = path_$PATH$ value = yes } }
		set_global_variable = { name = oumma_claim_recent value = yes years = 25 }
	}
	""" + log("claimant_story", "|path= $PATH$ |who=[THIS.Char.GetLogName]").replace("\n", "\n\t").rstrip("\t") + """}

# scope = récit. Un compagnon : $ROLE$ friend, preacher ou hidden_heir.
oumma_claim_companion_effect = {
	story_owner = { save_scope_as = claimant }
	create_character = {
		employer = scope:claimant
		gender_female_chance = 0
		age = $AGE$
		faith = scope:claimant.faith
		rite = scope:claimant.rite
		culture = scope:claimant.culture
		dynasty = none
		trait = $EDUCATION$
		random_traits = yes
		save_scope_as = companion
	}
	set_variable = { name = $ROLE$ value = scope:companion }
	oumma_claim_figures_effect = yes
}

# scope = récit, chaque mois. La guerre de l'étendard est-elle finie, et comment ?
oumma_claim_banner_outcome_effect = {
	if = {
		limit = {
			has_variable = banner_war
			story_owner = { any_character_war = { primary_attacker = root.story_owner } }
		}
		set_variable = { name = banner_fought value = yes }
	}
	# Aucune guerre n'a commencé (pas de voisin à attaquer) : ce n'est pas une défaite.
	else_if = {
		limit = {
			has_variable = banner_war
			NOT = { has_variable = banner_begins }
			NOT = { has_variable = banner_fought }
		}
		remove_variable = banner_war
	}
	else_if = {
		limit = {
			has_variable = banner_war
			has_variable = banner_fought
			story_owner = {
				is_alive = yes
			}
		}
		remove_variable = banner_war
		if = {
			limit = { oumma_claim_banner_won_trigger = yes }
			story_owner = { trigger_event = oumma_claim.0208 }
			""" + log("claimant_banner_end", "|how=won").replace("\n", "\n\t\t\t").rstrip("\t") + """
		}
		else = {
			change_variable = { name = banners_lost add = 1 }
			set_variable = { name = banner_defeat value = yes years = 10 }
			if = {
				limit = { var:banners_lost >= 3 }
				story_owner = { trigger_event = oumma_claim.0209 }
			}
			else = { story_owner = { trigger_event = oumma_claim.0207 } }
			""" + log("claimant_banner_end", "|how=lost").replace("\n", "\n\t\t\t").rstrip("\t") + """
		}
	}
}

# scope = récit, chaque mois.
oumma_claim_upkeep_effect = {
	save_scope_as = story
	oumma_claim_figures_effect = yes
	oumma_claim_banner_outcome_effect = yes
	if = {
		limit = { story_owner = { oumma_is_muslim_trigger = no } }
		end_story = yes
	}
	# Devenu calife, par ce récit ou par un autre chemin.
	else_if = {
		limit = {
			var:phase < 3
			story_owner = { oumma_is_caliph_trigger = yes }
		}
		set_variable = { name = phase value = 3 }
		set_variable = { name = beats value = 0 }
		story_owner = { trigger_event = { id = oumma_claim.0300 days = 3 } }
	}
	else_if = {
		limit = {
			var:phase = 3
			story_owner = { oumma_is_caliph_trigger = no }
		}
		story_owner = { trigger_event = oumma_claim.0391 }
		end_story = yes
	}
	else_if = {
		limit = { var:renown <= 0 }
		story_owner = { trigger_event = oumma_claim.0392 }
		end_story = yes
	}
}

# scope = prétendant. L'étendard est levé, selon sa condition.
oumma_claim_raise_banner_effect = {
	save_scope_as = claimant
	custom_tooltip = oumma_claim_banner_tt
	hidden_effect = {
		if = {
			limit = { is_landless_adventurer = yes }
			location.county.duchy = { save_scope_as = goal }
			location.county.holder.top_liege = { save_scope_as = foe }
			add_pressed_claim = scope:goal
			start_war = {
				cb = ep3_laamp_adventurer_duchy_invasion
				target = scope:foe
				claimant = root
				target_title = scope:goal
			}
		}
		else_if = {
			limit = { is_independent_ruler = no }
			liege = { save_scope_as = foe }
			start_war = {
				cb = independence_war
				target = scope:foe
			}
		}
		else = {
			oumma_claim_pick_neighbor_effect = yes
			if = {
				limit = { exists = scope:goal }
				add_pressed_claim = scope:goal
				start_war = {
					cb = claim_cb
					target = scope:foe
					claimant = scope:claimant
					target_title = scope:goal
				}
			}
		}
		if = {
			limit = {
				exists = scope:foe
				OR = {
					exists = scope:goal
					is_independent_ruler = no
				}
			}
			spawn_army = {
				name = oumma_claim_army
				levies = oumma_claim_levies
				men_at_arms = { type = light_horsemen stacks = oumma_claim_companies }
				men_at_arms = { type = bowmen stacks = oumma_claim_companies }
				location = root.location
				uses_supply = no
				inheritable = yes
			}
		}
		scope:story = {
			set_variable = { name = banner value = yes years = 6 }
			# L'issue de la guerre est lue chaque mois par oumma_claim_banner_outcome_effect.
			set_variable = { name = banner_war value = yes }
			set_variable = { name = banner_begins value = yes days = 40 }
			remove_variable = banner_fought
			remove_variable = banner_goal
			remove_variable = banner_landless
			if = {
				limit = { scope:claimant = { is_landless_adventurer = yes } }
				set_variable = { name = banner_landless value = yes }
			}
			if = {
				limit = { exists = scope:goal }
				set_variable = { name = banner_goal value = scope:goal }
			}
		}
		""" + log("claimant_banner", "|who=[THIS.Char.GetLogName]").replace("\n", "\n\t\t").rstrip("\t") + """
	}
}

# scope = souverain indépendant. Le duché d'un voisin musulman, ou à défaut d'un autre voisin.
oumma_claim_pick_neighbor_effect = {
	random_neighboring_top_liege_realm_owner = {
		limit = {
			NOT = { is_allied_to = root }
			NOT = { has_truce = root }
		}
		weight = {
			base = 1
			modifier = { add = 10 oumma_is_muslim_trigger = yes }
		}
		save_scope_as = foe
		random_sub_realm_county = {
			limit = {
				duchy.holder ?= { target_is_same_character_or_above = scope:foe }
			}
			weight = {
				base = 1
				modifier = {
					add = 20
					any_neighboring_county = { holder.top_liege = root }
				}
			}
			duchy = { save_scope_as = goal }
		}
	}
}
""")
    S.put("common/script_values/oumma_claim_values.txt", """
# Les fidèles en armes, selon la renommée et la force de l'adversaire : 800 à 10 300.
oumma_claim_levies = {
	value = 800
	if = {
		limit = { exists = scope:story }
		add = {
			value = scope:story.var:renown
			multiply = 45
		}
	}
	# Plus le maître est grand, plus il a de mécontents. scope:foe = souverain attaqué.
	if = {
		limit = {
			exists = scope:story
			exists = scope:foe
		}
		add = {
			value = scope:foe.max_military_strength
			multiply = {
				value = scope:story.var:renown
				divide = 200
			}
			max = 5000
		}
	}
	round = yes
}

oumma_claim_companies = {
	value = 3
	if = {
		limit = { exists = scope:foe }
		add = {
			value = scope:foe.max_military_strength
			divide = 2000
			max = 5
		}
	}
	round = yes
}

# scope = prétendant IA : ses forces et les fidèles attendus.
oumma_claim_hope = {
	value = max_military_strength
	add = 5000
	multiply = 1.25
}

# scope = souverain visé : déjà en guerre, il ne peut opposer que la moitié de ses forces.
oumma_claim_foe_weight = {
	value = max_military_strength
	if = {
		limit = { is_at_war = yes }
		multiply = 0.5
	}
}
""")
    S.put("common/scripted_triggers/oumma_claim_triggers.txt", """
# scope = personnage. Peut-il rêver du califat ? Un non-musulman le peut s'il vit en terre d'islam.
oumma_claim_dreamer_trigger = {
	is_adult = yes
	is_ruler = yes
	oumma_is_caliph_trigger = no
	NOT = {
		any_owned_story = {
			OR = {
				story_type = oumma_story_claimant
				story_type = oumma_story_cordoba
				story_type = oumma_story_almohad
				story_type = oumma_story_mahdi
			}
		}
	}
	OR = {
		oumma_is_muslim_trigger = yes
		location.county ?= { religion = religion:islam_religion }
	}
}

oumma_claim_story_trigger = {
	any_owned_story = {
		story_type = oumma_story_claimant
		var:phase < 3
	}
}

# scope = récit. La terre visée est tenue ; sans terre visée, l'indépendance est acquise.
oumma_claim_banner_won_trigger = {
	trigger_if = {
		limit = { has_variable = banner_goal }
		OR = {
			var:banner_goal.holder ?= story_owner
			# Un aventurier reçoit les comtés, le titre de duché ne suit pas toujours.
			AND = {
				has_variable = banner_landless
				story_owner = { is_landed = yes }
			}
		}
	}
	trigger_else = { story_owner = { is_independent_ruler = yes is_landed = yes } }
}

# scope = prétendant IA. Il attend une chance : un maître faible, ou occupé ailleurs.
oumma_claim_banner_chance_trigger = {
	trigger_if = {
		limit = { is_landless_adventurer = yes }
		location.county.holder.top_liege ?= { oumma_claim_foe_weight <= root.oumma_claim_hope }
	}
	trigger_else_if = {
		limit = { is_independent_ruler = no }
		liege ?= { oumma_claim_foe_weight <= root.oumma_claim_hope }
	}
	trigger_else = { always = yes }
}

# scope = prétendant qui tient une terre à lui.
oumma_claim_ready_land_trigger = {
	is_landed = yes
	is_independent_ruler = yes
	highest_held_title_tier >= tier_duchy
}
""")
    ds = "random_owned_story = {\n\tlimit = { story_type = oumma_story_claimant }\n\tsave_scope_as = story\n}\n"
    dec = decision(S, "oumma_claim_dream_decision", ("Rêver du califat", "Dream of the Caliphate"),
                   ("Un califat n'a jamais appartenu qu'à ceux qui ont osé le dire tout haut. Des fils de rois, des marchands, des maîtres d'école et des esclaves affranchis l'ont tenté. La plupart sont morts. On se souvient des autres.",
                    "The caliphate has only ever belonged to those who dared to say it aloud. Sons of kings, merchants, schoolmasters and freed slaves have all tried. Most of them died. The others are remembered."),
                   ("Commencer un long chemin vers le califat", "Begin a long road toward the caliphate"), ("Oser y penser", "Dare to Think It"),
                   "oumma_claim_dreamer_trigger = yes\n", "trigger_event = oumma_claim.0001\n", cost="prestige = 150", years=5, ai=0,
                   ai_mods="modifier = {\n\tadd = 6\n\thas_trait = ambitious\n\tai_zeal >= 25\n\toumma_is_muslim_trigger = yes\n\thighest_held_title_tier >= tier_duchy\n\tNOT = { has_global_variable = oumma_claim_recent }\n}",
                   picture="decision_destiny_goal", sort=95)
    dec += decision(S, "oumma_claim_preach_decision", ("Prêcher de village en village", "Preach from Village to Village"),
                    ("Une mosquée de terre battue, vingt paysans, un âne qui braie au mauvais moment. Tous les califats ont commencé par là.",
                     "A mosque of beaten earth, twenty peasants, a donkey braying at the wrong moment. Every caliphate began there."),
                    ("Faire connaître votre nom", "Make your name known"), ("Prendre la route", "Take the Road"),
                    "oumma_claim_story_trigger = yes\n", ds + "trigger_event = { on_action = oumma_claim_preach_events }\n", cost="piety = 75", years=1, ai=50, picture="decision_personal_religious", sort=94)
    dec += decision(S, "oumma_claim_scholars_decision", ("Consulter les savants", "Consult the Scholars"),
                    ("Un fou peut lever une armée. Il faut un juriste pour en faire un calife.", "A madman can raise an army. It takes a jurist to make him a caliph."),
                    ("Renforcer votre droit au califat", "Strengthen your right to the caliphate"), ("Poser la question", "Ask the Question"),
                    "oumma_claim_story_trigger = yes\n", ds + "trigger_event = { on_action = oumma_claim_scholar_events }\n", cost="gold = minor_gold_value", years=2, ai=50, picture="decision_erudition", sort=93)
    dec += decision(S, "oumma_claim_banner_decision", ("Lever l'étendard", "Raise the Banner"),
                    ("Un droit sans terre est une opinion. Mes fidèles ont enterré des lances sous les palmiers ; il suffit de leur dire où creuser.",
                     "A right without land is an opinion. My followers have buried spears under the palm trees; I need only tell them where to dig."),
                    ("Prendre une terre, ou votre liberté, par les armes", "Take a land, or your freedom, by force"), ("Déterrer les lances", "Dig Up the Spears"),
                    "oumma_claim_story_trigger = yes\nany_owned_story = {\n\tstory_type = oumma_story_claimant\n\tvar:phase = 2\n}\n",
                    ds + "oumma_claim_raise_banner_effect = yes\n",
                    valid="is_at_war = no\ncustom_tooltip = {\n\ttext = oumma_claim_renown_40_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_claimant\n\t\tvar:renown >= 40\n\t}\n}\n"
                          "custom_tooltip = {\n\ttext = oumma_claim_banner_place_tt\n\tOR = {\n\t\tis_landless_adventurer = no\n\t\tlocation.county.holder.top_liege ?= { NOT = { this = root } }\n\t}\n}\n"
                          "custom_tooltip = {\n\ttext = oumma_claim_banner_admin_tt\n\tNAND = {\n\t\tis_independent_ruler = no\n\t\tgovernment_has_mechanic = administrative\n\t}\n}\n"
                          + "custom_tooltip = {\n\ttext = oumma_claim_banner_defeat_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_claimant\n\t\tNOT = { has_variable = banner_defeat }\n\t}\n}\n",
                    ai_mods="modifier = {\n\tfactor = 0\n\toumma_claim_banner_chance_trigger = no\n}",
                    years=6, ai=60, picture="decision_levy_outcasts", sort=92)
    dec += decision(S, "oumma_claim_proclaim_decision", ("Recevoir le serment", "Receive the Oath"),
                    ("Une main tendue, une autre qui la serre. C'est tout. C'est ainsi qu'on fait un calife depuis le premier jour, et le reste, les palais, les tambours, les poètes, n'est venu qu'après.",
                     "One hand held out, another that clasps it. That is all. That is how caliphs have been made since the first day; the rest, the palaces, the drums, the poets, only came later."),
                    ("Devenir calife", "Become caliph"), ("Tendre la main", "Hold Out My Hand"),
                    "oumma_claim_story_trigger = yes\n", ds + "trigger_event = oumma_claim.0290\n",
                    valid="custom_tooltip = {\n\ttext = oumma_claim_land_tt\n\toumma_claim_ready_land_trigger = yes\n}\ncustom_tooltip = {\n\ttext = oumma_claim_renown_70_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_claimant\n\t\tvar:renown >= 70\n\t}\n}\n"
                          "custom_tooltip = {\n\ttext = oumma_claim_right_60_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_claimant\n\t\tvar:right >= 60\n\t}\n}\ncustom_tooltip = {\n\ttext = pam_antipope_clerical_gender_tt\n\trite = { rite_has_allowed_gender_for_clergy = root }\n}\n",
                    years=1, ai=100, picture="decision_major_religion", sort=96)
    S.put("common/decisions/oumma_claim_decisions.txt", "\n" + dec)
    for k, fr, en in (
        (KEY, "Le rêve du califat", "The Dream of the Caliphate"),
        (KEY + "_desc", "Un jour, une idée est venue, et elle n'est pas repartie. Des gens commencent à la partager, ce qui est à la fois rassurant et dangereux.",
         "One day an idea came, and it did not leave. People are beginning to share it, which is both comforting and dangerous."),
        (NS + "_story_info", "Pour être proclamé, il faut 70 de renommée, 60 de droit, un duché et l'indépendance. Entre les évènements, vos décisions vous y mènent : prêcher, consulter les savants, puis lever l'étendard pour prendre une terre. À 0 de renommée, le rêve s'éteint. Ce récit passe à votre héritier.",
         "To be proclaimed, you need 70 renown, 60 right, a duchy and independence. Between events, your decisions lead you there: preach, consult the scholars, then raise the banner to take a land. At 0 renown, the dream dies. This story passes to your heir."),
        (NS + "_figures_label", "Vos compagnons", "Your Companions"),
        (NS + "_renown_label", "Renommée", "Renown"),
        (NS + "_renown_label_tt", "Ceux qui connaissent votre nom, et ceux qui prendraient les armes pour lui.", "Those who know your name, and those who would take up arms for it."),
        (NS + "_right_label", "Droit au califat", "Right to the Caliphate"),
        (NS + "_right_label_tt", "Ce que les savants, les anciens et votre propre conscience en disent.", "What the scholars, the elders and your own conscience have to say about it."),
        (NS + "_renown_40_tt", "Votre renommée atteint 40", "Your renown is at least 40"),
        (NS + "_renown_70_tt", "Votre renommée atteint 70", "Your renown is at least 70"),
        (NS + "_right_60_tt", "Votre droit au califat atteint 60", "Your right to the caliphate is at least 60"),
        (NS + "_land_tt", "Vous êtes un souverain indépendant, duc ou plus", "You are an independent ruler of at least ducal rank"),
        (NS + "_banner_place_tt", "Vous vous trouvez sur les terres d'un autre", "You are on another ruler's land"),
        (NS + "_banner_tt", "Vos fidèles prennent les armes. Aventurier, vous attaquez le duché où vous campez. Vassal, vous réclamez l'indépendance. Souverain, vous revendiquez le duché d'un voisin. Après une défaite, il faut attendre dix ans ; à la troisième, le rêve s'éteint.",
         "Your followers take up arms. As an adventurer, you attack the duchy where you are camped. As a vassal, you demand independence. As a sovereign, you claim a neighbor's duchy. After a defeat you must wait ten years; the third ends the dream."),
        (NS + "_banner_admin_tt", "Vous n'êtes pas le gouverneur nommé d'un État administratif", "You are not an appointed governor of an administrative realm"),
        (NS + "_banner_defeat_tt", "Dix ans ont passé depuis votre dernière défaite", "Ten years have passed since your last defeat"),
        (NS + "_army", "Fidèles en armes", "Armed Followers"),
        (NS + "_proclaimed_tt", "Vous devenez calife. Si votre foi a déjà un calife, vous devenez son rival.", "You become caliph. If your faith already has a caliph, you become a rival."),
        (NS + "_imam_tt", "Votre foi ne connaît pas de calife. Vos fidèles vous élisent imam, et votre maison en garde l'honneur.", "Your faith knows no caliph. Your followers elect you imam, and your house keeps the honor."),
    ):
        S.text(k, fr, en)
    rows = (
        ("oumma_claim_oath_modifier", "piety_positive", "monthly_piety = 1\nmonthly_legitimacy_add = 0.3\nvassal_opinion = 5",
         "Le serment des premiers", "Oath of the First", "Ils étaient quarante à tendre la main. Ils ne laisseront personne dire qu'ils se sont trompés.", "Forty of them held out a hand. They will let nobody say they were mistaken."),
        ("oumma_claim_imam_modifier", "piety_positive", "monthly_piety_gain_mult = 0.25\nvassal_opinion = 10\nlevy_size = 0.1",
         "Imam élu", "Elected Imam", "Choisi par les croyants, et révocable par eux.", "Chosen by the believers, who may also choose again."),
        ("oumma_claim_pension_modifier", "stewardship_positive", "domain_tax_mult = 0.1\nmonthly_prestige_gain_mult = -0.15",
         "Pensionné du calife", "The Caliph's Pensioner", "L'or arrive chaque mois, avec les salutations d'usage.", "The gold arrives every month, with the customary greetings."),
        ("oumma_claim_hunted_modifier", "intrigue_negative", "enemy_hostile_scheme_success_chance_max_add = 10\nstress_gain_mult = 0.15",
         "Un nom sur une liste", "A Name on a List", "Quelqu'un, dans un bureau lointain, a écrit votre nom et l'a souligné.", "Someone, in a distant office, has written down your name and underlined it."),
        ("oumma_claim_house_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.1\nmonthly_legitimacy_add = 0.3",
         "Maison de califes", "House of Caliphs", "Il y a eu un premier jour, et quelqu'un de cette maison l'a osé.", "There was a first day, and someone of this house dared it."),
        ("oumma_claim_cloak_modifier", "piety_positive", "monthly_piety = 0.5\nmonthly_prestige = 0.3", "Le manteau rapiécé", "The Patched Cloak", "", ""),
    )
    S.put("common/modifiers/oumma_claim_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr or fr, den or en)
    S.put("common/on_action/oumma_claim_on_actions.txt", "\n" + "\n".join((
        pool("oumma_claim_rumor_events", (100, "oumma_claim.0100"), (100, "oumma_claim.0101"), (100, "oumma_claim.0102"), (100, "oumma_claim.0103"), (300, "oumma_claim.0110"),
             (300, "oumma_claim.0111"), (300, "oumma_claim.0112"), (300, "oumma_claim.0113"), (300, "oumma_claim.0114"), (60, "oumma_claim.0104")),
        pool("oumma_claim_banner_events", (100, "0"), (150, "oumma_claim.0201"), (150, "oumma_claim.0202"), (150, "oumma_claim.0203"), (100, "oumma_claim.0204"), (150, "oumma_claim.0205"), (300, "oumma_claim.0206")),
        pool("oumma_claim_preach_events", (100, "oumma_claim.0120"), (100, "oumma_claim.0121"), (100, "oumma_claim.0122")),
        pool("oumma_claim_scholar_events", (100, "oumma_claim.0130"), (100, "oumma_claim.0131")),
        pool("oumma_claim_caliph_events", (100, "oumma_claim.0301"), (100, "oumma_claim.0302"), (100, "oumma_claim.0303"), (100, "oumma_claim.0304"), (100, "oumma_claim.0305"), (100, "oumma_claim.0306")),
    )))


def events():
    ev = S.ev
    PR, FRD, HID = ref("preacher"), ref("friend"), ref("hidden_heir")

    def start(p):
        return f"oumma_claim_start_effect = {{ PATH = {p} }}\n"

    S.text("oumma_claim_start_tt", "Le récit « Le rêve du califat » commence.", "The story \"The Dream of the Caliphate\" begins.")
    S.text("oumma_claim_banner_open_tt", "Vous pouvez lever l'étendard.", "You can now raise the banner.")
    BANNER = "custom_tooltip = oumma_claim_banner_open_tt\n"
    SHAHADA = "if = {\n\tlimit = { oumma_is_muslim_trigger = no }\n\tset_character_faith_with_conversion = faith:sunni\n}\n"
    ev(1, ("Une idée la nuit", "An Idea in the Night"),
       ("Je ne dormais pas. J'écoutais quelqu'un, dehors, réciter la liste des califes, comme on compte des moutons. Des saints, des soldats, des ivrognes, des enfants. Et entre deux noms, dans le silence où il reprenait son souffle, j'ai entendu le mien. J'ai ri tout bas. Puis j'ai cessé de rire. Quel droit y aurais-je ? La question est ridicule. Je n'arrive plus à penser à autre chose.",
        "I was not asleep. Outside, someone was reciting the list of the caliphs, the way one counts sheep. Saints, soldiers, drunkards, children. And between two names, in the silence where the voice drew breath, I heard my own. I laughed under my breath. Then I stopped laughing. What right would I have? The question is ridiculous. I can no longer think of anything else."),
       [
           opt("Le sang. Ma famille descend du Prophète, dit-on.", "Blood. My family descends from the Prophet, they say.", SHAHADA + start("blood") + stress(arrogant="-minor"), 30, "modifier = { add = 100 has_trait = sayyid }"),
           opt("Le savoir. Que le meilleur juge gouverne.", "Learning. Let the best judge govern.", SHAHADA + start("learning"), 30, "modifier = { add = 40 learning >= 15 }"),
           opt("L'attente. Ils espèrent un guide ; je peux l'être.", "The waiting. They long for a guide; I can be one.", SHAHADA + start("awaited") + stress(honest="medium", zealous="-minor"), 20, "ai_value_modifier = { ai_zeal = 0.3 }"),
           opt("Le choix. N'importe quel croyant, fût-il un esclave, si les autres le veulent.", "The choice. Any believer, even a slave, if the others will it.", SHAHADA + start("chosen") + stress(humble="-medium", arrogant="medium"), 30),
           opt("Ce n'est pas mon nom que j'ai entendu. C'est celui d'un prince que l'on cache.", "It was not my name I heard. It was that of a prince in hiding.", SHAHADA + start("hidden"), 10),
           opt("Dormir.", "Go to sleep.", "add_stress = minor_stress_loss\n", 5),
       ], left=("root", "thinking"), theme="faith", bg="bedchamber")

    ev(10, ("Le premier", "The First One"),
       ("Je l'ai dit à voix haute, une fois, à une seule personne. [friend.GetFirstName|U] réparait une bride. Il a continué son point, l'a coupé avec les dents, puis il a posé la bride. « Je me demandais quand tu le dirais », a-t-il répondu. Et comme je ne trouvais rien à ajouter, il a demandé ce que l'on mangeait, chez les califes, et s'il faudrait qu'il porte des souliers.",
        "I said it aloud, once, to one person only. [friend.GetFirstName|U] was mending a bridle. He finished his stitch, bit off the thread, then set the bridle down. \"I was wondering when you would say it,\" he answered. And since I could find nothing to add, he asked what caliphs eat, and whether he would have to wear shoes."),
       [
           opt("Tu seras mon vizir. Avec des souliers.", "You will be my vizier. With shoes.", R(10) + like("friend", "pleased", 40) + stress(gregarious="-minor"), 50),
           opt("Dis-moi quand je me tromperai. Personne d'autre ne le fera.", "Tell me when I am wrong. Nobody else will.", Q(10) + like("friend", "respect", 40) + flag("honest_friend") + stress(arrogant="minor", humble="-minor"), 50),
           opt("Oublie ce que j'ai dit.", "Forget what I said.", Q(5) + "add_stress = minor_stress_gain\n", 15),
       ], left=("root", "worry"), right=("scope:friend", "personality_content"), theme="friendly", bg="sitting_room", trigger=GT,
       immediate="hidden_effect = { scope:story = { oumma_claim_companion_effect = { ROLE = friend AGE = 34 EDUCATION = education_diplomacy_2 } } }\n" + FRD)

    ev(11, ("La voix", "The Voice"),
       ("Je l'ai entendu avant de le voir. Il parlait au marché, monté sur une jarre retournée, et les vendeurs avaient cessé de crier. Il parlait de moi. Il disait des choses que je n'avais jamais faites, avec des détails magnifiques. Quand il est descendu, il m'a baisé la main et m'a dit s'appeler [preacher.GetFirstName]. « Tout cela est faux, lui ai-je dit. » « Pas encore vrai », a-t-il corrigé.",
        "I heard him before I saw him. He was speaking in the market, standing on an upturned jar, and the sellers had stopped shouting. He was speaking about me. He was telling of things I had never done, in magnificent detail. When he climbed down, he kissed my hand and said his name was [preacher.GetFirstName]. \"All of that is false,\" I told him. \"Not true yet,\" he corrected."),
       [
           opt("Parle. Mais laisse-moi relire.", "Speak. But let me read it first.", R(10) + Q(5), 50),
           opt("Parle comme tu veux.", "Speak as you please.", R(20) + Q(-10) + flag("wild_preacher") + stress(honest="medium", deceitful="-minor"), 35),
           opt("Descends de cette jarre et rentre chez toi.", "Get off that jar and go home.", Q(15) + "add_piety = minor_piety_gain\n" + "scope:preacher = { move_to_pool = yes }\n", 20, "ai_value_modifier = { ai_honor = 0.3 }"),
       ], left=("root", "disbelief"), right=("scope:preacher", "preaching"), theme="faith", bg="market", trigger=GT,
       immediate="hidden_effect = { scope:story = { oumma_claim_companion_effect = { ROLE = preacher AGE = 29 EDUCATION = education_diplomacy_4 } } }\n" + PR)

    ev(90, ("L'idée en héritage", "The Idea as Inheritance"),
       ("Dans les affaires du défunt, entre un chapelet et des dettes, il y avait une liste de noms. À côté de chacun, une ville, et parfois un nombre de lances. Je savais. Tout le monde savait, dans la maison ; on se taisait quand j'entrais. Aujourd'hui, un inconnu a frappé à la porte. Il a dit un nom de la liste, et il a attendu.",
        "Among the belongings of the departed, between a string of prayer beads and some debts, there was a list of names. Beside each, a town, and sometimes a number of spears. I knew. Everyone in the house knew; they fell silent when I came in. Today a stranger knocked at the door. He spoke a name from the list, and waited."),
       [
           opt("« Entrez. Je vous attendais. »", "\"Come in. I was expecting you.\"", R(10) + Q(5), 70),
           opt("Brûler la liste.", "Burn the list.", "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_loss\nhidden_effect = { scope:story = { end_story = yes } }\n", 15),
       ], left=("root", "grief"), theme="family", bg="study", trigger="any_owned_story = { story_type = oumma_story_claimant }",
       immediate="random_owned_story = {\n\tlimit = { story_type = oumma_story_claimant }\n\tsave_scope_as = story\n}\n")

    # La rumeur -----------------------------------------------------------------
    ev(100, ("Ce que coûte une rumeur", "What a Rumor Costs"),
       ("Deux hommes du gouverneur prennent leurs repas à l'auberge d'en face depuis une semaine. Ils mangent mal et payent bien. Ce matin, ils ont demandé au barbier si je me rasais moi-même. [friend.GetFirstName|U] trouve cela drôle. Le barbier, lui, a fermé sa boutique.",
        "Two of the governor's men have been taking their meals at the inn across the road for a week. They eat badly and pay well. This morning they asked the barber whether I shave myself. [friend.GetFirstName|U] finds this funny. The barber has closed his shop."),
       [
           opt("Les inviter à dîner, et leur parler de la pluie.", "Invite them to dinner, and talk about the rain.",
               S.duel(100, "a", "intrigue", "decent_skill_rating", ("Ils repartent déçus, et un peu ivres", "They leave disappointed, and a little drunk", R(5) + "add_prestige = minor_prestige_gain\n"),
                      ("Ils ont remarqué la seconde porte", "They noticed the second door", R(-5) + cmod("oumma_claim_hunted_modifier", 5))), 45),
           opt("Changer de ville avant la prière de l'aube.", "Change towns before the dawn prayer.", R(-5) + "add_stress = minor_stress_gain\n", 35),
           opt("Prêcher ce soir, devant eux.", "Preach tonight, in front of them.", R(15) + cmod("oumma_claim_hunted_modifier", 5) + stress(brave="-medium", craven="major"), 25, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "paranoia"), right=("scope:friend", "laugh"), theme="intrigue", bg="tavern", trigger=GT + alive("friend"), immediate=FRD, once=True)

    ev(101, ("Ils viennent à pied", "They Come on Foot"),
       ("Une veuve, un tanneur, trois frères qui se ressemblent, un ancien soldat à qui il manque une oreille. Ils sont soixante dans la cour. Ils n'ont pas de questions sur la loi ni sur la lignée. La veuve veut savoir si, quand je serai calife, on lui rendra son champ. J'ai dit oui avant de réfléchir. Maintenant ils sont tous debout, et ils ont tous un champ.",
        "A widow, a tanner, three brothers who look alike, an old soldier missing an ear. There are sixty of them in the courtyard. They have no questions about law or lineage. The widow wants to know whether, when I am caliph, she will get her field back. I said yes before thinking. Now they are all on their feet, and they all have a field."),
       [
           opt("Racheter le champ de la veuve. Aujourd'hui.", "Buy back the widow's field. Today.", pay("minor") + R(15) + Q(5) + stress(compassionate="-medium", greedy="minor"), 50, "", can_pay("minor")),
           opt("Leur dire que je ne peux pas tout promettre.", "Tell them I cannot promise everything.", R(-5) + Q(15) + stress(honest="-minor"), 40),
           opt("Tout promettre.", "Promise everything.", R(20) + Q(-10) + flag("promised_all") + stress(honest="medium"), 30),
       ], left=("root", "personality_compassionate"), theme="faith", bg="courtyard", trigger=GT, once=True)

    ev(102, ("La question de l'enfant", "The Child's Question"),
       ("« Et si le calife qu'on a déjà est gentil ? » a demandé la fille du boulanger, la bouche pleine. Les adultes ont ri. J'ai cherché une réponse pendant tout le reste de la journée. [friend.GetFirstName|U] l'a cherchée aussi, je l'ai vu à sa façon de ne rien dire.",
        "\"And what if the caliph we already have is nice?\" asked the baker's daughter, with her mouth full. The adults laughed. I looked for an answer for the rest of the day. [friend.GetFirstName|U] looked for one too; I could tell from the way he said nothing."),
       [
           opt("Aller le voir gouverner. Écrire ce que j'en pense.", "Go and see how he governs. Write down what I think.", Q(15) + "add_learning_lifestyle_xp = 500\n" + R(-5), 45),
           opt("La gentillesse n'est pas la justice.", "Kindness is not justice.", R(10) + Q(5), 45),
           opt("Peut-être ai-je seulement envie d'un trône.", "Perhaps I only want a throne.", "add_stress = medium_stress_gain\nadd_piety = medium_piety_gain\n" + Q(10) + stress(honest="-major", ambitious="minor"), 25),
       ], left=("root", "shame"), right=("scope:friend", "personality_rational"), theme="learning", bg="market", trigger=GT + alive("friend"), immediate=FRD, once=True)

    ev(103, ("Un autre prétendant", "Another Claimant"),
       ("Il tient ses réunions à deux rues des miennes. Il a la même barbe, les mêmes phrases, et un cheval blanc que je n'ai pas. Hier, un fidèle s'est trompé de porte et n'est revenu qu'à minuit, un peu gêné : « Lui aussi, il est très bien. » [preacher.GetFirstName|U] propose un débat public. L'ancien soldat à l'oreille coupée propose autre chose.",
        "He holds his meetings two streets from mine. He has the same beard, the same phrases, and a white horse that I do not have. Yesterday one of the faithful went to the wrong door and only came back at midnight, a little embarrassed: \"He is very good, too.\" [preacher.GetFirstName|U] suggests a public debate. The old soldier with the missing ear suggests something else."),
       [
           opt("Le débat. Sur la place, à midi.", "The debate. In the square, at noon.",
               S.duel(103, "a", "diplomacy", "decent_skill_rating", ("À une heure, il vous suit, avec le cheval", "By one o'clock he is following you, horse and all", R(25) + "add_prestige = medium_prestige_gain\n"),
                      ("Il a aussi une très belle voix", "He also has a very fine voice", R(-15) + "add_prestige = minor_prestige_loss\n")), 50),
           opt("Lui proposer de prêcher ensemble. Qu'il soit le second.", "Offer to preach together. Let him be second.", pay("minor") + R(10) + Q(5), 40, "", can_pay("minor")),
           opt("L'oreille coupée s'en occupera.", "The missing ear will see to it.", R(10) + Q(-20) + "add_dread = medium_dread_gain\n" + stress(compassionate="major", honest="medium", callous="-minor"), 15, "ai_value_modifier = { ai_honor = -0.5 }"),
       ], left=("root", "disapproval"), right=("scope:preacher", "scheme"), theme="debate", bg="market", trigger=GT + alive("preacher"), immediate=PR, once=True)

    ev(104, ("Le tronc de la mosquée", "The Alms Box"),
       ("[friend.GetFirstName|U] a compté deux fois. Il y a là des piécettes, une boucle d'oreille, un acte de vente pour la moitié d'une vache. Des gens qui n'ont rien ont donné la moitié de rien. Il pousse le tas vers moi, puis il retire sa main très vite, comme si l'argent était chaud.",
        "[friend.GetFirstName|U] has counted twice. There are small coins, one earring, a deed of sale for half a cow. People who have nothing have given half of nothing. He pushes the pile toward me, then draws his hand back very quickly, as if the money were hot."),
       [
           opt("Des chaussures et du grain pour ceux qui ont marché.", "Shoes and grain for those who walked here.", R(10) + "add_piety = medium_piety_gain\n", 45),
           opt("Des lances. On les enterrera.", "Spears. We will bury them.", R(5) + "add_martial_lifestyle_xp = 500\nadd_prestige = medium_prestige_gain\n", 40),
           opt("Un cheval blanc.", "A white horse.", "add_gold = minor_gold_value\n" + Q(-10) + stress(greedy="-minor", humble="medium"), 15),
       ], left=("root", "interested"), right=("scope:friend", "worry"), theme="stewardship", bg="temple", trigger=GT + alive("friend") + "NOT = { has_character_flag = oumma_claim_alms }",
       immediate=FRD + "add_character_flag = { flag = oumma_claim_alms years = 4 }\n")

    ev(110, ("Le vieux généalogiste", "The Old Genealogist"),
       ("Il vit au milieu de ses rouleaux comme une araignée. Il a suivi ma famille du doigt, de père en père, en marmonnant. À la neuvième génération, le doigt s'est arrêté. « Ici, il y a un homme qui est parti en voyage, dit-il. Il est peut-être revenu. Ou bien c'est un autre qui est revenu sous son nom. Cela se faisait beaucoup. » Il trempe sa plume, et me regarde.",
        "He lives among his scrolls like a spider. He traced my family with one finger, from father to father, muttering. At the ninth generation, the finger stopped. \"Here is a man who went on a journey,\" he says. \"Perhaps he came back. Or perhaps another came back under his name. It was done a great deal.\" He dips his pen, and looks at me."),
       [
           opt("Écrivez qu'il est revenu.", "Write that he came back.", pay("minor") + Q(30) + "if = {\n\tlimit = { NOT = { has_trait = sayyid } }\n\tadd_trait = sayyid\n}\n" + flag("forged") + stress(honest="major", deceitful="-medium"), 50, "", can_pay("minor") + "\nNOT = { has_trait = sayyid }"),
           opt("Je porte déjà ce sang. Copiez tout, avec les témoins.", "I already carry this blood. Copy it all, with witnesses.", Q(40) + "add_prestige = medium_prestige_gain\n", 100, "", "has_trait = sayyid"),
           opt("Écrivez la vérité : un homme est parti en voyage.", "Write the truth: a man went on a journey.", Q(10) + "add_piety = major_piety_gain\n" + stress(honest="-major"), 30),
       ], left=("root", "interested"), theme="learning", bg="study", trigger=GT + path("blood"), once=True)

    ev(111, ("Douze juges et un seul tapis", "Twelve Judges and a Single Rug"),
       ("Ils sont douze, assis en cercle, et je suis au milieu. L'examen a commencé hier. Héritage, eau, divorce, crue, guerre. À la question du navire qui coule, faut-il jeter l'esclave ou la cargaison, j'ai demandé qui avait posé la question le premier, et s'il savait nager. Le plus jeune a souri. Le plus vieux attend toujours ma réponse.",
        "There are twelve of them, seated in a circle, and I am in the middle. The examination began yesterday. Inheritance, water, divorce, floods, war. At the question of the sinking ship, whether to throw overboard the slave or the cargo, I asked who had first put the question, and whether he could swim. The youngest smiled. The oldest is still waiting for my answer."),
       [
           opt("La cargaison. Et le marchand, s'il proteste.", "The cargo. And the merchant, if he objects.",
               S.duel(111, "a", "learning", "high_skill_rating", ("Le plus vieux se lève, et vous cède sa place sur le tapis", "The oldest rises, and gives you his place on the rug", Q(45) + "add_piety = major_piety_gain\n"),
                      ("Trois juges sur douze. C'est trop peu, et c'est noté", "Three judges in twelve. It is too few, and it is written down", Q(5) + R(-5)), base=55), 60),
           opt("« Je ne sais pas. »", "\"I do not know.\"", Q(20) + stress(honest="-medium", arrogant="major", humble="-minor"), 35),
       ], left=("root", "debating"), theme="debate", bg="temple", trigger=GT + path("learning"), once=True)

    ev(112, ("Le puits sec", "The Dry Well"),
       ("Le village n'a plus d'eau depuis l'été. Ils m'ont conduit au puits, ils ont formé un cercle, et ils ne m'ont rien demandé. C'était pire. [preacher.GetFirstName] me souffle qu'il a parlé à un puisatier : la nappe est là, à deux coudées sous les pierres, il suffirait qu'on ait creusé cette nuit. « Dieu aussi se sert de pelles », ajoute-t-il.",
        "The village has had no water since summer. They led me to the well, formed a circle, and asked me for nothing. That was worse. [preacher.GetFirstName] whispers that he has spoken to a well digger: the water is there, two cubits below the stones; it would be enough for someone to have dug last night. \"God uses shovels too,\" he adds."),
       [
           opt("Revenir demain matin. L'eau y sera.", "Come back tomorrow morning. The water will be there.",
               S.duel(112, "a", "intrigue", "decent_skill_rating", ("On boit, on pleure, on baise vos sandales", "They drink, they weep, they kiss your sandals", R(30) + Q(15) + flag("false_miracle")),
                      ("Un enfant a trouvé la pelle", "A child found the shovel", R(-15) + Q(-15) + "add_prestige = medium_prestige_loss\n")) + stress(honest="major", deceitful="-minor", zealous="medium"), 40),
           opt("Prendre la pelle, devant tous, et creuser.", "Take the shovel, before them all, and dig.", R(20) + Q(20) + "add_stress = minor_stress_gain\n" + stress(diligent="-medium", lazy="major", humble="-minor"), 45),
           opt("Prier. Seulement prier.", "Pray. Only pray.", S.chances(112, "c", (25, "", "Il pleut", "It rains", R(50) + Q(40) + "add_piety = massive_piety_gain\n"), (75, "", "Il ne pleut pas", "It does not rain", R(-10) + Q(5))) + stress(zealous="-medium", cynical="medium"), 25, "ai_value_modifier = { ai_zeal = 0.5 }"),
       ], left=("root", "prayer"), right=("scope:preacher", "scheme"), theme="faith", bg="wilderness_desert", trigger=GT + path("awaited") + alive("preacher"), immediate=PR, once=True)

    ev(113, ("Le vote des lances", "The Vote of the Spears"),
       ("Ils ont planté leurs lances en deux rangées : pour, contre. Une femme a planté la sienne ; un vieux a grogné, elle l'a regardé, il s'est tu. Un esclave a planté un bâton, faute de lance. Nous étions tous égaux, disaient-ils, comme au premier jour. J'ai compté. Il en manque trois. Et au dernier rang, un jeune homme demande ce qui se passera si, un jour, ils veulent planter les lances dans l'autre sens.",
        "They planted their spears in two rows: for, and against. A woman planted hers; an old man grumbled, she looked at him, he fell silent. A slave planted a stick, for want of a spear. We were all equals, they said, as on the first day. I counted. I am three short. And from the back row, a young man asks what will happen if, one day, they want to plant the spears the other way."),
       [
           opt("« Alors je planterai la mienne avec les vôtres. »", "\"Then I will plant mine beside yours.\"", R(20) + Q(35) + flag("swore_recall") + stress(arrogant="medium", honest="-medium"), 50),
           opt("Affranchir l'esclave. Son bâton compte pour quatre.", "Free the slave. His stick counts for four.", pay("minor") + R(20) + Q(20) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium"), 40, "", can_pay("minor")),
           opt("Recompter plus vite.", "Count again, faster.", R(10) + Q(-5) + flag("forged") + stress(honest="major"), 15),
       ], left=("root", "personality_honorable"), theme="faith", bg="army_camp", trigger=GT + path("chosen"), once=True)

    ev(114, ("Le garçon du potier", "The Potter's Boy"),
       ("Il tourne des cruches dans une ruelle, et il les tourne mal. Quand je lui ai dit le nom de son grand-père, il a cassé celle qu'il tenait. [hidden_heir.GetFirstName] a vu tuer toute sa famille par une fente de porte, à six ans. Depuis, il est le fils du potier. « Je ne veux pas être calife, dit-il. Je veux bien l'avoir été. »",
        "He throws jugs in a back alley, and he throws them badly. When I spoke his grandfather's name, he broke the one he was holding. At the age of six, [hidden_heir.GetFirstName] watched through a crack in a door as his whole family was killed. Since then, he has been the potter's son. \"I do not want to be caliph,\" he says. \"I would not mind having been one.\""),
       [
           opt("Tu porteras le nom, et moi le poids. Signe ici.", "You will bear the name, and I the weight. Sign here.", Q(40) + R(10) + like("hidden_heir", "trust", 20) + flag("heir_signed") + stress(compassionate="minor"), 50),
           opt("Viens vivre chez moi. Nous reparlerons du reste.", "Come and live with me. We will talk about the rest later.", Q(25) + like("hidden_heir", "grateful", 60) + stress(compassionate="-major"), 45),
           opt("Lui acheter un meilleur tour, et garder le secret.", "Buy him a better wheel, and keep the secret.", pay("minor") + Q(10) + "add_piety = major_piety_gain\nscope:hidden_heir = { move_to_pool = yes }\n", 15, "", can_pay("minor")),
       ], left=("root", "personality_compassionate"), right=("scope:hidden_heir", "fear"), theme="secret", bg="alley_night", trigger=GT + path("hidden"),
       immediate="hidden_effect = { scope:story = { oumma_claim_companion_effect = { ROLE = hidden_heir AGE = 17 EDUCATION = education_diplomacy_1 } } }\n" + HID, once=True)

    # Décisions : prêcher, consulter ----------------------------------------------
    ev(120, ("Vingt paysans", "Twenty Peasants"),
       ("Ils ont fini leur journée et ils sentent la terre. Je leur parle de justice. L'un dort. Un autre lève la main : le percepteur passe jeudi, est-ce que la justice pourrait passer mercredi ?",
        "They have finished their day, and they smell of earth. I speak to them of justice. One is asleep. Another raises his hand: the tax collector comes on Thursday; could justice come on Wednesday?"),
       [
           opt("Rester jusqu'à jeudi, et recevoir le percepteur avec eux.", "Stay until Thursday, and meet the collector with them.",
               S.duel(120, "a", "diplomacy", "average_skill_rating", ("Il s'en va avec la moitié, et votre nom", "He leaves with half, and with your name", R(20) + Q(5)), ("Il revient vendredi, avec des soldats", "He comes back on Friday, with soldiers", R(5) + "add_stress = medium_stress_gain\n")), 55),
           opt("Parler plus fort, pour celui qui dort.", "Speak louder, for the one who sleeps.", R(10), 50),
       ], left=("root", "preaching_no_book"), theme="faith", bg="farmland", trigger=GT)
    ev(121, ("La caravane de nuit", "The Night Caravan"),
       ("On voyage quand il fait frais. Un chamelier chante, et je parle pour ceux qui marchent à côté. À l'aube, il y aura une fourche : les uns vont vers l'Égypte, les autres vers la Perse. Ce que je dis cette nuit sera répété à mille lieues d'ici, par des gens qui en auront oublié la moitié.",
        "We travel while it is cool. A camel driver sings, and I speak to those who walk alongside. At dawn there will be a fork: some are bound for Egypt, others for Persia. What I say tonight will be repeated a thousand leagues away, by people who will have forgotten half of it."),
       [
           opt("Dire une seule phrase, et la répéter toute la nuit.", "Say one sentence, and repeat it all night.", R(15) + "add_prestige = minor_prestige_gain\n", 50),
           opt("Écouter leurs villes, plutôt.", "Listen to their cities instead.", R(5) + Q(10) + "add_diplomacy_lifestyle_xp = 500\n", 40),
       ], left=("root", "storyteller"), theme="travel", bg="wilderness_desert", trigger=GT)
    ev(122, ("Une pierre", "A Stone"),
       ("Je n'avais pas dit trois mots. La première pierre m'a touché à l'épaule, la deuxième à la tempe. Celui qui l'a lancée doit avoir quinze ans. Il a l'air aussi surpris que moi. Toute la place attend de savoir quel genre d'homme saigne devant elle.",
        "I had not said three words. The first stone hit my shoulder, the second my temple. The one who threw it must be fifteen. He looks as surprised as I am. The whole square waits to learn what kind of person is bleeding in front of it."),
       [
           opt("Ramasser la pierre, et la lui rendre.", "Pick up the stone, and give it back to him.", R(20) + Q(10) + "increase_wounds_no_death_effect = { REASON = fight }\n" + stress(forgiving="-major", vengeful="major"), 50),
           opt("Finir mon discours.", "Finish my speech.", R(10) + stress(stubborn="-minor", craven="medium"), 40),
           opt("Quatre hommes l'attraperont avant le coin de la rue.", "Four men will catch him before the corner.", R(5) + Q(-10) + "add_dread = medium_dread_gain\n", 15),
       ], left=("root", "pain"), theme="faith", bg="market", trigger=GT)
    ev(130, ("Trois conditions", "Three Conditions"),
       ("Le juriste compte sur ses doigts. « Un calife doit être juste, savant et capable. » Il en replie un. « J'ai servi sous quatre califes. » Il en replie un autre. « Faites-en ce que vous voudrez. » Il lui reste un doigt levé, qu'il considère un instant avant de le tremper dans le miel.",
        "The jurist counts on his fingers. \"A caliph must be just, learned and able.\" He folds one down. \"I have served under four caliphs.\" He folds down another. \"Make of that what you will.\" One finger is left standing; he considers it for a moment, then dips it in the honey."),
       [
           opt("Lui demander de l'écrire.", "Ask him to put it in writing.",
               S.duel(130, "a", "learning", "average_skill_rating", ("Il l'écrit, et il signe", "He writes it, and he signs", Q(20)), ("Il l'écrit, sans nommer personne", "He writes it, naming nobody", Q(5))), 60),
           opt("Lui offrir une chaire dans ma future capitale.", "Offer him a chair in my future capital.", Q(15) + "add_piety = medium_piety_loss\n" + stress(honest="minor"), 35),
       ], left=("root", "interested"), theme="learning", bg="study", trigger=GT)
    ev(131, ("L'élève qui savait tout", "The Student Who Knew Everything"),
       ("Il a vingt ans, il a lu mes lettres, et il a trouvé onze erreurs. Il les énumère sans méchanceté. À la septième, son maître tente de le faire taire. À la onzième, je m'aperçois qu'il a raison sur presque tout, et que la salle le sait.",
        "He is twenty, he has read my letters, and he has found eleven mistakes. He lists them without malice. At the seventh, his master tries to silence him. By the eleventh, I realize that he is right about nearly all of them, and that the whole room knows it."),
       [
           opt("Le prendre pour secrétaire.", "Take him as my secretary.", Q(20) + R(-5) + stress(arrogant="major", humble="-medium"), 45),
           opt("Lui répondre, sur les onze.", "Answer him, on all eleven.",
               S.duel(131, "b", "learning", "decent_skill_rating", ("Il en retire neuf", "He withdraws nine", Q(25) + R(5)), ("Il en trouve une douzième", "He finds a twelfth", Q(-10))), 40),
       ], left=("root", "reading"), theme="debate", bg="study", trigger=GT)

    # L'étendard --------------------------------------------------------------------
    ev(200, ("Trop de monde pour un secret", "Too Many People for a Secret"),
       ("La cour ne suffit plus, ni la rue. Quand je sors, on s'écarte ; quand je m'arrête, on s'assoit. [friend.GetFirstName|U] a cessé de plaisanter. « Tu ne peux plus rentrer chez toi, dit-il. Il n'y a plus de chez toi. Il y a eux. » Il me faut une terre, une vraie, avec des murs et un puits, où ma parole ait force de loi. Jusque-là, je ne suis qu'un attroupement.",
        "The courtyard is no longer enough, nor is the street. When I go out, people step aside; when I stop, they sit down. [friend.GetFirstName|U] has stopped joking. \"You cannot go home anymore,\" he says. \"There is no home. There is them.\" I need a land, a real one, with walls and a well, where my word is law. Until then, I am only a crowd."),
       [
           opt("Compter les lances.", "Count the spears.", BANNER + "add_martial_lifestyle_xp = 750\n", 60),
           opt("Compter les greniers. On ne nourrit pas une foule avec des psaumes.", "Count the granaries. Crowds are not fed on psalms.", BANNER + "add_gold = medium_gold_value\n" + R(-5), 40),
       ], left=("root", "personality_bold"), right=("scope:friend", "worry"), theme="realm", bg="courtyard", trigger=GT, immediate=FRD)

    ev(201, ("Une robe d'honneur", "A Robe of Honor"),
       ("L'envoyé a tout prévu : la robe, l'or, la charge de juge dans une province agréable. Le calife régnant n'est pas fâché, dit-il. Il est même curieux. « Il a eu trois prétendants avant vous. L'un d'eux élève des pigeons, à présent. Il est très heureux. » La robe est à ma taille. Je me demande qui m'a mesuré.",
        "The envoy has thought of everything: the robe, the gold, a judgeship in a pleasant province. The reigning caliph is not angry, he says. He is even curious. \"There have been three claimants before you. One of them raises pigeons now. He is very happy.\" The robe is exactly my size. I wonder who measured me."),
       [
           opt("Donner la robe au mendiant de la porte.", "Give the robe to the beggar at the gate.", R(20) + Q(5) + cmod("oumma_claim_hunted_modifier", 5) + stress(greedy="medium", brave="-minor"), 45),
           opt("Prendre l'or, et acheter des lances avec.", "Take the gold, and buy spears with it.", "add_gold = major_gold_value\n" + R(-5) + Q(-10) + stress(honest="medium", deceitful="-medium"), 40),
           opt("J'aime bien les pigeons.", "I am fond of pigeons.", "add_gold = major_gold_value\n" + cmod("oumma_claim_pension_modifier", 20) + "add_stress = massive_stress_loss\nhidden_effect = { scope:story = { end_story = yes } }\n", 8, "modifier = { add = 30 has_trait = content }"),
       ], left=("root", "interested"), theme="diplomacy", bg="council_chamber", trigger=GT + "exists = faith.religious_head", once=True)

    ev(202, ("La nuit du couteau", "The Night of the Knife"),
       ("C'est [friend.GetFirstName] qui dormait à ma place. Il avait froid, il avait pris mon manteau. L'homme est entré par le toit, il a frappé dans le noir, une fois, et il est reparti sans vérifier. Quand on a apporté la lampe, [friend.GetFirstName] tenait le manteau serré contre lui et il souriait d'un air bête. « Il est fichu, a-t-il dit. Ton manteau. »",
        "It was [friend.GetFirstName] who was sleeping in my place. He was cold; he had taken my cloak. The man came in through the roof, struck once in the dark, and left without checking. When they brought the lamp, [friend.GetFirstName] was clutching the cloak to his chest with a foolish smile. \"It is ruined,\" he said. \"Your cloak.\""),
       [
           opt("Un médecin ! Le meilleur, à n'importe quel prix !", "A physician! The best, at any price!", pay("medium") +
               S.chances(202, "a", (60, "", "Il vivra. Il réclame des souliers", "He will live. He is asking for shoes", like("friend", "grateful", 60) + "scope:friend = { increase_wounds_no_death_effect = { REASON = fight } }\n" + "add_stress = medium_stress_loss\n"),
                         (40, "", "Il meurt avant l'aube", "He dies before dawn", "scope:friend = { death = { death_reason = death_murder } }\nadd_stress = major_stress_gain\n" + flag("friend_dead"))), 60, "", can_pay("medium")),
           opt("Rester près de lui, et tenir sa main.", "Stay beside him, and hold his hand.",
               S.chances(202, "b", (30, "", "Au matin, la main serre encore", "By morning, the hand still grips", "scope:friend = { increase_wounds_no_death_effect = { REASON = fight } }\n" + "add_stress = medium_stress_loss\n"),
                         (70, "", "Au matin, la main est froide", "By morning, the hand is cold", "scope:friend = { death = { death_reason = death_murder } }\nadd_stress = major_stress_gain\n" + flag("friend_dead"))) + Q(5), 30),
           opt("Montrer le manteau à la foule.", "Show the cloak to the crowd.", R(30) + "scope:friend = { death = { death_reason = death_murder } }\n" + flag("friend_dead") + S.tip("cloak", "Vous gardez le manteau.", "You keep the cloak.",
               artifact(S, "oumma_claim_cloak", "miscellaneous", "fabric_roll", 40, ("Le manteau rapiécé", "The Patched Cloak"),
                        ("Une déchirure au côté gauche, recousue avec du fil à bride. Son premier propriétaire est devenu quelqu'un. Le second lui avait sauvé la vie.", "A tear on the left side, mended with bridle thread. Its first owner became someone. The second had saved that someone's life."))) + stress(compassionate="major", callous="-medium"), 25, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "shock"), right=("scope:friend", "pain"), theme="murder_scheme", bg="bedchamber", trigger=GT + alive("friend"), immediate=FRD, once=True)

    ev(203, ("Il en dit trop", "He Says Too Much"),
       ("[preacher.GetFirstName|U] annonce maintenant des dates. Il a promis une armée d'anges pour la fin du mois, à cheval. J'ai reçu une délégation qui demande où les loger. Quand je l'ai pris à part, il avait les yeux trop brillants. « Vous n'y croyez pas ? » m'a-t-il demandé, et il avait l'air sincèrement triste pour moi.",
        "[preacher.GetFirstName|U] has begun announcing dates. He has promised an army of angels for the end of the month, on horseback. I received a delegation asking where to lodge them. When I took him aside, his eyes were too bright. \"You do not believe it?\" he asked me, and he looked sincerely sad for me."),
       [
           opt("Le démentir, en public.", "Deny it, in public.", R(-15) + Q(20) + like("preacher", "betrayed_me", -40) + stress(honest="-medium"), 45, "ai_value_modifier = { ai_honor = 0.4 }"),
           opt("À la fin du mois, faire venir deux cents cavaliers vêtus de blanc.", "At the end of the month, bring in two hundred riders dressed in white.", pay("medium") + R(30) + Q(-15) + stress(honest="major", deceitful="-medium"), 30, poor("medium"), can_pay("medium")),
           opt("L'envoyer prêcher très loin.", "Send him to preach very far away.", R(-5) + Q(5) + "scope:preacher = { move_to_pool = yes }\n", 40),
       ], left=("root", "worry"), right=("scope:preacher", "personality_irrational"), theme="faith", bg="temple", trigger=GT + alive("preacher"), immediate=PR, once=True)

    ev(204, ("Ce que dit le miroir", "What the Mirror Says"),
       ("On m'appelle déjà « Commandeur des croyants », en privé, pour s'exercer. Au début, je corrigeais. Ce matin, un serviteur m'a appelé par mon nom, et j'ai mis un instant à répondre. J'ai regardé mon visage dans l'eau du bassin. Il a l'air de savoir quelque chose que je ne sais pas.",
        "They already call me \"Commander of the Faithful\", in private, for practice. At first I corrected them. This morning a servant called me by my name, and it took me a moment to answer. I looked at my face in the water of the basin. It seems to know something that I do not."),
       [
           opt("Exiger qu'on m'appelle par mon nom.", "Insist on being called by my name.", Q(15) + "add_stress = medium_stress_loss\n" + stress(arrogant="medium", humble="-medium"), 40),
           opt("Commandeur des croyants. Cela sonne bien.", "Commander of the Faithful. It has a ring to it.", R(10) + "add_prestige = major_prestige_gain\n" + stress(arrogant="-medium", humble="medium"), 45),
       ], left=("root", "disbelief"), theme="crown", bg="garden", trigger=GT, once=True)

    ev(205, ("Le fils du calife", "The Caliph's Son"),
       ("Il a passé trois nuits dans une grange pour venir jusqu'ici, et il le raconte comme un exploit. C'est un cadet, il a vingt ans, des dettes et une bague au sceau de son père. « Là-bas, je serai toujours le sixième, dit-il. Ici, je pourrais être le deuxième. » Dans sa bouche, tout cela a l'air très raisonnable.",
        "He spent three nights in a barn to get here, and tells it as a great feat. He is a younger son, twenty years old, with debts and a ring bearing his father's seal. \"Over there, I will always be the sixth,\" he says. \"Here, I could be the second.\" In his mouth, it all sounds very reasonable."),
       [
           opt("Bienvenue. Montrez la bague à tout le monde.", "Welcome. Show everyone the ring.", R(20) + Q(10) + cmod("oumma_claim_hunted_modifier", 8), 45),
           opt("Le renvoyer à son père, avec une lettre polie.", "Send him back to his father, with a polite letter.", Q(10) + "add_prestige = medium_prestige_gain\nfaith.religious_head ?= {\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n}\n", 40),
           opt("La bague, oui. Lui, non.", "The ring, yes. Him, no.", "add_gold = medium_gold_value\n" + Q(-5) + R(5) + stress(honest="medium", greedy="-minor"), 20),
       ], left=("root", "thinking"), theme="intrigue", bg="sitting_room", trigger=GT + "exists = faith.religious_head", once=True)

    ev(206, ("Ce qui a été promis", "What Was Promised"),
       ("La veuve est revenue. Elle a marché quatre jours. Elle ne crie pas, elle pose seulement sur la table un petit sac de terre : c'est tout ce qu'il lui reste du champ. « Je comprends que cela prenne du temps, dit-elle. Je voulais savoir si vous vous en souveniez. »",
        "The widow has come back. She walked for four days. She does not shout; she only sets a small bag of earth on the table: it is all she has left of the field. \"I understand that it takes time,\" she says. \"I wanted to know whether you remembered.\""),
       [
           opt("La loger, la nourrir, et garder le sac sur ma table.", "Lodge her, feed her, and keep the bag on my table.", pay("minor") + Q(25) + R(5) + stress(compassionate="-medium"), 60, "", can_pay("minor")),
           opt("Je m'en souviens.", "I remember.", Q(5) + "add_stress = medium_stress_gain\n", 30),
           opt("Qui l'a laissée entrer ?", "Who let her in?", Q(-20) + R(-5) + stress(compassionate="major", callous="-minor"), 10),
       ], left=("root", "shame"), theme="faith", bg="study", trigger=GT + "scope:story = { has_variable = promised_all }", once=True)

    ev(207, ("Ceux qui reviennent", "Those Who Come Back"),
       ("Ils reviennent par deux ou trois, la nuit, sans leurs lances. On les compte à la porte, et on s'arrête de compter quand le nombre devient trop petit. L'étendard est arrivé enroulé autour d'un blessé, faute de bandages. Une femme cherche son frère dans la cour. Elle demande aux gens, un par un, très poliment.",
        "They come back in twos and threes, at night, without their spears. We count them at the gate, and stop counting when the number grows too small. The banner arrived wrapped around a wounded man, for want of bandages. A woman is looking for her brother in the courtyard. She asks people, one by one, very politely."),
       [
           opt("L'aider à chercher.", "Help her look.", R(-15) + Q(10) + stress(compassionate="-medium", callous="medium"), 45),
           opt("Laver l'étendard. Il resservira.", "Wash the banner. It will be used again.", R(-20) + "add_prestige = minor_prestige_gain\n" + stress(stubborn="-medium", brave="-minor", craven="medium"), 40),
           opt("C'est assez. Que chacun rentre chez soi.", "Enough. Let everyone go home.", "add_stress = medium_stress_loss\nadd_piety = medium_piety_gain\nhidden_effect = { scope:story = { end_story = yes } }\n", 15, "ai_value_modifier = { ai_boldness = -0.3 }"),
       ], left=("root", "grief"), theme="war", bg="courtyard", trigger=GT)

    ev(208, ("Une terre où poser le livre", "A Land to Lay the Book On"),
       ("On m'a remis des clés. Il y en a trente et une, et personne ne sait ce qu'ouvre la plus grande. Les fidèles ont dormi dans de vrais lits, puis sont redescendus dormir dans la cour, par habitude. Ce matin, un paysan est venu se plaindre d'un impôt. J'ai mis un moment à comprendre que cet impôt, c'était moi.",
        "They handed me the keys. There are thirty-one of them, and nobody knows what the largest one opens. My followers slept in real beds, then went back down to sleep in the courtyard, out of habit. This morning a peasant came to complain about a tax. It took me a moment to understand that the tax was me."),
       [
           opt("Le remettre. Il racontera cela plus loin.", "Waive it. He will tell the story elsewhere.", R(20) + Q(10) + stress(generous="-medium", greedy="medium"), 50),
           opt("Lui expliquer à quoi il servira.", "Explain what it will be used for.", R(10) + Q(15) + legit("minor_legitimacy_gain") + stress(diligent="-minor", just="-minor"), 50),
       ], left=("root", "personality_content"), theme="crown", bg="throne_room", trigger=GT)

    ev(209, ("Le troisième étendard", "The Third Banner"),
       ("Le premier est resté dans un fleuve. Le deuxième a servi de linceul. Du troisième, on m'a rapporté la hampe, et l'homme qui la tenait m'a demandé, sans méchanceté, s'il fallait en couper une autre. J'ai regardé autour de moi. Ils étaient onze. Tous attendaient que je dise non.",
        "The first one stayed in a river. The second served as a shroud. Of the third they brought me the pole, and the man who held it asked me, without malice, whether another should be cut. I looked around. There were eleven of them. All of them were waiting for me to say no."),
       [
           opt("Non.", "No.", "add_stress = major_stress_loss\nadd_piety = major_piety_gain\nhidden_effect = { scope:story = { end_story = yes } }\n", 60),
           opt("Garder la hampe. Pour un fils, peut-être.", "Keep the pole. For a child, perhaps.", "add_prestige = major_prestige_gain\nhidden_effect = { scope:story = { end_story = yes } }\n" + stress(ambitious="medium"), 40),
       ], left=("root", "sadness"), theme="war", bg="army_camp", trigger=GT)

    ev(290, ("La main tendue", "The Outstretched Hand"),
       ("La mosquée est pleine et personne ne parle. Il faut que quelqu'un commence. C'est toujours comme cela, m'a dit un vieux : un long silence, et puis un homme se lève, et tout le reste du monde devient ce qu'il est devenu parce que cet homme s'est levé. J'ai tendu la main. Elle tremble un peu. J'espère que cela ne se voit pas du dernier rang.",
        "The mosque is full, and nobody speaks. Someone has to begin. It is always like this, an old man told me: a long silence, and then one person stands up, and all the rest of the world becomes what it has become because that person stood up. I have held out my hand. It trembles a little. I hope it cannot be seen from the back row."),
       [
           opt("« Je ne suis pas le meilleur d'entre vous. Si je me trompe, redressez-moi. »", "\"I am not the best among you. If I do wrong, set me right.\"",
               S.tip("proclaimed_1", "Vous devenez calife. Si votre foi a déjà un calife, vous devenez son rival.", "You become caliph. If your faith already has a caliph, you become a rival.", "oumma_rival_proclaim_effect = yes\n") + cmod("oumma_claim_oath_modifier", 20) + "add_piety = major_piety_gain\n" + stress(arrogant="medium", humble="-major"), 50, "", "exists = faith.religious_head_title"),
           opt("« Je suis l'ombre de Dieu sur la terre. »", "\"I am the shadow of God upon the earth.\"",
               S.tip("proclaimed_1", "", "", "oumma_rival_proclaim_effect = yes\n") + "add_prestige = massive_prestige_gain\nadd_dread = major_dread_gain\n" + stress(arrogant="-major", humble="major"), 50, "", "exists = faith.religious_head_title"),
           opt("« Tout ceci est pour lui. » Pousser [hidden_heir.GetFirstName] devant moi, et gouverner derrière.", "\"All this is for him.\" Push [hidden_heir.GetFirstName] forward, and govern from behind.",
               S.tip("proclaimed_1", "", "", "oumma_rival_proclaim_effect = yes\n") + legit("major_legitimacy_gain") + like("hidden_heir", "grateful", 40) + cmod("oumma_claim_oath_modifier", 30), 70, "", "exists = faith.religious_head_title\nscope:story = { has_variable = path_hidden }\nexists = scope:hidden_heir"),
           opt("« Vous m'avez choisi. Choisissez-moi encore chaque vendredi. »", "\"You have chosen me. Choose me again every Friday.\"",
               "custom_tooltip = oumma_claim_imam_tt\n" + cmod("oumma_claim_imam_modifier", 40) + "add_piety = massive_piety_gain\nadd_prestige = major_prestige_gain\nhouse ?= { add_house_modifier = { modifier = oumma_claim_house_modifier years = 100 } }\nhidden_effect = { scope:story = { end_story = yes } }\n", 50, "", "NOT = { exists = faith.religious_head_title }"),
           opt("Retirer ma main.", "Withdraw my hand.", R(-40) + "add_stress = major_stress_loss\n", 1),
       ], left=("root", "personality_honorable"), right=("scope:hidden_heir", "fear"), theme="crown", bg="temple", trigger=GT, immediate=HID)

    # Le jeune califat ----------------------------------------------------------------
    ev(300, ("Le lendemain", "The Day After"),
       ("Je me suis réveillé calife. Le plafond est le même. On a frappé à la porte pour me demander quelle prière dire, quelle monnaie frapper, quel jour commencer l'année, et si l'on pouvait enfin réparer la gouttière. [friend.GetFirstName|U] est assis au bout du lit, avec des souliers neufs qui lui font mal. « Alors ? » dit-il.",
        "I woke up caliph. The ceiling is the same. They knocked at the door to ask which prayer to say, which coin to strike, on which day to begin the year, and whether the gutter could at last be repaired. [friend.GetFirstName|U] is sitting at the end of the bed, in new shoes that hurt him. \"Well?\" he says."),
       [
           opt("La gouttière d'abord.", "The gutter first.", Q(10) + legit("medium_legitimacy_gain") + stress(diligent="-minor"), 45),
           opt("La monnaie. Que mon nom aille où je n'irai pas.", "The coins. Let my name travel where I never will.", pay("medium") + R(20) + "add_prestige = major_prestige_gain\n", 45, poor("medium"), can_pay("medium")),
           opt("Qu'on me laisse dormir encore une heure.", "Let me sleep one more hour.", "add_stress = major_stress_loss\n", 20),
       ], left=("root", "disbelief"), right=("scope:friend", "personality_content"), theme="crown", bg="bedchamber", trigger=GT, immediate=FRD,
       variants=(("NOT = { scope:story.var:friend ?= { is_alive = yes } }",
                  "Je me suis réveillé calife. Le plafond est le même. On a frappé à la porte pour me demander quelle prière dire, quelle monnaie frapper, quel jour commencer l'année, et si l'on pouvait enfin réparer la gouttière. J'ai regardé le bout du lit, par habitude. Il y a quelqu'un qui aurait dû y être assis, à se plaindre de ses souliers.",
                  "I woke up caliph. The ceiling is the same. They knocked at the door to ask which prayer to say, which coin to strike, on which day to begin the year, and whether the gutter could at last be repaired. I looked at the end of the bed, out of habit. Someone should have been sitting there, complaining about his shoes."),))

    ev(301, ("Deux noms au prêche", "Two Names in the Sermon"),
       ("Au marché, on sait quel prêcheur dit quel nom, et l'on choisit sa mosquée selon son commerce. Vendredi, les deux foules sont sorties en même temps dans la même rue. Il y a eu des insultes, un turban arraché, une épaule démise. Un marchand d'huile m'écrit pour me demander, avec respect, si les deux califes ne pourraient pas prendre un vendredi sur deux.",
        "In the market, everyone knows which preacher speaks which name, and picks a mosque to suit the business. On Friday both crowds came out at the same time, into the same street. There were insults, a turban torn off, a shoulder put out. An oil merchant writes to ask me, with respect, whether the two caliphs might not each take every other Friday."),
       [
           opt("Un seul nom. Le mien.", "One name only. Mine.", R(15) + "add_dread = medium_dread_gain\ncapital_county = { change_county_control = 15 change_prosperity_level = -1 }\n", 45),
           opt("Que chacun prie où il veut. On me jugera sur le reste.", "Let each pray where he will. I will be judged on the rest.", Q(20) + R(-5) + "capital_county = { change_prosperity_level = 1 }\n", 40),
           opt("Répondre au marchand d'huile, de ma main.", "Answer the oil merchant, in my own hand.", R(10) + Q(5) + stress(humble="-minor", compassionate="-minor"), 35),
       ], left=("root", "disapproval"), theme="faith", bg="market", trigger=GT, once=True)

    ev(302, ("Mon nom à La Mecque", "My Name in Mecca"),
       ("Les pèlerins rentrent, et je les fais tous interroger : quel nom a-t-on dit, sur la montagne ? Pas le mien. Un émir du Hedjaz, homme pratique, fait savoir que la chaire est ouverte à toute proposition. Il y a les réparations du toit, dit-il. Il y a toujours les réparations du toit.",
        "The pilgrims are coming home, and I have every one of them questioned: which name was spoken, on the mountain? Not mine. An emir of the Hejaz, a practical man, lets it be known that the pulpit is open to offers. There are repairs to the roof, he says. There are always repairs to the roof."),
       [
           opt("Payer le toit.", "Pay for the roof.", pay("major") + R(25) + Q(15) + "add_piety = major_piety_gain\n", 50, poor("major"), can_pay("major")),
           opt("Envoyer du blé aux pauvres de la ville. Sans rien demander.", "Send grain to the poor of the city. And ask for nothing.", pay("medium") + Q(20) + R(5) + stress(generous="-medium"), 45, poor("medium"), can_pay("medium")),
           opt("Mon nom n'est pas à vendre. Le sien non plus, un jour.", "My name is not for sale. Nor will his be, one day.", Q(10) + R(-5), 30),
       ], left=("root", "thinking"), theme="faith", bg="council_chamber", trigger=GT, once=True)

    ev(303, ("La prochaine idée", "The Next Idea"),
       ("On m'a amené un homme qui se dit calife. Il tient ses réunions dans une cour, il a soixante fidèles, une voix agréable. Il a promis un champ à une veuve. Mes juges me rappellent la loi, qui est claire. Il me regarde comme on regarde quelqu'un qui devrait comprendre.",
        "They have brought me a man who calls himself caliph. He holds his meetings in a courtyard; he has sixty followers and a pleasant voice. He has promised a widow a field. My judges remind me of the law, which is clear. He looks at me the way one looks at someone who ought to understand."),
       [
           opt("La loi est claire.", "The law is clear.", "add_dread = major_dread_gain\n" + Q(-15) + R(5) + "add_stress = medium_stress_gain\n" + stress(compassionate="major", callous="-minor"), 40),
           opt("Une robe, de l'or, une charge de juge. Et des pigeons.", "A robe, some gold, a judgeship. And pigeons.", pay("medium") + Q(10) + "add_prestige = medium_prestige_gain\n", 45, poor("medium"), can_pay("medium")),
           opt("Lui demander ce qu'il reproche à mon règne. Prendre des notes.", "Ask what he has against my reign. Take notes.", Q(25) + R(-10) + stress(arrogant="major", humble="-major"), 25),
       ], left=("root", "disbelief"), theme="crown", bg="throne_room", trigger=GT, once=True)

    ev(304, ("Le chat du palais", "The Palace Cat"),
       ("Le vieux calife m'a écrit. Pas une bulle, pas une malédiction : une lettre. Il a lu mes sermons, il trouve que je force un peu sur les adjectifs. Il me demande si l'on dort mieux dans ma ville. Il me parle de son chat. À la fin, d'une écriture plus petite : « Nous ne pouvons pas avoir raison tous les deux. Mais nous pouvons avoir tort ensemble. »",
        "The other caliph has written to me. Not a decree, not a curse: a letter. My sermons have been read, and found a little heavy on adjectives. Do people sleep better in my city? There is something about a cat. And at the end, in a smaller hand: \"We cannot both be right. But we can be wrong together.\""),
       [
           opt("Répondre. Parler de la gouttière.", "Write back. Tell the story of the gutter.", Q(10) + "add_stress = major_stress_loss\n" + "faith.religious_head ?= {\n\tadd_opinion = { target = root modifier = respect_opinion opinion = 40 }\n}\n" + stress(gregarious="-minor"), 45),
           opt("Lire la lettre en public, et rire.", "Read the letter in public, and laugh.", R(20) + "add_prestige = medium_prestige_gain\nfaith.religious_head ?= {\n\tadd_opinion = { target = root modifier = insult_opinion opinion = -40 }\n}\n" + stress(compassionate="minor"), 35),
           opt("Demander, en échange du silence, qu'on me reconnaisse.", "Ask for recognition, in exchange for silence.",
               S.duel(304, "c", "diplomacy", "high_skill_rating", ("La réponse tient en un mot, et c'est oui", "The answer is a single word, and it is yes", Q(30) + legit("major_legitimacy_gain")), ("La réponse est une patte de chat, trempée dans l'encre", "The answer is a cat's paw print, in ink", Q(-5))), 30),
       ], left=("root", "reading"), theme="diplomacy", bg="study", trigger=GT + "faith.religious_head ?= { NOT = { this = root } }", once=True)

    ev(305, ("La main reprise", "The Hand Taken Back"),
       ("Ils sont venus un vendredi, comme ils l'avaient dit. Le jeune homme du dernier rang a de la barbe maintenant. Ils ont planté leurs lances en deux rangées devant ma porte. « Vous avez juré », dit-il. Mes gardes sont trois fois plus nombreux qu'eux, et ils me regardent pour savoir.",
        "They came on a Friday, as they said they would. The young man from the back row has a beard now. They have planted their spears in two rows before my door. \"You swore,\" he says. My guards outnumber them three to one, and look to me for a sign."),
       [
           opt("Descendre, et planter ma lance avec les leurs.", "Go down, and plant my spear beside theirs.",
               S.duel(305, "a", "diplomacy", "average_skill_rating", ("On recompte. Il y en a deux de plus", "They count again. There are two more than before", Q(40) + R(20) + legit("major_legitimacy_gain")),
                      ("On recompte. Il en manque, et ils attendent que vous fassiez mieux", "They count again. You are short, and they are waiting for you to do better", Q(10) + R(-20) + legit("medium_legitimacy_loss"))) + stress(arrogant="major", honest="-major"), 50),
           opt("Dégager la rue.", "Clear the street.", Q(-40) + "add_dread = massive_dread_gain\nadd_stress = major_stress_gain\n", 25),
       ], left=("root", "worry"), theme="faith", bg="courtyard", trigger=GT + "scope:story = { has_variable = swore_recall }", once=True)

    ev(306, ("L'homme parti en voyage", "The Man Who Went on a Journey"),
       ("Quelqu'un a retrouvé l'encre, la pelle ou le témoin, peu importe. Un pamphlet circule. Il explique comment j'ai prouvé ce que j'ai prouvé, avec des noms et des sommes. Il est exact à une virgule près. À la cour, chacun me regarde en se demandant si je l'ai lu.",
        "Someone has found the ink, the shovel or the witness; it hardly matters which. A pamphlet is going around. It explains how I proved what I proved, with names and sums. It is accurate to the last comma. At court, everyone watches me and wonders whether I have read it."),
       [
           opt("Oui, c'est vrai. Et maintenant, regardez ce que j'ai bâti.", "Yes, it is true. Now look at what I have built.",
               S.duel(306, "a", "diplomacy", "high_skill_rating", ("Un silence. Puis quelqu'un parle d'autre chose, et c'est fini", "A silence. Then someone changes the subject, and it is over", Q(20) + legit("medium_legitimacy_gain") + "add_stress = major_stress_loss\n"), ("Un silence. Puis des chaises", "A silence. Then chairs", Q(-25) + legit("major_legitimacy_loss"))) + stress(honest="-major", deceitful="medium"), 35),
           opt("Acheter tous les exemplaires.", "Buy every copy.", pay("medium") + Q(-5), 45, poor("medium"), can_pay("medium")),
           opt("L'auteur était payé par mes ennemis. Trouvez-le.", "The author was paid by my enemies. Find him.", Q(-10) + "add_dread = medium_dread_gain\n" + stress(honest="medium"), 35),
       ], left=("root", "shame"), theme="secret", bg="study", trigger=GT + "scope:story = {\n\tOR = {\n\t\thas_variable = forged\n\t\thas_variable = false_miracle\n\t}\n}", once=True)

    ev(390, ("La liste des califes", "The List of the Caliphs"),
       ("Dehors, un enfant récite. Des saints, des soldats, des ivrognes. Il hésite, reprend son souffle, et dit mon nom, à sa place, entre deux autres, sans rien de particulier dans la voix. Il a déjà continué. Je suis resté à la fenêtre longtemps après qu'il a eu fini.",
        "Outside, a child is reciting. Saints, soldiers, drunkards. The child hesitates, draws breath, and says my name, in its place, between two others, with nothing special in the voice. The recitation has already moved on. I stayed at the window long after it was over."),
       [
           opt("Lui demander s'il a retenu quelque chose sur moi.", "Ask what the child has learned about me.", "add_piety = massive_piety_gain\nadd_stress = major_stress_loss\n" + legit("major_legitimacy_gain") + "house ?= { add_house_modifier = { modifier = oumma_claim_house_modifier years = 150 } }\nhidden_effect = { scope:story = { end_story = yes } }\n", 50),
           opt("Il manque encore les suivants. Que ce soient les miens.", "The next names are still missing. Let them be mine.", "add_prestige = massive_prestige_gain\n" + legit("medium_legitimacy_gain") + "house ?= { add_house_modifier = { modifier = oumma_claim_house_modifier years = 150 } }\nhidden_effect = { scope:story = { end_story = yes } }\n", 50),
       ], left=("root", "personality_content"), theme="crown", bg="throne_room", trigger=GT)

    ev(391, ("Un nom que l'on raye", "A Name Struck Out"),
       ("Le prêcheur a sauté mon nom. Ce n'est pas un oubli : il a rougi. La titulature change vite, les monnaies plus lentement ; j'en aurai encore quelques-unes dans la poche, l'an prochain, quand on ne saura plus très bien à qui elles étaient.",
        "The preacher skipped my name. It was no oversight: he blushed. Titles change quickly, coins more slowly; I will still have a few in my pocket next year, when nobody quite remembers whose they were."),
       [
           opt("J'aurai été calife.", "I will have been caliph.", "add_prestige = major_prestige_gain\nadd_stress = medium_stress_gain\n", 50),
           opt("On a déjà recommencé avec moins que cela.", "Others have begun again with less.", "add_piety = medium_piety_gain\n" + stress(ambitious="-medium"), 50),
       ], left=("root", "sadness"), theme="crown", bg="temple", trigger="is_alive = yes")

    ev(392, ("La cour vide", "The Empty Courtyard"),
       ("Ils ne sont pas partis fâchés. La veuve avait sa récolte, les trois frères un mariage. Le dernier a balayé avant de fermer la porte. Dans la cour, il reste une jarre retournée.",
        "They did not leave in anger. The widow had her harvest, the three brothers a wedding. The last one swept up before closing the gate. In the courtyard there remains an upturned jar."),
       [
           opt("M'asseoir dessus un moment.", "Sit on it for a while.", "add_stress = medium_stress_loss\nadd_piety = minor_piety_gain\n", 50),
           opt("Un calife, moi. Quelle idée.", "Me, a caliph. What an idea.", "add_prestige = minor_prestige_loss\n" + stress(humble="-medium", ambitious="medium"), 50),
       ], left=("root", "sadness"), theme="faith", bg="courtyard", trigger="is_alive = yes")


def main():
    scripts()
    events()
    S.write_events("events/oumma_claim_events.txt")
    write_loc(S.L, NS)
    print("prétendant écrit :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
