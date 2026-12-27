"""Récit des gardes, actes ajoutés (0.15.0) : l'enfant Takin, la visite des casernes, le complot du calife,
le combat dans le palais, le calife déposé qui revient, la vie en cage et les suites. Appelé par gen_guard_story.py.

Sources des scènes : le meurtre d'al-Mutawakkil au souper (861), le dernier combat d'al-Muhtadi, qui appela le
peuple de Samarra contre la garde (870), la solde de soldats des casernes, Takin al-Khazari, esclave khazar devenu
gouverneur d'Égypte (910), les califes aveuglés (à partir de 934), le grand émir nommé au prêche (936).
"""
from guard_common import B, C, CHIEF, DEPOSE, END, GT, P, PRINCE, REVOLT, S, SC, SP, W, flag, flagged, next_, not_yet
from story_lib import can_pay, decision, legit, like, mods_file, opt, pay, poor, stress

STORY = "random_owned_story = {\n\tlimit = { story_type = oumma_story_guard }\n\tsave_scope_as = story\n}\n"
BOY = "scope:story.var:boy ?= { is_alive = yes is_imprisoned = no }\n"
SB = "scope:story.var:boy ?= { save_scope_as = boy }\n"
SF = "scope:story.var:fallen ?= { save_scope_as = fallen }\n"
FALLEN = "scope:story.var:fallen ?= {\n\tis_alive = yes\n\tis_ruler = no\n\tis_imprisoned = no\n\tthis != root\n}\n"
STEP = "oumma_guard_fight_next_effect = yes\n"
KILL = "scope:chief ?= {\n\tif = {\n\t\tlimit = { is_alive = yes }\n\t\tdeath = { death_reason = death_execution killer = root }\n\t}\n}\n"


def bond(n):
    return f"hidden_effect = {{ scope:story = {{ change_variable = {{ name = boy_bond add = {n} }} }} }}\n"


def scripts():
    for k, fr, en in (
        ("oumma_guard_plot_label", "Force du complot", "Strength of the Plot"),
        ("oumma_guard_plot_label_tt", "Ceux qui se lèveront avec vous contre la garde. À 40, vous pouvez frapper. Plus le complot grandit, plus il risque d'être découvert.",
         "Those who will rise with you against the guard. At 40, you can strike. The larger the plot grows, the more likely it is to be discovered."),
        ("Takin", "Takin", "Takin"),
        ("oumma_guard_strike_ready_tt", "Le complot atteint 40", "The plot has reached 40"),
    ):
        S.text(k, fr, en)

    rows = (
        ("oumma_guard_takin_modifier", "martial_positive", "enemy_hostile_scheme_success_chance_add = -15\nknight_effectiveness_mult = 0.1\nstress_gain_mult = -0.1",
         "Takin garde la porte", "Takin Guards the Door", "Il dort en travers du seuil, comme lorsqu'il avait douze ans. Il prend seulement plus de place.", "He sleeps across the threshold, as he did when he was twelve. He only takes up more room."),
        ("oumma_guard_petition_modifier", "diplomacy_positive", "men_at_arms_maintenance = 0.05\nknight_effectiveness_mult = 0.1\nmonthly_legitimacy_add = 0.2",
         "Le calife lit leurs lettres", "The Caliph Reads Their Letters", "Les simples soldats savent maintenant ce que leurs chefs touchent en leur nom.", "The common soldiers now know what their officers collect in their name."),
        ("oumma_guard_cell_modifier", "learning_positive", "learning = 2\nintrigue = 2\nmonthly_piety_gain_mult = 0.15",
         "La patience du captif", "The Captive's Patience", "On n'écoute jamais aussi bien que derrière une porte fermée.", "One never listens so well as behind a closed door."),
        ("oumma_guard_sons_modifier", "stewardship_positive", "domain_tax_mult = 0.08\nvassal_opinion = 5\nmen_at_arms_recruitment_cost = 0.1",
         "Les fils des gardes", "Sons of the Guard", "Ils savent le prix de l'orge, récitent des vers et montent à cheval sans joie.", "They know the price of barley, recite verses and ride without joy."),
    )
    S.put("common/modifiers/oumma_guard_plot_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)

    S.put("common/script_values/oumma_guard_plot_values.txt", """
# scope:story = récit. Où en est le combat quand le calife frappe le premier.
oumma_guard_fight_attack = {
	value = scope:story.var:plot
	multiply = 0.45
	add = {
		value = scope:story.var:palace
		multiply = 0.2
	}
	min = 15
	max = 65
	round = yes
}

# scope:story = récit. Le même combat, quand c'est la garde qui est entrée.
oumma_guard_fight_defend = {
	value = scope:story.var:palace
	multiply = 0.4
	add = {
		value = scope:story.story_owner.martial
		add = scope:story.story_owner.prowess
		divide = 2
	}
	min = 10
	max = 55
	round = yes
}
""")
    S.put("common/scripted_effects/oumma_guard_plot_effects.txt", """
# scope = calife, scope:story = récit. Un enfant khazar du dernier convoi.
oumma_guard_create_boy_effect = {
	create_character = {
		name = Takin
		age = 11
		gender_female_chance = 0
		employer = root
		faith = root.faith
		culture = culture:khazar
		dynasty = none
		random_traits = no
		save_scope_as = boy
	}
	scope:boy = {
		add_martial_skill = 3
		add_prowess_skill = 4
	}
	scope:story = {
		set_variable = { name = boy value = scope:boy }
		oumma_guard_figures_effect = yes
	}
	set_global_variable = { name = oumma_guard_takin value = scope:boy }
}

# scope = calife. Le combat avance : un enfant de la maison est pris, ou l'on arrive au chef.
oumma_guard_fight_next_effect = {
	if = {
		limit = {
			scope:story = { NOT = { has_variable = hostage_seen } }
			any_child = {
				is_alive = yes
				is_adult = no
				is_courtier_of = root
			}
		}
		scope:story = { set_variable = { name = hostage_seen value = yes days = 30 } }
		trigger_event = oumma_guard.1202
	}
	else = { trigger_event = oumma_guard.1203 }
}

# scope = calife. Le complot éclate : il ne reste plus rien à cacher.
oumma_guard_begin_fight_effect = {
	scope:story = {
		remove_variable = plot_open
		set_variable = { name = struck_first value = yes }
		set_variable = { name = quiet value = yes months = 18 }
		set_variable = { name = fight value = oumma_guard_fight_attack }
	}
}
""")

    story = "any_owned_story = {{\n\tstory_type = oumma_story_guard\n\tvar:phase {}\n\tNOT = {{ has_variable = revolt }}\n\tNOT = {{ has_variable = just_deposed }}\n\t{}\n}}\n"
    dec = decision(
        S, "oumma_guard_barracks_decision", ("Descendre aux casernes", "Go Down to the Barracks"),
        ("Entre la garde et moi, il n'y a que leurs chefs, et ce sont leurs chefs qui me disent ce que pense la garde. Il suffirait pourtant de traverser une cour.",
         "Between the guard and me stand only their officers, and it is their officers who tell me what the guard thinks. Yet one would only need to cross a courtyard."),
        ("Parler aux soldats, sans leurs chefs.", "Speak to the soldiers, without their officers."), ("Traverser la cour", "Cross the Courtyard"),
        story.format("< 5", "var:chief ?= { is_alive = yes }"), STORY + "trigger_event = oumma_guard.1010\n", years=2, ai=50, picture="decision_recruitment")
    dec += "\n" + decision(
        S, "oumma_guard_plot_decision", ("Comploter contre ma propre garde", "Plot Against My Own Guard"),
        ("Tous les complots de ce palais ont eu lieu contre le calife. L'idée qu'il puisse en faire un n'est venue à personne, et c'est tout l'avantage que j'ai.",
         "Every plot in this palace has been made against the caliph. It has occurred to nobody that he might make one himself, and that is the only advantage I have."),
        ("Rassembler en secret de quoi briser la garde en une nuit.", "Gather in secret what it takes to break the guard in one night."), ("Chercher des hommes sûrs", "Look for Trusted Men"),
        story.format("< 5", "NOT = { has_variable = plot_open }\n\tvar:chief ?= { is_alive = yes }"), STORY + "trigger_event = oumma_guard.1100\n",
        years=3, ai=35, ai_mods="ai_value_modifier = { ai_boldness = 0.4 }\nmodifier = {\n\tadd = 30\n\tany_owned_story = {\n\t\tstory_type = oumma_story_guard\n\t\tvar:wrath >= 60\n\t}\n}", picture="decision_misc")
    dec += "\n" + decision(
        S, "oumma_guard_strike_decision", ("Frapper cette nuit", "Strike Tonight"),
        ("Une nuit suffit. Il y en a trois cent cinquante-quatre dans l'année, et chacune me paraît la mauvaise.",
         "One night is enough. There are three hundred and fifty-four of them in the year, and each one seems to me the wrong one."),
        ("Déclencher le complot et se battre dans le palais.", "Launch the plot, and fight inside the palace."), ("Souffler la lampe", "Blow Out the Lamp"),
        story.format("< 5", "has_variable = plot_open\n\tvar:chief ?= { is_alive = yes is_imprisoned = no is_ruler = no }"), STORY + "trigger_event = oumma_guard.1200\n",
        valid="custom_tooltip = {\n\ttext = oumma_guard_strike_ready_tt\n\tany_owned_story = {\n\t\tstory_type = oumma_story_guard\n\t\tvar:plot >= 40\n\t}\n}\n",
        years=0, ai=60, ai_mods="modifier = {\n\tfactor = 0.2\n\tany_owned_story = {\n\t\tstory_type = oumma_story_guard\n\t\tvar:plot < 65\n\t}\n}", picture="decision_siege_warfare")
    dec += "\n" + decision(
        S, "oumma_guard_letter_decision", ("Faire sortir une lettre", "Smuggle Out a Letter"),
        ("On fouille mes visiteurs, mes plats, mon linge. On ne fouille pas le vieil homme qui vient remonter l'horloge à eau, parce qu'il parle tout le temps.",
         "They search my visitors, my dishes, my linen. They do not search the old man who comes to tend the water clock, because he never stops talking."),
        ("Chercher de l'aide hors du palais.", "Seek help outside the palace."), ("Écrire petit", "Write Small"),
        story.format("= 5", "var:chief ?= { is_alive = yes }"), STORY + "trigger_event = oumma_guard.1400\n", years=3, ai=60, picture="decision_prison")
    S.put("common/decisions/oumma_guard_decisions.txt", "\n" + dec)

    S.put("common/on_action/oumma_guard_plot_on_actions.txt", """
oumma_guard_plot_events = {
	random_events = {
		100 = oumma_guard.1101
		100 = oumma_guard.1102
		100 = oumma_guard.1103
		100 = oumma_guard.1104
		150 = oumma_guard.1105
		40 = 0
	}
}
""")


def events():
    ev = S.ev
    # L'enfant ------------------------------------------------------------------
    ev(1000, ("L'enfant sur le seuil", "The Boy on the Threshold"),
       ("Il était assis contre ma porte, les genoux sous le menton. Il a onze ans, il vient du pays khazar, il est arrivé avec le dernier convoi et il a perdu son dortoir. On lui a appris trois mots : « oui », « maître » et « cheval ». Il m'a demandé, avec beaucoup de gestes, si j'étais perdu, moi aussi. Les sentinelles cherchent où regarder. Il s'appelle [boy.GetFirstName].",
        "He was sitting against my door, his knees under his chin. He is eleven years old, he comes from the Khazar country, he arrived with the last convoy, and he has lost his dormitory. They have taught him three words: \"yes\", \"master\" and \"horse\". He asked me, with a great many gestures, whether I was lost too. The sentries are looking for somewhere to look. His name is [boy.GetFirstName]."),
       [
           opt("Lui montrer le chemin. En passant par les cuisines.", "Show him the way. By way of the kitchens.", bond(2) + "add_stress = medium_stress_loss\n" + stress(compassionate="-medium", callous="minor"), 55),
           opt("Qu'il dorme là, si la pierre lui plaît.", "Let him sleep there, if he likes the stone.", bond(1) + W(-5), 40),
           opt("Rendez-le à son officier, et doublez les sentinelles.", "Return him to his officer, and double the sentries.", P(5) + bond(-1), 30),
       ], left=("root", "interested"), right=("scope:boy", "worry"), theme="court", bg="corridor_night", trigger=GT, immediate="oumma_guard_create_boy_effect = yes\n")

    ev(1001, ("Le sabre et la plume", "The Sabre and the Pen"),
       ("À la caserne, on lui apprend à tirer à l'arc en arrière. [boy.GetFirstName] revient le soir s'asseoir sur le même seuil et répète les mots de la journée. Hier il m'a demandé ce qui était écrit au-dessus de ma porte. Je lui ai dit : « Dieu suffit. » Il a réfléchi. « Alors, pourquoi tant de gardes ? » Son officier voudrait le récupérer pour de bon. Un cavalier qui sait lire, assure-t-il, est un cavalier gâché.",
        "In the barracks they are teaching him to shoot a bow backward. In the evening [boy.GetFirstName] comes back to sit on the same threshold, and goes over the words of the day. Yesterday he asked me what was written above my door. I told him: \"God is enough.\" He thought about it. \"Then why so many guards?\" His officer would like to have him back for good. A rider who can read, he assures me, is a rider wasted."),
       [
           opt("Il apprendra à lire. Avec mon propre maître.", "He will learn to read. With my own tutor.", pay("minor") + bond(2) + "scope:boy = {\n\tadd_learning_skill = 4\n\tadd_stewardship_skill = 3\n}\n" + W(5), 50, "", can_pay("minor")),
           opt("Le meilleur archer de la garde, voilà ce qu'il me faut.", "The best archer in the guard, that is what I need.", bond(1) + "scope:boy = {\n\tadd_martial_skill = 4\n\tadd_prowess_skill = 5\n}\n" + W(-5), 45),
           opt("Répondre à sa question. Prendre la soirée.", "Answer his question. Take the evening over it.", bond(2) + "scope:boy = { add_diplomacy_skill = 3 }\nadd_stress = medium_stress_loss\nadd_piety = minor_piety_gain\n", 40),
       ], left=("root", "personality_content"), right=("scope:boy", "reading"), theme="learning", bg="study", trigger=GT + BOY, immediate=SB)

    ev(1002, ("Ce que Takin a entendu", "What Takin Heard"),
       ("Personne ne se méfie d'un enfant qui étrille un cheval. [boy.GetFirstName] a tout écouté, puis il a marché une heure en rond avant de venir. [chief.GetFirstName] a dit que le calife coûtait plus cher vivant que mort. Il l'a peut-être dit en riant. [boy.GetFirstName] l'imite très bien, la voix, le rire, la main sur la ceinture. Il ajoute : « Si je l'ai dit et qu'on le sait, on me tue. Si je ne le dis pas, c'est vous. »",
        "Nobody is wary of a boy grooming a horse. [boy.GetFirstName] listened to all of it, then walked in circles for an hour before coming. [chief.GetFirstName] said that the caliph costs more alive than dead. Perhaps he was laughing when he said it. [boy.GetFirstName] imitates him very well, the voice, the laugh, the hand on the belt. He adds: \"If I told you and they find out, they kill me. If I do not tell you, it is you.\""),
       [
           opt("Tu n'as rien dit, et je n'ai rien su. Continue d'étriller.", "You said nothing, and I know nothing. Go on grooming.", P(15) + bond(1) + flag("boy_listens") + stress(compassionate="medium"), 45),
           opt("Tu ne retournes pas là-bas. À partir de ce soir, tu dors ici.", "You are not going back there. From tonight, you sleep here.", bond(3) + W(5) + stress(compassionate="-medium"), 50, "ai_value_modifier = { ai_compassion = 0.4 }"),
           opt("Convoquer [chief.GetFirstName]. Répéter la phrase, en imitant la voix.", "Summon [chief.GetFirstName]. Repeat the sentence, imitating his voice.",
               S.duel(1002, "c", "intrigue", "scope:chief",
                      ("Il pâlit, et cherche le traître parmi ses officiers", "He turns pale, and looks for the traitor among his officers", P(15) + W(-5)),
                      ("Il rit, et regarde vers les écuries", "He laughs, and looks toward the stables", W(15) + bond(-3) + "scope:boy = { increase_wounds_no_death_effect = { REASON = fight } }\n")), 25, "ai_value_modifier = { ai_boldness = 0.4 }"),
       ], left=("root", "worry"), right=("scope:boy", "fear"), low=("scope:chief", None), theme="intrigue", bg="bedchamber", trigger=GT + BOY + CHIEF, immediate=SB + SC)

    ev(1003, ("Il ne tient plus sur le seuil", "He No Longer Fits the Threshold"),
       ("[boy.GetFirstName] a l'âge d'homme. Il a trouvé cela gênant à annoncer, et m'a parlé de tout autre chose, d'un cheval, d'une selle. C'est la règle : l'esclave formé est affranchi, il reçoit une solde, un sabre, et il choisit un maître. Les autres ont tous choisi [chief.GetFirstName]. Lui est debout devant ma porte. Je m'aperçois que je dois lever les yeux pour lui parler.",
        "[boy.GetFirstName] has come of age. He found this awkward to announce, and talked to me about something else entirely, a horse, a saddle. Such is the rule: once trained, the slave is freed, given a wage and a sabre, and he chooses a master. The others have all chosen [chief.GetFirstName]. He is standing at my door. I notice that I have to look up to speak to him."),
       [
           opt("Capitaine. De cette porte-ci.", "Captain. Of this door.",
               S.chances(1003, "a",
                         (30, "modifier = {\n\tadd = 40\n\tscope:story.var:boy_bond >= 3\n}\nmodifier = {\n\tadd = 40\n\tscope:story.var:boy_bond >= 5\n}", "Il s'assied sur le seuil, le sabre en travers des genoux", "He sits down on the threshold, his sabre across his knees", flag("boy_captain") + P(20) + "add_character_modifier = { modifier = oumma_guard_takin_modifier years = 25 }\nscope:boy = { add_opinion = { target = root modifier = grateful_opinion opinion = 80 } }\n"),
                         (30, "", "Il prend le poste, et ses ordres ailleurs", "He takes the post, and his orders elsewhere", P(-10) + "add_stress = medium_stress_gain\n")), 60),
           opt("Va voir du pays. L'Égypte, la frontière. Et écris-moi.", "Go and see the world. Egypt, the frontier. And write to me.", flag("boy_frontier") + "scope:boy = {\n\tadd_martial_skill = 4\n\tadd_stewardship_skill = 3\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 60 }\n}\nset_global_variable = { name = oumma_guard_takin_egypt value = yes }\n" + W(-10) + stress(compassionate="-minor"), 45),
           opt("Tu es libre. Vraiment libre. Il y a un cheval dans la cour.", "You are free. Truly free. There is a horse in the courtyard.", "add_piety = major_piety_gain\nadd_stress = medium_stress_loss\nscope:boy = {\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 100 }\n\tadd_gold = 100\n}\n" + bond(2) + stress(compassionate="-major", greedy="minor"), 30, "ai_value_modifier = { ai_compassion = 0.4 }"),
       ], left=("root", "personality_content"), right=("scope:boy", "personality_honorable"), theme="court", bg="corridor_day", trigger=GT + BOY + CHIEF, immediate=SB + SC + "scope:boy = {\n\tif = {\n\t\tlimit = { NOT = { has_trait = oumma_mamluk_origin } }\n\t\tadd_trait = oumma_mamluk_origin\n\t}\n}\n")

    # Les casernes ----------------------------------------------------------------
    ev(1010, ("De l'autre côté de la cour", "Across the Courtyard"),
       ("Cela sent le cuir, l'oignon et le cheval. Les conversations se sont arrêtées par vagues, de la porte jusqu'au fond. Ils sont plus vieux que je ne croyais, ou bien plus jeunes. Un soldat a caché une lettre derrière son dos. Un autre m'a tendu un tabouret à trois pieds, en vérifiant d'abord le troisième. [chief.GetFirstName] arrivera dans un quart d'heure, le temps que quelqu'un coure le prévenir.",
        "It smells of leather, onions and horse. The conversations stopped in waves, from the door to the far end. They are older than I thought, or else much younger. One soldier hid a letter behind his back. Another offered me a three-legged stool, after testing the third leg. [chief.GetFirstName] will be here in a quarter of an hour, once someone has run to warn him."),
       [
           opt("« Que dit cette lettre ? »", "\"What does that letter say?\"",
               S.duel(1010, "a", "diplomacy", "decent_skill_rating",
                      ("Elle vous est adressée. On n'avait pas osé l'envoyer", "It is addressed to you. They had not dared to send it", W(-15) + P(15) + "add_character_modifier = { modifier = oumma_guard_petition_modifier years = 8 }\n"),
                      ("« Rien, maître. » Et tous regardent leurs bottes", "\"Nothing, master.\" And all of them look at their boots", W(5))), 50),
           opt("Payer chacun de ma main. Pas un dinar ne passera par un officier.", "Pay each man with my own hand. Not one dinar goes through an officer.", pay("medium") + W(-20) + P(10) + like("chief", "angry", -25), 55, poor("medium"), can_pay("medium")),
           opt("S'asseoir. Manger ce qu'ils mangent.", "Sit down. Eat what they eat.", W(-10) + P(5) + "add_stress = minor_stress_loss\n" + stress(arrogant="medium", humble="-medium", gregarious="-minor"), 45),
           opt("Compter les lits, les armes et les issues.", "Count the beds, the weapons and the ways out.", "add_intrigue_lifestyle_xp = 750\n" + C(10), 40, "", flagged("plot_open")),
           opt("Attendre [chief.GetFirstName], et repartir avec lui.", "Wait for [chief.GetFirstName], and leave with him.", W(-5) + P(-5), 10),
       ], left=("root", "personality_bold"), right=("scope:chief", "marshal"), theme="martial", bg="army_camp", trigger=GT + CHIEF, immediate=SC)

    # Le complot --------------------------------------------------------------------
    ev(1100, ("La porte de l'eau", "The Water Gate"),
       ("C'est par là qu'on livre les poissons, et personne n'y monte la garde à cause de l'odeur. J'y ai retrouvé, un soir après l'autre, trois personnes qui ne savent rien l'une de l'autre. Un juriste, qui dit que la rue est prête. Un officier, qui dit que sa compagnie en a assez. Et la vieille intendante des lampes, qui n'a rien dit, sinon ceci : « Je sais où sont toutes les clés, mon maître. Personne ne me l'a jamais demandé. »",
        "That is where the fish are delivered, and nobody stands guard there because of the smell. There, one evening after another, I met three people who know nothing of one another. A jurist, who says that the street is ready. An officer, who says that his company has had enough. And the old woman in charge of the lamps, who said nothing but this: \"I know where all the keys are, my master. Nobody has ever asked me.\""),
       [
           opt("Le juriste. Un calife qui appelle son peuple, on viendra.", "The jurist. If a caliph calls to his people, they will come.", flag("plot_open") + flag("plot_people") + C(20) + P(5), 45),
           opt("L'officier. Il faut des sabres pour arrêter des sabres.", "The officer. It takes sabres to stop sabres.", pay("medium") + flag("plot_open") + flag("plot_officers") + C(25), 45, poor("medium"), can_pay("medium")),
           opt("L'intendante. Donnez-moi les clés.", "The keeper of the lamps. Give me the keys.", flag("plot_open") + flag("plot_servants") + C(15) + "add_intrigue_lifestyle_xp = 500\n", 45),
           opt("Que tous les trois m'oublient.", "Let all three of them forget me.", "add_stress = minor_stress_gain\n" + stress(craven="-minor", brave="minor"), 10),
       ], left=("root", "scheme"), theme="intrigue", bg="docks", trigger=GT + CHIEF, immediate=SC)

    ev(1101, ("Une lettre à deux lecteurs", "A Letter With Two Readers"),
       ("Le procédé est vieux et marche toujours. J'écris à un officier de la garde que je crois à sa loyauté, et j'écris la même chose à celui qui veut sa place. Puis je m'arrange pour que chacune des deux lettres soit lue par l'autre. Un calife l'a fait avant moi, à Samarra. Les deux officiers ont comparé les lettres, se sont embrassés, et sont venus le voir ensemble. Je pense tout de même que son écriture était moins bonne.",
        "The method is old, and it always works. I write to an officer of the guard that I trust in his loyalty, and I write the same to the man who wants his post. Then I arrange for each of the two letters to be read by the other. A caliph did this before me, in Samarra. The two officers compared letters, embraced, and came to see him together. I still think his handwriting was not as good as mine."),
       [
           opt("Envoyer les deux lettres.", "Send both letters.",
               S.duel(1101, "a", "intrigue", "scope:chief",
                      ("Deux escadrons ne se saluent plus", "Two squadrons no longer salute each other", C(20) + W(5)),
                      ("Les deux officiers viennent vous voir. Ensemble", "The two officers come to see you. Together", C(-15) + W(15) + "add_stress = medium_stress_gain\n")), 50),
           opt("N'en envoyer qu'une, mais vraie.", "Send only one, but let it be true.", C(10) + P(5) + stress(honest="-minor", deceitful="minor"), 45),
           opt("Brûler les deux.", "Burn them both.", "add_stress = minor_stress_loss\n", 15),
       ], left=("root", "writing"), theme="intrigue", bg="study", trigger=GT + CHIEF + flagged("plot_open"), immediate=SC, once=True)

    ev(1102, ("La coupe du soir", "The Evening Cup"),
       ("Le médecin a une poudre brune. Dans le vin des sentinelles, dit-il, elle donne six heures d'un sommeil sans rêves. Dans la coupe d'un seul homme, si l'on triple la dose, elle donne davantage. Il a posé les deux sachets sur la table, bien séparés, et il a dit qu'il ne voulait pas savoir. Je lui ai demandé combien de fois, dans ce palais, on lui avait posé la question à mon sujet. Il a pris le temps de compter.",
        "The physician has a brown powder. In the sentries' wine, he says, it gives six hours of sleep without dreams. In one man's cup, at three times the dose, it gives more. He laid the two packets on the table, well apart, and said that he did not wish to know. I asked him how many times, in this palace, he had been asked the same question about me. He took his time counting."),
       [
           opt("Le premier sachet. Pour la bonne nuit.", "The first packet. For the right night.", pay("minor") + C(15) + flag("plot_powder"), 55, "", can_pay("minor")),
           opt("Le second. Pour [chief.GetFirstName].", "The second. For [chief.GetFirstName].",
               S.duel(1102, "b", "intrigue", "scope:chief",
                      ("[chief.GetFirstName|U] ne se réveille pas, et sa garde se cherche un maître", "[chief.GetFirstName|U] does not wake, and the guard looks for a new master", KILL.replace("death_execution", "death_mysterious") + C(15) + W(10)),
                      ("Un chien du palais meurt à sa place", "A palace dog dies in his place", W(30) + C(-10)))
               + "add_piety = major_piety_loss\n" + stress(honest="major", just="medium", compassionate="medium", deceitful="-minor"), 20, "ai_value_modifier = { ai_honor = -0.5 }"),
           opt("Ni l'un ni l'autre. Et doublez vos gages, docteur.", "Neither. And I am doubling your wages, doctor.", pay("minor") + P(10) + stress(just="-minor"), 35, "", can_pay("minor")),
       ], left=("root", "thinking"), right=("scope:chief", "drink"), theme="murder_scheme", bg="physicians_study", trigger=GT + CHIEF + flagged("plot_open"), immediate=SC, once=True)

    ev(1103, ("La rue des tisserands", "The Street of the Weavers"),
       ("Dans les ballots de coton, il y a des lances sans leur fer. Les fers sont chez le marchand de clous, deux rues plus loin. Quatre cents hommes attendent qu'on leur dise un soir. Ce sont des tisserands, des porteurs, des étudiants, et ils ont, quand ils parlent de moi, un ton que je n'avais jamais entendu. J'ai peur de ce ton. Il suppose que je sais ce que je fais.",
        "In the bales of cotton there are spears without their heads. The heads are at the nail seller's, two streets away. Four hundred men are waiting to be told an evening. They are weavers, porters, students, and when they speak of me they use a tone I had never heard before. I am afraid of that tone. It assumes that I know what I am doing."),
       [
           opt("Des armes pour le double d'hommes.", "Arms for twice as many.", pay("medium") + C(20) + flag("plot_people"), 50, poor("medium"), can_pay("medium")),
           opt("Aller les voir, le visage couvert.", "Go to see them, with my face covered.",
               S.duel(1103, "b", "diplomacy", "decent_skill_rating",
                      ("Une vieille femme vous reconnaît, et ne dit rien", "An old woman recognizes you, and says nothing", C(20) + flag("plot_people") + P(5) + stress(compassionate="-minor")),
                      ("Une patrouille vous demande votre nom", "A patrol asks you for your name", C(-5) + W(10))), 40, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Qu'ils rentrent chez eux. Ils ont des enfants.", "Let them go home. They have children.", C(-10) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium", callous="minor"), 20),
       ], left=("root", "worry"), theme="intrigue", bg="alley_night", trigger=GT + flagged("plot_open"), once=True)

    ev(1104, ("Quelqu'un n'est pas rentré", "Someone Did Not Come Home"),
       ("Un des nôtres a été pris au marché, pour une dette, une vraie. Il est dans les sous-sols de la garde. Il sait sept noms, dont le mien. [chief.GetFirstName] ne sait pas encore ce qu'il tient ; il a parlé ce matin de la chaleur et de mes bassins. Sa femme attend à la porte de l'eau depuis midi. Elle demande si le calife est au courant.",
        "One of ours was arrested in the market, over a debt, a real one. He is in the cellars of the guard. He knows seven names, mine among them. [chief.GetFirstName] does not yet know what he is holding; this morning he talked about the heat, and about my pools. The man's wife has been waiting at the Water Gate since noon. She asks whether the caliph has been told."),
       [
           opt("Payer la dette. Comme un bienfaiteur quelconque.", "Pay the debt. Like any benefactor.", pay("minor") + S.chances(1104, "a",
                         (65, "modifier = { add = 20 has_trait = deceitful }", "On le relâche avec un coup de pied", "They let him go with a kick", C(10)),
                         (35, "", "« Qui paie si vite pour si peu ? »", "\"Who pays so fast for so little?\"", C(-15) + W(15))), 50, "", can_pay("minor")),
           opt("Le faire évader cette nuit, avec les clés de la vieille.", "Get him out tonight, with the old woman's keys.", C(10) + P(5) + "add_prestige = minor_prestige_gain\n", 80, "", flagged("plot_servants")),
           opt("Qu'il ne parle pas. Quoi qu'il faille.", "See that he does not talk. Whatever it takes.", C(5) + "add_stress = major_stress_gain\nadd_piety = major_piety_loss\n" + stress(compassionate="major", callous="-minor", just="medium"), 20, "ai_value_modifier = { ai_compassion = -0.5 }"),
           opt("Dire à sa femme la vérité, et attendre.", "Tell his wife the truth, and wait.", S.chances(1104, "d",
                         (50, "", "Il n'a rien dit. Pas même son nom", "He said nothing. Not even his name", C(15) + stress(honest="-minor")),
                         (50, "", "Il a tenu deux jours", "He held out for two days", C(-25) + W(20))), 25),
       ], left=("root", "stress"), right=("scope:chief", "personality_content"), theme="prison", bg="courtyard", trigger=GT + CHIEF + flagged("plot_open"), immediate=SC, once=True)

    ev(1105, ("Takin a compris", "Takin Has Understood"),
       ("Il n'a rien demandé. Il a posé devant moi un plan des casernes, dessiné de mémoire, avec les lits, les râteliers et la porte qui coince. Il m'a dit : « Celui-ci est mon ami. Celui-là aussi. Celui-là m'a appris à nager. » Il a mis une croix sur chacun. Puis il a retourné la feuille et il a attendu, comme lorsqu'il était petit et que je corrigeais son écriture.",
        "He asked no questions. He set before me a plan of the barracks, drawn from memory, with the beds, the weapon racks and the door that sticks. He told me: \"This one is my friend. So is that one. That one taught me to swim.\" He put a cross on each of them. Then he turned the sheet over and waited, as he did when he was small and I was correcting his handwriting."),
       [
           opt("Garder le plan. Effacer les croix.", "Keep the plan. Rub out the crosses.", C(20) + flag("plot_boy") + bond(2) + stress(compassionate="-medium"), 55),
           opt("Garder le plan, et les croix.", "Keep the plan, and the crosses.", C(30) + flag("plot_boy") + bond(-2) + stress(compassionate="major", callous="-minor"), 30),
           opt("Lui rendre la feuille. « Tu n'es pas né pour ça. »", "Give him back the sheet. \"You were not born for this.\"", bond(3) + "add_stress = medium_stress_loss\n", 25),
       ], left=("root", "sadness"), right=("scope:boy", "personality_rational"), theme="intrigue", bg="study", trigger=GT + BOY + flagged("plot_open") + "scope:story.var:boy_bond >= 2\n", immediate=SB, once=True)

    ev(1106, ("La liste sur la table", "The List on the Table"),
       ("[chief.GetFirstName|U] a posé une feuille entre les melons et le pain. Sept noms, d'une écriture appliquée. Il a commencé à manger. « On me dit que ces gens complotent, a-t-il fait. J'ai pensé que vous aimeriez le savoir. » Le septième nom a été gratté, si fort que le papier est percé. Il a mangé de très bon appétit, et m'a passé le sel.",
        "[chief.GetFirstName|U] set a sheet of paper between the melons and the bread. Seven names, in a careful hand. He began to eat. \"I am told these people are plotting,\" he said. \"I thought you would like to know.\" The seventh name has been scratched out, so hard that there is a hole in the paper. He ate with a very good appetite, and passed me the salt."),
       [
           opt("« Arrêtez-les. » Sans que ma voix change.", "\"Arrest them.\" Without a change in my voice.", C(-40) + W(-10) + "add_piety = major_piety_loss\nadd_stress = major_stress_gain\n" + stress(compassionate="major", callous="-minor", honest="medium"), 40),
           opt("« Il en manque un. » Et prononcer le septième nom.", "\"One is missing.\" And speak the seventh name.",
               S.duel(1106, "b", "diplomacy", "scope:chief",
                      ("Il repose son couteau. Il va falloir vous parler autrement", "He puts down his knife. You will have to be spoken to differently", P(25) + C(-10) + W(-10) + "add_prestige = major_prestige_gain\n"),
                      ("« Je sais », dit-il", "\"I know,\" he says", C(-30) + W(30))) + stress(brave="-medium", craven="major"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Cette nuit, alors. Avant qu'il n'ait fini de digérer.", "Tonight, then. Before he has finished digesting.", "trigger_event = { id = oumma_guard.1200 }\n", 40, "modifier = {\n\tadd = 50\n\tscope:story.var:plot >= 50\n}"),
           opt("Lui offrir la frontière d'Égypte, avec tout l'impôt.", "Offer him the Egyptian frontier, with all its taxes.", pay("major") + W(-25) + C(-15), 35, poor("major"), can_pay("major")),
       ], left=("root", "shock"), right=("scope:chief", "eating"), theme="dread", bg="feast", trigger=GT + CHIEF + flagged("plot_open"), immediate=SC)

    # Le combat ------------------------------------------------------------------------
    ev(1200, ("Une nuit sans lune", "A Moonless Night"),
       ("Tout est prêt, et rien n'est sûr. [chief.GetFirstName] soupe chez lui ce soir, dit l'un. Il dort à la caserne, dit l'autre. La vieille intendante a éteint une lampe sur deux dans le couloir de l'ouest, ce qui veut dire quelque chose, mais j'ai oublié quoi. J'ai mis des chaussures souples. Il y a longtemps que je ne m'étais pas entendu respirer.",
        "Everything is ready, and nothing is certain. [chief.GetFirstName] is dining at home tonight, says one. He is sleeping at the barracks, says another. The old keeper of the lamps has put out every second lamp in the west corridor, which means something, but I have forgotten what. I put on soft shoes. It has been a long time since I last heard myself breathe."),
       [
           opt("Au souper. Comme ils ont fait à un calife, autrefois.", "At supper. As they once did to another caliph.",
               "oumma_guard_begin_fight_effect = yes\n" + S.duel(1200, "a", "intrigue", "scope:chief",
                      ("La porte s'ouvre avant le deuxième plat", "The door opens before the second course", B(20) + STEP),
                      ("Sa chaise est vide, et sa soupe fume", "His chair is empty, and his soup is steaming", B(-10) + "trigger_event = oumma_guard.1201\n")), 45),
           opt("Aux casernes, pendant qu'ils dorment. La poudre a fait effet.", "At the barracks, while they sleep. The powder has done its work.", "oumma_guard_begin_fight_effect = yes\n" + B(30) + "trigger_event = oumma_guard.1201\n", 90, "", flagged("plot_powder")),
           opt("À l'aube, au grand jour, et qu'on sonne les tambours.", "At dawn, in the open, and let the drums be sounded.", "oumma_guard_begin_fight_effect = yes\n" + B(10) + P(10) + "add_prestige = medium_prestige_gain\ntrigger_event = oumma_guard.1201\n" + stress(brave="-medium", craven="medium"), 40, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Pas cette nuit. Rallumez les lampes.", "Not tonight. Light the lamps again.", C(-15) + "add_stress = medium_stress_gain\n", 5),
       ], left=("root", "scheme"), theme="murder_scheme", bg="corridor_night", trigger=GT + CHIEF + flagged("plot_open"), immediate=SC)

    ev(1201, ("La cour du palais", "The Palace Courtyard"),
       ("On se bat dans la cour, sur les marches, dans la salle des cartes. J'ai vu un homme mort assis très droit à ma place. Les gardes tiennent l'escalier de l'est, les nôtres celui de l'ouest, et entre les deux il y a ce dallage que je traverse chaque matin sans le regarder. Quelqu'un crie le nom du calife. D'un côté on le crie pour, de l'autre contre, et cela fait à peu près le même bruit.",
        "They are fighting in the courtyard, on the steps, in the map room. I saw a dead man sitting very upright in my seat. The guards hold the eastern staircase, our men the western one, and in between lies the stone floor I cross every morning without looking at it. Someone is shouting the caliph's name. On one side they shout it in favor, on the other against, and it makes much the same noise."),
       [
           opt("Ouvrir les grandes portes. « Peuple, à votre calife ! »", "Open the great gates. \"People, to your caliph!\"", B(25) + P(5) + STEP, 80, "", flagged("plot_people")),
           opt("Verrouiller l'aile est. La vieille a les clés.", "Lock the east wing. The old woman has the keys.", B(20) + STEP, 80, "", flagged("plot_servants")),
           opt("La compagnie de l'officier, dans leur dos.", "The officer's company, at their backs.", B(20) + STEP, 80, "", flagged("plot_officers")),
           opt("Le prince campe de l'autre côté du fleuve. Allumez le signal.", "The prince is camped across the river. Light the signal.",
               S.chances(1201, "d",
                         (65, "", "Des barques traversent, chargées de lances", "Boats are crossing, laden with spears", B(30)),
                         (35, "", "Le prince regarde le feu, et attend de voir qui gagne", "The prince watches the fire, and waits to see who wins", B(-5))) + STEP, 60, "", PRINCE),
           opt("Prendre un sabre par terre.", "Pick up a sabre from the floor.",
               S.duel(1201, "e", "prowess", "scope:chief",
                      ("On vous voit de partout, et l'on vous suit", "They can see you from everywhere, and they follow", B(25) + "add_prestige = major_prestige_gain\n"),
                      ("On vous tire en arrière par la ceinture", "They drag you back by the belt", B(-10) + "increase_wounds_no_death_effect = { REASON = fight }\n")) + STEP + stress(brave="-medium", craven="major"), 35, "ai_value_modifier = { ai_boldness = 0.5 }"),
           opt("Rester derrière les colonnes, et donner des ordres.", "Stay behind the columns, and give orders.",
               S.duel(1201, "f", "martial", "decent_skill_rating",
                      ("L'escalier de l'est cède", "The eastern staircase gives way", B(15)),
                      ("Les ordres arrivent après les gardes", "The orders arrive after the guards do", B(-10))) + STEP, 45),
       ], left=("root", "war_defender"), right=("scope:chief", "aggressive_sword"), theme="battle", bg="courtyard", trigger=GT + CHIEF, immediate=SC + SP)

    ev(1202, ("À la fenêtre de l'est", "At the East Window"),
       ("Le bruit s'est arrêté d'un coup. À la fenêtre de l'aile est, [chief.GetFirstName] tient [child.GetFirstName] par la main. Il ne le menace pas. Il a même posé son manteau sur ces petites épaules, à cause du froid. « Votre enfant n'arrivait pas à dormir, dit-il. Nous bavardons. » Tous mes hommes se sont tournés vers moi, et je voudrais que l'on regarde ailleurs.",
        "The noise stopped all at once. At the window of the east wing, [chief.GetFirstName] is holding [child.GetFirstName] by the hand. He makes no threat. He has even laid his cloak over those small shoulders, because of the cold. \"Your child could not sleep,\" he says. \"We are having a chat.\" All my men have turned toward me, and I would like them to look elsewhere."),
       [
           opt("Baissez les arcs. Reculez jusqu'aux colonnes.", "Lower the bows. Fall back to the columns.", B(-20) + "add_stress = medium_stress_loss\nscope:child ?= { add_opinion = { target = root modifier = love_opinion opinion = 30 } }\n" + "trigger_event = oumma_guard.1203\n" + stress(compassionate="-minor", callous="minor"), 50),
           opt("Continuer de lui parler, pendant que Takin grimpe.", "Keep him talking, while Takin climbs.", B(15) + bond(2) + "add_stress = medium_stress_gain\ntrigger_event = oumma_guard.1203\n", 90, "", BOY + "scope:story.var:boy_bond >= 3\n"),
           opt("« Moi contre l'enfant. Je monte seul. »", "\"Me for the child. I am coming up alone.\"",
               S.duel(1202, "c", "diplomacy", "scope:chief",
                      ("L'enfant redescend. Lui aussi a des enfants", "The child comes back down. He has children too", B(10) + "add_prestige = major_prestige_gain\n"),
                      ("L'enfant redescend. Vous, non", "The child comes back down. You do not", B(-30))) + "trigger_event = oumma_guard.1203\n" + stress(brave="-medium", compassionate="-medium"), 35),
           opt("Ne rien répondre. Faire signe d'avancer.", "Answer nothing. Signal the advance.", B(10) + "add_dread = major_dread_gain\nadd_stress = massive_stress_gain\nscope:child ?= { add_opinion = { target = root modifier = hate_opinion opinion = -60 } }\ntrigger_event = oumma_guard.1203\n" + stress(compassionate="major", callous="-medium"), 10, "ai_value_modifier = { ai_compassion = -0.5 }"),
       ], left=("root", "fear"), right=("scope:chief", "personality_cynical"), low=("scope:child", None), theme="family", bg="courtyard", trigger=GT + CHIEF + "any_child = {\n\tis_alive = yes\n\tis_adult = no\n\tis_courtier_of = root\n}\n",
       immediate=SC + SB + "random_child = {\n\tlimit = {\n\t\tis_alive = yes\n\t\tis_adult = no\n\t\tis_courtier_of = root\n\t}\n\tsave_scope_as = child\n}\n")

    HI = "scope:story.var:fight >= 55\n"
    MID = "scope:story.var:fight >= 30\nscope:story.var:fight < 55\n"
    LO = "scope:story.var:fight < 30\n"
    NOTLO = "scope:story.var:fight >= 30\n"
    ev(1203, ("Avant l'aube", "Before Dawn"),
       ("Mes hommes tiennent la porte de cette chambre, et rien d'autre. On démonte la barricade de l'autre côté, sans hâte, planche par planche. J'entends [chief.GetFirstName] dire de faire attention aux livres. Il reste une fenêtre, un fleuve noir au-dessous, et une barque qui est peut-être à nous.",
        "My men hold the door of this room, and nothing else. On the other side they are taking down the barricade, without haste, plank by plank. I hear [chief.GetFirstName] telling them to be careful with the books. There is still a window, a black river beneath it, and a boat that may be ours."),
       [
           opt("Qu'on le juge ce matin, et qu'on l'exécute à midi.", "Try him this morning, and execute him at noon.", KILL + P(20) + "add_dread = major_dread_gain\nadd_prestige = major_prestige_gain\n" + END["broken"], 60, "", HI),
           opt("Lui rendre son sabre, contre un serment. Et des terres, loin d'ici.", "Give him back his sabre, for an oath. And lands, far from here.", W(-40) + legit("medium_legitimacy_gain") + END["tamed"] + stress(forgiving="-medium", vengeful="medium"), 40, "ai_value_modifier = { ai_compassion = 0.4 }", HI),
           opt("Achever cela moi-même.", "Finish this myself.",
               S.duel(1203, "c", "prowess", "scope:chief",
                      ("[chief.GetFirstName|U] tombe, et ses hommes jettent leurs armes", "[chief.GetFirstName|U] falls, and his men throw down their weapons", KILL + "add_prestige = massive_prestige_gain\n" + END["broken"]),
                      ("[chief.GetFirstName|U] vous désarme, et vous épargne", "[chief.GetFirstName|U] disarms you, and spares you", DEPOSE)) + stress(brave="-major", craven="major"), 25, "ai_value_modifier = { ai_boldness = 0.5 }", MID),
           opt("« Votre moitié du palais, et la mienne. Asseyons-nous. »", "\"Your half of the palace, and mine. Let us sit down.\"",
               S.duel(1203, "d", "diplomacy", "scope:chief",
                      ("Au lever du soleil, on signe sur un tambour", "At sunrise, you sign on the head of a drum", W(-35) + P(10) + legit("minor_legitimacy_gain")),
                      ("Au lever du soleil, il a signé pour vous", "At sunrise, he has signed for you", END["cage"])), 50, "", MID),
           opt("Le laisser sortir par l'est. Nous réglerons cela dans la plaine.", "Let him leave by the east gate. We will settle this on the plain.", P(10) + REVOLT, 40, "", NOTLO),
           opt("La fenêtre. Le fleuve. L'armée est à deux jours.", "The window. The river. The army is two days away.",
               S.chances(1203, "f",
                         (55, "modifier = {\n\tadd = 25\n\tscope:story = { has_variable = boy_captain }\n}", "La barque était à vous. La guerre commence", "The boat was yours. The war begins", "add_prestige = minor_prestige_loss\n" + REVOLT),
                         (45, "", "La barque était à eux", "The boat was theirs", DEPOSE)) + stress(craven="-minor"), 50, "", LO),
           opt("Les attendre assis, le Livre ouvert, au milieu de ma maison.", "Wait for them seated, the Book open, in the midst of my house.",
               S.duel(1203, "g", "learning", "high_skill_rating",
                      ("Ils entrent, voient, et l'un d'eux tombe à genoux", "They come in, they see, and one of them falls to his knees", W(-30) + P(20) + "add_piety = massive_piety_gain\n"),
                      ("Ils entrent. On vous aide à vous lever", "They come in. They help you to your feet", DEPOSE)) + stress(zealous="-minor"), 35, "", LO),
       ], left=("root", "worry"), right=("scope:chief", "threatening"), theme="battle", bg="bedchamber", trigger=GT + CHIEF, immediate=SC,
       variants=((HI, "Le jour se lève sur un palais où l'on marche dans l'eau des fontaines crevées. [chief.GetFirstName] est assis dans la salle des cartes, sans turban, avec onze hommes. Il a posé son sabre sur la table, la poignée de mon côté. « Vous y avez mis le temps », dit-il, et je crois que c'est un compliment.",
                  "Day is breaking over a palace where people wade through the water of burst fountains. [chief.GetFirstName] is sitting in the map room, without his turban, with eleven men. He has laid his sabre on the table, the hilt toward me. \"You took your time,\" he says, and I believe it is a compliment."),
                 (MID, "Personne n'a gagné. Il tient l'est du palais, je tiens l'ouest, et les cuisines sont neutres. [chief.GetFirstName] est venu jusqu'au milieu de la salle du trône, seul, une main bandée. J'y suis allé aussi. De près, il a l'air fatigué, et je suppose que lui aussi me trouve l'air fatigué. Le trône est entre nous, vide, avec une flèche dedans.",
                  "Nobody has won. He holds the east of the palace, I hold the west, and the kitchens are neutral. [chief.GetFirstName] came to the middle of the throne room, alone, one hand bandaged. So did I. Up close he looks tired, and I suppose that he finds me tired too. The throne stands between us, empty, with an arrow in it.")))

    # Le calife déposé ------------------------------------------------------------------
    ev(1300, ("Le vieux calife de l'aile est", "The Old Caliph in the East Wing"),
       ("Au bout du palais, il y a une porte devant laquelle les serviteurs baissent la voix. [fallen.GetFirstName] vit là, avec un jardin de six pas et deux cents livres. C'était mon trône avant d'être le mien. En entrant, j'ai trouvé un jeu d'échecs préparé pour deux. « Je savais que l'un de vous viendrait, me dit-on sans lever la tête. Vous ou eux. Asseyez-vous, ils écoutent moins bien quand on joue. »",
        "At the far end of the palace there is a door before which the servants lower their voices. [fallen.GetFirstName] lives there, with a garden six paces long and two hundred books. My throne was once another's. On entering, I found a chessboard set for two. \"I knew that one of you would come,\" said the old caliph, without looking up. \"You or them. Sit down, they do not listen so well when one is playing.\""),
       [
           opt("Jouer. Et demander où ils sont faibles.", "Play. And ask where they are weak.",
               S.duel(1300, "a", "learning", "scope:fallen",
                      ("Mat en neuf coups, et trois noms", "Checkmate in nine moves, and three names", P(20) + like("fallen", "grateful", 40) + "add_intrigue_lifestyle_xp = 750\n"),
                      ("Vous perdez, et trois noms tout de même", "You lose, and get three names all the same", P(10) + like("fallen", "grateful", 30) + "add_prestige = minor_prestige_loss\n")), 55),
           opt("À La Mecque, avec une pension et une escorte sûre.", "To Mecca, with a pension and a safe escort.", pay("minor") + "scope:fallen = { move_to_pool = yes }\nadd_piety = medium_piety_gain\n" + W(5) + stress(compassionate="-minor"), 40, "", can_pay("minor")),
           opt("Un ancien calife ne peut plus régner s'il ne voit plus.", "A former caliph can no longer reign if he can no longer see.", "scope:fallen = {\n\tadd_trait = blind\n\tadd_opinion = { target = root modifier = hate_opinion opinion = -100 }\n}\nadd_dread = major_dread_gain\nadd_piety = massive_piety_loss\n" + W(-10) + P(-10) + stress(compassionate="major", callous="-minor", just="major"), 8, "ai_value_modifier = { ai_compassion = -0.5 }", "scope:fallen = { NOT = { has_trait = blind } }\n"),
       ], left=("root", "interested"), right=("scope:fallen", "chess_cocky"), theme="court", bg="garden", trigger=GT + FALLEN, immediate=SF, once=True)

    ev(1301, ("Deux califes dans un palais", "Two Caliphs in One Palace"),
       ("[chief.GetFirstName|U] a rendu visite à l'aile est, avec des fruits. Il en est ressorti songeur, et m'a demandé si je me portais bien. Je connais cette façon de demander. La garde n'aime pas les nouveautés : un ancien calife, on sait déjà combien il coûte. Ce soir, un billet est passé sous ma porte, de cette vieille écriture que j'ai apprise dans les archives : « Ils m'ont offert de revenir. J'ai demandé à réfléchir jusqu'à vendredi. »",
        "[chief.GetFirstName|U] paid a visit to the east wing, bringing fruit. He came out thoughtful, and asked me whether I was in good health. I know that way of asking. The guard dislikes novelty: with a former caliph, one already knows the price. This evening a note was slipped under my door, in that old handwriting I learned from the archives: \"They have offered to bring me back. I asked for time to think until Friday.\""),
       [
           opt("Nous serons deux au prêche de vendredi. Côte à côte.", "There will be two of us at Friday's sermon. Side by side.",
               S.duel(1301, "a", "diplomacy", "decent_skill_rating",
                      ("La garde n'a plus personne à vendre", "The guard has nobody left to sell", P(25) + W(-5) + legit("medium_legitimacy_gain")),
                      ("La foule acclame, mais lequel ?", "The crowd cheers, but for which one?", P(-10) + legit("minor_legitimacy_loss"))) + stress(trusting="-minor", paranoid="medium"), 45),
           opt("Payer plus cher que lui ne coûterait.", "Pay more than the old caliph would cost.", pay("medium") + W(-25), 45, poor("medium"), can_pay("medium")),
           opt("Un bateau, cette nuit, avant vendredi.", "A boat, tonight, before Friday.", "scope:fallen = { move_to_pool = yes }\n" + W(10) + P(5), 40),
       ], left=("root", "worry"), right=("scope:chief", "personality_cynical"), low=("scope:fallen", None), theme="intrigue", bg="corridor_night", trigger=GT + CHIEF + FALLEN + "scope:story = { has_variable = seen_1300 }\nscope:story.var:fallen ?= {\n\tis_courtier_of = root\n\tNOT = { has_trait = blind }\n}\n", immediate=SF + SC, once=True)

    # La cage ----------------------------------------------------------------------------
    EMIR = "any_vassal = { oumma_great_emir_candidate_trigger = yes }\n"
    ev(1400, ("Écrit très petit", "Written Very Small"),
       ("Le papier tient dans une coquille de noix. J'ai droit à quarante mots. J'en ai déjà gâché six à dire qui je suis, puis je me suis souvenu que l'on reconnaîtrait mon écriture. À qui écrit un calife qui n'a plus rien à donner ? À quelqu'un qui aimerait beaucoup qu'on le lui demande. Le vieil horloger attend, en me racontant sa bru.",
        "The paper fits inside a walnut shell. I have room for forty words. I had already wasted six of them on saying who I am when I remembered that my handwriting would be recognized. To whom does a caliph write, when he has nothing left to give? To someone who would very much like to be asked. The old clockmaker waits, telling me about his daughter-in-law."),
       [
           opt("À [emir.GetFirstName], qui a une armée et de l'ambition.", "To [emir.GetFirstName], who has an army, and ambition.", P(10) + S.tip("letter_emir", "Une armée pourrait venir vous délivrer.", "An army might come to free you.", next_(1401, "{ 90 200 }")), 60, "", "exists = scope:emir\n"),
           opt("À Takin. Il saura lire, je lui ai appris.", "To Takin. He can read it; I taught him.", P(25) + "add_stress = medium_stress_loss\n", 70, "", BOY + "scope:story.var:boy_bond >= 2\nscope:story.var:boy ?= { is_adult = yes }\n"),
           opt("Aux juristes de la ville. Qu'ils prient pour moi à voix haute.", "To the jurists of the city. Let them pray for me out loud.",
               S.duel(1400, "c", "learning", "decent_skill_rating",
                      ("Le vendredi, trois mille personnes disent votre nom d'abord", "On Friday, three thousand people say your name first", P(15) + legit("minor_legitimacy_gain")),
                      ("L'un d'eux dîne chez le chef des gardes", "One of them dines with the commander of the guard", P(-10) + W(10))), 45),
           opt("À personne. Écrire un vers, pour voir s'il sort.", "To nobody. Write a line of verse, to see whether it gets out.", P(5) + "add_prestige = minor_prestige_gain\nadd_stress = minor_stress_loss\n", 20),
       ], left=("root", "writing"), theme="secret", bg="study", trigger=GT + "scope:story.var:phase = 5\n",
       immediate=SB + "if = {\n\tlimit = { any_vassal = { oumma_great_emir_candidate_trigger = yes } }\n\tordered_vassal = {\n\t\tlimit = { oumma_great_emir_candidate_trigger = yes }\n\t\torder_by = max_military_strength\n\t\tcheck_range_bounds = no\n\t\tsave_scope_as = emir\n\t}\n}\n")

    CAGE_OFF = "remove_character_modifier = oumma_guard_cage_modifier\n"
    ev(1401, ("Celui qui délivre", "The One Who Sets Free"),
       ("Il y a une armée devant la ville, et ce n'est pas la mienne. [emir.GetFirstName] a lu les quarante mots. Les gardes courent dans les couloirs, puis ne courent plus. Une servante est venue ouvrir la fenêtre, ce qui était interdit, et l'on voit d'ici la tente, très belle, avec une seconde place préparée. Au palais, on dit déjà « le grand émir ». Je n'ai pas encore été délivré que j'entends la clé suivante.",
        "There is an army outside the city, and it is not mine. [emir.GetFirstName] read the forty words. The guards are running through the corridors, and then they are not running anymore. A maid came to open the window, which was forbidden, and from here one can see the tent, very fine, with a second seat made ready. In the palace they are already saying \"the great emir\". I have not yet been set free, and already I can hear the next key."),
       [
           opt("Sortir. S'asseoir à la seconde place, et en faire la première.", "Go out. Sit down in the second seat, and make it the first.", S.tip("emir_frees", "La garde est chassée. #V [emir.GetShortUIName|U]#! devient grand émir et partage le pouvoir. Ce récit prend fin.", "The guard is driven out. #V [emir.GetShortUIName|U]#! becomes great emir, and shares power. This story ends.",
               CAGE_OFF + KILL + "oumma_install_great_emir_effect = { EMIR = scope:emir SWING = 40 }\nscope:story = { end_story = yes }\n") + "add_prestige = medium_prestige_gain\nadd_stress = major_stress_loss\n", 60, "", "scope:emir = { oumma_great_emir_candidate_trigger = yes }\n"),
           opt("Se montrer au balcon avant que l'on entre. « Peuple, je suis libre ! »", "Show myself on the balcony before they enter. \"People, I am free!\"",
               S.duel(1401, "b", "diplomacy", "scope:emir",
                      ("La foule entre la première, et vous porte", "The crowd comes in first, and carries you", CAGE_OFF + legit("major_legitimacy_gain") + S.tip("crowd_frees", "La garde se disperse. Vous régnez de nouveau, sans rien devoir à personne.", "The guard scatters. You reign once more, and owe nothing to anyone.", KILL + "scope:emir = { add_opinion = { target = root modifier = disappointed_opinion opinion = -40 } }\nadd_character_modifier = { modifier = oumma_guard_master_modifier years = 10 }\nscope:story = { end_story = yes }\n")),
                      ("On referme la fenêtre, et [emir.GetFirstName] négocie avec vos gardiens", "The window is shut again, and [emir.GetFirstName] bargains with your keepers", P(-10) + W(-10) + "add_stress = major_stress_gain\n")), 40, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Prévenir la garde. Je connais mieux ces gardiens-ci.", "Warn the guard. I know these keepers better.", W(-20) + P(15) + "scope:emir = { add_opinion = { target = root modifier = angry_opinion opinion = -60 } }\n", 15),
       ], left=("root", "disbelief"), right=("scope:emir", "personality_bold"), theme="war", bg="ep3_city_gate", trigger=GT + CHIEF + "scope:story.var:phase = 5\nscope:emir ?= {\n\tis_alive = yes\n\tis_imprisoned = no\n}\n", immediate=SC)

    ev(1402, ("Un second nom", "A Second Name"),
       ("Le vendredi, le prédicateur a prié pour moi, puis il a repris son souffle, puis il a prié pour [chief.GetFirstName]. Personne n'a bougé. Un enfant, au premier rang, a demandé tout haut lequel des deux était le calife. Ce soir on m'apporte les nouvelles monnaies. Mon nom est au centre, plus petit. Le graveur s'excuse : il n'y avait plus beaucoup de place.",
        "On Friday the preacher prayed for me, then drew breath, then prayed for [chief.GetFirstName]. Nobody moved. A child in the front row asked out loud which of the two was the caliph. This evening they bring me the new coins. My name is in the center, in smaller letters. The engraver apologizes: there was not much room left."),
       [
           opt("Sourire au graveur. Garder une pièce sur moi.", "Smile at the engraver. Keep one coin on me.", P(10) + "add_character_modifier = { modifier = oumma_guard_cell_modifier years = 15 }\n" + stress(patient="-medium", vengeful="-minor"), 50),
           opt("Monter en chaire vendredi prochain, et ne dire qu'un nom : Dieu.", "Climb into the pulpit next Friday, and speak only one name: God.",
               S.duel(1402, "b", "learning", "decent_skill_rating",
                      ("La mosquée entière répond, et les gardes aussi", "The whole mosque answers, and so do the guards", P(20) + legit("medium_legitimacy_gain") + "add_piety = major_piety_gain\n"),
                      ("On vous accompagne à votre place, par le coude", "They escort you to your seat, by the elbow", W(15) + P(-5))), 40, "ai_value_modifier = { ai_boldness = 0.3 }"),
           opt("Demander en échange le trésor de ma maison et mes livres.", "Ask for my household's treasury and my books in exchange.", "add_gold = medium_gold_value\n" + W(-10) + legit("medium_legitimacy_loss"), 30),
       ], left=("root", "sadness"), right=("scope:chief", "throne_room_ruler"), theme="faith", bg="temple_mosque", trigger=GT + CHIEF + "scope:story.var:phase = 5\n", immediate=SC, once=True)

    ev(1403, ("Le flacon du médecin", "The Physician's Bottle"),
       ("Le nouveau médecin est très jeune et ses mains tremblent. Il a posé le flacon loin de moi, comme on pose une chose dont on espère qu'elle tombera. « C'est pour dormir », dit-il. Je lui ai demandé d'en boire la moitié. Il a pleuré. Il a une mère à Wasit, et [chief.GetFirstName] a demandé de ses nouvelles. Nous sommes restés un moment tous les deux, à regarder le flacon.",
        "The new physician is very young, and his hands are shaking. He set the bottle down far from me, the way one sets down a thing one hopes will fall. \"It is to help you sleep,\" he says. I asked him to drink half of it. He wept. He has a mother in Wasit, and [chief.GetFirstName] has been asking after her health. We stayed there for a while, the two of us, looking at the bottle."),
       [
           opt("« Dites-leur que j'ai bu. Et regardez bien qui vient vérifier. »", "\"Tell them I drank it. And watch closely who comes to check.\"",
               S.duel(1403, "a", "intrigue", "scope:chief",
                      ("Trois d'entre eux s'approchent du lit. Vous ouvrez les yeux", "Three of them come up to the bed. You open your eyes", P(25) + "add_dread = medium_dread_gain\n"),
                      ("Ils apportent un second flacon, et restent", "They bring a second bottle, and stay", "add_stress = major_stress_gain\n" + "increase_wounds_no_death_effect = { REASON = fight }\n" + P(-10))), 50),
           opt("Boire devant lui un flacon d'eau, et le renvoyer vivant.", "Drink a bottle of water in front of him, and send him back alive.", P(10) + "add_piety = medium_piety_gain\n" + stress(compassionate="-medium"), 40),
           opt("Envoyer le flacon à [chief.GetFirstName], avec mes vœux.", "Send the bottle to [chief.GetFirstName], with my good wishes.", W(10) + P(15) + "add_prestige = medium_prestige_gain\n" + stress(brave="-medium", craven="medium"), 30, "ai_value_modifier = { ai_boldness = 0.5 }"),
       ], left=("root", "personality_rational"), theme="murder_scheme", bg="physicians_study", trigger=GT + CHIEF + "scope:story.var:phase = 5\n", immediate=SC, once=True)

    ev(1404, ("Les pigeons", "The Pigeons"),
       ("On m'a permis des pigeons. J'en ai quarante, je les connais par leur nom, et les gardes parient sur leurs retours. Un calife qui élève des pigeons ne fait peur à personne. Cela m'a pris deux ans de le comprendre, et trois mois pour remarquer que l'oiseau gris ne rentre pas chez moi, mais chez un marchand de la ville qui, m'écrit-il, prie toujours en mon nom.",
        "They have allowed me pigeons. I have forty of them, I know them by name, and the guards bet on their return. A caliph who keeps pigeons frightens nobody. It took me two years to understand this, and three months to notice that the gray one does not come home to me, but to a merchant in the city who, he writes, still prays in my name."),
       [
           opt("Donner plus de grain à l'oiseau gris.", "Give the gray one more grain.", P(20) + "add_intrigue_lifestyle_xp = 1000\n" + stress(patient="-minor"), 55),
           opt("Parier avec les gardes. Et perdre.", "Bet with the guards. And lose.", pay("minor") + W(-15) + P(5), 40, "", can_pay("minor")),
           opt("Ouvrir toutes les cages, un matin, sans raison.", "Open all the cages, one morning, for no reason.", "add_stress = major_stress_loss\nadd_piety = minor_piety_gain\n", 30),
       ], left=("root", "personality_content"), theme="secret", bg="garden", trigger=GT + "scope:story.var:phase = 5\n", once=True)

    # Les suites -----------------------------------------------------------------------------
    TAK = "global_var:oumma_guard_takin ?= {\n\tis_alive = yes\n\tis_adult = yes\n\tis_ruler = no\n\tis_imprisoned = no\n}\n"
    ev(1500, ("Une lettre du Nil", "A Letter from the Nile"),
       ("Une bonne écriture, un peu raide, que je reconnaîtrais entre mille parce que j'en ai corrigé chaque lettre. [boy.GetFirstName] est sur le Nil. On lui a confié des cavaliers, puis une forteresse, et maintenant on murmure qu'il gouvernera. Il a vu la mer, il n'aime pas la mer. Il me demande la permission de se marier, et il ajoute, tout en bas : « Il y a un enfant qui dort devant ma porte. Que dois-je faire ? »",
        "A good hand, a little stiff, which I would know among a thousand, since I corrected every letter of it. [boy.GetFirstName] is on the Nile. He was given horsemen, then a fortress, and now there is talk that he will govern. He has seen the sea; he does not like the sea. He asks my permission to marry, and adds, at the very bottom: \"There is a child who sleeps in front of my door. What should I do?\""),
       [
           opt("« Passe par les cuisines. »", "\"Go by way of the kitchens.\"", "add_stress = massive_stress_loss\nadd_piety = medium_piety_gain\nscope:boy = { add_opinion = { target = root modifier = love_opinion opinion = 50 } }\n" + stress(compassionate="-major"), 60),
           opt("Le rappeler. J'ai besoin de lui ici.", "Call him back. I need him here.", "add_courtier = scope:boy\nscope:boy = { add_opinion = { target = root modifier = grateful_opinion opinion = 30 } }\nadd_character_modifier = { modifier = oumma_guard_takin_modifier years = 20 }\n", 40, "", "scope:boy = { NOT = { is_courtier_of = root } }\n"),
           opt("Envoyer un cheval de mes écuries, et une robe d'honneur.", "Send a horse from my stables, and a robe of honor.", pay("minor") + "add_prestige = major_prestige_gain\nscope:boy = {\n\tadd_prestige = major_prestige_gain\n\tadd_gold = 100\n}\n", 45, "", can_pay("minor")),
       ], left=("root", "reading"), right=("scope:boy", "personality_honorable"), theme="court", bg="study", trigger="is_landed = yes\nhas_global_variable = oumma_guard_takin_egypt\n" + TAK, immediate="global_var:oumma_guard_takin = { save_scope_as = boy }\n")

    ev(1501, ("Les fils des gardes", "The Sons of the Guard"),
       ("Une génération, et voilà. Ils sont venus me présenter leurs fils. Les pères ont le visage tanné et la main large ; les fils sentent la rose et corrigent ma grammaire. L'un veut être juge. L'autre fait des vers sur la steppe, où il n'est jamais allé. « Il ne tient pas à cheval », avoue son père, consterné. Je lui dis que c'est la meilleure nouvelle de mon règne. Il ne comprend pas tout de suite.",
        "One generation, and there it is. They came to present their sons to me. The fathers have weathered faces and broad hands; the sons smell of roses and correct my grammar. One wants to be a judge. Another writes verses about the steppe, where he has never been. \"He cannot sit a horse,\" his father confesses, dismayed. I tell him it is the best news of my reign. He does not understand at once."),
       [
           opt("Faites-en des juges, des percepteurs, des poètes.", "Make them judges, tax collectors, poets.", "add_character_modifier = { modifier = oumma_guard_sons_modifier years = 30 }\n" + legit("medium_legitimacy_gain") + "add_stress = medium_stress_loss\n", 60),
           opt("Il me faudra donc d'autres soldats. Où sont les marchands ?", "Then I shall need other soldiers. Where are the merchants?", pay("medium") + "add_character_modifier = { modifier = oumma_guard_new_army_modifier years = 20 }\nremove_global_variable = oumma_guard_recent\nadd_prestige = medium_prestige_gain\n", 30, "", can_pay("medium")),
       ], left=("root", "personality_content"), theme="court", bg="garden", trigger="is_landed = yes\noumma_guard_in_story_trigger = no")

    ev(1502, ("La caserne vide", "The Empty Barracks"),
       ("Des chats dorment dans les râteliers. Mon vizir marche devant moi en énumérant : la frontière, les Byzantins, les routes du pèlerinage, tout ce que la garde gardait, en somme, quand elle ne me gardait pas. Il faut quelqu'un. Il a une liste de marchands d'esclaves, une autre de tribus arabes, et une troisième, plus courte, d'hommes d'ici qui n'ont jamais tenu une lance. Je m'arrête devant un lit d'enfant. Il y a un nom gravé dans le bois.",
        "Cats are sleeping in the weapon racks. My vizier walks ahead of me, listing: the frontier, the Byzantines, the pilgrim roads, everything the guard used to guard, in short, when it was not guarding me. Someone is needed. He has one list of slave merchants, another of Arab tribes, and a third, shorter, of men from here who have never held a spear. I stop beside a child's bed. There is a name carved in the wood."),
       [
           opt("Les tribus. Elles ont des querelles, mais elles ont des mères.", "The tribes. They have quarrels, but they also have mothers.", pay("medium") + "add_character_modifier = { modifier = oumma_guard_new_army_modifier years = 20 }\n", 45, "", can_pay("medium")),
           opt("Les hommes d'ici. Cela prendra vingt ans.", "The men from here. It will take twenty years.", legit("medium_legitimacy_gain") + "add_character_modifier = { modifier = oumma_guard_petition_modifier years = 20 }\nadd_prestige = minor_prestige_loss\n" + stress(patient="-medium", impatient="medium"), 45),
           opt("Des enfants de la steppe. On les traitera mieux, cette fois.", "Boys from the steppe. We will treat them better, this time.", pay("medium") + "add_character_modifier = { modifier = oumma_guard_oath_modifier years = 15 }\nremove_global_variable = oumma_guard_recent\nadd_piety = medium_piety_loss\n" + stress(compassionate="medium"), 25, "", can_pay("medium")),
       ], left=("root", "sadness"), theme="martial", bg="army_camp", trigger="is_landed = yes\noumma_guard_in_story_trigger = no")
