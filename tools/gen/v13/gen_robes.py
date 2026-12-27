"""Robes d'honneur et postes de cour (0.16.0) : la khila, ses suites, le gardien du tiraz, le bibliothécaire et le nadim.

Une interaction calquée sur le cadeau du jeu, avec trois robes au choix. Les suites n'arrivent qu'au joueur : pour l'IA, tout se
règle à l'envoi. Les récompenses se comptent sur cinq ans par personne, pour ne pas en faire une fontaine d'opinion.

    python3 tools/gen/v13/gen_robes.py
"""
from tale import STRESS, XP, Tale, block, can_pay, cmod, legit, opt, pay, poor, stress, ulema, write_loc

NS = "oumma_robe"
S = Tale(NS, "gen_robes.py", {})
G, R = "giver", "wearer"

GRADES = (  # (clé, coût, opinion, prestige de celui qui donne, prestige de celui qui reçoit)
    ("plain", "minor_gold_value", 15, "minor_prestige_gain", "minor_prestige_gain"),
    ("brocade", "medium_gold_value", 30, "medium_prestige_gain", "medium_prestige_gain"),
    ("black", "major_gold_value", 45, "medium_prestige_gain", "major_prestige_gain"),
)


def interaction():
    flags = "".join(block("send_option", f"flag = robe_{g}\nlocalization = oumma_robe_option_{g}\n"
                          + ("is_shown = {\n\tscope:actor = { oumma_is_caliph_trigger = yes }\n\tscope:recipient = {\n\t\toumma_is_muslim_trigger = yes\n\t\tis_ruler = yes\n\t}\n}\n" if g == "black" else "")
                          + ("starts_enabled = { always = yes }\n" if g == "plain" else ""))
                    for g, *_ in GRADES)
    cost = "value = 0\n" + "".join(f"if = {{\n\tlimit = {{ scope:robe_{g} = yes }}\n\tadd = {{\n\t\tvalue = scope:actor.{c}\n\t\tdesc = oumma_robe_option_{g}\n\t}}\n}}\n" for g, c, *_ in GRADES)
    give = "".join(("if" if i == 0 else "else_if") + f" = {{\n\tlimit = {{ scope:robe_{g} = yes }}\n\tscope:actor = {{ oumma_robe_give_effect = {{ GRADE = {g} OPINION = {o} GIVES = {p} GETS = {q} }} }}\n}}\n"
                   for i, (g, _, o, p, q) in enumerate(GRADES))
    body = """category = interaction_category_friendly
icon = icon_gold
interface_priority = 45
desc = oumma_robe_interaction_desc
greeting = positive
""" + block("is_shown", """scope:actor = {
	oumma_is_muslim_trigger = yes
	is_landed = yes
	highest_held_title_tier >= tier_duchy
}
scope:recipient != scope:actor
scope:recipient = {
	OR = {
		target_is_liege_or_above = scope:actor
		employer ?= scope:actor
		AND = {
			is_ruler = yes
			highest_held_title_tier >= tier_county
			NOT = { target_is_vassal_or_below = scope:actor }
			top_liege = this
			in_diplomatic_range = scope:actor
		}
	}
}
""") + block("is_valid_showing_failures_only", """scope:recipient = {
	is_adult = yes
	is_imprisoned = no
	NOT = { is_at_war_with = scope:actor }
	custom_tooltip = {
		text = oumma_robe_recent_tt
		NOT = { has_variable = oumma_robe_recent }
	}
}
custom_tooltip = {
	text = oumma_robe_choose_tt
	OR = {
		scope:robe_plain = yes
		scope:robe_brocade = yes
		scope:robe_black = yes
	}
}
""") + "send_options_exclusive = yes\n" + flags + block("cost", block("gold", cost)) + "auto_accept = yes\n" + block("on_accept", give) + """ai_targets = {
	ai_recipients = vassals
	max = 5
}
ai_targets = {
	ai_recipients = neighboring_rulers
	max = 3
}
ai_target_quick_trigger = { adult = yes }
ai_frequency_by_tier = {
	barony = 0
	county = 0
	duchy = 144
	kingdom = 96
	empire = 72
	hegemony = 72
}
""" + block("is_available", """trigger_if = {
	limit = { is_ai = yes }
	oumma_is_muslim_trigger = yes
	short_term_gold >= major_gold_value
	is_available_at_peace_ai_adult = yes
}
""") + block("ai_will_do", """base = -20
modifier = {
	add = 25
	scope:recipient = {
		is_powerful_vassal_of = scope:actor
		opinion = {
			target = scope:actor
			value < 20
		}
	}
}
modifier = {
	add = 15
	scope:actor = {
		has_trait = generous
	}
}
modifier = {
	add = 25
	scope:recipient = {
		is_independent_ruler = yes
		OR = {
			is_allied_to = scope:actor
			has_relation_friend = scope:actor
		}
	}
}
modifier = {
	add = -100
	scope:actor = {
		has_trait = greedy
	}
}
""")
    S.put("common/character_interactions/oumma_robe_interactions.txt", "\n# La khila : une étoffe, un nom brodé, et la question de savoir qui la porte.\n" + block("oumma_robe_interaction", body))
    S.texts(
        ("oumma_robe_interaction", "Offrir une robe d'honneur", "Bestow a Robe of Honor"),
        ("oumma_robe_interaction_desc", "Une robe sortie de vos ateliers, avec votre nom tissé dans la bande. Celui qui la porte vous plaît. Celui qui la renvoie vous répond.",
         "A robe from your own workshops, with your name woven into the band. Whoever wears it pleases you. Whoever sends it back gives you an answer."),
        ("oumma_robe_option_plain", "Robe simple, bande de soie", "Plain Robe, Silk Band"),
        ("oumma_robe_option_brocade", "Brocart, turban et cheval sellé", "Brocade, Turban and Saddled Horse"),
        ("oumma_robe_option_black", "Robe noire, sabre et diplôme du calife", "Black Robe, Sword and Caliph's Diploma"),
        ("oumma_robe_choose_tt", "Choisissez une robe", "Choose a robe"),
        ("oumma_robe_recent_tt", "N'a pas reçu de robe d'honneur ces cinq dernières années", "Has not received a robe of honor in the last five years"),
        ("oumma_robe_diploma_tt", "Le diplôme du calife renforce sa légitimité", "The caliph's diploma strengthens their legitimacy"),
        ("oumma_robe_tiraz_bonus_tt", "Votre gardien du tiraz a choisi l'étoffe : l'effet est plus fort", "Your Keeper of the Tiraz chose the cloth: the effect is stronger"),
    )


def effects():
    S.put("common/scripted_effects/oumma_robe_effects.txt", """
# scope = celui qui offre ; scope:recipient = celui qui reçoit. Un refus n'est possible que d'un souverain indépendant.
oumma_robe_give_effect = {
	save_scope_as = giver
	scope:recipient = { save_scope_as = wearer }
	add_prestige = $GIVES$
	scope:wearer = {
		set_variable = { name = oumma_robe_recent value = yes years = 5 }
		add_opinion = {
			target = scope:giver
			modifier = grateful_opinion
			opinion = $OPINION$
		}
		add_prestige = $GETS$
		add_character_modifier = {
			modifier = oumma_robe_$GRADE$_modifier
			years = 10
		}
	}
	# Un bon atelier choisit la couleur que l'autre n'osait pas demander.
	if = {
		limit = { employs_court_position = oumma_tiraz_court_position }
		custom_tooltip = oumma_robe_tiraz_bonus_tt
		hidden_effect = {
			scope:wearer = {
				add_opinion = {
					target = scope:giver
					modifier = pleased_opinion
					opinion = 10
				}
			}
		}
	}
	if = {
		limit = {
			scope:robe_black = yes
			scope:wearer = { has_legitimacy = yes }
		}
		custom_tooltip = oumma_robe_diploma_tt
		hidden_effect = {
			scope:wearer = { add_legitimacy = medium_legitimacy_gain }
		}
	}
	hidden_effect = {
		# Le joueur qui reçoit décide de ce qu'il en fait.
		if = {
			limit = { scope:wearer = { is_ai = no } }
			scope:wearer = {
				if = {
					limit = { scope:robe_black = yes }
					trigger_event = { id = oumma_robe.0002 days = 1 }
				}
				else_if = {
					limit = {
						opinion = {
							target = scope:giver
							value < 25
						}
						is_independent_ruler = yes
					}
					trigger_event = { id = oumma_robe.0003 days = 1 }
				}
				else = { trigger_event = { id = oumma_robe.0001 days = 1 } }
			}
		}
		# Le joueur qui donne apprend parfois ce que la robe est devenue.
		else_if = {
			limit = { is_ai = no }
			random = {
				chance = 45
				trigger_event = {
					on_action = oumma_robe_news
					days = { 20 200 }
				}
			}
		}
	}
}
""")
    S.put("common/on_action/oumma_robe_on_actions.txt", "\n" + block("oumma_robe_news", block("random_events", "".join(f"100 = oumma_robe.{n:04d}\n" for n in range(10, 17)))))
    S.modifiers("common/modifiers/oumma_robe_modifiers.txt", (
        ("oumma_robe_plain_modifier", "prestige_positive", "monthly_prestige = 0.1", "Robe d'honneur", "Robe of Honor", "Un nom brodé en lettres droites, et ce n'est pas le vôtre.", "A name embroidered in upright letters, and it is not yours."),
        ("oumma_robe_brocade_modifier", "prestige_positive", "monthly_prestige = 0.25\ndiplomacy = 1", "Brocart et cheval sellé", "Brocade and Saddled Horse", "Le cheval connaît déjà le chemin du palais.", "The horse already knows the way to the palace."),
        ("oumma_robe_black_modifier", "prestige_positive", "monthly_prestige = 0.4\nmonthly_legitimacy_add = 0.2\nclergy_opinion = 5", "Investi par le calife", "Invested by the Caliph", "Le noir des Abbassides, un sabre, et un parchemin que l'on fait lire deux fois.", "The black of the Abbasids, a sword, and a parchment that one has read aloud twice."),
    ))


POSTS = (
    ("oumma_tiraz_court_position", 234, "stewardship", "holding_scales", "bedchamber", "Gardien du tiraz", "Keeper of the Tiraz",
     "Il dirige les ateliers où l'on tisse votre nom dans la soie, et il sait qui a reçu quoi. Les robes d'honneur que vous offrez plaisent davantage.",
     "The Keeper runs the workshops where your name is woven into silk, and knows who was given what. The robes of honor you bestow are more welcome.",
     (("just", 5), ("diligent", 15), ("greedy", -10), ("lazy", -10)),
     ("monthly_prestige = 0.05", "monthly_prestige = 0.1", "monthly_prestige = 0.2 vassal_opinion = 1", "monthly_prestige = 0.3 vassal_opinion = 2", "monthly_prestige = 0.4 vassal_opinion = 4"),
     "monthly_stewardship_lifestyle_xp_gain_mult = 0.1"),
    ("oumma_khazin_court_position", 235, "learning", "page_flipping", "study", "Gardien des livres", "Keeper of the Books",
     "Il range, il prête, il réclame. Sans lui, l'éclat d'une maison des livres s'éteint deux fois plus vite.",
     "The Keeper shelves, lends, and asks for things back. Without one, the brilliance of a house of books fades twice as fast.",
     (("patient", 10), ("diligent", 10), ("shy", 5), ("impatient", -10)),
     ("monthly_learning_lifestyle_xp_gain_mult = 0.02", "monthly_learning_lifestyle_xp_gain_mult = 0.04", "monthly_learning_lifestyle_xp_gain_mult = 0.08", "monthly_learning_lifestyle_xp_gain_mult = 0.12 learning = 1", "monthly_learning_lifestyle_xp_gain_mult = 0.15 learning = 2"),
     "monthly_learning_lifestyle_xp_gain_mult = 0.1"),
    ("oumma_nadim_court_position", 236, "diplomacy", "drink_goblet", "fp3_courtyard_night", "Nadim", "Boon Companion",
     "Le compagnon des soirées : il sait se taire, raconter, perdre aux échecs, et oublier au matin ce qui s'est dit la nuit.",
     "The companion of your evenings: one who knows how to keep silent, tell a story, lose at chess, and forget by morning what was said at night.",
     (("gregarious", 15), ("eccentric", 5), ("shy", -15), ("honest", -5)),
     ("stress_gain_mult = -0.02", "stress_gain_mult = -0.04", "stress_gain_mult = -0.07", "stress_gain_mult = -0.1 diplomacy = 1", "stress_gain_mult = -0.13 diplomacy = 2"),
     "monthly_diplomacy_lifestyle_xp_gain_mult = 0.1"),
)


def posts():
    out = ""
    for key, sort, skill, anim, bg, fr, en, dfr, den, traits, scale, own in POSTS:
        bg_path = {"bedchamber": "gdp_artisans_street_mena", "study": "bp2_university_mena", "fp3_courtyard_night": "fp3_courtyard_night"}[bg]
        apt = f"value = 1\nadd = {{\n\tvalue = {skill}\n\tmultiply = 2.5\n\tmax = 50\n\tdesc = court_position_skill_{skill}\n}}\n"
        for t, n in traits:
            apt += f"if = {{\n\tlimit = {{ has_trait = {t} }}\n\tadd = {{ value = {n} desc = trait_{t} }}\n}}\n"
        apt += "add = court_position_aptitude_low_penalty_value\nadd = general_aptitude_bonus\n"
        host = "oumma_is_muslim_trigger = yes\nis_landed = yes\nhighest_held_title_tier >= tier_duchy\n"
        body = (f"sort_order = {sort}\nmax_available_positions = 1\nminimum_rank = duchy\nskill = {skill}\n"
                + block("court_position_asset", f'animation = {anim}\nbackground = "gfx/interface/illustrations/event_scenes/{bg_path}.dds"\n')
                + block("opinion", "value = ceremonial_court_position_opinion") + "aptitude_level_breakpoints = { 20 40 60 80 }\n" + block("aptitude", apt)
                + block("is_shown", host + "NOT = { government_has_flag = government_is_nomadic }\n") + block("valid_position", host)
                + block("is_shown_character", "scope:employee = { court_position_employee_shown_trigger = yes }")
                + block("valid_character", f"scope:employee = {{\n\tis_adult = yes\n\t{skill} >= 8\n}}")
                + block("revoke_cost", block("prestige", "value = minor_court_position_prestige_revoke_cost"))
                + block("salary", block("gold", "value = minor_court_position_salary") + "round = no") + block("received_salary", block("gold", "value = minor_court_position_salary") + "round = no")
                + "base_employer_modifier = {}\n"
                + block("scaling_employer_modifiers", "".join(f"{lv} = {{ {m} }}\n" for lv, m in zip(("terrible", "poor", "average", "good", "excellent"), scale)))
                + block("modifier", own)
                + block("on_court_position_received", "basic_gained_court_position_effect = yes") + block("on_court_position_revoked", "basic_revoked_court_position_effect = yes")
                + block("on_court_position_invalidated", "basic_invalidated_court_position_effect = yes")
                + block("on_court_position_vacated", block("court_position_vacated_event_effect", f"COURT_POSITION_TYPE = {key}"))
                + block("ai_position_score", "value = 20\nadd = court_position_debt_considerations_value")
                + block("ai_candidate_score", "value = 50\nadd = scope:base_value\nadd = court_position_candidate_score_base_value\nadd = court_position_candidate_aptitude_value"))
        out += block(key, body) + "\n"
        S.text(key, fr, en)
        S.text(key + "_desc", dfr, den)
    S.put("common/court_positions/types/oumma_court_life_positions.txt", "\n# La vie de cour : le tiraz, les livres et les soirées. Même structure que le cadi et le grand mufti.\n" + out)


def events():
    ev = S.ev
    near = f"exists = scope:{G}\n"
    on_giver = lambda mod, n: f"scope:{G} ?= {{ add_opinion = {{ target = root modifier = {mod}_opinion opinion = {n} }} }}\n"    # noqa: E731
    on_wearer = lambda mod, n: f"scope:{R} ?= {{ add_opinion = {{ target = root modifier = {mod}_opinion opinion = {n} }} }}\n"   # noqa: E731
    ev(1, ("La robe est trop longue", "The Robe Is Too Long"),
       ("Trois serviteurs l'ont dépliée. La soie fait un bruit d'eau. Sur la manche court une bande de lettres d'or, le nom de [giver.GetFirstName], sept fois. Elle est un peu longue ; elle a été coupée pour quelqu'un de plus grand, ou pour me faire comprendre quelque chose. Les porteurs attendent. Ils devront raconter ce qu'ils ont vu, et ils regardent mes mains plutôt que mon visage.",
        "Three servants unfolded it. The silk makes a sound like water. Along the sleeve runs a band of golden letters, the name of [giver.GetFirstName], seven times. It is a little long; it was cut for someone taller, or in order to tell me something. The bearers are waiting. They will have to report what they saw, and they are watching my hands rather than my face."),
       [
           opt("La mettre tout de suite, et marcher sans trébucher.", "Put it on at once, and walk without tripping.", on_giver("pleased", 20) + "add_prestige = minor_prestige_gain\n" + stress(arrogant="medium", humble="-minor"), 50),
           opt("Remercier. La ranger, avec du camphre.", "Give thanks. Put it away, with camphor.", STRESS("minor", "loss"), 40),
           opt("Faire fondre l'or des lettres.", "Melt down the gold of the letters.", "add_gold = minor_gold_value\nif = {\n\tlimit = { has_character_modifier = oumma_robe_plain_modifier }\n\tremove_character_modifier = oumma_robe_plain_modifier\n}\nif = {\n\tlimit = { has_character_modifier = oumma_robe_brocade_modifier }\n\tremove_character_modifier = oumma_robe_brocade_modifier\n}\n" + on_giver("insult", -30) + stress(greedy="-medium"), 15),
       ], left=("root", "interested"), right=(f"scope:{G}", "personality_content"), theme="diplomacy", bg="throne_room", trigger=near)
    ev(2, ("Le noir du calife", "The Caliph's Black"),
       ("L'envoyé a chevauché six semaines avec un parchemin contre la poitrine. Il y a sept robes l'une sur l'autre, un collier, un sabre dans un fourreau noir. Le texte me confie tout ce que je possède déjà. C'est un texte splendide. À la fin, d'une voix un peu plus basse, l'envoyé rappelle l'usage : le nom de [giver.GetFirstName] le vendredi, avant le mien.",
        "The envoy rode for six weeks with a parchment against his chest. There are seven robes, one over the other, a collar, a sword in a black scabbard. The text entrusts me with everything I already own. It is a splendid text. At the end, in a slightly lower voice, the envoy recalls the custom: the name of [giver.GetFirstName] on Fridays, before mine."),
       [
           opt("Baiser le parchemin, et le faire lire deux fois.", "Kiss the parchment, and have it read twice.", legit("medium_legitimacy_gain") + on_giver("pleased", 30) + ulema(5) + stress(arrogant="medium"), 55),
           opt("Le nom de [giver.GetFirstName] d'abord. Le mien plus fort.", "The name of [giver.GetFirstName] first. Mine louder.", legit("minor_legitimacy_gain") + "add_prestige = medium_prestige_gain\n" + stress(arrogant="-medium", humble="medium"), 40),
           opt("Garder le sabre. Rendre le reste.", "Keep the sword. Return the rest.", "if = {\n\tlimit = { has_character_modifier = oumma_robe_black_modifier }\n\tremove_character_modifier = oumma_robe_black_modifier\n}\nadd_prestige = major_prestige_gain\nadd_dread = minor_dread_gain\n" + on_giver("insult", -50) + ulema(-5) + stress(brave="-medium"), 15),
       ], left=("root", "throne_room_kneel_1"), right=(f"scope:{G}", "personality_content"), theme="crown", bg="throne_room", trigger=near)
    ev(3, ("La robe du poète-roi", "The Robe of the Poet King"),
       ("Tout le monde connaît l'histoire d'Imru al-Qays, le roi errant. L'empereur lui offrit une robe tissée d'or ; il la mit, au soleil, tout heureux, et sa peau partit avec. La robe que m'envoie [giver.GetFirstName] est tissée d'or. Il fait très beau. Mon goûteur a été convoqué et il fait valoir, avec raison, que cela ne relève pas de sa charge.",
        "Everyone knows the story of Imru al-Qays, the wandering king. The emperor made him a gift of a robe woven with gold; he put it on in the sun, full of joy, and his skin came off with it. The robe that [giver.GetFirstName] has sent me is woven with gold. The weather is very fine. My taster has been summoned and points out, rightly, that this does not fall within his duties."),
       [
           opt("La mettre. Au soleil.", "Put it on. In the sun.", "add_prestige = medium_prestige_gain\n" + on_giver("impressed", 40) + STRESS("medium") + stress(brave="-major", paranoid="major", craven="medium"), 45),
           opt("La faire laver. Sept fois.", "Have it washed. Seven times.", on_giver("suspicion", -10) + stress(paranoid="-minor"), 45),
           opt("En faire cadeau à quelqu'un que je n'aime pas.", "Make a present of it to someone I dislike.", on_giver("insult", -15) + XP("intrigue", 1000) + STRESS("medium", "loss"), 20),
       ], left=("root", "paranoia"), right=(f"scope:{G}", "personality_content"), theme="intrigue", bg="bedchamber", trigger=near)

    told = f"scope:{R} ?= {{ is_alive = yes }}\n"
    ev(10, ("Elle est revenue", "It Came Back"),
       ("Le paquet n'a pas été ouvert ; il a seulement été refait, avec d'autres nœuds, mieux que les nôtres. [wearer.GetFirstName|U] me fait dire qu'une étoffe si belle mérite un maître plus digne. J'ai relu la phrase pour savoir de qui elle parle. Mon chancelier l'a relue aussi. Nous ne sommes pas du même avis.",
        "The parcel had not been opened; it had only been tied up again, with different knots, better than ours. [wearer.GetFirstName|U] sends word that so fine a cloth deserves a worthier master. I reread the sentence to find out who it was about. My chancellor reread it too. We do not agree."),
       [
           opt("En renvoyer deux.", "Send two back.", pay("minor") + S.duel(10, "a", "diplomacy", f"scope:{R}", ("On les porte, l'une sur l'autre", "They are worn, one over the other", on_wearer("impressed", 40) + "add_prestige = medium_prestige_gain\n"), ("Quatre paquets reviennent", "Four parcels come back", "add_prestige = medium_prestige_loss\n")), 45, "", can_pay("minor")),
           opt("La porter moi-même, et le lui faire savoir.", "Wear it myself, and let it be known.", STRESS("minor", "loss") + "add_prestige = minor_prestige_gain\n" + on_wearer("humiliated", -10), 40),
           opt("Un paquet pareil est une déclaration.", "Such a parcel is a declaration.", f"scope:{R} ?= {{ add_opinion = {{ target = root modifier = angry_opinion opinion = -20 }} }}\nadd_dread = minor_dread_gain\nadd_opinion = {{ target = scope:{R} modifier = insult_opinion opinion = -40 }}\n" + stress(vengeful="-minor", forgiving="medium"), 20),
       ], left=("root", "disbelief"), right=(f"scope:{R}", "personality_dishonorable"), theme="diplomacy", bg="throne_room", trigger=told + f"scope:{R} = {{ is_independent_ruler = yes }}\n")
    ev(11, ("Vu au marché", "Seen at the Market"),
       ("Mon intendant l'a reconnue à la bande : mon nom, sur une manche, entre des casseroles et un perroquet. Le fripier en demande peu, parce qu'elle est un peu usée aux genoux. [wearer.GetFirstName|U] l'a donc portée, et à genoux, avant de la vendre. Je ne sais pas si cela me console. Le perroquet, lui, a appris mon nom.",
        "My steward recognized it by the band: my name, on a sleeve, between some saucepans and a parrot. The secondhand dealer is not asking much for it, because it is a little worn at the knees. So [wearer.GetFirstName] did wear it, and on his knees, before selling it. I do not know whether that comforts me. As for the parrot, it has learned my name."),
       [
           opt("La racheter, et la renvoyer sans un mot.", "Buy it back, and return it without a word.", pay("minor") + on_wearer("humiliated", -5) + on_wearer("grateful", 30) + stress(compassionate="-minor"), 45, "", can_pay("minor")),
           opt("Acheter le perroquet.", "Buy the parrot.", pay("minor") + STRESS("major", "loss") + "add_prestige = minor_prestige_gain\n", 30, "", can_pay("minor")),
           opt("Demander pourquoi on avait besoin d'argent.", "Ask why the money was needed.", S.duel(11, "c", "intrigue", "average_skill_rating", ("Des dettes de jeu, et maintenant votre homme", "Gambling debts, and now your man", f"add_hook = {{ type = favor_hook target = scope:{R} }}\n"), ("Pour une dot. Vous ne savez plus où vous mettre", "For a dowry. You wish the ground would open", STRESS("minor") + on_wearer("disappointed", -10))), 40),
       ], left=("root", "shock"), theme="stewardship", bg="market", trigger=told + f"scope:{R} = {{ is_male = yes }}\n")
    ev(12, ("Une bande de moins", "One Band Fewer"),
       ("[jealous.GetFirstName|U] a compté. La robe donnée à [wearer.GetFirstName] avait trois bandes, la sienne n'en avait que deux, il y a six ans, et le cheval n'avait pas de selle. Il ne se plaint pas. Il s'est contenté de venir à l'audience avec un cheval sans selle.",
        "[jealous.GetFirstName|U] has been counting. The robe given to [wearer.GetFirstName] had three bands; this vassal's had only two, six years ago, and the horse came without a saddle. There is no complaint. There was merely an arrival at the audience on a horse with no saddle."),
       [
           opt("Une selle. Une très belle selle.", "A saddle. A very fine saddle.", pay("minor") + "scope:jealous ?= { add_opinion = { target = root modifier = pleased_opinion opinion = 30 } }\n", 45, "", can_pay("minor")),
           opt("Dire à haute voix ce que [wearer.GetFirstName] a fait pour mériter la troisième.", "Say aloud what [wearer.GetFirstName] did to deserve the third.", on_wearer("grateful", 20) + "scope:jealous ?= { add_opinion = { target = root modifier = humiliated_opinion opinion = -20 } }\nadd_prestige = medium_prestige_gain\n" + stress(just="-minor"), 40),
           opt("Admirer la monte à cru.", "Admire the bareback riding.", STRESS("medium", "loss") + "scope:jealous ?= { add_opinion = { target = root modifier = insult_opinion opinion = -20 } }\n", 15),
       ], left=("root", "eyeroll"), right=("scope:jealous", "disappointed"), low=(f"scope:{R}", "personality_content"), theme="vassal", bg="courtyard",
       trigger=told + f"any_vassal = {{\n\tNOT = {{ this = scope:{R} }}\n\thighest_held_title_tier >= tier_county\n\tis_adult = yes\n}}\n",
       immediate=f"random_vassal = {{\n\tlimit = {{\n\t\tNOT = {{ this = scope:{R} }}\n\t\thighest_held_title_tier >= tier_county\n\t\tis_adult = yes\n\t}}\n\tweight = {{\n\t\tbase = 1\n\t\tmodifier = {{\n\t\t\tadd = 10\n\t\t\tis_powerful_vassal_of = root\n\t\t}}\n\t}}\n\tsave_scope_as = jealous\n}}\n")
    ev(13, ("Des coussins pour les enfants", "Cushions for the Children"),
       ("La lettre est pleine d'effusions. Elle dit aussi, avec beaucoup de naturel, que la robe était si vaste que l'on y a taillé des coussins pour les enfants de la maison, que le plus petit dort sur mon nom, et qu'il ne pleure plus. [wearer.GetFirstName|U] attend ma bénédiction. Mon chef du protocole est assis, un linge mouillé sur le front.",
        "The letter is full of warmth. It also says, quite naturally, that the robe was so vast that it was cut up into cushions for the children of the house, that the smallest one sleeps on my name, and no longer cries. [wearer.GetFirstName|U] awaits my blessing. My master of ceremonies is sitting down, with a wet cloth on his forehead."),
       [
           opt("Ma bénédiction. Et du tissu pour les rideaux.", "My blessing. And some cloth for the curtains.", pay("minor") + STRESS("major", "loss") + on_wearer("trust", 40) + stress(compassionate="-minor", arrogant="minor"), 50, "", can_pay("minor")),
           opt("Expliquer, avec douceur, ce qu'est une robe d'honneur.", "Explain, gently, what a robe of honor is.", on_wearer("humiliated", -10) + "add_prestige = minor_prestige_gain\n", 35),
       ], left=("root", "laugh"), theme="friendly", bg="study", trigger=told)
    ev(14, ("Une faute dans la soie", "A Mistake in the Silk"),
       ("Un tisserand aux yeux fatigués a oublié un point. Un seul. Sur la bande de [wearer.GetFirstName], je ne suis plus « le victorieux » mais « l'emprunté ». Personne n'a rien dit pendant tout le banquet. Tous l'ont lue. [wearer.GetFirstName|U] l'a portée jusqu'au bout, le coude un peu en avant, pour que l'on voie mieux.",
        "A weaver with tired eyes left out a dot. Just one. On the band worn by [wearer.GetFirstName], I am no longer \"the Victorious\" but \"the Borrowed\". Nobody said anything during the entire banquet. Everyone had read it. [wearer.GetFirstName|U] wore it to the very end, with one elbow slightly forward, so that people could see it better."),
       [
           opt("Des lunettes n'existent pas. Une retraite, si.", "Better eyes cannot be bought. A pension can.", pay("minor") + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", callous="minor"), 45, "", can_pay("minor")),
           opt("Adopter le surnom. Tout pouvoir est un prêt.", "Adopt the name. All power is a loan.", "add_piety = major_piety_gain\n" + stress(humble="-medium", arrogant="major"), 35),
           opt("Brûler la bande, et chercher qui a ri.", "Burn the band, and find out who laughed.", "add_dread = medium_dread_gain\n" + on_wearer("scared", -10) + stress(wrathful="-medium"), 20),
       ], left=("root", "shame"), right=(f"scope:{R}", "schadenfreude"), theme="court", bg="feast", trigger=told)
    ev(15, ("La même couleur que l'étranger", "The Same Color as the Stranger"),
       ("On me rapporte que [wearer.GetFirstName] possède une autre robe, d'un autre prince, et qu'il existe un coffre à deux compartiments. Selon la route que prend le visiteur, on ouvre l'un ou l'autre. Hier, deux visiteurs sont arrivés ensemble. [wearer.GetFirstName|U] a reçu en chemise, en invoquant la chaleur.",
        "I am told that [wearer.GetFirstName] owns another robe, from another prince, and that there is a chest with two compartments. Depending on the road the visitor has taken, one or the other is opened. Yesterday two visitors arrived together. [wearer.GetFirstName|U] received them in shirtsleeves, blaming the heat."),
       [
           opt("Faire une visite, sans prévenir de la route.", "Pay a visit, without saying which road.", S.duel(15, "a", "intrigue", f"scope:{R}", ("Le mauvais compartiment était ouvert", "The wrong compartment was open", f"add_hook = {{ type = favor_hook target = scope:{R} }}\nadd_prestige = medium_prestige_gain\n"), ("On vous reçoit en chemise. Il fait froid", "You are received in shirtsleeves. It is cold", STRESS("minor") + on_wearer("suspicion", -10))), 45),
           opt("Offrir une troisième robe, sans manches.", "Bestow a third robe, without sleeves.", pay("minor") + "add_prestige = minor_prestige_gain\n" + STRESS("medium", "loss"), 25, "", can_pay("minor")),
           opt("J'ai moi-même un coffre de ce genre.", "I have a chest of that kind myself.", XP("intrigue", 1000) + stress(cynical="-minor", honest="minor"), 30),
       ], left=("root", "thinking"), right=(f"scope:{R}", "nervous"), theme="intrigue", bg="study", trigger=told + f"scope:{R} = {{ is_landed = yes }}\n")
    ev(16, ("Enterré dedans", "To Be Buried In"),
       ("[wearer.GetFirstName|U] a fait venir le juge pour ajouter une ligne à son testament. On enterre les gens dans un drap blanc, sans couture ; c'est la règle, et elle est bonne. Mais la robe devra être pliée, et posée sur la tombe un jour entier, afin que ses fils voient. Puis on la donnera à un pauvre de ma taille. J'ai demandé au juge si c'était bien « ma » taille. Il a vérifié. C'est écrit.",
        "[wearer.GetFirstName|U] sent for the judge to add a line to the will. People are buried in a white sheet, without seams; that is the rule, and a good one. But the robe is to be folded, and laid on the grave for one full day, so that the family may see it. Then it will be given to a poor man of my height. I asked the judge whether it really was \"my\" height. He checked. It is written down."),
       [
           opt("Aller voir [wearer.GetFirstName] aujourd'hui, sans escorte.", "Go to see [wearer.GetFirstName] today, without an escort.", on_wearer("trust", 60) + STRESS("medium", "loss") + "add_piety = medium_piety_gain\n", 60),
           opt("Que l'on m'apprenne à dire merci, un jour.", "One day someone must teach me how to say thank you.", "add_prestige = medium_prestige_gain\n" + stress(arrogant="minor"), 30),
       ], left=("root", "sadness"), right=(f"scope:{R}", "personality_honorable"), theme="friendly", bg="corridor_day", trigger=told + f"scope:{R} = {{ age >= 45 }}\n")


def main():
    interaction()
    effects()
    posts()
    events()
    S.write_events("events/oumma_robe_events.txt")
    write_loc(S.L, NS)
    print("robes écrites :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
