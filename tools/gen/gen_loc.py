"""Génère les textes français et anglais du mod.

    python3 tools/gen/gen_loc.py
Les deux langues sont écrites côte à côte ici pour qu'aucune clé ne manque dans l'une ou l'autre.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fronts import FRONTS  # noqa: E402
from movements import ACTIONS, INDICATORS, MOVEMENTS, PHASE_RULES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
L = {}


def t(key, fr, en):
    L[key] = (fr, en)


# Fronts : table unique tools/gen/fronts.py
PH = {
    "caliphate": ("Califat universel", "Universal Caliphate",
                  "Un pouvoir central reconnu tient le front. Le calife rayonne, l'impôt rentre et les émirs obéissent.",
                  "A recognized central power holds the front. The caliph shines, taxes flow and the emirs obey."),
    "coexistence": ("Coexistence", "Coexistence",
                    "Les communautés vivent et commercent côte à côte. Les échanges enrichissent le front, mais l'autorité se relâche peu à peu.",
                    "Communities live and trade side by side. Exchange enriches the front, but authority slowly loosens."),
    "fragmentation": ("Fragmentation", "Fragmentation",
                      "Le pouvoir se brise en émirats rivaux. Les soldats se louent bon marché, les vassaux n'obéissent plus.",
                      "Power breaks into rival emirates. Soldiers are cheap to hire and vassals no longer obey."),
    "sultans": ("Sultans et guerre sainte", "Sultans and Holy War",
                "Des chefs de guerre prennent le pouvoir au nom de la foi. Les grandes armées dominent, le calife n'est plus qu'un symbole.",
                "Warlords seize power in the name of the faith. Great armies dominate and the caliph is only a symbol."),
    "crisis": ("Crise", "Crisis",
               "Invasions, révoltes et famines frappent le front. Tout vacille et les étrangers en profitent.",
               "Invasions, revolts and famine strike the front. Everything wavers and outsiders take advantage."),
    "renewal": ("Renouveau", "Renewal",
                "Des savants, des réformateurs et de nouveaux bâtisseurs relèvent le front. Une nouvelle unité devient possible.",
                "Scholars, reformers and new builders restore the front. A new unity becomes possible."),
}

# Situation
t("situation_type_oumma_situation", "Le Destin de l'Oumma", "The Destiny of the Ummah")
t("situation_type_oumma_situation_desc",
  "La communauté des croyants traverse un cycle de grandeur et de déclin. Chaque front vit sa propre phase, mais tous pèsent sur l'#V Unité#! de l'Oumma. D'autres fronts dorment au-delà des terres d'islam : ils se réveillent quand la bannière de l'islam y avance.",
  "The community of believers goes through a cycle of greatness and decline. Each front lives its own phase, yet all weigh on the #V Unity#! of the Ummah. Other fronts sleep beyond the lands of Islam: they wake when the banner of Islam advances there.")
t("situation_oumma_situation", "Le Destin de l'Oumma", "The Destiny of the Ummah")
DESC_FR = ("$situation_type_oumma_situation_desc$\n\n"
           "#T Unité de l'Oumma :#! #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100 (unie à partir de 80, divisée sous 60)\n"
           "#T Années d'Oumma unie :#! #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! (25 ouvrent la fondation de Dar al-Islam par l'unité)\n"
           "#T Légitimité du calife :#! #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! / 100\n"
           "#T Votre Rayonnement :#! #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / 100\n\n"
           "Sélectionnez un front pour voir sa stabilité, sa phase et ses participants.")
DESC_EN = ("$situation_type_oumma_situation_desc$\n\n"
           "#T Unity of the Ummah:#! #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100 (united from 80, divided below 60)\n"
           "#T Years of united Ummah:#! #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! (25 open the founding of Dar al-Islam through unity)\n"
           "#T Caliph's legitimacy:#! #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! / 100\n"
           "#T Your Radiance:#! #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / 100\n\n"
           "Select a front to see its stability, phase and participants.")
t("situation_oumma_situation_desc", DESC_FR, DESC_EN)

for f in FRONTS:
    etat_fr = "" if f["core"] else " Front en sommeil : il se réveille quand un quart de ses comtés passe sous la bannière de l'islam."
    etat_en = "" if f["core"] else " Sleeping front: it wakes when a quarter of its counties come under the banner of Islam."
    t(f"oumma_situation_sub_region_oumma_front_{f['key']}", f['fr'], f['en'])
    t(f"oumma_situation_sub_region_oumma_front_{f['key']}_desc", f["dfr"] + "." + etat_fr, f["den"] + "." + etat_en)
    t(f"oumma_front_line_{f['key']}", f"$BULLET_WITH_TAB${f['fr']} : [EmptyScope.ScriptValue('oumma_display_stab_{f['key']}')|0]\n",
      f"$BULLET_WITH_TAB${f['en']}: [EmptyScope.ScriptValue('oumma_display_stab_{f['key']}')|0]\n")

from oumma_texts import SCENES, install
for slug, words in SCENES.items():
    PH[slug] = (*PH[slug][:2], *words)

for p, (fr, en, dfr, den) in PH.items():
    t(f"oumma_phase_{p}", fr, en)
    t(f"oumma_phase_{p}_desc", dfr + f"\n\n#T Conditions de progression#! {PHASE_RULES[p][1]}", den + f"\n\n#T Conditions for progress#! {PHASE_RULES[p][2]}")
    t(f"oumma_situation_oumma_phase_{p}_situation_phase", f"${'oumma_phase_' + p}$", f"${'oumma_phase_' + p}$")
    t(f"situation_parameter_oumma_param_{p}", f"Les mécaniques de l'Oumma suivent la phase #V {fr}#!",
      f"Ummah mechanics follow the #V {en}#! phase")

GROUPS = {
    "hegemon": ("Hégémon de Dar al-Islam", "Hegemon of Dar al-Islam", "Le détenteur de Dar al-Islam, maître de toute l'Oumma.", "The holder of Dar al-Islam, master of the whole Ummah."),
    "caliph": ("Calife", "Caliph", "Le chef religieux de l'islam sunnite ou chiite.", "The religious head of Sunni or Shia Islam."),
    "sultans": ("Sultans", "Sultans", "Souverains musulmans indépendants de rang royal ou plus.", "Independent Muslim rulers of royal rank or higher."),
    "emirs": ("Émirs", "Emirs", "Les autres souverains musulmans du front.", "The other Muslim rulers of the front."),
    "patrons": ("Protecteurs extérieurs", "Outside Protectors", "Souverains musulmans d'un autre front devenus Protecteurs de celui-ci grâce à leur Rayonnement.", "Muslim rulers from another front who became its Protectors through their Radiance."),
    "protected": ("Communautés protégées", "Protected Communities", "Seigneurs non musulmans sous suzerain musulman (dhimmis).", "Non-Muslim lords under a Muslim liege (dhimmis)."),
    "byzantium": ("Byzance", "Byzantium", "L'Empire romain d'Orient et ses vassaux.", "The Eastern Roman Empire and its vassals."),
    "christians": ("Chrétiens", "Christians", "Les autres souverains chrétiens présents sur le front.", "The other Christian rulers present on the front."),
    "interlopers": ("Étrangers", "Outsiders", "Tous les autres : peuples des steppes, païens et nouveaux venus.", "Everyone else: steppe peoples, pagans and newcomers."),
}
for g, (fr, en, dfr, den) in GROUPS.items():
    t(f"oumma_situation_participant_group_oumma_group_{g}", fr, en)
    t(f"oumma_situation_participant_group_oumma_group_{g}_desc", dfr, den)
    t(f"oumma_situation_oumma_group_{g}", f"Phase du front #weak ({fr})#!", f"Front phase #weak ({en})#!")

t("oumma_set_politics", "Effets politiques", "Political effects")
t("oumma_set_faith", "Effets religieux", "Religious effects")
t("oumma_set_war", "Effets militaires", "Military effects")
t("oumma_set_land", "Effets sur les terres", "Effects on the land")

CATS = {
    "front_consolidated": ("Front consolidé", "Front consolidated", "Le bilan annuel montre un front stable (stabilité 65 ou plus).", "The yearly review shows a stable front (stability 65 or more)."),
    "front_divided": ("Front divisé", "Front divided", "Le bilan annuel montre un front instable (stabilité 35 ou moins).", "The yearly review shows an unstable front (stability 35 or less)."),
    "infidel_pressure": ("Pression étrangère", "Foreign pressure", "Plus d'un tiers du front est tenu par des souverains non musulmans.", "More than a third of the front is held by non-Muslim rulers."),
    "peaceful_exchange": ("Échanges paisibles", "Peaceful exchange", "Un front stable où vivent plusieurs communautés.", "A stable front where several communities live."),
    "front_collapse": ("Effondrement", "Collapse", "La stabilité du front tombe à 15 ou moins.", "The front's stability falls to 15 or less."),
    "unity_high": ("Oumma soudée", "Ummah bound together", "L'Unité de l'Oumma atteint 70 ou plus.", "The Unity of the Ummah reaches 70 or more."),
    "unity_low": ("Oumma déchirée", "Ummah torn apart", "L'Unité de l'Oumma tombe à 30 ou moins.", "The Unity of the Ummah falls to 30 or less."),
    "muslim_civil_war": ("Guerre entre musulmans", "War between Muslims", "Des souverains musulmans du front se font la guerre.", "Muslim rulers of the front wage war on each other."),
    "holy_war_won": ("Victoire sur les infidèles", "Victory over the infidels", "Un souverain musulman gagne une guerre contre un non-musulman.", "A Muslim ruler wins a war against a non-Muslim."),
    "holy_war_lost": ("Défaite face aux infidèles", "Defeat by the infidels", "Un souverain musulman perd une guerre contre un non-musulman.", "A Muslim ruler loses a war against a non-Muslim."),
    "conquest_by_outsider": ("Conquête étrangère", "Foreign conquest", "Un souverain chrétien venu d'ailleurs l'emporte sur le front.", "A Christian ruler from abroad prevails on the front."),
    "caliph_strong": ("Calife révéré", "Revered caliph", "La légitimité du calife est de 70 ou plus.", "The caliph's legitimacy is 70 or more."),
    "caliph_weak": ("Calife contesté", "Contested caliph", "La légitimité du calife est de 30 ou moins.", "The caliph's legitimacy is 30 or less."),
    "caliph_died": ("Mort du calife", "Death of the caliph", "Le calife meurt.", "The caliph dies."),
    "dar_al_islam_founded": ("Fondation de Dar al-Islam", "Founding of Dar al-Islam", "L'hégémonie de Dar al-Islam est fondée.", "The hegemony of Dar al-Islam is founded."),
    "hegemon_lost": ("Chute de l'hégémon", "Fall of the hegemon", "Dar al-Islam n'a plus de détenteur musulman.", "Dar al-Islam no longer has a Muslim holder."),
    "waqf_founded": ("Waqf fondé", "Waqf founded", "Un souverain fonde une fondation pieuse.", "A ruler founds a pious endowment."),
    "scholar_patronage": ("Savant accueilli", "Scholar welcomed", "Un souverain accueille un savant à sa cour.", "A ruler welcomes a scholar to his court."),
    "dhimmi_unrest": ("Agitation des dhimmis", "Dhimmi unrest", "Une communauté protégée se soulève.", "A protected community rises up."),
    "dhimmi_charter": ("Charte de la dhimma", "Dhimma charter", "Un souverain garantit les droits des communautés protégées.", "A ruler guarantees the rights of protected communities."),
    "steppe_invasion": ("Invasion des steppes", "Steppe invasion", "Des cavaliers des steppes ravagent le front.", "Steppe riders ravage the front."),
    "mamluk_revolt": ("Révolte des mamelouks", "Mamluk revolt", "Les mamelouks d'un souverain se mutinent.", "A ruler's mamluks mutiny."),
    "hajj_caravan": ("Caravane du hajj", "Hajj caravan", "Un souverain finance la caravane des pèlerins.", "A ruler funds the pilgrims' caravan."),
    "trade_flourish": ("Commerce florissant", "Flourishing trade", "Les caravanes protégées enrichissent le front.", "Protected caravans enrich the front."),
    "front_aided": ("Aide d'un autre front", "Aid from another front", "Un souverain rayonnant aide ce front.", "A radiant ruler aids this front."),
    "arbitration": ("Arbitrage", "Arbitration", "Un souverain arbitre la querelle entre musulmans.", "A ruler arbitrates the quarrel between Muslims."),
    "phase_fatigue": ("Usure de la phase", "Phase fatigue", "Chaque année, une phase s'use et pousse vers la suivante du cycle.", "Every year a phase wears out and pushes toward the next one in the cycle."),
}
for c, (fr, en, dfr, den) in CATS.items():
    t(f"oumma_catalyst_{c}", fr, en)
    t(f"oumma_catalyst_{c}_desc", dfr, den)

# Chronique (CHR-01)
t("oumma_chronicle_start", "Le destin de l'Oumma commence", "The destiny of the Ummah begins")
t("oumma_chronicle_united", "L'Oumma est unie", "The Ummah is united")
t("oumma_chronicle_divided", "L'Oumma se divise", "The Ummah divides")
t("oumma_chronicle_hegemon_lost", "Dar al-Islam tombe", "Dar al-Islam falls")
t("oumma_chronicle_dar_al_islam", "Dar al-Islam est fondé par l'unité", "Dar al-Islam is founded through unity")
t("oumma_chronicle_front_awake", "Un front se réveille sous la bannière de l'islam", "A front wakes under the banner of Islam")
t("oumma_chronicle_front_asleep", "Un front retombe en sommeil", "A front falls back asleep")

# Règles de partie
R = {
    "situation": ("Le Destin de l'Oumma : situation", "Destiny of the Ummah: situation",
                  [("situation_on", "Activée", "Enabled", "La situation des fronts de l'Oumma démarre en début de partie.", "The situation of the Ummah's fronts starts at the beginning of the game."),
                   ("situation_off", "Désactivée", "Disabled", "Pas de situation ; les mécaniques (cadis, waqfs, mamelouks…) restent disponibles.", "No situation; the mechanics (qadis, waqfs, mamluks…) remain available.")]),
    "struggles": ("Le Destin de l'Oumma : luttes ibérique et perse", "Destiny of the Ummah: Iberian and Persian struggles",
                  [("struggles_merged", "Fusionnées", "Merged", "Les deux luttes du jeu sont arrêtées : la situation de l'Oumma les remplace.", "The two game struggles are stopped: the Ummah situation replaces them."),
                   ("struggles_kept", "Conservées", "Kept", "Les luttes du jeu restent actives à côté de la situation.", "The game's struggles stay active alongside the situation.")]),
    "speed": ("Le Destin de l'Oumma : vitesse du cycle", "Destiny of the Ummah: cycle speed",
              [("speed_slow", "Lente", "Slow", "Stabilité, Unité et bascules de phase deux fois plus lentes.", "Stability, Unity and phase shifts twice as slow."),
               ("speed_normal", "Normale", "Normal", "Vitesse prévue.", "Intended speed."),
               ("speed_fast", "Rapide", "Fast", "Stabilité, Unité et bascules de phase une fois et demie plus rapides.", "Stability, Unity and phase shifts one and a half times faster.")]),
    "invasions": ("Le Destin de l'Oumma : invasions des steppes", "Destiny of the Ummah: steppe invasions",
                  [("invasions_on", "Activées", "Enabled", "Les fronts frontaliers des steppes peuvent subir des invasions, surtout aux époques historiques.", "Fronts bordering the steppes can suffer invasions, mostly in historical periods."),
                   ("invasions_off", "Désactivées", "Disabled", "Aucune invasion des steppes du mod.", "No steppe invasions from this mod.")]),
    "unity_path": ("Le Destin de l'Oumma : Dar al-Islam par l'unité", "Destiny of the Ummah: Dar al-Islam through unity",
                   [("unity_path_on", "Activée", "Enabled", "Deuxième voie pour fonder Dar al-Islam : 25 ans d'Oumma unie.", "Second path to found Dar al-Islam: 25 years of united Ummah."),
                    ("unity_path_off", "Désactivée", "Disabled", "Seule la décision du jeu de base fonde Dar al-Islam.", "Only the base game decision founds Dar al-Islam.")]),
    "test_log": ("Le Destin de l'Oumma : journal de test", "Destiny of the Ummah: test log",
                 [("test_log_off", "Désactivé", "Disabled", "Pas de journal.", "No log."),
                  ("test_log_on", "Activé", "Enabled", "Écrit chaque année l'état de la situation dans logs/debug.log (campagne de tests en observateur).", "Writes the situation state to logs/debug.log every year (observer test campaign).")]),
}
for r, (fr, en, opts) in R.items():
    t(f"rule_oumma_rule_{r}", fr, en)
    for k, ofr, oen, dfr, den in opts:
        t(f"setting_oumma_{k}", ofr, oen)
        t(f"setting_oumma_{k}_desc", dfr, den)

t("decision_group_type_oumma", "Décisions de l'Oumma", "Ummah Decisions")
t("decision_group_type_oumma_debug", "Oumma : tests", "Ummah: tests")

# Décisions
D = {
    "view_state": ("Consulter l'état de l'Oumma", "Review the State of the Ummah",
                   "Affiche l'Unité de l'Oumma, la légitimité du calife, votre Rayonnement et la stabilité des fronts éveillés.",
                   "Shows the Unity of the Ummah, the caliph's legitimacy, your Radiance and the stability of the awake fronts.",
                   "Voir", "View"),
    "aid_front": ("Aider un autre front", "Aid another front",
                  "Votre Rayonnement vous permet d'envoyer or et hommes sur un front en difficulté.",
                  "Your Radiance lets you send gold and men to a front in trouble.",
                  "Soutenir un front instable", "Support an unstable front"),
    "become_patron": ("Devenir Protecteur d'un front", "Become Protector of a front",
                      "Étendez votre ombre sur un autre front : vous y participerez comme Protecteur extérieur.",
                      "Extend your shadow over another front: you will take part in it as an Outside Protector.",
                      "Protéger un autre front", "Protect another front"),
    "stop_patron": ("Renoncer à la protection", "Give up protection",
                    "Cessez d'être le Protecteur de votre front d'adoption.", "Stop being the Protector of your adopted front.",
                    "Renoncer", "Give up"),
    "arbitrate_front": ("Arbitrer entre musulmans", "Arbitrate between Muslims",
                        "Des musulmans se battent sur votre front. Votre autorité peut apaiser la querelle.",
                        "Muslims are fighting on your front. Your authority can calm the quarrel.",
                        "Apaiser la querelle", "Calm the quarrel"),
    "found_dar_al_islam_unity": ("Fonder Dar al-Islam par l'unité", "Found Dar al-Islam through Unity",
                                 "L'Oumma est unie depuis une génération. Le monde musulman attend celui qui portera son unité : devenez l'hégémon de Dar al-Islam.",
                                 "The Ummah has been united for a generation. The Muslim world awaits the one who will embody its unity: become the hegemon of Dar al-Islam.",
                                 "Unir l'Oumma sous un seul trône", "Unite the Ummah under one throne"),
    "recognize_caliph": ("Reconnaître le calife", "Recognize the Caliph",
                         "Faites dire la prière au nom du calife. Sa légitimité grandit et votre piété aussi.",
                         "Have the prayer said in the caliph's name. His legitimacy grows, and so does your piety.",
                         "Prêter allégeance spirituelle", "Pledge spiritual allegiance"),
    "found_waqf": ("Fonder un waqf", "Found a Waqf",
                   "Consacrez des terres à une fondation pieuse : mosquée, madrasa ou hôpital. Elle rapportera chaque année de la piété, plus ou moins selon la phase du front.",
                   "Dedicate land to a pious endowment: a mosque, madrasa or hospital. It yields piety every year, more or less depending on the front's phase.",
                   "Bâtir pour Dieu et pour les siens", "Build for God and for your people"),
    "open_mamluk_market": ("Ouvrir le marché des mamelouks", "Open the Mamluk Market",
                           "Achetez de jeunes esclaves-soldats et formez-les au combat. Ils vous seront loyaux… tant que vous les traitez bien. Le prix d'ouverture dépend de la phase du front.",
                           "Buy young slave-soldiers and train them for war. They will be loyal… as long as you treat them well. The opening price depends on the front's phase.",
                           "Former une garde d'élite", "Train an elite guard"),
    "reward_mamluks": ("Récompenser les mamelouks", "Reward the Mamluks",
                       "Une distribution d'or rappelle à vos mamelouks à qui ils doivent tout.",
                       "A distribution of gold reminds your mamluks to whom they owe everything.",
                       "Acheter leur fidélité", "Buy their loyalty"),
    "sponsor_hajj_caravan": ("Financer la caravane du hajj", "Fund the Hajj Caravan",
                             "Protégez et nourrissez les pèlerins en route vers La Mecque. Votre nom sera loué dans tout le monde musulman.",
                             "Protect and feed the pilgrims on the road to Mecca. Your name will be praised throughout the Muslim world.",
                             "Servir les pèlerins", "Serve the pilgrims"),
    "invite_scholar": ("Inviter un savant", "Invite a Scholar",
                       "Attirez à votre cour un savant réputé, qui pourra servir de mufti ou de cadi.",
                       "Attract a renowned scholar to your court, who may serve as mufti or qadi.",
                       "Accueillir la science", "Welcome learning"),
    "dhimma_charter": ("Accorder la charte de la dhimma", "Grant the Dhimma Charter",
                       "Garantissez par écrit la protection des chrétiens, juifs et autres communautés de votre royaume.",
                       "Guarantee in writing the protection of the Christians, Jews and other communities of your realm.",
                       "Protéger les gens du Livre", "Protect the People of the Book"),
    "dhimma_strict": ("Appliquer strictement la dhimma", "Enforce the Dhimma Strictly",
                      "Rappelez aux communautés protégées leurs devoirs et encouragez les conversions.",
                      "Remind the protected communities of their duties and encourage conversions.",
                      "Faire respecter la loi", "Enforce the law"),
    "choose_madhhab": ("Choisir une école juridique", "Choose a School of Law",
                       "Hanafite, malikite, chaféite, hanbalite ou jaafarite : l'école que suit votre cour façonne votre manière de gouverner.",
                       "Hanafi, Maliki, Shafi'i, Hanbali or Ja'fari: the school your court follows shapes the way you rule.",
                       "Fixer la loi de la cour", "Set the law of the court"),
    "protect_caravans": ("Protéger les caravanes", "Protect the Caravans",
                         "Escortez les marchands sur vos routes pendant dix ans. Le commerce rapporte plus en Coexistence et en Califat.",
                         "Escort merchants on your roads for ten years. Trade yields more in Coexistence and Caliphate.",
                         "Sécuriser les routes", "Secure the roads"),
    "request_fatwa": ("Demander une fatwa", "Request a Fatwa",
                      "Votre grand mufti peut rendre un avis juridique qui renforcera votre guerre, votre légitimité ou l'orthodoxie.",
                      "Your grand mufti can issue a legal opinion that strengthens your war, your legitimacy or orthodoxy.",
                      "Consulter les oulémas", "Consult the ulema"),
    # débogage
    "debug_force_phase": ("Test : forcer une phase", "Test: force a phase", "Change la phase de votre front, ou de tous les fronts.", "Changes the phase of your front, or of every front.", "Tester", "Test"),
    "debug_set_unity": ("Test : régler l'Unité", "Test: set Unity", "Place l'Unité à 95, 50 ou 10, ou simule 30 ans d'Oumma unie.", "Sets Unity to 95, 50 or 10, or simulates 30 years of united Ummah.", "Tester", "Test"),
    "debug_dashboard": ("Test : tableau de bord", "Test: dashboard", "Affiche l'état complet de la situation.", "Shows the full state of the situation.", "Voir", "View"),
    "debug_rayonnement": ("Test : +50 Rayonnement", "Test: +50 Radiance", "Ajoute 50 de Rayonnement.", "Adds 50 Radiance.", "Tester", "Test"),
    "debug_yearly_tick": ("Test : bilan annuel", "Test: yearly review", "Lance tout de suite le bilan annuel de la situation et du califat.", "Runs the yearly review of the situation and caliphate right away.", "Tester", "Test"),
    "debug_wake_front": ("Test : réveiller ou endormir un front", "Test: wake or put a front to sleep", "Réveille ou endort le front de votre capitale, ou lance le contrôle de la bannière sur tous les fronts.", "Wakes or puts to sleep the front of your capital, or runs the banner check on every front.", "Tester", "Test"),
    "debug_invasion": ("Test : invasion des steppes", "Test: steppe invasion", "Déclenche une invasion sur votre front.", "Triggers an invasion on your front.", "Tester", "Test"),
    "debug_caliph_low": ("Test : calife contesté", "Test: contested caliph", "Met la légitimité du calife à 10 et lui envoie l'événement de contestation.", "Sets the caliph's legitimacy to 10 and sends him the contest event.", "Tester", "Test"),
    "debug_mamluk_mutiny": ("Test : mutinerie mamelouke", "Test: mamluk mutiny", "Ouvre le marché, met la loyauté à 10 et déclenche la mutinerie.", "Opens the market, sets loyalty to 10 and triggers the mutiny.", "Tester", "Test"),
    "debug_dhimmi_unrest": ("Test : agitation des dhimmis", "Test: dhimmi unrest", "Lance le tirage des tensions sur vos comtés non musulmans.", "Rolls tensions on your non-Muslim counties.", "Tester", "Test"),
    "debug_gold": ("Test : ressources", "Test: resources", "+2000 or, piété et prestige.", "+2000 gold, piety and prestige.", "Tester", "Test"),
}
for k, (fr, en, dfr, den, cfr, cen) in D.items():
    key = f"oumma_{k}_decision"
    t(key, fr, en)
    t(key + "_desc", dfr, den)
    t(key + "_tooltip", dfr, den)
    t(key + "_confirm", cfr, cen)

# Infobulles
t("oumma_aid_front_needs_target_tt", "Au moins un front a une stabilité inférieure à 50", "At least one front has stability below 50")
t("oumma_aid_front_decision_effect_tt", "Vous choisirez un front instable : sa stabilité visée gagne #P +15#! (s'estompe de 3 par an) et il avance vers le Renouveau.",
  "You will choose an unstable front: its target stability gains #P +15#! (fading by 3 per year) and it moves toward Renewal.")
t("oumma_become_patron_decision_effect_tt", "Vous choisirez un front où votre capitale n'est pas : vous y participerez comme Protecteur extérieur pendant 20 ans.",
  "You will choose a front where your capital is not: you will take part in it as an Outside Protector for 20 years.")
t("oumma_arbitrate_needs_civil_war_tt", "Des musulmans se font la guerre sur votre front ou sur un front que vous protégez",
  "Muslims are at war on your front or on a front you protect")
t("oumma_dar_al_islam_united_years_tt", "L'Oumma est unie depuis au moins 25 ans (actuellement [EmptyScope.ScriptValue('oumma_display_united_years')|0])",
  "The Ummah has been united for at least 25 years (currently [EmptyScope.ScriptValue('oumma_display_united_years')|0])")
t("oumma_dar_al_islam_rayonnement_tt", "Votre Rayonnement est d'au moins 80", "Your Radiance is at least 80")
t("oumma_dar_al_islam_fronts_tt", "Chaque front majoritairement musulman est tenu au tiers par votre royaume ou placé sous votre protection",
  "Every mostly Muslim front is a third held by your realm or under your protection")
t("oumma_waqf_needs_county_tt", "Vous tenez un comté sans waqf", "You hold a county without a waqf")
t("oumma_mamluk_market_unlock_tt", "Débloque le régiment de #V Mamelouks#! dans la fenêtre de l'armée. Leur loyauté baisse chaque année : récompensez-les.",
  "Unlocks the #V Mamluks#! regiment in the army window. Their loyalty falls every year: reward them.")
t("oumma_dhimma_needs_minorities_tt", "Votre royaume compte des comtés non musulmans", "Your realm has non-Muslim counties")
t("oumma_choose_madhhab_decision_effect_tt", "Vous choisirez l'école juridique de votre cour.", "You will choose the school of law of your court.")
t("oumma_protect_caravans_yearly_tt", "Chaque année : de l'or selon votre rang et la phase du front, et parfois un essor du commerce en Coexistence.",
  "Every year: gold depending on your rank and the front's phase, and sometimes a trade boom in Coexistence.")
t("oumma_fatwa_needs_mufti_tt", "Vous avez nommé un grand mufti", "You have appointed a grand mufti")
t("oumma_request_fatwa_decision_effect_tt", "Votre grand mufti rendra une fatwa de votre choix.", "Your grand mufti will issue a fatwa of your choice.")

# Modificateurs
M = {
    "protector": ("Protecteur d'un front", "Protector of a front"),
    "united_oumma": ("Oumma unie", "United Ummah"),
    "arbiter": ("Arbitre de l'Oumma", "Arbiter of the Ummah"),
    "caliph_revered": ("Calife révéré", "Revered caliph"),
    "caliph_contested": ("Calife contesté", "Contested caliph"),
    "recognized_caliph": ("A reconnu le calife", "Recognized the caliph"),
    "waqf": ("Waqf", "Waqf"),
    "mamluk_mutiny": ("Mamelouks mutinés", "Mutinous mamluks"),
    "mamluk_loyal": ("Mamelouks fidèles", "Loyal mamluks"),
    "hajj_patron": ("Bienfaiteur des pèlerins", "Benefactor of pilgrims"),
    "scholar_patron": ("Mécène des savants", "Patron of scholars"),
    "dhimma_charter": ("Charte de la dhimma", "Dhimma charter"),
    "dhimma_strict": ("Dhimma stricte", "Strict dhimma"),
    "dhimmi_unrest": ("Agitation des dhimmis", "Dhimmi unrest"),
    "madhhab_hanafi": ("École hanafite", "Hanafi school"),
    "madhhab_maliki": ("École malikite", "Maliki school"),
    "madhhab_shafii": ("École chaféite", "Shafi'i school"),
    "madhhab_hanbali": ("École hanbalite", "Hanbali school"),
    "madhhab_jafari": ("École jaafarite", "Ja'fari school"),
    "steppe_devastation": ("Ravagé par les steppes", "Ravaged by the steppes"),
    "steppe_tribute": ("Tribut aux nomades", "Tribute to the nomads"),
    "steppe_victory": ("Vainqueur des nomades", "Victor over the nomads"),
    "caravan_protection": ("Caravanes protégées", "Protected caravans"),
    "trade_boom": ("Essor du commerce", "Trade boom"),
    "fatwa_jihad": ("Fatwa de jihad", "Fatwa of jihad"),
    "fatwa_legitimacy": ("Fatwa de légitimité", "Fatwa of legitimacy"),
    "fatwa_orthodoxy": ("Fatwa d'orthodoxie", "Fatwa of orthodoxy"),
}
for k, (fr, en) in M.items():
    t(f"oumma_{k}_modifier", fr, en)

t("oumma_cadi_court_position", "Cadi", "Qadi")
t("oumma_cadi_court_position_desc", "Le cadi rend la justice selon la charia dans votre domaine. Un bon cadi apaise les vassaux et renforce chaque année votre autorité, plus ou moins selon la phase du front.",
  "The qadi dispenses justice according to sharia in your domain. A good qadi calms vassals and strengthens your authority every year, more or less depending on the front's phase.")
t("oumma_mufti_court_position", "Grand mufti", "Grand Mufti")
t("oumma_mufti_court_position_desc", "Le grand mufti dirige les oulémas de votre cour. Il rapporte de la piété chaque année et peut rendre des fatwas.",
  "The grand mufti leads the ulema of your court. He brings piety every year and can issue fatwas.")
t("oumma_mamluks", "Mamelouks", "Mamluks")
t("oumma_mamluks_flavor", "Esclaves-soldats achetés jeunes et formés à la cavalerie lourde. Redoutables, mais leur loyauté se paie.",
  "Slave-soldiers bought young and trained as heavy cavalry. Formidable, but their loyalty has a price.")


# Indicateurs, conditions de phase, mouvements, actions de phase (tools/gen/movements.py)
IND_NAME = {k: (fr, en) for k, fr, en, _, _ in INDICATORS}
for k, fr, en, dfr, den in INDICATORS:
    t(f"oumma_indicator_{k}", fr, en)
    t(f"oumma_indicator_{k}_desc", dfr, den)
for ph, (_, rfr, ren) in PHASE_RULES.items():
    t(f"oumma_catalyst_cond_{ph}", f"Conditions réunies : {PH[ph][0]}", f"Conditions met: {PH[ph][1]}")
    t(f"oumma_catalyst_cond_{ph}_desc", f"Chaque année où {rfr[0].lower() + rfr[1:]}, le front avance vers la phase {PH[ph][0]}.",
      f"Each year where {ren[0].lower() + ren[1:]}, the front moves toward the {PH[ph][1]} phase.")
    t(f"OUMMA_PHASE_RULE_{ph}", f"#T {PH[ph][0]} :#! {rfr}", f"#T {PH[ph][1]}:#! {ren}")


def push_txt(push, lang):
    parts = []
    for k, v in push.items():
        n = IND_NAME[k][0 if lang == "fr" else 1]
        if lang == "fr":
            parts.append(f"{n} {'+' if v > 0 else '−'}{abs(v)} × part")
        else:
            parts.append(f"{n} {'+' if v > 0 else '−'}{abs(v)} × share")
    return ", ".join(parts)


t("oumma_mv.0001.t", "Les mouvements du front", "The Movements of the Front")
t("oumma_mv.0001.desc",
  "Sur notre front, les souverains se rangent derrière des causes. Chaque mouvement pèse selon la taille des royaumes de ses membres, pousse les indicateurs du front et vise une phase. Si cette phase arrive, ses membres sont récompensés.",
  "On our front, rulers rally behind causes. Each movement weighs according to the size of its members' realms, pushes the front's indicators and aims for a phase. If that phase comes, its members are rewarded.")
for m in MOVEMENTS:
    k = m["key"]
    t(f"oumma_movement_{k}", m["fr"], m["en"])
    t(f"oumma_movement_{k}_desc", m["dfr"], m["den"])
    t(f"oumma_mv.0001.{k}", f"Rejoindre les {m['fr']}", f"Join the {m['en']}")
    t(f"oumma_mv.0001.{k}.tt", f"{m['dfr']}\nPousse : {push_txt(m['push'], 'fr')}. Vise : {PH[m['phase']][0]}.",
      f"{m['den']}\nPushes: {push_txt(m['push'], 'en')}. Aims for: {PH[m['phase']][1]}.")
    t(f"oumma_mv_{k}_victory_modifier", f"Victoire des {m['fr']}", f"Victory of the {m['en']}")
    t(f"oumma_mv_victory_toast_{k}", f"Victoire des {m['fr']} : leur phase arrive sur le front", f"Victory of the {m['en']}: their phase reaches the front")
    t(f"OUMMA_MV_ROW_{k}",
      f"#T {m['fr']}#! #V [SituationSubRegion.MakeScope.Var('oumma_mv_share_{k}').GetValue|0%]#! · vise {PH[m['phase']][0]}",
      f"#T {m['en']}#! #V [SituationSubRegion.MakeScope.Var('oumma_mv_share_{k}').GetValue|0%]#! · aims for {PH[m['phase']][1]}")
    t(f"OUMMA_MV_LEADER_{k}", "Chef : [SituationSubRegion.MakeScope.Var('oumma_leader_" + k + "').Char.GetShortUIName]",
      "Leader: [SituationSubRegion.MakeScope.Var('oumma_leader_" + k + "').Char.GetShortUIName]")
    t(f"OUMMA_MV_TT_{k}", f"#T {m['fr']}#!\n{m['dfr']}\nPousse : {push_txt(m['push'], 'fr')}.",
      f"#T {m['en']}#!\n{m['den']}\nPushes: {push_txt(m['push'], 'en')}.")
t("oumma_mv.0001.leave", "Quitter mon mouvement", "Leave my movement")
t("oumma_mv.0001.stay", "Ne rien changer", "Change nothing")
t("oumma_join_movement_decision", "Rejoindre un mouvement", "Join a Movement")
t("oumma_join_movement_decision_desc", "Rangez-vous derrière une cause de votre front : Légitimistes, Émirs indépendants, Ghazis, Oulémas réformateurs ou Communautés protégées.",
  "Rally behind a cause of your front: Legitimists, Independent Emirs, Ghazis, Reformist Ulema or Protected Communities.")
t("oumma_join_movement_decision_tooltip", "$oumma_join_movement_decision_desc$", "$oumma_join_movement_decision_desc$")
t("oumma_join_movement_decision_confirm", "Choisir", "Choose")
t("oumma_join_movement_decision_effect_tt", "Vous choisirez un mouvement de votre front.", "You will choose a movement of your front.")
for a in ACTIONS:
    k = f"oumma_{a['key']}_decision"
    t(k, a["fr"], a["en"])
    t(k + "_desc", a["dfr"] + f" Offert pendant la phase {PH[a['phase']][0]} de votre front.",
      a["den"] + f" Offered during your front's {PH[a['phase']][1]} phase.")
    t(k + "_tooltip", a["dfr"], a["den"])
    t(k + "_confirm", a["cfr"], a["cen"])
    eff_fr = ", ".join(f"{IND_NAME[i][0]} {'+' if v > 0 else '−'}{abs(v)}" for i, v in a["bonus"].items())
    eff_en = ", ".join(f"{IND_NAME[i][1]} {'+' if v > 0 else '−'}{abs(v)}" for i, v in a["bonus"].items())
    t(k + "_effect_tt", f"Cible des indicateurs de votre front : #P {eff_fr}#! (s'estompe de 3 par an). Rayonnement #P +3#!.",
      f"Target of your front's indicators: #P {eff_en}#! (fades by 3 per year). Radiance #P +3#!.")

# Fenêtre : indicateurs et mouvements
for k, fr, en, dfr, den in INDICATORS:
    t(f"OUMMA_IND_{k}", f"{fr} #V [SituationSubRegion.MakeScope.Var('oumma_{k}').GetValue|0]#!",
      f"{en} #V [SituationSubRegion.MakeScope.Var('oumma_{k}').GetValue|0]#!")
    t(f"OUMMA_IND_NAME_{k}", fr, en)
    t(f"OUMMA_IND_TT_{k}", f"#T {fr}#!\n{dfr}", f"#T {en}#!\n{den}")
t("OUMMA_WINDOW_INDICATORS", "Indicateurs du front", "Front indicators")
t("OUMMA_WINDOW_MOVEMENTS", "Mouvements du front", "Movements of the front")
t("OUMMA_WINDOW_JOIN_MOVEMENT", "Rejoindre un mouvement", "Join a movement")
t("OUMMA_WINDOW_PHASE_RULES", "Ce qui fait avancer chaque phase (points par an)", "What moves each phase forward (points per year)")
t("OUMMA_WINDOW_PHASE_RULES_TT",
  "\n".join(f"$OUMMA_PHASE_RULE_{p}$" for p in PHASE_RULES) + "\n\nLa première phase à 100 points l'emporte. Les actions de phase (décisions) et les mouvements déplacent les indicateurs.",
  "\n".join(f"$OUMMA_PHASE_RULE_{p}$" for p in PHASE_RULES) + "\n\nThe first phase to 100 points wins. Phase actions (decisions) and movements shift the indicators.")


# Fenêtre à onglets (gen_movements.window)
t("OUMMA_TAB_FRONT", "Front", "Front")
t("OUMMA_TAB_PHASES", "Phases", "Phases")
t("OUMMA_TAB_MOVEMENTS", "Mouvements", "Movements")
t("OUMMA_TAB_DETAILS", "Phase", "Phase")
t("OUMMA_UNITY_LABEL", "Unité de l'Oumma #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100", "Unity of the Ummah #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100")
t("OUMMA_UNITY_TT", "#T Unité de l'Oumma#!\nMoyenne de la stabilité des fronts éveillés, plus le poids du calife. Unie à partir de 80, divisée sous 60. 25 années unies ouvrent la fondation de Dar al-Islam par l'unité.",
  "#T Unity of the Ummah#!\nAverage stability of the awake fronts, plus the caliph's weight. United from 80, divided below 60. 25 united years open the founding of Dar al-Islam through unity.")
t("OUMMA_BANNER_LINE", "Années unies #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25 · Calife #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! · Votre Rayonnement #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#!",
  "United years #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25 · Caliph #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! · Your Radiance #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#!")
t("OUMMA_SELECTED_FRONT_TITLE", "[SituationSubRegion.GetNameNoTooltip]", "[SituationSubRegion.GetNameNoTooltip]")
t("OUMMA_SELECTED_FRONT_PHASE", "Phase : #V [SituationSubRegion.GetCurrentPhase.GetType.GetNameNoTooltip]#!", "Phase: #V [SituationSubRegion.GetCurrentPhase.GetType.GetNameNoTooltip]#!")
t("OUMMA_FRONTS_HEADER", "Les fronts de l'Oumma", "The fronts of the Ummah")
t("OUMMA_INDICATORS_HEADER", "Indicateurs du front", "Front indicators")
t("OUMMA_MOVEMENTS_HEADER", "Mouvements du front", "Front movements")
t("OUMMA_WINDOW_ACTIONS", "Actions", "Actions")
t("OUMMA_CURRENT_PHASE", "Phase actuelle : #V [SituationPhase.GetType.GetNameNoTooltip]#!", "Current phase: #V [SituationPhase.GetType.GetNameNoTooltip]#!")
t("OUMMA_NEXT_PHASES", "Phases suivantes", "Next phases")
t("OUMMA_FUTURE_PHASE_ROW", "#T [FutureSituationPhase.GetType.GetNameNoTooltip]#! #V [FutureSituationPhase.GetProgress]#! / [FutureSituationPhase.GetTakeoverPoints] points",
  "#T [FutureSituationPhase.GetType.GetNameNoTooltip]#! #V [FutureSituationPhase.GetProgress]#! / [FutureSituationPhase.GetTakeoverPoints] points")
t("OUMMA_FUTURE_PHASE_TT", "#T [FutureSituationPhase.GetType.GetNameNoTooltip]#!\n#V [FutureSituationPhase.GetProgress]#! / [FutureSituationPhase.GetTakeoverPoints] points\n\n[FutureSituationPhase.GetType.GetDesc]",
  "#T [FutureSituationPhase.GetType.GetNameNoTooltip]#!\n#V [FutureSituationPhase.GetProgress]#! / [FutureSituationPhase.GetTakeoverPoints] points\n\n[FutureSituationPhase.GetType.GetDesc]")
t("OUMMA_FRONT_TILE_STABILITY", "#V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#!", "#V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#!")
t("OUMMA_MV_NO_LEADER", "Pas encore de chef", "No leader yet")
for m in MOVEMENTS:
    k = m["key"]
    expr = f"[SelectLocalization( SituationSubRegion.MakeScope.Var('oumma_leader_{k}').IsSet, 'OUMMA_MV_LEADER_{k}', 'OUMMA_MV_NO_LEADER' )]"
    t(f"OUMMA_MV_LEADER_LINE_{k}", expr, expr)

# Événements de la situation
t("oumma_sit.0001.t", "Un front change de phase", "A front changes phase")
for f in FRONTS:
    t(f"oumma_sit.0001.t.{f['key']}", f"Une nouvelle ère : {f['fr']}", f"A new era: {f['en']}")
t("oumma_sit.0001.desc", "Les temps changent sur notre front.", "Times are changing on our front.")
for p, (fr, en, dfr, den) in PH.items():
    t(f"oumma_sit.0001.desc.{p}", f"Les nouvelles arrivent des quatre coins du pays : notre front entre dans la phase #V {fr}#!.\n\n{dfr}",
      f"News arrives from every corner of the land: our front enters the #V {en}#! phase.\n\n{den}")
t("oumma_sit.0001.a", "Il faudra s'adapter.", "We must adapt.")
t("oumma_sit.0001.a.tt", "Les effets de la nouvelle phase s'appliquent à votre royaume ; ouvrez la situation pour les voir.",
  "The effects of the new phase apply to your realm; open the situation to see them.")
t("oumma_sit.0010.t", "L'Oumma est unie", "The Ummah Is United")
t("oumma_sit.0010.desc", "Des rives de l'Atlantique aux confins de la Transoxiane, les croyants se reconnaissent à nouveau comme une seule communauté. Si cette unité dure vingt-cinq ans, un souverain pourra fonder Dar al-Islam.",
  "From the shores of the Atlantic to the edges of Transoxiana, the believers once again see themselves as a single community. If this unity lasts twenty-five years, a ruler may found Dar al-Islam.")
t("oumma_sit.0010.a", "Louange à Dieu.", "Praise be to God.")
t("oumma_sit.0011.t", "L'Oumma se divise", "The Ummah Divides")
t("oumma_sit.0011.desc", "Les querelles ont repris. L'unité de la communauté se brise, et avec elle le compte des années d'union.",
  "The quarrels have resumed. The unity of the community breaks, and with it the count of years of union.")
t("oumma_sit.0011.a", "Les temps sont durs.", "Hard times.")
t("oumma_sit.0100.t", "Quel front aider ?", "Which Front to Aid?")
t("oumma_sit.0100.desc", "Nos coffres et notre renom peuvent relever un front en difficulté. Où enverrons-nous notre aide ?",
  "Our coffers and our renown can lift a front in trouble. Where shall we send our aid?")
for f in FRONTS:
    t(f"oumma_sit.0100.{f['key']}", f"Aider le front : {f['fr']}", f"Aid the front: {f['en']}")
    t(f"oumma_sit.0110.{f['key']}", f"Protéger le front : {f['fr']}", f"Protect the front: {f['en']}")
t("oumma_sit.0100.none", "Aucun front n'a besoin d'aide (Rayonnement rendu).", "No front needs aid (Radiance returned).")
t("oumma_sit.0110.t", "Quel front protéger ?", "Which Front to Protect?")
t("oumma_sit.0110.desc", "Notre renom dépasse nos frontières. Sur quel front étendrons-nous notre protection ?",
  "Our renown reaches beyond our borders. Over which front shall we extend our protection?")

# Événements des mécaniques
t("oumma_mech.0101.t", "La fatwa du grand mufti", "The Grand Mufti's Fatwa")
t("oumma_mech.0101.desc", "[oumma_mufti.GetFirstName] s'incline et déroule ses notes. « Sur quelle question voulez-vous l'avis de la loi ? »",
  "[oumma_mufti.GetFirstName] bows and unrolls his notes. \"On which question do you seek the opinion of the law?\"")
t("oumma_mech.0101.a", "Déclarez que notre guerre est juste.", "Declare that our war is just.")
t("oumma_mech.0101.b", "Confirmez la légitimité de mon pouvoir.", "Confirm the legitimacy of my rule.")
t("oumma_mech.0101.c", "Condamnez les déviances.", "Condemn deviations.")
t("oumma_mech.0202.t", "Les mamelouks grondent", "The Mamluks Grumble")
t("oumma_mech.0202.desc", "Les officiers mamelouks se plaignent de leur solde. Dans les casernes, on parle de choisir un autre maître.",
  "The mamluk officers complain about their pay. In the barracks, there is talk of choosing another master.")
t("oumma_mech.0202.a", "Payez-les. (150 or)", "Pay them. (150 gold)")
t("oumma_mech.0202.b", "Qu'ils se souviennent qui les a achetés !", "Let them remember who bought them!")
t("oumma_mech.0301.t", "Le califat contesté", "The Contested Caliphate")
t("oumma_mech.0301.desc", "Les émirs ne font plus dire la prière en notre nom. Notre légitimité de calife s'effrite.",
  "The emirs no longer have the prayer said in our name. Our legitimacy as caliph is crumbling.")
t("oumma_mech.0301.a", "Faire des concessions aux émirs.", "Make concessions to the emirs.")
t("oumma_mech.0301.b", "Affirmer notre autorité sacrée.", "Assert our sacred authority.")
t("oumma_mech.0402.t", "Agitation des dhimmis", "Dhimmi Unrest")
t("oumma_mech.0402.desc", "Une communauté protégée de notre domaine proteste contre ses charges. Les esprits s'échauffent.",
  "A protected community in our domain protests against its burdens. Tempers are rising.")
t("oumma_mech.0402.a", "Alléger leurs charges. (50 or)", "Ease their burdens. (50 gold)")
t("oumma_mech.0402.b", "La loi s'applique à tous.", "The law applies to all.")
t("oumma_mech.0501.t", "Les cavaliers des steppes", "The Steppe Riders")
t("oumma_mech.0501.desc", "Des cavaliers venus des steppes ravagent nos terres. Les villages brûlent et les routes sont coupées.",
  "Riders from the steppes ravage our lands. Villages burn and the roads are cut.")
t("oumma_mech.0501.a", "Payer un tribut. (100 or)", "Pay a tribute. (100 gold)")
t("oumma_mech.0501.b", "Les affronter.", "Face them.")
t("oumma_mech.0601.t", "L'école juridique de la cour", "The Court's School of Law")
t("oumma_mech.0601.desc", "Les juristes de la cour attendent votre choix. Chaque école a ses forces.",
  "The court jurists await your choice. Each school has its strengths.")
t("oumma_mech.0601.hanafi", "L'école hanafite, souple et administrative.", "The Hanafi school, flexible and administrative.")
t("oumma_mech.0601.maliki", "L'école malikite, proche des coutumes locales.", "The Maliki school, close to local customs.")
t("oumma_mech.0601.shafii", "L'école chaféite, savante et rigoureuse.", "The Shafi'i school, learned and rigorous.")
t("oumma_mech.0601.hanbali", "L'école hanbalite, fidèle à la lettre des textes.", "The Hanbali school, faithful to the letter of the texts.")
t("oumma_mech.0601.jafari", "L'école jaafarite, celle des imams.", "The Ja'fari school, that of the imams.")

# Événements de test
t("oumma_test.0100.t", "Test : forcer une phase", "Test: Force a Phase")
t("oumma_test.0100.desc", "Choisissez la phase à appliquer. Vérifiez ensuite la carte, la fenêtre de la situation et les modificateurs.",
  "Choose the phase to apply. Then check the map, the situation window and the modifiers.")
for p, (fr, en, _, _) in PH.items():
    t(f"oumma_test.0100.{p}", f"Mon front : {fr}", f"My front: {en}")
t("oumma_test.0100.all_caliphate", "Tous les fronts : Califat universel", "Every front: Universal Caliphate")
t("oumma_test.0100.history", "Revenir aux phases historiques", "Return to historical phases")
t("oumma_test.0110.t", "Test : régler l'Unité", "Test: Set Unity")
t("oumma_test.0110.desc", "Choisissez la valeur. Le passage du seuil doit afficher l'événement « L'Oumma est unie » ou « L'Oumma se divise ».",
  "Choose the value. Crossing the threshold must show the \"Ummah is united\" or \"Ummah divides\" event.")
t("oumma_test.0110.a", "Unité 95", "Unity 95")
t("oumma_test.0110.b", "Unité 50", "Unity 50")
t("oumma_test.0110.c", "Unité 10", "Unity 10")
t("oumma_test.0110.d", "Simuler 30 ans d'Oumma unie", "Simulate 30 years of united Ummah")
TB_FR = ("#T Unité :#! [EmptyScope.ScriptValue('oumma_unity')|0] · #T années unies :#! [EmptyScope.ScriptValue('oumma_display_united_years')|0] · "
         "#T calife :#! [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]\n#T Votre Rayonnement :#! [ROOT.Char.MakeScope.ScriptValue('oumma_rayonnement')|0]"
         " · #T loyauté mamelouke :#! [ROOT.Char.MakeScope.ScriptValue('oumma_mamluk_loyalty')|0] · #T piété des waqfs par an :#! [ROOT.Char.MakeScope.ScriptValue('oumma_waqf_yearly_piety')|0]\n"
         "#T Prix d'un régiment de mamelouks :#! [ROOT.Char.MakeScope.ScriptValue('oumma_mamluk_buy_cost')|0] · #T multiplicateur des invasions :#! [ROOT.Char.MakeScope.ScriptValue('oumma_link_invasion_chance_mult')|2]\n\n#T Stabilité des fronts éveillés#!\n")
TB_EN = ("#T Unity:#! [EmptyScope.ScriptValue('oumma_unity')|0] · #T united years:#! [EmptyScope.ScriptValue('oumma_display_united_years')|0] · "
         "#T caliph:#! [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]\n#T Your Radiance:#! [ROOT.Char.MakeScope.ScriptValue('oumma_rayonnement')|0]"
         " · #T mamluk loyalty:#! [ROOT.Char.MakeScope.ScriptValue('oumma_mamluk_loyalty')|0] · #T waqf piety per year:#! [ROOT.Char.MakeScope.ScriptValue('oumma_waqf_yearly_piety')|0]\n"
         "#T Mamluk regiment price:#! [ROOT.Char.MakeScope.ScriptValue('oumma_mamluk_buy_cost')|0] · #T invasion multiplier:#! [ROOT.Char.MakeScope.ScriptValue('oumma_link_invasion_chance_mult')|2]\n\n#T Stability of the awake fronts#!\n")
# Fenêtre de la situation (gui/window_oumma.gui)
t("OUMMA_WINDOW_SUMMARY",
  "#T Unité de l'Oumma :#! #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100 (unie à partir de 80) · #T années unies :#! #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25\n"
  "#T Légitimité du calife :#! #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! / 100 · #T votre Rayonnement :#! #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / 100",
  "#T Unity of the Ummah:#! #V [EmptyScope.ScriptValue('oumma_unity')|0]#! / 100 (united from 80) · #T united years:#! #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25\n"
  "#T Caliph's legitimacy:#! #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#! / 100 · #T your Radiance:#! #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / 100")
t("OUMMA_WINDOW_FRONT_STATE",
  "Stabilité #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100 · sous la bannière #V [SituationSubRegion.MakeScope.Var('oumma_banner_share').GetValue|0%]#!",
  "Stability #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100 · under the banner #V [SituationSubRegion.MakeScope.Var('oumma_banner_share').GetValue|0%]#!")
t("OUMMA_WINDOW_FRONT_TT",
  "#T [SituationSubRegion.GetNameNoTooltip]#!\nStabilité : #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100",
  "#T [SituationSubRegion.GetNameNoTooltip]#!\nStability: #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100")
t("oumma_test.0130.t", "Test : fronts en sommeil", "Test: Sleeping Fronts")
t("oumma_test.0130.desc", "Le front de votre capitale peut être réveillé ou endormi à la main. Le contrôle de la bannière applique la vraie règle (réveil à 25 % des comtés, sommeil sous 10 %). Ouvrez ensuite la fenêtre de la situation.",
  "The front of your capital can be woken or put to sleep by hand. The banner check applies the real rule (wake at 25% of counties, sleep below 10%). Then open the situation window.")
t("oumma_test.0130.a", "Réveiller mon front", "Wake my front")
t("oumma_test.0130.b", "Endormir mon front (pas un front de base)", "Put my front to sleep (not a core front)")
t("oumma_test.0130.c", "Contrôle de la bannière sur tous les fronts", "Banner check on every front")
t("oumma_sit.0200.t", "L'état de l'Oumma", "The State of the Ummah")
t("oumma_sit.0200.desc", TB_FR, TB_EN)
t("oumma_sit.0200.a", "Fermer", "Close")
RAY_FR = "Votre Rayonnement : #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / #V [GetPlayer.MakeScope.ScriptValue('{}')|0]#! requis"
RAY_EN = "Your Radiance: #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#! / #V [GetPlayer.MakeScope.ScriptValue('{}')|0]#! required"
for k, v in [("aid", "oumma_aid_cost"), ("patron", "oumma_patron_cost"), ("arbitration", "oumma_arbitration_cost")]:
    t(f"oumma_rayonnement_needed_{k}_tt", RAY_FR.format(v), RAY_EN.format(v))


# Fenêtre de situation, chronologie et comparaison des effets
t("OUMMA_UI_YEARS", "Années d’unité  #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25", "Years united  #V [EmptyScope.ScriptValue('oumma_display_united_years')|0]#! / 25")
t("OUMMA_UI_CALIPH", "Légitimité du calife  #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#!", "Caliphal legitimacy  #V [EmptyScope.ScriptValue('oumma_display_caliph_legitimacy')|0]#!")
t("OUMMA_UI_RADIANCE", "Votre rayonnement  #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#!", "Your Radiance  #V [GetPlayer.MakeScope.ScriptValue('oumma_rayonnement')|0]#!")
t("OUMMA_UI_STABILITY", "Stabilité  #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100", "Stability  #V [SituationSubRegion.MakeScope.ScriptValue('oumma_front_stability')|0]#! / 100")
t("OUMMA_UI_BANNER", "Sous la bannière  #V [SituationSubRegion.MakeScope.Var('oumma_banner_share').GetValue|0%]#!", "Under the banner  #V [SituationSubRegion.MakeScope.Var('oumma_banner_share').GetValue|0%]#!")
t("OUMMA_UI_POINTS", "Objectif de 100 pts", "Target of 100 pts")
t("OUMMA_UI_JOIN_TT", "Choisissez un mouvement pour votre personnage ou quittez celui que vous soutenez.", "Choose a movement for your character or leave the one you support.")
t("OUMMA_UI_CURRENT", "Phase actuelle · [SituationPhaseType.GetName]", "Current phase · [SituationPhaseType.GetName]")
t("OUMMA_UI_FORECAST", "Phase possible · [SituationPhaseType.GetName]", "Possible phase · [SituationPhaseType.GetName]")

for m in MOVEMENTS:
    k = m["key"]
    t(f"OUMMA_UI_NAME_{k}", m["fr"], m["en"])
    target = "$oumma_phase_" + m["phase"] + "$"
    t(f"OUMMA_UI_AIM_{k}", "Vise " + target, "Seeks " + target)
    key = "OUMMA_MV_TT_" + k
    t(key, *(v + "\n\n$OUMMA_MV_LEADER_LINE_" + k + "$" for v in L[key]))

fr, en = L["OUMMA_FUTURE_PHASE_TT"]
t("OUMMA_FUTURE_PHASE_TT",
  fr + "\n\n#weak Cliquez pour comparer les effets. Cliquez de nouveau pour fermer la comparaison.#!",
  en + "\n\n#weak Click to compare effects. Click again to close the comparison.#!")


install(L, PH, MOVEMENTS)
for phase in PH:
    key = f"oumma_phase_{phase}_desc"
    faction = next((m for m in MOVEMENTS if m["phase"] == phase), None)
    if faction:
        fr, en = L[key]
        t(key, fr + "\n\n#high Soutiens#!  " + faction["fr"], en + "\n\n#high Supporters#!  " + faction["en"])
    t(f"oumma_situation_oumma_phase_{phase}_situation_phase_desc", *L[key])


from oumma_panels import panels
panels(L, PHASE_RULES, SCENES, MOVEMENTS)
from oumma_review_text import review_text
review_text(L, MOVEMENTS)
from oumma_visuals import install as install_visuals
install_visuals(L, MOVEMENTS)
t('OUMMA_RECORD_AT', *["[SituationCatalystHistory.GetDate.GetStringLong]   ·   [SituationCatalystHistory.GetPhase.GetNameNoTooltip]"]*2)


def esc(s):
    return s.replace('"', '\\"').replace("\n", "\\n")


def main():
    for i, lang in enumerate(["french", "english"]):
        d = ROOT / "mod" / "localization" / lang
        d.mkdir(parents=True, exist_ok=True)
        lines = [f"l_{lang}:"]
        for k in sorted(L):
            lines.append(f' {k}:0 "{esc(L[k][i])}"')
        (d / f"oumma_l_{lang}.yml").write_text("\ufeff" + "\n".join(lines) + "\n", encoding="utf-8")
    print(len(L), "clés par langue")


if __name__ == "__main__":
    main()
