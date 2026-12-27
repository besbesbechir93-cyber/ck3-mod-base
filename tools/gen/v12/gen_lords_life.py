"""La vie d'une province (0.16.0) : évènements des comtes et ducs musulmans, dans le Dar et hors du Dar.

Presque tous ont une suite : ce que l'on décide revient un an ou dix ans plus tard. Joueurs seulement, un tirage par an :
aucun calcul pour les souverains de l'IA (E-121).

    python3 tools/gen/v12/gen_lords_life.py
"""
from story_lib import Story, can_pay, mods_file, opt, pay, pool, stress, write_loc

NS = "oumma_life"
S = Story(NS, "gen_lords_life.py", {})
LORD = "is_available_adult = yes\noumma_goal_lord_trigger = yes\n"
DAR = "top_liege = { has_title = title:h_dar_al_islam }\n"
POOL = []


def cap(eff):
    return f"capital_county = {{ {eff} }}\n"


LOVE = lambda n: cap(f"add_popular_opinion = {n}")                       # noqa: E731
GROW = lambda n: cap(f"change_prosperity_progress_with_overflow = {n}")  # noqa: E731
HOLD = lambda n: cap(f"change_county_control = {n}")                     # noqa: E731


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def county(k, y):
    return f"capital_county = {{ add_county_modifier = {{ modifier = {k} years = {y} }} }}\n"


def liege(mod, n):
    return f"liege ?= {{ add_opinion = {{ target = root modifier = {mod}_opinion opinion = {n} }} }}\n"


def after(n, lo, hi):
    """La suite, plus tard."""
    return "hidden_effect = { trigger_event = { id = " + f"{NS}.{n:04d} days = {{ {lo} {hi} }}" + " } }\n"


def person(role, age, trait, fem=0, employer="root"):
    return ("hidden_effect = {\n\tsave_scope_as = lord\n\tcreate_character = {\n"
            f"\t\temployer = {employer}\n\t\tgender_female_chance = {fem}\n\t\tage = {age}\n\t\tfaith = root.faith\n\t\trite = root.rite\n\t\tculture = root.capital_county.culture\n"
            f"\t\tdynasty = none\n\t\ttrait = {trait}\n\t\trandom_traits = yes\n\t\tsave_scope_as = {role}\n\t}}\n}}\n")


def first(n, title, desc, options, weight=100, trigger="", immediate="", **kw):
    """Un début : tiré une fois par vie au plus."""
    f = f"oumma_life_seen_{n}"
    POOL.append((weight, f"{NS}.{n:04d}"))
    S.ev(n, title, desc, options, trigger=LORD + f"NOT = {{ has_character_flag = {f} }}\n" + trigger,
         immediate=f"add_character_flag = {{ flag = {f} years = 40 }}\n" + immediate, **kw)


def then(n, title, desc, options, trigger="", **kw):
    S.ev(n, title, desc, options, trigger=LORD + trigger, **kw)


MODS = (
    ("oumma_life_school_modifier", "learning_positive", "popular_opinion_add = 5\nprosperity_growth_factor = 0.05", "L'école du puits", "The School by the Well", "Vingt enfants, une planche chacun, et un maître qui ronfle.", "Twenty children, a slate each, and a teacher who snores."),
    ("oumma_life_captain_modifier", "martial_positive", "knight_limit = 1\nmonthly_prestige = 0.2", "Un ancien voleur", "A Former Thief", "Il connaît tous les chemins. On ne lui demande plus comment.", "He knows every path. Nobody asks how any more."),
    ("oumma_life_qibla_modifier", "piety_positive", "monthly_piety = 0.4", "Un mur redressé", "A Wall Set Straight", "Six pas vers le sud, et la conscience tranquille.", "Six paces to the south, and a clear conscience."),
    ("oumma_life_crooked_modifier", "piety_mixed", "popular_opinion_add = 5", "Le mur des anciens", "The Elders' Wall", "Il est de travers depuis deux siècles, et leurs prières sont arrivées.", "It has been askew for two centuries, and their prayers have arrived."),
    ("oumma_life_locust_modifier", "county_modifier_prosperity_negative", "prosperity_growth_factor = -0.3", "Après les criquets", "After the Locusts", "Il reste les tiges.", "The stalks are left."),
    ("oumma_life_mare_modifier", "horse_positive", "prowess = 2\nmonthly_prestige = 0.2", "La fille du vent", "Daughter of the Wind", "On connaît sa mère, la mère de sa mère, et ainsi jusqu'à Salomon.", "Her dam is known, and her dam's dam, and so on back to Solomon."),
    ("oumma_life_office_modifier", "administrative_positive", "monthly_income_mult = 0.05\nliege_opinion = 5", "Un nom dans les bureaux", "A Name in the Offices", "Votre courrier est lu le jour même.", "Your letters are read the same day."),
)


def events():
    first(1, ("Le puits du milieu", "The Well in Between"),
          ("Deux villages, un puits, et une planche qui sépare l'eau en deux depuis plus longtemps que les villages n'ont de nom. Ce matin la planche est cassée. Chacun accuse l'autre ; les vieux pleurent la planche comme une parente. Ils ont apporté les morceaux.",
           "Two villages, one well, and a plank that has split the water in two for longer than the villages have had names. This morning the plank is broken. Each accuses the other; the old people mourn the plank as they would a relative. They have brought the pieces."),
          [
              opt("Deux parts égales, et une planche neuve.", "Two equal shares, and a new plank.", HOLD(5) + after(2, 500, 900) + stress(just="-minor"), 50),
              opt("Plus d'eau à celui qui a le plus d'enfants.", "More water to the one with more children.", LOVE(5) + after(3, 400, 800) + stress(compassionate="-minor"), 40),
              opt("Creuser un second puits.", "Dig a second well.", pay("minor") + GROW(20) + LOVE(10), 40, "", can_pay("minor")),
          ], theme="stewardship", bg="farmland", left=("root", "thinking"))
    then(2, ("La planche neuve", "The New Plank"),
         ("La planche tient. Les villages aussi, à peu près. Mais l'eau a baissé, et la moitié de peu, c'est très peu. Celui d'en haut, qui a des citernes, ne dit rien. Celui d'en bas a envoyé une femme avec une jarre vide. Elle l'a posée devant moi et s'en est allée sans la reprendre.",
          "The plank holds. So do the villages, more or less. But the water has dropped, and half of little is very little. The upper village, which has cisterns, says nothing. The lower one sent a woman with an empty jar. She set it down in front of me and left without taking it back."),
         [
             opt("Ouvrir les citernes d'en haut.", "Open the upper cisterns.", LOVE(5) + HOLD(-5) + stress(compassionate="-minor", just="minor"), 45),
             opt("Remplir la jarre, et le puits d'après.", "Fill the jar, and dig the next well.", pay("minor") + GROW(25) + LOVE(10), 45, "", can_pay("minor")),
             opt("La règle est la règle.", "The rule is the rule.", HOLD(10) + LOVE(-10) + stress(compassionate="medium"), 20),
         ], theme="stewardship", bg="bp1_courtyard_mena", left=("root", "worry"))
    then(3, ("Les enfants comptés", "Counting Children"),
         ("On ne m'avait jamais dit que ce village avait autant d'enfants. C'est qu'il ne les a pas : il les emprunte. Des cousins, des neveux, quelques-uns du village d'en face, attirés par des beignets, et que l'on aligne quand mon scribe arrive. L'un d'eux a été compté trois fois. Il a demandé trois beignets.",
          "Nobody had ever told me this village had so many children. The fact is that it does not: it borrows them. Cousins, nephews, a few from the village across the way, lured with fritters, and lined up when my scribe arrives. One of them was counted three times. He asked for three fritters."),
         [
             opt("Lui donner ses trois beignets, et refaire le partage.", "Give him his three fritters, and share the water again.", "add_stress = medium_stress_loss\n" + HOLD(5), 55),
             opt("Leur construire une école, puisqu'ils ont tant d'enfants.", "Build them a school, since they have so many children.", pay("minor") + county("oumma_life_school_modifier", 30) + "add_prestige = minor_prestige_gain\n", 50, "", can_pay("minor")),
             opt("Une amende par enfant imaginaire.", "A fine for every imaginary child.", "add_gold = minor_gold_value\n" + LOVE(-10), 25),
         ], theme="stewardship", bg="farmland", left=("root", "laugh"))

    first(10, ("Le bandit fatigué", "The Tired Bandit"),
          ("Il s'est présenté à la porte, a donné son nom, et mes gardes ont reculé d'un pas. On le cherche depuis onze ans. Il a pillé deux de mes percepteurs, jamais un paysan, et son dos ne supporte plus de dormir dehors. Il propose de travailler pour moi. Il précise que l'alternative l'intéresse moins.",
           "He came to the gate, gave his name, and my guards took a step back. He has been wanted for eleven years. He has robbed two of my tax collectors, never a peasant, and his back can no longer stand sleeping outdoors. He offers to work for me. He adds that the alternative interests him less."),
          [
              opt("Vous garderez la route que vous voliez.", "You will guard the road you used to rob.", cmod("oumma_life_captain_modifier", 10) + HOLD(10) + after(11, 700, 1300) + stress(just="medium", trusting="-minor"), 50),
              opt("La justice a un avis, elle aussi.", "The law has an opinion too.", "add_dread = medium_dread_gain\n" + HOLD(5) + LOVE(-10) + "scope:bandit = { death = { death_reason = death_execution killer = root } }\n" + stress(just="-minor", compassionate="medium"), 35),
              opt("Je n'ai rien vu. Bonne route.", "I saw nothing. Safe travels.", LOVE(5) + "scope:bandit = { move_to_pool = yes }\n", 30),
          ], theme="martial", bg="courtyard", right=("scope:bandit", "personality_cynical"), left=("root", "interested"), immediate=person("bandit", 44, "education_martial_3"))
    then(11, ("L'ancien métier", "The Old Trade"),
         ("La route est sûre. Elle l'est même un peu trop : il connaît chaque voleur par son prénom, et chacun lui doit quelque chose. On vient de m'apprendre qu'il en laisse passer un, un seul, toujours le même, un gamin maigre. Interrogé, [bandit.GetFirstName] a regardé ses bottes. C'est son fils. Il ne le lui a pas encore dit.",
          "The road is safe. It is even a little too safe: he knows every thief by first name, and each owes him something. I have just learned that he lets one through, only one, always the same, a skinny boy. When asked, [bandit.GetFirstName] looked at his boots. The boy is his son. He has not told him yet."),
         [
             opt("Amenez-le ici. Nous avons besoin de quelqu'un pour les chevaux.", "Bring him here. We need someone for the horses.", cmod("oumma_life_captain_modifier", 25) + "add_stress = minor_stress_loss\n" + stress(compassionate="-medium"), 60),
             opt("La même loi pour tous, capitaine.", "The same law for all, captain.", HOLD(10) + "remove_character_modifier = oumma_life_captain_modifier\nscope:bandit = { move_to_pool = yes }\n" + stress(just="-medium"), 30),
             opt("Dites-le-lui, d'abord. Le reste peut attendre.", "Tell him, first. The rest can wait.", LOVE(5) + "add_piety = minor_piety_gain\n", 45),
         ], theme="family", bg="bp1_courtyard_mena", right=("scope:bandit", "shame"), left=("root", "personality_compassionate"), trigger="scope:bandit ?= { is_alive = yes }\nhas_character_modifier = oumma_life_captain_modifier")

    first(20, ("Six pas vers le sud", "Six Paces South"),
          ("Un jeune astronome, de passage, a prié dans notre mosquée, puis il a demandé une corde, un piquet et du soleil. Le mur de la prière est de travers. Pas de beaucoup. Assez pour que, depuis deux siècles, toute la ville salue avec ferveur un point situé quelque part en Abyssinie. L'imam me demande de faire taire l'astronome. Il ne dit pas qu'il a tort.",
           "A young astronomer, passing through, prayed in our mosque, then asked for a rope, a stake and some sunshine. The prayer wall is askew. Not by much. Enough that, for two centuries, the whole town has been fervently bowing toward a point somewhere in Abyssinia. The imam asks me to silence the astronomer. He does not say the man is wrong."),
          [
              opt("Abattre le mur, et le refaire droit.", "Take down the wall, and rebuild it straight.", pay("medium") + cmod("oumma_life_qibla_modifier", 30) + LOVE(-10) + "add_piety = medium_piety_gain\n" + after(21, 400, 700), 40, "", can_pay("medium")),
              opt("Laisser le mur, et tourner les tapis.", "Leave the wall, and turn the carpets.", "add_piety = minor_piety_gain\n" + LOVE(5) + stress(zealous="minor"), 50),
              opt("Nos anciens ont prié ainsi. Dieu avait compris.", "Our elders prayed this way. God understood.", county("oumma_life_crooked_modifier", 30) + stress(zealous="medium", cynical="-minor"), 40),
          ], theme="faith", bg="temple_mosque", left=("root", "disbelief"))
    then(21, ("Sous le mur", "Beneath the Wall"),
         ("En ouvrant les fondations, les maçons ont trouvé une dalle, et sous la dalle un petit coffre. Dedans, un plan de la mosquée, daté, où quelqu'un avait déjà tracé la bonne direction. Et une note : « Le gouverneur dit que l'on ne déplacera pas la maison de son beau-frère. »",
          "On opening the foundations, the masons found a slab, and under the slab a small chest. In it, a plan of the mosque, dated, on which someone had already drawn the right direction. And a note: \"The governor says that his brother-in-law's house will not be moved.\""),
         [
             opt("Encadrer la note, à l'entrée.", "Frame the note, at the entrance.", "add_prestige = medium_prestige_gain\n" + LOVE(15), 55),
             opt("Remettre la dalle, avec une note de ma main.", "Put back the slab, with a note of my own.", "add_stress = medium_stress_loss\nadd_piety = minor_piety_gain\n", 50),
         ], theme="learning", bg="temple_mosque", left=("root", "reading"))

    first(30, ("Le papier du défunt", "The Dead Man's Paper"),
          ("Le marchand est très embarrassé. Il a dans sa manche une lettre de change, signée par la personne qui tenait cette terre avant moi : une somme considérable, « à payer à vue ». Il a attendu la fin du deuil. Il a attendu, en fait, quatre ans, parce que chaque fois qu'il venait, on lui offrait à dîner et il n'osait pas.",
           "The merchant is most embarrassed. In his sleeve he has a bill of exchange, signed by the one who held this land before me: a considerable sum, \"payable on sight.\" He waited for the mourning to end. He waited, in fact, four years, because each time he came he was given dinner and did not dare."),
          [
              opt("Payer. Et l'inviter à dîner.", "Pay. And invite him to dinner.", pay("medium") + "add_prestige = medium_prestige_gain\n" + after(31, 900, 1600) + stress(honest="-medium", greedy="medium"), 45, "", can_pay("medium")),
              opt("Payer un tiers par an.", "Pay a third each year.", "remove_short_term_gold = minor_gold_value\n" + after(31, 1100, 1800), 45),
              opt("Cette signature ne ressemble à rien.", "That signature looks like nothing I know.", "add_prestige = medium_prestige_loss\n" + stress(honest="major", deceitful="-minor"), 15),
          ], theme="stewardship", bg="study", left=("root", "reading"))
    then(31, ("Le marchand se souvient", "The Merchant Remembers"),
         ("Il est revenu, un peu plus rond, un peu plus à l'aise. Cette fois il est resté dîner sans trembler. Au dessert, il a glissé que le prix du blé allait doubler à l'automne, qu'il en avait trois greniers, et qu'il se sentirait mieux si l'un d'eux était à moi, au prix d'aujourd'hui.",
          "He came back, a little rounder, a little more at ease. This time he stayed for dinner without trembling. Over dessert he let slip that the price of wheat would double by autumn, that he had three granaries of it, and that he would feel better if one of them were mine, at today's price."),
         [
             opt("Le revendre à l'automne.", "Sell it again in the autumn.", "add_gold = major_gold_value\n" + stress(greedy="-medium", compassionate="minor"), 45),
             opt("Le distribuer à l'automne.", "Give it out in the autumn.", LOVE(20) + "add_piety = medium_piety_gain\n" + stress(generous="-medium", compassionate="-medium"), 45),
         ], theme="friendly", bg="feast", left=("root", "eating"))

    first(40, ("Un nuage bas", "A Low Cloud"),
          ("Il est venu de l'est, brun, bas, avec un bruit de pluie sèche. Les vieux ont compris avant les jeunes et sont allés chercher des casseroles. Je n'avais jamais vu des hommes battre du cuivre en pleurant. Les criquets se sont posés sur le blé, sur les murs, sur mon bras. Ils ne sont pas pressés. Il y en a pour trois jours.",
           "It came from the east, brown, low, with a sound like dry rain. The old understood before the young and went to fetch pots. I had never seen men beat copper and weep. The locusts settled on the wheat, on the walls, on my arm. They are in no hurry. It will take them three days."),
          [
              opt("Ouvrir mes greniers.", "Open my granaries.", pay("medium") + LOVE(25) + county("oumma_life_locust_modifier", 3) + after(41, 700, 1000) + stress(compassionate="-medium"), 45, "", can_pay("medium")),
              opt("Payer au boisseau chaque criquet rapporté. Mort.", "Pay by the bushel for every locust brought in. Dead.", "remove_short_term_gold = minor_gold_value\n" + LOVE(10) + county("oumma_life_locust_modifier", 2) + after(41, 700, 1000), 50),
              opt("Prier, et fermer les fenêtres.", "Pray, and close the windows.", "add_piety = minor_piety_gain\n" + LOVE(-10) + county("oumma_life_locust_modifier", 5) + HOLD(-5), 25),
          ], theme="disaster", bg="farmland", left=("root", "shock"))
    then(41, ("L'année d'après", "The Year After"),
         ("Le blé est revenu, plus dru qu'avant ; il paraît que cela arrive. À la fête, une petite fille m'a offert une boîte percée de trous. Dedans, un criquet, sur une feuille de salade. Elle l'a gardé un an et demi. Elle dit que celui-là n'avait rien mangé, qu'elle l'avait bien regardé, et qu'il fallait que quelqu'un le sache.",
          "The wheat came back, thicker than before; they say this happens. At the feast a little girl gave me a box pierced with holes. Inside, a locust, on a lettuce leaf. She had kept it for a year and a half. She says that this one had not eaten anything, that she had watched it closely, and that someone ought to know."),
         [
             opt("Le gracier, publiquement.", "Pardon it, publicly.", "add_stress = major_stress_loss\n" + LOVE(10), 60),
             opt("Lui demander ce qu'elle voudrait comme animal, à la place.", "Ask what animal she would like instead.", "remove_short_term_gold = minor_gold_value\nadd_stress = medium_stress_loss\n" + LOVE(10) + stress(generous="-minor"), 45),
         ], theme="friendly", bg="farmland", left=("root", "laugh"))

    first(50, ("La jument de quelqu'un", "Someone's Mare"),
          ("Elle était dans mon écurie au réveil : grise, sèche, des yeux de dame. Pas de selle, pas de marque. Le palefrenier est tombé à genoux. Il dit qu'une bête pareille a un nom, une généalogie et une tribu qui la cherche, et que si nous ne la rendons pas, nous aurons les trois devant la porte.",
           "She was in my stable when I woke: gray, lean, with the eyes of a lady. No saddle, no brand. The groom fell to his knees. He says an animal like this has a name, a pedigree and a tribe looking for her, and that if we do not return her, we will have all three at our gate."),
          [
              opt("Envoyer des cavaliers dire qu'elle est ici, et bien nourrie.", "Send riders to say that she is here, and well fed.", after(51, 40, 90) + "add_prestige = minor_prestige_gain\n" + stress(honest="-minor"), 55),
              opt("La monter. Une fois.", "Ride her. Once.", S.duel(50, "b", "prowess", "decent_skill_rating",
                  ("Il n'y a pas de mot. Il y a l'avant et l'après.", "There is no word for it. There is before, and after.", "add_stress = major_stress_loss\n" + after(51, 40, 90)), ("Elle vous a déposé dans un fossé, avec soin", "She deposited you in a ditch, with care", "add_stress = minor_stress_gain\n" + after(51, 40, 90))), 45),
              opt("Quelle jument ?", "What mare?", cmod("oumma_life_mare_modifier", 12) + after(52, 60, 150) + stress(honest="medium", greedy="-medium"), 25),
          ], theme="hunting", bg="courtyard", left=("root", "admiration"))
    then(51, ("Celui qui venait la chercher", "The One Who Came for Her"),
         ("C'est un garçon. Il a marché dix jours. Il n'a pas couru vers elle : il a posé son sac, il a sifflé deux notes, et elle a traversé la cour. Ils sont restés front contre front un assez long moment. Mes gardes regardaient ailleurs, comme on fait devant les gens qui prient.",
          "It is a boy. He walked for ten days. He did not run to her: he put down his bag, whistled two notes, and she crossed the courtyard. They stood forehead to forehead for quite some time. My guards looked elsewhere, as one does before people at prayer."),
         [
             opt("Lui donner une selle, et de l'eau pour deux.", "Give him a saddle, and water for two.", "add_piety = minor_piety_gain\nadd_prestige = medium_prestige_gain\n" + after(53, 1500, 2600), 60),
             opt("Demander, si elle a un jour une fille...", "Ask whether, should she ever have a daughter...", S.duel(51, "b", "diplomacy", "decent_skill_rating",
                 ("Il promet, la main sur l'encolure", "He promises, a hand on her neck", after(53, 1500, 2600)), ("« Elle décidera », dit-il", "\"She will decide,\" he says", "add_stress = minor_stress_loss\n")), 45),
         ], theme="friendly", bg="courtyard", left=("root", "personality_content"))
    then(52, ("La tribu, la généalogie et le nom", "The Tribe, the Pedigree and the Name"),
         ("Ils sont une centaine, à cheval, devant la porte. Ils ne crient pas. Un vieillard récite la lignée de la jument, mère après mère, d'une voix égale, et il en est à la trente et unième quand mon palefrenier se met à pleurer. J'ai compris qu'il réciterait jusqu'à ce que j'ouvre.",
          "There are about a hundred of them, on horseback, before the gate. They do not shout. An old man is reciting the mare's line, dam after dam, in an even voice, and he has reached the thirty-first when my groom begins to weep. I understand that he will go on reciting until I open."),
         [
             opt("Ouvrir. La rendre moi-même, à pied.", "Open. Return her myself, on foot.", "remove_character_modifier = oumma_life_mare_modifier\nadd_prestige = medium_prestige_loss\nadd_piety = medium_piety_gain\n" + stress(arrogant="medium", humble="-minor"), 60),
             opt("Fermer aussi les fenêtres.", "Close the windows too.", HOLD(-15) + LOVE(-10) + "add_prestige = medium_prestige_loss\n" + stress(stubborn="-medium"), 20),
             opt("En offrir dix fois le prix.", "Offer ten times her price.", pay("medium") + HOLD(-5) + stress(greedy="medium"), 35, "", can_pay("medium")),
         ], theme="martial", bg="ep3_city_gate", left=("root", "shame"), trigger="has_character_modifier = oumma_life_mare_modifier")
    then(53, ("Une pouliche", "A Filly"),
         ("Un homme jeune attend dans la cour, et il m'a fallu un moment pour retrouver le garçon dans son visage. Il tient par une corde de laine une petite chose grise, toute en pattes, qui essaie de manger le puits. « Elle a décidé », dit-il.",
          "A young man is waiting in the courtyard, and it took me a moment to find the boy in his face. On a woolen cord he holds a small gray thing, all legs, which is trying to eat the well. \"She has decided,\" he says."),
         [
             opt("Rester là à la regarder manger le puits.", "Stand there and watch her eat the well.", cmod("oumma_life_mare_modifier", 25) + "add_stress = major_stress_loss\n", 60),
         ], theme="friendly", bg="courtyard", left=("root", "admiration"))

    first(60, ("La toiture de l'église", "The Church Roof"),
          ("Les chrétiens de la ville demandent à réparer leur toit avant l'hiver. Rien de plus : une poutre, des tuiles. Un juriste zélé m'explique que réparer est permis, que bâtir ne l'est pas, et qu'une poutre neuve est presque un bâtiment. L'évêque, très vieux, est venu avec la poutre pourrie sur l'épaule, pour que je juge.",
           "The Christians of the town ask to repair their roof before winter. Nothing more: a beam, some tiles. A zealous jurist explains to me that repairing is allowed, that building is not, and that a new beam is almost a building. The bishop, very old, came with the rotten beam on his shoulder, so that I might judge."),
          [
              opt("Une poutre est une poutre. Et asseyez-vous, monseigneur.", "A beam is a beam. And do sit down, Your Grace.", LOVE(5) + "add_prestige = minor_prestige_gain\n" + after(61, 500, 1100) + stress(zealous="medium", compassionate="-minor"), 55),
              opt("Qu'ils utilisent du vieux bois.", "Let them use old wood.", "add_piety = minor_piety_gain\n" + after(61, 500, 1100) + stress(cynical="-minor"), 40),
              opt("Le toit restera comme il est.", "The roof will stay as it is.", "add_piety = medium_piety_gain\n" + LOVE(-10) + stress(compassionate="medium", zealous="-minor"), 20, "ai_value_modifier = { ai_zeal = 0.4 }"),
          ], theme="faith", bg="courtyard", left=("root", "thinking"), trigger="")
    then(61, ("Sous le toit", "Under the Roof"),
         ("L'orage a duré deux nuits. La rivière est montée dans la ville basse. À l'aube, j'ai trouvé la moitié du quartier, tapis roulés sur la tête, au sec dans la seule grande salle qui ne fuyait pas. Le juriste zélé était au fond, avec ses livres et ses six enfants, sous la poutre. Il a croisé mon regard et l'a soutenu, ce qui demande un certain courage.",
          "The storm lasted two nights. The river rose into the lower town. At dawn I found half the quarter, rolled carpets on their heads, dry in the only large hall that did not leak. The zealous jurist was at the back, with his books and his six children, under the beam. He caught my eye and held it, which takes a certain courage."),
         [
             opt("Ne rien dire. Jamais.", "Say nothing. Ever.", "add_prestige = minor_prestige_gain\n" + LOVE(10) + "add_stress = minor_stress_loss\n", 50),
             opt("Demander au juriste ce que dit la loi des poutres.", "Ask the jurist what the law says about beams.", "add_stress = medium_stress_loss\n" + stress(forgiving="minor"), 45),
             opt("De la soupe, d'abord.", "Soup, first.", "remove_short_term_gold = minor_gold_value\n" + LOVE(20) + stress(generous="-minor"), 50),
         ], theme="faith", bg="temple_generic", left=("root", "personality_content"))

    first(70, ("L'enfant trouvé", "The Foundling"),
          ("On l'a laissée devant la mosquée, dans un panier à olives, avec un morceau de pain pour plus tard. La loi est claire : l'enfant trouvé est libre, et la dépense revient au trésor, c'est-à-dire à moi. Le comptable demande à quel chapitre inscrire une petite fille. Elle, pour l'instant, a inscrit son poing dans les franges de mon manteau.",
           "She was left outside the mosque, in an olive basket, with a piece of bread for later. The law is clear: a foundling is free, and the expense falls to the treasury, that is, to me. The accountant asks under which heading to enter a small girl. She, for the moment, has entered her fist into the fringe of my cloak."),
          [
              opt("Sous « maison ». Elle reste.", "Under \"household.\" She stays.", "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n" + after(71, 2600, 3300) + stress(compassionate="-medium", callous="minor"), 55),
              opt("La confier à une bonne famille, avec une rente.", "Entrust her to a good family, with an allowance.", "remove_short_term_gold = minor_gold_value\n" + LOVE(10), 50),
              opt("Trouver la mère. Sans la punir.", "Find the mother. Without punishing her.", S.duel(70, "c", "intrigue", "decent_skill_rating",
                  ("Une veuve, deux rues plus loin. Elle n'avait plus de lait.", "A widow, two streets away. She had no milk left.", LOVE(15) + "add_piety = medium_piety_gain\n"), ("Personne ne sait rien. Tout le monde sait.", "Nobody knows anything. Everybody knows.", after(71, 2600, 3300))), 40),
          ], theme="family", bg="bp1_courtyard_mena", left=("root", "interested"))
    then(71, ("La petite du panier", "The Girl from the Basket"),
         ("Elle a huit ans et corrige mes comptables. C'est arrivé comme cela : elle s'asseyait sous la table, elle écoutait, et un jour une voix, sous la table, a dit « non, cent quarante ». C'était cent quarante. Le plus vieux des comptables voudrait la prendre comme élève. Le plus jeune voudrait qu'on change de table.",
          "She is eight and corrects my accountants. It happened like this: she used to sit under the table, listening, and one day a voice from under the table said \"no, a hundred and forty.\" It was a hundred and forty. The oldest of the accountants would like to take her as a pupil. The youngest would like a different table."),
         [
             opt("Qu'on lui donne une chaise.", "Give her a chair.", cmod("oumma_life_office_modifier", 25) + "add_stress = medium_stress_loss\n" + person("foundling", 8, "intellect_good_2", 100), 60),
             opt("Et une maison à elle, plus tard, avec une porte qui ferme.", "And a house of her own, later, with a door that locks.", "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n" + LOVE(5), 45),
         ], theme="family", bg="study", left=("root", "laugh"))

    # Servir quelqu'un ------------------------------------------------------------------
    LG = "liege = { save_scope_as = liege }\n"
    first(80, ("Trois cents mules", "Three Hundred Mules"),
          ("L'ordre de réquisition est daté d'hier et demande trois cents mules pour avant-hier. Il n'est pas question de paiement ; le scribe s'en excuse, dans la marge, en tout petit. C'est la saison des labours. Il y a trois cent douze mules dans tout le comté, et j'en connais plusieurs.",
           "The requisition order is dated yesterday and calls for three hundred mules by the day before. There is no mention of payment; the scribe apologizes for this, in the margin, in very small letters. It is plowing season. There are three hundred and twelve mules in the whole county, and I know several of them."),
          [
              opt("Trois cents mules. La guerre d'abord.", "Three hundred mules. War comes first.", liege("grateful", 30) + LOVE(-15) + GROW(-20) + after(81, 300, 500), 40),
              opt("Cent mules, et de l'or pour les autres.", "A hundred mules, and gold for the rest.", pay("minor") + liege("pleased", 15) + LOVE(-5), 50, "", can_pay("minor")),
              opt("Répondre que les mules sont en pèlerinage.", "Reply that the mules are on pilgrimage.", liege("annoyed", -15) + LOVE(10) + "add_stress = minor_stress_loss\n" + stress(honest="minor"), 30),
          ], theme="stewardship", bg="farmland", left=("root", "disbelief"), trigger="oumma_goal_has_liege_trigger = yes\n", immediate=LG)
    then(81, ("Celles qui sont revenues", "The Ones That Came Back"),
         ("Cent quarante mules ont passé la porte ce matin, maigres, avec des cicatrices de sangle. Et derrière, à pied, un paysan que je croyais mort : il avait suivi les siennes. Il en ramène deux sur trois. Il voudrait savoir si quelqu'un peut lui dire à quoi cela a servi, pour raconter à la troisième, dit-il, quand il passera par là-bas.",
          "A hundred and forty mules came through the gate this morning, thin, with girth scars. And behind them, on foot, a peasant I had thought dead: he had followed his. He is bringing back two out of three. He would like to know whether someone can tell him what it was for, so he can tell the third one, he says, when he passes that way."),
         [
             opt("Lui en donner une des miennes.", "Give him one of mine.", LOVE(15) + "remove_short_term_gold = minor_gold_value\n" + stress(generous="-medium"), 55),
             opt("Transmettre la question à qui de droit.", "Pass the question on to the proper quarters.", liege("annoyed", -10) + LOVE(10) + "add_prestige = minor_prestige_gain\n", 40),
             opt("Lui dire que nous avons gagné.", "Tell him that we won.", "add_stress = minor_stress_gain\n" + LOVE(5), 35),
         ], theme="war", bg="ep3_city_gate", left=("root", "sadness"))

    first(82, ("L'homme du Diwan", "The Man from the Diwan"),
          ("Le Dar m'envoie un contrôleur. Vingt-cinq ans, un diplôme encore raide, une écritoire neuve. Il a appris par cœur la superficie de mon comté et ne l'avait jamais imaginé en pente. Il doit vérifier mes terres, mes juges et mes routes en neuf jours. Le premier, il a perdu une sandale dans un canal.",
           "The Dar has sent me an inspector. Twenty-five years old, a diploma still stiff, a new writing case. He knows by heart the area of my county and had never pictured it sloping. He is to verify my lands, my judges and my roads in nine days. On the first, he lost a sandal in a channel."),
          [
              opt("Tout lui montrer, y compris ce qui ne marche pas.", "Show him everything, including what does not work.", liege("respect", 15) + HOLD(5) + after(83, 900, 1700) + stress(honest="-minor"), 55),
              opt("Lui montrer les beaux villages. Lentement.", "Show him the pretty villages. Slowly.", S.duel(82, "b", "stewardship", "decent_skill_rating",
                  ("Son rapport est un poème", "His report is a poem", liege("pleased", 20)), ("Il a compté deux fois le même troupeau, et s'en est aperçu", "He counted the same flock twice, and noticed", liege("disappointed", -15) + HOLD(-5))), 40),
              opt("Lui prêter des sandales, et corriger ses brouillons le soir.", "Lend him sandals, and correct his drafts in the evening.", "add_stress = minor_stress_gain\n" + after(83, 900, 1700) + stress(compassionate="-minor", impatient="medium"), 45),
          ], weight=300, theme="stewardship", bg="study", left=("root", "eyeroll"), right=("scope:inspector", "writing"), trigger=DAR + "is_independent_ruler = no\n", immediate=LG + person("inspector", 25, "education_learning_3"))
    then(83, ("L'homme du Diwan a grandi", "The Man from the Diwan Grows Up"),
         ("La lettre porte un sceau important et commence par : « Vous ne vous souvenez sans doute pas de moi, mais je porte encore vos sandales. » [inspector.GetFirstName|U] dirige à présent un bureau. On y décide des routes, des exemptions, de qui l'on contrôle et quand. Il demande ce qui manque chez moi. Il précise qu'il s'agit d'une question administrative.",
          "The letter bears an important seal and begins: \"No doubt you do not remember me, but I am still wearing your sandals.\" [inspector.GetFirstName|U] now runs an office. It decides on roads, on exemptions, on who gets inspected and when. He asks what my county lacks. He specifies that this is an administrative question."),
         [
             opt("Une route.", "A road.", "capital_county = { change_prosperity_level = 1 }\n", 50),
             opt("Une année sans impôt, pour les villages en pente.", "A year without tax, for the villages on the slope.", LOVE(25) + "add_prestige = minor_prestige_gain\n", 45),
             opt("Que l'on nous laisse tranquilles, de temps en temps.", "To be left in peace, now and then.", cmod("oumma_life_office_modifier", 25) + "add_stress = medium_stress_loss\n", 45),
         ], theme="diplomacy", bg="study", left=("root", "reading"), right=("scope:inspector", "personality_honorable"), trigger="scope:inspector ?= { is_alive = yes }")

    first(84, ("Deux noms au prêche", "Two Names in the Sermon"),
          ("Il y a plus d'un calife au monde, à présent, et cela devait bien arriver jusqu'ici. Un prédicateur itinérant a prononcé, vendredi, le nom de l'autre. Pas une erreur : il l'a répété. La moitié de l'assemblée a toussé, l'autre a regardé celle qui toussait. Il loge chez le teinturier et accepte volontiers de discuter.",
           "There is more than one caliph in the world now, and it was bound to reach us here. On Friday an itinerant preacher spoke the name of the other one. Not a mistake: he repeated it. Half the congregation coughed; the other half looked at who was coughing. He is lodging at the dyer's and is quite willing to talk."),
          [
              opt("En parler, justement. En public, avec notre cadi.", "Talk, then. In public, with our judge.", S.duel(84, "a", "learning", "medium_skill_rating",
                  ("Il s'incline, et reste pour les cours du soir", "He concedes, and stays for the evening classes", "add_piety = medium_piety_gain\n" + LOVE(5)), ("Il parle bien. Trop.", "He speaks well. Too well.", HOLD(-10) + "add_piety = minor_piety_loss\n")), 50),
              opt("Un âne, des provisions, et la frontière.", "A donkey, provisions, and the border.", HOLD(5) + liege("pleased", 10), 50),
              opt("L'écouter, un soir, sans témoin.", "Hear him out, one evening, without witnesses.", "add_stress = minor_stress_gain\nadd_piety = minor_piety_gain\n" + "add_gold = minor_gold_value\n" + liege("annoyed", -5) + stress(zealous="minor", cynical="-minor"), 25),
          ], theme="faith", bg="temple_mosque", left=("root", "worry"), trigger="oumma_goal_has_liege_trigger = yes\ncurrent_date >= 909.6.1\n", immediate=LG)

    first(90, ("Le terrain sans maître", "The Unclaimed Field"),
          ("Celui qui fait revivre une terre morte en devient le maître : tout le monde le sait. Un couple d'affranchis a passé six ans à dessaler un marais dont personne ne voulait. Il y pousse des grenades. Et voici que trois familles se sont souvenues, la même semaine, que ce marais leur appartenait depuis toujours.",
           "Whoever revives dead land becomes its owner: everyone knows that. A couple, freed slaves both, spent six years desalting a marsh nobody wanted. Pomegranates grow there now. And in the same week, three families have remembered that the marsh had always been theirs."),
          [
              opt("La terre est au couple. Avec un acte, et mon sceau.", "The land is the couple's. With a deed, and my seal.", LOVE(15) + GROW(15) + "add_piety = minor_piety_gain\n" + "every_vassal = { limit = { highest_held_title_tier = tier_barony } add_opinion = { target = root modifier = annoyed_opinion opinion = -5 } }\n" + stress(just="-medium"), 55),
              opt("Demander aux trois familles de m'apporter une grenade d'avant.", "Ask the three families to bring me a pomegranate from before.", LOVE(10) + "add_prestige = medium_prestige_gain\n", 50),
              opt("Diviser en quatre.", "Divide it in four.", HOLD(5) + LOVE(-10) + stress(just="medium"), 20),
          ], theme="stewardship", bg="farmland", left=("root", "personality_rational"))
    first(91, ("Le conteur du vendredi soir", "The Friday Night Storyteller"),
          ("Il arrive avec la nuit, il s'assied, et la place se remplit. Ce soir, c'est l'histoire d'un seigneur avare qui comptait ses dattes. Tout le monde riait beaucoup en évitant de me regarder. J'ai compté mes dattes hier. Devant quatre personnes.",
           "He arrives at nightfall, sits down, and the square fills up. Tonight it is the story of a miserly lord who counted his dates. Everyone was laughing a great deal and avoiding my eye. I counted my dates yesterday. In front of four people."),
          [
              opt("Lui lancer une datte. Puis tout le sac.", "Throw him a date. Then the whole bag.", "add_prestige = medium_prestige_gain\nadd_stress = minor_stress_loss\n" + LOVE(10) + stress(greedy="medium"), 55),
              opt("Lui raconter la fin, qu'il ne connaît pas.", "Tell him the ending, which he does not know.", S.duel(91, "b", "diplomacy", "decent_skill_rating",
                  ("La place réclame une autre histoire. La vôtre.", "The square calls for another story. Yours.", "add_prestige = major_prestige_gain\n"), ("Il la raconte mieux que vous", "He tells it better than you", "add_stress = minor_stress_gain\n")), 45),
              opt("Chercher lequel des quatre.", "Find out which of the four.", HOLD(5) + "add_dread = minor_dread_gain\n" + LOVE(-10) + stress(paranoid="-medium"), 15),
          ], theme="friendly", bg="market_east", left=("root", "disbelief"))
    first(92, ("Une nuit de comptes", "A Night of Accounts"),
          ("Le bureau est vide. J'ai refait l'addition trois fois : elle est juste. Les routes sont sûres, le blé est rentré, personne n'attend dehors. Je ne sais pas quoi faire de mes mains. Dans la pièce d'à côté, quelqu'un de ma maison rit à quelque chose que je n'ai pas entendu.",
           "The office is empty. I have done the sum three times: it is right. The roads are safe, the wheat is in, nobody is waiting outside. I do not know what to do with my hands. In the next room, someone of my household is laughing at something I did not hear."),
          [
              opt("Aller demander à quoi.", "Go and ask at what.", "add_stress = major_stress_loss\n", 60),
              opt("Refaire l'addition.", "Do the sum again.", "add_gold = minor_gold_value\nadd_stress = minor_stress_gain\n" + stress(diligent="-medium", lazy="medium"), 30),
              opt("Sortir, une lampe à la main, voir si les routes sont sûres.", "Go out, lamp in hand, to see whether the roads are safe.", HOLD(10) + stress(paranoid="-minor", brave="-minor"), 40),
          ], theme="stewardship", bg="study", left=("root", "personality_content"), trigger="is_at_war = no\ngold >= minor_gold_value\n", weight=60)


def main():
    events()
    S.write_events("events/oumma_life_events.txt")
    S.put("common/on_action/oumma_life_on_actions.txt", """
yearly_playable_pulse = { on_actions = { oumma_life_yearly } }

oumma_life_yearly = {
	trigger = {
		is_ai = no
		oumma_goal_lord_trigger = yes
		is_available_adult = yes
		oumma_story_room_trigger = yes
	}
	effect = {
		random = {
			chance = 60
			trigger_event = { on_action = oumma_life_events }
		}
	}
}

""" + pool("oumma_life_events", *POOL))
    S.put("common/modifiers/oumma_life_modifiers.txt", "\n" + mods_file(MODS))
    for k, _, _, fr, en, dfr, den in MODS:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)
    write_loc(S.L, NS)
    print("vie de province écrite :", S.count, "évènements,", len(S.L.rows), "textes")


if __name__ == "__main__":
    main()
