"""Récit du Mahdi, premier acte allongé (0.15.0) : le frère du prêcheur, les décisions de Kairouan, puis la guerre
du soulèvement vécue dans le palais de l'émir. Appelé par gen_mahdi_story.py.

Sources des scènes : la fuite de Ziyadat Allah III (909), la bataille d'al-Urbus (18 mars 909), l'or donné du haut
du trône, la fausse victoire, Abu al-Abbas prisonnier à Kairouan. Les autres fins sont des hypothèses assumées.
"""
import mahdi_common
from mahdi_common import A, D, GT, PRE, V, cmod, has, once, ref, setv
from story_lib import can_pay, decision, later, legit, like, mods_file, opt, pay, poor, stress

NS = "oumma_dawa"
BRO = ref("brother")
WAR = GT + "scope:story = { has_variable = war }\n"
FOE = ("random_character_war = {\n\tlimit = { using_cb = oumma_rival_mahdi_war }\n"
       "\tprimary_attacker = { save_scope_as = mahdi }\n}\n")
HOST = "any_owned_story = { story_type = oumma_story_dawa }\n"
STORY = "random_owned_story = {\n\tlimit = { story_type = oumma_story_dawa }\n\tsave_scope_as = story\n}\n"
CAMELS = "scope:story = { has_variable = camels }\n"


def army(name, levies, kind, stacks):
    """Troupe levée par l'émir. Pour l'ordinateur, elle est réduite : le Mahdi doit pouvoir gagner sans joueur."""
    size = f"{{\n\t\tvalue = {levies}\n\t\tif = {{\n\t\t\tlimit = {{ root = {{ is_ai = yes }} }}\n\t\t\tmultiply = 0.4\n\t\t}}\n\t}}"
    return mahdi_common.army(name, size, kind, stacks)


def files():
    rows = (
        ("oumma_dawa_wall_modifier", "martial_positive", "defender_advantage = 5\ncontrolled_province_advantage = 3",
         "Le mur de Raqqada", "The Wall of Raqqada", "De la terre battue, haute de quinze coudées. Tout Kairouan est venu regarder.", "Rammed earth, fifteen cubits high. All of Kairouan came to watch."),
        ("oumma_dawa_ribat_modifier", "piety_positive", "levy_size = 0.1\nmonthly_piety = 0.5\nclergy_opinion = 5",
         "Les ribats relevés", "The Ribats Restored", "Sur la côte, des hommes prient la nuit et montent la garde le jour.", "Along the coast, men pray by night and stand watch by day."),
        ("oumma_dawa_basin_modifier", "county_modifier_prosperity_positive", "all_tax_mult = 0.1\npopular_opinion_add = 15",
         "Les bassins de Kairouan", "The Basins of Kairouan", "L'eau descend des collines et dort dans des bassins ronds, sous les murs.", "Water comes down from the hills and sleeps in round basins below the walls."),
        ("oumma_dawa_false_victory_modifier", "prestige_positive", "levy_reinforcement_rate = 0.2\nmonthly_prestige = 0.5",
         "Une victoire annoncée", "A Victory Proclaimed", "Des têtes ont défilé dans Kairouan. On n'a pas dit à qui elles appartenaient.", "Heads were paraded through Kairouan. Nobody said whose they were."),
        ("oumma_dawa_prince_modifier", "martial_positive", "defender_advantage = 6\nknight_effectiveness_mult = 0.25",
         "Le prince à la tête de l'armée", "The Prince at the Head of the Army", "Enfin un chef que les soldats connaissent.", "At last, a leader the soldiers know."),
        ("oumma_dawa_broken_modifier", "martial_negative", "defender_advantage = -6\nlevy_reinforcement_rate = -0.3",
         "Le dos à la plaine", "Backs to the Plain", "Les hommes regardent les routes du sud, pas celles du nord.", "The men watch the roads to the south, not those to the north."),
        ("oumma_dawa_defiant_modifier", "martial_positive", "defender_advantage = 5\nlevy_size = 0.15",
         "Kairouan prend les armes", "Kairouan Takes Up Arms", "Les tanneurs, les étudiants et deux cadis montent la garde sur le mur.", "Tanners, students and two judges stand watch on the wall."),
        ("oumma_dawa_victor_modifier", "prestige_positive", "monthly_dynasty_prestige_mult = 0.1\nvassal_opinion = 10\nmonthly_legitimacy_add = 0.3",
         "Vainqueur du Mahdi", "Victor over the Mahdi", "La fin des temps s'est présentée aux portes de Kairouan. On l'a renvoyée.", "The end of time came to the gates of Kairouan. It was sent away."),
        ("oumma_dawa_exile_modifier", "diplomacy_negative", "monthly_prestige_gain_mult = -0.25\nstress_gain_mult = 0.2",
         "Émir sans pays", "Emir Without a Country", "On vous reçoit partout avec politesse, et nulle part deux fois.", "Everywhere you are received politely, and nowhere twice."),
    )
    A.put("common/modifiers/oumma_dawa_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        A.text(k, fr, en)
        A.text(k + "_desc", dfr, den)
    for k, fr, en in (
        ("oumma_dawa_brother_label", "Le frère du prêcheur", "The Preacher's Brother"),
        ("oumma_dawa_will_label", "Fermeté de Kairouan", "Resolve of Kairouan"),
        ("oumma_dawa_will_label_tt", "Ce que la ville est prête à supporter pour vous. Elle s'use pendant la guerre. À 70, Kairouan prend les armes. Sous 25, elle cherche un autre maître.",
         "What the city is willing to bear for you. It wears away during the war. At 70, Kairouan takes up arms. Below 25, it looks for another master."),
        ("oumma_dawa_host_army", "Armée de Kairouan", "Army of Kairouan"),
        ("oumma_dawa_city_army", "Volontaires de Kairouan", "Volunteers of Kairouan"),
    ):
        A.text(k, fr, en)

    shown = "any_owned_story = {\n\tstory_type = oumma_story_dawa\n\tNOT = { has_variable = war }\n}\n"
    A.put("common/decisions/oumma_dawa_decisions.txt", "\n" + decision(
        A, "oumma_dawa_counsel_decision", ("Répondre au prêcheur", "Answer the Preacher"),
        ("Il a des paroles, et j'ai des chaires, des juristes et un trésor. On ne combat pas un sermon avec des lances.",
         "He has words, and I have pulpits, jurists and a treasury. One does not fight a sermon with spears."),
        ("Agir contre la prédication chez les Kutama.", "Act against the preaching among the Kutama."), ("Réunir le conseil", "Call the Council"),
        shown, STORY + "trigger_event = oumma_dawa.0040\n", years=2, ai=60, picture="decision_erudition") + "\n" + decision(
        A, "oumma_dawa_works_decision", ("Préparer Kairouan", "Prepare Kairouan"),
        ("Personne ne me croit encore. Tant mieux : la pierre coûte moins cher avant la peur.",
         "Nobody believes me yet. So much the better: stone is cheaper before the fear."),
        ("Bâtir pour le jour où la montagne descendra.", "Build for the day the mountain comes down."), ("Appeler les maçons", "Summon the Masons"),
        shown, STORY + "trigger_event = oumma_dawa.0041\n", years=2, ai=60, picture="decision_castle_view"))

    A.put("common/scripted_effects/oumma_dawa_war_effects.txt", """
# scope = souverain de Kairouan, scope:story = son récit. Abu al-Abbas, frère aîné du prêcheur.
oumma_dawa_create_brother_effect = {
	if = {
		limit = { NOT = { scope:story.var:brother ?= { is_alive = yes } } }
		create_character = {
			name = oumma_person_abu_al_abbas_muhammad
			age = { 42 50 }
			gender_female_chance = 0
			faith = faith:shia
			rite = rite:ismaili
			culture = culture:yemeni
			dynasty = none
			employer = root
			trait = education_learning_4
			trait = gregarious
			trait = arrogant
			trait = impatient
			random_traits = no
			save_scope_as = brother
		}
		scope:story = { set_variable = { name = brother value = scope:brother } }
		set_global_variable = { name = oumma_dawa_brother value = scope:brother }
	}
}

# scope = souverain de Kairouan en guerre. Il abandonne son royaume dans la nuit : le Mahdi a gagné.
oumma_dawa_flight_effect = {
	custom_tooltip = oumma_dawa_flight_tt
	hidden_effect = {
		scope:story = { set_variable = { name = fled value = yes } }
		add_character_flag = { flag = oumma_dawa_fled days = 30 }
		random_character_war = {
			limit = {
				using_cb = oumma_rival_mahdi_war
				primary_defender = root
			}
			end_war = attacker
		}
	}
}
""")
    A.text("oumma_dawa_flight_tt", "#N La guerre prend fin : le Mahdi prend [GetTitleByKey('k_africa').GetName].#!", "#N The war ends: the Mahdi takes [GetTitleByKey('k_africa').GetName].#!")
    A.put("common/on_action/oumma_dawa_war_on_actions.txt", """
oumma_dawa_war_events = {
	random_events = {
		120 = oumma_dawa.0101
		100 = oumma_dawa.0102
		120 = oumma_dawa.0103
		120 = oumma_dawa.0104
		100 = oumma_dawa.0105
		130 = oumma_dawa.0106
		110 = oumma_dawa.0107
		40 = oumma_dawa.0110
	}
}
""")


def events():
    ev = A.ev
    # Le frère ------------------------------------------------------------------
    ev(30, ("Un marchand trop cultivé", "Too Learned a Merchant"),
       ("La caravane venait d'Égypte. Le chef de poste a trouvé que l'un des marchands connaissait mal le prix du poivre et très bien celui des manuscrits. On l'a fouillé, puis fouetté, sans rien en tirer, sinon des vers. C'est un des Kutama de la prison qui a fini par se trahir : en voyant entrer le prisonnier, il s'est levé. [brother.GetFirstName] est le frère aîné du prêcheur.",
        "The caravan came from Egypt. The post commander found that one of the merchants knew little of the price of pepper and a great deal of the price of manuscripts. He was searched, then whipped, and yielded nothing but verses. It was a Kutama in the prison who finally gave him away: when the prisoner was brought in, he stood up. [brother.GetFirstName] is the preacher's elder brother."),
       [
           opt("Chez le bourreau. Je veux le nom de l'imam, et la route qu'il a prise.", "To the torturer. I want the imam's name, and the road he took.",
               A.duel(30, "a", "intrigue", "scope:brother",
                      ("Il donne une ville : Sijilmasa", "He gives up a city: Sijilmasa", D(-15) + V(5)),
                      ("Il donne sept noms, tous de poètes morts", "He gives up seven names, all of them dead poets", D(5))) + "add_dread = medium_dread_gain\n" + stress(compassionate="medium", sadistic="-medium"), 35, "ai_value_modifier = { ai_compassion = -0.4 }"),
           opt("Une cellule sèche, une lampe et tous les livres qu'il demandera.", "A dry cell, a lamp, and any book he asks for.", D(-5) + setv("brother_books") + stress(patient="-minor", impatient="minor"), 45),
           opt("Écrire au prêcheur : son silence contre son frère.", "Write to the preacher: his silence for his brother.",
               A.duel(30, "c", "diplomacy", "scope:preacher",
                      ("Pendant deux ans, la montagne se tait", "For two years, the mountain is silent", D(-25)),
                      ("« J'ai prêté serment à l'imam, pas à ma mère », répond-il", "\"I swore my oath to the imam, not to my mother,\" he replies", D(10))), 40),
       ], left=("root", "personality_cynical"), right=("scope:brother", "prisondungeon"), theme="prison", bg="dungeon",
       trigger=GT + has("preacher") + "current_date >= 897.1.1", immediate=PRE + "oumma_dawa_create_brother_effect = yes\nhard_imprison_character_effect = {\n\tTARGET = scope:brother\n\tIMPRISONER = root\n}\n", once=True)

    ev(31, ("Le prisonnier qui discute", "The Prisoner Who Argues"),
       ("Le geôlier demande à changer de poste. Il n'en dort plus. [brother.GetFirstName] ne crie pas, ne supplie pas : il raisonne, à travers la porte, toute la nuit. Deux gardiens prient déjà autrement. Je suis descendu voir. Il m'a salué par mon nom et mes titres, tous, dans l'ordre, puis il m'a dit : « Mon frère est un homme simple. Il croit que l'on conquiert un royaume pour le donner. Nous pourrions parler, vous et moi. »",
        "The jailer asks for another post. He can no longer sleep. [brother.GetFirstName] does not shout or beg: he reasons, through the door, all night long. Two guards already pray differently. I went down to see. He greeted me by my name and my titles, all of them, in order, and then he said: \"My brother is a simple man. He believes one conquers a kingdom in order to give it away. We might talk, you and I.\""),
       [
           opt("Asseyez-vous. Parlons de votre frère.", "Sit down. Let us talk about your brother.",
               A.duel(31, "a", "learning", "scope:brother",
                      ("À l'aube, il écrit pour vous une lettre aux Kutama", "At dawn, he writes a letter to the Kutama for you", D(-20) + setv("brother_turned") + "scope:brother = { add_opinion = { target = root modifier = respect_opinion opinion = 40 } }\n"),
                      ("À l'aube, c'est vous qui posez les questions", "At dawn, it is you who are asking the questions", D(10) + V(-5) + "add_piety = medium_piety_loss\nadd_learning_lifestyle_xp = 1000\n")), 45, "ai_value_modifier = { ai_rationality = 0.3 }"),
           opt("Murer la porte. Laisser une fente pour le pain.", "Wall up the door. Leave a slit for the bread.", D(-5) + "add_dread = minor_dread_gain\n" + setv("brother_walled") + stress(compassionate="medium"), 35),
           opt("L'inviter à disputer dans la grande mosquée, enchaîné.", "Have him debate in the great mosque, in chains.",
               A.duel(31, "c", "diplomacy", "scope:brother",
                      ("Les juristes le déchirent, et la ville se presse derrière vous", "The jurists tear him apart, and the city gathers behind you", V(20) + D(-5) + "add_piety = medium_piety_gain\n"),
                      ("Les chaînes plaident mieux que lui", "The chains plead better than he does", V(-15) + D(10))), 30),
       ], left=("root", "interested"), right=("scope:brother", "debating"), theme="prison", bg="dungeon", trigger=GT + "scope:story.var:brother ?= {\n\tis_alive = yes\n\tis_imprisoned_by = root\n}\n", immediate=BRO, once=True)

    ev(32, ("La nuit des portes ouvertes", "The Night of Open Doors"),
       ("Tout a commencé par la solde. Au milieu de la nuit, les soldats de la garnison sont allés aux prisons et ont ouvert toutes les portes, pour faire nombre. Les voleurs sont allés chez les orfèvres. Les Kutama sont partis en silence, l'un derrière l'autre, comme pour une prière. Et [brother.GetFirstName] a pris le temps de ranger ses livres. Il a laissé un mot : « Merci pour la lampe. »",
        "It all began with the pay. In the middle of the night, the soldiers of the garrison went to the prisons and opened every door, to swell their numbers. The thieves went to the goldsmiths. The Kutama left in silence, one behind another, as if for prayer. And [brother.GetFirstName] took the time to put his books in order. He left a note: \"Thank you for the lamp.\""),
       [
           opt("Des cavaliers sur la route de Tripoli. Celui-là, je le veux.", "Riders on the Tripoli road. That one, I want back.",
               pay("minor") + A.duel(32, "a", "martial", "scope:brother",
                      ("On le ramène assis à l'envers sur une mule", "He is brought back seated backward on a mule", V(10) + D(-5)),
                      ("On ramène la mule", "They bring back the mule", D(10) + "scope:brother = {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n\tmove_to_pool = yes\n}\n")), 45, "", can_pay("minor")),
           opt("Payer la garnison d'abord. Le reste ensuite.", "Pay the garrison first. The rest can follow.", pay("medium") + V(15) + "scope:brother = {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n\tmove_to_pool = yes\n}\n", 45, poor("medium"), can_pay("medium")),
           opt("Pendre un soldat sur dix.", "Hang one soldier in ten.", V(-20) + "add_dread = major_dread_gain\nscope:brother = {\n\tif = {\n\t\tlimit = { is_imprisoned = yes }\n\t\trelease_from_prison = yes\n\t}\n\tmove_to_pool = yes\n}\n" + stress(compassionate="major", vengeful="-minor"), 20, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
       ], left=("root", "anger"), right=("scope:brother", "scheme"), theme="prison", bg="alley_night",
       trigger=GT + "scope:story.var:brother ?= {\n\tis_alive = yes\n\tis_imprisoned_by = root\n}\nscope:story = {\n\tNOT = { has_variable = brother_turned }\n\tNOT = { has_variable = brother_walled }\n}\ncurrent_date >= 904.1.1", immediate=BRO, once=True)

    # Conseil et chantiers --------------------------------------------------------
    t1, m1 = once("c_friday")
    t2, m2 = once("c_rent")
    t3, m3 = once("c_spies")
    t4, m4 = once("c_clans")
    ev(40, ("Des paroles contre des paroles", "Words Against Words"),
       ("Le conseil s'est réuni autour d'une carte des montagnes, dessinée par un homme qui n'y est jamais monté. Le cadi veut qu'on prêche, le trésorier veut qu'on remette l'impôt, le chef des postes veut des espions. Chacun demande de l'argent à l'autre. Le vieux cadi a tout de même dit une chose juste : « Il leur parle tous les vendredis. Et nous, quand leur avons-nous parlé ? »",
        "The council has gathered around a map of the mountains, drawn by a man who has never climbed them. The qadi wants preaching, the treasurer wants the tax remitted, the postmaster wants spies. Each asks another to pay. The old qadi did say one true thing: \"He speaks to them every Friday. And we, when did we last speak to them?\""),
       [
           opt("Un juriste dans chaque village de la montagne, tous les vendredis.", "A jurist in every mountain village, every Friday.",
               m1 + A.duel(40, "a", "learning", "decent_skill_rating",
                           ("On les écoute, par politesse d'abord", "They are listened to, out of politeness at first", D(-15) + V(5) + "add_piety = medium_piety_gain\n"),
                           ("Trois se sont convertis, et ce sont les meilleurs", "Three have converted, and they were the best", D(10))), 50, "", t1),
           opt("Trois ans sans impôt pour les vallées fidèles.", "Three years without taxes for the loyal valleys.", m2 + pay("medium") + D(-15) + V(5) + stress(greedy="medium", generous="-minor"), 45, poor("medium"), t2 + can_pay("medium")),
           opt("Des espions parmi les pèlerins du retour.", "Spies among the returning pilgrims.",
               m3 + pay("minor") + A.duel(40, "c", "intrigue", "decent_skill_rating",
                                         ("Vous savez désormais où il dort, et avec qui il parle", "You now know where he sleeps, and with whom he speaks", D(-15) + "add_intrigue_lifestyle_xp = 750\n"),
                                         ("Leurs rapports sont excellents. Il les dicte lui-même", "Their reports are excellent. He dictates them himself", D(5) + V(-5))), 40, "", t3 + can_pay("minor")),
           opt("Il y a chez les Kutama des chefs qu'il a ruinés. Écrivez-leur.", "There are chiefs among the Kutama whom he has ruined. Write to them.",
               m4 + A.duel(40, "d", "diplomacy", "decent_skill_rating",
                           ("Deux clans barrent la route des vallées", "Two clans block the road to the valleys", D(-20)),
                           ("Ils viennent dîner, promettent, et rentrent lui raconter le menu", "They come to dine, make promises, and go home to tell him the menu", D(5))), 40, "", t4),
           opt("Rien ce mois-ci. Le conseil est levé.", "Nothing this month. The council is dismissed.", "add_stress = minor_stress_loss\n", 5),
       ], left=("root", "thinking"), theme="debate", bg="council_chamber", trigger=GT)

    t1, m1 = once("w_wall")
    t2, m2 = once("w_basins")
    t3, m3 = once("w_ribats")
    t4, m4 = once("camels")
    ev(41, ("Les maçons attendent", "The Masons Are Waiting"),
       ("Raqqada a des jardins, des bassins, quatre pavillons et pas de mur. Mon ancêtre disait que l'on y dormait mieux que nulle part au monde, et c'est vrai, je n'y ai jamais entendu une sentinelle. L'architecte a étalé ses plans à même le sol. Il attend. Derrière lui, mon intendant attend aussi, avec un autre papier, plié en quatre, qui parle de chameaux.",
        "Raqqada has gardens, pools, four pavilions, and no wall. My forefather used to say that nowhere in the world does one sleep better, and it is true: I have never heard a sentry there. The architect has spread his plans on the floor. He waits. Behind him my steward is waiting too, with another paper, folded in four, which is about camels."),
       [
           opt("Un mur. De la terre battue, haut et vite.", "A wall. Rammed earth, high and fast.", m1 + pay("medium") + V(15) + cmod("oumma_dawa_wall_modifier", 20), 55, poor("medium"), t1 + can_pay("medium")),
           opt("Des bassins sous la ville. On ne se bat pas avec la soif.", "Basins below the city. Nobody fights well thirsty.", m2 + pay("medium") + V(15) + A.tip("basins", "Kairouan reçoit de grands bassins.", "Kairouan receives great basins.", "title:c_kairwan = { add_county_modifier = { modifier = oumma_dawa_basin_modifier } }\n") + "add_piety = minor_piety_gain\n", 45, poor("medium"), t2 + can_pay("medium")),
           opt("Relever les ribats de la côte, et y loger des volontaires.", "Restore the ribats on the coast, and lodge volunteers there.", m3 + pay("minor") + V(10) + D(-5) + cmod("oumma_dawa_ribat_modifier", 20), 50, "", t3 + can_pay("minor")),
           opt("Donnez-moi l'autre papier. Cinq cents chameaux, et pas un mot.", "Give me the other paper. Five hundred camels, and not a word.", m4 + pay("minor") + V(-15) + "add_stress = medium_stress_loss\n" + A.tip("camels", "Si vous devez fuir un jour, vous sauverez le trésor.", "If you ever have to flee, you will save the treasury.", "") + stress(brave="medium", craven="-medium"), 10, "ai_value_modifier = { ai_boldness = -0.5 }", t4 + can_pay("minor")),
           opt("Plus tard. Les jardins sont en fleur.", "Later. The gardens are in bloom.", V(-5) + "add_stress = minor_stress_loss\n", 5),
       ], left=("root", "survey"), theme="stewardship", bg="garden", trigger=GT)

    # La guerre -----------------------------------------------------------------
    foe = ("scope:mahdi", "personality_zealous")
    ev(100, ("Il a un visage", "He Has a Face"),
       ("Pendant quinze ans, on m'a parlé d'un absent. À présent il a un cheval, un parasol et une armée. [mahdi.GetFirstName] est sorti de sa cachette et la montagne est sortie avec lui. Mon chapelain cherche dans ses livres ce que l'on doit faire quand le Mahdi vient et que l'on est, soi, du mauvais côté. « Il est écrit que les tyrans fuient », lit-il. Puis il referme le livre, très doucement, comme sur une plaie.",
        "For fifteen years they told me about an absent man. Now he has a horse, a parasol and an army. [mahdi.GetFirstName] has come out of hiding, and the mountain has come out with him. My chaplain is searching his books for what one must do when the Mahdi comes and one is, oneself, on the wrong side. \"It is written that the tyrants flee,\" he reads. Then he closes the book, very gently, as one covers a wound."),
       [
           opt("Lisez à voix haute que je suis encore là.", "Then read aloud that I am still here.", V(15) + "add_prestige = medium_prestige_gain\n" + stress(brave="-medium", craven="medium"), 50, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Une proclamation dans chaque mosquée : Bagdad envoie ses armées.", "A proclamation in every mosque: Baghdad is sending its armies.",
               A.duel(100, "b", "intrigue", "decent_skill_rating",
                      ("On compte déjà les tentes que l'on n'a pas vues", "People are already counting tents they have not seen", V(20)),
                      ("On demande de quelle couleur sont ces armées, et quand elles arrivent", "People ask what color these armies are, and when they arrive", V(-10))) + stress(honest="medium", deceitful="-minor")
               + A.tip("write_baghdad", "Une lettre part aussi vers le calife de Bagdad.", "A letter also leaves for the caliph in Baghdad.", "title:d_sunni.holder ?= { trigger_event = { id = oumma_dawa.0023 days = 60 } }\n"), 45),
           opt("Mes cavaliers arabes à la frontière, ce soir.", "My Arab horsemen to the border, tonight.", pay("medium") + A.tip("riders", "Une armée se lève à Kairouan.", "An army rises in Kairouan.", army("oumma_dawa_host_army", 800, "light_horsemen", 5)), 50, poor("medium"), can_pay("medium")),
       ], left=("root", "shock"), right=foe, theme="war", trigger=WAR, immediate=FOE)

    ev(101, ("L'or sous la coupole", "Gold Beneath the Dome"),
       ("Je me suis assis sur le trône, sous la coupole, avec un tas d'or à main droite. On a fait entrer les volontaires un par un. Chacun a reçu une pleine poignée de dinars, une tape sur l'épaule et une lance. J'ai vu des bouchers, des chameliers, un poète. Vers le soir, un officier m'a dit à l'oreille que certains visages passaient pour la troisième fois, et que d'autres ne repasseraient plus du tout.",
        "I sat on the throne, beneath the dome, with a heap of gold at my right hand. The volunteers were brought in one by one. Each received a full handful of dinars, a clap on the shoulder and a spear. I saw butchers, camel drivers, a poet. Toward evening, an officer whispered in my ear that some faces were coming through for the third time, and that others would not be seen again at all."),
       [
           opt("Continuez. Un voleur qui tient une lance reste une lance.", "Go on. A thief who holds a spear is still a spear.",
               pay("major") + A.chances(101, "a",
                                        (60, "modifier = {\n\tadd = 25\n\tscope:story.var:will >= 55\n}", "La plupart sont encore là au matin", "Most of them are still there in the morning", V(10) + army("oumma_dawa_city_army", 2500, "bowmen", 4)),
                                        (40, "", "Au matin, on ramasse des lances devant la porte", "In the morning, they gather up spears outside the gate", V(-10) + army("oumma_dawa_city_army", 700, "bowmen", 1))), 50, poor("major"), can_pay("major")),
           opt("La moitié maintenant, la moitié après la bataille.", "Half now, half after the battle.", pay("medium") + V(-5) + A.tip("half_pay", "Une armée de volontaires vous rejoint.", "An army of volunteers joins you.", army("oumma_dawa_city_army", 1200, "bowmen", 2)), 45, poor("medium"), can_pay("medium")),
           opt("Rangez l'or. Qui se bat pour moi le fera pour moi.", "Put the gold away. Those who fight for me will do so for me.", V(-10) + "add_prestige = minor_prestige_gain\n" + stress(greedy="-minor", generous="medium"), 25),
       ], left=("root", "throne_room_ruler"), theme="war", trigger=WAR, once=True)

    ev(102, ("La ville qui a ouvert ses portes", "The Town That Opened Its Gates"),
       ("Baghaya avait des murs de pierre, des vivres pour un an et une garnison payée. Les notables ont ouvert la porte pendant la prière du matin. Le garnisaire en chef m'écrit de Laribus, avec des fautes, qu'on lui a rendu son épée et ses bagages. C'est la troisième ville. Le prêcheur ne prend plus les murs, il prend les matins. Les fils de ces mêmes notables étudient à Kairouan, à deux rues d'ici.",
        "Baghaya had stone walls, food for a year and a garrison that had been paid. The notables opened the gate during the morning prayer. The garrison commander writes to me from Laribus, with spelling mistakes, that they gave him back his sword and his baggage. It is the third town. The preacher no longer takes walls, he takes mornings. The sons of those same notables are students in Kairouan, two streets from here."),
       [
           opt("Mettez les fils en prison, et que les pères le sachent.", "Put the sons in prison, and let the fathers know it.", D(-10) + V(-10) + "add_dread = major_dread_gain\n" + stress(compassionate="medium", vengeful="-minor", just="medium"), 35, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
           opt("Envoyez les fils sur le mur de Laribus. Avec des vivres et mon amitié.", "Send the sons to the walls of Laribus. With food, and my friendship.",
               A.duel(102, "b", "diplomacy", "decent_skill_rating",
                      ("Laribus garde ses portes fermées", "Laribus keeps its gates shut", V(15) + D(-5)),
                      ("Ils ouvrent la porte. C'est de famille", "They open the gate. It runs in the family", D(5) + V(-5))), 45),
           opt("Faites publier que Baghaya brûle.", "Have it proclaimed that Baghaya is burning.", V(10) + stress(honest="medium", deceitful="-minor") + "add_prestige = minor_prestige_loss\n", 30),
       ], left=("root", "worry"), theme="war", bg="council_chamber", trigger=WAR, once=True)

    ev(103, ("Des têtes au bout des lances", "Heads on Spears"),
       ("L'armée a perdu, avant-hier. Trois personnes le savent dans la ville. Mon secrétaire propose d'annoncer une victoire : il suffirait de quelques têtes, promenées au bout des lances, de la porte de Tunis au palais, avec des tambours. « Quelles têtes ? » Il baisse les yeux. Les prisons sont pleines. Dans la rue, des femmes ont déjà mis du henné, au cas où.",
        "The army lost, the day before yesterday. Three people in the city know it. My secretary suggests announcing a victory: a few heads would be enough, carried on spears from the Tunis gate to the palace, with drums. \"Which heads?\" He lowers his eyes. The prisons are full. In the street, women have already put on henna, just in case."),
       [
           opt("Des voleurs et des assassins. Qu'ils servent, une fois.", "Thieves and murderers. Let them be useful, for once.",
               V(20) + cmod("oumma_dawa_false_victory_modifier", 1) + "add_dread = medium_dread_gain\nadd_piety = major_piety_loss\n" + setv("false_victory") + stress(honest="major", just="major", compassionate="medium", deceitful="-minor"), 35, "ai_value_modifier = { ai_honor = -0.5 }"),
           opt("Des tambours, oui. Pas de têtes. Et ne dites rien.", "Drums, yes. No heads. And say nothing.", V(5) + stress(honest="minor"), 40),
           opt("Monter en chaire et dire la vérité.", "Climb into the pulpit and tell the truth.",
               A.duel(103, "c", "diplomacy", "high_skill_rating",
                      ("Un silence, puis quelqu'un demande où l'on s'inscrit", "A silence, then someone asks where to enlist", V(30) + legit("medium_legitimacy_gain") + army("oumma_dawa_city_army", 1500, "bowmen", 2)),
                      ("Un silence, puis le bruit des volets", "A silence, then the sound of shutters", V(-20))) + stress(honest="-medium", brave="-minor"), 30, "ai_value_modifier = { ai_honor = 0.4 }"),
       ], left=("root", "personality_dishonorable"), theme="dread", bg="market", trigger=WAR, once=True)

    ev(104, ("Le cousin que l'on n'aimait pas", "The Unloved Cousin"),
       ("Les soldats demandent un prince à leur tête, et il n'en reste guère. Les maisons royales de ce pays s'élaguent elles-mêmes, à chaque succession, et la mienne n'a pas fait exception. [prince.GetFirstName] a survécu en ne demandant jamais rien. On dit que l'armée se tait quand cet homme parle. S'il gagne, il aura une armée victorieuse. S'il perd, je n'aurai plus personne.",
        "The soldiers are asking for a prince to lead them, and few are left. The royal houses of this country prune themselves at every succession, and mine has been no exception. [prince.GetFirstName] has survived by never asking for anything. They say the army falls silent when that man speaks. If he wins, he will have a victorious army. If he loses, I will have nobody left."),
       [
           opt("Donnez-lui l'armée, le sceau et ma confiance.", "Give him the army, the seal and my trust.", V(10) + cmod("oumma_dawa_prince_modifier", 3) + like("prince", "grateful", 40) + stress(trusting="-minor", paranoid="major"), 55),
           opt("L'armée. Pas le sceau. Et deux hommes à moi dans sa tente.", "The army. Not the seal. And two of my men in his tent.", V(5) + cmod("oumma_dawa_prince_modifier", 1) + like("prince", "insult", -25), 45),
           opt("Je mènerai l'armée moi-même.", "I will lead the army myself.",
               A.duel(104, "c", "martial", "decent_skill_rating",
                      ("Les hommes voient votre cheval devant eux", "The men see your horse in front of them", V(20) + cmod("oumma_dawa_prince_modifier", 2) + "add_prestige = major_prestige_gain\n"),
                      ("Les hommes voient surtout la route par où vous êtes venu", "What the men mostly see is the road you came by", V(-15) + "add_prestige = medium_prestige_loss\n")) + stress(brave="-medium", craven="major"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "thinking"), right=("scope:prince", "personality_honorable"), theme="martial", bg="army_camp",
       trigger=WAR + "any_close_or_extended_family_member = {\n\tis_adult = yes\n\tis_male = yes\n\tis_alive = yes\n\tis_imprisoned = no\n\tis_courtier_of = root\n}",
       immediate="random_close_or_extended_family_member = {\n\tlimit = {\n\t\tis_adult = yes\n\t\tis_male = yes\n\t\tis_alive = yes\n\t\tis_imprisoned = no\n\t\tis_courtier_of = root\n\t}\n\tweight = {\n\t\tbase = 1\n\t\tmodifier = { add = 10 martial >= 12 }\n\t}\n\tsave_scope_as = prince\n}\n", once=True)

    ev(105, ("Une lettre du prêcheur", "A Letter from the Preacher"),
       ("Pas de menaces, pas de titres. L'écriture est petite et régulière, celle d'un homme qui a enseigné. [preacher.GetFirstName] m'offre la vie sauve, pour moi, ma maison et les gens de Kairouan, si je quitte le pays avant l'été. « Je vous écris parce que je vous ai observé pendant quinze ans, dit-il, et que vous n'êtes pas le pire. » Personne ne m'avait jamais envoyé, dans une lettre d'ennemi, un compliment aussi froid.",
        "No threats, no titles. The handwriting is small and even, that of a man who has taught. [preacher.GetFirstName] offers me my life, my household and the safety of the people of Kairouan, if I leave the country before summer. \"I write because I have watched you for fifteen years,\" he says, \"and you are not the worst of them.\" Nobody has ever sent me, in an enemy's letter, so cold a compliment."),
       [
           opt("« Venez me le dire en face, à portée d'arc. »", "\"Come and say so to my face, within bowshot.\"", V(15) + "add_prestige = medium_prestige_gain\n" + stress(brave="-minor", arrogant="-minor"), 55),
           opt("Répondre longuement. Chaque lettre est une semaine de gagnée.", "Reply at length. Every letter is a week gained.",
               A.duel(105, "b", "diplomacy", "scope:preacher",
                      ("Sept lettres, sept semaines, et des renforts", "Seven letters, seven weeks, and reinforcements", V(5) + army("oumma_dawa_host_army", 1200, "light_horsemen", 3)),
                      ("Il fait lire vos lettres aux portes des villes", "He has your letters read at the gates of the towns", V(-15))), 45),
           opt("« Avant l'été. J'accepte. »", "\"Before summer. I accept.\"", "add_stress = major_stress_loss\nadd_prestige = major_prestige_loss\n" + V(-30) + later(109, NS, "{ 5 10 }"), 3, "modifier = { factor = 3 has_trait = craven }"),
       ], left=("root", "reading"), right=("scope:preacher", "personality_rational"), theme="diplomacy", bg="study", trigger=WAR + has("preacher"), immediate=PRE, once=True)

    ev(106, ("Le lit du torrent", "The Stream Bed"),
       ("La bataille dure depuis le matin et penche de notre côté. Puis un paysan vient dire que des hommes marchent dans le lit du torrent, derrière la colline, courbés, sans tambour. Cinq ou six cents. Les généraux haussent les épaules : une ruse, un troupeau, un paysan. Il reste une heure de jour. Si l'on tourne la réserve vers le torrent et qu'il n'y a rien, le centre cédera.",
        "The battle has been going on since morning, and is leaning our way. Then a peasant comes to say that men are walking in the stream bed, behind the hill, bent low, without drums. Five or six hundred. The generals shrug: a ruse, a herd, a peasant. One hour of daylight is left. If we turn the reserve toward the stream and there is nothing there, the center will give way."),
       [
           opt("Croire le paysan. La réserve au torrent !", "Believe the peasant. The reserve to the stream!",
               A.duel(106, "a", "martial", "scope:preacher",
                      ("Ils sortent du torrent droit sur vos lances", "They come out of the stream straight onto your spears", V(20) + D(-10) + cmod("oumma_dawa_prince_modifier", 2) + "add_prestige = major_prestige_gain\n"),
                      ("Le torrent était vide, le bon torrent était l'autre", "The stream was empty; it was the other stream", V(-15) + cmod("oumma_dawa_broken_modifier", 1))), 50),
           opt("Tout sur leur centre, avant la nuit.", "Everything against their center, before dark.",
               A.chances(106, "b",
                         (45, "modifier = {\n\tadd = 20\n\thas_character_modifier = oumma_dawa_prince_modifier\n}", "Leur centre plie le premier", "Their center breaks first", V(25) + "add_prestige = massive_prestige_gain\n"),
                         (55, "", "Des cris montent dans votre dos", "Shouts rise at your back", V(-25) + cmod("oumma_dawa_broken_modifier", 2))), 35, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Rompre, et rentrer derrière les murs.", "Break off, and withdraw behind the walls.", V(-10) + stress(craven="-minor", brave="medium"), 30, "", ""),
       ], left=("root", "marshal"), theme="battle", bg="terrain", trigger=WAR + has("preacher"), immediate=PRE, once=True)

    ev(107, ("Le conseil du vizir", "The Vizier's Advice"),
       ("Mon vizir attend que les autres soient sortis. L'Égypte est à trente étapes, dit-il, et l'on y vit bien. On pourrait annoncer une victoire le matin et partir le soir. Il a déjà choisi les bêtes. Il parle vite et bas, avec beaucoup de respect, et je remarque qu'il a fait ses propres bagages. Dehors, un page chante, faux, une chanson où il est question d'une ville que l'on quitte.",
        "My vizier waits until the others have left. Egypt is thirty marches away, he says, and one lives well there. We could announce a victory in the morning and leave in the evening. He has already chosen the animals. He speaks fast and low, with great respect, and I notice that he has packed his own bags. Outside, a page is singing, off-key, a song about leaving a city."),
       [
           opt("Défaites ces bagages devant moi. Devant tout le monde.", "Unpack those bags in front of me. In front of everyone.", V(15) + "add_dread = minor_dread_gain\n" + stress(brave="-medium", craven="medium"), 55),
           opt("Que les bagages restent prêts. Et que vos lèvres restent closes.", "Let the bags stay packed. And your lips stay shut.",
               A.chances(107, "b",
                         (50, "", "Le secret tient", "The secret holds", "add_stress = medium_stress_loss\n" + setv("camels")),
                         (50, "", "Le soir même, on vend des sacs de voyage au marché", "That very evening, travel bags are on sale in the market", V(-20) + setv("camels"))), 30),
           opt("Quand partons-nous ?", "When do we leave?", V(-20) + later(109, NS, 2) + stress(craven="-major", brave="major"), 2, "modifier = { factor = 5 scope:story.var:will <= 25 }"),
       ], left=("root", "worry"), theme="intrigue", bg="corridor_night", trigger=WAR, once=True)

    ev(108, ("Les marchands, à l'aube", "The Merchants, at Dawn"),
       ("Ils sont une vingtaine, en robes propres, et ils ne regardent pas le trône. Le doyen des drapiers a la parole. La ville a donné ses fils, son argent et ses mulets. La ville est lasse. Une délégation pourrait sortir à la rencontre des Kutama, avec du pain et du sel, et demander l'aman pour tous. « Pour vous aussi, seigneur, nous le demanderions. » Il rougit. Il n'est pas habitué à protéger des rois.",
        "There are about twenty of them, in clean robes, and they do not look at the throne. The eldest of the drapers speaks for them. The city has given its sons, its money and its mules. The city is tired. A delegation might go out to meet the Kutama, with bread and salt, and ask for safe conduct for everyone. \"We would ask it for you too, my lord.\" He blushes. He is not used to protecting kings."),
       [
           opt("Donnez-moi un mois. Je vous rendrai vos mulets.", "Give me one month. I will return your mules.", pay("medium") + A.duel(108, "a", "diplomacy", "decent_skill_rating",
                      ("Le doyen s'incline, et repart avec ses mulets", "The eldest bows, and leaves with his mules", V(30)),
                      ("Le doyen s'incline, et envoie son fils parler aux Kutama", "The eldest bows, and sends his son to speak to the Kutama", V(5) + D(10))), 50, poor("medium"), can_pay("medium")),
           opt("Fermez les portes sur ces messieurs.", "Shut the gates on these gentlemen.", V(10) + "add_dread = major_dread_gain\n" + cmod("oumma_dawa_broken_modifier", 1) + stress(compassionate="medium"), 40, "ai_value_modifier = { ai_compassion = -0.4 }"),
           opt("Ils ont raison. Que l'on sorte le pain et le sel.", "They are right. Bring out the bread and the salt.", A.tip("aman", "Kairouan se rend, et vous partez cette nuit avec un sauf-conduit.", "Kairouan surrenders, and you leave tonight under safe conduct.", "scope:story = { set_variable = { name = aman value = yes } }\n") + "oumma_dawa_flight_effect = yes\n" + "add_piety = medium_piety_gain\n" + stress(compassionate="-major", arrogant="major"), 8),
       ], left=("root", "sadness"), theme="realm", bg="throne_room", trigger=WAR)

    ev(109, ("Les torches", "The Torches"),
       ("On a commencé par les registres de l'impôt. Ils brûlent bien, et c'est peut-être la seule chose que ce peuple retiendra de moi. Les esclaves de ma garde ont chacun mille dinars cousus dans la ceinture. Les bêtes sont chargées. À la lueur des torches, on voit la ville entière sur les terrasses, muette, qui nous regarde nouer des cordes. Une chanteuse demande si on l'emmène. Je n'ai pas su répondre.",
        "They began with the tax registers. They burn well, and it may be the only thing this people will remember me for. The slaves of my guard each have a thousand dinars sewn into their belts. The animals are loaded. By torchlight, one can see the whole city on its rooftops, silent, watching us tie knots. A singing girl asks whether she is coming along. I did not know what to answer."),
       [
           opt("En route. Tout ce qui tient sur un chameau.", "On our way. Everything that fits on a camel.", "add_gold = medium_gold_value\n" + "oumma_dawa_flight_effect = yes\n", 40, "", "scope:story = { NOT = { has_variable = camels } }\n"),
           opt("Les cinq cents chameaux. J'avais tout prévu.", "The five hundred camels. I had foreseen everything.", A.chances(109, "b",
                      (70, "", "Le trésor passe la frontière avec vous", "The treasury crosses the border with you", "add_gold = massive_gold_value\n"),
                      (30, "", "Dans la nuit, trente chameaux d'or prennent la route de Sousse", "In the night, thirty camels laden with gold take the road to Sousse", "add_gold = medium_gold_value\n")) + "oumma_dawa_flight_effect = yes\n", 60, "", CAMELS),
           opt("Descendre de cheval. Rallumer les lampes du palais.", "Dismount. Light the palace lamps again.", V(35) + legit("medium_legitimacy_gain") + "add_stress = medium_stress_gain\n" + army("oumma_dawa_city_army", 1000, "bowmen", 2) + stress(brave="-major", craven="major"), 25, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "shame"), theme="disaster", bg="burning_building", trigger=WAR)

    ev(110, ("Un feu sur la terrasse", "A Fire on the Rooftop"),
       ("Un signal a couru toute la nuit le long de la côte, de ribat en ribat, jusqu'ici. Il veut dire « courage » ou bien « navires », les gardiens ne s'accordent pas. Je suis monté sur la terrasse. En bas, dans une cour, un homme apprend à son fils à tenir une lance ; il le corrige avec la patience qu'on met à enseigner l'écriture.",
        "A signal ran along the coast all night, from ribat to ribat, as far as here. It means \"courage\", or else \"ships\"; the watchmen do not agree. I went up on the rooftop. Below, in a courtyard, a man is teaching his son to hold a spear, correcting him with the patience one uses to teach writing."),
       [
           opt("Descendre leur montrer comment on tient une lance.", "Go down and show them how to hold a spear.", V(10) + stress(compassionate="-minor") + "add_prestige = minor_prestige_gain\n", 50),
           opt("Dire que le signal voulait dire « courage ».", "Say that the signal meant \"courage\".", V(5) + "add_stress = minor_stress_loss\n", 50),
       ], left=("root", "personality_content"), theme="war", bg="alley_night", trigger=WAR, once=True)

    ev(111, ("Kairouan sur le mur", "Kairouan on the Wall"),
       ("Je n'ai rien ordonné. Ce matin, les tanneurs étaient sur le mur, avec leurs couteaux longs, et les étudiants du cadi portaient des pierres dans leurs manteaux. On m'a fait une place. Une vieille m'a tendu un bol de soupe en me disant que j'étais maigre, puis m'a demandé si j'étais bien celui qu'elle croyait. J'ai dit que oui. Elle a repris le bol pour y ajouter de l'huile.",
        "I gave no order. This morning the tanners were on the wall with their long knives, and the qadi's students were carrying stones in their cloaks. They made room for me. An old woman handed me a bowl of soup, telling me I was thin, then asked if I was who she thought I was. I said yes. She took back the bowl to add some oil."),
       [
           opt("Rester sur le mur jusqu'au soir.", "Stay on the wall until evening.", cmod("oumma_dawa_defiant_modifier", 3) + legit("medium_legitimacy_gain") + "add_stress = major_stress_loss\n" + army("oumma_dawa_city_army", 1800, "bowmen", 3), 100),
       ], left=("root", "personality_content"), theme="war", bg="ep3_city_gate", trigger=WAR, once=True)

    # Après la guerre -------------------------------------------------------------
    ev(120, ("La route de l'Égypte, dans l'autre sens", "The Road to Egypt, the Other Way"),
       ("Le gouverneur du Nil nous a fait attendre huit jours à la frontière. Puis il a envoyé des melons et une lettre : il serait imprudent, pour ma santé, d'entrer dans la capitale. J'écris à Bagdad. J'explique que je suis l'émir d'Ifriqiya. Mon secrétaire suggère, avec délicatesse, d'employer un autre temps du verbe. À la halte, un vieillard qui ne m'a pas reconnu raconte comment l'émir s'est enfui la nuit, avec tout l'or, et il imite mon cheval.",
        "The governor of the Nile kept us waiting at the border for eight days. Then he sent melons and a letter: it would be unwise, for the sake of my health, to enter the capital. I write to Baghdad. I explain that I am the emir of Ifriqiya. My secretary suggests, tactfully, another tense of the verb. At the halt, an old man who has not recognized me tells how the emir fled by night with all the gold, and he does an imitation of my horse."),
       [
           opt("Je reviendrai. Qu'on l'écrive au futur.", "I will return. Write it in the future tense.", "add_pressed_claim = title:k_africa\n" + cmod("oumma_dawa_exile_modifier", 5) + stress(ambitious="-medium", stubborn="-minor"), 50),
           opt("À Jérusalem. On m'a dit que les nuits y sont courtes.", "To Jerusalem. They tell me the nights are short there.", "add_piety = massive_piety_gain\nadd_stress = major_stress_loss\n", 40),
           opt("Rire avec le vieillard. Il imite très bien le cheval.", "Laugh with the old man. He does the horse very well.", "add_stress = massive_stress_loss\nadd_prestige = medium_prestige_loss\n" + stress(humble="-medium", arrogant="major"), 30),
       ], left=("root", "sadness"), theme="travel", bg="wilderness_desert", trigger="is_alive = yes\nhighest_held_title_tier < tier_kingdom")

    jailed = "scope:attacker ?= {\n\tis_alive = yes\n\tis_imprisoned_by = root\n}\n"
    ev(121, ("Le Mahdi dans une cage", "The Mahdi in a Cage"),
       ("On l'attendait depuis deux siècles et demi, et il est là, dans ma cour, sur une mule sans selle. [attacker.GetFirstName] a demandé de l'eau, poliment. La ville hurlait sur son passage, puis, quand il a été tout près, elle s'est tue. Je crois que chacun vérifiait. Dans la montagne, me dit-on, rien n'a changé : ils avaient mal compris, voilà tout, et l'imam véritable est encore caché.",
        "He had been awaited for two and a half centuries, and here he is, in my courtyard, on a mule without a saddle. [attacker.GetFirstName] asked for water, politely. The city howled as he passed, and then, when he came close, it fell silent. I believe everyone was checking. In the mountains, they tell me, nothing has changed: they had misunderstood, that is all, and the true imam is still hidden."),
       [
           opt("Qu'il meure en homme, à midi, sans tambours.", "Let him die like a man, at noon, without drums.", "scope:attacker = { death = { death_reason = death_execution killer = root } }\nadd_dread = medium_dread_gain\nadd_piety = medium_piety_gain\n", 45, "", jailed),
           opt("À Bagdad, enchaîné, avec mes compliments.", "To Baghdad, in chains, with my compliments.",
               A.tip("to_baghdad", "Le prisonnier part vers le calife de Bagdad.", "The prisoner is sent to the caliph in Baghdad.", "scope:attacker = { release_from_prison = yes }\ntitle:d_sunni.holder = {\n\timprison = { target = scope:attacker type = dungeon }\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 60 }\n}\n")
               + legit("major_legitimacy_gain") + "add_prestige = major_prestige_gain\n", 40, "", jailed + "title:d_sunni.holder ?= {\n\tis_alive = yes\n\tthis != root\n}\n"),
           opt("Le garder. Lui parler, le soir. Je voudrais comprendre.", "Keep him. Talk to him, in the evenings. I would like to understand.", "add_learning_lifestyle_xp = 2000\nadd_stress = medium_stress_loss\nadd_piety = minor_piety_loss\n", 25, "", jailed),
           opt("Rouvrez les marchés. Et baissez l'impôt des montagnes.", "Reopen the markets. And lower the tax on the mountains.", legit("medium_legitimacy_gain") + "add_piety = medium_piety_gain\n" + stress(just="-medium"), 40),
       ], left=("root", "personality_bold"), right=("scope:attacker", "prisonhouse"), theme="crown", bg="courtyard", trigger="is_alive = yes\nis_landed = yes",
       immediate=cmod("oumma_dawa_victor_modifier", 40))

    # Bagdad ----------------------------------------------------------------------
    ev(23, ("Une lettre de Kairouan", "A Letter from Kairouan"),
       ("L'émir d'Ifriqiya appelle à l'aide, sur du papier d'Égypte, avec des citations. Le Mahdi est aux portes de sa ville. Il rappelle que ses pères ont reçu le pays des miens, contre quarante mille dinars par an. Mon trésorier me fait observer que ces dinars, on ne les a pas vus depuis longtemps. Kairouan est à quatre mois de route. Quand mon armée arriverait, ce serait pour lire les pierres tombales.",
        "The emir of Ifriqiya calls for help, on Egyptian paper, with quotations. The Mahdi is at the gates of his city. He recalls that his forefathers received the country from mine, for forty thousand dinars a year. My treasurer points out that nobody has seen those dinars for a long time. Kairouan is four months away. By the time my army arrived, it would be there to read the tombstones."),
       [
           opt("De l'or, tout de suite. L'or voyage mieux que les hommes.", "Gold, at once. Gold travels better than men.", pay("medium") + legit("minor_legitimacy_gain") + A.tip("gold_west", "Kairouan reçoit votre or, et tient mieux.", "Kairouan receives your gold, and holds out better.", "title:c_kairwan.holder.top_liege ?= {\n\tadd_gold = medium_gold_value\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n\trandom_owned_story = {\n\t\tlimit = { story_type = oumma_story_dawa }\n\t\tchange_variable = { name = will add = 15 }\n\t}\n}\n"), 40, poor("medium"), can_pay("medium")),
           opt("Une lettre du calife, scellée, que l'on lira dans toutes les mosquées.", "A sealed letter from the caliph, to be read in every mosque.", "add_piety = medium_piety_gain\n" + A.tip("letter_west", "Kairouan lit votre lettre, et reprend un peu courage.", "Kairouan reads your letter, and takes a little heart.", "title:c_kairwan.holder.top_liege ?= {\n\trandom_owned_story = {\n\t\tlimit = { story_type = oumma_story_dawa }\n\t\tchange_variable = { name = will add = 8 }\n\t}\n}\n"), 50),
           opt("Qu'il nous envoie d'abord les dinars.", "Let him send us the dinars first.", "add_stress = minor_stress_loss\n" + legit("minor_legitimacy_loss"), 30),
       ], left=("root", "reading"), theme="diplomacy", bg="council_chamber", trigger="has_title = title:d_sunni\nis_landed = yes")
