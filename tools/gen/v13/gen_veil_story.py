"""Récit « Le sens caché » (0.16.0) : un missionnaire ismaélien vit à la cour. On l'écoute, on le chasse, ou on le vend.

Modèles historiques : Nasr le Samanide et al-Nasafi à Bukhara (vers 937-943), al-Mu'ayyad chez le Bouyide Abu Kalijar
(années 1040), Ibn Attash à Ispahan (vers 1095-1107), le poignard près du lit de Sanjar (récit de Juvayni). Avant 1090, pas de
poignards ni de forteresse : la prédication seule. Prolonge le visiteur de oumma_mahdi.0400 et 0401.
Le serment prend le secret de foi du jeu (secret_crypto_religionist).

    python3 tools/gen/v13/gen_veil_story.py
"""
from tale import (END, STRESS, XP, Tale, alive, beat, block, can_pay, cmod, cycle, decision, die, flag, has, hasnt, housemod, legit, like, opt, pay,
                  phase, pool, poor, prosper, pulse, ref, stress, ulema, write_loc)

NS = "oumma_veil"
KEY = "oumma_story_veil"
S = Tale(NS, "gen_veil_story.py", {
    "web": ("Toile des missionnaires", "Web of the Missionaries", 0, ""),
    "secret": ("Secret", "Secrecy", 0, ""),
}, KEY)
W = lambda n: S.g("web", n)     # noqa: E731
C = lambda n: S.g("secret", n)  # noqa: E731
GT = S.GT
DAI, OFF, CL = ref("dai"), ref("officer"), ref("convert")
LISTEN, HUNT = has("path_listen"), "scope:story = { NOT = { has_variable = path_listen } }\n"
AGE = "current_date >= 1090.9.1\n"
OATH = S.tip("oath", "Vous prêtez serment à l'imam caché. Si votre foi n'est pas la sienne, c'est maintenant un secret.",
             "You swear an oath to the hidden imam. If your faith is not his, this is now a secret.",
             "if = {\n\tlimit = { NOT = { faith = faith:shia } }\n\tmake_character_crypto_religionist_effect = { CRYPTO_RELIGION = faith:shia }\n}\n") + flag("sworn")
UNSWEAR = ("hidden_effect = {\n\tif = {\n\t\tlimit = { any_secret = { type = secret_crypto_religionist } }\n\t\trandom_secret = {\n\t\t\ttype = secret_crypto_religionist\n"
           "\t\t\tremove_secret = yes\n\t\t}\n\t\tremove_character_secret_faith = yes\n\t}\n}\n")


def scripts():
    fig = cycle(S, KEY, "oumma_story_veil", "alley", [("web", 25), ("secret", 70)], ("dai", "convert", "officer"), "",
                """if = {
	limit = { story_owner.player_heir ?= { is_alive = yes is_landed = yes oumma_is_muslim_trigger = yes NOT = { any_owned_story = { story_type = oumma_story_veil } } } }
	make_story_owner = story_owner.player_heir
	story_owner = { trigger_event = { id = oumma_veil.0090 days = 20 } }
}
else = { end_story = yes }
""", "oumma_veil_upkeep_effect = yes\n", [
                    pulse("130 240", [
                        ("var:beats = 0\nhas_variable = path_listen", beat("oumma_veil.0010")),
                        ("var:beats = 0", beat("oumma_veil.0100")),
                        ("has_variable = path_listen\nvar:beats >= 11", "story_owner = { trigger_event = oumma_veil.0390 }\n"),
                        ("has_variable = path_listen\nvar:beats >= 4\nNOT = { has_variable = asked_oath }", beat("oumma_veil.0020")),
                        ("has_variable = path_listen", beat("oumma_veil_listen_events")),
                        ("var:beats >= 13", "story_owner = { trigger_event = oumma_veil.0395 }\n"),
                        ("always = yes", beat("oumma_veil_hunt_events")),
                    ])])
    S.put("common/scripted_effects/oumma_veil_effects.txt", fig + S.companions() + S.starter(12, """# Celui que l'on chasse est déjà bien installé.
if = {
	limit = { scope:story = { NOT = { has_variable = path_listen } } }
	scope:story = { set_variable = { name = web value = 50 } }
}
""") + """
# scope = récit, chaque mois. Les deux jauges décident des tournants.
oumma_veil_upkeep_effect = {
	save_scope_as = story
	oumma_veil_figures_effect = yes
	# La toile s'étend d'elle-même tant que le missionnaire est libre.
	if = {
		limit = {
			var:dai ?= {
				is_alive = yes
				is_imprisoned = no
			}
		}
		change_variable = { name = web add = 0.4 }
		clamp_variable = { name = web min = 0 max = 100 }
	}
	if = {
		limit = {
			story_owner = {
				OR = {
					oumma_is_muslim_trigger = no
					is_landed = no
				}
			}
		}
		end_story = yes
	}
	# Le souverain a rejoint l'imam par un autre chemin.
	else_if = {
		limit = { story_owner = { rite = rite:ismaili } }
		story_owner = { trigger_event = oumma_veil.0211 }
		end_story = yes
	}
	else_if = {
		limit = {
			has_variable = path_listen
			has_variable = sworn
			var:secret <= 25
			NOT = { has_variable = banquet }
		}
		set_variable = { name = banquet value = yes }
		# Le complot a besoin d'un meneur et de quelqu'un pour le trahir.
		if = {
			limit = { NOT = { var:officer ?= { is_alive = yes } } }
			oumma_veil_companion_effect = { ROLE = officer AGE = 39 EDUCATION = education_martial_3 FEMALE = 0 FAITH = scope:host.faith RITE = scope:host.rite }
		}
		if = {
			limit = { NOT = { var:convert ?= { is_alive = yes } } }
			oumma_veil_companion_effect = { ROLE = convert AGE = 31 EDUCATION = education_intrigue_3 FEMALE = 0 FAITH = scope:host.faith RITE = scope:host.rite }
		}
		story_owner = { trigger_event = oumma_veil.0200 }
	}
	else_if = {
		limit = {
			NOT = { has_variable = path_listen }
			var:web >= 75
			NOT = { has_variable = valley }
		}
		set_variable = { name = valley value = yes }
		story_owner = { trigger_event = oumma_veil.0150 }
	}
	else_if = {
		limit = {
			NOT = { has_variable = path_listen }
			var:beats >= 4
			var:web <= 5
		}
		story_owner = { trigger_event = oumma_veil.0170 }
		end_story = yes
	}
}

# scope = souverain. Un comté du domaine passe au missionnaire, qui devient indépendant. Le souverain garde son droit.
oumma_veil_lose_valley_effect = {
	save_scope_as = victim
	random_held_title = {
		limit = {
			tier = tier_county
			NOT = { this = scope:victim.capital_county }
		}
		weight = {
			base = 1
			modifier = {
				add = 20
				title_province = {
					OR = {
						terrain = mountains
						terrain = desert_mountains
						terrain = hills
					}
				}
			}
		}
		save_scope_as = valley
	}
	if = {
		limit = {
			exists = scope:valley
			scope:dai ?= { is_alive = yes }
		}
		scope:dai = {
			if = {
				limit = { is_imprisoned = yes }
				release_from_prison = yes
			}
			if = {
				limit = { is_lowborn = yes }
				create_dynasty = { spread_to_descendants = yes }
			}
			set_character_faith = faith:shia
			set_character_rite = rite:ismaili
		}
		create_title_and_vassal_change = {
			type = usurped
			save_scope_as = change
			add_claim_on_loss = yes
		}
		scope:valley = {
			change_title_holder = {
				holder = scope:dai
				change = scope:change
				take_baronies = yes
			}
		}
		resolve_title_and_vassal_change = scope:change
		if = {
			limit = { scope:dai = { is_independent_ruler = no } }
			create_title_and_vassal_change = {
				type = independency
				save_scope_as = change
				add_claim_on_loss = no
			}
			scope:dai = { becomes_independent = { change = scope:change } }
			resolve_title_and_vassal_change = scope:change
		}
		scope:valley = { set_county_rite = rite:ismaili }
		scope:dai = {
			add_gold = 150
			add_character_modifier = {
				modifier = oumma_veil_rock_modifier
				years = 30
			}
		}
	}
}

# scope = souverain. Il se déclare pour l'imam.
oumma_veil_proclaim_effect = {
	set_character_faith = faith:shia
	set_character_rite = rite:ismaili
	capital_county ?= { set_county_rite = rite:ismaili }
	every_vassal = {
		limit = {
			oumma_is_muslim_trigger = yes
			NOT = { faith = faith:shia }
		}
		add_opinion = {
			target = root
			modifier = angry_opinion
			opinion = -30
		}
	}
}
""")
    S.put("common/scripted_triggers/oumma_veil_triggers.txt", """
# scope = souverain chez qui un missionnaire ismaélien peut s'installer. Les tests simples d'abord.
oumma_veil_target_trigger = {
	is_landed = yes
	highest_held_title_tier >= tier_county
	oumma_is_muslim_trigger = yes
	NOT = { rite = rite:ismaili }
	NOT = { rite = rite:nizari }
	is_adult = yes
	is_imprisoned = no
	oumma_story_room_trigger = yes
	# Kairouan a son propre prêcheur (récit du Mahdi).
	NOT = { title:c_kairwan.holder.top_liege ?= this }
	NOT = {
		any_owned_story = {
			OR = {
				story_type = oumma_story_veil
				story_type = oumma_story_dawa
			}
		}
	}
}
""")
    dec = decision(S, "oumma_veil_session_decision", ("Suivre une séance de sagesse", "Attend a Session of Wisdom"),
                   ("Le jeudi soir, une fois les lampes éteintes à l'étage. On entre par la buanderie.", "Thursday evening, once the lamps upstairs are out. One goes in through the laundry."),
                   ("Apprendre, au risque d'être vu", "Learn, at the risk of being seen"), ("Passer par la buanderie", "Go through the Laundry"),
                   S.owns("has_variable = path_listen\nvar:beats >= 1"), S.find() + "trigger_event = { on_action = oumma_veil_session_events }\n", years=2, ai=30,
                   picture="decision_erudition", sort=91)
    dec += decision(S, "oumma_veil_informer_decision", ("Payer des informateurs", "Pay Informers"),
                    ("Un vendeur d'eau entend tout. Un barbier davantage. Il faut seulement se souvenir qu'ils entendent aussi ce que l'on veut leur faire entendre.",
                     "A water seller hears everything. A barber hears more. One need only remember that they also hear what someone wants them to hear."),
                    ("Remonter la toile des missionnaires", "Trace the web of the missionaries"), ("Ouvrir la bourse", "Open the Purse"),
                    S.owns("NOT = { has_variable = path_listen }\nvar:beats >= 1"), S.find() + "trigger_event = { on_action = oumma_veil_informer_events }\n", cost="gold = minor_gold_value", years=2, ai=45,
                    picture="decision_misc", sort=90)
    dec += decision(S, "oumma_veil_proclaim_decision", ("Dire le nom de l'imam", "Speak the Imam's Name"),
                    ("Vendredi, à midi, devant tout le monde. Après cela, on ne pourra plus prétendre qu'on a mal entendu.", "Friday, at noon, before everyone. After that, no one can pretend to have misheard."),
                    ("Rejoindre ouvertement l'imam des Ismaéliens", "Openly join the imam of the Ismailis"), ("Monter en chaire", "Climb the Pulpit"),
                    S.owns("has_variable = path_listen\nhas_variable = sworn"), S.find() + "trigger_event = oumma_veil.0210\n",
                    valid=S.need("web_55", "La toile des missionnaires atteint 55", "The web of the missionaries is at least 55", "var:web >= 55")
                    + "custom_tooltip = {\n\ttext = oumma_veil_not_sunni_tt\n\toumma_is_caliph_trigger = no\n}\n", cost="prestige = 200", years=5, ai=10,
                    ai_mods="ai_value_modifier = { ai_zeal = 0.3 }", picture="decision_major_religion", sort=92)
    S.put("common/decisions/oumma_veil_decisions.txt", "\n" + dec)
    S.texts(
        (KEY, "Le sens caché", "The Hidden Meaning"),
        (KEY + "_desc", "Un homme poli vit chez vous. Il pose des questions auxquelles on repense la nuit. Vous n'êtes pas le premier de la maison à y repenser.",
         "A courteous man is living in your house. He asks questions that come back at night. You are not the first in the house to whom they come back."),
        (NS + "_story_info", "La toile compte ceux qui ont prêté serment à l'imam caché ; elle grandit seule tant que le missionnaire est libre. Le secret dit à quel point tout cela reste invisible. Si vous l'écoutez, un secret à 25 vous met à la merci de vos officiers, et une toile à 55 vous permet de proclamer l'imam. Si vous le chassez, une toile à 75 vous coûtera une vallée, et une toile à 5 clôt l'affaire. Ce récit passe à votre héritier.",
         "The web counts those who have sworn to the hidden imam; it grows by itself as long as the missionary is free. Secrecy tells how invisible all this remains. If you listen to him, secrecy at 25 puts you at the mercy of your officers, and a web at 55 lets you proclaim the imam. If you hunt him, a web at 75 will cost you a valley, and a web at 5 closes the matter. This story passes to your heir."),
        (NS + "_figures_label", "Derrière la porte", "Behind the Door"),
        (NS + "_web_label", "Toile des missionnaires", "Web of the Missionaries"),
        (NS + "_web_label_tt", "Des boutiques, des écoles, des cuisines, et quelques bureaux.", "Shops, schools, kitchens, and a few offices."),
        (NS + "_secret_label", "Secret", "Secrecy"),
        (NS + "_secret_label_tt", "Ce que la ville ne sait pas encore, ou ce que vous ne savez pas encore vous-même.", "What the city does not know yet, or what you do not know yet yourself."),
        (NS + "_start_tt", "Le récit « Le sens caché » commence.", "The story \"The Hidden Meaning\" begins."),
        (NS + "_not_sunni_tt", "Vous n'êtes pas calife vous-même", "You are not a caliph yourself"),
    )
    S.modifiers("common/modifiers/oumma_veil_modifiers.txt", (
        ("oumma_veil_initiate_modifier", "learning_positive", "learning = 2\nintrigue = 2\nstress_gain_mult = 0.1", "Initié", "Initiate",
         "Vous savez maintenant ce que veulent dire les sept versets. Vous ne pouvez le dire à personne.", "You now know what the seven verses mean. You can tell nobody."),
        ("oumma_veil_ears_modifier", "intrigue_positive", "intrigue = 1\nenemy_hostile_scheme_success_chance_max_add = -10", "Des oreilles partout", "Ears Everywhere",
         "Vendeurs d'eau, barbiers, portiers. Ils travaillent pour vous, en principe.", "Water sellers, barbers, doorkeepers. They work for you, in principle."),
        ("oumma_veil_fear_modifier", "intrigue_negative", "stress_gain_mult = 0.2\nmonthly_prestige_gain_mult = -0.1\nenemy_hostile_scheme_success_chance_max_add = 10", "Une cotte sous la robe", "Mail under the Robe",
         "Vous dormez dans une chambre différente chaque nuit, et vous connaissez le prénom du goûteur.", "You sleep in a different room every night, and you know your taster by name."),
        ("oumma_veil_innocent_modifier", "diplomacy_negative", "popular_opinion_add = -10\ndread_baseline_add = 15\nmonthly_piety_gain_mult = -0.1", "Sang innocent", "Innocent Blood",
         "On dénonce son voisin, son créancier, son beau-frère. Quelques-uns étaient même coupables.", "People denounce a neighbor, a creditor, a brother-in-law. A few of them were even guilty."),
        ("oumma_veil_rock_modifier", "martial_positive", "defender_advantage = 15\ngarrison_size = 0.5\nmonthly_piety = 1", "Maître du rocher", "Lord of the Rock",
         "Des citernes, des livres, et un seul chemin pour monter.", "Cisterns, books, and a single path up."),
        ("oumma_veil_vigilant_modifier", "piety_positive", "monthly_piety_gain_mult = 0.15\nclergy_opinion = 10\nmonthly_legitimacy_add = 0.2", "Gardien de la foi commune", "Guardian of the Common Faith",
         "Les chaires racontent encore comment vous avez fermé la dernière porte.", "The pulpits still tell how you closed the last door."),
        ("oumma_veil_tolerant_modifier", "learning_positive", "learning = 1\ndifferent_faith_opinion = 10\nmonthly_piety_gain_mult = -0.05", "Une porte entrouverte", "A Door Ajar",
         "On discute de tout chez vous, à condition de baisser la voix.", "Anything may be discussed in your house, as long as voices are kept low."),
        ("oumma_veil_house_modifier", "piety_positive", "monthly_piety = 0.6\nintrigue = 1", "Maison des serments", "House of Oaths",
         "Votre maison a donné sa main à l'imam, et l'imam s'en souvient.", "Your house gave its hand to the imam, and the imam remembers."),
    ))
    S.put("common/on_action/oumma_veil_on_actions.txt", "\n" + "\n".join((
        block("yearly_global_pulse", "on_actions = { oumma_veil_arrival }\n"),
        # Celui qui a écouté le visiteur du Mahdi le voit s'installer ; d'autres reçoivent un inconnu. Un seul souverain IA à la fois.
        block("oumma_veil_arrival", "trigger = {\n\tcurrent_date >= 875.1.1\n\tNOT = { has_global_variable = oumma_veil_recent }\n}\n" + block("effect", """every_player = {
	limit = { oumma_veil_target_trigger = yes }
	random = {
		chance = 10
		modifier = { factor = 5 has_character_modifier = oumma_mahdi_secret_circle_modifier }
		trigger_event = { id = oumma_veil.0001 days = { 5 300 } }
	}
}
random = {
	chance = 30
	random_independent_ruler = {
		limit = {
			is_ai = yes
			highest_held_title_tier >= tier_duchy
			oumma_veil_target_trigger = yes
		}
		weight = {
			base = 1
			modifier = { add = 10 has_character_modifier = oumma_mahdi_secret_circle_modifier }
			modifier = { add = 3 culture = { has_cultural_pillar = heritage_iranian } }
		}
		trigger_event = { id = oumma_veil.0001 days = { 5 300 } }
	}
}
""")),
        pool("oumma_veil_listen_events", *((100, f"oumma_veil.{n:04d}") for n in (30, 31, 32, 33, 34, 35, 36, 37, 38))),
        pool("oumma_veil_session_events", *((100, f"oumma_veil.{n:04d}") for n in (40, 41, 42))),
        pool("oumma_veil_hunt_events", *((100, f"oumma_veil.{n:04d}") for n in (110, 111, 112, 113, 114, 115, 116)), *((200, f"oumma_veil.{n:04d}") for n in (120, 121, 122))),
        pool("oumma_veil_informer_events", *((100, f"oumma_veil.{n:04d}") for n in (130, 131, 132))),
    )))


def opening():
    ev = S.ev

    def start(p):
        return f"oumma_veil_start_effect = {{ PATH = {p} }}\n"

    ev(1, ("Le médecin est resté", "The Physician Stayed"),
       ("Il devait repartir après la fièvre de mon intendant. Il y a eu ensuite la dent du cuisinier, les yeux de la nourrice, et maintenant il a sa chambre, sa place à table et un petit cercle d'habitués. Il ne prêche pas. Il demande. Pourquoi sept jours ? Pourquoi la prière a-t-elle un dehors et un dedans ? Ce matin, mon palefrenier m'a demandé, à moi, pourquoi sept jours. Mon chapelain dit que ces gens envoient toujours un médecin d'abord.",
        "He was to leave once my steward's fever had passed. Then there was the cook's tooth, the nurse's eyes, and now he has a room, a place at table and a small circle of regulars. He does not preach. He asks. Why seven days? Why does prayer have an outside and an inside? This morning my groom asked me, of all people, why seven days. My chaplain says that they always send a physician first."),
       [
           opt("Le faire asseoir en face de moi, seul. Et lui demander pourquoi.", "Seat him across from me, alone. And ask him why.", start("listen") + stress(zealous="medium", cynical="-minor"), 30, "ai_value_modifier = { ai_zeal = -0.4 }"),
           opt("Qu'il reste. Et que quelqu'un note qui lui parle.", "Let him stay. And let someone write down who speaks to him.", start("hunt") + stress(deceitful="-minor"), 45),
           opt("Son maître paie sûrement pour qu'on le laisse en paix. Combien ?", "His master must pay to have him left in peace. How much?", start("sell") + "add_gold = medium_gold_value\n" + stress(honest="medium", greedy="-minor"), 20, "ai_value_modifier = { ai_greed = 0.4 }"),
           opt("Lui offrir une mule, aujourd'hui même.", "Offer him a mule, this very day.", "add_piety = medium_piety_gain\n", 30),
       ], left=("root", "thinking"), theme="secret", bg="feast", trigger="oumma_veil_target_trigger = yes\n",
       variants=(("has_character_modifier = oumma_mahdi_secret_circle_modifier",
                  "Je n'ai rien juré. J'ai seulement continué d'écouter, comme on laisse une porte entrouverte pour l'air. Cela fait des mois. Le visiteur a maintenant sa chambre, sa place à table et un petit cercle d'habitués, et j'ai remarqué que mon intendant, le cuisinier et la nourrice ne se saluent plus de la même manière. Ce matin, mon palefrenier m'a demandé, à moi, pourquoi il y a sept jours. Je connaissais la réponse. C'est cela qui m'a fait peur.",
                  "I swore nothing. I only went on listening, the way one leaves a door ajar for the air. It has been months. The visitor now has a room, a place at table and a small circle of regulars, and I have noticed that my steward, the cook and the nurse no longer greet one another in the same way. This morning my groom asked me, of all people, why there are seven days. I knew the answer. That is what frightened me."),))

    ev(90, ("Le troisième tiroir", "The Third Drawer"),
       ("Le défunt avait un bureau à trois tiroirs, et j'ai trouvé la clé du troisième dans la doublure de sa ceinture. Il y avait des lettres sans signature, une liste de prénoms, et une page où quelqu'un avait écrit sept fois la même question. Pendant que je lisais, on a frappé. C'était cet homme poli, le médecin. Il m'a présenté ses condoléances. Il regardait le tiroir.",
        "The departed owned a desk with three drawers, and I found the key to the third in the lining of a belt. There were unsigned letters, a list of first names, and a page on which someone had written the same question seven times. While I was reading, there was a knock. It was that courteous man, the physician. He offered me his condolences. He was looking at the drawer."),
       [
           opt("« Asseyez-vous. Quelle est la réponse ? »", "\"Sit down. What is the answer?\"", "hidden_effect = {\n\tscope:story = {\n\t\tset_variable = { name = path_listen value = yes }\n\t\tset_variable = { name = beats value = 1 }\n\t}\n}\n" + C(15), 35),
           opt("Refermer le tiroir. Faire suivre cet homme.", "Close the drawer. Have that man followed.", "hidden_effect = {\n\tscope:story = {\n\t\tremove_variable = path_listen\n\t\tset_variable = { name = beats value = 1 }\n\t}\n}\n" + C(-20), 50),
           opt("Tout brûler, le bureau compris.", "Burn everything, desk included.", STRESS("medium") + "add_piety = medium_piety_gain\n" + END, 15),
       ], left=("root", "paranoia"), right=("scope:dai", "personality_rational"), theme="secret", bg="study", trigger=S.owns(), immediate=S.find() + DAI)


def listen():
    ev = S.ev
    ev(10, ("La question et la noix", "The Question and the Walnut"),
       ("[dai.GetFirstName|U] a posé une noix sur la table. « Voici la loi, a-t-il dit. Dure, exacte, la même pour tous. Des peuples entiers ont vécu en la tenant dans la main. » Il l'a cassée. « Et voici pourquoi on l'a mise là. » Il m'a offert un cerneau. J'ai cherché ce qui clochait. La coquille, sur la table, avait l'air tout à coup d'une chose abandonnée. « Il ne faut jamais jeter la coquille, a-t-il dit doucement. C'est l'erreur des impatients. »",
        "[dai.GetFirstName|U] set a walnut on the table. \"Here is the law,\" he said. \"Hard, exact, the same for all. Whole peoples have lived holding it in their hand.\" He cracked it. \"And here is why it was put there.\" He offered me a piece. I looked for what was wrong with this. On the table, the shell suddenly looked like something abandoned. \"One must never throw away the shell,\" he said gently. \"That is the mistake of the impatient.\""),
       [
           opt("Manger la noix.", "Eat the walnut.", W(5) + XP("learning", 1000) + stress(zealous="minor", cynical="-minor"), 45),
           opt("Et qui vous a appris à casser les noix ?", "And who taught you to crack walnuts?",
               S.duel(10, "b", "learning", "scope:dai", ("« Un homme qui n'a pas de nom sur les routes. » C'est déjà beaucoup", "\"A man who has no name on the roads.\" That is already a great deal", W(5) + C(-5) + flag("knows_chain")),
                      ("« Vous poserez cette question au bon moment », et il parle du temps", "\"You will ask that question at the right time,\" and he speaks of the weather", W(5))), 45),
           opt("Garder la coquille.", "Keep the shell.", C(10) + "add_piety = medium_piety_gain\n", 30),
       ], left=("root", "interested"), right=("scope:dai", "personality_rational"), theme="learning", bg="study", trigger=GT + LISTEN,
       immediate=S.join("dai", 46, "education_learning_4", faith="faith:shia", rite="rite:ismaili"))
    ev(20, ("La main sur le cœur", "A Hand on the Heart"),
       ("Pas de lampe, cette fois. Il parle depuis le coin le plus sombre, et sa voix a changé ; elle est plus jeune. L'imam est vivant. Il a une maison, des enfants, un rhume parfois. Il attend. Celui qui prête serment donne sa main, sa langue et trois pièces. Celui qui rompt le serment, dit la formule, ira à pied à La Mecque trente fois, et ses femmes seront libres. « Je préfère vous prévenir, ajoute [dai.GetFirstName]. Beaucoup trouvent la formule un peu longue. »",
        "No lamp, this time. He speaks from the darkest corner, and his voice has changed; it is younger. The imam is alive. He has a house, children, a cold now and then. He is waiting. Whoever swears the oath gives a hand, a tongue and three coins. Whoever breaks it, says the formula, shall walk to Mecca thirty times, and his wives shall be free. \"I would rather warn you,\" adds [dai.GetFirstName]. \"Many find the formula rather long.\""),
       [
           opt("Donner la main, la langue et les trois pièces.", "Give the hand, the tongue and the three coins.", OATH + W(15) + C(-10) + cmod("oumma_veil_initiate_modifier", 20) + stress(zealous="major", honest="medium", cynical="-medium"), 45),
           opt("Donner les trois pièces. Pour le reste, attendre.", "Give the three coins. As for the rest, wait.", W(5) + C(5) + cmod("oumma_veil_tolerant_modifier", 15), 45),
           opt("Rallumer la lampe.", "Light the lamp again.", W(-15) + C(-10) + like("dai", "disappointed", -20) + "add_piety = medium_piety_gain\n", 20),
       ], left=("root", "fear"), right=("scope:dai", "preaching_no_book"), theme="secret", bg="corridor_night", trigger=GT + LISTEN + alive("dai"),
       immediate=DAI + "hidden_effect = { scope:story = { set_variable = { name = asked_oath value = yes } } }\n")

    ev(30, ("Ce que voient les genoux", "What the Knees Reveal"),
       ("Mon chapelain prie derrière moi depuis neuf ans. Il connaît mon dos mieux que mes médecins. Ce matin, après la prière, il est resté assis. « Vous avez fait une pause, a-t-il dit. Là où nous n'en faisons pas. » Il regardait ses mains. « Je suis peut-être fatigué », a-t-il ajouté, et j'ai compris qu'il me laissait une porte, une petite, et qu'il ne la tiendrait pas longtemps ouverte.",
        "My chaplain has prayed behind me for nine years. He knows my back better than my physicians do. This morning, after the prayer, he remained seated. \"You paused,\" he said. \"In a place where we do not.\" He was looking at his hands. \"Perhaps I am tired,\" he added, and I understood that he was leaving me a door, a small one, and that he would not hold it open for long."),
       [
           opt("Vous êtes fatigué, en effet. Prenez un mois de repos.", "You are tired, indeed. Take a month of rest.", C(-5) + pay("minor") + ulema(-5), 45, "", can_pay("minor")),
           opt("Prier devant lui demain, sans la moindre pause.", "Pray before him tomorrow, without the slightest pause.",
               S.duel(30, "b", "intrigue", "average_skill_rating", ("Il soupire de soulagement", "He sighs with relief", C(15)), ("Vous oubliez où était la pause", "You forget where the pause was", C(-15) + STRESS("medium"))) + stress(honest="medium", deceitful="-minor"), 45),
           opt("Lui dire la vérité, à lui seul.", "Tell him the truth, him and nobody else.",
               S.chances(30, "c", (55, "", "Il pleure, et il se taira", "He weeps, and he will keep silent", C(5) + W(5) + STRESS("major", "loss")), (45, "", "Il pleure, et il parlera", "He weeps, and he will talk", C(-30) + ulema(-10))) + stress(honest="-major"), 15),
       ], left=("root", "prayer"), theme="faith", bg="temple", trigger=GT + LISTEN, once=True)

    ev(31, ("Trois pièces et un tiers", "Three Coins and a Third"),
       ("Le percepteur de l'imam est un grand garçon timide. Trois pièces et un tiers par tête, chaque année ; il a apporté une petite scie pour le tiers. Il coche les noms sur un os. Je me suis penché, sans avoir l'air. Le chef des archives. Deux de mes pages. La femme du juge. Mon propre nom n'y est pas : il y a un petit dessin d'oiseau, à la place, et quelqu'un s'est donné du mal pour la queue.",
        "The imam's collector is a tall, shy boy. Three coins and a third per head, every year; he has brought a small saw for the third. He ticks off the names on a bone. I leaned over, casually. The head of the archives. Two of my pages. The judge's wife. My own name is not there: in its place is a little drawing of a bird, and someone took pains over the tail."),
       [
           opt("Payer pour les pages, qui sont pauvres.", "Pay for the pages, who are poor.", pay("minor") + W(15) + stress(generous="-minor"), 45, "", can_pay("minor")),
           opt("Retenir la liste.", "Memorize the list.", S.duel(31, "b", "learning", "decent_skill_rating", ("Onze noms, dans l'ordre", "Eleven names, in order", flag("knows_list") + XP("intrigue", 750)), ("Vous ne revoyez que l'oiseau", "You can only remember the bird", STRESS("minor"))), 45),
           opt("Un os, cela se perd. Brûlez-le, et apprenez par cœur.", "A bone gets lost. Burn it, and learn it by heart.", C(15) + W(-5), 35),
       ], left=("root", "interested"), theme="stewardship", bg="corridor_night", trigger=GT + LISTEN, once=True)

    ev(32, ("L'autre côté du lit", "The Other Side of the Bed"),
       ("Je parle en dormant. Je l'ai appris ce matin, au ton d'une question : « Qui est-ce, le Septième ? » Il y avait du miel, du pain, une lumière très ordinaire. Nous nous sommes regardés. En vingt ans de négociations, je n'ai jamais eu en face de moi quelqu'un d'aussi difficile à tromper, ni d'aussi peu intéressé par la théologie.",
        "I talk in my sleep. I learned it this morning, from the tone of a question. \"Who is the Seventh?\" There was honey, bread, a very ordinary light. We looked at each other. In twenty years of negotiations I have never faced anyone so hard to deceive, or so little interested in theology."),
       [
           opt("Tout raconter.", "Tell everything.", C(5) + W(5) + STRESS("major", "loss") + "primary_spouse ?= { add_opinion = { target = root modifier = trust_opinion opinion = 30 } }\n" + stress(honest="-medium", paranoid="medium"), 50),
           opt("Un cheval. C'est un cheval.", "A horse. It is a horse.", C(-10) + "primary_spouse ?= { add_opinion = { target = root modifier = suspicion_opinion opinion = -20 } }\n" + stress(honest="medium"), 30),
           opt("Dormir seul, désormais.", "Sleep alone, from now on.", C(10) + STRESS("medium") + "primary_spouse ?= { add_opinion = { target = root modifier = disappointed_opinion opinion = -30 } }\n", 25),
       ], left=("root", "worry"), right=("scope:partner", "eyeroll"), theme="family", bg="bedchamber", trigger=GT + LISTEN + "exists = primary_spouse\n", immediate="primary_spouse ?= { save_scope_as = partner }\n", once=True)

    ev(33, ("Une épaule contre la mienne", "A Shoulder against Mine"),
       ("Dans le noir, à la séance du jeudi, une épaule s'est appuyée contre la mienne. J'ai reconnu l'odeur : cuir, girofle, encre. [convert.GetFirstName|U], de ma propre chancellerie, qui m'apporte mes lettres chaque matin et n'a jamais levé les yeux au-dessus de mon menton. Aucun de nous deux n'a bougé. À la fin, il m'a cédé le passage, puis il s'est ravisé, et il est sorti le premier, parce qu'ici c'est l'ancienneté qui compte.",
        "In the dark, at the Thursday session, a shoulder leaned against mine. I recognized the smell: leather, cloves, ink. [convert.GetFirstName|U], from my own chancery, who brings me my letters every morning and has never raised his eyes above my chin. Neither of us moved. At the end he stood aside to let me pass, then thought better of it, and went out first, because in here it is seniority that counts."),
       [
           opt("Demain matin, lever les yeux ensemble.", "Tomorrow morning, look each other in the eye.", W(15) + C(-5) + like("convert", "trust", 50) + flag("friend_inside") + stress(arrogant="medium", humble="-minor"), 50),
           opt("Lui confier désormais les lettres qui ne doivent pas être lues.", "Entrust him, from now on, with the letters that must not be read.", C(20) + like("convert", "grateful", 30) + flag("friend_inside"), 45),
           opt("L'envoyer gouverner quelque chose, très loin.", "Send him to govern something, very far away.", C(10) + W(-5) + "scope:convert ?= { move_to_pool = yes }\n", 20),
       ], left=("root", "shock"), right=("scope:convert", "obsequious_bow"), theme="secret", bg="corridor_night", trigger=GT + LISTEN + hasnt("convert"),
       immediate=S.join("convert", 31, "education_intrigue_3"), once=True)

    ev(34, ("Les officiers ont soif", "The Officers Are Thirsty"),
       ("[officer.GetFirstName|U] commande ma garde. C'est un homme simple, il le dit lui-même, un peu trop souvent. Il a acheté ses chevaux à crédit et sa piété au comptant. Hier, au milieu d'une revue, il m'a demandé si je boirais bientôt avec eux, comme avant. « Les hommes parlent, Altesse. Ils disent que vous dînez avec des gens qui ne dînent avec personne. » Il souriait. Ses dents sont très régulières.",
        "[officer.GetFirstName|U] commands my guard. He is a simple man; he says so himself, a little too often. He bought his horses on credit and his piety in cash. Yesterday, in the middle of a review, he asked me whether I would soon be drinking with them, as before. \"The men talk, my lord. They say that you dine with people who dine with nobody.\" He was smiling. His teeth are very even."),
       [
           opt("Ce soir. Et c'est moi qui verse.", "Tonight. And I am pouring.", pay("minor") + C(15) + like("officer", "pleased", 20) + stress(temperate="medium", gregarious="-minor"), 50, "", can_pay("minor")),
           opt("Lui donner un fief, loin de la capitale.", "Give him an estate, far from the capital.", pay("medium") + C(20) + flag("officer_bought"), 35, poor("medium"), can_pay("medium")),
           opt("Je dîne avec qui je veux.", "I dine with whom I please.", C(-20) + "add_prestige = medium_prestige_gain\n" + like("officer", "insult", -30) + stress(arrogant="-minor"), 25),
       ], left=("root", "worry"), right=("scope:officer", "personality_dishonorable"), theme="martial", bg="courtyard", trigger=GT + LISTEN + hasnt("officer"),
       immediate=S.join("officer", 39, "education_martial_3"), once=True)

    ev(35, ("Le poète a trouvé une rime", "The Poet Found a Rhyme"),
       ("Le poète n'est pas des nôtres ; il a seulement de l'oreille. Hier, au dîner, il a improvisé sur « le soleil qui se lèvera à l'ouest », et la moitié de la table a baissé les yeux en même temps. L'autre moitié l'a remarqué. Il était enchanté de son effet. Il a demandé s'il pouvait le refaire vendredi, avec un tambour.",
        "The poet is not one of ours; he simply has an ear. Yesterday at dinner he improvised on \"the sun that will rise in the west\", and half the table lowered their eyes at the same moment. The other half noticed. He was delighted with the effect. He asked whether he could do it again on Friday, with a drum."),
       [
           opt("Lui commander un éloge de Bagdad. Long.", "Commission a eulogy of Baghdad from him. A long one.", pay("minor") + C(15), 50, "", can_pay("minor")),
           opt("Rire plus fort que tout le monde.", "Laugh louder than everyone.", S.duel(35, "b", "diplomacy", "average_skill_rating", ("La table rit, moitié après moitié", "The table laughs, one half after the other", C(10)), ("Vous êtes seul à rire, assez longtemps", "You laugh alone, for quite some time", C(-15))), 40),
           opt("Vendredi, avec un tambour.", "Friday, with a drum.", W(15) + C(-20) + stress(brave="-medium", craven="major"), 15),
       ], left=("root", "shock"), theme="party", bg="feast", trigger=GT + LISTEN, once=True)

    ev(36, ("Un village sans serrures", "A Village without Locks"),
       ("[dai.GetFirstName|U] m'a emmené voir. Le village a mis en commun ses ânes, son four, ses bijoux de noces. Personne ne ferme sa porte. Une vieille m'a montré son lopin, qui est à tout le monde, avec plus de fierté que mes barons leurs châteaux. « Et l'impôt ? » ai-je demandé au bout d'un moment. Ils se sont regardés avec bienveillance, comme on regarde un enfant qui a posé une question d'un autre âge.",
        "[dai.GetFirstName|U] took me to see it. The village has pooled its donkeys, its oven, its wedding jewels. Nobody locks a door. An old woman showed me her plot, which belongs to everyone, with more pride than my barons show me their castles. \"And the taxes?\" I asked after a while. They looked at one another kindly, the way one looks at a child who has asked a question from another age."),
       [
           opt("Les laisser essayer.", "Let them try.", W(15) + prosper(1) + pay("minor") + stress(generous="-medium", greedy="medium"), 40, "", can_pay("minor")),
           opt("L'impôt, avec bienveillance.", "The taxes, kindly.", "add_gold = medium_gold_value\n" + W(-10) + stress(greedy="-minor", compassionate="minor"), 45),
           opt("Demander à la vieille ce qu'elle ferait d'un royaume.", "Ask the old woman what she would do with a kingdom.", W(5) + XP("stewardship", 1000) + STRESS("minor", "loss"), 35),
       ], left=("root", "disbelief"), right=("scope:dai", "personality_compassionate"), theme="stewardship", bg="village", trigger=GT + LISTEN + alive("dai"), immediate=DAI, once=True)

    ev(37, ("Une lettre de l'imam", "A Letter from the Imam"),
       ("Elle est arrivée dans la semelle d'un cordonnier. Le papier est fin, l'écriture très belle, et il n'y a pas de signature, seulement un parfum. On m'appelle « notre œil et notre main ». On me demande des nouvelles de ma santé, puis du nombre de mes chevaux, puis de l'état du gué. J'ai relu deux fois la partie sur ma santé. Elle est beaucoup plus courte.",
        "It arrived in a cobbler's sole. The paper is fine, the handwriting very beautiful, and there is no signature, only a perfume. I am called \"our eye and our hand\". I am asked for news of my health, then of the number of my horses, then of the state of the ford. I read the part about my health twice. It is much the shorter one."),
       [
           opt("Répondre à tout.", "Answer everything.", W(15) + C(-10) + "title:d_shiite.holder ?= { add_opinion = { target = root modifier = pleased_opinion opinion = 50 } }\nadd_gold = medium_gold_value\n", 40),
           opt("Donner de bonnes nouvelles de ma santé.", "Give good news of my health.", C(10) + "add_prestige = minor_prestige_gain\n" + stress(stubborn="-minor"), 50),
           opt("Multiplier les chevaux par trois.", "Multiply the horses by three.", W(5) + S.duel(37, "c", "intrigue", "average_skill_rating", ("On vous croit, et on vous respecte davantage", "They believe you, and respect you more", "add_prestige = major_prestige_gain\n"), ("On connaissait déjà le nombre exact", "They already knew the exact number", W(-10) + STRESS("medium"))), 25),
       ], left=("root", "reading"), theme="diplomacy", bg="study", trigger=GT + LISTEN + has("sworn") + "exists = title:d_shiite.holder\n", once=True)

    ev(38, ("Le prix d'un mort", "The Price of a Dead Man"),
       ("Le vieux missionnaire est mort dans ma prison, il y a des années, du temps où je faisais encore arrêter ces gens. Je l'avais oublié. [dai.GetFirstName|U], non. « L'imam ne réclame pas de vengeance, dit-il. Seulement le prix du sang : cent pièces pour chaque année qu'il aurait dû vivre. » Il a fait le calcul. Il est honnête : il a retenu la moyenne des hommes de sa famille, qui toussent.",
        "The old missionary died in my prison years ago, back when I still had such people arrested. I had forgotten him. [dai.GetFirstName|U] had not. \"The imam does not demand vengeance,\" he says. \"Only the blood price: a hundred coins for every year he should have lived.\" He has done the sum. He is honest: he used the average for the men of that family, who are prone to coughing."),
       [
           opt("Payer, et demander où est la tombe.", "Pay, and ask where the grave is.", pay("medium") + W(10) + STRESS("medium", "loss") + "add_piety = medium_piety_gain\n" + stress(just="-medium"), 40, poor("medium"), can_pay("medium")),
           opt("Payer moins. Je tousse aussi.", "Pay less. I cough too.", pay("minor") + W(5) + S.duel(38, "b", "stewardship", "average_skill_rating", ("Il rit, et baisse la somme", "He laughs, and lowers the sum", "add_prestige = minor_prestige_gain\n"), ("Il ne rit pas", "He does not laugh", W(-10))), 40, "", can_pay("minor")),
           opt("Il est mort en prison. On ne paie pas les prisons.", "He died in prison. One does not pay for prisons.", W(-20) + C(-5) + stress(just="medium", callous="-minor"), 20),
       ], left=("root", "shame"), right=("scope:dai", "personality_honorable"), theme="prison", bg="study", trigger=GT + LISTEN + alive("dai"), immediate=DAI, once=True)

    # Séances ------------------------------------------------------------------------------
    ev(40, ("Le nombre sept", "The Number Seven"),
       ("Sept cieux, sept jours, sept orifices au visage de l'homme. Sept prophètes qui parlent, et derrière chacun un silencieux, qui comprend. Le lampiste compte sur ses doigts et tombe juste chaque fois ; il en est bouleversé. Moi, je me demande où sont passés les dix doigts.",
        "Seven heavens, seven days, seven openings in a human face. Seven prophets who speak, and behind each a silent one, who understands. The lamplighter counts on his fingers and comes out right every time; he is overwhelmed. I find myself wondering what became of the ten fingers."),
       [
           opt("Compter avec lui.", "Count along with him.", W(5) + XP("learning", 1000) + stress(cynical="medium"), 45),
           opt("Poser la question des doigts.", "Ask the question about the fingers.",
               S.duel(40, "b", "learning", "average_skill_rating", ("Il existe une réponse, et elle est splendide", "There is an answer, and it is splendid", W(10) + XP("learning", 1500)), ("On vous répond que vous n'êtes pas prêt", "You are told that you are not ready", STRESS("minor"))), 45),
           opt("Partir avant la collation.", "Leave before the refreshments.", C(10), 20),
       ], left=("root", "thinking"), theme="learning", bg="corridor_night", trigger=GT)
    ev(41, ("L'étoile ne s'est pas levée", "The Star Did Not Rise"),
       ("Le maître avait annoncé une conjonction pour cette nuit, et avec elle une grande chose. Nous sommes montés sur le toit, à trente, avec des couvertures. Nous avons vu passer deux chats, un nuage et la patrouille. À l'aube, [dai.GetFirstName] a roulé sa carte. « Certaines choses arrivent sans se montrer », a-t-il dit. Un foulon a demandé si cela comptait aussi pour les dettes.",
        "The master had announced a conjunction for tonight, and with it a great event. Thirty of us climbed up to the roof with blankets. We saw two cats go by, a cloud, and the watch. At dawn, [dai.GetFirstName] rolled up his chart. \"Some things happen without showing themselves,\" he said. A fuller asked whether that also applied to debts."),
       [
           opt("Dire que j'ai vu quelque chose.", "Say that I saw something.", W(15) + stress(honest="major", deceitful="-minor"), 30),
           opt("Offrir de la soupe chaude aux trente.", "Offer hot soup to all thirty.", W(10) + C(-5) + stress(compassionate="-minor"), 45),
           opt("Rouler ma couverture.", "Roll up my blanket.", W(-5) + C(5) + XP("learning", 500), 30),
       ], left=("root", "boredom"), right=("scope:dai", "shame"), theme="faith", bg="terrain", trigger=GT + alive("dai"), immediate=DAI)
    ev(42, ("La buanderie", "The Laundry"),
       ("J'avais le capuchon baissé et un paquet de draps sous le bras. La blanchisseuse m'a barré le passage. Elle a regardé les draps, puis mes bagues. « Les draps propres vont dans l'autre sens », a-t-elle dit. Puis elle a pris le paquet, elle m'a rendu un panier de linge sale, et elle est retournée à sa cuve. Je ne sais pas si elle est des nôtres. Je ne sais pas si je dois être content de ne pas le savoir.",
        "I had my hood down and a bundle of sheets under my arm. The laundress blocked my way. She looked at the sheets, then at my rings. \"Clean sheets go the other way,\" she said. Then she took the bundle, handed me a basket of dirty linen, and went back to her tub. I do not know whether she is one of ours. I do not know whether I should be pleased not to know."),
       [
           opt("Porter le panier jusqu'au bout.", "Carry the basket all the way.", C(15) + W(5) + stress(arrogant="medium", humble="-minor"), 50),
           opt("Ôter mes bagues, dorénavant.", "Take off my rings, from now on.", C(10) + XP("intrigue", 750), 45),
           opt("Lui en donner une.", "Give her one of them.", pay("minor") + C(5) + W(10), 30, "", can_pay("minor")),
       ], left=("root", "shame"), theme="intrigue", bg="corridor_night", trigger=GT)


def banquet():
    ev = S.ev
    ev(200, ("Le banquet des officiers", "The Officers' Banquet"),
       ("Ils m'invitent demain. Tous, avec [officer.GetFirstName] à leur tête : du mouton, des musiciens, de vieux souvenirs de campagne. C'est [convert.GetFirstName] qui m'a appris le reste, ce soir, en pliant mes lettres. Au troisième plat, quelqu'un dira : « Notre maître a renié sa foi. » Les autres se lèveront. Ils ont déjà choisi qui s'assiéra à ma place. On raconte que la même chose est arrivée à Nasr, à Bukhara. Il y avait aussi du mouton.",
        "They have invited me for tomorrow. All of them, with [officer.GetFirstName] at their head: mutton, musicians, old memories of campaigns. It was [convert.GetFirstName] who told me the rest this evening, while folding my letters. At the third course, someone will say: \"Our master has renounced his faith.\" The others will rise. They have already chosen who will sit in my place. They say that the same thing happened to Nasr, in Bukhara. There was mutton there too."),
       [
           opt("Y aller. Avec un sac.", "Go. And bring a sack.", "trigger_event = { id = oumma_veil.0201 days = 2 }\n" + stress(brave="-minor", craven="major"), 40, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Remettre l'anneau à mon héritier avant le troisième plat.", "Hand the ring to my heir before the third course.", "trigger_event = { id = oumma_veil.0202 days = 2 }\n" + stress(ambitious="major", content="-medium"), 25, "", "player_heir ?= {\n\tis_adult = yes\n\tis_alive = yes\n}\n"),
           opt("Abjurer ce soir, dans la grande mosquée, à voix haute.", "Recant tonight, in the great mosque, out loud.", UNSWEAR + W(-30) + "hidden_effect = {\n\tscope:story = {\n\t\tremove_variable = sworn\n\t\tset_variable = { name = secret value = 60 }\n\t}\n}\nadd_prestige = major_prestige_loss\nadd_piety = medium_piety_gain\n" + legit("medium_legitimacy_loss") + ulema(15) + stress(honest="medium", stubborn="major"), 45),
       ], left=("root", "fear"), right=("scope:convert", "worry"), low=("scope:officer", "scheme"), theme="murder_scheme", bg="study", trigger=GT + alive("officer") + alive("convert"), immediate=OFF + CL,
       variants=(("current_date < 943.1.1",
                  "Ils m'invitent demain. Tous, avec [officer.GetFirstName] à leur tête : du mouton, des musiciens, de vieux souvenirs de campagne. C'est [convert.GetFirstName] qui m'a appris le reste, ce soir, en pliant mes lettres. Au troisième plat, quelqu'un dira : « Notre maître a renié sa foi. » Les autres se lèveront. Ils ont déjà choisi qui s'assiéra à ma place, et le vin est commandé. Il a fallu, je suppose, que quelqu'un goûte le vin. Ils y ont pensé depuis longtemps.",
                  "They have invited me for tomorrow. All of them, with [officer.GetFirstName] at their head: mutton, musicians, old memories of campaigns. It was [convert.GetFirstName] who told me the rest this evening, while folding my letters. At the third course, someone will say: \"Our master has renounced his faith.\" The others will rise. They have already chosen who will sit in my place, and the wine has been ordered. Someone, I suppose, had to taste the wine. They have been thinking about this for a long time."),))
    ev(201, ("Le sac", "The Sack"),
       ("Je suis arrivé en retard, et de bonne humeur. J'ai complimenté le mouton. Au troisième plat, un silence s'est fait, que j'avais répété toute la nuit. Avant que [officer.GetFirstName] ouvre la bouche, j'ai fait signe à mes hommes de lui remettre son cadeau. Le sac est au milieu de la nappe, maintenant, entre les grenades et le sel. Il ne lui est pas encore destiné. Cela dépend des dix prochaines respirations.",
        "I arrived late, and in good spirits. I praised the mutton. At the third course there came a silence that I had been rehearsing all night. Before [officer.GetFirstName] could open his mouth, I signaled to my men to give him his present. The sack is in the middle of the tablecloth now, between the pomegranates and the salt. It is not meant for him yet. That depends on the next ten breaths."),
       [
           opt("Sa tête dedans, sous leurs yeux.", "His head in it, before their eyes.", die("officer", "death_execution") + "add_dread = massive_dread_gain\n" + C(30) + legit("minor_legitimacy_loss") + stress(compassionate="major", sadistic="-medium", callous="-minor"), 40),
           opt("Du pain et le sel de ma table. Et leurs vingt noms, écrits par moi.", "Bread and the salt of my table. And their twenty names, in my own hand.",
               S.duel(201, "b", "intrigue", "scope:officer", ("Vingt hommes mangent du pain en silence", "Twenty men eat bread in silence", C(35) + "add_prestige = major_prestige_gain\n" + like("officer", "scared", 30)),
                      ("L'un d'eux ne savait pas lire, et tire son épée", "One of them could not read, and draws a sword", C(10) + "increase_wounds_no_death_effect = { REASON = fight }\n" + die("officer", "death_fight"))), 45),
           opt("Rien. Il est vide. J'ai voulu voir leurs visages.", "Nothing. It is empty. I wanted to see their faces.", C(5) + W(10) + "add_prestige = medium_prestige_gain\n" + stress(eccentric="-medium", paranoid="medium"), 15),
       ], left=("root", "personality_callous"), right=("scope:officer", "fear"), theme="murder_scheme", bg="feast", trigger=GT + alive("officer"), immediate=OFF)
    ev(202, ("L'anneau avant le dessert", "The Ring before the Fruit"),
       ("J'ai tout dit à [heir.GetFirstName], debout, dans le vestiaire, pendant que les musiciens s'accordaient. La main sur le cœur, les trois pièces, le nom de mes amis. [heir.GetFirstName|U] a écouté sans m'interrompre, ce qui n'était jamais arrivé. « Donne-moi l'anneau, et je sauverai ta vie, a dit mon enfant à la fin. Je ne sauverai pas la leur. » De l'autre côté du rideau, on apportait le deuxième plat.",
        "I told [heir.GetFirstName] everything, standing up, in the cloakroom, while the musicians were tuning. The hand on the heart, the three coins, the names of my friends. [heir.GetFirstName|U] listened without interrupting me, which had never happened before. \"Give me the ring, and I will save your life,\" said my child at last. \"I will not save theirs.\" On the other side of the curtain, they were bringing in the second course."),
       [
           opt("Donner l'anneau.", "Give up the ring.", W(-60) + die("dai", "death_execution") + "scope:heir ?= { add_character_modifier = { modifier = oumma_veil_vigilant_modifier years = 20 } }\n" + S.tip("abdicate", "Vous abdiquez. Votre héritier règne, et fait tuer le missionnaire.", "You abdicate. Your heir reigns, and has the missionary killed.", "scope:story = { end_story = yes }\ndepose = yes\n"), 50),
           opt("Garder l'anneau, et y aller.", "Keep the ring, and go in.", C(-5) + "trigger_event = oumma_veil.0201\n" + "scope:heir ?= { add_opinion = { target = root modifier = disappointed_opinion opinion = -40 } }\n", 40),
       ], left=("root", "shame"), right=("scope:heir", "personality_rational"), theme="family", bg="corridor_night", trigger=GT + "player_heir ?= { is_alive = yes }\n", immediate=DAI + OFF + "player_heir ?= { save_scope_as = heir }\n")
    ev(210, ("Le vendredi", "Friday"),
       ("Le prédicateur a refusé ; je monte donc moi-même. Quatorze marches. D'en haut, je vois ceux qui savent, dispersés dans la foule comme des clous dans une planche, et tous les autres, qui attendent le nom habituel. J'ai la feuille dans la manche. Je n'en aurai pas besoin. Il n'y a qu'un nom à changer.",
        "The preacher refused, so I am climbing up myself. Fourteen steps. From above I can see those who know, scattered through the crowd like nails in a plank, and all the others, who are waiting for the usual name. I have the sheet up my sleeve. I will not need it. There is only one name to change."),
       [
           opt("Dire le nom de l'imam.", "Speak the name of the imam.", S.tip("proclaim", "Vous devenez ismaélien au grand jour, et votre capitale vous suit. Vos vassaux d'une autre branche de l'islam s'en indignent.", "You openly become Ismaili, and your capital follows. Vassals from another branch of Islam are outraged.", "oumma_veil_proclaim_effect = yes\n")
               + housemod("oumma_veil_house_modifier", 100) + "add_piety = massive_piety_gain\ntitle:d_shiite.holder ?= { add_opinion = { target = root modifier = grateful_opinion opinion = 80 } }\n" + stress(brave="-major", craven="major"), 70),
           opt("Dire l'ancien nom, et redescendre.", "Speak the old name, and climb back down.", W(-20) + C(5) + STRESS("major") + like("dai", "disappointed", -50), 25),
           opt("Ne dire aucun nom.", "Speak no name at all.", W(5) + C(-30) + legit("medium_legitimacy_loss") + "add_prestige = medium_prestige_loss\n", 10),
       ], left=("root", "preaching_no_book"), right=("scope:dai", "prayer"), theme="faith", bg="temple_mosque", trigger=GT + LISTEN + "oumma_is_caliph_trigger = no\n", immediate=DAI)
    ev(211, ("La lampe allumée", "The Lamp Is Lit"),
       ("On entre maintenant par la grande porte. Les séances ont lieu à midi, avec des coussins, et la moitié de la ville y assiste pour être vue. Le lampiste est venu m'en parler. Il est heureux, bien sûr. Il compte toujours juste. Seulement, il m'a demandé s'il pourrait y avoir encore, de temps en temps, une séance dans le noir.",
        "People come in through the main gate now. The sessions are held at noon, with cushions, and half the city attends in order to be seen. The lamplighter came to talk to me about it. He is happy, of course. He still comes out right every time. Only, he asked me whether there might still be, now and then, a session in the dark."),
       [
           opt("Jeudi. Par la buanderie.", "Thursday. Through the laundry.", STRESS("major", "loss") + "add_piety = major_piety_gain\n", 50),
           opt("Nous ne nous cachons plus.", "We no longer hide.", "add_prestige = major_prestige_gain\n" + XP("diplomacy", 1000), 50),
       ], left=("root", "personality_content"), theme="faith", bg="temple_mosque")
    ev(390, ("Un jeudi comme les autres", "A Thursday like Any Other"),
       ("[dai.GetFirstName|U] a fait son sac. Vingt ans de questions tiennent dans un sac assez petit. On l'attend ailleurs, chez un autre prince qui dort mal. « Vous n'avez jamais dit oui, m'a-t-il fait remarquer, et vous n'avez jamais dit non. L'imam appelle cela une île. » Il a repris sa noix sur mon bureau ; il l'avait oubliée là le premier jour, ou il l'avait laissée. La maison est très calme.",
        "[dai.GetFirstName|U] has packed his bag. Twenty years of questions fit into a rather small bag. He is expected elsewhere, at the house of another prince who sleeps badly. \"You never said yes,\" he pointed out to me, \"and you never said no. The imam calls that an island.\" He took back his walnut from my desk; he had forgotten it there on the first day, or left it. The house is very quiet."),
       [
           opt("« Revenez quand vous aurez une nouvelle question. »", "\"Come back when you have a new question.\"", cmod("oumma_veil_tolerant_modifier", 30) + "add_prestige = medium_prestige_gain\n" + XP("learning", 2000) + "scope:dai ?= { move_to_pool = yes }\n" + END, 60),
           opt("Lui demander la noix.", "Ask him for the walnut.", cmod("oumma_veil_initiate_modifier", 30) + STRESS("major", "loss") + "scope:dai ?= { move_to_pool = yes }\n" + END, 40),
       ], left=("root", "personality_content"), right=("scope:dai", "personality_content"), theme="friendly", bg="study", trigger=GT + LISTEN, immediate=DAI)


def hunt():
    ev = S.ev
    ev(100, ("La liste du barbier", "The Barber's List"),
       ("Le barbier rase tout le monde, et tout le monde lui parle. Il a compté vingt-trois personnes qui voient le médecin [dai.GetFirstName] sans être malades. Il m'a apporté la liste, écrite au dos d'une facture de savon. Il y a un notaire, trois apprentis, un joueur de luth, la moitié d'une école. Tout en bas, d'une écriture plus petite, il a noté son propre nom, avec cette précision : « une fois, pour voir ».",
        "The barber shaves everyone, and everyone talks to him. He has counted twenty-three people who see the physician [dai.GetFirstName] without being ill. He brought me the list, written on the back of a soap bill. There is a notary, three apprentices, a lute player, half a school. At the very bottom, in smaller writing, he has added his own name, with a note: \"once, to see\"."),
       [
           opt("Laisser faire, et suivre les fils.", "Let things run, and follow the threads.", C(-20) + W(5) + cmod("oumma_veil_ears_modifier", 15) + stress(impatient="medium", patient="-minor"), 50),
           opt("Arrêter les vingt-trois. Ce soir.", "Arrest all twenty-three. Tonight.", W(-15) + C(10) + "add_dread = medium_dread_gain\n" + cmod("oumma_veil_innocent_modifier", 5), 35),
           opt("Prendre un rendez-vous chez le médecin.", "Make an appointment with the physician.", S.duel(100, "c", "learning", "scope:dai", ("Il vous trouve en bonne santé, et inquiétant", "He finds you in good health, and unsettling", C(-15) + W(-5)), ("Il vous trouve le foie fatigué. Vous y repensez pendant des semaines", "He finds your liver tired. You think about it for weeks", C(5) + STRESS("minor"))), 35),
       ], left=("root", "reading"), right=("scope:dai", "personality_rational"), theme="intrigue", bg="study", trigger=GT + HUNT, immediate=S.join("dai", 46, "education_learning_4", faith="faith:shia", rite="rite:ismaili"))

    ev(110, ("Le mauvais homme", "The Wrong Man"),
       ("Le marchand de lampes a tout avoué dès la deuxième heure : les réunions, les serments, le complot contre moi. À la quatrième heure, il avouait aussi l'éclipse de l'an dernier. Mon capitaine a posé sa plume. Le voisin qui l'avait dénoncé lui devait quarante pièces ; il a déjà repris la boutique. L'homme est encore vivant. Il ne pourra plus fabriquer de lampes.",
        "The lamp merchant confessed everything within two hours: the meetings, the oaths, the plot against me. By the fourth hour he was also confessing to last year's eclipse. My captain laid down his pen. The neighbor who denounced him owed him forty coins; he has already taken over the shop. The man is still alive. He will not be able to make lamps again."),
       [
           opt("Lui rendre sa boutique, et lui demander pardon.", "Give him back his shop, and ask his forgiveness.", pay("minor") + W(-5) + "add_piety = medium_piety_gain\n" + stress(arrogant="medium", just="-medium", compassionate="-minor"), 45, "", can_pay("minor")),
           opt("Le voisin prendra sa place dans la cellule.", "The neighbor will take his place in the cell.", W(-5) + C(5) + "add_dread = medium_dread_gain\n" + stress(vengeful="-minor", just="-minor"), 45),
           opt("Une erreur sur vingt. C'est peu.", "One mistake in twenty. That is not many.", W(10) + cmod("oumma_veil_innocent_modifier", 10) + stress(compassionate="major", just="major", callous="-minor"), 20),
       ], left=("root", "shame"), theme="prison", bg="dungeon", trigger=GT + HUNT, once=True)

    ev(111, ("Le livre contre eux", "The Book against Them"),
       ("Les savants proposent un livre. On y dévoilerait les sept degrés de leur initiation, dont le dernier, paraît-il, enseigne que rien n'est vrai. « Comment le savez-vous ? » ai-je demandé. Un silence. L'un d'eux tient cela d'un livre plus ancien, dont l'auteur le tenait d'un homme qui avait refusé d'entrer. Le plus jeune de la délégation, lui, voudrait d'abord lire ce qu'ils écrivent. Les autres le regardent avec inquiétude.",
        "The scholars propose a book. It would unveil the seven degrees of their initiation, the last of which, it seems, teaches that nothing is true. \"How do you know?\" I asked. A silence. One of them has it from an older book, whose author had it from a man who had declined to go in. The youngest of the delegation would rather begin by reading what they write. The others look at him with concern."),
       [
           opt("Le livre qui fait peur.", "The book that frightens.", pay("minor") + W(-15) + ulema(10) + "add_dread = minor_dread_gain\n" + stress(honest="medium"), 45, "", can_pay("minor")),
           opt("Le livre du plus jeune.", "The youngest one's book.", pay("minor") + S.chances(111, "b", (65, "", "Il les réfute sur leur propre terrain", "He refutes them on their own ground", W(-20) + XP("learning", 1500) + "add_piety = major_piety_gain\n"), (35, "", "Il ne rend pas les livres qu'on lui a prêtés, ni la clé", "He returns neither the borrowed books nor the key", W(15) + ulema(-5))), 45, "", can_pay("minor")),
           opt("Pas de livre. On lirait les questions et on oublierait les réponses.", "No book. People would read the questions and forget the answers.", W(-5) + C(5) + ulema(-5), 25),
       ], left=("root", "interested"), theme="learning", bg="council_chamber", trigger=GT + HUNT, once=True)

    ev(112, ("Le maître d'école de la citadelle", "The Citadel Schoolteacher"),
       ("Il apprend à lire aux enfants de la garnison. Il est patient, il ne frappe pas, il a demandé un salaire ridicule. En deux ans, les enfants lisent ; puis les mères sont venues, puis les pères, le soir, après la relève. Le gouverneur de la citadelle me dit tout cela avec satisfaction. J'ai demandé combien de ses hommes suivaient les leçons du soir. Il a réfléchi. « Presque tous », a-t-il répondu, et je l'ai vu entendre sa propre phrase.",
        "He teaches the children of the garrison to read. He is patient, he does not hit, he asked for a ridiculous wage. In two years the children could read; then the mothers came, then the fathers, in the evening, after the change of guard. The governor of the citadel tells me all this with satisfaction. I asked how many of his men attend the evening lessons. He thought about it. \"Nearly all of them,\" he answered, and I watched him hear his own sentence."),
       [
           opt("Changer la garnison cette nuit. Toute.", "Change the garrison tonight. All of it.", pay("medium") + W(-25) + C(-5), 50, poor("medium"), can_pay("medium")),
           opt("Nommer un second maître, et laisser les élèves comparer.", "Appoint a second teacher, and let the pupils compare.", pay("minor") + S.duel(112, "b", "learning", "average_skill_rating", ("Les élèves comparent, et se divisent", "The pupils compare, and are divided", W(-15) + XP("learning", 750)), ("Les élèves comparent, et le second maître suit les leçons du premier", "The pupils compare, and the second teacher attends the first one's lessons", W(10))), 40, "", can_pay("minor")),
           opt("Des soldats qui lisent. De quoi se plaint-on ?", "Soldiers who can read. What is there to complain about?", W(20) + "add_prestige = minor_prestige_gain\n", 15),
       ], left=("root", "worry"), theme="martial", bg="courtyard", trigger=GT + HUNT + "NOT = { scope:story = { has_variable = valley } }\n", once=True)

    ev(113, ("L'aveugle de la ruelle", "The Blind Man of the Alley"),
       ("Des hommes disparaissent. Un aveugle, au crépuscule, demande qu'on le reconduise jusqu'à sa porte, au fond d'une ruelle ; ceux qui ont eu cette bonté ne sont pas revenus. Voilà ce qui se raconte. On a trouvé la maison, on a trouvé un puits, et la foule a fait un feu dans la rue sans m'attendre. Elle y jette ceux qu'elle soupçonne. Il y a déjà trois aveugles. Un seul habitait la ruelle.",
        "Men are disappearing. At dusk a blind man asks to be led back to his door, at the end of an alley; those who were kind enough to do so have not returned. That is the story. A house was found, a well was found, and the crowd has lit a fire in the street without waiting for me. It is throwing in those it suspects. There are already three blind men. Only one of them lived in the alley."),
       [
           opt("Descendre dans la rue avec la garde, et éteindre le feu.", "Go down into the street with the guard, and put out the fire.",
               S.duel(113, "a", "martial", "average_skill_rating", ("La foule recule, et a honte", "The crowd falls back, and is ashamed", W(-10) + legit("medium_legitimacy_gain") + "capital_county ?= { change_county_control = 10 }\n"), ("La foule ne recule pas", "The crowd does not fall back", W(-10) + "increase_wounds_no_death_effect = { REASON = fight }\ncapital_county ?= { change_county_control = -15 }\n")) + stress(compassionate="-medium", craven="medium"), 50),
           opt("Laisser brûler. La peur travaille pour moi.", "Let it burn. Fear is working for me.", W(-25) + cmod("oumma_veil_innocent_modifier", 15) + "add_dread = major_dread_gain\n" + prosper(-1) + stress(compassionate="massive", callous="-medium", just="major"), 25),
           opt("Faire éclairer toutes les ruelles.", "Have every alley lit.", pay("medium") + W(-10) + prosper(1), 35, poor("medium"), can_pay("medium")),
       ], left=("root", "shock"), theme="disaster", bg="burning_building", trigger=GT + HUNT, once=True)

    ev(114, ("La leçon de nuit", "The Night Lesson"),
       ("Nous avons enfoncé la porte. J'attendais des poignards, des cartes, un trésor. Il y avait onze personnes assises en rond autour d'un plat de lentilles, et un tableau couvert de grammaire. Le professeur a levé la main pour demander qu'on le laisse finir la phrase. Par réflexe, mes gardes ont attendu. Elle était longue. C'était une phrase sur la patience, et je m'aperçois que je la sais encore.",
        "We broke down the door. I was expecting daggers, maps, a treasure. There were eleven people sitting in a circle around a dish of lentils, and a board covered with grammar. The teacher raised his hand to ask to be allowed to finish his sentence. Out of habit, my guards waited. It was a long one. It was a sentence about patience, and I find that I still know it by heart."),
       [
           opt("Emmener le professeur. Laisser les lentilles.", "Take the teacher away. Leave the lentils.", W(-15) + C(-10) + flag("teacher_taken"), 50),
           opt("Emmener tout le monde.", "Take everyone away.", W(-20) + C(5) + cmod("oumma_veil_innocent_modifier", 5) + "add_dread = medium_dread_gain\n", 30),
           opt("M'asseoir, et lui demander la phrase suivante.", "Sit down, and ask him for the next sentence.", W(5) + C(-15) + XP("learning", 1250) + stress(zealous="medium", humble="-minor"), 20),
       ], left=("root", "disbelief"), theme="learning", bg="alley_night", trigger=GT + HUNT, once=True)

    ev(115, ("Celui qui ne dit rien", "The One Who Says Nothing"),
       ("Neuf jours. On lui a offert de l'or, une charge, un verger. On lui a montré les instruments. Il a remercié pour le verger. Aujourd'hui, il m'a dit la première chose qui ressemble à une réponse : « Vous me demandez le nom de mon maître. Je vous dirais volontiers celui du vôtre, si vous le connaissiez. » Le geôlier, un homme épais qui n'a peur de rien, a demandé à changer de service.",
        "Nine days. He has been offered gold, an office, an orchard. He has been shown the instruments. He said thank you for the orchard. Today he told me the first thing that resembles an answer: \"You ask me for the name of my master. I would gladly tell you the name of yours, if you knew it.\" The jailer, a thickset man who is afraid of nothing, has asked to be moved to other duties."),
       [
           opt("Le relâcher, et le suivre.", "Release him, and follow him.", S.duel(115, "a", "intrigue", "average_skill_rating", ("Il va droit à une boulangerie, puis à une autre", "He goes straight to a bakery, then to another", W(-20) + C(-20)), ("Il se promène trois jours dans les jardins, et disparaît", "He strolls through the gardens for three days, and vanishes", W(5) + "add_prestige = minor_prestige_loss\n")), 45),
           opt("Les instruments.", "The instruments.", W(-10) + "add_dread = major_dread_gain\n" + S.chances(115, "b", (30, "", "Un nom, un seul, et c'est peut-être le vrai", "One name, only one, and it may be the true one", C(-25)), (70, "", "Rien", "Nothing", STRESS("medium"))) + stress(compassionate="major", sadistic="-medium"), 30),
           opt("Le verger, sans condition.", "The orchard, with no conditions.", pay("minor") + S.chances(115, "c", (50, "", "Il cultive des abricots, et ne revoit personne", "He grows apricots, and sees nobody again", W(-15) + "add_piety = medium_piety_gain\n"), (50, "", "On n'a jamais vu verger aussi fréquenté", "Never was an orchard so well attended", W(10))) + stress(compassionate="-minor"), 25, "", can_pay("minor")),
       ], left=("root", "interested"), theme="prison", bg="dungeon", trigger=GT + HUNT, once=True)

    ev(116, ("Il demande à revenir", "He Asks to Come Back"),
       ("Il a dix-neuf ans et il a couru. Il a prêté serment l'an dernier parce qu'une fille l'avait prêté, et parce que c'était la première fois qu'on lui parlait comme à quelqu'un. Maintenant on lui demande des choses. Il ne dit pas lesquelles. Il voudrait que tout redevienne comme avant, et il s'adresse à moi pour cela, comme si j'étais le gardien d'un pont.",
        "He is nineteen and he has been running. He swore the oath last year because a girl had sworn it, and because it was the first time anyone had spoken to him as though he mattered. Now they are asking things of him. He does not say what. He would like everything to be as it was before, and he turns to me for this, as if I were the keeper of a bridge."),
       [
           opt("Le pardon public pour tous ceux qui viendront ce mois-ci.", "A public pardon for all who come forward this month.", W(-25) + ulema(-5) + "add_piety = medium_piety_gain\n" + stress(forgiving="-medium", vengeful="medium"), 45),
           opt("Le renvoyer là-bas, avec des oreilles ouvertes.", "Send him back there, with open ears.", C(-25) + S.chances(116, "b", (60, "", "Il écrit chaque semaine", "He writes every week", W(-15)), (40, "", "La troisième lettre n'est pas de sa main", "The third letter is not in his handwriting", W(5) + STRESS("medium"))) + stress(compassionate="medium", deceitful="-minor"), 35),
           opt("Prévenir la fille.", "Warn the girl.", W(-10) + STRESS("minor", "loss") + stress(compassionate="-medium"), 20),
       ], left=("root", "personality_compassionate"), theme="faith", bg="council_chamber", trigger=GT + HUNT, once=True)

    # Après 1090 ----------------------------------------------------------------------------
    ev(120, ("Le poignard dans le parquet", "The Dagger in the Floor"),
       ("Je me suis réveillé avant l'aube, sans raison. Il était planté dans le sol, à une main de ma tête, bien droit, la lame encore grasse. Les gardes n'avaient rien vu. Il y avait un billet : « Si nous ne vous voulions pas de bien, ce couteau que l'on a enfoncé dans la terre dure serait entré plus facilement dans votre poitrine tendre. » J'ai relu le mot « tendre ». Quelqu'un a cherché l'adjectif juste.",
        "I woke before dawn, for no reason. It was planted in the floor, a hand's breadth from my head, perfectly upright, the blade still oiled. The guards had seen nothing. There was a note: \"Did we not wish you well, this knife that was driven into the hard ground would have entered your soft breast more easily.\" I reread the word \"soft\". Someone had searched for the right adjective."),
       [
           opt("Écrire une réponse, et la laisser au même endroit.", "Write a reply, and leave it in the same place.", W(10) + flag("truce") + "if = {\n\tlimit = { has_character_modifier = oumma_veil_fear_modifier }\n\tremove_character_modifier = oumma_veil_fear_modifier\n}\n" + STRESS("medium", "loss") + "add_prestige = medium_prestige_loss\n", 45),
           opt("N'en parler à personne. Changer de chambre chaque nuit.", "Tell nobody. Change rooms every night.", cmod("oumma_veil_fear_modifier", 10) + W(-5) + STRESS("major") + stress(paranoid="-minor"), 35),
           opt("Porter le poignard à ma ceinture, au conseil.", "Wear the dagger at my belt, in council.", W(-15) + "add_prestige = major_prestige_gain\nadd_dread = medium_dread_gain\n" + "trigger_event = { id = oumma_veil.0123 days = { 60 200 } }\n" + stress(brave="-major", craven="massive"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "fear"), theme="murder_scheme", bg="bedchamber", trigger=GT + HUNT + AGE, once=True)

    ev(121, ("Le contrat avec la montagne", "A Bargain with the Mountain"),
       ("L'ambassadeur de la montagne est un vieil homme propre qui voyage avec un seul serviteur. Il a refusé le vin et accepté une figue. Leur seigneur ne veut pas de mes villes. Il veut que l'on cesse de brûler les siens, un peu de sel, et le péage d'une petite route. En échange, dit l'ambassadeur, je mourrai de vieillesse. Il l'a dit avec beaucoup de gentillesse, et le serviteur a souri au goûteur.",
        "The ambassador from the mountain is a neat old man who travels with a single servant. He declined the wine and accepted a fig. Their lord does not want my cities. He wants us to stop burning his people, a little salt, and the toll of one small road. In exchange, says the ambassador, I will die of old age. He said it with great kindness, and the servant smiled at the taster."),
       [
           opt("Le sel, la route, et la vieillesse.", "The salt, the road, and old age.", pay("minor") + W(10) + C(10) + ulema(-10) + flag("truce") + STRESS("major", "loss"), 45, "", can_pay("minor")),
           opt("Le renvoyer avec la figue.", "Send him back with the fig.", W(-10) + "add_piety = major_piety_gain\n" + ulema(10) + "trigger_event = { id = oumma_veil.0123 days = { 60 240 } }\n" + stress(brave="-minor"), 40),
           opt("Leur désigner quelqu'un d'autre.", "Point them toward someone else.", pay("medium") + W(5) + C(5) + "random_relation = {\n\ttype = rival\n\tlimit = { is_alive = yes }\n\tincrease_wounds_no_death_effect = { REASON = fight }\n}\n" + stress(honest="major", deceitful="-medium", vengeful="-major"), 15, "", can_pay("medium") + "\nany_relation = { type = rival is_alive = yes }\n"),
       ], left=("root", "thinking"), theme="diplomacy", bg="throne_room", trigger=GT + HUNT + AGE, once=True)

    ev(122, ("Le professeur et la bourse", "The Professor and the Purse"),
       ("Le plus grand de mes théologiens les insultait chaque mardi, du haut de sa chaire, et avec quel talent. Depuis un mois, plus un mot. Je l'ai fait venir. Il m'a raconté : un élève modèle, assidu, sept mois au premier rang. Un soir, l'élève a fermé la porte, l'a étendu par terre et lui a posé un genou sur la poitrine. Une lame dans une main, une bourse dans l'autre. « Leurs arguments, m'a dit le professeur, sont tranchants et pesants. »",
        "The greatest of my theologians used to insult them every Tuesday from his chair, and with what talent. For a month now, not a word. I sent for him. He told me: a model student, diligent, seven months in the front row. One evening the student closed the door, laid him out on the floor and put a knee on his chest. A blade in one hand, a purse in the other. \"Their arguments,\" the professor told me, \"are both sharp and weighty.\""),
       [
           opt("Doubler la bourse, et poster des gardes au premier rang.", "Double the purse, and post guards in the front row.", pay("medium") + W(-15) + ulema(10), 45, poor("medium"), can_pay("medium")),
           opt("Rire avec lui. Puis envoyer quelqu'un d'autre en chaire.", "Laugh with him. Then send someone else to the pulpit.", W(-5) + S.chances(122, "b", (60, "", "Le remplaçant est moins drôle, et plus courageux", "The replacement is less amusing, and braver", W(-10)), (40, "", "Le remplaçant reçoit lui aussi un élève modèle", "The replacement also receives a model student", W(5) + STRESS("minor"))), 40),
           opt("Lui demander à combien s'élève la bourse.", "Ask him how much is in the purse.", "add_gold = minor_gold_value\n" + W(5) + ulema(-5) + stress(greedy="-minor"), 20),
       ], left=("root", "laugh"), theme="learning", bg="study", trigger=GT + HUNT + AGE, once=True)
    ev(123, ("Celui qui apporte l'eau", "The One Who Brings the Water"),
       ("Il servait ici depuis quatre ans. Il savait comment je prends l'eau, avec un peu de sirop de violette. Ce soir, il s'est agenouillé comme d'habitude, il a posé le plateau, et sa main est restée dessous une seconde de plus que d'habitude. Quatre ans, un plateau par soir. J'ai eu le temps de faire le calcul. On croit que ces instants-là sont rapides.",
        "He had been serving here for four years. He knew how I take my water, with a little violet syrup. This evening he knelt as usual, set down the tray, and his hand stayed beneath it one second longer than usual. Four years, one tray an evening. I had time to do the sum. People imagine that such moments are quick."),
       [
           opt("Renverser le plateau.", "Overturn the tray.",
               S.duel(123, "a", "prowess", "average_skill_rating", ("Violette, verre, sang, et ce n'est pas le vôtre", "Violet, glass, blood, and it is not yours", "add_prestige = major_prestige_gain\n" + W(-10)), ("Vous n'êtes pas mort. On vous le répète toute la nuit", "You are not dead. They keep telling you so all night", "increase_wounds_no_death_effect = { REASON = fight }\nincrease_wounds_no_death_effect = { REASON = fight }\n" + cmod("oumma_veil_fear_modifier", 10))), 60),
           opt("L'appeler par son prénom.", "Call him by his name.",
               S.duel(123, "b", "diplomacy", "high_skill_rating", ("Il pleure. Il vous donne le couteau, puis deux noms", "He weeps. He gives you the knife, then two names", W(-25) + C(-20) + "add_piety = major_piety_gain\n"), ("Il pleure, et il frappe", "He weeps, and he strikes", "increase_wounds_no_death_effect = { REASON = fight }\nincrease_wounds_no_death_effect = { REASON = fight }\n" + STRESS("major"))) + stress(callous="medium", compassionate="-minor"), 35),
       ], left=("root", "shock"), theme="murder_scheme", bg="relaxing_room", trigger=GT + HUNT + hasnt("truce"))

    # Informateurs ---------------------------------------------------------------------------
    ev(130, ("Le vendeur d'eau", "The Water Seller"),
       ("Il ne sait pas écrire, il chante ses rapports. Rue des Selliers, on a acheté six fois trop de pain. Rue du Puits, on éteint avant tout le monde. Quand il chante la rue des Tanneurs, il change d'air, et je lui demande pourquoi. « Parce que là-bas ils m'ont donné plus que vous, dit-il. Je suis honnête : je vous le signale. »",
        "He cannot write; he sings his reports. On Saddlers' Street, they bought six times too much bread. On Well Street, they put out the lights before anyone else. When he comes to Tanners' Street he changes the tune, and I ask him why. \"Because over there they gave me more than you did,\" he says. \"I am an honest man: I am letting you know.\""),
       [
           opt("Payer plus que la rue des Tanneurs.", "Pay more than Tanners' Street.", pay("minor") + W(-15) + C(-10), 45, "", can_pay("minor")),
           opt("Aller rue des Tanneurs.", "Go to Tanners' Street.", S.duel(130, "b", "intrigue", "average_skill_rating", ("Une cave, douze tabourets encore chauds", "A cellar, twelve stools still warm", W(-20) + C(-10)), ("Des tanneurs", "Tanners", C(5))), 45),
           opt("Lui apprendre l'air de la rue des Tanneurs, et l'envoyer chanter faux.", "Have him sing Tanners' Street a false tune.", C(-15) + W(-5) + XP("intrigue", 1000), 35),
       ], left=("root", "interested"), theme="intrigue", bg="market", trigger=GT + HUNT)
    ev(131, ("Une femme bien voilée", "A Woman in a Heavy Veil"),
       ("Elle a posé un trousseau de clés sur mon bureau. Son mari sort tous les jeudis. Elle a cru à une autre femme, elle l'a suivi, et elle en a presque été déçue : des hommes assis qui parlent des étoiles. « Je veux qu'il ait très peur, a-t-elle dit, et qu'il rentre dîner. Je ne veux rien d'autre. Vous me comprenez bien ? »",
        "She laid a bunch of keys on my desk. Her husband goes out every Thursday. She thought it was another woman, she followed him, and was almost disappointed: men sitting down and talking about the stars. \"I want him to be very frightened,\" she said, \"and to come home to dinner. I want nothing else. Do you understand me?\""),
       [
           opt("Lui faire très peur. Rien d'autre.", "Give him a good fright. Nothing else.", W(-15) + STRESS("minor", "loss") + stress(compassionate="-minor", sadistic="minor"), 50),
           opt("Prendre les clés, et attendre jeudi.", "Take the keys, and wait for Thursday.", W(-25) + C(-10) + "add_dread = minor_dread_gain\n" + stress(honest="medium", compassionate="medium"), 40),
           opt("Lui conseiller une autre femme. C'est moins grave.", "Tell her that another woman would have been less serious.", C(-5) + "add_prestige = minor_prestige_loss\n", 10),
       ], left=("root", "thinking"), theme="family", bg="study", trigger=GT + HUNT)
    ev(132, ("L'homme de confiance", "The Trusted Man"),
       ("C'est mon meilleur agent. Ses rapports sont clairs, ses soupçons fondés, ses prises nombreuses. En les relisant d'affilée, cette nuit, j'ai remarqué que toutes ses prises se connaissaient, et qu'aucune n'aimait [dai.GetFirstName]. Des rivaux. Des fatigués. Des douteurs. Depuis un an, avec mon or et mes cellules, quelqu'un fait le ménage dans la maison d'en face.",
        "He is my best agent. His reports are clear, his suspicions sound, his catches many. Rereading them one after another last night, I noticed that all of his catches knew one another, and that none of them liked [dai.GetFirstName]. Rivals. The weary. The doubters. For a year now, with my gold and my cells, someone has been cleaning house across the street."),
       [
           opt("Continuer de lire ses rapports, à l'envers.", "Go on reading his reports, backward.", C(-30) + W(-10) + XP("intrigue", 1500) + stress(patient="-minor", wrathful="medium"), 45),
           opt("L'arrêter au milieu de son prochain rapport.", "Arrest him in the middle of his next report.", W(-20) + "add_dread = medium_dread_gain\n" + STRESS("minor") + stress(trusting="major"), 45),
           opt("Libérer ses prises. Elles ont des choses à dire, maintenant.", "Release his catches. They have things to say, now.", W(-20) + C(-10) + stress(just="-medium"), 40),
       ], left=("root", "disbelief"), right=("scope:dai", "schadenfreude"), theme="secret", bg="study", trigger=GT + HUNT + alive("dai"), immediate=DAI)

    # La vallée et les fins -------------------------------------------------------------------
    seize = S.tip("valley", "Un comté de votre domaine, hors de la capitale, passe à [dai.GetFirstName], qui ne relève plus de personne. Vous gardez une revendication.",
                  "A county of your domain, other than your capital, passes to [dai.GetFirstName], who answers to nobody. You keep a claim on it.", "oumma_veil_lose_valley_effect = yes\n")
    two = "any_held_title = {\n\ttier = tier_county\n\tcount >= 2\n}\n"
    ev(150, ("La vallée a fermé sa porte", "The Valley Has Shut Its Gate"),
       ("L'impôt n'est pas arrivé, puis le percepteur non plus. J'ai envoyé vingt hommes ; ils sont revenus à pied, bien nourris, avec un papier. [dai.GetFirstName|U] m'y remercie de mon hospitalité. La garnison a ouvert d'elle-même. Il n'y a pas eu un mort. Il a même payé le gouverneur, au juste prix, par une lettre de change tirée sur un marchand de Damghan, et la lettre était bonne. « Je n'aurai plus à redescendre », écrit-il.",
        "The taxes did not arrive, and then neither did the tax collector. I sent twenty men; they came back on foot, well fed, with a piece of paper. In it, [dai.GetFirstName] thanks me for my hospitality. The garrison opened the gate of its own accord. Not one man died. He even paid the governor, at a fair price, with a bill drawn on a merchant in Damghan, and the bill was good. \"I will not need to come down again,\" he writes."),
       [
           opt("Lire la lettre jusqu'au bout. Puis lever l'armée.", "Read the letter to the end. Then raise the army.", seize + W(-40) + "add_martial_lifestyle_xp = 1500\n" + stress(wrathful="-minor"), 50, "", two + alive("dai")),
           opt("Monter le chercher avant la neige, avec les cinquante hommes que j'ai sous la main.", "Go up after him before the snow, with the fifty men I have at hand.",
               S.duel(150, "b", "martial", "high_skill_rating", ("Le chemin n'était pas encore gardé", "The path was not yet guarded", W(-50) + "add_prestige = massive_prestige_gain\n" + die("dai", "death_battle")),
                      ("Il n'y a qu'un chemin, et ils ont des pierres", "There is only one path, and they have stones", seize + "increase_wounds_no_death_effect = { REASON = fight }\n" + W(-40)), base=45), 35, "", two + alive("dai")),
           opt("Les émeutes ont commencé en ville. S'y consacrer d'abord.", "The riots have begun in the city. Deal with those first.", "capital_county ?= { change_county_control = -30 }\n" + prosper(-2) + W(-30) + legit("medium_legitimacy_loss"), 25),
       ], left=("root", "rage"), right=("scope:dai", "personality_content"), theme="war", bg="wilderness_mountains", trigger=GT + HUNT, immediate=DAI)
    ev(170, ("La dernière porte", "The Last Door"),
       ("La dernière porte était celle d'une pâtissière. Elle ne nous a pas fait attendre. Elle avait déjà mis son manteau. Dans l'arrière-boutique, il y avait sept tabourets et un calendrier où les jeudis étaient marqués d'une petite étoile, jusqu'à celui de la semaine prochaine. Mon capitaine a dit que c'était fini. J'ai pris le calendrier. J'ignore pourquoi je tiens à savoir ce qui était prévu.",
        "The last door was that of a pastry cook. She did not keep us waiting. She already had her cloak on. In the back of the shop there were seven stools and a calendar on which the Thursdays were marked with a little star, as far as next week's. My captain said that it was over. I took the calendar. I do not know why I want so badly to know what had been planned."),
       [
           opt("Remerciements publics, aumônes, sermon.", "Public thanksgiving, alms, a sermon.", cmod("oumma_veil_vigilant_modifier", 30) + "add_piety = massive_piety_gain\n" + ulema(15) + legit("major_legitimacy_gain"), 55),
           opt("Laisser la pâtissière rouvrir.", "Let the pastry cook reopen.", cmod("oumma_veil_tolerant_modifier", 25) + "add_piety = medium_piety_gain\n" + STRESS("major", "loss") + stress(compassionate="-medium", callous="minor"), 35),
       ], left=("root", "thinking"), theme="faith", bg="alley_night")
    ev(395, ("Une affaire classée", "A Closed File"),
       ("Le dossier fait maintenant trois coffres. On n'arrête plus grand monde ; les nouveaux noms sont ceux des fils des anciens. [dai.GetFirstName|U] est parti, ou il est mort, ou il soigne toujours des dents deux rues plus loin, selon les rapports. Mon secrétaire demande la permission de fermer les coffres. Il a prêté ses meilleures années à cette chasse. Moi aussi, je crois, et je ne saurais pas dire qui a gagné.",
        "The file now fills three chests. Hardly anyone is arrested anymore; the new names are those of the old names' sons. [dai.GetFirstName|U] has left, or is dead, or is still treating teeth two streets away, depending on the report. My secretary asks for permission to close the chests. He lent his best years to this hunt. So did I, I think, and I could not say who won."),
       [
           opt("Fermer les coffres.", "Close the chests.", cmod("oumma_veil_ears_modifier", 25) + STRESS("medium", "loss") + "add_prestige = medium_prestige_gain\n" + END, 60),
           opt("Les léguer. Quelqu'un, un jour, saura lire tout cela.", "Leave them to my heirs. Someone, someday, will know how to read all this.", "add_piety = medium_piety_gain\n" + XP("learning", 1500) + housemod("oumma_veil_house_ears_modifier", 60) + END, 40),
       ], left=("root", "boredom"), theme="intrigue", bg="study", trigger=GT + HUNT, immediate=DAI)


def main():
    scripts()
    opening()
    listen()
    banquet()
    hunt()
    # Les archives léguées.
    S.modifiers("common/modifiers/oumma_veil_house_modifiers.txt", (
        ("oumma_veil_house_ears_modifier", "intrigue_positive", "intrigue = 1\nlearning = 1", "Trois coffres d'archives", "Three Chests of Records",
         "Des noms, des rues, des jeudis. Tout y est, sauf l'essentiel.", "Names, streets, Thursdays. Everything is there, except what matters."),))
    S.write_events("events/oumma_veil_events.txt")
    write_loc(S.L, NS)
    print("sens caché écrit :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
