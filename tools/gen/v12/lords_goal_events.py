"""Évènements du récit « Le dessein ». Importé par gen_lords_goals.py."""
from story_lib import can_pay, legit, like, opt, pay, poor, stress
from lords_common import GROW, GT, HOLD, LOVE, S, V, W, alive, cmod, county, end, flag, has, hasnt, liege, ref, step

ENVY = (60, 61, 62)
POOLS = {
    "governor": (100, 101, 102, 103, 104, 105, 106, 107),
    "city": (200, 201, 202, 203, 204, 205, 206, 207, 208),
    "justice": (300, 301, 302, 303, 304, 305, 306, 307),
    "house": (400, 401, 402, 403, 404, 405, 406, 407),
    "road": (500, 501, 502, 503, 504, 505, 506, 507),
}
MODIFIERS = (
    ("oumma_goal_tax_farm_modifier", "stewardship_mixed", "monthly_income_mult = 0.1\ndirect_vassal_opinion = -5", "Ferme de l'impôt", "Tax Farm", "Vous avez payé l'année d'avance. Reste à la récolter.", "You paid the year in advance. Now it must be collected."),
    ("oumma_goal_pillar_modifier", "prestige_positive", "monthly_prestige = 1\nliege_opinion = 15\nmonthly_legitimacy_add = 0.3", "Pilier du trône", "Pillar of the Throne", "On vous consulte avant, et l'on vous remercie après.", "You are consulted before, and thanked after."),
    ("oumma_goal_house_modifier", "family_positive", "monthly_dynasty_prestige_mult = 0.1\nmonthly_legitimacy_add = 0.2", "Terre de famille", "Family Land", "Le brevet dit : à lui, et à ses fils après lui.", "The diploma reads: to him, and to his sons after him."),
    ("oumma_goal_watched_modifier", "intrigue_negative", "liege_opinion = -10\nmonthly_prestige_gain_mult = -0.1", "Sous surveillance", "Under Watch", "Le maître de poste écrit deux fois par semaine, désormais.", "The postmaster now writes twice a week."),
    ("oumma_goal_water_modifier", "county_modifier_prosperity_positive", "prosperity_growth_factor = 0.2\npopular_opinion_add = 5", "Le canal souterrain", "The Underground Channel", "Il coule sous les champs depuis la montagne, au frais et sans bruit.", "It runs under the fields from the mountain, cool and silent."),
    ("oumma_goal_hospital_modifier", "health_positive", "popular_opinion_add = 10\nepidemic_resistance = 10", "Le bimaristan", "The Bimaristan", "On y entre sans payer. On y laisse ses vêtements, et on les retrouve en sortant.", "One enters without paying. One leaves one's clothes at the door, and finds them again on leaving."),
    ("oumma_goal_city_modifier", "county_modifier_prosperity_positive", "prosperity_growth_factor = 0.25\npopular_opinion_add = 10\nbuild_gold_cost = -0.1", "La ville dont on parle", "The City People Speak Of", "Les voyageurs en rajoutent, et ils n'ont pas besoin d'en rajouter beaucoup.", "Travelers exaggerate it, and they do not need to exaggerate much."),
    ("oumma_goal_scholars_modifier", "learning_positive", "learning = 2\nmonthly_piety = 0.5\nmonthly_lifestyle_xp_gain_mult = 0.1", "Les hôtes de la ville", "Guests of the City", "Ils discutent sous vos fenêtres jusqu'à une heure indue.", "They argue beneath your windows until an ungodly hour."),
    ("oumma_goal_bench_modifier", "council_positive", "monthly_piety = 0.3\nmonthly_prestige_gain_mult = -0.05\ndirect_vassal_opinion = -5", "Le banc des plaignants", "The Petitioners' Bench", "Deux matins par semaine, n'importe qui peut entrer. N'importe qui entre.", "Two mornings a week, anyone may come in. Anyone does."),
    ("oumma_goal_just_modifier", "piety_positive", "monthly_piety = 1\ndiplomacy = 2\nmonthly_legitimacy_add = 0.4", "Une réputation de justice", "A Name for Justice", "Un vieux proverbe du pays commence maintenant par votre nom.", "An old saying of the region now begins with your name."),
    ("oumma_goal_allies_modifier", "martial_positive", "levy_size = 0.1\nknight_limit = 1", "Les clients de la maison", "Clients of the House", "Ils mangent à votre table et connaissent le nom de vos ennemis.", "They eat at your table and know the names of your enemies."),
    ("oumma_goal_town_modifier", "prestige_positive", "monthly_prestige = 1\nlevy_size = 0.05", "Une seule maison en ville", "One House in Town", "La rue du milieu, qui séparait les deux quartiers, est redevenue une rue.", "The middle street, which used to divide the two quarters, is a street again."),
    ("oumma_goal_escort_modifier", "martial_positive", "monthly_income_mult = 0.05\nmen_at_arms_maintenance = -0.1", "Droit d'escorte", "Escort Dues", "Les marchands paient pour vos soldats. Les soldats préfèrent cela aux champs de bataille.", "The merchants pay for your soldiers. The soldiers prefer this to battlefields."),
    ("oumma_goal_road_modifier", "market_positive", "monthly_income_mult = 0.15\nstewardship = 1", "La route passe par ici", "The Road Runs Through Here", "Trois caravansérails, neuf puits, et une signature que l'on accepte à mille lieues.", "Three caravanserais, nine wells, and a signature honored a thousand leagues away."),
    ("oumma_goal_credit_modifier", "economy_negative", "monthly_income_mult = -0.1", "Une signature qui a tremblé", "A Signature That Shook", "On la compare, désormais, avant de payer.", "It is compared, these days, before anyone pays."),
)
B = "bp1_courtyard_mena"
HL = ref("helper")
RV = ref("rival")
VIEW = ("scope:helper", "personality_rational")


def events():
    for f in (shared, governor, city, justice, house, road):
        f()


def shared():
    ev = S.ev
    ev(10, ("Une terre prêtée", "A Borrowed Land"),
       ("Le brevet de nomination tient sur une demi-feuille. Il dit que je gouverne ici tant que cela plaît à qui me l'a donné. [helper.GetFirstName|U], qui range mes papiers, l'a lu deux fois et l'a retourné, au cas où il y aurait quelque chose derrière. « Rien sur vos enfants », a-t-il dit. « On ne met jamais rien sur les enfants. C'est pour cela que tout le monde y pense. »",
        "The diploma of appointment fits on half a sheet. It says that I govern here for as long as it pleases the one who gave it to me. [helper.GetFirstName|U], who keeps my papers, read it twice and turned it over, in case there was something on the back. \"Nothing about your children,\" he said. \"They never put anything about the children. That is why everyone thinks about it.\""),
       [
           opt("Alors nous leur ferons écrire l'autre moitié de la feuille.", "Then we will have them write the other half of the sheet.", W(5) + stress(ambitious="-minor", content="minor"), 60),
           opt("Commence par l'impôt. Le reste suit toujours l'impôt.", "Start with the tax. The rest always follows the tax.", W(5) + "add_gold = minor_gold_value\n" + V(5), 40),
       ], left=("root", "reading"), right=VIEW, theme="stewardship", bg="study", trigger=GT + alive("helper"), immediate=HL)
    ev(20, ("De l'eau et du bruit", "Water and Noise"),
       ("Du toit, on voit toute ma ville, et c'est bien le problème. Une mosquée, un marché couvert de palmes, trente jardins, et la route qui passe au large. [helper.GetFirstName|U] a passé la matinée à mesurer la pente avec un tube de verre à demi rempli d'eau. « Il y a de la place », conclut-il. « Pour quoi ? » Il a montré le vide, à l'est, puis à l'ouest. « Pour des gens. »",
        "From the roof one can see my whole town, and that is the trouble. A mosque, a market roofed with palm fronds, thirty gardens, and the road passing well clear of it. [helper.GetFirstName|U] spent the morning measuring the slope with a glass tube half full of water. \"There is room,\" he concluded. \"For what?\" He pointed at the emptiness to the east, then to the west. \"For people.\""),
       [
           opt("De l'eau d'abord. Les gens suivent l'eau.", "Water first. People follow water.", W(5) + GROW(25), 60),
           opt("Un marché d'abord. Les gens suivent l'argent.", "A market first. People follow money.", W(5) + "add_gold = minor_gold_value\n" + V(5), 40),
       ], left=("root", "survey"), right=("scope:helper", "interested"), theme="stewardship", bg="farmland", trigger=GT + alive("helper"), immediate=HL)
    ev(30, ("Quelqu'un attend dehors", "Someone Is Waiting Outside"),
       ("Un homme dort devant ma porte depuis neuf jours. Mes gens l'enjambent. On m'a dit : un fou, un mendiant, puis, le septième jour, un plaignant. Son moulin a été saisi. Par qui ? On a regardé ses pieds, puis les miens. Par mon intendant. [helper.GetFirstName|U], le cadi, a simplement remarqué qu'en neuf jours il avait eu le temps de m'écrire deux fois, et que personne ne m'avait remis les lettres.",
        "A man has been sleeping at my gate for nine days. My people step over him. I was told: a madman, a beggar, and then, on the seventh day, a petitioner. His mill was seized. By whom? They looked at his feet, then at mine. By my own steward. [helper.GetFirstName|U], the judge, merely remarked that in nine days he had found time to write to me twice, and that nobody had handed me the letters."),
       [
           opt("Rendez-lui son moulin. Et portez un banc ici, dans la cour.", "Give him back his mill. And bring a bench here, into the courtyard.", W(10) + LOVE(5) + "remove_short_term_gold = minor_gold_value\n" + stress(just="-medium", greedy="minor"), 60),
           opt("Asseyez-vous, tous les deux. Je veux entendre l'intendant aussi.", "Sit down, both of you. I want to hear the steward too.", W(5) + flag("heard_steward") + stress(just="-minor"), 45),
       ], left=("root", "shame"), right=("scope:helper", "personality_honorable"), theme="stewardship", bg=B, trigger=GT + alive("helper"), immediate=HL)
    ev(40, ("La rue du milieu", "The Middle Street"),
       ("Chez nous, on dit « ceux d'en face » et tout le monde comprend. Leur ville est à une demi-journée ; leurs boutiques, dans la mienne, tiennent un côté de la rue du milieu, et les nôtres l'autre. [helper.GetFirstName|U] a élevé trois générations de cette maison et n'a rien oublié. « Ton arrière-grand-père a prêté un cheval au leur. » Et alors ? « Il attend encore. »",
        "In our house we say \"the ones across the way\" and everyone understands. Their town is half a day off; in mine, their shops hold one side of the middle street and ours the other. [helper.GetFirstName|U] has raised three generations of this house and forgotten nothing. \"Your great-grandfather lent theirs a horse.\" And? \"He is still waiting.\""),
       [
           opt("Combien vaut un cheval, avec un siècle d'intérêts ?", "What is a horse worth, with a century of interest?", W(5) + V(5) + stress(vengeful="-minor", forgiving="minor"), 50),
           opt("Raconte-moi depuis le début. Je veux savoir ce que l'on ne dit pas.", "Tell me from the beginning. I want to know the parts nobody tells.", W(5) + flag("knows_truth"), 50),
       ], left=("root", "personality_bold"), right=("scope:helper", "storyteller"), theme="family", bg="bp1_relaxing_room_mena", trigger=GT + alive("helper"), immediate=HL + RV)
    ev(50, ("Ils passent au large", "They Pass Us By"),
       ("Quatre-vingts chameaux, au pas, à deux lieues de mes murs. Ils ne se sont pas arrêtés. [helper.GetFirstName|U] conduit des caravanes depuis qu'il sait marcher ; il s'est arrêté, lui, parce que son genou le fait souffrir. « Pourquoi pas ici ? » Il a compté sur ses doigts. « Pas de puits à une journée au nord. Un péage chez votre cousin. Et, sans vouloir vous vexer, personne ne sait qui vous êtes. »",
        "Eighty camels, at a walk, two leagues from my walls. They did not stop. [helper.GetFirstName|U] has led caravans since he learned to walk; he did stop, because his knee hurts him. \"Why not here?\" He counted on his fingers. \"No well for a day's march to the north. A toll at your cousin's. And, meaning no offense, nobody knows who you are.\""),
       [
           opt("Un puits, donc. Où faut-il creuser ?", "A well, then. Where do we dig?", W(5) + GROW(10), 55),
           opt("Reste. Ton genou guérira, et tu m'apprendras le reste.", "Stay. Your knee will mend, and you will teach me the rest.", W(5) + like("helper", "grateful", 30), 50),
       ], left=("root", "thinking"), right=("scope:helper", "personality_cynical"), theme="travel", bg="wilderness_desert", trigger=GT + alive("helper"), immediate=HL)

    # L'ombrage ------------------------------------------------------------------
    ev(60, ("La lettre du maître de poste", "The Postmaster's Letter"),
       ("Dans chaque ville, un homme tient les chevaux de la poste, et ce même homme écrit. Le prix du pain, les naissances, qui dîne chez qui. Mes veilleurs ont ramassé un de ses courriers tombé dans un fossé. J'y apprends que mes greniers sont pleins, que mes soldats sont payés à l'heure et que l'on m'aime. Tout est vrai. C'est la lettre la plus dangereuse que j'aie jamais lue.",
        "In every town a man keeps the post horses, and that same man writes. The price of bread, the births, who dines with whom. My watchmen picked up one of his couriers, fallen into a ditch. From the bag I learn that my granaries are full, that my soldiers are paid on time and that I am loved. All of it is true. It is the most dangerous letter I have ever read."),
       [
           opt("Remettre la lettre dans le sac, et un cadeau pour le suzerain avec.", "Put the letter back in the bag, with a gift for my liege.", pay("minor") + V(-30) + liege("pleased", 10), 50, poor("minor"), can_pay("minor")),
           opt("Dîner avec le maître de poste. Souvent.", "Dine with the postmaster. Often.", S.duel(60, "b", "diplomacy", "decent_skill_rating",
               ("Il se met à écrire que vous toussez", "He begins to write that you have a cough", V(-35)), ("Il écrit que vous dînez avec lui", "He writes that you dine with him", V(10) + cmod("oumma_goal_watched_modifier", 5))), 40),
           opt("La brûler. Il en écrira une autre.", "Burn it. He will write another.", V(-10) + cmod("oumma_goal_watched_modifier", 5), 20),
       ], left=("root", "worry"), theme="intrigue", bg="study", trigger=GT, immediate="")
    ev(61, ("Vous êtes attendu", "Your Presence Is Requested"),
       ("L'invitation est magnifique : encre dorée, trois lignes de vœux, puis une seule phrase qui en est une. [liege.GetTitledFirstName|U] aimerait me voir, et voir mes comptes. Tout le monde connaît l'histoire de Tahir, qui prit Bagdad pour un calife, gouverna le Khorasan et mourut dans son lit la nuit même où il oublia le nom de ce calife au prêche du vendredi. On la raconte de bien des façons. Personne ne parle d'une maladie.",
        "The invitation is magnificent: gilded ink, three lines of good wishes, and then a single sentence that says something. [liege.GetTitledFirstName|U] would like to see me, and my accounts. Everyone knows the story of Tahir, who took Baghdad for one caliph, governed Khorasan, and died in his bed the very night he left that caliph's name out of the Friday sermon. It is told in many ways. Nobody mentions an illness."),
       [
           opt("Y aller, avec les comptes, tous les comptes.", "Go, with the accounts, all the accounts.", S.duel(61, "a", "stewardship", "decent_skill_rating",
               ("On rend vos registres avec un compliment", "Your ledgers are returned with a compliment", V(-45) + W(5) + liege("respect", 20)),
               ("Il manque une page, et ce n'est pas vous qui l'avez vue le premier", "A page is missing, and you were not the first to notice", V(-20) + "remove_short_term_gold = medium_gold_value\n" + liege("disappointed", -15))), 50),
           opt("Envoyer de l'or, et des excuses médicales.", "Send gold, and a medical excuse.", pay("medium") + V(-35), 40, poor("medium"), can_pay("medium")),
           opt("Ne pas répondre.", "Do not answer.", V(-5) + liege("insult", -30) + cmod("oumma_goal_watched_modifier", 10) + W(5) + stress(craven="medium", brave="-minor"), 20, "ai_value_modifier = { ai_boldness = 0.4 }"),
       ], left=("root", "reading"), right=("scope:liege", "personality_callous"), theme="crown", bg="corridor_day", trigger=GT + "oumma_goal_has_liege_trigger = yes", immediate="liege = { save_scope_as = liege }\n")
    ev(62, ("Les voisins se parlent", "The Neighbors Are Talking"),
       ("Trois seigneurs du voisinage, qui ne se supportaient pas l'an dernier, ont chassé ensemble. Ils ont tué une gazelle en quatre jours. On ne met pas quatre jours à tuer une gazelle. [helper.GetFirstName|U] pense qu'ils parlaient de moi ; je pense qu'ils n'ont parlé que de moi.",
        "Three lords of the neighborhood, who could not stand one another last year, went hunting together. They killed one gazelle in four days. It does not take four days to kill a gazelle. [helper.GetFirstName|U] thinks they talked about me; I think they talked about nothing else."),
       [
           opt("M'inviter à la prochaine chasse.", "Invite myself to the next hunt.", V(-30) + "add_prestige = minor_prestige_gain\n" + stress(shy="medium", gregarious="-medium"), 50),
           opt("Rompre leur entente : une bonne nouvelle pour un seul des trois.", "Break their understanding: good news for only one of the three.", S.duel(62, "b", "intrigue", "decent_skill_rating",
               ("Ils ne chassent plus", "They no longer hunt", V(-45)), ("Ils comparent leurs lettres", "They compare their letters", V(5) + "add_prestige = medium_prestige_loss\n")) + stress(honest="minor"), 40),
           opt("Doubler la garde des greniers.", "Double the guard on the granaries.", V(-10) + HOLD(5), 30),
       ], left=("root", "paranoia"), right=("scope:helper", "worry"), theme="intrigue", bg="wilderness", trigger=GT + alive("helper"), immediate=HL)

    # Vie du récit -----------------------------------------------------------------
    ev(70, ("Le tiroir du bas", "The Bottom Drawer"),
       ("On m'a remis les clés, le sceau, les condoléances. Puis [helper.GetFirstName|U] a posé devant moi une liasse serrée par une ficelle. Des plans, des comptes, des noms barrés. Une vie entière à vouloir une chose, et l'écriture qui tremble un peu plus à chaque page. « Rien ne vous y oblige », m'a-t-on dit. C'est bien le genre de phrase que l'on dit aux héritiers.",
        "I was given the keys, the seal, the condolences. Then [helper.GetFirstName|U] set before me a bundle tied with string. Plans, accounts, names crossed out. A whole life of wanting one thing, and a handwriting that shakes a little more with every page. \"Nothing obliges you,\" I was told. That is exactly the kind of thing one says to heirs."),
       [
           opt("Défaire la ficelle.", "Untie the string.", W(5) + "add_prestige = minor_prestige_gain\n", 80),
           opt("Resserrer la ficelle, et la ranger.", "Tighten the string, and put it away.", "add_stress = minor_stress_loss\n" + end("heir_refused"), 10),
       ], left=("root", "grief"), right=("scope:helper", "sadness"), theme="family", bg="study", trigger=GT + alive("helper"), immediate=HL)
    ev(71, ("Une chaise vide", "An Empty Chair"),
       ("On l'a enterré le matin, sans discours ; il détestait cela. À midi, quelqu'un attendait dans son bureau, debout, à côté de la chaise. [helper.GetFirstName|U] avait appris le métier derrière son épaule et recopiait ses lettres depuis des années. « Il disait que vous ne finissiez jamais vos phrases quand vous étiez d'accord », m'a-t-il dit. Je n'ai pas fini la mienne.",
        "The burial was in the morning, without speeches; those had always been disliked. At noon someone was waiting in the office, standing beside the chair. [helper.GetFirstName|U] had learned the trade at that shoulder and had been copying those letters for years. \"I was told that you never finish your sentences when you agree,\" he said. I did not finish mine."),
       [
           opt("Assieds-toi.", "Sit down.", W(-5) + like("helper", "grateful", 25), 50),
           opt("Reste debout encore un mois. Par égard.", "Stay standing one more month. Out of respect.", "add_piety = minor_piety_gain\n" + W(-5), 40),
       ], left=("root", "sadness"), right=("scope:helper", "obsequious_bow"), theme="death", bg="study", trigger=GT + alive("helper"), immediate=HL)
    ev(72, ("Ce qui reste", "What Remains"),
       ("Je n'irai pas jusqu'au bout, je le sais maintenant. Il y a pourtant ce chemin, que j'ai fait à pied ce matin, et qui n'existait pas. Un enfant m'y a dépassé en courant, sans me saluer. Il ne savait pas qu'il y avait eu un temps sans chemin.",
        "I will not see it through, I know that now. And yet there is this path, which I walked this morning, and which did not use to exist. A child ran past me on it without a greeting. He did not know that there had been a time without a path."),
       [
           opt("Cela suffit.", "It is enough.", "add_stress = medium_stress_loss\nadd_prestige = medium_prestige_gain\n" + LOVE(10) + end("good_enough"), 60),
           opt("Encore une année.", "One more year.", "hidden_effect = { scope:story = { set_variable = { name = beats value = 26 } } }\n" + W(5) + "add_stress = medium_stress_gain\n", 30, "modifier = { add = 60 has_trait = stubborn }"),
       ], left=("root", "personality_content"), theme="realm", bg="farmland", trigger=GT)
    # Trois scènes communes à tous les desseins
    ev(80, ("Un conseil gratuit", "Free Advice"),
       ("Un homme de passage, à qui l'on n'avait rien demandé, a regardé mes travaux en mangeant des dattes. « J'ai vu la même chose à Merv, dit-il. En plus grand. » Il a craché un noyau. « Cela s'est effondré. » Puis il est reparti, très content de sa journée. [helper.GetFirstName|U] a passé la nuit à vérifier les fondations.",
        "A passing traveler, whom nobody had asked, watched my works while eating dates. \"I saw the same thing in Merv,\" he said. \"Bigger.\" He spat out a stone. \"It collapsed.\" Then he went on his way, very pleased with his day. [helper.GetFirstName|U] spent the night checking the foundations."),
       [
           opt("Et alors ? Ces fondations ?", "Well? Those foundations?", W(5) + "add_stress = minor_stress_gain\n", 50),
           opt("Le rattraper, et lui demander pourquoi elle s'est effondrée.", "Catch up with him, and ask why it collapsed.", S.chances(80, "b", (60, "", "Il savait vraiment pourquoi", "He truly knew why", W(10)), (40, "", "C'était un tremblement de terre", "It was an earthquake", "add_stress = minor_stress_loss\n")), 50),
       ], left=("root", "eyeroll"), right=("scope:helper", "worry"), theme="realm", bg="terrain", trigger=GT + alive("helper"), immediate=HL)
    ev(81, ("Le bon moment", "The Right Moment"),
       ("L'astrologue de la ville recommande le quatrième jour du mois. L'imam recommande de ne pas écouter l'astrologue. [helper.GetFirstName|U] recommande de commencer avant la pluie. Ils sont tous les trois dans mon antichambre et se passent, avec beaucoup de politesse, le même plat d'amandes.",
        "The town astrologer recommends the fourth day of the month. The imam recommends not listening to the astrologer. [helper.GetFirstName|U] recommends starting before the rain. All three are in my antechamber, passing one another, with great courtesy, the same dish of almonds."),
       [
           opt("Avant la pluie.", "Before the rain.", W(5) + stress(cynical="-minor"), 50),
           opt("Le quatrième jour. Les ouvriers y croient, eux.", "The fourth day. The workers believe in it.", LOVE(5) + "add_piety = minor_piety_loss\n" + stress(zealous="medium"), 35),
           opt("Après la prière, vendredi, avec l'imam devant.", "After Friday prayer, with the imam in front.", "add_piety = minor_piety_gain\n" + V(-5), 45),
       ], left=("root", "boredom"), right=("scope:helper", "eyeroll"), theme="court", bg="council_chamber", trigger=GT + alive("helper"), immediate=HL)
    ev(82, ("À table", "At the Table"),
       ("[helper.GetFirstName|U] parle rarement de soi. Ce soir, à propos d'un plat de lentilles, j'ai appris l'existence d'un village brûlé, de deux sœurs et d'une dette que je n'avais jamais soupçonnée. Puis le plat a refroidi, et nous avons reparlé du travail, un peu plus vite que d'habitude.",
        "[helper.GetFirstName|U] seldom speaks of private matters. Tonight, over a dish of lentils, I learned of a burned village, two sisters, and a debt I had never suspected. Then the dish grew cold, and we went back to talking about work, a little faster than usual."),
       [
           opt("Payer la dette, sans en parler.", "Pay the debt, and say nothing of it.", pay("minor") + like("helper", "grateful", 40) + W(5) + stress(compassionate="-medium", greedy="minor"), 45, poor("minor"), can_pay("minor")),
           opt("Reprendre des lentilles.", "Have some more lentils.", "add_stress = minor_stress_loss\n" + like("helper", "pleased", 10), 50),
       ], left=("root", "eating"), right=("scope:helper", "sadness"), theme="friendly", bg="bp1_relaxing_room_mena", trigger=GT + alive("helper"), immediate=HL, once=True)


def governor():
    ev = S.ev
    LG = "liege = { save_scope_as = liege }\n"
    T = GT + "oumma_goal_has_liege_trigger = yes\n"
    ev(100, ("Les deux registres", "The Two Ledgers"),
       ("Il y a un registre pour la capitale et un registre pour nous. Tout gouverneur les tient ; on se transmet la recette avec les clés. [helper.GetFirstName|U] me montre l'écart de cette année. « On peut le déclarer, dit-il, et l'on vous remerciera une fois. Ou ne pas le déclarer, et je dormirai mal. »",
        "There is a ledger for the capital and a ledger for us. Every governor keeps both; the recipe is handed down with the keys. [helper.GetFirstName|U] shows me this year's gap. \"You can declare it,\" he says, \"and be thanked once. Or not declare it, and I will sleep badly.\""),
       [
           opt("Tout déclarer.", "Declare it all.", V(-15) + liege("pleased", 15) + W(5) + stress(honest="-medium", greedy="medium"), 45),
           opt("Dors mal. Mais ferme la porte.", "Sleep badly. But lock the door.", "add_gold = medium_gold_value\n" + V(10) + flag("two_ledgers") + stress(honest="medium", greedy="-medium"), 45),
           opt("Le dépenser ici, au grand jour : un pont.", "Spend it here, in broad daylight: a bridge.", W(10) + LOVE(10) + GROW(15) + V(5), 40),
       ], left=("root", "page_flipping"), right=VIEW, theme="stewardship", bg="study", trigger=T + alive("helper"), immediate=HL + LG, once=True)
    ev(101, ("Un fils à la capitale", "A Son for the Capital"),
       ("On me propose, très aimablement, d'élever un de mes enfants au palais. Il y apprendra la calligraphie, le polo et les noms de tout le monde. Il y apprendra aussi à quelle distance exacte se trouve la maison. Ce n'est pas un otage, précise la lettre, ce que personne n'avait demandé.",
        "I am offered, most kindly, to have one of my children raised at the palace. The child will learn calligraphy, polo, and everybody's name, and will also learn exactly how far away home is. This is not a hostage, the letter specifies, though nobody had asked."),
       [
           opt("Un honneur. Qu'on prépare ses affaires.", "An honor. Have the bags packed.", W(15) + V(-25) + liege("trust", 25) + flag("child_at_court") + stress(compassionate="medium", callous="-minor"), 45),
           opt("Répondre que l'enfant tousse.", "Answer that the child has a cough.", V(15) + liege("disappointed", -10) + "add_stress = minor_stress_loss\n", 40),
           opt("Proposer l'inverse : un maître du palais, chez moi.", "Offer the reverse: a palace tutor, in my house.", S.duel(101, "c", "diplomacy", "medium_skill_rating",
               ("Le maître arrive, avec onze malles", "The tutor arrives, with eleven trunks", W(10) + V(-10)), ("On vous répond sur un ton plus court", "The reply is shorter in tone", V(10))), 35),
       ], left=("root", "worry"), right=("scope:liege", "personality_rational"), theme="family", bg="bp2_nursery", trigger=T + "any_child = { is_adult = no }", immediate=LG, once=True)
    ev(102, ("Des nouvelles du palais", "News from the Palace"),
       ("La lettre est de l'enfant, mais les fautes ont disparu. Il y est question d'un cheval, d'un maître sévère et d'une dame qui donne des abricots. Et puis, tout en bas, d'une écriture soudain minuscule : « Ils demandent souvent combien vous avez de soldats. J'ai dit que je ne savais pas compter jusque-là. »",
        "The letter is from the child, but the spelling mistakes are gone. It speaks of a horse, a strict tutor, and a lady who gives out apricots. And then, at the very bottom, in handwriting suddenly tiny: \"They often ask how many soldiers you have. I said I could not count that high.\""),
       [
           opt("Renvoyer un cheval. Et un chiffre, bien rond, pour qu'il puisse répondre.", "Send a horse. And a figure, nice and round, for an answer.", V(-15) + W(5) + stress(deceitful="-minor"), 50),
           opt("Le faire revenir pour l'été, et oublier de le renvoyer.", "Bring the child home for the summer, and forget to send anyone back.", V(20) + W(-5) + "add_stress = medium_stress_loss\n", 30),
           opt("Demander qui est la dame aux abricots.", "Ask who the lady with the apricots is.", W(10) + flag("palace_friend"), 45),
       ], left=("root", "reading"), theme="family", bg="study", trigger=T + has("child_at_court"), once=True)
    ev(103, ("Le nom du vendredi", "The Name on Friday"),
       ("Chaque vendredi, l'imam prononce le nom de celui qui règne, et la ville l'écoute sans l'entendre. Il est venu me demander, l'air de rien, s'il ne conviendrait pas d'ajouter le mien. Juste après. Un peu moins fort. [helper.GetFirstName|U] a pâli : c'est par là que cela commence toujours, et c'est aussi par là que cela finit.",
        "Every Friday the imam speaks the name of the one who reigns, and the town listens without hearing it. He came to ask me, as if it were nothing, whether it might not be fitting to add mine. Just after. A little less loudly. [helper.GetFirstName|U] went pale: that is where it always begins, and also where it ends."),
       [
           opt("Après, et moins fort. Oui.", "After, and less loudly. Yes.", W(15) + V(25) + legit("medium_legitimacy_gain") + stress(humble="medium", arrogant="-medium"), 35, "ai_value_modifier = { ai_boldness = 0.4 }"),
           opt("Non. Mais prie pour la pluie en mon nom.", "No. But pray for rain in my name.", W(5) + LOVE(5) + "add_piety = minor_piety_gain\n", 50),
           opt("Qui t'a envoyé me demander cela ?", "Who sent you to ask me that?", S.chances(103, "c", (50, "", "Personne. Il rougit jusqu'aux oreilles.", "Nobody. He blushes to the ears.", V(-5)), (50, "", "Il finit par dire un nom, à la capitale", "He ends up giving a name, in the capital", V(-20) + flag("palace_friend"))), 40),
       ], left=("root", "thinking"), right=("scope:helper", "fear"), theme="faith", bg="temple_mosque", trigger=T + alive("helper"), immediate=HL, once=True)
    ev(104, ("L'inspecteur aux pieds nus", "The Barefoot Inspector"),
       ("Un derviche mendie au marché depuis un mois. Il est très maigre, très poli, et il a les pieds d'un homme qui a porté des bottes toute sa vie. [helper.GetFirstName|U] l'a remarqué en lui donnant une pièce. « Il a regardé la pièce avant de me regarder, dit-il. Il en a vérifié le poids. »",
        "A dervish has been begging in the market for a month. He is very thin, very polite, and he has the feet of a man who has worn boots all his life. [helper.GetFirstName|U] noticed it while giving him a coin. \"He looked at the coin before he looked at me,\" he says. \"He was checking its weight.\""),
       [
           opt("Lui faire porter une paire de bottes, sans un mot.", "Have a pair of boots delivered to him, without a word.", V(-25) + "add_prestige = minor_prestige_gain\n", 50),
           opt("Veiller à ce qu'il ne voie que des gens heureux.", "Make sure he sees only happy people.", pay("minor") + V(-20) + W(5) + stress(honest="minor"), 40, poor("minor"), can_pay("minor")),
           opt("Le laisser regarder. Il n'y a rien à cacher.", "Let him look. There is nothing to hide.", W(10) + V(-10), 40, "", hasnt("two_ledgers")),
           opt("L'arrêter comme espion. Après tout, il en est un.", "Arrest him as a spy. He is one, after all.", V(20) + "add_dread = medium_dread_gain\n" + liege("insult", -15), 15),
       ], left=("root", "interested"), right=("scope:helper", "scheme"), theme="intrigue", bg="market_east", trigger=T + alive("helper"), immediate=HL, once=True)
    ev(105, ("La solde des autres", "Another Man's Payroll"),
       ("La garnison de la forteresse voisine n'est pas à moi. Elle n'est à personne, semble-t-il : la capitale ne l'a pas payée depuis l'automne. Leur capitaine a demandé à me voir. Il a gardé son casque sous le bras tout du long, et n'a rien demandé. C'est moi qui ai regardé ses manches.",
        "The garrison of the neighboring fortress is not mine. It is nobody's, it seems: the capital has not paid it since autumn. Their captain asked to see me. He kept his helmet under his arm the whole time and asked for nothing. It was I who looked at his sleeves."),
       [
           opt("Payer six mois. Sans condition.", "Pay six months. No conditions.", pay("medium") + W(20) + V(15) + cmod("oumma_goal_allies_modifier", 15) + stress(generous="-medium"), 45, poor("medium"), can_pay("medium")),
           opt("Écrire à la capitale en leur nom.", "Write to the capital on their behalf.", W(5) + V(-10) + liege("respect", 10), 45),
           opt("Il repartira. Ils repartent tous.", "He will leave. They all do.", V(-5) + stress(compassionate="medium", callous="-minor"), 20),
       ], left=("root", "personality_compassionate"), theme="martial", bg="armory", trigger=T, once=True)
    ev(106, ("Le cousin du palais", "The Palace Cousin"),
       ("On vient de m'annoncer un successeur. Pas officiellement : un jeune homme parfumé, parent d'une personne importante, qui visite la région « pour sa santé » et demande combien de chambres compte ma maison. Il a déjà mesuré la salle d'audience. À grands pas, devant tout le monde.",
        "I have just been introduced to a successor. Not officially: a perfumed young man, related to someone important, who is visiting the region \"for his health\" and asks how many rooms my house has. He has already measured the audience hall. In long strides, in front of everyone."),
       [
           opt("Lui montrer la région. Toute la région. À cheval, en août.", "Show him the region. All of it. On horseback, in August.", W(10) + V(5) + "add_stress = minor_stress_loss\n", 50),
           opt("Le marier dans une famille d'ici, très vite.", "Marry him into a local family, very quickly.", S.duel(106, "b", "intrigue", "medium_skill_rating",
               ("Sa belle-mère vous adore", "His mother-in-law adores you", W(15) + V(-20)), ("Il a déjà trois fiancées", "He already has three fiancées", V(10))), 40),
           opt("Demander à la dame aux abricots de le faire rappeler.", "Ask the lady with the apricots to have him recalled.", W(15) + V(-15), 80, "", has("palace_friend")),
       ], left=("root", "personality_cynical"), theme="court", bg="throne_room", trigger=T, once=True)
    ev(107, ("Un mauvais grain", "A Bad Harvest"),
       ("Le blé a noirci sur pied dans la moitié de la province. L'impôt, lui, n'a pas noirci : il est dû en entier, au même jour, dans la même monnaie. Une délégation de paysans attend dans la cour. Une délégation de percepteurs attend dans la salle. [helper.GetFirstName|U] a eu la bonne idée de fermer la porte entre les deux.",
        "The wheat blackened on the stalk in half the province. The tax did not blacken: it is due in full, on the same day, in the same coin. A delegation of peasants is waiting in the courtyard. A delegation of collectors is waiting in the hall. [helper.GetFirstName|U] had the good sense to close the door between them."),
       [
           opt("Je paierai la différence.", "I will pay the difference.", pay("medium") + W(20) + LOVE(15) + V(5), 45, poor("medium"), can_pay("medium")),
           opt("Que chacun paie sa part, comme chaque année.", "Let each pay their share, as every year.", V(-10) + LOVE(-15) + HOLD(-5) + "add_gold = minor_gold_value\n", 30),
           opt("Écrire que la récolte a brûlé. Toute la récolte.", "Write that the harvest burned. All of it.", W(10) + V(15) + LOVE(10) + stress(honest="medium"), 40),
       ], left=("root", "stress"), right=("scope:helper", "worry"), theme="stewardship", bg=B, trigger=T + alive("helper"), immediate=HL, once=True)

    ev(181, ("La ferme de l'impôt", "Farming the Tax"),
       ("L'offre est simple. Je verse aujourd'hui, en une fois, l'impôt de l'année entière ; ensuite, ce que je récolte est à moi. La capitale adore cela : elle est toujours pressée. [helper.GetFirstName|U] a passé trois jours à calculer si nous serions riches ou ruinés, et conclut que cela dépendra surtout de la pluie. « Les autres enchérisseurs disent la même chose, mais ils ne savent pas où sont les puits. »",
        "The offer is simple. I pay today, in one sum, the tax of the whole year; after that, whatever I collect is mine. The capital loves this: it is always in a hurry. [helper.GetFirstName|U] spent three days working out whether we would be rich or ruined, and concludes that it will depend mostly on the rain. \"The other bidders say the same, but they do not know where the wells are.\""),
       [
           opt("Payer, et récolter doucement.", "Pay, and collect gently.", pay("medium") + W(10) + cmod("oumma_goal_tax_farm_modifier", 15) + LOVE(5) + step(), 60),
           opt("Payer, et récolter tout.", "Pay, and collect everything.", pay("medium") + W(5) + cmod("oumma_goal_tax_farm_modifier", 15) + "add_gold = major_gold_value\n" + LOVE(-20) + V(10) + step() + stress(greedy="-medium", compassionate="medium"), 40),
           opt("Pas cette année.", "Not this year.", W(-5), 5),
       ], left=("root", "writing"), right=("scope:helper", "page_flipping"), theme="stewardship", bg="study", trigger=T + alive("helper"), immediate=HL)
    ev(182, ("La demi-feuille", "The Half Sheet"),
       ("Le nouveau brevet est arrivé. On me confirme partout, avec éloges. J'ai cherché, comme chaque fois, la ligne qui manque. Elle y est presque : « et à qui il jugera bon de désigner, sous réserve de Notre agrément ». [helper.GetFirstName|U] a souligné les quatre derniers mots de l'ongle. « C'est une porte, dit-il. Elle est fermée, mais c'est la première fois qu'on nous la montre. »",
        "The new diploma has arrived. I am confirmed everywhere, with praise. I looked, as I always do, for the missing line. It is almost there: \"and to whomever he sees fit to designate, subject to Our approval.\" [helper.GetFirstName|U] underlined the last four words with a fingernail. \"It is a door,\" he says. \"It is closed, but this is the first time we have been shown one.\""),
       [
           opt("Désigner mon héritier devant toute la province.", "Designate my heir before the whole province.", W(10) + V(20) + legit("medium_legitimacy_gain") + "add_prestige = medium_prestige_gain\n" + flag("heir_named") + step(), 45),
           opt("Remercier longuement, et désigner tout bas.", "Give lengthy thanks, and designate in a low voice.", W(5) + V(-15) + liege("pleased", 15) + step(), 50),
       ], left=("root", "reading"), right=("scope:helper", "interested"), theme="crown", bg="council_chamber", trigger=T + alive("helper"), immediate=HL + LG)
    ev(183, ("Ce que l'on peut demander", "What One May Ask For"),
       ("Nous sommes seuls, [liege.GetFirstName] et moi, avec un plat de figues et deux gardes sourds. « On me dit que votre province marche très bien sans moi », dit mon suzerain. C'est un reproche. C'est aussi, si l'on tend l'oreille, une offre. Je sais ce que valent mes soldats ; il le sait aussi, puisqu'il a pris la peine de venir au lieu de me faire venir.",
        "We are alone, [liege.GetFirstName] and I, with a dish of figs and two deaf guards. \"I am told your province runs very well without me,\" says my liege. It is a reproach. It is also, if one listens closely, an offer. I know what my soldiers are worth, and so does the other side of the table, having taken the trouble to come here rather than send for me."),
       [
           opt("Un seul mot sur le brevet : « héréditaire ».", "One word on the diploma: \"hereditary.\"", "house = { add_house_modifier = { modifier = oumma_goal_house_modifier years = 60 } }\ndynasty ?= { add_dynasty_prestige = medium_dynasty_prestige_gain }\n" + legit("major_legitimacy_gain") + liege("respect", 10) + end("hereditary"), 50),
           opt("Rien. Ma place est à votre droite.", "Nothing. My place is at your right hand.", cmod("oumma_goal_pillar_modifier", 40) + liege("grateful", 50) + "add_prestige = major_prestige_gain\nif = {\n\tlimit = {\n\t\tcan_add_hook = {\n\t\t\ttarget = scope:liege\n\t\t\ttype = favor_hook\n\t\t}\n\t}\n\tadd_hook = {\n\t\ttype = favor_hook\n\t\ttarget = scope:liege\n\t}\n}\n" + stress(ambitious="medium", content="-medium") + end("pillar"), 40),
           opt("Votre nom sur mes monnaies, et mes clés dans ma poche.", "Your name on my coins, and my keys in my pocket.", "oumma_goal_free_emir_effect = yes\nadd_prestige = major_prestige_gain\nhouse = { add_house_modifier = { modifier = oumma_goal_house_modifier years = 60 } }\n" + end("free_emir"), 35, "ai_value_modifier = { ai_boldness = 0.5 }",
               "oumma_goal_may_leave_trigger = yes\nmax_military_strength >= oumma_goal_quarter_of_liege\n"),
       ], left=("root", "personality_bold"), right=("scope:liege", "eating"), theme="crown", bg="garden", trigger=T, immediate=LG)
    ev(190, ("Plus personne au-dessus", "Nobody Above"),
       ("Je cherchais une ligne sur un brevet. Il n'y a plus de brevet, plus personne pour l'écrire. [helper.GetFirstName|U] a remis la demi-feuille dans son étui, par habitude, puis l'a ressortie et l'a posée sur le feu. Elle a brûlé comme n'importe quelle feuille.",
        "I was looking for a line on a diploma. There is no diploma any more, and nobody left to write it. [helper.GetFirstName|U] put the half sheet back in its case, out of habit, then took it out again and laid it on the fire. It burned like any other sheet."),
       [
           opt("Mes enfants l'écriront eux-mêmes.", "My children will write it themselves.", "add_prestige = medium_prestige_gain\nadd_stress = minor_stress_loss\n", 50),
       ], left=("root", "personality_content"), right=("scope:helper", "idle"), theme="crown", bg="study", trigger="is_alive = yes\nscope:helper ?= { is_alive = yes }")


def city():
    ev = S.ev
    T = GT + alive("helper")
    ev(200, ("Le livre des canaux", "The Book of Channels"),
       ("Pour amener l'eau de la montagne sans que le soleil la boive, on creuse un puits en haut, un tunnel à peine incliné, et un puits d'aération tous les trente pas. Les hommes qui font cela travaillent couchés, dans le noir, vêtus de blanc : si le tunnel s'effondre, ils sont déjà dans leur linceul. [helper.GetFirstName|U] a trouvé une famille qui le fait de père en fils. Elle a encore des fils.",
        "To bring water from the mountain without the sun drinking it, one digs a well at the top, a tunnel barely sloping, and an air shaft every thirty paces. The men who do this work lying down, in the dark, dressed in white: if the tunnel collapses, they are already in their shrouds. [helper.GetFirstName|U] has found a family who has done it from father to son. It still has sons."),
       [
           opt("Étayer chaque pas, quel qu'en soit le prix.", "Shore up every pace, whatever it costs.", pay("medium") + W(20) + county("oumma_goal_water_modifier", 40) + GROW(40) + stress(compassionate="-medium"), 50, poor("medium"), can_pay("medium")),
           opt("Creuser vite. La saison n'attend pas.", "Dig fast. The season does not wait.", S.chances(200, "b", (55, "", "L'eau arrive avant l'été", "The water arrives before summer", W(20) + county("oumma_goal_water_modifier", 40)),
               (45, "", "Le tunnel s'est refermé sur quatre d'entre eux", "The tunnel closed over four of them", W(5) + LOVE(-10) + flag("tunnel_dead") + stress(compassionate="major", callous="minor"))), 35),
           opt("Curer les vieux canaux, pour commencer.", "Dredge the old channels, to begin with.", W(5) + GROW(15), 40),
       ], left=("root", "survey"), right=("scope:helper", "interested"), theme="stewardship", bg="wilderness_mountains", trigger=T, immediate=HL, once=True)
    ev(201, ("La veuve du tunnel", "The Tunnel Widow"),
       ("Elle est venue avec ses deux fils, seize et treize ans, tous deux en blanc. Ils veulent reprendre le tunnel où il s'est refermé. « C'est leur métier », dit-elle. Je lui ai demandé si c'était son avis. Elle a répondu que l'eau, là-dedans, était à eux, maintenant, et qu'il fallait bien que quelqu'un aille la chercher.",
        "She came with her two sons, sixteen and thirteen, both in white. They want to take up the tunnel where it closed. \"It is their trade,\" she says. I asked whether that was her opinion. She answered that the water in there was theirs now, and that someone had to go and fetch it."),
       [
           opt("L'aîné creusera, avec tout le bois qu'il voudra. Le petit ira à l'école.", "The elder will dig, with all the timber he wants. The younger will go to school.", pay("minor") + W(15) + LOVE(15) + county("oumma_goal_water_modifier", 40) + stress(compassionate="-major"), 60, poor("minor"), can_pay("minor")),
           opt("Donner leur nom au canal.", "Give the channel their name.", W(10) + LOVE(10) + county("oumma_goal_water_modifier", 40), 50),
           opt("Fermer le tunnel.", "Seal the tunnel.", W(-5) + "add_piety = minor_piety_gain\n", 20),
       ], left=("root", "shame"), theme="death", bg="wilderness_mountains", trigger=T + has("tunnel_dead"), immediate=HL, once=True)
    ev(202, ("Le tour d'eau", "The Water Turn"),
       ("On partage l'eau au temps. Un bol de cuivre percé flotte dans une jarre ; quand il coule, on ferme une vanne et l'on ouvre l'autre. Le gardien du bol jure qu'il est juste. Les gens d'en bas jurent que leur bol coule plus vite que celui des gens d'en haut. [helper.GetFirstName|U] a posé les deux bols côte à côte. L'un des trous a été élargi, avec beaucoup de soin.",
        "Water is shared by time. A pierced copper bowl floats in a jar; when it sinks, one gate is shut and the other opened. The keeper of the bowl swears it is fair. The people downstream swear that their bowl sinks faster than the one upstream. [helper.GetFirstName|U] set the two bowls side by side. One of the holes has been widened, with great care."),
       [
           opt("Deux bols neufs, percés devant tout le monde.", "Two new bowls, pierced in front of everyone.", W(10) + LOVE(10) + HOLD(5) + stress(just="-minor"), 55),
           opt("Qui a élargi le trou ?", "Who widened the hole?", S.duel(202, "b", "intrigue", "decent_skill_rating",
               ("Un notable, qui préfère payer que d'expliquer", "A notable, who would rather pay than explain", W(5) + "add_gold = medium_gold_value\n"), ("Tout le monde accuse tout le monde", "Everyone accuses everyone", LOVE(-5))), 40),
       ], left=("root", "personality_rational"), right=("scope:helper", "disbelief"), theme="stewardship", bg="farmland", trigger=T, immediate=HL, once=True)
    ev(203, ("L'œil du marché", "The Eye of the Market"),
       ("Le contrôleur du marché ouvre les pains, tire sur les tissus et goûte le lait. Il porte une cravache et une balance, et se sert surtout de la balance. Ce matin il a trouvé, chez le plus riche marchand de la ville, des poids creux remplis de liège. Le marchand a payé la moitié de ma fontaine. Il me l'a fait remarquer, avec beaucoup de délicatesse.",
        "The market inspector breaks open loaves, tugs at cloth and tastes the milk. He carries a whip and a pair of scales, and mostly uses the scales. This morning, in the shop of the richest merchant in town, he found hollow weights filled with cork. The merchant paid for half of my fountain. He pointed this out to me, very delicately."),
       [
           opt("Le promener à rebours sur un âne, ses poids au cou.", "Parade him backwards on a donkey, his weights around his neck.", W(10) + LOVE(15) + HOLD(5) + stress(just="-medium"), 45),
           opt("Une amende, et une seconde fontaine.", "A fine, and a second fountain.", W(10) + "add_gold = minor_gold_value\n" + GROW(15) + LOVE(-5), 50),
           opt("Le liège flotte ; l'affaire aussi.", "Cork floats; so shall this matter.", "add_gold = medium_gold_value\n" + W(-5) + LOVE(-10) + stress(just="major", greedy="-minor"), 20),
       ], left=("root", "disapproval"), theme="stewardship", bg="market_east", trigger=T, immediate=HL, once=True)
    ev(204, ("Le morceau de viande", "The Piece of Meat"),
       ("Je veux un hôpital. Les médecins veulent savoir où. L'un d'eux a fait suspendre des quartiers de mouton aux quatre coins de la ville, comme on raconte que le fit Razi à Bagdad, pour voir où la viande se gâterait le moins vite. Le mouton du quartier des tanneurs a tenu une demi-journée. Celui du verger a tenu trois jours. Celui de la porte du nord a été volé dans l'heure.",
        "I want a hospital. The physicians want to know where. One of them had joints of mutton hung at the four corners of the town, as they say Razi did in Baghdad, to see where the meat would spoil slowest. The mutton in the tanners' quarter lasted half a day. The one in the orchard lasted three days. The one at the north gate was stolen within the hour."),
       [
           opt("Dans le verger. Gratuit, pour tous, avec une salle pour les fous.", "In the orchard. Free, for all, with a ward for the mad.", pay("medium") + W(20) + county("oumma_goal_hospital_modifier", 50) + flag("hospital") + stress(compassionate="-major", greedy="medium"), 55, poor("medium"), can_pay("medium")),
           opt("Une petite maison, et un bon médecin.", "A small house, and one good physician.", pay("minor") + W(10) + LOVE(10), 45, poor("minor"), can_pay("minor")),
           opt("À la porte du nord. Ce sont eux qui ont faim.", "At the north gate. They are the hungry ones.", W(5) + LOVE(15) + "add_piety = minor_piety_gain\n", 30),
       ], left=("root", "interested"), right=("scope:helper", "disgust"), theme="learning", bg="physicians_study", trigger=T + "current_date >= 900.1.1", immediate=HL, once=True,
       )
    ev(205, ("L'hôpital de Fustat", "The Hospital at Fustat"),
       ("Un voyageur d'Égypte raconte que l'émir de là-bas fait bâtir un hôpital où l'on confisque les vêtements du malade à l'entrée, pour les lui rendre propres à la sortie ; on sait qu'un malade est guéri quand il mange un poulet et un pain. Aucun soldat n'a le droit de s'y faire soigner : c'est pour les autres. [helper.GetFirstName|U] a noté le poulet.",
        "A traveler from Egypt tells of an emir there who is building a hospital where a patient's clothes are taken at the door and handed back clean on leaving; a patient is known to be cured on eating a chicken and a loaf. No soldier may be treated there: it is for the others. [helper.GetFirstName|U] made a note of the chicken."),
       [
           opt("Le même ici. Avec le poulet.", "The same here. With the chicken.", pay("medium") + W(20) + county("oumma_goal_hospital_modifier", 50) + flag("hospital") + stress(compassionate="-major", greedy="medium"), 55, poor("medium"), can_pay("medium")),
           opt("Un médecin d'abord. Les murs viendront.", "A physician first. The walls will come.", pay("minor") + W(10) + LOVE(10), 45, poor("minor"), can_pay("minor")),
           opt("L'Égypte est riche. Nous avons des herbes.", "Egypt is rich. We have herbs.", W(-5), 20),
       ], left=("root", "interested"), right=("scope:helper", "writing"), theme="learning", bg="physicians_study", trigger=T + "current_date >= 873.1.1\ncurrent_date < 900.1.1", immediate=HL, once=True)
    ev(206, ("Une grenade", "A Pomegranate"),
       ("Je visite l'hôpital chaque vendredi. On me montre les lits, les comptes, la salle fraîche. Aujourd'hui, un homme enchaîné m'a parlé si raisonnablement, si doucement, que j'ai cru à une erreur. Il ne voulait qu'une grenade. On la lui a apportée. Il l'a soupesée, m'a souri, et me l'a lancée au visage de toutes ses forces.",
        "I visit the hospital every Friday. I am shown the beds, the accounts, the cool room. Today a man in chains spoke to me so reasonably, so gently, that I thought there had been some mistake. All he wanted was a pomegranate. One was brought. He weighed it in his hand, smiled at me, and threw it in my face with all his strength."),
       [
           opt("Rire. Et revenir vendredi prochain.", "Laugh. And come back next Friday.", W(10) + LOVE(10) + stress(forgiving="-medium", wrathful="medium"), 50),
           opt("Ne plus jamais y remettre les pieds.", "Never set foot there again.", W(-5) + "add_stress = minor_stress_loss\n", 25, "modifier = { add = 40 has_trait = wrathful }"),
           opt("Lui faire porter une autre grenade. Ouverte.", "Have another pomegranate sent to him. Already opened.", W(5) + "add_piety = minor_piety_gain\n" + stress(compassionate="-medium"), 45),
       ], left=("root", "pain"), theme="learning", bg="physicians_study", trigger=T + has("hospital"), immediate=HL, once=True)
    ev(207, ("Le feu au marché", "Fire in the Market"),
       ("Cela a pris chez un marchand d'huile, bien sûr. Les palmes du toit ont porté le feu d'une allée à l'autre plus vite que l'on ne court. À l'aube il restait les murs et les serrures, fermées sur rien. [helper.GetFirstName|U] était assis par terre, les sourcils brûlés, et dessinait déjà dans la cendre avec un bout de bois.",
        "It started at an oil seller's, of course. The palm fronds of the roof carried the fire from one lane to the next faster than a man can run. At dawn there were only the walls left, and the locks, closed on nothing. [helper.GetFirstName|U] was sitting on the ground, eyebrows singed, already drawing in the ash with a stick."),
       [
           opt("Des voûtes de brique. On ne recouvrira plus rien de palmes.", "Brick vaults. Nothing will be roofed with palm again.", pay("medium") + W(20) + GROW(25), 50, poor("medium"), can_pay("medium")),
           opt("Rendre à chacun son emplacement, et une année sans taxe.", "Give each back his place, and a year without tax.", pay("minor") + W(10) + LOVE(20), 50, poor("minor"), can_pay("minor")),
           opt("Trouver qui a mis le feu.", "Find out who set the fire.", W(-5) + HOLD(10) + LOVE(-5) + "add_dread = minor_dread_gain\n", 25),
       ], left=("root", "shock"), right=("scope:helper", "sadness"), theme="disaster", bg="burning_building", trigger=T, immediate=HL + GROW(-20), once=True)
    ev(208, ("Les gens de l'est", "People from the East"),
       ("Deux cents familles campent au pied du rempart. Des tisserands, disent-ils, chassés par une guerre dont personne ici n'a entendu parler. Ils ne demandent qu'un quartier et une fontaine. Mes propres tisserands sont venus ensemble, ce qui ne s'était jamais vu, m'expliquer que l'eau de cette fontaine était très mauvaise.",
        "Two hundred families are camped at the foot of the wall. Weavers, they say, driven out by a war nobody here has heard of. All they ask for is a quarter and a fountain. My own weavers came together, which had never been seen before, to explain to me that the water of that fountain is very bad."),
       [
           opt("Leur donner le quartier.", "Give them the quarter.", W(15) + GROW(40) + LOVE(-10) + stress(compassionate="-medium", paranoid="medium"), 50),
           opt("Un quartier hors les murs, et les mêmes prix pour tous.", "A quarter outside the walls, and the same prices for all.", W(10) + GROW(20) + V(5), 50),
           opt("Dix familles. Les meilleures.", "Ten families. The best.", W(5) + GROW(10) + stress(compassionate="medium"), 30),
       ], left=("root", "thinking"), right=("scope:helper", "admiration"), theme="stewardship", bg="ep3_city_gate", trigger=T, immediate=HL, once=True)

    ev(281, ("La première pierre", "The First Stone"),
       ("Il y a du monde. C'est la première fois que je le remarque : du monde qui ne vient pas pour moi, qui passe, qui se dispute, qui cherche une adresse. [helper.GetFirstName|U] a tendu une corde entre quatre piquets, là où il n'y avait que des chiens. « Un marché couvert, dit-il, ou une grande mosquée. Il n'y a pas la place pour les deux cette année. »",
        "There are people. It is the first time I have noticed: people who have not come for me, who pass by, quarrel, look for an address. [helper.GetFirstName|U] has stretched a rope between four stakes, where there used to be only dogs. \"A covered market,\" he says, \"or a great mosque. There is no room for both this year.\""),
       [
           opt("Le marché.", "The market.", pay("medium") + W(10) + "capital_county = { change_prosperity_level = 1 }\n" + V(10) + step(3), 50),
           opt("La mosquée, et des boutiques contre son mur.", "The mosque, with shops against its wall.", pay("medium") + W(10) + GROW(50) + "add_piety = medium_piety_gain\n" + LOVE(10) + step(3), 50),
       ], left=("root", "survey"), right=("scope:helper", "personality_content"), theme="stewardship", bg="terrain", trigger=T, immediate=HL)
    ev(282, ("La ville déborde", "The City Overflows"),
       ("Le rempart est trop petit. On bâtit dessus, contre, dessous. Un géographe de passage a compté nos bains, en a trouvé onze, et a écrit « une trentaine », parce que cela sonnait mieux. Le suzerain et les voisins ont lu le géographe. [helper.GetFirstName|U] propose de démolir la muraille et d'en construire une plus loin. C'est beaucoup d'argent pour abriter des gens qui ne sont pas encore nés.",
        "The wall is too small. People build on it, against it, under it. A passing geographer counted our baths, found eleven, and wrote \"some thirty,\" because it sounded better. My betters and my neighbors have read the geographer. [helper.GetFirstName|U] proposes pulling down the rampart and building another farther out. It is a great deal of money to shelter people who have not been born yet."),
       [
           opt("Abattre le mur. Ils naîtront.", "Pull down the wall. They will be born.", pay("major") + W(20) + "capital_county = { change_prosperity_level = 1 }\n" + V(15) + step(3), 45, poor("major"), can_pay("major")),
           opt("Des faubourgs, avec leurs propres portes.", "Suburbs, with their own gates.", W(10) + HOLD(-10) + GROW(50) + step(3), 50),
       ], left=("root", "survey"), right=("scope:helper", "admiration"), theme="stewardship", bg="ep3_city_gate", trigger=T, immediate=HL)
    ev(283, ("La nuit, depuis le toit", "At Night, from the Roof"),
       ("Le même toit. [helper.GetFirstName|U] a apporté son tube de verre, par superstition. On ne voit plus la campagne : des lampes, jusqu'au canal et après. Quelqu'un joue du luth, mal. Quelqu'un crie qu'il y a des gens qui travaillent demain. Je ne connais ni l'un ni l'autre. Je ne connais plus personne, dans cette ville, et tout le monde y habite.",
        "The same roof. [helper.GetFirstName|U] brought the glass tube, out of superstition. The countryside can no longer be seen: lamps, as far as the channel and beyond. Someone is playing the lute, badly. Someone shouts that some people have work tomorrow. I know neither of them. I no longer know anybody in this city, and everybody lives here."),
       [
           opt("Qu'elle vive de ses marchands.", "Let it live by its merchants.", county("oumma_goal_city_modifier", 0) + "capital_county = { change_prosperity_level = 2 }\ngive_nickname = nick_the_builder\nadd_prestige = major_prestige_gain\n" + end("city_market"), 50),
           opt("Qu'on y vienne pour apprendre.", "Let people come here to learn.", county("oumma_goal_city_modifier", 50) + cmod("oumma_goal_scholars_modifier", 60) + "add_piety = major_piety_gain\n" + end("city_scholars"), 50),
           opt("Garder ce souvenir pour moi, et descendre jouer du luth.", "Keep this memory to myself, and go down to play the lute.", county("oumma_goal_city_modifier", 50) + "add_stress = major_stress_loss\ndynasty ?= { add_dynasty_prestige = medium_dynasty_prestige_gain }\n" + end("city_quiet"), 30),
       ], left=("root", "personality_content"), right=("scope:helper", "drink"), theme="realm", bg="fp3_courtyard_night", trigger=T, immediate=HL)


def justice():
    ev = S.ev
    T = GT + alive("helper")
    J = ("scope:helper", "personality_honorable")
    ev(300, ("La cloche", "The Bell"),
       ("On raconte qu'un roi de Perse fit pendre une cloche à son palais, et qu'un jour ce fut un âne qui tira la corde, vieux et galeux, chassé par son maître. Le roi rendit justice à l'âne. J'ai fait pendre une cloche. Le premier jour, des enfants. Le deuxième, encore des enfants. Le troisième, à la nuit, un seul coup, très léger, et des pas qui s'éloignent en courant.",
        "They say a king of Persia hung a bell on his palace, and that one day it was a donkey that pulled the rope, old and mangy, turned out by its master. The king gave justice to the donkey. I had a bell hung. The first day, children. The second, children again. The third, after dark, a single stroke, very light, and footsteps running away."),
       [
           opt("Courir après.", "Run after them.", W(10) + flag("bell_girl") + stress(lazy="medium", compassionate="-minor"), 55),
           opt("Laisser une lampe sous la cloche, et personne à côté.", "Leave a lamp under the bell, and nobody beside it.", W(10) + LOVE(5) + flag("bell_girl"), 50),
           opt("Décrocher la corde des enfants. Trop de bruit.", "Take the rope down. Too much noise.", W(-5) + "add_stress = minor_stress_loss\n", 10),
       ], left=("root", "interested"), theme="stewardship", bg="courtyard", trigger=T, immediate=HL, once=True)
    ev(301, ("Celle qui avait sonné", "The One Who Rang"),
       ("Elle a douze ans, peut-être treize. Elle parle au sol. Son père est mort, son oncle garde le champ, le puits, et bientôt elle, qu'il marie à la fin du mois à un homme qu'elle décrit en un seul mot : vieux. L'oncle est un notable. Il soupe chez moi à chaque fête et rit à mes histoires. [helper.GetFirstName|U] rappelle que la part de l'orpheline est inscrite dans le Livre, noir sur blanc, et que nul n'a besoin de moi pour la lire.",
        "She is twelve, perhaps thirteen. She speaks to the floor. Her father is dead; her uncle keeps the field, the well, and before long her too, whom he will marry off at the end of the month to a man she describes in one word: old. The uncle is a notable. He dines with me at every feast and laughs at my stories. [helper.GetFirstName|U] recalls that the orphan's share is written in the Book, in black and white, and that nobody needs me in order to read it."),
       [
           opt("Le champ, le puits, et elle décidera pour le reste, plus tard.", "The field, the well, and the rest will be her decision, later.", W(15) + LOVE(10) + V(10) + "add_piety = medium_piety_gain\n" + flag("orphan") + stress(just="-major", compassionate="-major"), 60),
           opt("Parler à l'oncle, entre gens du monde.", "Have a word with the uncle, as people of quality.", S.duel(301, "b", "diplomacy", "medium_skill_rating",
               ("Il rend le champ et garde la face", "He returns the field and keeps face", W(15) + flag("orphan")), ("Il rit. Vous connaissez ce rire : c'est celui de vos dîners.", "He laughs. You know that laugh: it is the one from your dinners.", W(-5) + "add_stress = medium_stress_gain\n")), 40),
           opt("C'est une affaire de famille.", "It is a family matter.", W(-15) + stress(just="major", compassionate="major", callous="-minor"), 10),
       ], left=("root", "personality_compassionate"), right=J, theme="stewardship", bg=B, trigger=T + has("bell_girl"), immediate=HL, once=True)
    ev(302, ("Le poids de la province", "The Weight of the Province"),
       ("Un paysan a apporté deux pierres. L'une vient du marché, l'autre du bureau de l'impôt ; elles portent le même chiffre. Il les a mises dans mes mains, et il a attendu. Celle de l'impôt est plus lourde. Pas de beaucoup : un vingtième. Un vingtième du blé de toute une province, chaque année, depuis au moins trois gouverneurs.",
        "A peasant brought two stones. One comes from the market, the other from the tax office; they bear the same number. He put them in my hands, and waited. The one from the tax office is heavier. Not by much: a twentieth. A twentieth of the wheat of an entire province, every year, through at least three governors."),
       [
           opt("Briser la pierre. Et rendre trois ans.", "Break the stone. And give back three years.", pay("medium") + W(25) + LOVE(20) + V(10) + stress(just="-major", greedy="major"), 45, poor("medium"), can_pay("medium")),
           opt("Briser la pierre.", "Break the stone.", W(15) + LOVE(10) + stress(just="-minor"), 55),
           opt("Demander au paysan qui d'autre est au courant.", "Ask the peasant who else knows.", W(-15) + "add_gold = medium_gold_value\n" + stress(just="major", honest="medium", deceitful="-minor"), 10),
       ], left=("root", "disbelief"), right=J, theme="stewardship", bg="farmland", trigger=T, immediate=HL, once=True)
    ev(303, ("La plainte contre moi", "The Complaint Against Me"),
       ("L'huissier a lu la requête suivante d'une voix de plus en plus basse. Elle me vise. Un mur de mon jardin mange deux coudées du terrain d'un tisserand juif, qui a apporté l'acte de son grand-père. [helper.GetFirstName|U] m'a prié, très calmement, de quitter le siège du juge et d'aller m'asseoir à côté du tisserand. Personne ne respirait.",
        "The usher read the next petition in an ever lower voice. It is directed at me. A wall of my garden eats two cubits of land belonging to a Jewish weaver, who has brought his grandfather's deed. [helper.GetFirstName|U] asked me, very calmly, to leave the judge's seat and go and sit beside the weaver. Nobody was breathing."),
       [
           opt("Aller m'asseoir à côté du tisserand.", "Go and sit beside the weaver.", W(25) + LOVE(10) + "add_prestige = minor_prestige_loss\n" + legit("medium_legitimacy_gain") + stress(humble="-major", arrogant="major", just="-medium"), 50),
           opt("Reculer le mur sans procès. Le double, s'il le veut.", "Move the wall without a trial. Twice as far, if he likes.", W(10) + "remove_short_term_gold = minor_gold_value\n", 50),
           opt("Remplacer le cadi.", "Replace the judge.", W(-20) + "add_tyranny = medium_tyranny_gain\n" + "scope:helper = { add_opinion = { target = root modifier = betrayed_me_opinion opinion = -50 } }\n" + stress(just="major", arrogant="-medium"), 5),
       ], left=("root", "shock"), right=J, theme="stewardship", bg="council_chamber", trigger=T, immediate=HL, once=True)
    ev(304, ("Mon propre sang", "My Own Blood"),
       ("La plaignante est une potière. Celui qu'elle accuse a cassé son étal à cheval, un soir, en riant, et lui a jeté une pièce. Il porte mon nom. Il a ce demi-sourire que nous avons tous. Il attend que je dise quelque chose de drôle.",
        "The plaintiff is a potter. The one she accuses rode through her stall one evening, laughing, and tossed her a coin. He bears my name. He has that half-smile we all have. He is waiting for me to say something funny."),
       [
           opt("Qu'il travaille à l'étal jusqu'à ce que tout soit remplacé.", "Let him work at the stall until everything is replaced.", W(20) + LOVE(15) + "add_prestige = medium_prestige_loss\n" + flag("potter") + stress(just="-major"), 55),
           opt("Payer la potière, et le gronder à la maison.", "Pay the potter, and scold him at home.", pay("minor") + W(5) + stress(just="medium"), 45, poor("minor"), can_pay("minor")),
           opt("Dire quelque chose de drôle.", "Say something funny.", W(-20) + LOVE(-15) + "add_stress = minor_stress_loss\n" + stress(just="major", compassionate="medium"), 10),
       ], left=("root", "shame"), theme="family", bg=B, trigger=T + "house ?= { any_house_member = { count >= 2 } }", immediate=HL, once=True)
    ev(305, ("Une cruche", "A Jug"),
       ("Il a mis cinq mois à remplacer trente cruches ; les vingt premières fuyaient. Ce matin, la potière est venue sonner, non pour se plaindre, mais pour demander si elle pouvait le garder encore un peu. Mon parent était derrière elle, de la terre jusqu'aux coudes. Le demi-sourire avait changé de côté.",
        "It took him five months to replace thirty jugs; the first twenty leaked. This morning the potter came to ring the bell, not to complain, but to ask whether she could keep him a little longer. My kinsman stood behind her, clay up to his elbows. The half-smile had changed sides."),
       [
           opt("Qu'il finisse son apprentissage.", "Let him finish his apprenticeship.", W(10) + LOVE(5) + "add_stress = medium_stress_loss\n", 60),
           opt("Boire dans la vingt et unième, devant toute la cour.", "Drink from the twenty-first, before the whole court.", W(10) + "add_prestige = minor_prestige_gain\n", 50),
       ], left=("root", "laugh"), theme="family", bg="courtyard", trigger=T + has("potter"), immediate=HL, once=True)
    ev(306, ("Deux serments", "Two Oaths"),
       ("Un mort au bord du canal. Deux villages, deux versions, cinquante hommes de chaque côté prêts à jurer sur ce qu'ils n'ont pas vu. La coutume compte les serments ; [helper.GetFirstName|U] préférerait compter les traces de pas. « Si vous suivez la coutume, un innocent paiera, mais ils rentreront chez eux ce soir. »",
        "A dead man by the channel. Two villages, two accounts, fifty men on each side ready to swear to what they did not see. Custom counts the oaths; [helper.GetFirstName|U] would rather count the footprints. \"If you follow custom, an innocent man will pay, but they will all go home tonight.\""),
       [
           opt("Compter les traces de pas.", "Count the footprints.", S.duel(306, "a", "learning", "medium_skill_rating",
               ("Un boiteux. Il n'y en a qu'un.", "A man with a limp. There is only one.", W(20) + LOVE(10)), ("La pluie est passée avant vous", "The rain got there before you", W(5) + HOLD(-10))), 50),
           opt("Compter les serments, et payer moi-même le prix du sang.", "Count the oaths, and pay the blood price myself.", pay("medium") + W(15) + HOLD(10) + LOVE(10), 45, poor("medium"), can_pay("medium")),
           opt("Compter les serments.", "Count the oaths.", HOLD(10) + W(-5) + stress(just="medium"), 30),
       ], left=("root", "thinking"), right=J, theme="stewardship", bg="bp3_riverside", trigger=T, immediate=HL, once=True)
    ev(307, ("À cheval sous la neige", "On Horseback in the Snow"),
       ("Il neige, personne ne viendra. C'est justement ce que dit l'histoire de cet émir de Boukhara, qui montait à cheval les jours de tempête et attendait seul, au milieu de la place, parce que les gens qui viennent par ce temps-là n'ont vraiment pas d'autre recours. [helper.GetFirstName|U] a déjà mis son manteau. Je n'avais encore rien dit.",
        "It is storming; nobody will come. That is exactly what they tell of an emir of Bukhara, who would mount his horse on days of snow and wait alone in the middle of the square, because people who come in such weather truly have nowhere else to turn. [helper.GetFirstName|U] already has a coat on. I had not said anything yet."),
       [
           opt("Attendre, sur la place.", "Wait, in the square.", S.chances(307, "a", (70, "", "Une vieille femme arrive à midi. Elle marche depuis la veille.", "An old woman arrives at noon. She has been walking since the day before.", W(20) + LOVE(10)),
               (30, "", "Personne. Mais toute la ville vous a vu attendre.", "Nobody. But the whole town saw you wait.", W(10) + LOVE(15) + "add_stress = minor_stress_gain\n")), 55),
           opt("Envoyer le cadi, avec mon cheval.", "Send the judge, on my horse.", W(5) + like("helper", "respect", 15), 35),
           opt("Il neige.", "It is snowing.", W(-5) + "add_stress = minor_stress_loss\n", 15),
       ], left=("root", "personality_honorable"), right=("scope:helper", "idle"), theme="stewardship", bg="courtyard", trigger=T + "current_date >= 907.1.1", immediate=HL, once=True)

    ev(381, ("Deux matins par semaine", "Two Mornings a Week"),
       ("Le banc est usé. Les gens s'y assoient d'eux-mêmes, dans l'ordre d'arrivée, un officier après une lavandière. [helper.GetFirstName|U] propose de fixer les jours et de les faire crier dans les villages : le lundi et le jeudi, sans intermédiaire, sans cadeau. « Vos officiers vont détester cela. » Il l'a dit comme on annonce le beau temps.",
        "The bench is worn. People sit on it of their own accord, in order of arrival, an officer after a washerwoman. [helper.GetFirstName|U] proposes fixing the days and having them cried in the villages: Mondays and Thursdays, no go-between, no gift. \"Your officers will hate this.\" It was said the way one announces fine weather."),
       [
           opt("Lundi et jeudi. Sans exception.", "Monday and Thursday. No exceptions.", W(10) + cmod("oumma_goal_bench_modifier", 40) + LOVE(10) + V(10) + step(), 60),
           opt("Lundi. Le jeudi, je chasse.", "Monday. On Thursdays, I hunt.", W(5) + LOVE(5) + "add_stress = minor_stress_loss\n" + step(), 40),
       ], left=("root", "throne_room_ruler"), right=J, theme="stewardship", bg="council_chamber", trigger=T, immediate=HL)
    ev(382, ("Ils viennent d'ailleurs", "They Come from Elsewhere"),
       ("L'homme n'est pas d'ici. Il a traversé deux provinces pour se plaindre d'un seigneur qui n'est pas moi, devant un banc qui n'est pas le sien. Je n'ai aucun droit de l'entendre. Il le sait. Il a mis ses meilleures sandales. Derrière lui, dans la rue, il y en a quatre autres, avec la même poussière.",
        "The man is not from here. He crossed two provinces to complain of a lord who is not me, before a bench that is not his. I have no right to hear him. He knows it. He wore his best sandals. Behind him, in the street, there are four more, with the same dust on them."),
       [
           opt("L'entendre, et écrire à son seigneur, poliment, avec les faits.", "Hear him, and write to his lord, politely, with the facts.", W(15) + V(25) + "add_prestige = medium_prestige_gain\n" + step() + stress(just="-medium"), 50),
           opt("L'héberger, le nourrir, et lui dire la vérité : je ne peux rien.", "Lodge him, feed him, and tell him the truth: I can do nothing.", W(5) + "add_piety = medium_piety_gain\n" + step() + stress(just="minor", honest="-minor"), 45),
       ], left=("root", "worry"), right=J, theme="diplomacy", bg=B, trigger=T, immediate=HL)
    ev(383, ("Le silence de la cloche", "The Bell's Silence"),
       ("La cloche n'a pas sonné depuis quarante jours. J'ai d'abord cru qu'on avait volé la corde. [helper.GetFirstName|U] m'a emmené voir : la corde est là, et une hirondelle a fait son nid dans la cloche. On m'explique que les gens règlent leurs affaires entre eux, à présent, en disant : « Sinon, on ira sonner. »",
        "The bell has not rung in forty days. At first I thought someone had stolen the rope. [helper.GetFirstName|U] took me to see: the rope is there, and a swallow has built its nest in the bell. I am told that people now settle matters among themselves, by saying: \"Otherwise, we will go and ring.\""),
       [
           opt("Que l'on n'y touche pas avant l'automne.", "Let nobody touch it before autumn.", cmod("oumma_goal_just_modifier", 60) + "give_nickname = nick_the_just\n" + LOVE(20) + "add_piety = major_piety_gain\n" + end("just"), 60),
           opt("Écrire tout cela, pour ceux qui viendront après.", "Write all this down, for those who will come after.", "house = { add_house_modifier = { modifier = oumma_goal_house_modifier years = 60 } }\n" + cmod("oumma_goal_just_modifier", 60) + "dynasty ?= { add_dynasty_prestige = medium_dynasty_prestige_gain }\n" + end("just_book"), 50),
       ], left=("root", "personality_content"), right=J, theme="stewardship", bg="courtyard", trigger=T, immediate=HL)


def house():
    ev = S.ev
    T = GT + alive("helper") + alive("rival")
    R = ("scope:rival", "personality_cynical")
    I = HL + RV
    ev(400, ("Le cheval", "The Horse"),
       ("[helper.GetFirstName|U] a fini par le dire, un soir, en croyant parler toute seule : le cheval, c'est nous. Nous ne l'avions pas prêté ; nous l'avions volé, il était revenu tout seul chez eux, et mon arrière-grand-père a juré jusqu'à sa mort que c'était un prêt. Il y a eu onze morts pour ce cheval. Il s'appelait Brise.",
        "[helper.GetFirstName|U] said it at last, one evening, thinking nobody was listening: the horse was our doing. We never lent it; we had stolen it, it went home to them by itself, and my great-grandfather swore until his death that it had been a loan. Eleven people have died over that horse. Its name was Breeze."),
       [
           opt("Personne ne doit le savoir.", "Nobody must know.", W(5) + flag("horse_secret") + "add_stress = minor_stress_gain\n" + stress(honest="medium"), 45),
           opt("Leur envoyer un poulain. Sans explication.", "Send them a foal. Without explanation.", W(5) + V(-15) + "scope:rival = { add_opinion = { target = root modifier = pleased_opinion opinion = 25 } }\n" + flag("foal") + stress(vengeful="medium", forgiving="-medium"), 40),
           opt("Onze morts, c'est onze morts. Le cheval n'y change rien.", "Eleven dead is eleven dead. The horse changes nothing.", W(10) + V(5) + stress(vengeful="-minor"), 40),
       ], left=("root", "disbelief"), right=("scope:helper", "shame"), theme="family", bg="bedchamber", trigger=T + has("knows_truth"), immediate=I, once=True)
    ev(401, ("La rue du milieu, un jeudi", "The Middle Street, on a Thursday"),
       ("Un apprenti de chez nous a craché. Un apprenti de chez eux a prétendu que c'était dans sa direction. À midi il y avait quarante hommes dans la rue avec des outils, tenus d'une façon qui n'était pas celle du métier. [rival.GetTitledFirstName|U] se trouvait là, à sa fenêtre louée, une grappe de raisin à la main. Nous nous sommes regardés par-dessus les têtes.",
        "One of our apprentices spat. One of theirs claimed it was in his direction. By noon there were forty men in the street with tools, held in ways that had nothing to do with their trades. [rival.GetTitledFirstName|U] happened to be there, at a rented window, a bunch of grapes in hand. We looked at each other over their heads."),
       [
           opt("Descendre dans la rue, sans arme, et marcher au milieu.", "Go down into the street, unarmed, and walk down the middle.", S.duel(401, "a", "prowess", "decent_skill_rating",
               ("Ils s'écartent. Quelqu'un ramasse un marteau tombé et s'excuse.", "They step aside. Someone picks up a fallen hammer and apologizes.", W(15) + "add_prestige = medium_prestige_gain\n"), ("Une pierre part. Puis d'autres.", "A stone flies. Then others.", W(5) + HOLD(-10) + "increase_wounds_effect = { REASON = fight }\n")) + stress(craven="medium"), 40),
           opt("Lever la main, et laisser faire.", "Raise a hand, and let it happen.", W(10) + V(15) + HOLD(-10) + "add_dread = medium_dread_gain\n" + "scope:rival = { add_opinion = { target = root modifier = angry_opinion opinion = -20 } }\n", 35),
           opt("Acheter tout le raisin du marché, et leur en faire porter.", "Buy every grape in the market, and have them brought over.", W(5) + V(-10) + stress(wrathful="minor"), 40),
       ], left=("root", "personality_bold"), right=R, theme="war", bg="alley_day", trigger=T, immediate=I, once=True)
    ev(402, ("Les clients", "The Clients"),
       ("Ici, on n'a pas des amis, on a des clients. Le boucher, les porteurs, les deux frères du bain : chacun mange chez une maison et se bat pour elle. Ceux d'en face paient mieux cette année. Le boucher est venu me l'apprendre lui-même, en pleurant, avec un gigot d'adieu.",
        "Here one does not have friends, one has clients. The butcher, the porters, the two brothers from the bathhouse: each eats at one house's table and fights for it. The ones across the way are paying better this year. The butcher came to tell me so himself, weeping, with a farewell leg of lamb."),
       [
           opt("Doubler. Pour tous.", "Double it. For everyone.", pay("medium") + W(20) + cmod("oumma_goal_allies_modifier", 15) + V(10), 45, poor("medium"), can_pay("medium")),
           opt("Partager le gigot avec lui. Il restera.", "Share the lamb with him. He will stay.", S.duel(402, "b", "diplomacy", "decent_skill_rating",
               ("Il reste, et il parle beaucoup", "He stays, and he talks a great deal", W(15) + flag("butcher")), ("Il finit le gigot et s'en va", "He finishes the lamb and leaves", W(-5))), 50),
           opt("Qu'il parte. Et qu'il écoute, là-bas.", "Let him go. And let him listen, over there.", W(10) + flag("butcher") + stress(honest="minor", deceitful="-minor"), 45),
       ], left=("root", "personality_cynical"), right=("scope:helper", "disapproval"), theme="diplomacy", bg="feast", trigger=T, immediate=I, once=True)
    ev(403, ("Ce que dit le boucher", "What the Butcher Says"),
       ("Le boucher livre maintenant les deux maisons, ce qui fait de lui l'homme le mieux renseigné de la région. Il a vu, dans la cuisine de [rival.GetFirstName], des lettres que l'on brûlait. Il en a sauvé un coin, sous un foie de veau. Il est question d'une somme, d'un juge, et d'un terrain qui n'a jamais été à eux.",
        "The butcher now supplies both houses, which makes him the best-informed man in the region. In [rival.GetFirstName]'s kitchen he saw letters being burned. He saved a corner of one, under a calf's liver. It mentions a sum, a judge, and a plot of land that was never theirs."),
       [
           opt("Garder ce coin de lettre très précieusement.", "Keep that corner of a letter very carefully.", "if = {\n\tlimit = {\n\t\tcan_add_hook = {\n\t\t\ttarget = scope:rival\n\t\t\ttype = threat_hook\n\t\t}\n\t}\n\tadd_hook = {\n\t\ttype = threat_hook\n\t\ttarget = scope:rival\n\t}\n}\n" + W(10) + stress(honest="minor"), 55),
           opt("Le faire lire au marché.", "Have it read out in the market.", W(15) + V(10) + "scope:rival = {\n\tadd_prestige = medium_prestige_loss\n\tadd_opinion = { target = root modifier = hate_opinion opinion = -40 }\n}\n", 35),
           opt("Le lui rendre, dans un joli coffret.", "Return it, in a pretty box.", V(-20) + W(5) + "add_prestige = medium_prestige_gain\n" + "scope:rival = { add_opinion = { target = root modifier = respect_opinion opinion = 25 } }\n" + flag("foal"), 30),
       ], left=("root", "scheme"), right=("scope:helper", "schadenfreude"), theme="intrigue", bg="study", trigger=T + has("butcher"), immediate=I, once=True)
    ev(404, ("Le mariage du tisserand", "The Weaver's Wedding"),
       ("Un tisserand de notre côté de la rue épouse la fille d'un teinturier de l'autre côté. Ils ne nous ont rien demandé. Ils ont juste mis une table au milieu, exactement au milieu, et invité tout le monde. Il y a une place vide à ma hauteur, et une autre en face. [rival.GetFirstName|U] regarde la place vide depuis un long moment.",
        "A weaver from our side of the street is marrying a dyer's daughter from the other side. They asked us nothing. They simply set a table in the middle, exactly in the middle, and invited everyone. There is an empty place on my side, and another across from it. [rival.GetFirstName|U] has been looking at the empty place for quite some time."),
       [
           opt("M'asseoir.", "Sit down.", W(5) + V(-20) + LOVE(10) + "scope:rival = { add_opinion = { target = root modifier = pleased_opinion opinion = 20 } }\n" + flag("foal") + stress(vengeful="medium", gregarious="-minor"), 45),
           opt("Envoyer un cadeau plus gros que le leur.", "Send a bigger gift than theirs.", pay("minor") + W(10) + LOVE(5), 45, poor("minor"), can_pay("minor")),
           opt("Rappeler au tisserand qui lui a prêté son métier.", "Remind the weaver who lent him his loom.", W(5) + LOVE(-15) + HOLD(5) + stress(compassionate="medium"), 15),
       ], left=("root", "thinking"), right=R, theme="friendly", bg="feast", trigger=T, immediate=I, once=True)
    ev(405, ("Le douzième", "The Twelfth"),
       ("On l'a trouvé dans le canal : un garçon de chez nous, dix-neuf ans, qui livrait des lampes. Personne n'a rien vu. [helper.GetFirstName|U] a sorti un vieux bout de tissu taché que je n'avais jamais vu et l'a posé sur la table, sans un mot. La mère du garçon, elle, demande seulement qui l'a tué. Pas de quelle maison : qui.",
        "He was found in the channel: a boy of ours, nineteen, who delivered lamps. Nobody saw anything. [helper.GetFirstName|U] brought out an old stained piece of cloth I had never seen and laid it on the table, without a word. The boy's mother asks only who killed him. Not which house: who."),
       [
           opt("Un des leurs. N'importe lequel.", "One of theirs. Any one.", W(15) + V(20) + "add_dread = medium_dread_gain\n" + "scope:rival = { add_opinion = { target = root modifier = hate_opinion opinion = -40 } }\n" + flag("blood") + stress(compassionate="major", vengeful="-medium", just="medium"), 35, "ai_value_modifier = { ai_vengefulness = 0.4 }"),
           opt("Le prix du sang, cent chameaux, et je veux un nom.", "The blood price, a hundred camels, and I want a name.", S.duel(405, "b", "diplomacy", "medium_skill_rating",
               ("Un nom, et quatre-vingt-dix-neuf chameaux", "A name, and ninety-nine camels", W(15) + "add_gold = medium_gold_value\n" + V(-10)), ("On vous propose dix chèvres", "You are offered ten goats", W(-5) + "add_prestige = minor_prestige_loss\n")), 45),
           opt("Aller voir la mère. Sans escorte.", "Go to see the mother. Without an escort.", W(5) + LOVE(10) + "add_stress = medium_stress_gain\n" + V(-10) + stress(compassionate="-major"), 40),
       ], left=("root", "grief"), right=("scope:helper", "anger"), theme="death", bg="bp3_riverside", trigger=T, immediate=I, once=True)
    ev(406, ("Un poète à louer", "A Poet for Hire"),
       ("Un poète est arrivé avec une satire contre [rival.GetFirstName]. Quarante vers, et le nez du chef de la maison d'en face y tient à lui seul la moitié. Elle est excellente. Elle se retient toute seule. Le poète précise qu'il en a une autre, sur moi, tout aussi bonne, et qu'il n'a encore vendu ni l'une ni l'autre.",
        "A poet has arrived with a satire against [rival.GetFirstName]. Forty lines, half of them devoted to the nose of the head of the house across the way. It is excellent. It sticks in the mind unaided. The poet adds that he has another one, about me, just as good, and that he has not sold either of them yet."),
       [
           opt("Acheter les deux.", "Buy both.", pay("minor") + W(15) + "scope:rival = { add_prestige = medium_prestige_loss }\n", 50, poor("minor"), can_pay("minor")),
           opt("Acheter la mienne, et la réciter moi-même au dîner.", "Buy mine, and recite it myself at dinner.", W(10) + "add_prestige = medium_prestige_gain\n" + stress(humble="-medium", arrogant="medium"), 40),
           opt("Le mettre à la porte.", "Show him the door.", W(-5) + "add_prestige = medium_prestige_loss\n", 15),
       ], left=("root", "laugh"), right=("scope:helper", "schadenfreude"), theme="court", bg="throne_room", trigger=T, immediate=I, once=True)
    ev(407, ("Le puits de Brise", "Breeze's Well"),
       ("Le messager est revenu avec une bride neuve, vide, et une lettre de [rival.GetFirstName] : « Nous connaissions l'histoire. Nous l'avons toujours connue. Mon arrière-grand-père disait que le cheval était revenu parce que vous le nourrissiez trop. » En dessous, d'une autre encre : « Nous gardons celui-ci. »",
        "The messenger came back with a new bridle, empty, and a letter from [rival.GetFirstName]: \"We knew the story. We have always known it. My great-grandfather used to say the horse came home because you overfed it.\" And below, in a different ink: \"We are keeping this one.\""),
       [
           opt("Relire la lettre deux fois.", "Read the letter twice.", W(15) + V(-15) + "scope:rival = { add_opinion = { target = root modifier = trust_opinion opinion = 25 } }\n" + flag("trust") + stress(vengeful="minor", trusting="-minor"), 55),
           opt("Ils se moquent de nous.", "They are mocking us.", W(10) + V(10) + stress(paranoid="-minor"), 30),
       ], left=("root", "reading"), right=("scope:rival", "laugh"), theme="friendly", bg="study", trigger=T + has("foal"), immediate=I, once=True)

    ev(481, ("Compter ses gens", "Counting One's People"),
       ("Avant une querelle sérieuse, on compte. Pas les épées : les tables. Qui viendrait, qui enverrait un cousin, qui serait malade ce jour-là. [helper.GetFirstName|U] récite les noms ; je déplace des pois chiches. À la fin, notre tas n'est pas ridicule.",
        "Before a serious quarrel, one counts. Not swords: tables. Who would come, who would send a cousin, who would be ill that day. [helper.GetFirstName|U] recites the names; I move chickpeas. In the end our pile is not ridiculous."),
       [
           opt("Fêter cela, portes ouvertes, que l'on nous entende d'en face.", "Celebrate, doors open, so they hear us across the way.", pay("minor") + W(10) + V(10) + cmod("oumma_goal_allies_modifier", 20) + step(), 50, poor("minor"), can_pay("minor")),
           opt("Ranger les pois chiches. Ne rien dire.", "Put away the chickpeas. Say nothing.", W(5) + V(-10) + step(), 50),
       ], left=("root", "chess_cocky"), right=("scope:helper", "storyteller"), theme="martial", bg="bp1_relaxing_room_mena", trigger=GT + alive("helper"), immediate=HL)
    ev(482, ("Face à face", "Face to Face"),
       ("Nous nous sommes trouvés seuls au bain, [rival.GetFirstName] et moi, ce que les deux frères qui le tiennent jurent n'avoir pas fait exprès. Pas d'escorte, pas de couleurs, deux serviettes. Il y a eu un très long silence. « Vous avez les moyens, maintenant, a fini par dire une voix dans la vapeur. Qu'est-ce que vous voulez, au juste ? » C'est une question que personne, dans ma famille, ne s'était posée depuis un siècle.",
        "We found ourselves alone in the bathhouse, [rival.GetFirstName] and I, which the two brothers who run it swear they did not arrange. No escort, no colors, two towels. There was a very long silence. \"You have the means now,\" a voice said at last through the steam. \"What exactly do you want?\" It is a question nobody in my family had asked in a century."),
       [
           opt("Que cela finisse.", "For it to end.", W(10) + V(-20) + flag("trust") + step(), 45),
           opt("Votre ville.", "Your town.", W(15) + V(20) + "scope:rival = { add_opinion = { target = root modifier = scared_opinion opinion = -20 } }\n" + step() + stress(ambitious="-minor"), 45),
       ], left=("root", "personality_rational"), right=R, theme="diplomacy", bg="bath_house", trigger=GT + alive("rival"), immediate=I)
    ev(483, ("La fin de la querelle", "The End of the Quarrel"),
       ("[helper.GetFirstName|U] a posé sur la table le tissu taché, la bride, et la clé d'une boutique de la rue du milieu. « Choisis, dit-elle. J'ai porté tout cela assez longtemps. »",
        "[helper.GetFirstName|U] laid on the table the stained cloth, the bridle, and the key of a shop on the middle street. \"Choose,\" she says. \"I have carried all this long enough.\""),
       [
           opt("La clé : une seule maison, par alliance.", "The key: one house, by alliance.", "scope:rival = {\n\tadd_opinion = { target = root modifier = trust_opinion opinion = 50 }\n}\nif = {\n\tlimit = { NOT = { is_allied_to = scope:rival } }\n\tcreate_alliance = {\n\t\ttarget = scope:rival\n\t\tallied_through_owner = root\n\t\tallied_through_target = scope:rival\n\t}\n}\n" + cmod("oumma_goal_town_modifier", 40) + LOVE(20) + "add_piety = medium_piety_gain\n" + stress(forgiving="-major", vengeful="major") + end("peace"), 50, "", has("trust")),
           opt("La bride : que notre suzerain juge, une fois pour toutes.", "The bridle: let our liege judge it, once and for all.", S.duel(483, "b", "diplomacy", "medium_skill_rating",
               ("Ils paieront, et ils fermeront leurs boutiques chez vous", "They will pay, and close their shops in your town", "add_gold = major_gold_value\n" + cmod("oumma_goal_town_modifier", 30)), ("Le jugement vous donne tort, avec des mots très aimables", "The judgment goes against you, in very kind words", "add_prestige = medium_prestige_loss\nremove_short_term_gold = medium_gold_value\n")) + end("judgment"), 40, "", "oumma_goal_has_liege_trigger = yes\nliege ?= {\n\topinion = {\n\t\ttarget = root\n\t\tvalue >= 20\n\t}\n}\n"),
           opt("Le tissu : la guerre, pour leur ville.", "The cloth: war, for their town.", "oumma_goal_house_war_effect = yes\n" + stress(vengeful="-major", compassionate="medium"), 50, "ai_value_modifier = { ai_boldness = 0.4 }", "is_at_war = no\nNOT = { is_allied_to = scope:rival }\nNOT = { has_truce = scope:rival }\nNOT = { target_is_liege_or_above = scope:rival }\n"),
           opt("Rien de tout cela. Remettre les trois objets dans le coffre.", "None of it. Put all three things back in the chest.", "add_stress = medium_stress_loss\nadd_prestige = minor_prestige_loss\n" + end("dropped"), 15),
       ], left=("root", "worry"), right=("scope:helper", "sadness"), theme="family", bg="bp1_relaxing_room_mena", trigger=T, immediate=I)
    ev(490, ("Une clé de plus", "One More Key"),
       ("Leur ville est à moi. J'ai franchi la porte dont, dans mon enfance, il était interdit d'approcher. C'est une porte ordinaire. Dans la maison de leurs ancêtres, au mur, il y a une peinture d'écurie, naïve, un peu effacée : un cheval gris, bien gras, et son nom dessous.",
        "Their town is mine. I went in by the gate that, in my childhood, we were forbidden to go near. It is an ordinary gate. In their ancestors' house, on the wall, there is a stable painting, naive, a little faded: a gray horse, well fed, with its name underneath."),
       [
           opt("Laisser la peinture où elle est.", "Leave the painting where it is.", cmod("oumma_goal_town_modifier", 40) + "add_piety = medium_piety_gain\n" + end("won"), 50),
           opt("La faire porter chez nous.", "Have it brought to our house.", cmod("oumma_goal_town_modifier", 40) + "dynasty ?= { add_dynasty_prestige = medium_dynasty_prestige_gain }\n" + stress(vengeful="-medium") + end("won"), 50),
       ], left=("root", "survey"), theme="war", bg="courtyard", trigger=GT)
    ev(491, ("Après", "Afterwards"),
       ("La guerre est finie et la rue du milieu est toujours au milieu. Il manque des gens des deux côtés. Ce matin, le boucher a livré les deux maisons, dans l'ordre habituel, sans lever les yeux.",
        "The war is over and the middle street is still in the middle. There are people missing on both sides. This morning the butcher made his deliveries to both houses, in the usual order, without raising his eyes."),
       [
           opt("Mes enfants auront la même histoire que moi.", "My children will have the same story as I did.", "add_prestige = medium_prestige_loss\nadd_stress = medium_stress_gain\n", 50),
           opt("Payer pour leurs morts, aussi.", "Pay for their dead as well.", pay("minor") + "add_piety = medium_piety_gain\n" + LOVE(10), 50, "", can_pay("minor")),
       ], left=("root", "sadness"), theme="war", bg="alley_day", trigger="is_alive = yes")


def road():
    ev = S.ev
    T = GT + alive("helper")
    C = ("scope:helper", "personality_rational")
    ev(500, ("Le puits du nord", "The Northern Well"),
       ("À une journée au nord, il y a de l'eau, dit-on, sous douze hommes de profondeur. Le terrain appartient à une tribu qui n'appartient à personne. Leur ancien m'a reçu sous une tente ouverte et m'a servi du lait de chamelle, trois bols, comme le veut l'usage, avant de m'apprendre que la réponse était non. Puis il m'en a servi un quatrième.",
        "A day's march to the north there is water, they say, twelve men deep. The land belongs to a tribe that belongs to nobody. Their elder received me under an open tent and served me camel's milk, three bowls, as custom requires, before informing me that the answer was no. Then he served me a fourth."),
       [
           opt("Le puits sera à eux. Je ne demande que le droit de boire.", "The well will be theirs. I ask only for the right to drink.", pay("minor") + W(20) + flag("tribe_friend") + stress(greedy="minor"), 55, poor("minor"), can_pay("minor")),
           opt("Finir le quatrième bol, et raconter une histoire.", "Finish the fourth bowl, and tell a story.", S.duel(500, "b", "diplomacy", "decent_skill_rating",
               ("Au septième bol, c'est oui", "At the seventh bowl, it is yes", W(15) + flag("tribe_friend")), ("Au septième bol, c'est toujours non", "At the seventh bowl, it is still no", "add_stress = minor_stress_gain\n")), 45),
           opt("Creuser avec une escorte.", "Dig with an escort.", W(15) + V(10) + HOLD(-10) + flag("tribe_foe"), 30),
       ], left=("root", "drink"), right=C, theme="travel", bg="ep2_travel_nomad_settlement_desert", trigger=T, immediate=HL, once=True)
    ev(501, ("Ce que la tribu a vu", "What the Tribe Saw"),
       ("Un garçon de la tribu est arrivé au galop, sans selle. Des cavaliers attendent la caravane d'automne au défilé, une soixantaine, à deux jours. Il a dit cela d'un trait, puis il a demandé à voir les écuries. Son grand-père m'envoie le quatrième bol, m'a-t-il expliqué. Il pensait que je comprendrais.",
        "A boy from the tribe arrived at a gallop, without a saddle. Riders are waiting for the autumn caravan at the pass, sixty or so, two days away. He said this in one breath, then asked to see the stables. His grandfather was sending me the fourth bowl, he explained. He thought I would understand."),
       [
           opt("Prendre la tête des cavaliers.", "Lead the horsemen.", S.duel(501, "a", "martial", "medium_skill_rating",
               ("Ils attendaient des marchands. Ils ont eu tort.", "They were expecting merchants. They were mistaken.", W(25) + "add_prestige = medium_prestige_gain\n" + HOLD(10)), ("La caravane passe, mais vous y laissez des hommes", "The caravan gets through, but you leave men behind", W(10) + "increase_wounds_effect = { REASON = fight }\n")) + stress(craven="medium", brave="-minor"), 50),
           opt("Détourner la caravane par l'oued.", "Send the caravan around by the wadi.", W(15) + "add_stress = minor_stress_gain\n", 50),
           opt("Et donner un cheval au garçon.", "And give the boy a horse.", W(15) + pay("minor") + flag("tribe_blood") + stress(generous="-medium"), 45, poor("minor"), can_pay("minor")),
       ], left=("root", "marshal"), right=C, theme="martial", bg="wilderness_desert", trigger=T + has("tribe_friend"), immediate=HL, once=True)
    ev(502, ("Le puits comblé", "The Filled Well"),
       ("Ils ont mis trois mois à attendre et une nuit à le combler. Des pierres, un chameau mort, et par-dessus, bien en évidence, trois bols de bois. [helper.GetFirstName|U] en a ramassé un et l'a retourné entre ses mains. « Ils vous avaient servi, dit-il. C'est cela qu'ils ne pardonnent pas. »",
        "They waited three months and took one night to fill it in. Stones, a dead camel, and on top, in plain view, three wooden bowls. [helper.GetFirstName|U] picked one up and turned it over. \"They had served you,\" he says. \"That is the part they will not forgive.\""),
       [
           opt("Rapporter les bols. À pied.", "Take the bowls back. On foot.", W(10) + "add_prestige = medium_prestige_loss\n" + flag("tribe_friend") + stress(arrogant="major", humble="-medium"), 45),
           opt("Trouver leurs troupeaux.", "Find their herds.", W(5) + HOLD(10) + "add_dread = medium_dread_gain\nadd_gold = minor_gold_value\n" + stress(compassionate="medium"), 35),
           opt("Creuser ailleurs.", "Dig elsewhere.", W(-10), 30),
       ], left=("root", "anger"), right=C, theme="travel", bg="wilderness_desert", trigger=T + has("tribe_foe"), immediate=HL, once=True)
    ev(503, ("Un papier contre de l'or", "Paper for Gold"),
       ("Le marchand ne veut pas voyager avec quatre mille dinars. Il propose de me les laisser contre une feuille signée ; son associé, à l'autre bout de la route, présentera la feuille et sera payé. [helper.GetFirstName|U] résume : « Il vous demande si votre nom vaut quatre mille dinars à deux mois de marche. »",
        "The merchant does not want to travel with four thousand dinars. He proposes leaving them with me against a signed sheet; his partner, at the other end of the road, will present the sheet and be paid. [helper.GetFirstName|U] sums it up: \"He is asking whether your name is worth four thousand dinars at two months' march.\""),
       [
           opt("Signer.", "Sign.", W(15) + "add_gold = medium_gold_value\n" + flag("letter") + stress(trusting="-minor", paranoid="medium"), 50),
           opt("Signer, et envoyer l'or devant, sous escorte.", "Sign, and send the gold ahead, under escort.", W(10) + flag("letter_safe"), 45),
           opt("Mon nom ne voyage pas sans moi.", "My name does not travel without me.", W(-5), 20),
       ], left=("root", "thinking"), right=C, theme="stewardship", bg="gdp_mena_merchant_domicile", trigger=T, immediate=HL, once=True,
       variants=(("current_date >= 952.1.1\n",
                  "Le marchand ne veut pas voyager avec quatre mille dinars. Il propose de me les laisser contre une feuille signée ; son associé, à l'autre bout de la route, présentera la feuille et sera payé. On dit qu'à Awdaghust, au sud du désert, un homme en a vu une de quarante-deux mille. [helper.GetFirstName|U] résume : « Il vous demande si votre nom vaut quatre mille dinars à deux mois de marche. »",
                  "The merchant does not want to travel with four thousand dinars. He proposes leaving them with me against a signed sheet; his partner, at the other end of the road, will present the sheet and be paid. At Awdaghust, south of the desert, they say a man once saw one for forty-two thousand. [helper.GetFirstName|U] sums it up: \"He is asking whether your name is worth four thousand dinars at two months' march.\""),))
    ev(504, ("La feuille revient", "The Sheet Comes Back"),
       ("Un homme est là, avec ma signature. Il l'a présentée à l'autre bout de la route ; on lui a ri au nez. Il a refait tout le chemin, deux mois, et il n'est même pas en colère. Il pose la feuille sur la table et la lisse du plat de la main. La cour est pleine de marchands qui, tout à coup, ne marchandent plus.",
        "A man is here, with my signature. He presented it at the other end of the road; they laughed in his face. He came all the way back, two months, and he is not even angry. He lays the sheet on the table and smooths it with the flat of his hand. The courtyard is full of merchants who, all of a sudden, are no longer haggling."),
       [
           opt("Le double, tout de suite, devant tout le monde.", "Double, right now, in front of everyone.", pay("medium") + W(25) + "add_prestige = medium_prestige_gain\n" + stress(honest="-medium", greedy="major"), 55, "", can_pay("medium")),
           opt("Le compte exact.", "The exact sum.", "remove_short_term_gold = minor_gold_value\n" + W(10), 45),
           opt("Cette signature est un faux.", "That signature is a forgery.", W(-20) + "add_character_modifier = { modifier = oumma_goal_credit_modifier years = 10 }\n" + stress(honest="major", deceitful="-minor"), 10),
       ], left=("root", "shame"), right=C, theme="stewardship", bg="courtyard", trigger=T + has("letter"), immediate=HL, once=True)
    ev(505, ("Le prix de la route", "The Price of the Road"),
       ("Un notable de la ville propose un petit droit de passage. Presque rien, un dirham par chameau. Son voisin en propose un second, pour le premier puits. Le gardien du pont a déjà commencé. [helper.GetFirstName|U] a posé un caillou par droit sur le bât d'un chameau. L'animal s'est assis au onzième.",
        "A notable of the town proposes a small right of passage. Next to nothing, one dirham per camel. His neighbor proposes a second, for the first well. The bridge keeper has already begun. [helper.GetFirstName|U] laid one pebble per toll on a camel's packsaddle. At the eleventh, the animal sat down."),
       [
           opt("Un seul droit, à l'entrée. Le reste est du vol.", "One toll, at the entrance. The rest is theft.", W(20) + LOVE(-5) + HOLD(-5) + stress(just="-minor"), 50),
           opt("Un droit pour chacun, mais je tiens la liste.", "A toll for each, but I keep the list.", "add_gold = medium_gold_value\n" + W(-5) + LOVE(5), 35),
           opt("Demander au chameau.", "Ask the camel.", W(10) + "add_prestige = minor_prestige_gain\n", 40),
       ], left=("root", "laugh"), right=C, theme="stewardship", bg="market_east", trigger=T, immediate=HL, once=True)
    ev(506, ("Le pèlerin sans argent", "The Penniless Pilgrim"),
       ("Avec les ballots voyagent des gens. Un vieil homme va à La Mecque depuis quatre ans : il s'arrête, travaille une saison, repart. Il répare des sandales. Celles de ma garde n'ont jamais été aussi bien. [helper.GetFirstName|U] fait remarquer qu'une route où passent des pèlerins est une route où l'on hésite à voler.",
        "People travel along with the bales. An old man has been on his way to Mecca for four years: he stops, works a season, sets off again. He mends sandals. My guards' have never been so good. [helper.GetFirstName|U] points out that a road pilgrims travel is a road on which men hesitate to steal."),
       [
           opt("Une maison pour les pèlerins, à l'entrée de la ville.", "A house for pilgrims, at the entrance to the town.", pay("minor") + W(15) + "add_piety = medium_piety_gain\n" + stress(generous="-medium"), 50, poor("minor"), can_pay("minor")),
           opt("Lui offrir le voyage. Et lui commander des sandales.", "Pay for his journey. And order some sandals.", "remove_short_term_gold = minor_gold_value\n" + "add_piety = medium_piety_gain\nadd_stress = minor_stress_loss\n" + W(5), 45),
           opt("Le garder encore une saison.", "Keep him one more season.", "add_piety = minor_piety_loss\n" + W(5), 20),
       ], left=("root", "personality_compassionate"), right=C, theme="faith", bg="ep3_city_gate", trigger=T, immediate=HL, once=True)
    ev(507, ("Une quarantaine de ballots", "Some Forty Bales"),
       ("La caravane de printemps apporte de la soie, du musc, et trois hommes qui toussent sous des couvertures. Le chef de file jure que c'est la poussière. [helper.GetFirstName|U] a cessé de respirer par le nez. S'ils entrent, le marché sera superbe. S'ils n'entrent pas, ils iront le raconter partout.",
        "The spring caravan brings silk, musk, and three men coughing under blankets. The caravan leader swears it is the dust. [helper.GetFirstName|U] has stopped breathing through the nose. If they come in, the market will be superb. If they do not, they will tell everyone, everywhere."),
       [
           opt("Des tentes hors les murs, un médecin, et de la soupe. Pour tous.", "Tents outside the walls, a physician, and soup. For everyone.", pay("minor") + W(20) + stress(compassionate="-minor"), 55, poor("minor"), can_pay("minor")),
           opt("Les ballots entrent. Les hommes attendent.", "The bales come in. The men wait.", "add_gold = minor_gold_value\n" + W(5) + stress(compassionate="medium"), 35),
           opt("C'est la poussière.", "It is the dust.", S.chances(507, "c", (60, "", "C'était la poussière", "It was the dust", W(15) + "add_gold = medium_gold_value\n"), (40, "", "Ce n'était pas la poussière", "It was not the dust", W(-15) + LOVE(-20) + GROW(-50))), 25),
       ], left=("root", "worry"), right=("scope:helper", "disgust"), theme="learning", bg="ep3_city_gate", trigger=T, immediate=HL, once=True)

    ev(581, ("Le premier relais", "The First Halt"),
       ("Quatre murs autour d'une cour, une seule porte assez haute pour un chameau chargé, des cellules à l'étage, et de l'eau au centre. [helper.GetFirstName|U] a mesuré la porte avec son propre chameau, qui a refusé d'en ressortir. « C'est bon signe », affirme-t-il. Il ne reste plus qu'à prêter de l'argent aux premiers qui s'arrêteront.",
        "Four walls around a courtyard, a single gate tall enough for a laden camel, cells on the upper floor, and water in the middle. [helper.GetFirstName|U] measured the gate with a camel of his own, which refused to come out again. \"A good sign,\" he asserts. All that remains is to lend money to the first who stop here."),
       [
           opt("Prêter, à ceux qui reviendront.", "Lend, to those who will return.", pay("medium") + W(10) + GROW(40) + step(), 55),
           opt("Prêter, à qui paie le plus.", "Lend, to whoever pays most.", pay("medium") + W(5) + cmod("oumma_goal_escort_modifier", 10) + V(10) + "add_piety = minor_piety_loss\n" + step(), 40),
       ], left=("root", "survey"), right=("scope:helper", "personality_content"), theme="travel", bg="ep2_travel_settlement_desert", trigger=T, immediate=HL)
    ev(582, ("L'escorte", "The Escort"),
       ("Cent lances pour deux mille chameaux. Mes hommes ont d'abord trouvé cela indigne ; puis ils ont découvert que les marchands nourrissent bien. [helper.GetFirstName|U] a gagné trente ans sur sa selle. La route a maintenant un nom, dans les auberges, et c'est le mien. Mes voisins l'ont remarqué, car leurs auberges à eux sont vides.",
        "A hundred lances for two thousand camels. At first my men found it undignified; then they discovered that merchants feed people well. [helper.GetFirstName|U] looks thirty years younger in the saddle. The road now has a name, in the inns, and it is mine. My neighbors have noticed, for their own inns are empty."),
       [
           opt("Un droit d'escorte, le même pour tous.", "An escort due, the same for all.", W(10) + cmod("oumma_goal_escort_modifier", 30) + V(15) + step(), 50),
           opt("Partager la route avec les voisins : une étape chacun.", "Share the road with the neighbors: one stage each.", W(10) + V(-25) + "add_prestige = medium_prestige_gain\n" + step() + stress(greedy="medium", generous="-medium"), 45),
       ], left=("root", "marshal"), right=C, theme="martial", bg="wilderness_desert", trigger=T, immediate=HL)
    ev(583, ("À deux mois d'ici", "Two Months from Here"),
       ("Un voyageur m'a raconté, sans savoir à qui il parlait, qu'il avait payé un repas, au bord d'une mer que je n'ai jamais vue, avec un papier où il y avait mon nom. Le patron l'avait plié en quatre, sans même le lire, et rangé dans sa ceinture. [helper.GetFirstName|U] est sorti un moment regarder les chameaux.",
        "A traveler told me, not knowing whom he was speaking to, that he had paid for a meal, on the shore of a sea I have never seen, with a paper bearing my name. The innkeeper folded it in four without even reading it, and tucked it into his belt. [helper.GetFirstName|U] went out for a while to look at the camels."),
       [
           opt("Trois relais de plus, en pierre.", "Three more halts, in stone.", pay("major") + cmod("oumma_goal_road_modifier", 60) + "capital_county = { change_prosperity_level = 2 }\n" + end("road_stone"), 55, poor("major"), can_pay("major")),
           opt("Un comptoir à mon nom dans chaque ville de la route.", "A counting house under my name in every town along the road.", pay("medium") + cmod("oumma_goal_road_modifier", 40) + "add_gold = medium_gold_value\ndynasty ?= { add_dynasty_prestige = medium_dynasty_prestige_gain }\n" + end("road_house"), 50),
           opt("Partir, une fois, voir cette mer.", "Go, once, to see that sea.", cmod("oumma_goal_road_modifier", 30) + "add_stress = major_stress_loss\nadd_prestige = medium_prestige_gain\n" + end("road_sea"), 30),
       ], left=("root", "storyteller"), right=C, theme="travel", bg="gdp_mena_merchant_domicile", trigger=T, immediate=HL)
