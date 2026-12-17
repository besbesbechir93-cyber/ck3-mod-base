"""Tables des mouvements et des actions de phase (lues par gen_movements.py et gen_loc.py).

Un mouvement est rejoint par des souverains d'un front. Sa part = taille cumulée des royaumes de ses membres
dont la capitale est dans le front, divisée par celle de tous les souverains du front. Il pousse des indicateurs
(coefficient x part) et vise une phase : si elle arrive sur le front, ses membres sont récompensés.
Son chef est le membre au plus grand royaume.
"""

INDICATORS = [
    # clé, FR, EN, description FR, description EN
    ("cohesion", "Cohésion", "Cohesion",
     "Monte avec un front tenu par des musulmans, la paix entre eux et un grand souverain qui domine ; baisse avec les guerres civiles et les émirs trop nombreux.",
     "Rises with a front held by Muslims, peace among them and a great ruler who dominates; falls with civil wars and too many emirs."),
    ("authority", "Autorité", "Authority",
     "Monte avec la légitimité du calife, la présence du calife ou de Dar al-Islam sur le front, et les cadis et muftis en poste.",
     "Rises with the caliph's legitimacy, the presence of the caliph or Dar al-Islam on the front, and qadis and muftis in office."),
    ("prosperity", "Prospérité", "Prosperity",
     "Monte avec la prospérité des comtés et les waqfs ; baisse avec les ravages des steppes et les invasions.",
     "Rises with county prosperity and waqfs; falls with steppe devastation and invasions."),
    ("pressure", "Pression", "Pressure",
     "Monte avec les terres non musulmanes, les guerres contre les musulmans et les invasions ; baisse avec un Protecteur et les victoires.",
     "Rises with non-Muslim lands, wars against Muslims and invasions; falls with a Protector and victories."),
]

# Conditions des phases (texte et code). Chaque année où la condition tient, la phase gagne des points.
PHASE_RULES = {
    "caliphate": ("oumma_front_authority >= 65\n\t\t\toumma_front_cohesion >= 50", "Autorité ≥ 65 et Cohésion ≥ 50", "Authority ≥ 65 and Cohesion ≥ 50"),
    "coexistence": ("oumma_front_prosperity >= 60\n\t\t\toumma_front_pressure < 40", "Prospérité ≥ 60 et Pression < 40", "Prosperity ≥ 60 and Pressure < 40"),
    "fragmentation": ("oumma_front_cohesion < 35", "Cohésion < 35", "Cohesion < 35"),
    "sultans": ("oumma_front_pressure >= 55\n\t\t\toumma_front_has_great_muslim_power >= 1", "Pression ≥ 55 et un grand souverain musulman", "Pressure ≥ 55 and a great Muslim ruler"),
    "crisis": ("OR = { oumma_front_pressure >= 75 oumma_front_prosperity < 25 }", "Pression ≥ 75, ou Prospérité < 25", "Pressure ≥ 75, or Prosperity < 25"),
    "renewal": ("OR = { sub_region_current_phase = oumma_phase_crisis sub_region_current_phase = oumma_phase_fragmentation }\n"
                "\t\t\tOR = { oumma_front_authority >= 50 oumma_front_prosperity >= 50 }",
                "Après une crise ou une fragmentation, Autorité ou Prospérité ≥ 50",
                "After a crisis or fragmentation, Authority or Prosperity ≥ 50"),
}

MOVEMENTS = [
    dict(key="legitimists", fr="Légitimistes", en="Legitimists",
         dfr="Les fidèles du calife. Ils renforcent l'Autorité et la Cohésion et veulent le retour du Califat universel.",
         den="Those loyal to the caliph. They strengthen Authority and Cohesion and want the Universal Caliphate back.",
         push={"authority": 20, "cohesion": 10}, phase="caliphate",
         elig="oumma_is_muslim_trigger = yes",
         ai=["add = 20 oumma_is_caliph_trigger = yes", "add = 20 top_liege = { oumma_is_caliph_trigger = yes }", "add = 10 has_trait = zealous"],
         mods={"legitimacy_gain_mult": "0.2", "monthly_piety_gain_mult": "0.1"}, reward="add_piety = 150"),
    dict(key="emirs", fr="Émirs indépendants", en="Independent Emirs",
         dfr="Les souverains qui veulent leur autonomie. Ils affaiblissent la Cohésion et poussent vers la Fragmentation.",
         den="Rulers who want their autonomy. They weaken Cohesion and push toward Fragmentation.",
         push={"cohesion": -25}, phase="fragmentation",
         elig="oumma_is_muslim_trigger = yes\n\t\t\t\thighest_held_title_tier >= tier_duchy",
         ai=["add = 20 has_trait = ambitious", "add = 15 is_independent_ruler = no", "add = 10 has_trait = arrogant"],
         mods={"monthly_prestige_gain_mult": "0.15", "vassal_opinion": "5"}, reward="add_prestige = 200"),
    dict(key="ghazis", fr="Ghazis", en="Ghazis",
         dfr="Les guerriers des frontières. Ils font baisser la Pression par la guerre et portent les sultans au pouvoir.",
         den="The frontier warriors. They lower Pressure through war and bring the sultans to power.",
         push={"pressure": -20}, phase="sultans",
         elig="oumma_is_muslim_trigger = yes",
         ai=["add = 20 has_trait = brave", "add = 15 any_war_enemy = { oumma_is_muslim_trigger = no }", "add = 10 has_trait = wrathful"],
         mods={"knight_effectiveness_mult": "0.15", "levy_size": "0.1"}, reward="add_prestige = 200"),
    dict(key="ulema", fr="Oulémas réformateurs", en="Reformist Ulema",
         dfr="Les cadis, muftis et savants. Ils relèvent la Prospérité et l'Autorité et préparent le Renouveau.",
         den="Qadis, muftis and scholars. They raise Prosperity and Authority and prepare the Renewal.",
         push={"prosperity": 10, "authority": 10}, phase="renewal",
         elig="oumma_is_muslim_trigger = yes",
         ai=["add = 20 learning >= 12", "add = 15 employs_court_position = oumma_mufti_court_position", "add = 10 has_trait = lifestyle_scholar"],
         mods={"monthly_lifestyle_xp_gain_mult": "0.1", "monthly_piety_gain_mult": "0.15"}, reward="add_piety = 150"),
    dict(key="protected", fr="Communautés protégées", en="Protected Communities",
         dfr="Les dhimmis : chrétiens, juifs, zoroastriens. Ils enrichissent le front et veulent la Coexistence.",
         den="The dhimmis: Christians, Jews, Zoroastrians. They enrich the front and want Coexistence.",
         push={"prosperity": 20}, phase="coexistence",
         elig="oumma_is_muslim_trigger = no",
         ai=["add = 30 top_liege = { oumma_is_muslim_trigger = yes }"],
         mods={"domain_tax_mult": "0.1", "different_faith_opinion": "10"}, reward="add_prestige = 150"),
]

# Actions de phase : décisions offertes quand le front de votre capitale est dans la phase.
# bonus : indicateur -> valeur ajoutée à la cible du front (s'estompe de 3 par an)
ACTIONS = [
    dict(key="proclaim_obedience", phase="caliphate", cost="piety = 100", valid="piety >= 100",
         bonus={"authority": 15, "cohesion": 5},
         fr="Proclamer l'obéissance au calife", en="Proclaim Obedience to the Caliph",
         dfr="Faites dire la prière au nom du calife dans tout votre royaume. L'Autorité du front grandit.",
         den="Have the prayer said in the caliph's name throughout your realm. The front's Authority grows.",
         cfr="Que l'on prie pour le calife", cen="Let us pray for the caliph"),
    dict(key="hold_fair", phase="coexistence", cost="gold = 150", valid="gold >= 150",
         bonus={"prosperity": 15},
         fr="Ouvrir une grande foire", en="Open a Great Fair",
         dfr="Marchands de toutes confessions se retrouvent sous votre protection. La Prospérité du front grandit.",
         den="Merchants of every faith meet under your protection. The front's Prosperity grows.",
         cfr="Que les marchands viennent", cen="Let the merchants come"),
    dict(key="unite_front", phase="fragmentation", cost="prestige = 200", valid="prestige >= 200",
         bonus={"cohesion": 15},
         fr="Appeler à l'union du front", en="Call for the Union of the Front",
         dfr="Réunissez les émirs du front et rappelez-leur ce qui les lie. La Cohésion du front grandit.",
         den="Gather the emirs of the front and remind them of what binds them. The front's Cohesion grows.",
         cfr="Unissons-nous", cen="Let us unite"),
    dict(key="call_jihad", phase="sultans", cost="piety = 150", valid="piety >= 150",
         bonus={"pressure": -15, "cohesion": 5},
         fr="Appeler au jihad", en="Call for Jihad",
         dfr="Rassemblez les combattants de la foi contre les ennemis du front. La Pression recule.",
         den="Rally the fighters of the faith against the front's enemies. Pressure recedes.",
         cfr="Aux armes", cen="To arms"),
    dict(key="call_for_help", phase="crisis", cost="prestige = 100", valid="prestige >= 100",
         bonus={"pressure": -10, "prosperity": 10},
         fr="Appeler les autres fronts à l'aide", en="Call the Other Fronts for Help",
         dfr="Envoyez des lettres aux souverains des autres fronts. Leurs secours font reculer la Pression et relèvent la Prospérité.",
         den="Send letters to the rulers of the other fronts. Their help lowers Pressure and restores Prosperity.",
         cfr="Envoyez les lettres", cen="Send the letters"),
    dict(key="found_madrasa", phase="renewal", cost="gold = 120", valid="gold >= 120",
         bonus={"authority": 10, "prosperity": 10},
         fr="Fonder une madrasa", en="Found a Madrasa",
         dfr="Une école de droit et de théologie forme les juges et les savants de demain. Autorité et Prospérité grandissent.",
         den="A school of law and theology trains tomorrow's judges and scholars. Authority and Prosperity grow.",
         cfr="Que l'on bâtisse", cen="Let it be built"),
]
