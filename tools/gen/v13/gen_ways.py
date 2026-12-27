"""Affaires du pays (0.16.0) : protégés, waqfs et caravanes, pour un souverain musulman avec ou sans le Dar.

Des évènements isolés, avec quelques suites. Un seul tirage par an, pour les joueurs et pour un souverain IA à la fois.
Modèles : les procès autour des églises, les édits de costume et leur oubli, l'exilarque et les gaons, l'Épiphanie du Nil décrite
par al-Mas'udi, le Nowruz à la cour, les hôpitaux fondés en waqf, la suftaja des marchands, le jeune al-Ghazali et les voleurs.

    python3 tools/gen/v13/gen_ways.py
"""
from tale import STRESS, XP, Tale, block, can_pay, cmod, legit, opt, pay, pool, poor, prosper, stress, ulema, write_loc

NS = "oumma_ways"
S = Tale(NS, "gen_ways.py", {})
CT = "scope:place ?= "
CONTROL = lambda n: f"scope:place ?= {{ change_county_control = {n} }}\n"        # noqa: E731
GROW = lambda n: f"scope:place ?= {{ change_prosperity_level = {n} }}\n"          # noqa: E731
PLACE = lambda k, y: f"scope:place ?= {{ add_county_modifier = {{ modifier = {k} years = {y} }} }}\n"  # noqa: E731


def community(*flags):
    """Un comté du domaine où vit une communauté protégée."""
    test = "has_variable = oumma_dhimmi_faith\n"
    if flags:
        rows = "".join(f"\tvar:oumma_dhimmi_faith = flag:{f}\n" for f in flags)
        test += f"OR = {{\n{rows}}}\n" if len(flags) > 1 else rows.strip() + "\n"
    trig = "any_held_county = {\n" + "".join("\t" + ln + "\n" for ln in test.strip("\n").split("\n")) + "}\n"
    pick = "random_held_county = {\n\tlimit = {\n" + "".join("\t\t" + ln + "\n" for ln in test.strip("\n").split("\n")) + "\t}\n\tsave_scope_as = place\n}\n"
    return trig, pick


WAQF = ("any_held_county = { has_county_modifier = oumma_waqf_modifier }\n",
        "random_held_county = {\n\tlimit = { has_county_modifier = oumma_waqf_modifier }\n\tsave_scope_as = place\n}\n")
HOME = "capital_county ?= { save_scope_as = place }\n"
MUSLIM = "oumma_is_muslim_trigger = yes\n"


def events():
    ev = S.ev
    ct, cp = community("copt", "christian", "syriac", "mozarab")
    ev(1, ("Une église penche", "A Church Is Leaning"),
       ("Le mur nord de l'église de [place.GetNameNoTier] est tombé un mardi, sur personne, grâce à Dieu, a dit le prêtre, et mes juristes ont noté qu'il l'avait dit. Réparer est permis. Construire du neuf ne l'est pas. Reste à savoir si un mur que l'on remonte avec les mêmes pierres, plus trois, est encore l'ancien mur. On me demande trois pierres. J'ai convoqué quatre juristes pour cela.",
        "The north wall of the church in [place.GetNameNoTier] fell on a Tuesday, onto nobody, thanks be to God, said the priest, and my jurists noted that he had said so. Repairs are allowed. Building anew is not. It remains to be seen whether a wall put back up with the same stones, plus three, is still the old wall. They are asking me for three stones. I have summoned four jurists for the purpose."),
       [
           opt("Trois pierres sont trois pierres.", "Three stones are three stones.", GROW(1) + ulema(-5) + stress(just="-minor", zealous="medium"), 45),
           opt("Les mêmes pierres, comptées, et pas une de plus.", "The same stones, counted, and not one more.", ulema(5) + "add_piety = minor_piety_gain\n", 45),
           opt("Offrir les trois pierres. Le consul de Byzance dîne ici jeudi.", "Make a gift of the three stones. The Byzantine envoy dines here on Thursday.", pay("minor") + "add_prestige = medium_prestige_gain\n" + GROW(1) + S.chances(1, "c", (60, "", "Personne ne compte", "Nobody counts", ""), (40, "", "Quelqu'un compte", "Somebody counts", ulema(-10))), 30, "", can_pay("minor")),
           opt("Laisser le mur où il est.", "Leave the wall where it is.", CONTROL(-10) + GROW(-1) + "add_piety = medium_piety_gain\n" + stress(compassionate="medium", zealous="-minor"), 15),
       ], left=("root", "eyeroll"), theme="faith", bg="council_chamber", trigger=MUSLIM + ct, immediate=cp)
    ct, cp = community()
    ev(2, ("La couleur des ceintures", "The Color of the Belts"),
       ("On a retrouvé un édit d'un lointain prédécesseur : ceinture jaune pour les chrétiens, morceau d'étoffe pour les juifs, pas de chevaux, des étriers de bois. Il n'a jamais été abrogé. Il n'a pas été appliqué depuis quarante ans non plus, si bien qu'à [place.GetNameNoTier] plus personne ne sait qui est quoi. C'est justement ce qui inquiète la délégation. Mon tailleur, qui est juif, prend mes mesures pendant qu'elle parle.",
        "They have dug up an edict by some distant predecessor of mine: yellow belts for Christians, a patch of cloth for Jews, no horses, wooden stirrups. It was never repealed. Nor has it been enforced for forty years, so that in [place.GetNameNoTier] nobody knows anymore who is what. That is precisely what worries the delegation. My tailor, who is Jewish, is taking my measurements while they speak."),
       [
           opt("Le relire publiquement. Et l'oublier de nouveau.", "Read it out in public. And forget it again.", ulema(5) + "add_piety = minor_piety_gain\n" + stress(honest="minor", cynical="-minor"), 50),
           opt("L'appliquer, étriers compris.", "Enforce it, stirrups included.", ulema(15) + "add_piety = medium_piety_gain\n" + CONTROL(-15) + GROW(-1) + PLACE("oumma_ways_resentful_modifier", 10) + stress(compassionate="medium", zealous="-medium"), 20, "ai_value_modifier = { ai_zeal = 0.4 }"),
           opt("L'abroger. Et payer mon tailleur.", "Repeal it. And pay my tailor.", pay("minor") + ulema(-10) + GROW(1) + PLACE("oumma_ways_at_ease_modifier", 15) + stress(just="-medium", zealous="major"), 25, "", can_pay("minor")),
       ], left=("root", "thinking"), theme="faith", bg="throne_room", trigger=MUSLIM + ct, immediate=cp)
    ct, cp = community("copt", "christian", "syriac", "mozarab")
    ev(3, ("Le secrétaire qui sait tout", "The Secretary Who Knows Everything"),
       ("Il est chrétien, comme son père et comme le père de son père, qui tenaient déjà ce registre. Il sait ce que rapporte chaque puits de [place.GetNameNoTier]. Ce matin, on a trouvé sur la porte du palais un placard : « Par Celui qui a élevé les juifs avec Untel et les chrétiens avec Untel, et qui a abaissé les musulmans avec toi. » C'est bien tourné. Le secrétaire l'a décroché lui-même et l'a classé.",
        "He is a Christian, like his father and his father's father, who kept this very register. He knows what every well in [place.GetNameNoTier] brings in. This morning a notice was found on the palace gate: \"By Him who raised up the Jews through So-and-so, and the Christians through So-and-so, and humbled the Muslims through you.\" It is well turned. The secretary took it down himself, and filed it."),
       [
           opt("Le garder. Personne d'autre ne sait lire son écriture.", "Keep him. Nobody else can read his handwriting.", "add_gold = medium_gold_value\n" + ulema(-10) + S.tip("secretary", "On n'en restera pas là.", "This will not be the end of it.", "trigger_event = { id = oumma_ways.0004 days = { 200 500 } }\n"), 45),
           opt("Lui adjoindre deux élèves musulmans, en silence.", "Quietly give him two Muslim pupils.", pay("minor") + ulema(5) + XP("stewardship", 1000), 45, "", can_pay("minor")),
           opt("Le remercier, avec une pension.", "Thank him, and grant him a pension.", ulema(10) + CONTROL(-15) + "remove_short_term_gold = minor_gold_value\n" + stress(just="medium"), 25, "", can_pay("minor")),
       ], left=("root", "reading"), theme="stewardship", bg="study", trigger=MUSLIM + ct, immediate=cp)
    ev(4, ("La maison du secrétaire", "The Secretary's House"),
       ("Une foule, des torches, un vendredi. Il avait bâti un étage de trop ; on le voyait depuis la mosquée. Il est maintenant dans ma cour, en chemise, avec un registre sous chaque bras. Il a laissé brûler l'argenterie. Dehors, ils demandent sa tête ou sa conversion, et ils semblent prêts à se contenter de l'étage.",
        "A crowd, torches, a Friday. He had built one story too many; it could be seen from the mosque. Now he is in my courtyard in his shirt, with a register under each arm. He let the silver burn. Outside they are asking for his head or his conversion, and they seem ready to settle for the extra story."),
       [
           opt("L'étage.", "The extra story.", ulema(5) + CONTROL(-5) + stress(just="minor"), 45),
           opt("Sortir devant eux avec lui.", "Go out and face them, with him.", S.duel(4, "b", "martial", "average_skill_rating", ("Ils baissent les torches", "They lower their torches", "add_prestige = medium_prestige_gain\n" + legit("minor_legitimacy_gain")), ("Une pierre, puis dix", "One stone, then ten", "increase_wounds_no_death_effect = { REASON = fight }\n" + CONTROL(-15))) + ulema(-5) + stress(brave="-medium", craven="major", just="-minor"), 35),
           opt("Lui proposer de se convertir. Pour ce soir.", "Suggest that he convert. For this evening.", ulema(10) + "add_piety = medium_piety_gain\n" + STRESS("minor") + stress(zealous="-minor", honest="medium"), 30),
           opt("Le livrer, et garder les registres.", "Hand him over, and keep the registers.", CONTROL(-10) + GROW(-1) + "add_dread = medium_dread_gain\n" + stress(compassionate="major", just="major", callous="-minor"), 8),
       ], left=("root", "worry"), theme="unfriendly", bg="burning_building", trigger="is_landed = yes\n")
    ct, cp = community("jewish")
    ev(5, ("Deux chefs pour un peuple", "Two Heads for One People"),
       ("L'exilarque descend du roi David et s'habille en conséquence. Le chef de l'académie ne descend de personne, mais il a lu ce que l'autre se fait expliquer. L'exilarque a jugé une affaire d'héritage ; l'académie a refusé de signer ; chacun a excommunié l'autre avant midi. À [place.GetNameNoTier], on ne sait plus qui a le droit d'acheter du pain à qui. Tous deux viennent me demander mon sceau, avec un présent d'une valeur rigoureusement égale.",
        "The Exilarch is descended from King David and dresses accordingly. The head of the academy is descended from nobody, but he has read what the other has explained to him. The Exilarch gave judgment in an inheritance case; the academy refused to sign; each had excommunicated the other before noon. In [place.GetNameNoTier] nobody knows any longer who may buy bread from whom. Both come to ask me for my seal, with gifts of strictly equal value."),
       [
           opt("Le sang de David.", "The blood of David.", "add_gold = medium_gold_value\nadd_prestige = minor_prestige_gain\n" + CONTROL(-5) + stress(arrogant="-minor"), 35),
           opt("Celui qui a lu.", "The one who has read.", "add_gold = medium_gold_value\n" + XP("learning", 1000), 35),
           opt("Les enfermer ensemble, avec le dossier et un seul lit.", "Lock them up together, with the case file and a single bed.", S.duel(5, "c", "diplomacy", "average_skill_rating", ("Au matin, ils sont d'accord. Contre vous, mais d'accord", "By morning they agree. About you, but they agree", GROW(1) + "add_prestige = medium_prestige_gain\n"), ("Au matin, il y a trois partis", "By morning there are three parties", CONTROL(-10))) + STRESS("minor", "loss"), 40),
       ], left=("root", "disbelief"), theme="diplomacy", bg="throne_room", trigger=MUSLIM + ct, immediate=cp)
    ct, cp = community("copt")
    ev(6, ("La nuit où le Nil est doux", "The Night the Nile Runs Sweet"),
       ("Une fois l'an, les chrétiens fêtent le baptême du Christ, et toute la ville avec eux. Mille torches sur la rive, des barques, des tables, et des musulmans jusqu'à la taille dans le fleuve, parce que l'eau de cette nuit-là guérit de tout. C'est la plus belle nuit de l'année et personne ne ferme sa porte. Mon prédicateur m'a fait dire qu'il n'irait pas. J'ai aperçu sa mule.",
        "Once a year the Christians celebrate the baptism of Christ, and the whole city does so with them. A thousand torches along the bank, boats, tables, and Muslims up to their waists in the river, because the water of that night cures everything. It is the finest night of the year, and nobody locks a door. My preacher sent word that he would not be going. I caught sight of his mule."),
       [
           opt("Mille torches de plus, à mes frais.", "A thousand more torches, at my expense.", pay("minor") + CONTROL(15) + GROW(1) + ulema(-5) + STRESS("medium", "loss"), 50, "", can_pay("minor")),
           opt("Se baigner.", "Bathe.", STRESS("major", "loss") + ulema(-5) + "add_prestige = minor_prestige_gain\n" + stress(zealous="medium", shy="minor"), 35),
           opt("Interdire les barques et la musique.", "Forbid the boats and the music.", ulema(10) + CONTROL(-15) + "add_piety = medium_piety_gain\n" + stress(zealous="-medium", gregarious="medium"), 20),
       ], left=("root", "happiness"), theme="party", bg="docks", trigger=MUSLIM + ct, immediate=cp)
    ct, cp = community("zoroastrian")
    ev(7, ("De l'eau dans les rues", "Water in the Streets"),
       ("C'est Nowruz. À [place.GetNameNoTier], on s'arrose, on allume des feux, on m'offre des œufs peints et du sucre, et un gamin vient de vider une cruche sur le chef de ma police. L'impôt foncier s'ouvrait ce jour-là du temps des anciens rois, et l'on me le rappelle avec insistance : la coutume veut que le souverain reçoive, et qu'il donne. Mes juristes disent que ce n'est pas une fête. Leurs enfants sont trempés.",
        "It is Nowruz. In [place.GetNameNoTier] people splash one another, light fires, offer me painted eggs and sugar, and an urchin has just emptied a jug over my chief of police. In the time of the ancient kings the land tax opened on this day, and I am being reminded of it with some insistence: custom has it that the ruler receives, and that the ruler gives. My jurists say that it is not a feast. Their children are soaked."),
       [
           opt("Recevoir, donner, et repousser l'impôt à la moisson.", "Receive, give, and put off the tax until the harvest.", "remove_short_term_gold = minor_gold_value\n" + GROW(1) + CONTROL(10) + "add_prestige = medium_prestige_gain\n" + stress(generous="-minor", greedy="medium"), 45, "", can_pay("minor")),
           opt("Recevoir.", "Receive.", "add_gold = medium_gold_value\n" + stress(greedy="-medium"), 40),
           opt("Où est cette cruche ?", "Where is that jug?", STRESS("major", "loss") + "add_prestige = minor_prestige_loss\n" + CONTROL(5) + stress(gregarious="-minor", shy="minor"), 30),
       ], left=("root", "laugh"), theme="party", bg="market", trigger=MUSLIM + ct, immediate=cp)

    # Waqfs --------------------------------------------------------------------------------
    wt, wp = WAQF
    ev(20, ("L'école aux quatre élèves", "The School with Four Pupils"),
       ("L'acte prévoit trente boursiers, du pain blanc, de l'huile en hiver. Mon inspecteur a compté quatre élèves, dont un frère de l'administrateur qui a cinquante ans. L'administrateur a tout expliqué : les toits, les pluies, les moulins qui rapportent moins. Il a expliqué cela dans une maison neuve, avec un bassin. Il y a des poissons dans le bassin. Ils mangent, dit le rapport, du pain blanc.",
        "The deed provides for thirty scholars, white bread, and oil in winter. My inspector counted four pupils, one of whom is the administrator's brother and is fifty years old. The administrator explained everything: the roofs, the rains, the mills that bring in less. He explained it in a new house, with a pool. There are fish in the pool. They are fed, says the report, on white bread."),
       [
           opt("Il remboursera. Les poissons iront à l'école.", "He will pay it back. The fish will go to the school.", GROW(1) + "add_piety = medium_piety_gain\n" + ulema(5) + stress(just="-medium"), 50),
           opt("Partager avec lui, au nom du trésor.", "Share with him, in the name of the treasury.", "add_gold = major_gold_value\nadd_piety = major_piety_loss\n" + ulema(-10) + stress(greedy="-medium", just="major", honest="medium"), 15, "ai_value_modifier = { ai_greed = 0.4 }"),
           opt("Nommer l'un des quatre élèves à sa place.", "Appoint one of the four pupils in his stead.", S.chances(20, "c", (65, "", "Trente élèves au printemps", "Thirty pupils by spring", GROW(2)), (35, "", "Un bassin de plus au printemps", "One more pool by spring", ulema(-5))) + XP("stewardship", 750), 40),
       ], left=("root", "disapproval"), theme="stewardship", bg="study", trigger=MUSLIM + wt, immediate=wp)
    ev(21, ("Les pauvres, et mes neveux", "The Poor, and My Nephews"),
       ("L'acte est irréprochable. Le verger est donné à Dieu, au profit des pauvres ; mais d'abord au profit des enfants du fondateur, puis de leurs enfants, tant qu'il en restera. « Et les pauvres ? » a demandé la sœur du fondateur, déshéritée au passage. Le juge a compté sur ses doigts. Au rythme où la famille se multiplie, les pauvres entreront en possession du verger peu avant le Jugement dernier.",
        "The deed is beyond reproach. The orchard is given to God, for the benefit of the poor; but first for the benefit of the founder's children, then of their children, as long as any remain. \"And the poor?\" asked the founder's sister, disinherited along the way. The judge counted on his fingers. At the rate at which that family is multiplying, the poor will come into possession of the orchard shortly before the Day of Judgment."),
       [
           opt("L'acte est l'acte.", "The deed is the deed.", ulema(5) + CONTROL(5), 45),
           opt("Un quart pour la sœur, un quart pour les pauvres, dès cet automne.", "A quarter for the sister, a quarter for the poor, starting this autumn.", "add_piety = medium_piety_gain\n" + ulema(-5) + GROW(1) + stress(just="-medium"), 40),
           opt("Quelle excellente formule. Que l'on m'en rédige une.", "What excellent wording. Have one drawn up for me.", pay("minor") + cmod("oumma_ways_family_waqf_modifier", 40) + "add_piety = minor_piety_loss\n" + stress(greedy="-minor", deceitful="-minor"), 25, "", can_pay("minor")),
       ], left=("root", "thinking"), theme="stewardship", bg="council_chamber", trigger=MUSLIM + "highest_held_title_tier >= tier_county\n", immediate=HOME)
    ev(22, ("Où la viande se garde le mieux", "Where Meat Keeps Best"),
       ("Il faut un hôpital, et personne ne s'accorde sur l'endroit. Le médecin a donc fait pendre des quartiers de mouton aux quatre coins de la ville. « Là où la viande tournera le moins vite, l'air sera le meilleur. » C'est, paraît-il, ainsi que fit un grand médecin à Bagdad. Depuis trois jours, des hommes graves reniflent des gigots et prennent des notes. Les chiens de la ville les suivent avec respect.",
        "We need a hospital, and nobody can agree on where. So the physician has had quarters of mutton hung at the four corners of the city. \"Where the meat turns most slowly, the air will be best.\" So it was done, they say, by a great physician in Baghdad. For three days now, solemn men have been sniffing legs of mutton and taking notes. The dogs of the city follow them with respect."),
       [
           opt("Bâtir près du mouton du Nord, et tout donner en waqf.", "Build beside the northern mutton, and endow it all as a waqf.", pay("major") + PLACE("oumma_ways_hospital_modifier", 60) + "oumma_register_waqf_effect = { COUNTY = scope:place }\n" + "add_piety = major_piety_gain\n" + S.tip("hospital", "Vous fondez un hôpital. Il aura une histoire.", "You found a hospital. It will have a story of its own.", "trigger_event = { id = oumma_ways.0023 days = { 700 1200 } }\n") + stress(compassionate="-medium", greedy="medium"), 45, poor("major"), can_pay("major")),
           opt("Le terrain du Sud appartient à mon cousin.", "The southern plot belongs to my cousin.", pay("medium") + PLACE("oumma_ways_poor_hospital_modifier", 30) + "add_prestige = minor_prestige_gain\n" + stress(just="medium"), 20, "", can_pay("medium")),
           opt("Rendre le mouton aux chiens.", "Leave the mutton to the dogs.", STRESS("minor", "loss") + stress(compassionate="medium", callous="-minor"), 35),
       ], left=("root", "disgust"), theme="medicine", bg="market", trigger=MUSLIM + "short_term_gold >= medium_gold_value\nNOT = { capital_county ?= { has_county_modifier = oumma_ways_hospital_modifier } }\n", immediate=HOME)
    ev(23, ("Un poulet entier", "A Whole Chicken"),
       ("Le règlement est simple. Le jour où un malade peut manger un poulet entier et un pain, il est guéri, on lui donne des habits et cinq pièces d'or, et il rentre chez lui. Le médecin-chef m'a présenté un homme aux joues roses qui, depuis six semaines, repousse son assiette avec un faible sourire après la première cuisse. La salle est fraîche, il y a un joueur de luth, et une fontaine. « Moi-même, a murmuré le médecin, certains soirs. »",
        "The rule is simple. The day a patient can eat a whole chicken and a loaf, he is cured, he is given clothes and five gold pieces, and he goes home. The chief physician introduced me to a rosy-cheeked man who for six weeks has been pushing away his plate, with a weak smile, after the first leg. The ward is cool, there is a lute player, and a fountain. \"I myself,\" murmured the physician, \"some evenings.\""),
       [
           opt("Trois jours d'hospitalité. Au quatrième, le poulet froid.", "Three days of hospitality. On the fourth, cold chicken.", "add_prestige = medium_prestige_gain\n" + STRESS("medium", "loss"), 50),
           opt("Goûter le poulet, dans la salle, près de la fontaine.", "Taste the chicken, in the ward, by the fountain.", "add_piety = medium_piety_gain\n" + STRESS("major", "loss") + stress(arrogant="minor", humble="-minor"), 40),
           opt("Voir la salle des fous, où personne ne sourit.", "See the ward of the mad, where nobody is smiling.", pay("minor") + S.tip("madman", "Un malade vous parle.", "A patient speaks to you.", "trigger_event = { id = oumma_ways.0024 days = 2 }\n") + "add_piety = medium_piety_gain\n", 35, "", can_pay("minor")),
       ], left=("root", "laugh"), theme="medicine", bg="physicians_study", trigger="is_landed = yes\n")
    ev(24, ("L'homme à la grenade", "The Man with the Pomegranate"),
       ("Il était enchaîné, comme les autres, avec un visage de juge. Il m'a dit qu'il n'était pas fou, qu'un parent l'avait fait enfermer, et il l'a dit avec beaucoup de tact. Il ne demandait qu'une chose : une grenade. Je la lui ai fait porter. Il l'a soupesée longuement, il m'a remercié, et il me l'a jetée à la poitrine de toutes ses forces. Ma robe est rouge. Les gardes sont blancs. Il me regarde avec curiosité.",
        "He was in chains, like the others, with the face of a judge. He told me that he was not mad, that a relative had had him locked up, and he said it with great tact. He asked for only one thing: a pomegranate. I had one brought to him. He weighed it in his hand for a long time, thanked me, and threw it at my chest with all his strength. My robe is red. The guards are white. He is looking at me with curiosity."),
       [
           opt("Un peu moins de chaînes. Un peu plus de médecins.", "Fewer chains. More physicians.", pay("minor") + "add_piety = major_piety_gain\n" + stress(forgiving="-medium", vengeful="medium", compassionate="-medium"), 50, "", can_pay("minor")),
           opt("Ne plus jamais visiter les hôpitaux.", "Never visit hospitals again.", STRESS("minor") + "add_prestige = minor_prestige_loss\n", 35),
           opt("Chercher ce parent, tout de même.", "Look for that relative, all the same.", S.chances(24, "c", (50, "", "Il disait vrai, et il visait bien", "He was telling the truth, and he had good aim", "add_piety = medium_piety_gain\n" + legit("minor_legitimacy_gain")), (50, "", "Il n'a pas de parent. Il a été juge", "He has no relative. He used to be a judge", STRESS("medium"))) + stress(just="-minor"), 35),
       ], left=("root", "shock"), theme="medicine", bg="dungeon", trigger="is_landed = yes\n")

    # Caravanes ----------------------------------------------------------------------------
    ev(40, ("Le guide qui sentait le sable", "The Guide Who Smelled the Sand"),
       ("Le vieux guide était aveugle ; il prenait une poignée de sable, la portait à son nez, et disait : « Encore deux jours. » Il est mort la semaine dernière, et la caravane d'automne est partie avec son fils, qui a de très bons yeux. Elle aurait dû arriver il y a neuf jours. À la porte du désert, les femmes ne parlent plus. Quelqu'un a allumé un feu sur la tour, sans demander la permission.",
        "The old guide was blind; he would take a handful of sand, hold it to his nose, and say: \"Two more days.\" He died last week, and the autumn caravan set out with his son, who has very good eyes. It should have arrived nine days ago. At the desert gate the women have stopped talking. Someone has lit a fire on the tower, without asking permission."),
       [
           opt("Des cavaliers, de l'eau, et des feux sur toutes les tours.", "Riders, water, and fires on every tower.", pay("minor") + S.chances(40, "a", (65, "", "Ils avaient vu le feu. Ils marchaient vers lui depuis deux nuits", "They had seen the fire. They had been walking toward it for two nights", GROW(1) + "add_gold = medium_gold_value\nadd_prestige = medium_prestige_gain\n"), (35, "", "On retrouve les chameaux", "The camels are found", GROW(-1) + STRESS("medium"))), 50, "", can_pay("minor")),
           opt("Y aller.", "Go myself.", S.duel(40, "b", "martial", "average_skill_rating", ("Vous ramenez deux cents vivants, et un fils qui a appris à sentir le sable", "You bring back two hundred living souls, and a son who has learned to smell the sand", "add_prestige = major_prestige_gain\n" + legit("minor_legitimacy_gain") + GROW(1)), ("Les cavaliers vous ramènent, vous", "The riders have to bring you back", "add_prestige = minor_prestige_loss\n" + STRESS("medium"))) + stress(brave="-medium", craven="major"), 30),
           opt("Attendre. Le désert rend parfois.", "Wait. The desert sometimes gives back.", S.chances(40, "c", (25, "", "Il rend", "It gives back", "add_piety = medium_piety_gain\n"), (75, "", "Il ne rend pas", "It does not", GROW(-1) + "add_piety = minor_piety_loss\n")) + stress(compassionate="medium", patient="-minor"), 15),
       ], left=("root", "worry"), theme="travel", bg="wilderness_desert", trigger=MUSLIM + "capital_province ?= {\n\tOR = {\n\t\tterrain = desert\n\t\tterrain = drylands\n\t\tterrain = oasis\n\t\tterrain = floodplains\n\t}\n}\n", immediate=HOME)
    ev(41, ("Un papier contre un trésor", "A Slip of Paper for a Treasure"),
       ("Le marchand ne transporte plus d'or. Il transporte une feuille, pliée en huit, où il est écrit qu'un homme de Bassora doit à un homme de Fustat quarante-deux mille dinars. Les voleurs l'ont arrêté trois fois et l'ont plaint. Il me propose de payer mes garnisons de la même manière : je signe ici, elles touchent là-bas. Mon trésorier a pris la feuille, il l'a regardée des deux côtés, et il a demandé où était l'or. « Partout », a dit le marchand.",
        "The merchant no longer carries gold. He carries a sheet, folded in eight, on which it is written that a man in Basra owes a man in Fustat forty-two thousand dinars. Robbers have stopped him three times, and pitied him. He offers to pay my garrisons in the same way: I sign here, they are paid over there. My treasurer took the sheet, looked at both sides, and asked where the gold was. \"Everywhere,\" said the merchant."),
       [
           opt("Signer.", "Sign.", S.chances(41, "a", (70, "", "Les garnisons sont payées avant l'arrivée du messager", "The garrisons are paid before the messenger arrives", "add_gold = medium_gold_value\n" + PLACE("oumma_ways_credit_modifier", 15)), (30, "", "L'homme de Bassora a déménagé", "The man in Basra has moved", "remove_short_term_gold = medium_gold_value\n")), 45, "", can_pay("medium")),
           opt("Lui louer mon sceau, contre un dixième.", "Rent him my seal, for a tenth.", "add_gold = medium_gold_value\n" + ulema(-5) + stress(greedy="-minor", zealous="minor"), 35),
           opt("Les soldats aiment entendre l'or.", "Soldiers like to hear gold.", "add_prestige = minor_prestige_gain\n" + STRESS("minor", "loss"), 35),
       ], left=("root", "disbelief"), theme="trade", bg="market", trigger=MUSLIM + "short_term_gold >= minor_gold_value\n", immediate=HOME)
    ev(42, ("Le onzième péage", "The Eleventh Toll"),
       ("La délégation des marchands a déroulé une ficelle avec des nœuds : un nœud par péage entre la frontière et ma porte. Il y en a onze. La Loi en autorise un. Le onzième est tenu par un vieil homme et une chèvre, sur un pont qui n'enjambe plus rien depuis que la rivière a changé de lit. Personne ne sait qui l'a nommé. Il tient ses comptes à la perfection, et il me les a envoyés.",
        "The merchants' delegation unrolled a string with knots in it: one knot for every toll between the border and my gate. There are eleven. The Law allows one. The eleventh is kept by an old man and a goat, on a bridge that has not spanned anything since the river changed its course. Nobody knows who appointed him. He keeps his accounts to perfection, and has sent them to me."),
       [
           opt("Un seul péage. Et une pension pour la chèvre.", "A single toll. And a pension for the goat.", "remove_short_term_gold = medium_gold_value\n" + PLACE("oumma_ways_open_road_modifier", 20) + ulema(5) + "add_piety = medium_piety_gain\n" + stress(just="-minor", greedy="medium"), 40, "", can_pay("medium")),
           opt("Cinq. C'est un début.", "Five. It is a start.", GROW(1) + STRESS("minor", "loss"), 45),
           opt("Le vieil homme dirigera les onze.", "The old man will run all eleven.", "add_gold = major_gold_value\n" + PLACE("oumma_ways_tolls_modifier", 10) + ulema(-5) + stress(greedy="-medium", just="minor"), 25),
       ], left=("root", "eyeroll"), theme="trade", bg="council_chamber", trigger=MUSLIM + "highest_held_title_tier >= tier_duchy\n", immediate=HOME)
    ev(43, ("Les cahiers de l'étudiant", "The Student's Notebooks"),
       ("Les brigands ont tout pris à la caravane, puis ils ont vu revenir l'un des voyageurs, un étudiant, à pied, tout seul. Il ne voulait que ses cahiers : trois ans de leçons. Le chef a bien ri. « Tu prétends savoir, et il suffit de te prendre un sac pour que tu ne saches plus rien ? » Il lui a rendu le sac. L'étudiant est chez moi. Il ne porte plus plainte. Il apprend ses cahiers par cœur, à voix haute, la nuit.",
        "The bandits took everything from the caravan, then saw one of the travelers coming back, a student, on foot, all alone. He wanted only his notebooks: three years of lessons. The chief had a good laugh. \"You claim to know, and one only has to take a bag from you for you to know nothing anymore?\" He gave him back the bag. The student is at my house. He is no longer pressing charges. He is learning his notebooks by heart, aloud, at night."),
       [
           opt("Lui donner une chambre au fond du jardin. Et une bourse.", "Give him a room at the bottom of the garden. And a stipend.", pay("minor") + XP("learning", 1000) + ulema(5) + S.tip("student", "Il reviendra peut-être.", "He may come back one day.", "trigger_event = { id = oumma_ways.0044 days = { 2500 4000 } }\n"), 50, "", can_pay("minor")),
           opt("Pendre le chef. Il a de l'esprit, mais il a pris les chameaux.", "Hang the chief. He is witty, but he took the camels.", "add_dread = medium_dread_gain\n" + CONTROL(10) + S.duel(43, "b", "martial", "average_skill_rating", ("On rend aux marchands ce qui en reste", "The merchants get back what is left", GROW(1)), ("On ne trouve qu'un feu éteint", "All that is found is a cold campfire", "add_prestige = minor_prestige_loss\n")), 40),
           opt("Engager le chef comme inspecteur des écoles.", "Hire the chief as inspector of schools.", CONTROL(5) + STRESS("medium", "loss") + ulema(-5) + stress(eccentric="-medium", just="medium"), 15),
       ], left=("root", "laugh"), theme="learning", bg="study", trigger=MUSLIM, immediate=HOME)
    ev(44, ("Il n'a plus de cahiers", "He No Longer Has Any Notebooks"),
       ("Je ne l'ai pas reconnu. Il est entré sans bagage, avec trois cents étudiants derrière lui, et il a refusé la place d'honneur. On dit qu'il sait tout. Il m'a demandé si la chambre au fond du jardin existait toujours. Il y a dormi une nuit. Ce matin, sous l'oreiller, on a trouvé les trois cahiers, avec un mot : « Pour le prochain. Qu'on ne les lui prenne pas trop tôt. »",
        "I did not recognize him. He came in without baggage, with three hundred students behind him, and declined the seat of honor. They say that he knows everything. He asked me whether the room at the bottom of the garden still existed. He slept there for one night. This morning, under the pillow, the three notebooks were found, with a note: \"For the next one. Let them not be taken from him too soon.\""),
       [
           opt("Laisser les cahiers où ils sont.", "Leave the notebooks where they are.", "add_piety = major_piety_gain\nadd_prestige = major_prestige_gain\n" + ulema(10) + STRESS("medium", "loss"), 60),
           opt("Les lire d'abord.", "Read them first.", XP("learning", 3000) + "add_prestige = medium_prestige_gain\n" + ulema(5), 40),
       ], left=("root", "personality_content"), theme="learning", bg="garden", trigger="is_landed = yes\n")


ROLL = ((1, 100), (2, 80), (3, 100), (5, 120), (6, 150), (7, 150), (20, 150), (21, 60), (22, 100), (40, 120), (41, 80), (42, 80), (43, 80))


def main():
    events()
    S.modifiers("common/modifiers/oumma_ways_modifiers.txt", (
        ("oumma_ways_resentful_modifier", "social_negative", "popular_opinion_add = -10\nall_tax_mult = -0.05", "Étriers de bois", "Wooden Stirrups", "On obéit, et l'on compte les jours.", "They obey, and count the days."),
        ("oumma_ways_at_ease_modifier", "social_positive", "popular_opinion_add = 10\nprosperity_growth_factor = 0.1", "Voisins tranquilles", "Neighbors at Ease", "Personne ne demande à personne la couleur de sa ceinture.", "Nobody asks anybody about the color of a belt."),
        ("oumma_ways_family_waqf_modifier", "stewardship_positive", "monthly_income = 0.3\nshort_reign_duration_mult = -0.1", "Un waqf bien rédigé", "A Well-Worded Waqf", "Tout pour les pauvres, après vous.", "Everything for the poor, after you."),
        ("oumma_ways_hospital_modifier", "health_positive", "prosperity_growth_factor = 0.2\npopular_opinion_add = 10", "Hôpital du mouton du Nord", "Hospital of the Northern Mutton", "L'air y est bon. Cela a été démontré.", "The air is good there. It has been proven."),
        ("oumma_ways_poor_hospital_modifier", "health_positive", "prosperity_growth_factor = 0.05\npopular_opinion_add = 3", "Hôpital du cousin", "The Cousin's Hospital", "Près des tanneries. La viande n'y avait pas tenu une journée.", "Near the tanneries. The meat had not lasted a day there."),
        ("oumma_ways_credit_modifier", "stewardship_positive", "all_tax_mult = 0.05\nprosperity_growth_factor = 0.05", "Lettres de crédit", "Letters of Credit", "Des fortunes voyagent dans la doublure des manteaux.", "Fortunes travel in the linings of coats."),
        ("oumma_ways_open_road_modifier", "stewardship_positive", "prosperity_growth_factor = 0.2", "Un seul péage", "A Single Toll", "La ficelle n'a plus qu'un nœud.", "There is only one knot left in the string."),
        ("oumma_ways_tolls_modifier", "stewardship_negative", "all_tax_mult = 0.1\nprosperity_growth_factor = -0.15", "Onze péages bien tenus", "Eleven Well-Kept Tolls", "Une administration irréprochable, une chèvre, et de moins en moins de marchands.", "An impeccable administration, a goat, and fewer and fewer merchants."),
    ))
    S.put("common/on_action/oumma_ways_on_actions.txt", "\n" + block("yearly_global_pulse", "on_actions = { oumma_ways_arrival }\n") + "\n"
          + "# Un évènement au plus tous les deux ans par joueur, et un souverain IA par an dans le monde.\n"
          + block("oumma_ways_arrival", block("effect", """every_player = {
	limit = {
		is_landed = yes
		oumma_is_muslim_trigger = yes
		NOT = { has_variable = oumma_ways_recent }
		oumma_story_room_trigger = yes
	}
	random = {
		chance = 55
		set_variable = { name = oumma_ways_recent value = yes years = 2 }
		trigger_event = { on_action = oumma_ways_events days = { 5 330 } }
	}
}
random_independent_ruler = {
	limit = {
		is_ai = yes
		highest_held_title_tier >= tier_duchy
		oumma_is_muslim_trigger = yes
	}
	trigger_event = { on_action = oumma_ways_events days = { 5 330 } }
}
""")) + "\n" + pool("oumma_ways_events", (100, "0"), *((w, f"oumma_ways.{n:04d}") for n, w in ROLL)))
    # Le même embarras ne revient pas avant longtemps.
    S.events = [e.replace("\ttype = character_event\n", "\ttype = character_event\n\tcooldown = { years = 15 }\n", 1)
                if int(e.split(".")[1][:4]) in dict(ROLL) else e for e in S.events]
    S.write_events("events/oumma_ways_events.txt")
    write_loc(S.L, NS)
    print("affaires du pays écrites :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
