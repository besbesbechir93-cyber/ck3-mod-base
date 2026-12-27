"""Récit « La Maison des livres » (0.16.0) : une cour de lettrés, sa bibliothèque et ses reliques.

Modèles : les soirées de Sayf al-Dawla à Alep (945-967), la bibliothèque d'al-Hakam II à Cordoue, le pari sur le poison de
Hunayn ibn Ishaq, la cinquième corde de Ziryab, les quatre cents chameaux du vizir Ibn Abbad, l'ingénieur du Nil qui feint la
folie, la sandale d'al-Mahdi, le Chahnameh payé en argent. Beaucoup sont des anecdotes des recueils d'adab : elles arrivent ici
à des personnages de la partie, jamais à leurs héros d'origine.

    python3 tools/gen/v13/gen_court_story.py
"""
from tale import (END, STRESS, XP, Tale, alive, artifact, beat, block, can_pay, cmod, county, cycle, decision, flag, has, hasnt, housemod, legit, like,
                  opt, pay, pool, poor, prosper, pulse, ref, stress, ulema, ulema_texts, write_loc)

NS = "oumma_court"
KEY = "oumma_story_court"
S = Tale(NS, "gen_court_story.py", {
    "books": ("Livres", "Books", 1, ""),
    "shine": ("Éclat", "Brilliance", 1, ""),
}, KEY)
B = lambda n: S.g("books", n)   # noqa: E731
E = lambda n: S.g("shine", n)   # noqa: E731
GT = S.GT
POET, COPY, TRAD = ref("poet"), ref("copyist"), ref("translator")


def keep(tag, key, visuals, wealth, name, desc):
    return S.tip(tag, f"Vous gardez : {name[0].lower() if name[0].startswith(('Le ', 'La ', 'Un ', 'Une ')) else name[0]}.", f"You keep: {name[1]}.",
                 artifact(S, key, "miscellaneous", visuals, wealth, name, desc))


def scripts():
    fig = cycle(S, KEY, "oumma_story_court", "study", [("books", 20), ("shine", 20)], ("poet", "copyist", "translator"), "",
                """if = {
	limit = { story_owner.player_heir ?= { is_alive = yes is_landed = yes oumma_is_muslim_trigger = yes NOT = { any_owned_story = { story_type = oumma_story_court } } } }
	make_story_owner = story_owner.player_heir
	story_owner = { trigger_event = { id = oumma_court.0090 days = 25 } }
}
else = { end_story = yes }
""", "oumma_court_upkeep_effect = yes\n", [
                    pulse("150 260", [
                        ("var:beats = 0", beat("oumma_court.0010")),
                        ("var:beats = 1", beat("oumma_court.0011")),
                        ("var:beats = 2", beat("oumma_court.0012")),
                        ("var:beats >= 14", "story_owner = { trigger_event = oumma_court.0310 }\n"),
                        ("var:beats >= 5\nvar:books >= 50\nNOT = { has_variable = threat }", "set_variable = { name = threat value = yes years = 6 }\n" + beat("oumma_court_threat_events")),
                        ("has_variable = path_evenings\nvar:beats < 11", beat("oumma_court_evening_events")),
                        ("has_variable = path_relics\nvar:beats < 9", beat("oumma_court_relic_events")),
                        ("always = yes", beat("oumma_court_book_events")),
                    ])])
    S.put("common/scripted_effects/oumma_court_effects.txt", fig + S.companions() + S.starter(8) + """
# scope = récit, chaque mois. Une maison qu'on ne nourrit pas perd de son éclat.
oumma_court_upkeep_effect = {
	save_scope_as = story
	oumma_court_figures_effect = yes
	if = {
		limit = { story_owner = { employs_court_position = oumma_khazin_court_position } }
		change_variable = { name = shine subtract = 0.15 }
	}
	else = { change_variable = { name = shine subtract = 0.3 } }
	clamp_variable = { name = shine min = 0 max = 100 }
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
	else_if = {
		limit = {
			var:beats >= 4
			var:shine <= 1
		}
		story_owner = { trigger_event = oumma_court.0320 }
		end_story = yes
	}
	else_if = {
		limit = {
			var:books >= 80
			var:shine >= 65
		}
		var:poet ?= { save_scope_as = poet }
		story_owner = { trigger_event = oumma_court.0300 }
		end_story = yes
	}
}
""")
    S.put("common/scripted_triggers/oumma_court_triggers.txt", """
# scope = souverain qui peut ouvrir une maison des livres.
oumma_court_host_trigger = {
	is_landed = yes
	highest_held_title_tier >= tier_county
	oumma_is_muslim_trigger = yes
	NOT = { any_owned_story = { story_type = oumma_story_court } }
}
""")
    dec = decision(S, "oumma_court_open_decision", ("Ouvrir une maison des livres", "Open a House of Books"),
                   ("Une salle, des lampes, du papier de Samarcande, et des gens qui ne s'entendent sur rien. Les grandes cours de l'islam ont commencé ainsi. Certaines ont même continué.",
                    "A room, lamps, paper from Samarkand, and people who agree on nothing. The great courts of Islam began this way. Some of them even went on."),
                   ("Commencer le récit d'une cour de lettrés", "Begin the story of a court of letters"), ("Allumer les lampes", "Light the Lamps"),
                   "oumma_court_host_trigger = yes\n", "trigger_event = oumma_court.0001\n", cost="gold = medium_gold_value", years=10, ai=0, picture="decision_erudition", sort=89,
                   ai_mods="modifier = {\n\tadd = 12\n\tNOT = { has_global_variable = oumma_court_recent }\n\toumma_story_room_trigger = yes\n\thighest_held_title_tier >= tier_duchy\n\tlearning >= high_skill_rating\n}\n"
                           "modifier = {\n\tadd = 8\n\tNOT = { has_global_variable = oumma_court_recent }\n\toumma_story_room_trigger = yes\n\thighest_held_title_tier >= tier_kingdom\n}\n")
    dec += decision(S, "oumma_court_evening_decision", ("Donner une soirée", "Hold an Evening"),
                    ("Des coussins, de la glace pilée, un sujet de dispute. Le protocole s'arrête à la porte, la mémoire non.", "Cushions, crushed ice, a subject to quarrel over. Protocol stops at the door; memory does not."),
                    ("Réunir poètes, musiciens et mauvaises langues", "Gather poets, musicians and sharp tongues"), ("Faire porter les invitations", "Send Out the Invitations"),
                    S.owns("var:beats >= 1"), S.find() + "trigger_event = { on_action = oumma_court_evening_events }\n", cost="gold = minor_gold_value", years=2, ai=40, picture="decision_social", sort=88)
    dec += decision(S, "oumma_court_buyers_decision", ("Envoyer des acheteurs de livres", "Send Out Book Buyers"),
                    ("Le Caire, Bagdad, Constantinople. Ils ont ordre de ne pas marchander devant un auteur vivant.", "Cairo, Baghdad, Constantinople. They are under orders not to haggle in front of a living author."),
                    ("Faire venir des livres rares", "Bring in rare books"), ("Leur confier la bourse", "Hand Them the Purse"),
                    S.owns("var:beats >= 1"), S.find() + "trigger_event = { on_action = oumma_court_book_events }\n", cost="gold = medium_gold_value", years=2, ai=30, picture="decision_erudition", sort=87)
    dec += decision(S, "oumma_court_waqf_decision", ("Donner la bibliothèque en waqf", "Endow the Library as a Waqf"),
                    ("Ce qui est donné à Dieu ne se vend pas, ne s'hérite pas et ne se confisque pas, en principe.", "What is given to God cannot be sold, inherited or confiscated, in principle."),
                    ("Mettre les livres à l'abri de vos héritiers", "Put the books beyond the reach of your heirs"), ("Sceller l'acte", "Seal the Deed"),
                    S.owns("var:beats >= 3"), S.find() + "trigger_event = oumma_court.0301\n",
                    valid=S.need("books_60", "La jauge des livres atteint 60", "Books are at least 60", "var:books >= 60"), cost="gold = major_gold_value", years=0, ai=30, picture="decision_personal_religious", sort=86)
    S.put("common/decisions/oumma_court_decisions.txt", "\n" + dec)
    S.texts(
        (KEY, "La Maison des livres", "The House of Books"),
        (KEY + "_desc", "Vous avez réuni sous un même toit un poète, un copiste, un traducteur et beaucoup de papier. Aucun des quatre ne supporte bien l'humidité.",
         "You have gathered under one roof a poet, a copyist, a translator and a great deal of paper. None of the four copes well with damp."),
        (NS + "_story_info", "Les livres comptent ce que la maison possède et comprend. L'éclat dit ce que le monde en pense ; il baisse un peu chaque mois, deux fois moins vite avec un gardien des livres à la cour, et une maison sans éclat se vide. À 80 livres et 65 d'éclat, votre cour entre dans la légende. À 60 livres, vous pouvez donner la bibliothèque en waqf pour qu'elle vous survive. Ce récit passe à votre héritier, qu'il aime lire ou non.",
         "Books count what the house owns and understands. Brilliance is what the world thinks of it; it fades a little every month, half as fast with a Keeper of the Books at court, and a house without brilliance empties out. With 80 books and 65 brilliance, your court enters legend. With 60 books, you can endow the library as a waqf so that it outlives you. This story passes to your heir, whether they like reading or not."),
        (NS + "_figures_label", "Les gens de la maison", "The People of the House"),
        (NS + "_books_label", "Livres", "Books"),
        (NS + "_books_label_tt", "Achetés, copiés, traduits, et parfois rendus.", "Bought, copied, translated, and sometimes returned."),
        (NS + "_shine_label", "Éclat", "Brilliance"),
        (NS + "_shine_label_tt", "Ce que l'on raconte de vos soirées dans les villes où vous n'irez jamais.", "What is said of your evenings in cities you will never visit."),
        (NS + "_start_tt", "Le récit « La Maison des livres » commence.", "The story \"The House of Books\" begins."),
    )
    ulema_texts(S)
    S.modifiers("common/modifiers/oumma_court_modifiers.txt", tuple(
        r if r[5] else r[:5] + ("Un trésor de la Maison des livres.", "A treasure of the House of Books.") for r in MODS))
    S.put("common/on_action/oumma_court_on_actions.txt", "\n" + "\n".join((
        pool("oumma_court_evening_events", *((100, f"oumma_court.{n:04d}") for n in (100, 101, 102, 103, 104, 105, 106, 107)), (40, "oumma_court.0108")),
        pool("oumma_court_book_events", *((100, f"oumma_court.{n:04d}") for n in (120, 121, 122, 123, 124, 125, 126, 127, 128, 129)), (40, "oumma_court.0130")),
        pool("oumma_court_relic_events", *((150, f"oumma_court.{n:04d}") for n in (140, 141, 142, 143)), *((50, f"oumma_court.{n:04d}") for n in (101, 121, 124, 128, 130))),
        pool("oumma_court_threat_events", *((100, f"oumma_court.{n:04d}") for n in (200, 201, 202, 203))),
    )))


MODS = (
    ("oumma_court_elegant_modifier", "diplomacy_positive", "diplomacy = 1\nmonthly_prestige = 0.5\ncourtier_and_guest_opinion = 10", "Cour élégante", "Court of Elegance",
     "On y mange peu, on y parle bien, et l'on ne s'y cure pas les dents.", "One eats little, speaks well, and does not pick one's teeth."),
    ("oumma_court_mocked_modifier", "prestige_negative", "monthly_prestige_gain_mult = -0.15\ndiplomacy = -1", "Vers satiriques", "Satirical Verses",
     "Ils sont injustes, ils sont excellents, et les enfants les chantent.", "They are unfair, they are excellent, and the children sing them."),
    ("oumma_court_scholar_modifier", "learning_positive", "learning = 2\nmonthly_learning_lifestyle_xp_gain_mult = 0.15", "Nuits de lecture", "Nights of Reading",
     "Le lampiste se plaint de l'huile.", "The lamplighter complains about the oil."),
    ("oumma_court_golden_modifier", "prestige_positive", "monthly_prestige = 1.5\nlearning = 2\ndiplomacy = 2\ncourtier_and_guest_opinion = 15", "La cour dont on parle", "The Court They Speak Of",
     "Dans deux siècles, un professeur ennuyeux dira votre nom avec émotion.", "Two centuries from now, a dull professor will say your name with emotion."),
    ("oumma_court_library_modifier", "learning_positive", "prosperity_growth_factor = 0.2\npopular_opinion_add = 5", "Bibliothèque ouverte à tous", "Library Open to All",
     "Papier et encre fournis. Ne pas corner les pages.", "Paper and ink provided. Do not fold the corners."),
    ("oumma_court_house_modifier", "learning_positive", "learning = 1\nmonthly_prestige = 0.3", "Maison de lecteurs", "House of Readers",
     "On y apprend à lire avant d'apprendre à commander, ce qui prend plus de temps.", "Here one learns to read before learning to command, which takes longer."),
    ("oumma_court_healed_modifier", "health_positive", "health = 0.5\nstress_gain_mult = -0.1", "Soigné par un enfant prodige", "Healed by a Prodigy",
     "Il avait dix-sept ans, et il avait raison.", "He was seventeen, and he was right."),
    ("oumma_court_baraka_modifier", "piety_positive", "monthly_piety = 1\nclergy_opinion = 10\nmonthly_legitimacy_add = 0.2", "Gardien de la relique", "Keeper of the Relic",
     "On vient la voir de loin. Vous aussi, parfois, la nuit.", "They come from far away to see it. So do you, sometimes, at night."),
    ("oumma_court_canal_modifier", "stewardship_positive", "prosperity_growth_factor = 0.15\nall_tax_mult = 0.1", "Le canal de l'ingénieur", "The Engineer's Canal",
     "Il est plus court que prévu. Il fonctionne.", "It is shorter than planned. It works."),
    ("oumma_court_sandal_modifier", "piety_positive", "monthly_piety = 0.5\nclergy_opinion = 5", "La sandale", "The Sandal", "", ""),
    ("oumma_court_leaf_modifier", "piety_positive", "monthly_piety_gain_mult = 0.15\nmonthly_legitimacy_add = 0.1", "Le feuillet", "The Leaf", "", ""),
    ("oumma_court_songs_modifier", "learning_positive", "monthly_prestige = 0.7\ndiplomacy = 1", "Le Livre des chansons", "The Book of Songs", "", ""),
    ("oumma_court_epic_modifier", "prestige_positive", "monthly_prestige = 1\nmartial = 1", "L'épopée des anciens rois", "The Epic of the Ancient Kings", "", ""),
    ("oumma_court_devices_modifier", "learning_positive", "learning = 1\nstress_gain_mult = -0.05", "Le Livre des mécanismes", "The Book of Devices", "", ""),
)


def opening():
    ev = S.ev

    def start(p):
        return f"oumma_court_start_effect = {{ PATH = {p} }}\n"

    ev(1, ("Une salle vide", "An Empty Room"),
       ("C'était un magasin à selles. On l'a balayé, blanchi, et l'on a percé une fenêtre au nord, parce que la lumière du nord ne mange pas l'encre. Il y a une table. Il y a quarante lampes. Mon intendant a tout noté, et il attend, la plume en l'air, que je lui dise à quoi cela va servir.",
        "It used to be a saddle store. It has been swept and whitewashed, and a window has been cut to the north, because northern light does not eat ink. There is a table. There are forty lamps. My steward has written it all down, and is waiting, pen in the air, for me to tell him what it is for."),
       [
           opt("À discuter jusqu'à l'aube. Que l'on trouve un poète, même difficile.", "For arguing until dawn. Find a poet, even a difficult one.", start("evenings") + stress(gregarious="-medium", shy="medium"), 35, "ai_value_modifier = { ai_sociability = 0.4 }"),
           opt("À lire. Je veux un exemplaire de tout.", "For reading. I want a copy of everything.", start("books") + stress(patient="-minor", impatient="minor"), 45),
           opt("À garder ce que les Compagnons ont touché.", "For keeping what the Companions touched.", start("relics") + stress(zealous="-medium", cynical="medium"), 30, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("À remettre des selles.", "For putting the saddles back.", "add_gold = minor_gold_value\n", 5),
       ], left=("root", "thinking"), theme="learning", bg="study", trigger="oumma_court_host_trigger = yes\n")
    ev(10, ("Le poète pose ses conditions", "The Poet States His Terms"),
       ("[poet.GetFirstName|U] récitera assis. Il ne baisera pas le tapis. Il ne louera rien que je n'aie fait, sauf si je le demande poliment. Et il veut son cheval dans l'écurie d'honneur, à côté du mien, « pour qu'ils prennent de bonnes habitudes ». Il n'a pas précisé lequel des deux. Toute la salle a cessé de respirer. Je m'aperçois que j'ai envie d'entendre la suite.",
        "[poet.GetFirstName|U] will recite sitting down. He will not kiss the carpet. He will praise nothing that I have not done, unless I ask politely. And he wants his horse in the stables of honor, next to mine, \"so that they pick up good habits\". He did not say which of the two. The whole room stopped breathing. I find that I want to hear what comes next."),
       [
           opt("Un coussin pour [poet.GetFirstName]. Du foin pour le cheval.", "A cushion for [poet.GetFirstName]. Hay for the horse.", E(15) + like("poet", "impressed", 30) + stress(arrogant="medium", humble="-minor"), 50),
           opt("Debout, comme tout le monde. Mais je double la somme.", "Standing, like everyone else. But I will double the fee.", pay("minor") + E(10) + like("poet", "grateful", 10), 40, "", can_pay("minor")),
           opt("Que le cheval récite, alors.", "Let the horse recite, then.", S.duel(10, "c", "diplomacy", "scope:poet", ("[poet.GetFirstName|U] rit le premier, ce qui n'arrive jamais", "[poet.GetFirstName|U] is the first to laugh, which never happens", E(20) + like("poet", "impressed", 50)), ("On répète la réponse du poète, pas la vôtre", "People repeat the poet's reply, not yours", E(5) + "add_prestige = minor_prestige_loss\n" + like("poet", "insult", -20))), 25),
       ], left=("root", "disbelief"), right=("scope:poet", "personality_bold"), theme="party", bg="feast", trigger=GT, immediate=S.join("poet", 33, "education_diplomacy_4"))
    ev(11, ("Le marchand de papier", "The Paper Merchant"),
       ("Avant de vous vendre sa rame, [copyist.GetFirstName] la fait chanter : il la secoue près de votre oreille, et le bon papier a un bruit de voile neuve. Il a l'index noir jusqu'à la deuxième phalange. Il copie dix mille mots par jour, dit-il, et n'en comprend pas toujours cent, « ce qui évite les corrections ». Il cherche un toit. Il a remarqué que le nôtre ne fuit pas.",
        "Before selling you his ream, [copyist.GetFirstName] makes it sing: he shakes it near your ear, and good paper sounds like a new sail. His forefinger is black up to the second joint. He copies ten thousand words a day, he says, and does not always understand a hundred of them, \"which prevents corrections\". He is looking for a roof. He has noticed that ours does not leak."),
       [
           opt("Vous copierez ici. Tout, même ce que vous désapprouvez.", "You will copy here. Everything, even what you disapprove of.", pay("minor") + B(15) + like("copyist", "grateful", 30), 50, "", can_pay("minor")),
           opt("Copiez moins vite, et comprenez.", "Copy more slowly, and understand.", B(10) + E(5) + XP("learning", 1000) + stress(patient="-minor", impatient="minor"), 45),
           opt("Prendre le papier. L'homme est bavard.", "Take the paper. The man is a chatterbox.", B(5) + "add_gold = minor_gold_value\n", 15),
       ], left=("root", "interested"), right=("scope:copyist", "writing"), theme="learning", bg="study", trigger=GT, immediate=S.join("copyist", 44, "education_learning_3"))
    ev(12, ("Le poids d'une traduction", "The Weight of a Translation"),
       ("[translator.GetFirstName|U] est chrétien, de cette Église d'Orient dont les médecins soignent les califes depuis toujours. Il lit le grec, le syriaque, et les intentions. On raconte que Bagdad payait un livre traduit son poids en or, ce qui explique, me dit-il, pourquoi les anciennes traductions sont écrites en si grosses lettres, sur un papier si épais. Il pose un Galien devant moi. Le papier est très fin.",
        "[translator.GetFirstName|U] is a Christian, from that Church of the East whose physicians have always treated the caliphs. He reads Greek, Syriac, and intentions. They say that Baghdad used to pay for a translated book with its weight in gold, which explains, he tells me, why the old translations are written in such large letters, on such thick paper. He sets a Galen before me. The paper is very thin."),
       [
           opt("Son poids en or. Et une couverture en plomb.", "Its weight in gold. And a binding made of lead.", pay("medium") + B(20) + E(10) + like("translator", "grateful", 50) + stress(generous="-medium", greedy="medium"), 40, poor("medium"), can_pay("medium")),
           opt("Un salaire, une maison, et le jour du Seigneur chômé.", "A wage, a house, and his Lord's day off.", pay("minor") + B(15) + like("translator", "respect", 30), 50, "", can_pay("minor")),
           opt("Mes oulémas voudront le lire d'abord.", "My scholars will want to read it first.", B(5) + E(-5) + ulema(5) + like("translator", "disappointed", -10), 25),
       ], left=("root", "personality_content"), right=("scope:translator", "personality_rational"), theme="learning", bg="study", trigger=GT, immediate=S.join("translator", 51, "education_learning_4", faith="faith:nestorian", rite="rite:nestorian"))
    ev(90, ("L'héritage des lampes", "The Lamps Come with the House"),
       ("J'ai trouvé une salle pleine de gens qui parlaient bas et qui se sont levés. Un homme à l'index noir, un poète qui a oublié de s'incliner, un vieux chrétien endormi sur un dictionnaire. Le défunt leur versait une pension. Le défunt leur devait trois mois. Ils ne me réclament rien ; ils ont simplement laissé, bien en vue, le livre que mon parent n'avait pas fini, avec un brin de paille à la page.",
        "I found a room full of people who were speaking softly and who stood up. A man with a black forefinger, a poet who forgot to bow, an old Christian asleep on a dictionary. The departed paid them a pension. The departed owed them three months. They ask me for nothing; they have simply left, in plain view, the book that my predecessor had not finished, with a wisp of straw to mark the page."),
       [
           opt("Payer les trois mois. Reprendre à la paille.", "Pay the three months. Pick up at the straw.", pay("minor") + E(15) + B(5) + STRESS("medium", "loss"), 50, "", can_pay("minor")),
           opt("Qu'ils restent. Je n'ai pas dit que je lirais.", "Let them stay. I did not say that I would read.", E(-10), 40),
           opt("Vendre. Les livres surtout.", "Sell. The books, above all.", "add_gold = major_gold_value\nadd_prestige = medium_prestige_loss\n" + stress(greedy="-medium") + END, 12, "ai_value_modifier = { ai_greed = 0.3 }"),
       ], left=("root", "sadness"), theme="learning", bg="study", trigger=S.owns(), immediate=S.find() + POET + COPY)


def evenings():
    ev = S.ev
    ev(100, ("La clé", "The Key"),
       ("Le débat portait sur un point de grammaire. Notre meilleur grammairien, un homme de soixante ans, a soutenu une chose ; [poet.GetFirstName] a soutenu l'autre, en y ajoutant une remarque sur l'origine du grammairien. Le vieil homme a sorti une clé de sa manche et l'a lancée au visage du poète. Il saigne sur mon tapis. Il me regarde. Il attend de savoir de quel côté est ma cour. Et moi, je crois que le grammairien avait raison pour le verbe.",
        "The debate was about a point of grammar. Our finest grammarian, a man of sixty, argued one thing; [poet.GetFirstName] argued the other, adding a remark on the grammarian's origins. The old man took a key from his sleeve and threw it in the poet's face. He is bleeding on my carpet. He is looking at me. He is waiting to learn which side my court is on. And I believe that the grammarian was right about the verb."),
       [
           opt("Chasser le grammairien. On ne lance rien, ici.", "Send the grammarian away. Nothing is thrown in this house.", E(10) + B(-10) + like("poet", "grateful", 40), 45),
           opt("Il avait raison pour le verbe.", "He was right about the verb.", B(10) + E(-15) + like("poet", "betrayed_me", -40) + flag("poet_hurt") + stress(honest="-medium", just="-minor"), 35),
           opt("Garder la clé, et demander ce qu'elle ouvre.", "Keep the key, and ask what it opens.", S.duel(100, "c", "diplomacy", "average_skill_rating", ("Tout le monde rit. Le sang sèche", "Everyone laughs. The blood dries", E(15)), ("Personne ne rit, surtout pas le poète", "Nobody laughs, least of all the poet", E(-10) + like("poet", "humiliated", -30) + flag("poet_hurt"))), 30),
       ], left=("root", "shock"), right=("scope:poet", "pain"), theme="party", bg="feast", trigger=GT + alive("poet"), immediate=POET, once=True)
    ev(101, ("Du bon usage du cure-dent", "On the Proper Use of the Toothpick"),
       ("Il existe un livre sur l'élégance. L'élégant ne trempe pas deux fois son pain, ne porte pas de jaune, ne se hâte pas, n'offre pas de coing, parce que le mot ressemble à celui du voyage. Mon capitaine des gardes l'a lu en entier. Il est venu dîner en gris perle, il n'a presque rien mangé, et il a soupiré en regardant une pomme. Les hommes sont inquiets.",
        "There is a book about elegance. The elegant do not dip their bread twice, do not wear yellow, do not hurry, and never make a gift of a quince, because the word sounds like the one for travel. My captain of the guard has read the whole of it. He came to dinner in pearl gray, ate almost nothing, and sighed while looking at an apple. The men are worried."),
       [
           opt("Que toute la cour lise ce livre.", "Let the whole court read this book.", E(15) + cmod("oumma_court_elegant_modifier", 10) + stress(gluttonous="medium", temperate="-minor"), 50),
           opt("Lui offrir un coing.", "Make him a gift of a quince.", E(5) + STRESS("medium", "loss") + "add_prestige = minor_prestige_gain\n", 35),
           opt("Le mouton se mange avec les mains.", "Mutton is eaten with the hands.", E(-10) + "add_martial_lifestyle_xp = 1000\nadd_prestige = minor_prestige_gain\n", 20),
       ], left=("root", "laugh"), theme="party", bg="feast", trigger=GT, once=True)
    ev(102, ("La partie à l'aveugle", "The Blindfold Game"),
       ("Le joueur s'est fait bander les yeux. Il tourne le dos à quatre échiquiers, il annonce ses coups en mangeant des pistaches, et il parle d'autre chose avec ma voisine. On m'a laissé le quatrième échiquier. J'ai un cavalier d'avance. Je l'ai depuis assez longtemps pour commencer à me demander pourquoi il me l'a donné.",
        "The player has had himself blindfolded. He sits with his back to four chessboards, calls out his moves while eating pistachios, and is chatting about something else with my neighbor. I was given the fourth board. I am a knight ahead. I have been for long enough to begin to wonder why he gave it to me."),
       [
           opt("Jouer jusqu'au bout.", "Play it out.", S.duel(102, "a", "learning", "high_skill_rating", ("Il ôte son bandeau pour voir qui vous êtes", "He takes off his blindfold to see who you are", E(20) + "add_prestige = major_prestige_gain\n"), ("Mat, en onze coups, entre deux pistaches", "Mate in eleven, between two pistachios", E(10) + XP("martial", 750))), 50),
           opt("Déplacer une pièce sans l'annoncer.", "Move a piece without announcing it.", S.duel(102, "b", "intrigue", "high_skill_rating", ("Il fronce les sourcils sous le bandeau, et s'incline", "He frowns beneath the blindfold, and concedes", E(15) + stress(honest="medium")), ("« Votre tour est revenue en arrière », dit-il aimablement", "\"Your rook has gone backward,\" he says pleasantly", E(-10) + "add_prestige = medium_prestige_loss\n")), 15),
           opt("L'engager pour instruire mes généraux.", "Hire him to teach my generals.", pay("minor") + E(5) + "add_martial_lifestyle_xp = 2000\n", 30, "", can_pay("minor")),
       ], left=("root", "chess_certain_win"), theme="party", bg="relaxing_room", trigger=GT, once=True)
    ev(103, ("La cinquième corde", "The Fifth String"),
       ("Le luth a quatre cordes : la bile, le sang, le flegme, la mélancolie. Le musicien en a ajouté une cinquième, rouge, au milieu. « L'âme », dit-il, comme on dirait « le sel ». Le maître de musique est sorti pendant le morceau. Il a enseigné les quatre cordes à trois générations. Je l'ai trouvé dans la cour, en train d'écouter derrière la porte.",
        "The lute has four strings: bile, blood, phlegm, melancholy. The musician has added a fifth, a red one, in the middle. \"The soul,\" he says, as one might say \"the salt\". The master of music walked out during the piece. He has taught the four strings to three generations. I found him in the courtyard, listening behind the door."),
       [
           opt("Cinq cordes. Et une école pour les apprendre.", "Five strings. And a school in which to learn them.", pay("minor") + E(20) + prosper(1), 45, "", can_pay("minor")),
           opt("Faire rentrer le vieux maître, sans un mot.", "Bring the old master back in, without a word.", E(10) + STRESS("medium", "loss") + stress(compassionate="-minor"), 45),
           opt("L'âme n'est pas une corde. Quatre suffisent.", "The soul is not a string. Four are enough.", E(-10) + ulema(5) + stress(zealous="-minor"), 20),
       ], left=("root", "love"), theme="party", bg="relaxing_room", trigger=GT, once=True)
    ev(104, ("Le prix d'un éloge", "The Price of Praise"),
       ("L'ode est magnifique. J'y franchis trois fleuves, je nourris une ville, et le soleil me demande la permission de se lever. [poet.GetFirstName|U] s'est assis, et maintenant tout le monde regarde ma main. Il faut donner ; il ne faut pas compter ; il faut surtout que la somme soit racontée. Le trésorier, au fond, me fait un petit signe avec trois doigts. Je fais semblant de ne pas savoir compter non plus.",
        "The ode is magnificent. In it I cross three rivers, I feed a city, and the sun asks my permission to rise. [poet.GetFirstName|U] sat down, and now everyone is looking at my hand. One must give; one must not count; above all, the sum must be talked about. The treasurer, at the back, makes a small sign to me with three fingers. I am pretending that I cannot count either."),
       [
           opt("Lui remplir la bouche de perles.", "Fill his mouth with pearls.", pay("medium") + E(25) + "add_prestige = major_prestige_gain\n" + like("poet", "grateful", 50) + stress(generous="-medium", greedy="major"), 40, poor("medium"), can_pay("medium")),
           opt("Ce que font les trois doigts.", "What the three fingers say.", pay("minor") + E(10) + like("poet", "pleased", 10), 45, "", can_pay("minor")),
           opt("Dire lequel des trois fleuves j'ai vraiment franchi.", "Say which of the three rivers I really crossed.", E(-5) + "add_piety = medium_piety_gain\n" + like("poet", "disappointed", -20) + flag("poet_hurt") + stress(honest="-medium", humble="-minor"), 20),
       ], left=("root", "personality_content"), right=("scope:poet", "throne_room_bow_1"), theme="party", bg="throne_room", trigger=GT + alive("poet"), immediate=POET, once=True)
    ev(105, ("Le poète est parti", "The Poet Has Gone"),
       ("Son cheval n'est plus à côté du mien. Il a laissé un poème d'adieu, que mon secrétaire n'a pas voulu me lire. Je l'ai lu. J'y suis le meilleur des hommes et le pire des juges. Deux jours plus tard est arrivé un second poème, écrit chez un autre prince, et celui-là, les cuisines le chantent déjà. Il rime avec mon nom. Je ne savais pas que mon nom rimait avec cela.",
        "His horse is no longer next to mine. He left a poem of farewell, which my secretary did not want to read to me. I read it. In it I am the best of men and the worst of judges. Two days later came a second poem, written at the court of another prince, and that one the kitchens are already singing. It rhymes with my name. I did not know that my name rhymed with that."),
       [
           opt("Lui écrire que la clé est toujours dans la porte.", "Write to him that the key is still in the door.", S.chances(105, "a", (50, "", "Un matin, il y a deux chevaux", "One morning there are two horses", E(20) + "hidden_effect = { scope:story = { remove_variable = poet_hurt } }\n" + like("poet", "respect", 40)), (50, "", "Il répond en vers. C'est non, et c'est très beau", "He replies in verse. It is a no, and very beautiful", E(5) + "scope:poet ?= { move_to_pool = yes }\n")) + stress(arrogant="medium"), 45),
           opt("Trouver des bandits sur sa route.", "Find bandits for his road.", "scope:poet ?= { death = { death_reason = death_vanished } }\n" + E(-20) + cmod("oumma_court_mocked_modifier", 10) + "add_dread = medium_dread_gain\n" + stress(vengeful="-medium", compassionate="major", forgiving="medium"), 10),
           opt("Apprendre le second poème, et le réciter avant les autres.", "Learn the second poem, and recite it before anyone else does.", E(10) + "scope:poet ?= { move_to_pool = yes }\nadd_prestige = medium_prestige_gain\n" + stress(arrogant="major", humble="-medium"), 40),
       ], left=("root", "reading"), theme="unfriendly", bg="study", trigger=GT + has("poet_hurt") + alive("poet"), immediate=POET, once=True)
    ev(106, ("Une femme derrière le rideau", "A Voice behind the Curtain"),
       ("On proposait un vers, il fallait trouver le second. Les hommes cherchaient, la main dans la barbe. Une voix, derrière le rideau, a donné la réponse sans avoir l'air d'y penser, puis une deuxième, meilleure. Elle s'appelle Rayhana. Elle appartient à un marchand, qui a immédiatement doublé son prix. « Achète-moi ou ne m'achète pas, a dit la voix, mais corrigez d'abord le premier vers ; il boite. »",
        "Someone offered a line, and the second had to be found. The men were searching, hands in their beards. A voice behind the curtain gave the answer as if without thinking, then a second one, better. Her name is Rayhana. She belongs to a merchant, who immediately doubled her price. \"Buy me or do not buy me,\" said the voice, \"but first mend the opening line; it limps.\""),
       [
           opt("L'acheter, et l'affranchir devant tout le monde. Puis corriger le vers.", "Buy her, and free her in front of everyone. Then mend the line.", pay("medium") + E(20) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", generous="-minor"), 45, poor("medium"), can_pay("medium")),
           opt("Lui répondre, vers contre vers.", "Answer her, line for line.", S.duel(106, "b", "diplomacy", "high_skill_rating", ("La salle ne respire plus. Elle vous accorde le dernier mot", "The room holds its breath. She grants you the last word", E(25) + "add_prestige = major_prestige_gain\n"), ("Elle a gagné à la quatrième réplique, et chacun le sait par cœur", "She won at the fourth exchange, and everyone knows it by heart", E(15) + "add_prestige = minor_prestige_loss\n")), 40),
           opt("Le vers ne boite pas.", "The line does not limp.", E(-15) + stress(arrogant="-minor"), 10),
       ], left=("root", "interested"), theme="party", bg="feast", trigger=GT, once=True)
    ev(107, ("La religion de l'invité", "The Guest's Religion"),
       ("Un rabbin, un moine, un zoroastrien, un théologien d'ici, et la règle de la maison : nul ne cite son propre Livre, puisque les autres n'y croient pas. Il ne reste que la raison. Au bout d'une heure, ils transpiraient tous. Un visiteur pieux, venu d'une province tranquille, s'est levé et a quitté la salle à reculons, comme on sort d'une écurie en feu. Il écrira une lettre. Je me demande à qui.",
        "A rabbi, a monk, a Zoroastrian, a theologian of our own, and the rule of the house: nobody may quote his own Book, since the others do not believe in it. Only reason is left. After an hour, all of them were sweating. A pious visitor from a quiet province stood up and left the room backward, as one leaves a burning stable. He will write a letter. I wonder to whom."),
       [
           opt("Resservir à boire, et garder la règle.", "Pour another round, and keep the rule.", E(15) + B(10) + ulema(-10) + stress(zealous="medium", cynical="-medium"), 40),
           opt("Donner le dernier mot au théologien.", "Give our theologian the last word.", E(5) + ulema(5), 40),
           opt("Rattraper le visiteur, et lui demander ce qu'il a entendu.", "Catch up with the visitor, and ask him what he heard.", S.duel(107, "c", "diplomacy", "average_skill_rating", ("Il a entendu une bonne question. Il revient s'asseoir", "He heard a good question. He comes back and sits down", E(15) + "add_piety = medium_piety_gain\n"), ("Il a entendu l'enfer, et vous y avez vu servir des pistaches", "He heard hell, and saw you serving pistachios in it", ulema(-5) + "add_piety = minor_piety_loss\n")), 30),
       ], left=("root", "interested"), theme="faith", bg="council_chamber", trigger=GT, once=True)
    ev(108, ("La lune et les coussins", "The Moon and the Cushions"),
       ("Personne n'a rien récité de mémorable. On a parlé du prix des melons, puis des morts, puis des melons encore. Vers la fin, quelqu'un a soufflé les lampes parce que la lune suffisait. Personne ne notera cette soirée. J'ai remarqué que même [copyist.GetFirstName] avait posé sa plume.",
        "Nobody recited anything memorable. We talked about the price of melons, then about the dead, then about melons again. Toward the end someone blew out the lamps because the moon was enough. Nobody will write this evening down. I noticed that even [copyist.GetFirstName] had put away his pen."),
       [
           opt("Ne rien dire non plus.", "Say nothing either.", STRESS("major", "loss") + E(5), 60),
           opt("« Notez au moins les melons. »", "\"At least write down the melons.\"", B(5) + E(5) + STRESS("medium", "loss"), 40),
       ], left=("root", "personality_content"), theme="friendly", bg="garden", trigger=GT + alive("copyist"), immediate=COPY)


def books():
    ev = S.ev
    ev(120, ("Quarante ans de chansons", "Forty Years of Songs"),
       ("L'auteur a mis la moitié de sa vie à recueillir les chansons, avec le nom de celui qui les chantait, de celle qui les faisait pleurer, et du créancier à la porte. Le livre n'est pas encore paru. Mon agent écrit : mille pièces d'or, et la première copie est à nous, avant Bagdad. Il ajoute que l'auteur est sale, généreux et endetté, et qu'il a demandé si nous étions des gens qui savent écouter.",
        "The author has spent half his life collecting songs, with the name of whoever sang them, of whoever wept at them, and of the creditor at the door. The book has not yet appeared. My agent writes: a thousand gold pieces, and the first copy is ours, before Baghdad. He adds that the author is dirty, generous and in debt, and that he asked whether we were people who know how to listen."),
       [
           opt("Mille pièces. Avant Bagdad.", "A thousand pieces. Before Baghdad.", pay("major") + B(20) + E(20) + keep("songs", "oumma_court_songs", "book", 80, ("Le Livre des chansons", "The Book of Songs"), ("Première copie, tachée de graisse à la page des chansons de Médine. L'auteur a refusé qu'on la nettoie.", "First copy, stained with grease on the page of the songs of Medina. The author would not let it be cleaned.")), 45, poor("major"), can_pay("major")),
           opt("Attendre la deuxième copie, comme tout le monde.", "Wait for the second copy, like everyone else.", pay("minor") + B(10), 45, "", can_pay("minor")),
           opt("Régler ses dettes, sans rien demander.", "Settle his debts, and ask for nothing.", pay("medium") + E(15) + "add_piety = medium_piety_gain\n" + S.chances(120, "c", (50, "", "Il vous envoie quand même un chapitre", "He sends you a chapter all the same", B(15)), (50, "", "Il en contracte d'autres", "He runs up new ones", STRESS("minor", "loss"))), 30, "", can_pay("medium")),
       ], left=("root", "reading"), theme="learning", bg="study", trigger=GT, once=True)
    ev(121, ("Le remède qu'il refuse", "The Remedy He Refuses"),
       ("Je voulais savoir. J'ai demandé à [translator.GetFirstName], devant témoins, un poison pour un ennemi : beaucoup d'or s'il acceptait, la prison s'il refusait. « J'ai étudié ce qui guérit, a-t-il dit. Je n'ai pas pensé qu'on me demanderait autre chose. » J'ai fait apporter les chaînes. Il a tendu les poignets, l'air un peu ennuyé, et il a prié qu'on rapporte le dictionnaire à la réserve avant la pluie.",
        "I wanted to know. In front of witnesses I asked [translator.GetFirstName] for a poison for an enemy: much gold if he agreed, prison if he refused. \"I studied what heals,\" he said. \"I did not think that I would be asked for anything else.\" I had the chains brought in. He held out his wrists, looking slightly bored, and begged that someone take the dictionary back to the storeroom before it rained."),
       [
           opt("Tomber les chaînes, tout avouer, et lui confier ma santé.", "Drop the chains, confess everything, and entrust him with my health.", E(15) + like("translator", "respect", 40) + cmod("oumma_court_healed_modifier", 10) + stress(paranoid="-medium"), 50),
           opt("Le laisser une nuit en prison. Par rigueur.", "Leave him one night in prison. For the sake of rigor.", B(-5) + like("translator", "betrayed_me", -30) + STRESS("minor") + "add_dread = minor_dread_gain\n" + stress(callous="-minor", compassionate="medium"), 20),
           opt("J'ai vraiment un ennemi.", "I really do have an enemy.", B(-20) + E(-10) + "scope:translator ?= { move_to_pool = yes }\n" + XP("intrigue", 2000) + stress(honest="medium", callous="-minor"), 8),
       ], left=("root", "interested"), right=("scope:translator", "personality_honorable"), theme="medicine", bg="physicians_study", trigger=GT + alive("translator"), immediate=TRAD, once=True)
    ev(122, ("Le catalogue du catalogue", "A Catalog of the Catalog"),
       ("Le catalogue tient en quarante-quatre cahiers, et chacun ne donne que les titres. [copyist.GetFirstName|U] propose un quarante-cinquième cahier, qui dirait où se trouvent les quarante-quatre autres. Il a aussi remarqué que certains livres figurent trois fois, que d'autres n'ont jamais existé, et que la rubrique « Divers » est la plus longue. Il dort mal.",
        "The catalog runs to forty-four notebooks, and each gives only the titles. [copyist.GetFirstName|U] proposes a forty-fifth notebook, to say where the other forty-four are. He has also noticed that some books are listed three times, that others have never existed, and that the heading \"Miscellaneous\" is the longest. He is sleeping badly."),
       [
           opt("Le quarante-cinquième. Et un assistant.", "The forty-fifth. And an assistant.", pay("minor") + B(15) + like("copyist", "grateful", 20), 50, "", can_pay("minor")),
           opt("Lire moi-même la rubrique « Divers ».", "Read the \"Miscellaneous\" section myself.", S.duel(122, "b", "learning", "average_skill_rating", ("Entre deux recettes de colle, un Ptolémée", "Between two recipes for glue, a Ptolemy", B(20) + XP("learning", 1500)), ("Des recettes de colle", "Recipes for glue", B(5) + XP("learning", 500))) + cmod("oumma_court_scholar_modifier", 5), 40),
           opt("Offrir les livres qui figurent trois fois.", "Give away the books that are listed three times.", E(15) + B(-5) + stress(generous="-minor", greedy="minor"), 30),
       ], left=("root", "interested"), right=("scope:copyist", "stress"), theme="learning", bg="study", trigger=GT + alive("copyist") + "scope:story.var:books >= 35\n", immediate=COPY, once=True)
    ev(123, ("Quatre cents chameaux", "Four Hundred Camels"),
       ("Un prince plus grand que moi m'offre le vizirat de son empire. J'ai refusé par écrit : il me faudrait quatre cents chameaux, rien que pour les livres. J'étais content de la formule. Ce matin, on m'a réveillé. Il a envoyé les chameaux. Ils sont dans l'avenue, tous, et ils mangent les orangers.",
        "A prince greater than I has offered me the vizierate of his empire. I declined in writing: I would need four hundred camels for the books alone. I was pleased with the phrase. This morning I was woken up. He has sent the camels. They are in the avenue, all of them, and they are eating the orange trees."),
       [
           opt("Les renvoyer chargés de copies.", "Send them back loaded with copies.", pay("medium") + E(25) + "add_prestige = major_prestige_gain\n", 40, poor("medium"), can_pay("medium")),
           opt("Garder les chameaux. Écrire que l'on compte encore.", "Keep the camels. Write that we are still counting.", "add_gold = medium_gold_value\n" + E(10) + stress(honest="medium", deceitful="-minor"), 40),
           opt("Pleurer sur les orangers.", "Weep over the orange trees.", STRESS("minor", "loss") + E(5) + B(5), 20),
       ], left=("root", "disbelief"), theme="diplomacy", bg="garden", trigger=GT + "scope:story.var:books >= 40\n", once=True)
    ev(124, ("Le médecin de dix-sept ans", "The Seventeen-Year-Old Physician"),
       ("Six médecins m'ont saigné, purgé et abandonné, dans cet ordre. Le septième a dix-sept ans et un duvet au menton. Il m'a posé des questions sur mes rêves et sur ma vaisselle. « C'est le plomb », a-t-il dit. Trois semaines ont passé et je marche. J'ai demandé ce qu'il voulait : des terres, un titre ? Il est devenu rouge. Il voulait savoir s'il était vrai que nous avions une bibliothèque, et si l'on pouvait y rester la nuit.",
        "Six physicians have bled me, purged me and given me up, in that order. The seventh is seventeen, with down on his chin. He asked me questions about my dreams and about my dishes. \"It is the lead,\" he said. Three weeks have passed and I can walk. I asked what he wanted: land, a title? He turned red. He wanted to know if it was true that we had a library, and if one could stay there at night."),
       [
           opt("Lui donner la clé, et de l'huile pour les lampes.", "Give him the key, and oil for the lamps.", B(15) + E(15) + cmod("oumma_court_healed_modifier", 15) + flag("prodigy"), 60),
           opt("La clé, et un secrétaire pour noter tout ce qu'il dit.", "The key, and a secretary to write down all he says.", pay("minor") + B(25) + cmod("oumma_court_healed_modifier", 10) + flag("prodigy"), 40, "", can_pay("minor")),
           opt("Le jour seulement. À cause des lampes.", "Daytime only. Because of the lamps.", B(5) + cmod("oumma_court_healed_modifier", 5), 15),
       ], left=("root", "sick"), theme="medicine", bg="bedchamber", trigger=GT + "scope:story.var:books >= 30\n", once=True)
    ev(125, ("L'homme qui allait dompter le fleuve", "The Man Who Would Tame the River"),
       ("De loin, il avait écrit : « Si j'étais là, je réglerais les crues. » Je l'ai fait venir. Il a remonté le fleuve pendant un mois avec ses instruments. Il en est redescendu fou. Il mange de la terre, il salue les chaises, il ne sait plus ce qu'est un barrage. Mes médecins sont navrés. Seulement, le gardien me signale que le fou lui demande, chaque nuit, un trou de la taille d'une lentille dans le volet, et qu'il mesure la tache de lumière sur le mur.",
        "From afar he had written: \"If I were there, I would regulate the floods.\" I sent for him. He traveled up the river for a month with his instruments. He came back down mad. He eats earth, he greets chairs, he no longer knows what a dam is. My physicians are distressed. Only, the warden informs me that every night the madman asks him for a hole the size of a lentil in the shutter, and that he measures the spot of light on the wall."),
       [
           opt("Percer le trou. Ne rien dire.", "Drill the hole. Say nothing.", B(20) + E(5) + XP("learning", 1500) + stress(compassionate="-medium", patient="-minor"), 45),
           opt("Lui dire que je pardonne le fleuve.", "Tell him that I forgive the matter of the river.", S.chances(125, "b", (60, "", "Il guérit dans l'heure, et demande du papier", "He recovers within the hour, and asks for paper", B(20) + county("oumma_court_canal_modifier", 20)), (40, "", "Il salue la chaise, par prudence", "He greets the chair, out of caution", B(5))) + stress(forgiving="-minor"), 45),
           opt("Le fleuve était dans le contrat.", "The river was in the contract.", E(-15) + "add_dread = medium_dread_gain\n" + stress(just="minor", vengeful="-minor"), 15),
       ], left=("root", "disbelief"), theme="learning", bg="corridor_day", trigger=GT, once=True)
    ev(126, ("Trois frères et une fontaine", "Three Brothers and a Fountain"),
       ("Trois frères qui ne finissent jamais leurs phrases, parce qu'un autre s'en charge. Ils m'ont apporté une fontaine qui change de forme toutes les heures, une lampe qui remonte sa mèche, et une carafe qui verse du vin, de l'eau, ou rien, selon l'invité. « Et à quoi cela sert-il ? » a demandé mon ministre. Ils se sont regardés tous les trois. Personne, apparemment, n'avait encore posé cette question.",
        "Three brothers who never finish their sentences, because another one sees to it. They brought me a fountain that changes shape every hour, a lamp that raises its own wick, and a jug that pours wine, water, or nothing, depending on the guest. \"And what is it for?\" asked my minister. The three of them looked at one another. It seems that nobody had asked that question before."),
       [
           opt("La carafe sera au prochain conseil.", "The jug will attend the next council.", E(20) + STRESS("medium", "loss") + "add_prestige = medium_prestige_gain\n", 45),
           opt("Leur commander un livre, avec les dessins.", "Commission a book from them, with the drawings.", pay("medium") + B(20) + E(10) + keep("devices", "oumma_court_devices", "book", 60, ("Le Livre des mécanismes", "The Book of Devices"), ("Cent machines, dont quatre-vingts pour s'amuser. Les vingt autres sont signalées par une excuse.", "A hundred machines, eighty of them for amusement. The other twenty are marked with an apology.")), 40, poor("medium"), can_pay("medium")),
           opt("Une pompe. Sauriez-vous faire une pompe ?", "A pump. Could you make a pump?", pay("minor") + E(5) + prosper(1), 35, "", can_pay("minor")),
       ], left=("root", "interested"), theme="learning", bg="garden", trigger=GT, once=True)
    ev(127, ("Soixante mille vers", "Sixty Thousand Lines"),
       ("Trente ans de travail dans sept sacs. Tous les anciens rois y sont, depuis le premier qui eut froid jusqu'au dernier qui eut peur. J'avais promis une pièce d'or par distique. Mon trésorier a compté, puis recompté, puis il a proposé l'argent à la place de l'or, « la différence ne se voit presque pas dans un sac ». Le vieux poète attend aux bains. On dit qu'il a déjà choisi la digue qu'il fera construire dans son village.",
        "Thirty years of work in seven sacks. All the ancient kings are there, from the first who was cold to the last who was afraid. I had promised a gold piece per couplet. My treasurer counted, then counted again, then suggested silver instead of gold, \"in a sack one can hardly see the difference\". The old poet is waiting at the baths. They say that he has already chosen the dike he will have built in his village."),
       [
           opt("L'or.", "Gold.", pay("major") + E(30) + B(15) + "add_prestige = massive_prestige_gain\n" + keep("epic", "oumma_court_epic", "book", 90, ("L'Épopée des anciens rois", "The Epic of the Ancient Kings"), ("Sept volumes. Au dernier feuillet, le nom de celui qui a tenu parole.", "Seven volumes. On the last leaf, the name of the one who kept a promise.")) + stress(honest="-medium", greedy="major"), 35, poor("major"), can_pay("major")),
           opt("L'argent.", "Silver.", pay("minor") + B(15) + S.tip("silver", "Il donne tout au garçon de bain et au marchand de bière, et quitte la ville.", "He gives it all to the bath attendant and the beer seller, and leaves the city.", "") + "trigger_event = { id = oumma_court.0131 days = { 900 1800 } }\n" + flag("cheated") + stress(honest="medium", greedy="-minor"), 45, "", can_pay("minor")),
           opt("Lui rendre ses sacs. Trop de rois, pas assez de moi.", "Give him back his sacks. Too many kings, not enough of me.", E(-20) + stress(arrogant="-minor"), 10),
       ], left=("root", "thinking"), theme="learning", bg="throne_room", trigger=GT + "NOT = { scope:story = { has_variable = cheated } }\nculture = { has_cultural_pillar = heritage_iranian }\n", once=True)
    ev(131, ("L'or arrive par la porte de l'Est", "The Gold Comes In by the East Gate"),
       ("Je n'y pensais plus. En campagne, un de mes officiers a cité deux vers, et l'air s'est redressé dans la tente. « De qui est-ce ? » Il me l'a dit. Le soir même, j'ai fait partir l'or, sur les plus beaux chameaux de l'écurie. Ils sont entrés dans la ville du poète par une porte, à midi. Par l'autre porte, à la même heure, on sortait son cercueil. Sa fille a regardé les sacs. Elle a dit qu'elle n'en avait pas besoin.",
        "I had stopped thinking about it. On campaign, one of my officers quoted two lines, and the air in the tent stood up straight. \"Whose are those?\" He told me. That very evening I sent off the gold, on the finest camels in the stables. They entered the poet's city by one gate, at noon. Through the other gate, at the same hour, his coffin was being carried out. His daughter looked at the sacks. She said that she did not need them."),
       [
           opt("Construire la digue.", "Build the dike.", pay("major") + "add_piety = major_piety_gain\nadd_prestige = major_prestige_gain\n" + STRESS("medium"), 55, poor("major"), can_pay("major")),
           opt("Faire revenir les chameaux.", "Bring back the camels.", STRESS("major") + cmod("oumma_court_mocked_modifier", 20), 45),
       ], left=("root", "grief"), theme="death", bg="terrain", trigger="is_landed = yes\n")
    ev(128, ("Sous l'étagère", "Under the Shelf"),
       ("On l'a trouvé ce matin. Il lisait par terre, comme toujours, entre deux murailles de volumes, et les volumes sont tombés. Il avait quatre-vingt-dix ans. Il écrivait sur tout : les avares, les animaux, l'élégance des borgnes. Le livre du dessus était de lui. [copyist.GetFirstName|U] a relevé la page où il en était ; il pense que cela doit se savoir, mais il ne sait pas de qui.",
        "He was found this morning. He was reading on the floor, as always, between two ramparts of books, and the books fell. He was ninety years old. He wrote about everything: misers, animals, the elegance of the one-eyed. The book on top was one of his own. [copyist.GetFirstName|U] noted down the page he had reached; he thinks that it ought to be known, but he does not know by whom."),
       [
           opt("Finir le chapitre à sa place, à voix haute.", "Finish the chapter for him, aloud.", B(5) + E(10) + STRESS("medium", "loss") + "add_piety = minor_piety_gain\n", 50),
           opt("Copier tout ce qu'il a laissé.", "Copy everything he left.", pay("minor") + B(20), 45, "", can_pay("minor")),
           opt("Fixer les étagères au mur.", "Fasten the shelves to the wall.", B(10) + "add_stewardship_lifestyle_xp = 750\n", 35),
       ], left=("root", "sadness"), right=("scope:copyist", "grief"), theme="death", bg="study", trigger=GT + alive("copyist") + "scope:story.var:books >= 25\n", immediate=COPY, once=True)
    ev(129, ("Trois lettres au même savant", "Three Letters to the Same Scholar"),
       ("Je n'ai pas été le seul à lui écrire. Son hôte a reçu, la même semaine, ma lettre, celle d'un roi et celle d'un sultan. Celle du sultan demandait qu'on lui « envoie » le savant, comme un melon. Il s'est enfui par le désert, avec un ami qui en est mort. Il est maintenant devant ma porte, brûlé, sans bagage, avec sous le bras un manuscrit qui parle du ciel. Et l'on aperçoit, sur la route, la poussière des gens du sultan.",
        "I was not the only one to write to him. In the same week his host received my letter, a king's and a sultan's. The sultan's asked for the scholar to be \"sent\" to him, like a melon. He fled across the desert with a friend, who died of it. Now he is at my door, sunburned, without baggage, and under his arm is a manuscript about the sky. And on the road one can make out the dust of the sultan's men."),
       [
           opt("Il est de ma maison. Que la poussière approche.", "He belongs to my household. Let the dust come closer.", B(25) + E(20) + "add_prestige = medium_prestige_gain\ntrigger_event = { id = oumma_court.0132 days = { 40 90 } }\n" + stress(brave="-medium", craven="medium"), 45),
           opt("Copier le manuscrit cette nuit, et lui donner un cheval frais.", "Copy the manuscript tonight, and give him a fresh horse.", pay("minor") + B(20), 45, "", can_pay("minor")),
           opt("Rendre le melon.", "Return the melon.", "add_gold = major_gold_value\n" + E(-25) + stress(compassionate="major", greedy="-minor"), 10),
       ], left=("root", "worry"), theme="diplomacy", bg="terrain", trigger=GT, once=True)
    ev(132, ("Son portrait en quarante copies", "His Portrait in Forty Copies"),
       ("Le sultan ne se fâche pas. Il a fait dessiner le visage du savant de mémoire, quarante fois, et l'a envoyé à quarante princes, avec ses compliments. J'ai le mien sous les yeux. Le nez est faux. Le reste est une menace. Le savant a regardé par-dessus mon épaule, et il a corrigé le nez.",
        "The sultan is not angry. He had the scholar's face drawn from memory, forty times, and sent it to forty princes with his compliments. I have mine before me. The nose is wrong. The rest is a threat. The scholar looked over my shoulder, and corrected the nose."),
       [
           opt("Renvoyer le portrait, avec le bon nez.", "Send back the portrait, with the right nose.", E(20) + "add_prestige = major_prestige_gain\n" + STRESS("medium") + stress(brave="-minor"), 45),
           opt("Envoyer un livre à la place de l'homme.", "Send a book instead of the man.", B(-10) + "add_prestige = minor_prestige_gain\n" + STRESS("minor", "loss"), 45),
       ], left=("root", "laugh"), theme="diplomacy", bg="throne_room", trigger=GT)
    ev(130, ("La main de l'enfant", "The Child's Hand"),
       ("Le nouveau copiste a onze ans. Il recopie un traité d'optique dont il ne comprend pas un mot, et il a ajouté, dans la marge, en tout petit : « Il fait froid et j'ai faim, mais la ligne est droite. » [copyist.GetFirstName|U] voulait gratter. J'ai pris la page. La ligne est droite.",
        "The new copyist is eleven. He is copying out a treatise on optics of which he does not understand a word, and he has added in the margin, in tiny letters: \"It is cold and I am hungry, but the line is straight.\" [copyist.GetFirstName|U] wanted to scrape it off. I took the page. The line is straight."),
       [
           opt("Du feu, du pain. Et laisser la marge.", "Fire, bread. And leave the margin alone.", pay("minor") + B(10) + STRESS("medium", "loss") + stress(compassionate="-medium"), 55, "", can_pay("minor")),
           opt("Lui expliquer le traité.", "Explain the treatise to him.", B(5) + XP("learning", 1250) + stress(impatient="minor", patient="-minor"), 45),
           opt("Gratter.", "Scrape it off.", B(5) + stress(callous="-minor", compassionate="minor"), 10),
       ], left=("root", "personality_compassionate"), right=("scope:copyist", "personality_callous"), theme="education", bg="study", trigger=GT + alive("copyist"), immediate=COPY)


def relics():
    ev = S.ev
    ev(140, ("La sandale", "The Sandal"),
       ("Un paysan a déplié un linge sur le tapis. « La sandale du Prophète », a-t-il dit. Une sandale. Il en existe beaucoup, et celle-ci a l'air d'avoir servi l'été dernier. La salle me regarde. Si je dis non, demain on racontera que l'on m'a apporté la sandale du Prophète et que je l'ai refusée. Si je dis oui, le paysan reviendra avec l'autre.",
        "A peasant unfolded a cloth on the carpet. \"The Prophet's sandal,\" he said. A sandal. There are many, and this one looks as though it saw use last summer. The room is looking at me. If I say no, tomorrow people will tell how I was brought the Prophet's sandal and turned it away. If I say yes, the peasant will come back with the other one."),
       [
           opt("La poser sur mes yeux, et payer. Je n'en crois rien, et c'est bien ainsi.", "Lay it upon my eyes, and pay. I do not believe a word of it, and that is as it should be.", pay("medium") + E(15) + "add_piety = major_piety_gain\n" + keep("sandal", "oumma_court_sandal", "small_box", 50, ("La Sandale au linge blanc", "The Sandal in the White Cloth"), ("On ne demande pas si elle est vraie. On demande ce que vous auriez fait à ma place.", "Nobody asks whether it is real. They ask what you would have done in my place.")) + stress(honest="medium", deceitful="-minor"), 50, poor("medium"), can_pay("medium")),
           opt("Lui demander doucement qui l'a fabriquée.", "Gently ask him who made it.", S.duel(140, "b", "diplomacy", "average_skill_rating", ("Son frère. On engage le frère comme cordonnier", "His brother. The brother is hired as a cobbler", E(5) + STRESS("medium", "loss")), ("Il se met à pleurer, et la salle avec lui", "He begins to weep, and the room with him", E(-10) + "add_piety = medium_piety_loss\n")) + stress(compassionate="-minor"), 35),
           opt("Refuser. Une relique se prouve.", "Refuse. A relic must be proven.", ulema(5) + E(-10) + "add_piety = minor_piety_loss\n" + stress(zealous="-minor", honest="-minor"), 25),
       ], left=("root", "disbelief"), theme="faith", bg="throne_room", trigger=GT, once=True)
    ev(141, ("Le feuillet taché", "The Stained Leaf"),
       ("Le calife Uthman lisait quand on l'a tué. Tout le monde sait que le sang est tombé sur la page. Voici la page, me dit le marchand ; ou du moins un parchemin très ancien, une écriture sans points ni voyelles, et une tache brune. Mon expert l'a tenue à la lumière un long moment. « L'écriture a deux siècles au moins, dit-il. Pour la tache, je préférerais ne pas chercher. »",
        "The caliph Uthman was reading when they killed him. Everyone knows that the blood fell on the page. Here is the page, the merchant tells me; or at any rate a very old parchment, a script without dots or vowels, and a brown stain. My expert held it up to the light for a long while. \"The writing is two centuries old at least,\" he says. \"As for the stain, I would rather not look into it.\""),
       [
           opt("Ne pas chercher. L'acheter, et le lire debout.", "Do not look into it. Buy it, and read it standing.", pay("major") + E(20) + B(10) + legit("minor_legitimacy_gain") + keep("leaf", "oumma_court_leaf", "scroll", 90, ("Le Feuillet taché", "The Stained Leaf"), ("Parchemin, écriture ancienne, tache brune. Le verset est celui où il est dit que Dieu suffira.", "Parchment, ancient script, brown stain. The verse is the one that says that God will suffice.")), 45, poor("major"), can_pay("major")),
           opt("Chercher.", "Look into it.", S.duel(141, "b", "learning", "average_skill_rating", ("Du jus de grenade. Le marchand laisse la page et court", "Pomegranate juice. The merchant leaves the page and runs", B(20) + XP("learning", 1500)), ("On ne sait pas, et l'on n'ose plus se laver les mains", "There is no telling, and one no longer dares to wash one's hands", STRESS("medium") + "add_piety = medium_piety_gain\n")), 40),
           opt("Le renvoyer à Médine.", "Send it back to Medina.", pay("medium") + "add_piety = massive_piety_gain\n" + ulema(10) + stress(generous="-minor", zealous="-medium"), 25, "", can_pay("medium")),
       ], left=("root", "prayer"), theme="faith", bg="study", trigger=GT, once=True)
    ev(142, ("Sortie de la relique", "The Relic Goes Out"),
       ("Il n'a pas plu depuis l'automne. La ville demande que l'on sorte la relique, sur un brancard, jusqu'aux champs. Le ciel est d'un bleu parfait. Si la pluie vient, elle sera à moi. Si elle ne vient pas, elle ne sera à personne, mais on se souviendra de qui marchait devant. Mon astronome a regardé les fourmis, et il conseille d'attendre jeudi.",
        "It has not rained since autumn. The city is asking for the relic to be carried out on a litter, as far as the fields. The sky is a perfect blue. If the rain comes, it will be mine. If it does not, it will be no one's, but they will remember who was walking in front. My astronomer has been watching the ants, and advises waiting until Thursday."),
       [
           opt("Jeudi.", "Thursday.", S.chances(142, "a", (60, "", "Il pleut avant la fin de la prière", "It rains before the prayer is over", E(20) + legit("medium_legitimacy_gain") + prosper(1)), (40, "", "Les fourmis se sont trompées", "The ants were mistaken", E(-5) + "add_piety = minor_piety_loss\n")) + stress(cynical="-minor", zealous="medium"), 45),
           opt("Maintenant, pieds nus, sans regarder les fourmis.", "Now, barefoot, without looking at the ants.", S.chances(142, "b", (35, "", "Un nuage, un seul, et il suffit", "One cloud, only one, and it is enough", E(30) + legit("major_legitimacy_gain") + prosper(1) + "add_piety = major_piety_gain\n"), (65, "", "La poussière. Mais ils vous ont vu marcher", "Dust. But they saw you walk", "add_piety = major_piety_gain\n" + E(5))) + stress(zealous="-medium", cynical="medium"), 45),
           opt("Des citernes, plutôt.", "Cisterns, rather.", pay("medium") + E(-5) + prosper(2), 25, "", can_pay("medium")),
       ], left=("root", "worry"), theme="faith", bg="farmland", trigger=GT, once=True)
    ev(143, ("Le reliquaire est vide", "The Reliquary Is Empty"),
       ("Le coffret était à sa place, fermé, et léger. Le gardien jure sur ses enfants. Il en a sept, et il jure sur chacun. Dehors, la file des pèlerins attend déjà ; ils viennent de loin et ils ont apporté des figues. Personne ne sait encore, sauf le gardien, moi, et quelqu'un d'autre.",
        "The casket was in its place, locked, and light. The keeper swears on his children. He has seven, and swears on each of them. Outside, the line of pilgrims is already waiting; they have come a long way and have brought figs. Nobody knows yet, except the keeper, myself, and someone else."),
       [
           opt("Fermer les portes de la ville, et chercher.", "Shut the gates of the city, and search.", S.duel(143, "a", "intrigue", "average_skill_rating", ("Dans un sac de lentilles, à la porte du Sud", "In a sack of lentils, at the south gate", E(20) + "add_prestige = medium_prestige_gain\n"), ("Rien, et maintenant tout le monde sait", "Nothing, and now everyone knows", E(-25) + legit("minor_legitimacy_loss"))), 45),
           opt("Laisser entrer les pèlerins devant le coffret fermé.", "Let the pilgrims in before the closed casket.", E(5) + "add_piety = medium_piety_loss\n" + STRESS("medium") + stress(honest="major", deceitful="-medium"), 35),
           opt("Ouvrir le coffret devant eux.", "Open the casket in front of them.", E(-15) + S.chances(143, "c", (45, "", "Le soir, on la retrouve sur le seuil, dans des figues", "That evening it is found on the doorstep, among figs", E(35) + "add_piety = major_piety_gain\n"), (55, "", "Ils prient devant le vide, et repartent consolés", "They pray before the empty space, and leave comforted", "add_piety = medium_piety_gain\n")) + stress(honest="-medium"), 30),
       ], left=("root", "shock"), theme="secret", bg="temple_mosque", trigger=GT, once=True)


def threats():
    ev = S.ev
    ev(200, ("La liste des livres à brûler", "The List of Books to Burn"),
       ("Trois juristes, une liste. La philosophie, la logique, l'astrologie, « et ce qui y ressemble ». Ils sont polis. Ils ne menacent pas ; ils parlent de la foule. L'un d'eux a tenu à préciser qu'il avait lu tous ces livres, afin de pouvoir les condamner, et que certains étaient très beaux. Il m'a semblé qu'il me demandait quelque chose, mais je ne suis pas sûr de quoi.",
        "Three jurists, one list. Philosophy, logic, astrology, \"and whatever resembles them\". They are courteous. They do not threaten; they speak of the crowd. One of them was anxious to make it clear that he had read all of these books, so as to be able to condemn them, and that some were very beautiful. It seemed to me that he was asking me for something, but I am not certain what."),
       [
           opt("Un grand feu, avec de vieux registres d'impôts dedans.", "A great fire, with old tax registers in it.", S.duel(200, "a", "intrigue", "average_skill_rating", ("Les livres dorment dans une citerne sèche", "The books are asleep in a dry cistern", ulema(10) + E(-5)), ("Quelqu'un ramasse une page. C'est un registre d'impôts", "Someone picks up a page. It is a tax register", ulema(-10) + E(-10) + "add_prestige = medium_prestige_loss\n")) + stress(honest="medium", deceitful="-medium"), 45),
           opt("Brûler ce qui est sur la liste.", "Burn what is on the list.", B(-35) + E(-15) + ulema(15) + "add_piety = major_piety_gain\n" + STRESS("medium") + stress(zealous="-medium"), 20, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("« Restez dîner. Nous en lirons un. »", "\"Stay for dinner. We will read one.\"", S.duel(200, "c", "learning", "high_skill_rating", ("Ils partent à l'aube, avec le livre", "They leave at dawn, with the book", B(10) + E(15) + ulema(5)), ("Ils partent avant le dessert, sans saluer", "They leave before the fruit, without a farewell", ulema(-15))) + stress(craven="medium"), 40),
       ], left=("root", "worry"), theme="faith", bg="council_chamber", trigger=GT, once=True)
    ev(201, ("Le feu", "Fire"),
       ("Une lampe, un courant d'air. Quand je suis arrivé, la fenêtre du nord était orange. [copyist.GetFirstName|U] était dedans, il passait les volumes par la porte, dans l'ordre du catalogue. On lui criait de prendre les plus précieux. Il répondait qu'on ne savait pas encore lesquels.",
        "A lamp, a draft. When I arrived, the north window was orange. [copyist.GetFirstName|U] was inside, passing the volumes out through the door, in the order of the catalog. People were shouting at him to take the most precious ones. He was answering that we did not yet know which they were."),
       [
           opt("Entrer.", "Go in.", S.duel(201, "a", "prowess", "average_skill_rating", ("Lui, vous, et la moitié des volumes", "He, you, and half the volumes", B(-15) + E(20) + "add_prestige = major_prestige_gain\n" + like("copyist", "trust", 60)), ("Lui, vous, et des brûlures", "He, you, and burns", B(-25) + E(15) + "increase_wounds_no_death_effect = { REASON = fire }\n" + like("copyist", "trust", 60))) + stress(brave="-medium", craven="major"), 45),
           opt("Le faire tirer dehors de force.", "Have him dragged out by force.", B(-35) + like("copyist", "grateful", 10) + STRESS("medium"), 40),
           opt("Une chaîne de seaux depuis la mosquée.", "A chain of buckets from the mosque.", S.duel(201, "c", "stewardship", "average_skill_rating", ("Le toit tient. L'encre a coulé, on la relira", "The roof holds. The ink has run; it can still be read", B(-15)), ("Le toit ne tient pas", "The roof does not hold", B(-30) + "scope:copyist ?= { death = { death_reason = death_burned } }\n" + STRESS("major"))), 40),
       ], left=("root", "shock"), theme="disaster", bg="burning_building", trigger=GT + alive("copyist"), immediate=COPY, once=True)
    ev(202, ("Un Aristote trop parfait", "Too Perfect an Aristotle"),
       ("Le plus beau livre de la maison est un faux. [translator.GetFirstName|U] l'a su à la page soixante, où Aristote cite un proverbe de Bassora. Cela fait trois ans que nous le montrons aux ambassadeurs. Le faussaire a été retrouvé : c'est un étudiant pauvre, qui a composé le traité lui-même, en deux hivers. [translator.GetFirstName|U] se racle la gorge. « Il faut dire, avoue-t-il, que c'est un assez bon traité. »",
        "The finest book in the house is a forgery. [translator.GetFirstName|U] knew it at page sixty, where Aristotle quotes a proverb from Basra. We have been showing it to ambassadors for three years. The forger has been found: a poor student, who composed the treatise himself, over two winters. [translator.GetFirstName|U] clears his throat. \"It must be said,\" he admits, \"that it is a rather good treatise.\""),
       [
           opt("Engager l'étudiant. Sous son vrai nom.", "Hire the student. Under his real name.", pay("minor") + B(20) + E(5) + stress(forgiving="-medium", vengeful="minor"), 45, "", can_pay("minor")),
           opt("Arracher la page soixante.", "Tear out page sixty.", E(10) + STRESS("minor") + stress(honest="major", deceitful="-minor"), 25),
           opt("Le dire aux ambassadeurs, avant qu'ils ne le découvrent.", "Tell the ambassadors, before they find out.", B(5) + E(-10) + "add_prestige = medium_prestige_gain\n" + stress(honest="-medium", arrogant="medium"), 35),
       ], left=("root", "disbelief"), right=("scope:translator", "shame"), theme="learning", bg="study", trigger=GT + alive("translator"), immediate=TRAD, once=True)
    ev(203, ("L'enfant n'aime pas lire", "The Child Who Does Not Read"),
       ("[heir.GetFirstName|U] a utilisé une géographie pour caler une porte. Je l'ai su par hasard, en ramassant la géographie. Nous avons eu une conversation. Mon enfant pense que les livres sont des lettres écrites par des gens qui n'avaient personne à qui parler. Je n'ai pas trouvé de réponse sur le moment. Tout ce que j'ai bâti ici reposera un jour entre ces mains-là, sous cette porte-là.",
        "[heir.GetFirstName|U] used a geography to wedge a door. I found out by chance, when I picked up the geography. We had a conversation. My child thinks that books are letters written by people who had nobody to talk to. I could not think of an answer at the time. Everything I have built here will one day rest in those hands, under that door."),
       [
           opt("Lire avec [heir.GetFirstName], une page chaque soir.", "Read with [heir.GetFirstName], one page every evening.", "scope:heir ?= {\n\tadd_learning_skill = 1\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 30 }\n}\n" + STRESS("medium", "loss") + E(-5) + stress(impatient="medium", patient="-minor"), 50),
           opt("Lui montrer la page des routes, et partir en voir une.", "Show my child the page with the roads, and go to see one.", "scope:heir ?= {\n\tadd_martial_skill = 1\n\tadd_opinion = { target = root modifier = pleased_opinion opinion = 20 }\n}\n" + B(5), 40),
           opt("Consulter un juriste au sujet des waqfs.", "Consult a jurist on the subject of waqfs.", B(5) + S.tip("waqf_hint", "La décision « Donner la bibliothèque en waqf » met les livres à l'abri.", "The decision \"Endow the Library as a Waqf\" puts the books out of harm's way.", "") + STRESS("minor"), 30),
       ], left=("root", "sadness"), right=("scope:heir", "boredom"), theme="family", bg="corridor_day", trigger=GT + "player_heir ?= {\n\tis_alive = yes\n\tis_child_of = root\n\tage >= 8\n}\n", immediate="player_heir ?= { save_scope_as = heir }\n", once=True)
    ev(300, ("Ce que l'on dira de nous", "What They Will Say of Us"),
       ("Un voyageur est venu de très loin. Il a passé dix jours chez nous sans donner son nom. Le dernier soir, il a sorti un cahier, et il nous a lu ce qu'il écrivait : une ville où les portiers citent des vers, où l'on se bat pour des conjugaisons, où la nuit sent l'huile et le papier. Nous nous sommes regardés. [poet.GetFirstName|U] a dit que c'était exagéré. Personne n'a voulu que l'on change un mot.",
        "A traveler came from very far away. He spent ten days with us without giving his name. On the last evening he took out a notebook and read us what he had been writing: a city where the doorkeepers quote poetry, where people come to blows over conjugations, where the night smells of oil and paper. We looked at one another. [poet.GetFirstName|U] said that it was exaggerated. Nobody wanted a single word changed."),
       [
           opt("Lui offrir une copie de tout ce qu'il voudra.", "Offer him a copy of anything he likes.", cmod("oumma_court_golden_modifier", 40) + housemod("oumma_court_house_modifier", 100) + "add_prestige = massive_prestige_gain\n" + county("oumma_court_library_modifier", 60), 60),
           opt("« Et la page des défauts ? »", "\"And the page about our faults?\"", cmod("oumma_court_golden_modifier", 40) + housemod("oumma_court_house_modifier", 100) + "add_piety = major_piety_gain\nadd_prestige = major_prestige_gain\n" + STRESS("major", "loss") + stress(arrogant="minor", humble="-medium"), 40),
       ], left=("root", "happiness"), theme="learning", bg="feast",
       variants=(("NOT = { exists = scope:poet }", "Un voyageur est venu de très loin. Il a passé dix jours chez nous sans donner son nom. Le dernier soir, il a sorti un cahier, et il nous a lu ce qu'il écrivait : une ville où les portiers citent des vers, où l'on se bat pour des conjugaisons, où la nuit sent l'huile et le papier. Nous nous sommes regardés. Quelqu'un a dit que c'était exagéré. Personne n'a voulu que l'on change un mot.",
                  "A traveler came from very far away. He spent ten days with us without giving his name. On the last evening he took out a notebook and read us what he had been writing: a city where the doorkeepers quote poetry, where people come to blows over conjugations, where the night smells of oil and paper. We looked at one another. Someone said that it was exaggerated. Nobody wanted a single word changed."),))
    ev(301, ("Pour quiconque sait lire", "For Whoever Can Read"),
       ("L'acte est court. Les livres, la salle, les lampes, le revenu de deux moulins : donnés à Dieu, pour quiconque sait lire et pour quiconque veut apprendre. Le juge a demandé s'il fallait exclure quelqu'un. J'ai réfléchi, plume en main, à quelques noms. Puis [copyist.GetFirstName] a toussé, et j'ai signé. En sortant, j'ai demandé un livre à emprunter. On m'a demandé une caution.",
        "The deed is short. The books, the room, the lamps, the income of two mills: given to God, for whoever can read and for whoever wants to learn. The judge asked whether anyone ought to be excluded. I thought it over, pen in hand, and a few names came to mind. Then [copyist.GetFirstName] coughed, and I signed. On my way out I asked to borrow a book. They asked me for a deposit."),
       [
           opt("Verser la caution.", "Pay the deposit.", county("oumma_court_library_modifier") + "oumma_register_waqf_effect = { COUNTY = capital_county }\n" + housemod("oumma_court_house_modifier", 100) + "add_piety = massive_piety_gain\n" + ulema(10) + prosper(1) + STRESS("major", "loss") + "if = {\n\tlimit = { has_trait = oumma_waqf_patron }\n\tadd_prestige = medium_prestige_gain\n}\nelse = { add_trait = oumma_waqf_patron }\n" + END, 100),
       ], left=("root", "writing"), right=("scope:copyist", "happiness"), theme="learning", bg="study", trigger=GT, immediate=COPY)
    ev(310, ("La salle au nord", "The North Room"),
       ("Vingt ans, peut-être. La table est tachée, les coussins ont pris la forme des gens. Certains sont morts, d'autres sont célèbres, deux ne se parlent plus à cause d'un adverbe. Je me suis assis avant l'arrivée des autres. On entend le papier travailler, la nuit, quand le temps change. J'ai cru longtemps que c'étaient des souris.",
        "Twenty years, perhaps. The table is stained, the cushions have taken the shape of people. Some are dead, others are famous, two are no longer on speaking terms because of an adverb. I sat down before the others arrived. At night, when the weather changes, you can hear the paper shifting. For a long time I thought it was mice."),
       [
           opt("Que la maison suive son cours, sans moi à sa tête.", "Let the house go its own way, without me at the head of it.", housemod("oumma_court_house_modifier", 60) + cmod("oumma_court_scholar_modifier", 25) + STRESS("major", "loss") + END, 55),
           opt("Encore une soirée. Puis une autre.", "One more evening. Then another.", pay("medium") + E(20) + "hidden_effect = { scope:story = { set_variable = { name = beats value = 8 } } }\n", 45, poor("medium"), can_pay("medium")),
       ], left=("root", "personality_content"), theme="learning", bg="study", trigger=GT)
    ev(320, ("Personne n'est venu", "Nobody Came"),
       ("Les coussins étaient prêts. Nous étions trois, dont le portier. Le poète est chez un autre, les ambassadeurs passent par une autre route, et l'on m'a rendu un livre avec un mot de condoléances, par erreur. J'ai fait éteindre trente-neuf lampes. La quarantième éclaire très bien une selle.",
        "The cushions were ready. There were three of us, counting the doorkeeper. The poet is with someone else, the ambassadors travel by another road, and a book was returned to me with a note of condolence, by mistake. I had thirty-nine lamps put out. The fortieth lights a saddle very well."),
       [
           opt("Donner les livres à une école.", "Give the books to a school.", "add_piety = major_piety_gain\n" + prosper(1) + stress(generous="-minor"), 50),
           opt("Les vendre au poids.", "Sell them by weight.", "add_gold = major_gold_value\nadd_prestige = medium_prestige_loss\n" + stress(greedy="-medium"), 40),
       ], left=("root", "sadness"), theme="learning", bg="feast")


def main():
    scripts()
    opening()
    evenings()
    books()
    relics()
    threats()
    S.write_events("events/oumma_court_events.txt")
    write_loc(S.L, NS)
    print("maison des livres écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
