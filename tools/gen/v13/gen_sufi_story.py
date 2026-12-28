"""Récit « Le maître et le manteau » (0.16.0) : un maître soufi, son cercle, puis un ordre qui survit à tous.

Tout souverain musulman, comte compris. Quatre voies attestées : la sobriété de Bagdad (Junayd, mort en 910), l'ivresse
(Bistami, Hallaj supplicié en 922), le ribat des frontières, les gens du blâme de Nishapur (IXe siècle). Deux jauges qui
se contrarient : la ferveur du cercle et la confiance des savants. Trois temps : le cercle, la maison, l'ordre sans son maître.

    python3 tools/gen/v13/gen_sufi_story.py
"""
from tale import (END, STRESS, XP, Tale, alive, artifact, beat, block, can_pay, cmod, county, cycle, decision, die, flag, has, hasnt, housemod,
                  later, legit, like, opt, pay, phase, pool, poor, prosper, pulse, ref, stress, ulema, write_loc)

NS = "oumma_sufi"
KEY = "oumma_story_sufi"
S = Tale(NS, "gen_sufi_story.py", {
    "fervor": ("Ferveur du cercle", "Fervor of the Circle", 1, ""),
    "trust": ("Confiance des savants", "Trust of the Scholars", 1, ""),
}, KEY)
F = lambda n: S.g("fervor", n)  # noqa: E731
T = lambda n: S.g("trust", n)   # noqa: E731
GT = S.GT
M, J, D = ref("master"), ref("jurist"), ref("disciple")
SUFI = "if = {\n\tlimit = { NOT = { has_trait = oumma_sufi } }\n\tadd_trait = oumma_sufi\n}\n"


def path(p):
    return has(f"path_{p}")


def scripts():
    fig = cycle(S, KEY, "oumma_story_sufi", "mosque", [("fervor", 30), ("trust", 50)], ("master", "jurist", "disciple"), "",
                """if = {
	limit = { story_owner.player_heir ?= { is_alive = yes is_landed = yes oumma_is_muslim_trigger = yes NOT = { any_owned_story = { story_type = oumma_story_sufi } } } }
	make_story_owner = story_owner.player_heir
	change_variable = { name = fervor add = -5 }
	clamp_variable = { name = fervor min = 5 max = 100 }
	story_owner = { trigger_event = { id = oumma_sufi.0090 days = 25 } }
}
else = { end_story = yes }
""", "oumma_sufi_upkeep_effect = yes\n", [
                    pulse("150 270", [
                        ("var:phase = 3\nvar:beats >= 6", "story_owner = { trigger_event = oumma_sufi.0390 }\n"),
                        ("var:phase = 3\nvar:beats = 0", beat("oumma_sufi.0301")),
                        ("var:phase = 3", beat("oumma_sufi_order_events")),
                        ("var:phase = 1\nvar:beats = 0", beat("oumma_sufi.0010")),
                        ("var:phase = 1\nvar:fervor >= 45\nvar:beats >= 5", "story_owner = { trigger_event = oumma_sufi.0200 }\n"),
                        ("var:phase = 1\nvar:beats >= 9", "story_owner = { trigger_event = oumma_sufi.0200 }\n"),
                        ("var:phase = 1", beat("oumma_sufi_circle_events")),
                        ("var:phase = 2\nvar:beats >= 8", "story_owner = { trigger_event = oumma_sufi.0300 }\n"),
                        ("always = yes", beat("oumma_sufi_lodge_events")),
                    ])])
    S.put("common/scripted_effects/oumma_sufi_effects.txt", fig + S.companions() + S.starter(12) + """
# scope = récit, chaque mois.
oumma_sufi_upkeep_effect = {
	save_scope_as = story
	oumma_sufi_figures_effect = yes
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
	# Le maître meurt de sa belle mort avant l'heure prévue.
	else_if = {
		limit = {
			var:phase < 3
			has_variable = master
			NOT = { var:master ?= { is_alive = yes } }
			NOT = { has_variable = mourning }
		}
		set_variable = { name = mourning value = yes }
		story_owner = { trigger_event = { id = oumma_sufi.0300 days = 3 } }
	}
	else_if = {
		limit = { var:fervor <= 0 }
		story_owner = { trigger_event = oumma_sufi.0392 }
		end_story = yes
	}
	else_if = {
		limit = {
			var:trust <= 10
			var:phase < 3
			has_variable = master
			var:master ?= { is_alive = yes }
			NOT = { has_variable = tried }
			story_owner = { is_imprisoned = no }
		}
		set_variable = { name = tried value = yes }
		story_owner = { trigger_event = oumma_sufi.0250 }
	}
}

# scope = souverain. Des disciples partent : un comté non musulman du royaume adopte le rite du souverain.
oumma_sufi_mission_effect = {
	random_sub_realm_county = {
		limit = { NOT = { religion = religion:islam_religion } }
		set_county_rite = root.rite
		change_prosperity_level = 1
	}
}
""")
    S.put("common/scripted_triggers/oumma_sufi_triggers.txt", """
# scope = souverain qui peut accueillir un maître. Les tests simples d'abord : l'IA lit cette condition souvent.
oumma_sufi_host_trigger = {
	is_landed = yes
	highest_held_title_tier >= tier_county
	oumma_is_muslim_trigger = yes
	is_adult = yes
	is_imprisoned = no
	NOT = { any_owned_story = { story_type = oumma_story_sufi } }
}
""")
    dec = decision(S, "oumma_sufi_welcome_decision", ("Accueillir un maître soufi", "Welcome a Sufi Master"),
                   ("Ils ne possèdent rien, et l'on se presse à leur porte. Les uns parlent bas à Bagdad, d'autres crient dans les ruines, d'autres gardent les frontières ou se font passer pour des vauriens. Il suffit d'en inviter un à s'asseoir. Après, on ne choisit plus grand-chose.",
                    "They own nothing, and people crowd at their doors. Some speak softly in Baghdad, some cry out among ruins, some guard the frontiers, and some pass themselves off as scoundrels. It is enough to invite one to sit down. After that, one chooses very little."),
                   ("Commencer un récit : un cercle soufi, puis peut-être un ordre", "Begin a story: a Sufi circle, then perhaps an order"), ("Ouvrir la porte", "Open the Door"),
                   "oumma_sufi_host_trigger = yes\n", "trigger_event = oumma_sufi.0001\n", cost="piety = 100", years=10, ai=0,
                   ai_mods="modifier = {\n\tadd = 8\n\tNOT = { has_global_variable = oumma_sufi_recent }\n\toumma_story_room_trigger = yes\n\tai_zeal >= 25\n}\nmodifier = {\n\tadd = 15\n\tNOT = { has_global_variable = oumma_sufi_recent }\n\toumma_story_room_trigger = yes\n\thas_trait = oumma_sufi\n}",
                   picture="decision_personal_religious", sort=91)
    own = S.owns()
    dec += decision(S, "oumma_sufi_sit_decision", ("S'asseoir avec le maître", "Sit with the Master"),
                    ("Il n'y a pas de place réservée. On s'assoit où il reste du tapis.", "No place is kept for anyone. One sits wherever there is carpet left."),
                    ("Recevoir une leçon", "Receive a lesson"), ("Retirer mes souliers", "Take Off My Shoes"),
                    S.owns("var:phase < 3\nvar:beats >= 1"), S.find() + "trigger_event = { on_action = oumma_sufi_lesson_events }\n",
                    valid=S.need("master_alive", "Le maître est en vie", "The master is alive", "var:master ?= { is_alive = yes }"), years=2, ai=40,
                    picture="decision_personal_religious", sort=90)
    dec += decision(S, "oumma_sufi_endow_decision", ("Doter la maison d'un waqf", "Endow the Lodge with a Waqf"),
                    ("Un moulin, deux boutiques et une oliveraie, donnés à Dieu pour que des pauvres mangent. Le cadi écrira l'acte. Il aime écrire des actes.",
                     "A mill, two shops and an olive grove, given to God so that poor men may eat. The qadi will draw up the deed. He enjoys drawing up deeds."),
                    ("Attacher des revenus à la maison, sous l'œil des juges", "Give the lodge an income, under the eyes of the judges"), ("Signer l'acte", "Sign the Deed"),
                    S.owns("var:phase >= 2\nNOT = { has_variable = endowed }"),
                    S.find() + pay("medium") + T(20) + F(5) + county("oumma_sufi_endowed_modifier", 40) + "oumma_register_waqf_effect = { COUNTY = capital_county }\n" + "add_piety = major_piety_gain\n" + ulema(10) + flag("endowed"),
                    valid=can_pay("medium"), years=0, ai=60, ai_mods=poor("medium"), picture="decision_spend_money", sort=89)
    dec += decision(S, "oumma_sufi_defend_decision", ("Défendre le cercle devant les juristes", "Defend the Circle before the Jurists"),
                    ("Ils ont préparé des citations. J'ai préparé des sièges confortables, ce qui est peut-être une erreur.", "They have prepared quotations. I have prepared comfortable seats, which may be a mistake."),
                    ("Regagner la confiance des savants", "Win back the trust of the scholars"), ("Convoquer les juristes", "Summon the Jurists"),
                    own, S.find() + "trigger_event = oumma_sufi.0130\n", cost="prestige = 100", years=4, ai=35, picture="decision_erudition", sort=88)
    S.put("common/decisions/oumma_sufi_decisions.txt", "\n" + dec)
    S.texts(
        (KEY, "Le maître et le manteau", "The Master and the Cloak"),
        (KEY + "_desc", "Quelqu'un est venu s'asseoir dans un coin de votre ville. Depuis, on y vient de plus loin que pour vous voir.",
         "Someone came and sat down in a corner of your town. Since then, people have been coming from farther away than they do to see you."),
        (NS + "_story_info", "Le cercle vit de sa ferveur ; à 0, il se disperse. Mais ce qui l'enflamme inquiète les savants : si leur confiance tombe à 10, le maître sera accusé devant vous. Une fois la maison fondée, le cercle doit apprendre à survivre à son maître. À la fin, ferveur et confiance réunies décident de ce qui restera. Ce récit passe à votre héritier.",
         "The circle lives on its fervor; at 0, it scatters. But what inflames it worries the scholars: if their trust falls to 10, the master will be accused before you. Once the lodge is founded, the circle must learn to outlive its master. In the end, fervor and trust together decide what remains. This story passes to your heir."),
        (NS + "_figures_label", "Autour du tapis", "Around the Carpet"),
        (NS + "_fervor_label", "Ferveur du cercle", "Fervor of the Circle"),
        (NS + "_fervor_label_tt", "Le nombre de ceux qui viennent, et ce qu'ils seraient prêts à quitter. Il faut 45 pour fonder une maison sans attendre.", "How many come, and what they would be ready to leave behind. At 45, a lodge can be founded without waiting."),
        (NS + "_trust_label", "Confiance des savants", "Trust of the Scholars"),
        (NS + "_trust_label_tt", "La patience des juristes. À 10, ils accusent le maître.", "The patience of the jurists. At 10, they accuse the master."),
        (NS + "_start_tt", "Le récit « Le maître et le manteau » commence.", "The story \"The Master and the Cloak\" begins."),
    )
    S.modifiers("common/modifiers/oumma_sufi_modifiers.txt", (
        ("oumma_sufi_circle_modifier", "piety_positive", "monthly_piety = 0.5\nstress_loss_mult = 0.15", "Le cercle du soir", "The Evening Circle",
         "On s'y assoit sans rang ni titre, et l'on en sort plus léger.", "One sits there without rank or title, and leaves lighter."),
        ("oumma_sufi_lodge_modifier", "county_modifier_opinion_positive", "popular_opinion_add = 10\nprosperity_growth_factor = 0.1", "Maison des soufis", "Sufi Lodge",
         "Une cour, une marmite, vingt nattes. On y mange avant de dire son nom.", "A courtyard, a cooking pot, twenty mats. People eat before they give their names."),
        ("oumma_sufi_endowed_modifier", "county_modifier_prosperity_positive", "popular_opinion_add = 5\nprosperity_growth_factor = 0.15\nall_tax_mult = -0.05", "Waqf de la maison", "Endowment of the Lodge",
         "Le moulin tourne pour la marmite des pauvres, et le percepteur passe devant sans s'arrêter.", "The mill turns for the poor men's pot, and the tax collector walks past without stopping."),
        ("oumma_sufi_ribat_modifier", "martial_positive", "levy_reinforcement_rate = 0.15\ndefender_advantage = 4\nknight_effectiveness_mult = 0.1", "Veilleurs du ribat", "Watchmen of the Ribat",
         "Ils prient sur les remparts et réparent leurs arcs entre deux prières.", "They pray on the ramparts and mend their bows between prayers."),
        ("oumma_sufi_beggar_modifier", "learning_positive", "monthly_prestige_gain_mult = -0.1\npopular_opinion_add = 10\nstress_gain_mult = -0.15", "Mendiant d'un jour", "Beggar for a Day",
         "Le marché n'a pas oublié qui a tendu la main, un matin, sans escorte.", "The market has not forgotten who held out a hand, one morning, without an escort."),
        ("oumma_sufi_ashes_modifier", "piety_negative", "monthly_piety_gain_mult = -0.2\nstress_gain_mult = 0.15\ndread_baseline_add = 15", "Cendres sur le fleuve", "Ashes on the River",
         "On a dispersé ce qui restait. Des gens disent qu'ils ont entendu parler l'eau.", "What remained was scattered. People say they have heard the water speak."),
        ("oumma_sufi_shrine_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.1\npopular_opinion_add = 10\nprosperity_growth_factor = 0.2", "Tombeau du maître", "Tomb of the Master",
         "Une coupole blanche, des bougies, des rubans noués à la grille, et une rangée d'auberges.", "A white dome, candles, ribbons tied to the grille, and a row of inns."),
        ("oumma_sufi_brotherhood_modifier", "diplomacy_positive", "popular_opinion_add = 10\nmonthly_control_change_when_below_baseline_add = 0.3", "Jeunes gens de la ceinture", "Young Men of the Girdle",
         "Tisserands et bouchers portent la même ceinture et surveillent les mêmes rues.", "Weavers and butchers wear the same girdle and watch over the same streets."),
        ("oumma_sufi_order_modifier", "piety_positive", "monthly_piety = 1\nmonthly_dynasty_prestige_mult = 0.05\nclergy_opinion = 10", "Protecteurs de l'ordre", "Protectors of the Order",
         "Dans des villes que votre maison ne verra jamais, on prie pour elle avant le repas.", "In cities your house will never see, people pray for it before the meal."),
        ("oumma_sufi_small_order_modifier", "piety_positive", "monthly_piety = 0.4\nclergy_opinion = 5", "Amis d'une petite maison", "Friends of a Small Lodge",
         "Douze nattes, une marmite. Cela suffit à ceux qui y viennent.", "Twelve mats and a cooking pot. It is enough for those who come."),
        ("oumma_sufi_cloak_modifier", "piety_positive", "monthly_piety = 0.6\nstress_loss_mult = 0.1", "Le manteau du maître", "The Master's Cloak", "Rapiécé, et légué.", "Patched, and handed down."),
    ))
    S.put("common/on_action/oumma_sufi_on_actions.txt", "\n" + "\n".join((
        block("yearly_global_pulse", "on_actions = { oumma_sufi_arrival }\n"),
        # Un joueur voit parfois arriver un maître sans l'avoir invité.
        block("oumma_sufi_arrival", "trigger = { NOT = { has_global_variable = oumma_sufi_recent } }\n" + block("effect",
              "every_player = {\n\tlimit = {\n\t\toumma_sufi_host_trigger = yes\n\t\toumma_story_room_trigger = yes\n\t\tNOT = { has_character_flag = oumma_sufi_knocked }\n\t}\n"
              "\trandom = {\n\t\tchance = 12\n\t\ttrigger_event = { id = oumma_sufi.0002 days = { 5 300 } }\n\t}\n}\n")),
        pool("oumma_sufi_circle_events", *((100, f"oumma_sufi.{n:04d}") for n in (100, 101, 102, 103, 104)), *((250, f"oumma_sufi.{n:04d}") for n in (110, 111, 112, 113))),
        pool("oumma_sufi_lesson_events", *((100, f"oumma_sufi.{n:04d}") for n in (120, 121, 122))),
        pool("oumma_sufi_lodge_events", *((100, f"oumma_sufi.{n:04d}") for n in (201, 202, 203, 204, 205, 206, 207, 208, 209)), (200, "oumma_sufi.0210")),
        pool("oumma_sufi_order_events", *((100, f"oumma_sufi.{n:04d}") for n in (302, 303, 304, 305, 306, 307)), (60, "oumma_sufi.0308")),
    )))


def opening():
    ev = S.ev

    def start(p):
        return f"oumma_sufi_start_effect = {{ PATH = {p} }}\n"

    def choices(extra):
        return [
            opt("Un homme de Bagdad, qui pèse ses mots. La loi d'abord, le reste en silence.", "A man of Baghdad, who weighs his words. The law first, the rest in silence.", start("sober") + XP("learning", 500), 40, "modifier = { add = 20 has_trait = temperate }"),
            opt("Un exilé de Bastam. On dit qu'il crie, la nuit, des choses qu'il ne faudrait pas dire.", "An exile from Bastam. They say that at night he cries out things that should not be said.", start("drunk") + stress(zealous="-minor", shy="minor"), 25, "modifier = { add = 20 has_trait = lunatic_1 }"),
            opt("Un veilleur de la frontière. Il prie avec son arc à portée de main.", "A watchman from the frontier. He prays with his bow within reach.", start("ribat") + XP("martial", 500), 30, "ai_value_modifier = { ai_boldness = 0.4 }"),
            opt("Celui de Nishapur dont tout le monde dit du mal. Surtout lui-même.", "The one from Nishapur of whom everybody speaks ill. Himself most of all.", start("blame") + stress(humble="-minor", arrogant="minor"), 20),
        ] + extra
    ev(1, ("Une place sur le tapis", "A Place on the Carpet"),
       ("J'ai demandé qu'on me trouve un maître, comme on demande un médecin. Mon chapelain m'a apporté quatre noms sur un bout de papier, et il a retenu le papier une seconde de trop. « Ils ne se ressemblent pas, a-t-il dit. Ils disent tous qu'ils cherchent la même chose. L'un d'eux vous plaira. C'est ce qui m'inquiète. »",
        "I asked for a master to be found for me, the way one asks for a physician. My chaplain brought me four names on a scrap of paper, and held on to the paper a second too long. \"They are nothing alike,\" he said. \"They all claim to be looking for the same thing. One of them will please you. That is what worries me.\""),
       choices([opt("Rendre le papier.", "Give the paper back.", "add_piety = minor_piety_gain\n", 5)]),
       left=("root", "thinking"), theme="faith", bg="study", trigger="oumma_sufi_host_trigger = yes\n")
    ev(2, ("L'homme assis près du puits", "The Man Sitting by the Well"),
       ("Depuis six jours, un homme est assis près du puits de la citadelle. Il ne mendie pas. Il remercie quand on lui donne, il remercie quand on ne lui donne pas. Les gardes ont voulu le chasser ; le lendemain, l'un d'eux était assis à côté de lui. Ce matin, ils sont onze. Le capitaine demande des ordres, et regarde ses souliers.",
        "For six days, a man has been sitting by the citadel well. He does not beg. He gives thanks when he is given something, and gives thanks when he is not. The guards tried to move him on; the next day, one of them was sitting beside him. This morning there are eleven. The captain asks for orders, and looks at his shoes."),
       [
           opt("Descendre lui demander son nom. Il parle bas, comme les gens de Bagdad.", "Go down and ask his name. He speaks low, like the people of Baghdad.", start("sober") + STRESS("minor", "loss"), 40),
           opt("Il a ri quand je lui ai demandé son nom. « Lequel ? » L'inviter.", "He laughed when I asked his name. \"Which one?\" Invite him in.", start("drunk"), 25),
           opt("Il y a un arc sous sa natte. Lui montrer les remparts.", "There is a bow under his mat. Show him the ramparts.", start("ribat"), 30),
           opt("Il dit qu'il a volé la natte. Personne ne le croit. L'inviter.", "He says that he stole the mat. Nobody believes him. Invite him in.", start("blame"), 20),
           opt("Le puits appartient à tous. Qu'on le laisse, et qu'on me laisse.", "The well belongs to everyone. Leave him be, and leave me be.", "add_piety = medium_piety_gain\n", 40),
           opt("Dégagez le puits.", "Clear the well.", "add_dread = minor_dread_gain\nadd_piety = medium_piety_loss\n" + stress(compassionate="medium"), 15),
       ], left=("root", "disbelief"), theme="faith", bg="courtyard", trigger="oumma_sufi_host_trigger = yes\n", immediate="add_character_flag = { flag = oumma_sufi_knocked years = 15 }\n")

    ev(10, ("La première leçon", "The First Lesson"),
       ("Il s'appelle [master.GetFirstName]. Je l'ai fait asseoir sur un coussin de soie ; il l'a donné au chat. J'avais préparé une question sur l'âme, assez belle. Il m'a demandé ce que j'avais mangé ce matin, et si je savais qui l'avait cuit. Je ne le savais pas. « Alors commençons par là », a-t-il dit. Il s'est levé pour aller aux cuisines, et je l'ai suivi, faute d'une autre idée.",
        "His name is [master.GetFirstName]. I seated him on a silk cushion; he gave it to the cat. I had prepared a question about the soul, rather a fine one. He asked me what I had eaten this morning, and whether I knew who had cooked it. I did not. \"Then let us begin there,\" he said. He got up and went to the kitchens, and I followed him, for want of a better idea."),
       [
           opt("Apprendre le nom de la cuisinière.", "Learn the cook's name.", F(10) + cmod("oumma_sufi_circle_modifier", 15) + stress(arrogant="minor", compassionate="-minor"), 55),
           opt("Poser quand même ma question sur l'âme.", "Ask my question about the soul anyway.",
               S.duel(10, "b", "learning", "decent_skill_rating", ("Il répond par une question meilleure", "He answers with a better question", F(10) + T(5) + XP("learning", 750)),
                      ("Il demande au chat ce qu'il en pense", "He asks the cat for its opinion", F(5) + "add_prestige = minor_prestige_loss\n")), 40),
           opt("Reprendre le coussin.", "Take back the cushion.", F(-10) + T(5) + stress(humble="minor"), 10),
       ], left=("root", "disbelief"), right=("scope:master", "personality_content"), theme="learning", bg="relaxing_room", trigger=GT,
       immediate=S.join("master", 51, "education_learning_4") + "hidden_effect = {\n\tscope:master ?= {\n\t\tadd_trait = lifestyle_mystic\n\t\tadd_trait = oumma_sufi\n\t}\n}\n",
       variants=((path("ribat"),
                  "Il s'appelle [master.GetFirstName]. Il lui manque deux doigts de la main gauche, et il ne s'en excuse pas. Je l'ai emmené voir mes remparts ; il a regardé les sentinelles, pas les murs. « Celui-là dort debout, a-t-il dit. Celui-là a peur. Celui-là prie, et c'est le seul qui a vu le renard. » Il y avait en effet un renard, au bord du fossé. J'ai demandé par quoi l'on commence. « Par rester éveillé », a-t-il répondu.",
                  "His name is [master.GetFirstName]. Two fingers are missing from his left hand, and he does not apologize for it. I took him to see my ramparts; he looked at the sentries, not at the walls. \"That one sleeps on his feet,\" he said. \"That one is afraid. That one is praying, and he is the only one who has seen the fox.\" There was indeed a fox, at the edge of the ditch. I asked where one begins. \"By staying awake,\" he answered."),
                 (path("drunk"),
                  "Il s'appelle [master.GetFirstName], du moins ce matin. Il est entré en regardant le plafond, il a tourné une fois sur lui-même, et il s'est assis à ma place. Mes gardes ont avancé d'un pas. « Il y a quelqu'un dans cette salle, a-t-il murmuré, et ce n'est ni toi ni moi. » Personne n'a ri. Longtemps après, il a semblé s'apercevoir du siège, et il a rougi comme un enfant.",
                  "His name is [master.GetFirstName], this morning at least. He came in looking at the ceiling, turned once around, and sat down in my seat. My guards took a step forward. \"There is someone in this room,\" he murmured, \"and it is neither you nor I.\" Nobody laughed. Much later, he seemed to notice the seat, and blushed like a child."),
                 (path("blame"),
                  "Il s'appelle [master.GetFirstName], et il m'a prévenu tout de suite : il ment, il est paresseux, et il a surtout accepté mon invitation pour le dîner. Il a mangé comme quatre. Un domestique m'a dit ensuite que la moitié du plat était dans ses manches, et qu'il l'avait portée à une veuve derrière la tannerie. Je lui en ai parlé. Il a eu l'air vraiment furieux d'avoir été vu.",
                  "His name is [master.GetFirstName], and he warned me at once: he lies, he is lazy, and he accepted my invitation mostly for the dinner. He ate enough for four. A servant told me afterward that half the dish was up his sleeves, and that he had taken it to a widow behind the tannery. I mentioned it to him. He looked truly furious at having been seen.")))

    ev(90, ("Le tapis hérité", "The Inherited Carpet"),
       ("Le défunt allait s'asseoir là-bas, certains soirs. Je croyais à une manie de vieillesse. Le jour des funérailles, ils sont venus par la petite porte, une cinquantaine, et ils n'ont rien demandé. Ils ont balayé la cour. En partant, l'un d'eux m'a dit que la place était libre, et qu'elle n'était réservée à personne.",
        "The departed used to go and sit there, some evenings. I took it for a habit of old age. On the day of the funeral they came in through the small door, some fifty of them, and asked for nothing. They swept the courtyard. As they left, one of them told me that the place was free, and that it was not being kept for anyone."),
       [
           opt("Y aller ce soir.", "Go there tonight.", F(10) + cmod("oumma_sufi_circle_modifier", 15) + STRESS("medium", "loss"), 60),
           opt("Leur faire porter du blé, et rester chez moi.", "Have grain sent to them, and stay home.", pay("minor") + T(5) + F(5), 40, "", can_pay("minor")),
           opt("Le trésor n'a plus de place pour les manies.", "The treasury has no more room for habits.", "add_piety = medium_piety_loss\n" + END, 10),
       ], left=("root", "grief"), theme="family", bg="courtyard", trigger=S.owns(), immediate=S.find())


def circle():
    ev = S.ev
    ev(100, ("La nuit du souvenir", "The Night of Remembrance"),
       ("Un seul mot, répété. D'abord on compte, puis on perd le compte, puis on oublie qu'on comptait. Vers le milieu de la nuit, quarante poitrines respiraient comme une seule bête. Le palefrenier pleurait. Le trésorier aussi, ce qui est plus rare. Je me suis aperçu que ma main tenait une autre main, et je ne sais toujours pas de qui.",
        "A single word, repeated. At first one counts, then one loses count, then one forgets having counted. Toward the middle of the night, forty chests were breathing like one animal. The groom was weeping. So was the treasurer, which is rarer. I noticed that my hand was holding another hand, and I still do not know whose."),
       [
           opt("Rester jusqu'à l'aube.", "Stay until dawn.", F(15) + T(-5) + STRESS("major", "loss") + stress(cynical="medium", zealous="-minor"), 50),
           opt("Sortir sans bruit, avant qu'on me voie pleurer.", "Slip out, before anyone sees me weep.", F(5) + STRESS("minor", "loss"), 40),
           opt("Que les portes restent ouvertes. Ceux qui murmurent n'ont qu'à entrer.", "Keep the doors open. Let those who murmur come in.", F(5) + T(10) + stress(paranoid="medium"), 35),
       ], left=("root", "ecstasy"), right=("scope:master", "prayer"), theme="faith", bg="temple", trigger=GT + alive("master"), immediate=M, once=True)

    ev(101, ("Tendre la main", "Holding Out a Hand"),
       ("« Il y avait un gouverneur, m'a dit [master.GetFirstName]. Il voulait un maître. On lui a fait vendre du soufre au marché pendant un an, puis mendier de porte en porte, dans la province même qu'il avait gouvernée. » Il parlait de Shibli, qui est devenu ce que l'on sait. J'ai trouvé l'histoire admirable. Puis j'ai vu qu'il me tendait un bol.",
        "\"There was a governor,\" [master.GetFirstName] told me. \"He wanted a master. They made him sell sulfur in the market for a year, then beg from door to door, in the very province he had governed.\" He was speaking of Shibli, who became what we all know. I found the story admirable. Then I saw that he was holding out a bowl to me."),
       [
           opt("Prendre le bol. Un manteau simple, le marché, sans gardes.", "Take the bowl. A plain cloak, the market, no guards.", F(20) + cmod("oumma_sufi_beggar_modifier", 10) + "add_prestige = major_prestige_loss\nadd_piety = major_piety_gain\n" + SUFI + stress(arrogant="major", humble="-major"), 30, "modifier = { add = 40 has_trait = humble }"),
           opt("Prendre le bol, et le faire remplir d'or.", "Take the bowl, and have it filled with gold.", pay("minor") + F(-5) + T(5) + "add_piety = medium_piety_gain\n", 40, "", can_pay("minor")),
           opt("Je gouverne. C'est déjà mendier, avec des soldats.", "I govern. That is already begging, with soldiers.",
               S.duel(101, "c", "diplomacy", "average_skill_rating", ("Il rit longtemps, et range le bol", "He laughs for a long time, and puts the bowl away", F(10) + "add_prestige = medium_prestige_gain\n"),
                      ("Il range le bol, et ne dit rien", "He puts the bowl away, and says nothing", F(-10))), 40),
       ], left=("root", "worry"), right=("scope:master", "storyteller"), theme="faith", bg="market", trigger=GT + alive("master"), immediate=M, once=True)

    ev(102, ("L'oreille contre la porte", "An Ear to the Door"),
       ("On a trouvé [jurist.GetFirstName] derrière la porte de la salle, l'oreille au bois et une tablette à la main. C'est un juriste sérieux, mal payé, honnête. Il ne s'est pas troublé. « J'ai noté onze phrases, m'a-t-il dit. Sept sont belles, trois sont obscures. La onzième vaut la mort, si elle veut dire ce qu'elle a l'air de dire. »",
        "[jurist.GetFirstName|U] was found behind the door of the hall, with an ear to the wood and a tablet in hand. He is a serious jurist, badly paid, and honest. He was not flustered. \"I have written down eleven sentences,\" he told me. \"Seven are beautiful and three are obscure. The eleventh deserves death, if it means what it seems to mean.\""),
       [
           opt("Entrez donc. On entend mieux de l'intérieur.", "Do come in. One hears better from inside.", T(15) + F(-5) + like("jurist", "respect", 30) + flag("jurist_inside"), 50),
           opt("Lisez-moi la onzième.", "Read me the eleventh.",
               S.duel(102, "b", "learning", "scope:jurist", ("Elle a un autre sens, et vous le trouvez", "It has another meaning, and you find it", T(20) + like("jurist", "impressed", 30)),
                      ("Elle a bien le sens qu'elle a l'air d'avoir", "It means exactly what it seems to mean", T(-15) + F(5))), 40),
           opt("Confisquer la tablette.", "Confiscate the tablet.", T(-20) + F(5) + like("jurist", "angry", -40) + stress(just="medium", callous="-minor"), 15),
       ], left=("root", "interested"), right=("scope:jurist", "writing"), theme="debate", bg="corridor_day", trigger=GT + hasnt("jurist"),
       immediate=S.join("jurist", 44, "education_learning_3"), once=True)

    ev(103, ("L'enfant et le balai", "The Child and the Broom"),
       ("[disciple.GetFirstName|U] est arrivé un matin d'un village dont personne ne connaît le nom. Il a demandé le maître ; le maître lui a donné un balai. Cela fait quatre mois. Il balaie, il porte l'eau, il ne pose aucune question. Hier, des étudiants débattaient d'un verset depuis midi. En passant avec son seau, il a dit trois mots, et les étudiants se sont tus. Il est devenu très rouge et il est allé balayer l'autre cour.",
        "[disciple.GetFirstName|U] arrived one morning from a village whose name nobody knows. He asked for the master; the master gave him a broom. That was four months ago. He sweeps, he carries water, he asks nothing. Yesterday some students had been debating a verse since noon. Passing with his bucket, he said three words, and the students fell silent. He turned very red and went to sweep the other courtyard."),
       [
           opt("Lui payer des études. Les meilleures.", "Pay for his schooling. The best.", pay("minor") + T(15) + like("disciple", "grateful", 50) + flag("disciple_learned"), 45, "", can_pay("minor")),
           opt("Le laisser à son balai. Le maître sait ce qu'il fait.", "Leave him to his broom. The master knows what he is doing.", F(15) + flag("disciple_humble"), 45),
           opt("Lui demander de répéter les trois mots.", "Ask him to repeat the three words.", F(5) + XP("learning", 750) + like("disciple", "respect", 20), 30),
       ], left=("root", "personality_compassionate"), right=("scope:disciple", "shame"), theme="learning", bg="courtyard", trigger=GT + hasnt("disciple"),
       immediate=S.join("disciple", 19, "education_learning_3"), once=True)

    ev(104, ("Le chameau sur le toit", "The Camel on the Roof"),
       ("[master.GetFirstName|U] raconte. Il y avait à Balkh un prince, Ibrahim, qui dormait sur un trône. Une nuit, il entend marcher au-dessus de lui. « Qui est là ? » « Un ami. J'ai perdu mon chameau. » « Imbécile, un chameau sur un toit ? » Et la voix répond : « Et toi, qui cherches Dieu en habits de soie ? » On dit que le prince est parti à l'aube et qu'il a fini gardien de vergers. [master.GetFirstName|U] se tait. Tout le monde évite soigneusement de me regarder.",
        "[master.GetFirstName|U] tells a story. There was in Balkh a prince, Ibrahim, who slept on a throne. One night he hears footsteps above him. \"Who is there?\" \"A friend. I have lost my camel.\" \"Fool, a camel on a roof?\" And the voice replies: \"And you, who look for God dressed in silk?\" They say that the prince left at dawn, and ended his days as a watchman of orchards. [master.GetFirstName|U] falls silent. Everyone is taking great care not to look at me."),
       [
           opt("Cette nuit, j'ai écouté le toit.", "That night, I listened to the roof.", F(10) + STRESS("medium") + "add_piety = major_piety_gain\n" + flag("heard_camel") + stress(content="-minor", ambitious="medium"), 40),
           opt("Et qui a gouverné Balkh, après lui ?", "And who governed Balkh, after him?", F(-5) + T(10) + "add_prestige = medium_prestige_gain\n" + stress(diligent="-minor"), 45),
           opt("Offrir mes habits de soie aux pauvres de la salle.", "Give my silk clothes to the poor of the hall.", pay("minor") + F(10) + T(5) + stress(greedy="medium", generous="-medium"), 35, "", can_pay("minor")),
       ], left=("root", "shame"), right=("scope:master", "storyteller"), theme="crown", bg="feast", trigger=GT + alive("master"), immediate=M, once=True)

    # Une scène propre à chaque voie --------------------------------------------------
    ev(110, ("Ce que l'on tait", "What Is Left Unsaid"),
       ("Un marchand a proposé mille pièces pour assister à la leçon du mercredi, celle où l'on ferme la porte. [master.GetFirstName|U] a dit non, et il a fermé la porte. J'y étais, cette fois. Il a parlé très bas, une heure, et il n'a rien dit que je ne puisse répéter devant un juge. En sortant, je lui ai demandé pourquoi, alors, fermer la porte. « Pour que l'on croie que je cache des merveilles, a-t-il soupiré. Sinon personne n'écoute la loi. »",
        "A merchant offered a thousand coins to attend the Wednesday lesson, the one held behind closed doors. [master.GetFirstName|U] said no, and closed the door. This time, I was inside. He spoke very low, for an hour, and said nothing that I could not repeat before a judge. On the way out I asked him why, then, he closed the door. \"So that people will think I am hiding wonders,\" he sighed. \"Otherwise nobody listens to the law.\""),
       [
           opt("Inviter les juges au prochain mercredi.", "Invite the judges to the next Wednesday.", T(20) + F(-5) + ulema(5), 50),
           opt("Garder le secret. Il est trop beau.", "Keep the secret. It is too good.", F(15) + stress(honest="minor", deceitful="-minor"), 45),
           opt("Faire payer le marchand quand même, pour les pauvres.", "Make the merchant pay all the same, for the poor.", "add_gold = minor_gold_value\n" + T(-5) + F(5) + prosper(1), 25),
       ], left=("root", "interested"), right=("scope:master", "personality_rational"), theme="learning", bg="study", trigger=GT + path("sober") + alive("master"), immediate=M, once=True)

    ev(111, ("La phrase", "The Sentence"),
       ("Au milieu du chant, [master.GetFirstName] s'est levé. Il avait les yeux ouverts et ne voyait personne. Il a dit, d'une voix qui n'était pas la sienne : « Je suis la Vérité. » C'est l'un des noms de Dieu. Le chant s'est arrêté net. Il est retombé assis, il a regardé autour de lui, et il a demandé pourquoi nous avions cessé. Il y avait deux cents personnes. Demain, il y en aura deux mille qui y étaient.",
        "In the middle of the chant, [master.GetFirstName] stood up. His eyes were open and saw nobody. In a voice that was not his own, he said: \"I am the Truth.\" It is one of the names of God. The chant stopped dead. He sank back down, looked around, and asked why we had stopped. There were two hundred people there. By tomorrow, there will be two thousand who were there."),
       [
           opt("Il parlait de Celui qui l'habitait, pas de lui-même. Je l'expliquerai.", "He spoke of the One who filled him, not of himself. I will explain it.",
               S.duel(111, "a", "learning", "high_skill_rating", ("On vous croit, à peu près", "They believe you, more or less", F(20) + T(5)), ("On vous demande de répéter la phrase", "They ask you to repeat the sentence", F(15) + T(-25))), 40),
           opt("Personne n'a rien entendu. Que ce soit clair.", "Nobody heard anything. Let that be clear.", F(5) + T(-10) + "add_dread = medium_dread_gain\n", 35),
           opt("Le dire moi-même, tout haut, avec lui.", "Say it myself, aloud, with him.", F(30) + T(-35) + SUFI + stress(brave="-medium", craven="major"), 8, "modifier = { add = 25 has_trait = lunatic_1 }"),
           opt("Le faire conduire à la campagne, quelque temps.", "Have him taken to the country, for a while.", F(-15) + T(15), 35),
       ], left=("root", "shock"), right=("scope:master", "ecstasy"), theme="faith", bg="temple", trigger=GT + path("drunk") + alive("master"), immediate=M, once=True)

    ev(112, ("La troisième veille", "The Third Watch"),
       ("Le fort est à une journée de la frontière et il n'y a rien à voir, sinon la nuit. [master.GetFirstName|U] m'a donné la troisième veille, celle où l'on tombe. Je me suis récité tout ce que je savais, puis tout ce que je craignais. Un peu avant l'aube, il y a eu un bruit de sabots, et des ombres le long du ravin. Trente cavaliers, peut-être davantage. Nous étions neuf, et l'un de nous dormait vraiment.",
        "The fort is a day's ride from the frontier, and there is nothing to see there but the night. [master.GetFirstName|U] gave me the third watch, the one where men drop. I recited everything I knew, then everything I feared. A little before dawn there came a sound of hooves, and shadows along the ravine. Thirty riders, perhaps more. There were nine of us, and one was truly asleep."),
       [
           opt("Allumer tous les feux et chanter, comme si nous étions mille.", "Light every fire and sing, as if we were a thousand.",
               S.duel(112, "a", "martial", "average_skill_rating", ("Les ombres s'arrêtent, comptent les feux, et s'en vont", "The shadows stop, count the fires, and leave", F(25) + cmod("oumma_sufi_ribat_modifier", 15) + "add_prestige = major_prestige_gain\n"),
                      ("Ils comptent les feux, puis les voix. On se bat jusqu'au jour", "They count the fires, then the voices. The fight lasts until daylight", F(10) + "increase_wounds_no_death_effect = { REASON = fight }\n")), 50),
           opt("Envoyer le plus jeune prévenir les villages.", "Send the youngest to warn the villages.", F(10) + T(10) + prosper(1) + stress(compassionate="-minor"), 45),
           opt("Rester immobile, et prier pour qu'ils passent.", "Keep still, and pray that they pass by.", F(-5) + STRESS("medium") + stress(craven="-minor", brave="medium"), 20),
       ], left=("root", "personality_bold"), right=("scope:master", "marshal"), theme="war", bg="wilderness", trigger=GT + path("ribat") + alive("master"), immediate=M, once=True)

    ev(113, ("Du pain en plein jeûne", "Bread during the Fast"),
       ("C'est le mois du jeûne, il est midi, et [master.GetFirstName] mange du pain, assis sur les marches de la grande mosquée. La foule qui l'adorait hier s'est mise à hurler. Il mâche avec application. Mon médecin m'apprend qu'il rentre de voyage, qu'il a la fièvre, et que la loi l'autorise deux fois à manger. « Il vous l'a dit ? » « Non. Il m'a prié de ne le dire à personne. Il trouvait qu'on commençait à l'aimer beaucoup. »",
        "It is the month of fasting, it is noon, and [master.GetFirstName] is eating bread on the steps of the great mosque. The crowd that adored him yesterday has begun to howl. He chews with great care. My physician informs me that he has just come back from a journey, that he has a fever, and that the law twice permits him to eat. \"Did he tell you so?\" \"No. He begged me to tell nobody. He felt that people were beginning to love him too much.\""),
       [
           opt("M'asseoir à côté de lui. Sans manger.", "Sit down beside him. Without eating.", F(15) + T(5) + cmod("oumma_sufi_beggar_modifier", 5) + "add_prestige = medium_prestige_loss\n", 40),
           opt("Dire la vérité à la foule.", "Tell the crowd the truth.", T(20) + F(-10) + like("master", "disappointed", -20) + stress(honest="-minor"), 45),
           opt("Laisser faire. C'est sa leçon, pas la mienne.", "Let it happen. The lesson is his, not mine.", F(10) + T(-15), 30),
       ], left=("root", "disbelief"), right=("scope:master", "eating"), theme="faith", bg="market", trigger=GT + path("blame") + alive("master"), immediate=M, once=True)

    # Les leçons, à la demande du souverain --------------------------------------------
    ev(120, ("La question du soir", "The Evening Question"),
       ("« Qu'as-tu perdu, aujourd'hui ? » C'est ainsi qu'il commence, certains soirs. Il ne demande jamais ce que l'on a gagné. Un tanneur a perdu un ongle, un veuf a perdu le son d'une voix. Mon tour vient. J'ai perdu une forteresse, l'an dernier, et un ami, mais ce n'est pas cela qui me vient.",
        "\"What have you lost today?\" That is how he begins, some evenings. He never asks what anyone has gained. A tanner has lost a fingernail; a widower has lost the sound of a voice. My turn comes. I lost a fortress, last year, and a friend, but that is not what comes to my lips."),
       [
           opt("La patience, avant midi.", "My patience, before noon.", F(5) + STRESS("medium", "loss") + stress(impatient="-medium", wrathful="-medium"), 45),
           opt("La crainte de Dieu, un instant, en signant.", "The fear of God, for a moment, while signing.", F(5) + T(5) + "add_piety = major_piety_gain\n" + stress(just="-minor", arbitrary="medium"), 40),
           opt("Rien.", "Nothing.", "add_prestige = minor_prestige_gain\n" + F(-5) + stress(honest="medium", arrogant="-minor"), 15),
       ], left=("root", "thinking"), right=("scope:master", "personality_content"), theme="faith", bg="relaxing_room", trigger=GT + alive("master"), immediate=M)
    ev(121, ("L'encre et l'eau", "Ink and Water"),
       ("Il m'a fait écrire tout ce que je savais de Dieu. Une nuit entière, quatorze feuillets, dont j'étais assez satisfait. Au matin, il a pris les feuillets et les a trempés dans le bassin. L'encre est partie en fumée noire. « Maintenant, buvez », a-t-il dit. Je le regardais. « Non, a-t-il ajouté, je plaisante. Mais vous avez hésité, et c'est cela, la leçon. »",
        "He had me write down everything I knew about God. A whole night, fourteen leaves, and I was fairly pleased with them. In the morning he took the leaves and dipped them in the basin. The ink drifted off like black smoke. \"Now drink,\" he said. I looked at him. \"No,\" he added, \"I am joking. But you hesitated, and that is the lesson.\""),
       [
           opt("Boire quand même.", "Drink it anyway.", F(15) + XP("learning", 750) + stress(gluttonous="-minor", craven="minor"), 30),
           opt("Recommencer. Un seul feuillet, cette fois.", "Start again. A single leaf, this time.", F(5) + T(10) + XP("learning", 1250) + stress(lazy="medium", patient="-minor"), 50),
           opt("Le papier coûte cher.", "Paper is expensive.", F(-5) + "add_gold = minor_gold_value\n" + stress(greedy="-minor"), 15),
       ], left=("root", "writing"), right=("scope:master", "laugh"), theme="learning", bg="garden", trigger=GT + alive("master"), immediate=M)
    ev(122, ("Marcher derrière lui", "Walking behind Him"),
       ("Il marche vite, pour son âge. Nous avons traversé le quartier des teinturiers, le cimetière, un champ de fèves. Il saluait les chiens. Devant une maison neuve, il s'est arrêté : « Chez vous ? » C'était la maison de mon percepteur. Elle a deux étages et des carreaux bleus. Nous l'avons contemplée ensemble, assez longtemps, sans rien dire.",
        "He walks fast for his age. We crossed the dyers' quarter, the cemetery, a field of beans. He greeted the dogs. In front of a new house he stopped. \"Yours?\" It was my tax collector's house. It has two floors and blue tiles. We gazed at it together, for quite some time, without a word."),
       [
           opt("Rendre visite au percepteur. Tous les deux.", "Pay the tax collector a visit. The two of us.", "add_gold = medium_gold_value\n" + F(10) + prosper(1) + stress(just="-medium"), 50),
           opt("Les carreaux sont jolis. Continuons.", "The tiles are pretty. Let us walk on.", F(-5) + STRESS("minor", "loss") + stress(just="minor"), 20),
           opt("Lui demander ce qu'il ferait.", "Ask him what he would do.", F(10) + T(5) + XP("stewardship", 750), 40),
       ], left=("root", "thinking"), right=("scope:master", "personality_cynical"), theme="stewardship", bg="alley_day", trigger=GT + alive("master"), immediate=M)
    ev(130, ("Des citations et des coussins", "Quotations and Cushions"),
       ("Ils sont douze, assis en demi-cercle, et ils ont apporté leurs livres comme on apporte des pierres. Le chant est-il permis ? Le cri ? La danse ? Peut-on déchirer un vêtement qui valait trois pièces ? « Trois pièces et demie », corrige quelqu'un. Il fait chaud. J'ai la parole.",
        "There are twelve of them, seated in a half circle, and they have brought their books the way one brings stones. Is chanting permitted? Crying out? Dancing? May one tear a garment worth three coins? \"Three and a half,\" someone corrects. It is hot. I have the floor."),
       [
           opt("Citer Junayd : « Notre science est liée au Livre et à la Tradition. »", "Quote Junayd: \"This knowledge of ours is bound to the Book and the Tradition.\"",
               S.duel(130, "a", "learning", "average_skill_rating", ("Douze barbes s'inclinent", "Twelve beards nod", T(25) + ulema(5)), ("On vous demande la chaîne des transmetteurs. Vous l'avez oubliée", "They ask for the chain of transmitters. You have forgotten it", T(5) + "add_prestige = minor_prestige_loss\n")), 50),
           opt("Promettre que l'on dansera moins.", "Promise that there will be less dancing.", T(20) + F(-15), 35),
           opt("Inviter le doyen à venir voir, une fois, une seule.", "Invite the eldest to come and see, once, only once.",
               S.chances(130, "c", (50, "", "Il vient. Il revient", "He comes. He comes back", T(15) + F(10)), (50, "", "Il vient au pire moment", "He comes at the worst moment", T(-10) + F(5))), 35),
       ], left=("root", "debating"), theme="debate", bg="council_chamber", trigger=GT)


def lodge():
    ev = S.ev
    ev(200, ("Vingt nattes", "Twenty Mats"),
       ("La salle ne suffit plus. Hier, des gens ont dormi dans l'escalier ; mon échanson a marché sur un poète. [master.GetFirstName|U] a repéré un vieux caravansérail, près de la porte du Sud, avec un puits et un figuier. Il n'en veut pas tout à fait : « Un cercle, cela se défait le soir. Une maison, il faut réparer le toit. » Il regarde le figuier. « Il est beau, ce figuier », dit-il d'un air malheureux.",
        "The hall is no longer enough. Yesterday people slept on the stairs; my cupbearer trod on a poet. [master.GetFirstName|U] has noticed an old caravanserai near the South Gate, with a well and a fig tree. He does not quite want it. \"A circle breaks up in the evening,\" he says. \"With a house, one has to mend the roof.\" He looks at the fig tree. \"It is a fine fig tree,\" he says unhappily."),
       [
           opt("L'acheter, et bâtir autour du figuier.", "Buy it, and build around the fig tree.", pay("medium") + F(15) + county("oumma_sufi_lodge_modifier") + phase(2) + "add_piety = major_piety_gain\n", 60, poor("medium"), can_pay("medium")),
           opt("Le demander au marchand qui le laisse tomber en ruine.", "Ask the merchant who is letting it fall into ruin.",
               S.duel(200, "b", "diplomacy", "decent_skill_rating", ("Il le donne, et demande une natte pour lui", "He gives it away, and asks for a mat of his own", F(10) + T(5) + county("oumma_sufi_lodge_modifier")),
                      ("Il le loue. Cher", "He rents it out. At a high price", F(5) + T(-5) + pay("minor") + county("oumma_sufi_lodge_modifier", 25))) + phase(2), 40),
           opt("Un ribat plutôt : des murs, une tour, et le figuier au milieu.", "A ribat, rather: walls, a tower, and the fig tree in the middle.", pay("medium") + F(10) + T(5) + county("oumma_sufi_lodge_modifier") + cmod("oumma_sufi_ribat_modifier", 30) + phase(2), 40, poor("medium"), path("ribat") + can_pay("medium")),
           opt("Que chacun rentre dormir chez soi.", "Let everyone go home to sleep.", F(-15) + T(10) + phase(2), 15),
       ], left=("root", "interested"), right=("scope:master", "worry"), theme="stewardship", bg="courtyard", trigger=GT + alive("master"), immediate=M)

    ev(201, ("Dix règles", "Ten Rules"),
       ("Un voyageur a apporté de Mayhana une page que l'on copie partout : les dix règles d'une maison bien tenue. Se laver. Ne pas bavarder dans le lieu de prière. Se lever avant l'aube. Accueillir les pauvres. Ne manger qu'ensemble. Ne jamais s'absenter sans prévenir. [master.GetFirstName|U] l'a lue deux fois. « Il a oublié la lessive », a-t-il conclu. Mais il a cloué la page au mur.",
        "A traveler has brought from Mayhana a page that is being copied everywhere: ten rules for a well-kept lodge. Wash. Do not gossip in the place of prayer. Rise before dawn. Welcome the poor. Eat only together. Never leave without telling anyone. [master.GetFirstName|U] read it twice. \"He forgot the laundry,\" he concluded. But he nailed the page to the wall."),
       [
           opt("Que la règle s'applique à tous, moi compris.", "Let the rule apply to all, myself included.", T(15) + F(5) + stress(diligent="-minor", lazy="medium"), 50),
           opt("Une onzième règle : pas de politique.", "An eleventh rule: no politics.", T(20) + F(-5), 40),
           opt("Arracher la page. On ne met pas le vent en cage.", "Tear down the page. The wind cannot be caged.", F(15) + T(-10), 20),
       ], left=("root", "reading"), right=("scope:master", "personality_rational"), theme="faith", bg="courtyard",
       trigger=GT + "current_date >= 1020.1.1\n" + alive("master"), immediate=M, once=True)

    ev(202, ("Les manches déchirées", "Torn Sleeves"),
       ("Un tambour, une flûte, un poème d'amour qui ne parle pas d'amour. L'un des frères s'est levé en criant et s'est mis à tourner. Il a jeté son manteau, un autre l'a déchiré, et chacun a voulu un morceau. Ce matin, au marché, des bandes de laine brune se vendent plus cher que la laine neuve. Un boucher en a noué une à son poignet, contre la fièvre.",
        "A drum, a flute, a love poem that is not about love. One of the brothers rose with a cry and began to whirl. He flung off his cloak, another man tore it, and everyone wanted a piece. This morning at the market, strips of brown wool are selling for more than new wool. A butcher has tied one around his wrist, against fever."),
       [
           opt("En nouer une à mon poignet.", "Tie one around my own wrist.", F(20) + T(-15) + SUFI + stress(cynical="medium"), 35),
           opt("Permis derrière la porte, interdit dans la rue.", "Allowed behind the door, forbidden in the street.", T(10) + F(-5), 50),
           opt("Que les morceaux aillent aux nus de la ville. Ils en feront des vêtements.", "Let the pieces go to the naked of the city. They will make clothes of them.", F(5) + T(5) + prosper(1) + stress(compassionate="-medium"), 40),
       ], left=("root", "disbelief"), theme="faith", bg="market", trigger=GT, once=True)

    ev(203, ("Mille moutons", "A Thousand Sheep"),
       ("Le banquet a duré trois jours. Mille moutons, dit la rumeur ; quarante, dit mon intendant, qui les a payés. On a brûlé tant de bois d'aloès que la rue sent encore. Un prédicateur a demandé en chaire comment des hommes qui ont renoncé au monde pouvaient en manger autant. [master.GetFirstName|U] a répondu qu'ils avaient renoncé au monde, pas au mouton. La phrase court. Je ne sais pas encore si elle nous aide.",
        "The feast lasted three days. A thousand sheep, says the rumor; forty, says my steward, who paid for them. So much aloeswood was burned that the street still smells of it. From the pulpit, a preacher asked how men who had renounced the world could eat so much of it. [master.GetFirstName|U] replied that they had renounced the world, not mutton. The remark is making the rounds. I do not know yet whether it helps us."),
       [
           opt("Ouvrir la porte aux mendiants, et que le prédicateur les compte.", "Open the door to the beggars, and let the preacher count them.", pay("minor") + T(10) + F(10) + prosper(1), 50, "", can_pay("minor")),
           opt("Du pain et du sel, jusqu'à l'an prochain.", "Bread and salt, until next year.", T(15) + F(-15) + stress(temperate="-minor", gluttonous="medium"), 40),
           opt("Le mouton était excellent.", "The mutton was excellent.", F(10) + T(-15) + STRESS("medium", "loss"), 25),
       ], left=("root", "drink_goblet"), right=("scope:master", "laugh"), theme="party", bg="feast", trigger=GT + alive("master"), immediate=M, once=True)

    ev(204, ("Le saint de Hamadan", "The Saint from Hamadan"),
       ("Il vient de Hamadan, il ne dort jamais, et des charbons ardents ne le brûlent pas. Il l'a montré hier devant trois cents personnes. La marmite des offrandes a débordé. [disciple.GetFirstName|U] a ramassé un charbon après le départ de la foule. Il me l'a apporté : du liège teint, avec une braise au milieu, grosse comme un pois. « Il fait cela très bien », a-t-il dit, avec une espèce d'admiration triste.",
        "He comes from Hamadan, he never sleeps, and burning coals do not harm him. He proved it yesterday before three hundred people. The offering pot overflowed. After the crowd had gone, [disciple.GetFirstName] picked up one of the coals and brought it to me: dyed cork, with an ember in the middle, the size of a pea. \"He does it very well,\" he said, with a kind of sad admiration."),
       [
           opt("Refaire le tour moi-même, devant la même foule.", "Perform the trick myself, before the same crowd.",
               S.duel(204, "a", "intrigue", "decent_skill_rating", ("On rit, et le saint de Hamadan s'en va à pied", "People laugh, and the saint from Hamadan leaves on foot", T(20) + F(5) + "add_prestige = medium_prestige_gain\n"),
                      ("Vous vous brûlez. On vous croit moins saint que lui", "You burn yourself. They think you less holy than he is", T(5) + F(-10) + STRESS("minor"))), 40),
           opt("Le chasser la nuit, sans bruit.", "Drive him out at night, quietly.", F(-5) + T(10), 45),
           opt("La marmite nourrit deux cents pauvres. Qu'il continue.", "The pot feeds two hundred poor. Let him go on.", "add_gold = minor_gold_value\n" + F(15) + T(-20) + stress(honest="medium", deceitful="-minor"), 20),
       ], left=("root", "interested"), right=("scope:disciple", "sadness"), theme="intrigue", bg="market", trigger=GT + alive("disciple"), immediate=D, once=True)

    ev(205, ("La maison d'à côté", "The House Next Door"),
       ("Elles sont venues à neuf. La plus âgée tient une école de couture et connaît le Livre par cœur. Elle ne demande pas la permission de prier, qu'elle a depuis toujours : elle demande la maison d'à côté, qui est vide, et la moitié de la marmite. « Bistami disait d'une femme de Nishapur qu'il n'avait pas rencontré d'homme plus avancé qu'elle », rappelle-t-elle. [master.GetFirstName|U] se gratte la barbe. « C'est vrai, admet-il. Il l'a dit. »",
        "Nine of them came. The eldest runs a sewing school and knows the Book by heart. She is not asking for permission to pray, which she has always had: she is asking for the house next door, which is empty, and half the cooking pot. \"Bistami said of a woman of Nishapur that he had met no man further along than she,\" she reminds us. [master.GetFirstName|U] scratches his beard. \"It is true,\" he admits. \"He did say that.\""),
       [
           opt("La maison d'à côté, et toute une marmite.", "The house next door, and a whole pot.", pay("minor") + F(20) + T(-5) + stress(compassionate="-minor"), 45, "", can_pay("minor")),
           opt("La maison, si le cadi tient les clés.", "The house, if the qadi keeps the keys.", F(5) + T(15), 40),
           opt("Une autre année.", "Another year.", F(-10) + T(5), 25),
       ], left=("root", "thinking"), right=("scope:master", "shame"), theme="faith", bg="courtyard", trigger=GT + alive("master"), immediate=M, once=True)

    ev(206, ("Le professeur sans voix", "The Professor without a Voice"),
       ("[jurist.GetFirstName|U] avait la meilleure chaire de la ville. Mardi, devant ses élèves, il a ouvert la bouche et rien n'est venu. Les médecins n'ont rien trouvé. Il m'a écrit, puisqu'il ne peut plus parler : « Je leur enseignais comment on arrive. Je me suis aperçu que je n'étais jamais parti. » Il a donné ses livres, il a embrassé ses enfants, et il est assis devant la maison des soufis avec un petit sac, l'air terrifié.",
        "[jurist.GetFirstName|U] held the best chair in the city. On Tuesday, before his students, he opened his mouth and nothing came. The physicians have found nothing. He wrote to me, since he can no longer speak: \"I was teaching them how one arrives. I realized that I had never set out.\" He has given away his books, kissed his children, and is sitting in front of the Sufi lodge with a small bag, looking terrified."),
       [
           opt("L'accompagner jusqu'à la porte.", "Walk him to the door.", F(15) + T(15) + like("jurist", "grateful", 40) + flag("jurist_joined") + STRESS("minor", "loss"), 55),
           opt("Lui promettre qu'il retrouvera sa chaire, quand il voudra.", "Promise him that his chair will be waiting for him.", T(20) + like("jurist", "respect", 30) + flag("jurist_joined"), 45),
           opt("La ville a besoin de juges, pas d'un muet de plus.", "The city needs judges, not one more silent man.", T(-10) + F(-5) + like("jurist", "disappointed", -30), 15),
       ], left=("root", "worry"), right=("scope:jurist", "fear"), theme="learning", bg="courtyard", trigger=GT + alive("jurist"), immediate=J, once=True)

    ev(207, ("Le puits de Bab al-Tin", "The Well at Bab al-Tin"),
       ("On raconte que [disciple.GetFirstName] a posé la main sur le puits sec de Bab al-Tin et que l'eau est montée. Il me jure qu'il y cherchait son seau. L'eau est bien là, je l'ai vue ; il a plu tout l'hiver sur la montagne. Mais les femmes du quartier embrassent sa manche, et un aveugle attend devant sa cellule depuis deux jours. « Dites-leur, vous », me supplie-t-il.",
        "People say that [disciple.GetFirstName] laid a hand on the dry well at Bab al-Tin and that the water rose. He swears to me that he was looking for his bucket. The water is there all right, I have seen it; it rained all winter on the mountain. But the women of the quarter kiss his sleeve, and a blind man has been waiting outside his cell for two days. \"You tell them,\" he begs me."),
       [
           opt("Leur parler de la pluie sur la montagne.", "Tell them about the rain on the mountain.", T(20) + F(-10) + like("disciple", "grateful", 30), 45),
           opt("Lui dire que la pluie aussi vient de quelqu'un.", "Tell him that the rain, too, comes from someone.", F(20) + T(-10) + flag("disciple_miracle"), 40),
           opt("Envoyer l'aveugle chez mon médecin.", "Send the blind man to my physician.",
               S.chances(207, "c", (35, "", "Une cataracte. Il voit", "A cataract. He can see", F(15) + T(10) + flag("disciple_miracle")), (65, "", "Il reste aveugle, mais il a dîné", "He is still blind, but he has had dinner", T(5) + "add_piety = medium_piety_gain\n")), 40),
       ], left=("root", "laugh"), right=("scope:disciple", "fear"), theme="faith", bg="market", trigger=GT + alive("disciple"), immediate=D, once=True)

    ev(208, ("La ceinture des jeunes gens", "The Young Men's Girdle"),
       ("Ce sont des tisserands, des portefaix, deux bouchers et un voleur repenti depuis peu. Ils ont prêté serment à la maison : ne pas mentir, ne pas fuir, nourrir l'étranger. Ils portent des pantalons larges et une ceinture nouée par le maître. La nuit, ils font des rondes, et l'on dort mieux dans ce quartier que dans le mien. Mon chef de la garde me demande à qui, au juste, ils obéissent.",
        "They are weavers, porters, two butchers and a thief, only lately repentant. They have sworn an oath to the lodge: do not lie, do not flee, feed the stranger. They wear wide trousers and a girdle tied by the master. At night they walk the rounds, and people sleep better in that quarter than in mine. My captain of the guard asks me whom, exactly, they obey."),
       [
           opt("Porter la ceinture avec eux.", "Wear the girdle with them.", F(15) + cmod("oumma_sufi_brotherhood_modifier", 20) + stress(gregarious="-minor", arrogant="minor"), 45),
           opt("Ils obéiront au chef de la garde, comme tout le monde.", "They will obey the captain of the guard, like everyone else.", T(10) + F(-10) + "capital_county ?= { change_county_control = 15 }\n", 40),
           opt("Leur trouver une guerre.", "Find them a war.", F(5) + cmod("oumma_sufi_ribat_modifier", 10) + "add_prestige = medium_prestige_gain\n", 30, "", "is_at_war = yes\n"),
       ], left=("root", "interested"), theme="realm", bg="alley_night", trigger=GT, once=True)

    ev(209, ("Quarante jours sans pluie", "Forty Days without Rain"),
       ("Le blé jaunit debout. Toute la ville est sortie dans la plaine, les juges devant, les soufis derrière, les chrétiens et les juifs un peu plus loin, chacun avec ses livres. On a retourné les manteaux, comme il est d'usage. [master.GetFirstName|U] ne voulait pas venir. « Et s'il ne pleut pas ? » lui ai-je demandé. « Alors nous serons mouillés de honte, a-t-il dit. C'est déjà quelque chose. »",
        "The wheat is yellowing on the stalk. The whole city has gone out onto the plain, the judges in front, the Sufis behind, the Christians and the Jews a little farther off, each with their books. The cloaks were turned inside out, as custom requires. [master.GetFirstName|U] did not want to come. \"And if it does not rain?\" I asked him. \"Then we will be wet with shame,\" he said. \"That is something, at least.\""),
       [
           opt("Prier au premier rang, pieds nus.", "Pray in the front row, barefoot.",
               S.chances(209, "a", (45, "modifier = { add = 15 has_trait = zealous }", "Une goutte. Une autre. Puis on n'entend plus rien d'autre", "One drop. Another. Then nothing else can be heard", F(25) + T(15) + prosper(2) + "add_piety = major_piety_gain\n"),
                         (55, "", "Le ciel est resté bleu, et tout le monde vous regarde", "The sky stayed blue, and everyone is looking at you", F(-10) + prosper(-1))), 45),
           opt("Ouvrir les greniers avant de prier.", "Open the granaries before praying.", pay("medium") + F(10) + T(15) + prosper(1) + stress(generous="-medium", greedy="medium"), 45, poor("medium"), can_pay("medium")),
           opt("Regarder d'où vient le vent.", "Look where the wind is coming from.", T(-5) + XP("learning", 750), 25),
       ], left=("root", "prayer"), right=("scope:master", "worry"), theme="disaster", bg="farmland", trigger=GT + alive("master"), immediate=M, once=True)

    ev(210, ("L'homme à la supplique", "The Man with the Petition"),
       ("C'est ainsi qu'est mort Nizam al-Mulk, sur la route de Bagdad : un homme en habit de soufi, une supplique à la main, et le couteau dessous. Depuis, on fouille les manteaux de laine. Ce soir, un frère que personne ne connaît s'est avancé vers ma litière, un papier plié devant lui. [master.GetFirstName|U] a posé la main sur mon bras. Il a dit très vite : « Celui-là n'a pas les genoux d'un homme qui prie. »",
        "That is how Nizam al-Mulk died, on the road to Baghdad: a man dressed as a Sufi, a petition in his hand, and the knife beneath it. Since then, woolen cloaks have been searched. This evening, a brother nobody knows stepped toward my litter, a folded paper held out before him. [master.GetFirstName|U] laid a hand on my arm. He said, very quickly: \"That one does not have the knees of a man who prays.\""),
       [
           opt("Saisissez-le !", "Seize him!",
               S.duel(210, "a", "prowess", "decent_skill_rating", ("Le couteau tombe avant le papier", "The knife falls before the paper", T(5) + "add_prestige = medium_prestige_gain\nadd_dread = medium_dread_gain\n"),
                      ("Le papier tombe, et le couteau remonte", "The paper falls, and the knife comes up", "increase_wounds_no_death_effect = { REASON = fight }\n" + F(-5)), base=60), 55),
           opt("Prendre le papier.", "Take the paper.",
               S.chances(210, "b", (50, "", "C'était une vraie supplique. Il a mal aux genoux", "It was a real petition. He has bad knees", F(10) + T(5) + "add_piety = medium_piety_gain\n"),
                         (50, "", "[master.GetFirstName|U] se jette entre vous deux", "[master.GetFirstName|U] throws himself between you", "scope:master ?= { increase_wounds_no_death_effect = { REASON = fight } }\n" + F(20) + STRESS("major"))) + stress(brave="-minor", paranoid="major"), 25),
           opt("Désormais, plus de manteaux de laine devant moi.", "From now on, no more woolen cloaks in my presence.", F(-20) + T(5) + stress(paranoid="-minor", trusting="medium"), 30),
       ], left=("root", "fear"), right=("scope:master", "shock"), theme="murder_scheme", bg="alley_night", trigger=GT + "current_date >= 1092.11.1\n" + alive("master"), immediate=M, once=True)


def trial():
    ev = S.ev
    ev(250, ("Onze chefs d'accusation", "Eleven Charges"),
       ("Ils sont venus ensemble, ce qui n'arrive jamais : les juristes qui se détestent, le prédicateur du vendredi, l'inspecteur du marché. Le dossier est épais. Fausse prophétie, paroles interdites, femmes et hommes sous le même toit, moutons. On me demande de convoquer [master.GetFirstName] devant le grand cadi. On me rappelle aussi, avec tact, que l'on prie chaque vendredi pour moi, et que rien n'y oblige.",
        "They came together, which never happens: the jurists who loathe one another, the Friday preacher, the market inspector. The file is thick. False prophecy, forbidden words, men and women under one roof, sheep. They ask me to summon [master.GetFirstName] before the grand qadi. They also remind me, tactfully, that every Friday they pray for me, and that nothing obliges them to."),
       [
           opt("Un procès, donc. Public, et loyal.", "A trial, then. Public, and fair.", T(10) + "trigger_event = { id = oumma_sufi.0251 days = 12 }\n" + stress(just="-minor"), 50),
           opt("Jeter le dossier au feu.", "Throw the file into the fire.", F(20) + ulema(-15) + legit("medium_legitimacy_loss") + "add_dread = medium_dread_gain\nhidden_effect = { scope:story = { set_variable = { name = trust value = 25 } } }\n", 25, "modifier = { add = 25 has_trait = oumma_sufi }"),
           opt("Le faire partir cette nuit, avec une mule et du pain.", "Get him out tonight, with a mule and some bread.", F(-25) + T(20) + "scope:master ?= { move_to_pool = yes }\n" + "trigger_event = { id = oumma_sufi.0254 days = { 200 400 } }\n", 35),
       ], left=("root", "worry"), right=("scope:master", "personality_content"), theme="prison", bg="council_chamber", trigger=GT + alive("master"), immediate=M)
    ev(251, ("Prenez-moi d'abord", "Take Me First"),
       ("Le bourreau avait déjà étendu le cuir. C'est une précaution, m'avait-on dit. [disciple.GetFirstName|U] est sorti du rang, il s'est agenouillé sur le cuir et il a penché la tête. « Ce n'est pas ton tour », a dit le bourreau. « Je sais, a-t-il répondu. Mais mes frères y gagneront quelques instants, et je leur ai toujours préféré ce que j'avais de meilleur. » On raconte qu'al-Nuri a fait cela, jadis, à Bagdad. Le cadi a posé sa plume. Il me regarde.",
        "The executioner had already spread the leather. A precaution, I had been told. [disciple.GetFirstName|U] stepped out of the line, knelt on the leather and bowed his head. \"It is not your turn,\" said the executioner. \"I know,\" he answered. \"But my brothers will gain a few moments by it, and I have always given them the best of what I had.\" They say that al-Nuri did this once, in Baghdad. The qadi has laid down his pen. He is looking at me."),
       [
           opt("Que le cadi les interroge sur la loi, et sur rien d'autre.", "Let the qadi question them on the law, and on nothing else.",
               S.duel(251, "a", "learning", "average_skill_rating", ("« Si ceux-là sont des hérétiques, dit le cadi, il n'y a pas un croyant sur terre »", "\"If these are heretics,\" says the qadi, \"there is not one believer on earth\"", T(45) + F(20) + "add_piety = major_piety_gain\n" + legit("medium_legitimacy_gain")),
                      ("Le cadi demande une nuit de réflexion, puis une autre", "The qadi asks for a night to reflect, then another", T(20) + F(-5) + STRESS("medium")), base=55), 55),
           opt("Relevez-le. L'audience est terminée.", "Help him up. The hearing is over.", F(25) + T(15) + ulema(-10) + stress(compassionate="-medium"), 40),
           opt("Le maître seul. Les autres sont libres.", "The master alone. The others are free.", T(25) + F(-10) + "trigger_event = { id = oumma_sufi.0252 days = 30 }\n" + STRESS("medium") + stress(compassionate="major", callous="-minor"), 15),
       ], left=("root", "shock"), right=("scope:disciple", "prayer"), low=("scope:master", "sadness"), theme="prison", bg="courtyard", trigger=GT + alive("master"), immediate=M + D,
       variants=((f"NOT = {{ scope:story.var:disciple ?= {{ is_alive = yes }} }}",
                  "Le bourreau avait déjà étendu le cuir. C'est une précaution, m'avait-on dit. Un inconnu est sorti du rang, un vannier je crois, il s'est agenouillé sur le cuir et il a penché la tête. « Ce n'est pas ton tour », a dit le bourreau. « Je sais, a-t-il répondu. Mais mes frères y gagneront quelques instants. » On raconte qu'al-Nuri a fait cela, jadis, à Bagdad. Le cadi a posé sa plume. Il me regarde.",
                  "The executioner had already spread the leather. A precaution, I had been told. A stranger stepped out of the line, a basket weaver I believe, knelt on the leather and bowed his head. \"It is not your turn,\" said the executioner. \"I know,\" he answered. \"But my brothers will gain a few moments by it.\" They say that al-Nuri did this once, in Baghdad. The qadi has laid down his pen. He is looking at me."),))
    ev(252, ("La rose", "The Rose"),
       ("Il a marché jusqu'au gibet comme on va chez un ami, en regardant les gens. Les pierres ont commencé. Il ne disait rien. Puis quelqu'un qui l'avait aimé, et qui avait peur d'être vu à ne rien lancer, lui a jeté une rose. Alors il a gémi. « Les autres ne savent pas ce qu'ils font, a-t-il dit. Lui, il sait. » On racontait déjà cela de Hallaj. Je ne savais pas que l'histoire pouvait arriver deux fois. Le bourreau attend mon signe.",
        "He walked to the gibbet the way one walks to a friend's house, looking at the people. The stones began. He said nothing. Then someone who had loved him, and was afraid of being seen throwing nothing, tossed him a rose. At that, he groaned. \"The others do not know what they are doing,\" he said. \"He does.\" They already told this of Hallaj. I did not know that the story could happen twice. The executioner is waiting for my sign."),
       [
           opt("Lever la main. « Assez. »", "Raise my hand. \"Enough.\"", F(20) + T(-10) + legit("minor_legitimacy_loss") + "scope:master ?= { increase_wounds_no_death_effect = { REASON = fight } }\n" + stress(compassionate="-major", stubborn="medium"), 45, "ai_value_modifier = { ai_compassion = 0.5 }"),
           opt("Baisser la main.", "Lower my hand.", die("master", "death_execution") + flag("martyr") + cmod("oumma_sufi_ashes_modifier", 15) + "add_dread = major_dread_gain\n" + T(20) + "trigger_event = { id = oumma_sufi.0253 days = 40 }\n" + stress(compassionate="massive", callous="-minor"), 35),
           opt("Partir avant la fin.", "Leave before the end.", die("master", "death_execution") + flag("martyr") + cmod("oumma_sufi_ashes_modifier", 15) + F(10) + STRESS("major") + "trigger_event = { id = oumma_sufi.0253 days = 40 }\n", 25),
       ], left=("root", "grief"), right=("scope:master", "personality_content"), theme="death", bg="gallows", trigger=GT + alive("master"), immediate=M,
       variants=(("current_date < 922.4.1",
                  "Il a marché jusqu'au gibet comme on va chez un ami, en regardant les gens. Les pierres ont commencé. Il ne disait rien. Puis quelqu'un qui l'avait aimé, et qui avait peur d'être vu à ne rien lancer, lui a jeté une rose. Alors il a gémi. « Les autres ne savent pas ce qu'ils font, a-t-il dit. Lui, il sait. » Je crois que cette histoire-là sera racontée longtemps, avec d'autres noms. Le bourreau attend mon signe.",
                  "He walked to the gibbet the way one walks to a friend's house, looking at the people. The stones began. He said nothing. Then someone who had loved him, and was afraid of being seen throwing nothing, tossed him a rose. At that, he groaned. \"The others do not know what they are doing,\" he said. \"He does.\" I believe that this story will be told for a long time, with other names in it. The executioner is waiting for my sign."),))
    ev(253, ("L'eau qui parle", "The Water That Speaks"),
       ("On a jeté les cendres du haut du minaret, pour qu'il n'y ait pas de tombe. Le lendemain, le fleuve a monté. Quarante matins de suite, des gens sont venus sur la berge attendre son retour. Les libraires ont dû jurer de ne plus vendre ses paroles ; elles coûtent maintenant dix fois leur prix. Un mort que l'on ne peut enterrer nulle part, on le trouve partout.",
        "The ashes were thrown from the top of the minaret, so that there would be no tomb. The next day, the river rose. For forty mornings, people came to the bank to wait for his return. The booksellers had to swear never again to sell his words; they now cost ten times as much. A dead man who can be buried nowhere is found everywhere."),
       [
           opt("Laisser ces gens attendre sur la berge.", "Let the people wait on the bank.", F(35) + T(-5) + "capital_county ?= { change_county_control = -15 }\n", 40),
           opt("Acheter un exemplaire, en secret.", "Buy a copy, in secret.", pay("minor") + F(15) + XP("learning", 1000) + STRESS("medium", "loss"), 40, "", can_pay("minor")),
           opt("Vider la berge.", "Clear the bank.", F(-20) + "add_dread = major_dread_gain\n" + T(10) + "capital_county ?= { change_county_control = 10 }\n", 30),
       ], left=("root", "shame"), theme="faith", bg="docks", trigger=GT + has("martyr"))
    ev(254, ("Une lettre du Khurasan", "A Letter from Khurasan"),
       ("La mule est arrivée. C'est ce que dit la première ligne. [master.GetFirstName|U] enseigne à des bergers, au pied d'une montagne dont il a oublié de donner le nom. Il me remercie pour le pain, qui était un peu sec. « Vous m'avez sauvé, écrit-il, et vous avez perdu le reste. Je ne vous le reproche pas. Mais demandez-vous qui balaie la cour, à présent. »",
        "The mule arrived. So says the first line. [master.GetFirstName|U] is teaching shepherds at the foot of a mountain whose name he forgot to give. He thanks me for the bread, which was a little dry. \"You saved me,\" he writes, \"and you lost the rest. I do not hold it against you. But ask yourself who is sweeping the courtyard now.\""),
       [
           opt("Le faire revenir. Au grand jour.", "Bring him back. In broad daylight.", "scope:master ?= {\n\tif = {\n\t\tlimit = { is_alive = yes }\n\t\troot = { add_courtier = scope:master }\n\t}\n}\n" + F(25) + T(-15) + stress(brave="-minor"), 45),
           opt("Aller balayer la cour.", "Go and sweep the courtyard.", F(20) + T(5) + "add_piety = major_piety_gain\n" + stress(humble="-medium", arrogant="major"), 35),
           opt("Lui envoyer du meilleur pain.", "Send him better bread.", F(5) + T(5) + STRESS("minor", "loss"), 35),
       ], left=("root", "reading"), theme="faith", bg="study", trigger=GT + alive("master"), immediate=M)


def order():
    ev = S.ev
    ev(300, ("Le dernier mercredi", "The Last Wednesday"),
       ("[master.GetFirstName|U] a demandé qu'on ouvre la fenêtre du côté du figuier. Les frères se relayaient depuis trois nuits. Il leur a interdit de pleurer, puis il l'a permis à deux d'entre eux, les plus jeunes. Je lui ai demandé ce que nous ferions sans lui. « Le toit, a-t-il murmuré. Le toit de l'est. Il va pleuvoir. » J'ai cru longtemps que c'était une parabole. Il a plu dans la nuit, et le toit de l'est a cédé.",
        "[master.GetFirstName|U] asked for the window to be opened, on the side of the fig tree. The brothers had been taking turns for three nights. He forbade them to weep, then allowed it to two of them, the youngest. I asked him what we would do without him. \"The roof,\" he murmured. \"The east roof. It is going to rain.\" For a long time I took it for a parable. It rained that night, and the east roof gave way."),
       [
           opt("Laver son corps de mes mains.", "Wash his body with my own hands.", F(15) + "add_piety = major_piety_gain\n" + STRESS("medium") + stress(humble="-medium", arrogant="medium") + "hidden_effect = { scope:master ?= { if = { limit = { is_alive = yes } death = { death_reason = death_old_age } } } }\n" + phase(3), 50),
           opt("Réparer le toit.", "Mend the roof.", F(10) + T(10) + STRESS("minor", "loss") + stress(diligent="-medium") + "hidden_effect = { scope:master ?= { if = { limit = { is_alive = yes } death = { death_reason = death_old_age } } } }\n" + phase(3), 50),
       ], left=("root", "grief"), right=("scope:master", "sick"), theme="death", bg="bedchamber", trigger=GT, immediate=M,
       variants=(("scope:story = { has_variable = martyr }",
                  "Il n'y a pas eu de dernier mercredi, puisqu'il n'y a pas eu de lit, ni de fenêtre, ni de tombe. Les frères se sont réunis quand même, à l'heure de la leçon, et ils ont laissé sa place vide. Personne n'a parlé. Vers le soir, il s'est mis à pleuvoir, et le toit de l'est a cédé. Il répétait depuis un an qu'il fallait s'en occuper.",
                  "There was no last Wednesday, since there was no bed, and no window, and no tomb. The brothers met all the same, at the hour of the lesson, and left his place empty. Nobody spoke. Toward evening it began to rain, and the east roof gave way. He had been saying for a year that someone should see to it."),
                 ("NOT = { scope:story.var:master ?= { is_alive = yes } }",
                  "Un frère est venu me l'apprendre, en courant, et devant moi il n'a plus rien trouvé à dire. [master.GetFirstName|U] est mort. On l'a découvert assis, le dos au mur, comme quelqu'un qui écoute. J'ai demandé s'il avait laissé un message. « Hier, il parlait du toit de l'est, a dit le frère. Il disait qu'il allait pleuvoir. » Il a plu dans la nuit, et le toit de l'est a cédé.",
                  "A brother came running to tell me, and once in front of me found nothing to say. [master.GetFirstName|U] is dead. They found him seated, his back to the wall, like someone listening. I asked whether he had left a message. \"Yesterday he was talking about the east roof,\" said the brother. \"He said that it was going to rain.\" It rained that night, and the east roof gave way.")))

    ev(301, ("À qui le manteau ?", "Whose Is the Cloak?"),
       ("Il est posé au milieu de la salle, plié, plus de pièces que de laine. Celui qui le portera dira les règles, et ceux qui viendront après réciteront son nom à la suite des autres, jusqu'au Prophète. Le fils du maître est arrivé de loin, avec des bagages ; il a son nez, et rien d'autre de lui. [disciple.GetFirstName|U] balaie, le dos tourné. Et depuis un moment, je m'en aperçois, c'est moi que certains regardent.",
        "It lies in the middle of the hall, folded, more patches than wool. Whoever wears it will speak the rules, and those who come after will recite that name after the others, all the way back to the Prophet. The master's son has arrived from far away, with luggage; he has his father's nose, and nothing else of his. [disciple.GetFirstName|U] is sweeping, his back turned. And I notice that, for a while now, some of them have been looking at me."),
       [
           opt("Le poser sur les épaules de celui qui balaie.", "Lay it on the shoulders of the one who sweeps.", F(25) + T(5) + like("disciple", "grateful", 50) + flag("cloak_disciple"), 55, "", alive("disciple")),
           opt("Au fils. Un sang, une maison, et moins de disputes.", "To the son. One blood, one house, and fewer quarrels.", T(15) + F(-10) + flag("cloak_son"), 35),
           opt("Le prendre.", "Take it.", F(5) + T(-15) + SUFI + "add_prestige = major_prestige_gain\n" + flag("cloak_mine") + S.tip("cloak", "Vous gardez le manteau du maître.", "You keep the master's cloak.",
               artifact(S, "oumma_sufi_cloak", "miscellaneous", "fabric_roll", 60, ("Le manteau du maître", "The Master's Cloak"),
                        ("Plus de pièces que de laine. Chaque pièce vient d'un vêtement que quelqu'un a quitté.", "More patches than wool. Each patch comes from a garment that someone left behind."))) + stress(humble="major", arrogant="-medium"), 20, "ai_value_modifier = { ai_greed = 0.3 }"),
           opt("Le laisser au milieu. Que personne ne le porte.", "Leave it in the middle. Let nobody wear it.", F(-5) + T(10) + flag("cloak_none"), 20),
       ], left=("root", "thinking"), right=("scope:disciple", "sadness"), theme="faith", bg="relaxing_room", trigger=GT, immediate=D)

    ev(302, ("La coupole", "The Dome"),
       ("Il avait demandé une pierre sans nom. Les maçons du quartier ont commencé une coupole sans demander à personne, le soir, après le travail. Ils en sont à mi-hauteur et il n'y a plus de briques. [jurist.GetFirstName|U] me rappelle que l'on ne bâtit pas sur les tombes, que c'est écrit. Il a apporté la page. Il a aussi apporté, je l'ai vu, un petit sac de clous.",
        "He had asked for a stone without a name. The masons of the quarter began a dome without asking anyone, in the evenings, after work. They have reached half its height and there are no bricks left. [jurist.GetFirstName|U] reminds me that one does not build over graves, that it is written. He has brought the page. He has also brought, I noticed, a small bag of nails."),
       [
           opt("Fournir les briques.", "Provide the bricks.", pay("medium") + F(20) + T(-5) + county("oumma_sufi_shrine_modifier") + "add_piety = medium_piety_gain\n", 50, poor("medium"), can_pay("medium")),
           opt("Démonter la coupole, et planter un figuier.", "Take down the dome, and plant a fig tree.", T(25) + F(-10), 35),
           opt("La laisser à mi-hauteur. Le ciel fera le reste.", "Leave it at half height. The sky will do the rest.", F(10) + T(10) + "add_piety = medium_piety_gain\n", 30),
       ], left=("root", "thinking"), right=("scope:jurist", "personality_honorable"), theme="faith", bg="courtyard", trigger=GT + hasnt("martyr") + alive("jurist"), immediate=J, once=True)

    ev(303, ("Les pèlerins de la petite porte", "Pilgrims at the Small Gate"),
       ("Ils viennent de villages qui ne sont sur aucune carte. Ils nouent un ruban, demandent un enfant, une vache guérie, un mari moins bavard. Les aubergistes ont triplé leurs prix. Un marchand vend de la terre de la tombe en petits sacs ; mon intendant a calculé qu'il en a déjà vendu davantage que la tombe n'en contient.",
        "They come from villages that are on no map. They tie a ribbon, ask for a child, for a cow to be cured, for a husband who talks less. The innkeepers have tripled their prices. A merchant is selling earth from the grave in little bags; my steward has worked out that he has already sold more of it than the grave contains."),
       [
           opt("Taxer les auberges, et nourrir les pèlerins avec.", "Tax the inns, and feed the pilgrims with it.", "add_gold = medium_gold_value\n" + F(10) + stress(just="-minor"), 45),
           opt("Chasser le marchand de terre.", "Drive out the seller of earth.", T(15) + F(-5), 40),
           opt("Nouer un ruban, un soir, sans témoin.", "Tie a ribbon, one evening, unseen.", F(10) + STRESS("major", "loss") + stress(cynical="medium"), 35),
       ], left=("root", "personality_content"), theme="travel", bg="holy_site_generic", trigger=GT, once=True)

    ev(304, ("Deux marmites", "Two Cooking Pots"),
       ("Il y a maintenant deux maisons. Celle du figuier, où l'on chante, et celle du pont, où l'on trouve que celle du figuier chante trop. Les deux récitent les mêmes noms, jusqu'à l'avant-dernier. Vendredi, une dispute sur le tambour a fini à coups de louche. Chacune des maisons m'a envoyé quelqu'un, en même temps. Ils sont assis dans l'antichambre et se passent le sel sans se regarder.",
        "There are now two lodges. The one with the fig tree, where they chant, and the one by the bridge, where they find that the fig tree chants too much. Both recite the same names, down to the last but one. On Friday a quarrel over the drum ended in blows with a ladle. Each lodge sent someone to me, at the same time. They are sitting in the antechamber, passing the salt without looking at each other."),
       [
           opt("Une seule marmite. Je tiendrai la louche.", "A single pot. I will hold the ladle.",
               S.duel(304, "a", "diplomacy", "average_skill_rating", ("Ils mangent ensemble, et trouvent le même défaut à votre soupe", "They eat together, and find the same fault with your soup", F(20) + T(10)),
                      ("Il y a désormais trois maisons", "There are now three lodges", F(-15))), 45),
           opt("Deux maisons, deux waqfs. Que Dieu compte.", "Two lodges, two endowments. Let God do the counting.", pay("medium") + F(20) + ulema(5), 35, poor("medium"), can_pay("medium")),
           opt("Le figuier a raison.", "The fig tree is right.", F(15) + T(-15), 25),
           opt("Le pont a raison.", "The bridge is right.", T(20) + F(-10), 30),
       ], left=("root", "eyeroll"), theme="unfriendly", bg="courtyard", trigger=GT, once=True)

    ev(305, ("Ceux qui partent", "Those Who Leave"),
       ("Ils sont quatre. Ils ont une gourde, une aiguille, un peigne, et un âne qu'ils appellent le Cadi. L'un parle la langue des montagnes, l'autre a été tisserand, le troisième soigne les moutons. « Et le quatrième ? » « Il écoute bien », m'a-t-on répondu. Ils ne vont pas prêcher, disent-ils. Ils vont habiter quelque part, et attendre qu'on leur pose une question.",
        "There are four of them. They have a gourd, a needle, a comb, and a donkey they call the Qadi. One speaks the language of the mountains, another used to be a weaver, the third heals sheep. \"And the fourth?\" \"He is a good listener,\" I was told. They are not going to preach, they say. They are going to live somewhere, and wait for someone to ask them a question."),
       [
           opt("Vers ceux de mes villages qui ne prient pas comme nous.", "To those of my villages that do not pray as we do.", S.tip("mission", "Un comté non musulman de votre royaume adopte peu à peu votre foi.", "A non-Muslim county of your realm comes to share your faith.", "oumma_sufi_mission_effect = yes\n") + F(15) + "add_piety = major_piety_gain\n", 60, "", "any_sub_realm_county = { NOT = { religion = religion:islam_religion } }\n"),
           opt("Vers la steppe. Il y a des tentes jusqu'au bout du monde.", "To the steppe. There are tents all the way to the end of the world.", F(20) + "add_prestige = major_prestige_gain\n", 40),
           opt("Rebaptisez au moins l'âne.", "At least rename the donkey.", T(10) + F(5), 30),
       ], left=("root", "personality_content"), theme="travel", bg="wilderness", trigger=GT, once=True)

    ev(306, ("Le coffre des pauvres", "The Poor Men's Coffer"),
       ("La maison des pauvres est devenue riche. Cela s'est fait sans que personne le veuille : un moulin légué, un verger, les bougies, un hammam. Le nouveau maître a un cheval, puis deux. Mon trésorier a fait le compte sur une seule page et l'a posée devant moi, sans commentaire, avec le compte de mes propres coffres à côté. Le leur est le plus long.",
        "The poor men's house has become rich. It happened without anyone wishing it: a mill left in a will, an orchard, the candles, a bathhouse. The new master has a horse, then two. My treasurer reckoned it all up on a single page and laid it before me without comment, beside the account of my own coffers. Theirs is the longer one."),
       [
           opt("Emprunter. On rendra.", "Borrow some. It will be repaid.", "add_gold = major_gold_value\n" + F(-20) + T(-10) + ulema(-10) + stress(honest="medium", greedy="-medium"), 30, "modifier = { add = 40 short_term_gold < 0 }"),
           opt("Lui prendre un cheval et le donner au portier.", "Take one of the horses and give it to the doorkeeper.", F(20) + stress(just="-minor"), 40),
           opt("Un hôpital, avec leur or et mon terrain.", "A hospital, with their gold and my land.", T(20) + F(5) + prosper(2) + "add_piety = medium_piety_gain\n", 45),
       ], left=("root", "personality_greedy"), theme="stewardship", bg="study", trigger=GT, once=True)

    ev(307, ("Il a passé le seuil", "He Crossed the Threshold"),
       ("L'homme a tué, il ne le nie pas. Mes gardes l'ont poursuivi jusqu'à la porte de la maison, et là ils se sont arrêtés, comme s'il y avait eu un fleuve. Personne ne leur avait jamais dit qu'ils ne pouvaient pas entrer. [disciple.GetFirstName|U] est sorti leur porter de l'eau. « Il mange, a-t-il dit. Après, nous parlerons. » La famille du mort attend devant mon palais, sans bruit.",
        "The man has killed; he does not deny it. My guards chased him to the door of the lodge, and there they stopped, as if there had been a river. Nobody had ever told them that they could not go in. [disciple.GetFirstName|U] came out to bring them water. \"He is eating,\" he said. \"Afterward, we will talk.\" The dead man's family is waiting outside my palace, making no sound."),
       [
           opt("Payer le prix du sang, si la famille l'accepte.", "Pay the blood price, if the family will accept it.", pay("medium") + F(15) + T(10) + stress(compassionate="-minor", vengeful="medium"), 45, poor("medium"), can_pay("medium")),
           opt("La justice passe toutes les portes.", "Justice walks through every door.", F(-25) + T(20) + legit("medium_legitimacy_gain") + stress(just="-medium"), 40),
           opt("Le seuil est un asile. Que ce soit la loi.", "The threshold is a sanctuary. Let that be the law.", F(25) + T(-20) + legit("minor_legitimacy_loss"), 25),
       ], left=("root", "personality_honorable"), right=("scope:disciple", "personality_compassionate"), theme="realm", bg="alley_day", trigger=GT + alive("disciple"), immediate=D, once=True)

    ev(308, ("Un pas sur le toit", "A Footstep on the Roof"),
       ("Cette nuit, j'ai entendu marcher au-dessus de moi. Un pas lent, lourd, qui cherche. J'ai su tout de suite, et j'ai demandé quand même : « Qui est là ? » Rien n'a répondu. Au bout d'un moment, j'ai compris que c'était mon tour de parler. J'ai des héritiers. J'ai des dettes, des scribes, une guerre toujours en retard. J'ai aussi, dans un coffre, un vieux manteau brun.",
        "Last night I heard footsteps above me. A slow, heavy step, looking for something. I knew at once, and I asked all the same: \"Who is there?\" Nothing answered. After a while, I understood that it was my turn to speak. I have heirs. I have debts, scribes, a war that is always running late. I also have, in a chest, an old brown cloak."),
       [
           opt("Mettre le manteau, laisser l'anneau sur la table, et sortir par la petite porte.", "Put on the cloak, leave the ring on the table, and go out through the small gate.",
               SUFI + F(40) + T(15) + "house ?= { add_house_modifier = { modifier = oumma_sufi_order_modifier years = 60 } }\n" + S.tip("leave", "Vous renoncez au pouvoir. Votre héritier vous succède.", "You give up your throne. Your heir succeeds you.", "depose = yes\n") + stress(ambitious="massive", content="-massive"), 0),
           opt("Dire au toit que je gouverne encore, et que c'est une façon de chercher.", "Tell the roof that I still govern, and that this too is a way of searching.", F(10) + T(5) + "add_piety = major_piety_gain\n" + STRESS("medium", "loss"), 60),
           opt("Faire monter les gardes.", "Send the guards up.", F(-10) + STRESS("medium"), 20),
       ], left=("root", "fear"), theme="crown", bg="bedchamber", trigger=GT + has("heard_camel") + "is_ai = no\nexists = player_heir\n", once=True)

    # Les fins ------------------------------------------------------------------------
    great = "scope:story = {\n\tvar:fervor >= 60\n\tvar:trust >= 45\n}\n"
    ev(390, ("La liste des noms", "The List of Names"),
       ("Un voyageur s'est arrêté pour la nuit. Il venait d'une ville dont je n'ai jamais su dire le nom. Au moment du repas, il a fermé les yeux et récité la chaîne, comme ils font tous : celui qui l'a reçue de celui qui l'a reçue. Au bout, il y avait [master.GetFirstName]. Il l'a dit sans savoir que je l'avais connu. Je me suis demandé s'il fallait lui raconter le coussin et le chat. La maison est petite, le toit tient, on y mange chaque soir.",
        "A traveler stopped for the night. He came from a city whose name I have never been able to pronounce. When the meal was served, he closed his eyes and recited the chain, as they all do: he who received it from him who received it. At the end of it was [master.GetFirstName]. He said it without knowing that I had known him. I wondered whether to tell him about the cushion and the cat. The lodge is small, the roof holds, and people eat there every evening."),
       [
           opt("Lui raconter le chat.", "Tell him about the cat.", STRESS("major", "loss") + "add_piety = major_piety_gain\n" + housemod("oumma_sufi_small_order_modifier", 80) + SUFI + END, 50),
           opt("Remettre du pain, et ne rien dire.", "Pass the bread, and say nothing.", "add_piety = massive_piety_gain\n" + housemod("oumma_sufi_small_order_modifier", 80) + stress(humble="-medium") + END, 50),
       ], left=("root", "personality_content"), theme="faith", bg="relaxing_room", trigger=GT, immediate=M,
       variants=((great,
                  "On m'a apporté une carte. Le cartographe avait eu l'idée d'y marquer d'un point chaque maison où l'on récite le nom de [master.GetFirstName]. Il y en a dans des ports, dans des oasis, au bord de fleuves où aucun de mes soldats n'ira jamais. Des juges en sortent, et des tisserands. Aucun de ces points ne m'obéit. Je les ai comptés deux fois, avec la fierté idiote de quelqu'un qui aurait, un soir, prêté un coussin.",
                  "They brought me a map. The mapmaker had had the idea of marking with a dot every lodge where the name of [master.GetFirstName] is recited. There are some in harbors, in oases, on the banks of rivers where no soldier of mine will ever go. Judges come out of them, and weavers. Not one of those dots obeys me. I counted them twice, with the foolish pride of someone who, one evening, lent a cushion."),))
    # Un effet commun aux deux choix : le grand ordre.
    S.events[-1] = S.events[-1].replace("\timmediate = {\n", "\timmediate = {\n\t\tif = {\n\t\t\tlimit = {\n\t\t\t\tscope:story = {\n\t\t\t\t\tvar:fervor >= 60\n\t\t\t\t\tvar:trust >= 45\n\t\t\t\t}\n\t\t\t}\n"
                                        "\t\t\thouse ?= { add_house_modifier = { modifier = oumma_sufi_order_modifier years = 150 } }\n\t\t\tadd_prestige = massive_prestige_gain\n\t\t}\n", 1)
    ev(392, ("Plus personne sur le tapis", "Nobody Left on the Carpet"),
       ("Il n'y a pas eu de drame. Un soir, ils étaient trente, puis douze, puis un seul, qui était sourd et venait pour la soupe. On a roulé le tapis. En dessous, la pierre était plus claire, un grand rectangle propre, exactement de la taille de ce qui avait eu lieu ici.",
        "There was no drama. One evening there were thirty of them, then twelve, then only one, who was deaf and came for the soup. The carpet was rolled up. Beneath it the stone was paler, a large clean rectangle, exactly the size of what had taken place here."),
       [
           opt("Garder le tapis roulé dans ma chambre.", "Keep the carpet, rolled up in my room.", STRESS("medium") + "add_piety = medium_piety_gain\n", 50),
           opt("Donner le tapis au sourd.", "Give the carpet to the deaf man.", STRESS("minor", "loss") + "add_piety = medium_piety_gain\n", 50),
       ], left=("root", "sadness"), theme="faith", bg="relaxing_room")


def main():
    scripts()
    opening()
    circle()
    lodge()
    trial()
    order()
    S.write_events("events/oumma_sufi_events.txt")
    write_loc(S.L, NS)
    print("soufis écrits :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
