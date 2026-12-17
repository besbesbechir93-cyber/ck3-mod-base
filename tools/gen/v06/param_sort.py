"""0.6.4 : tri des effets des luttes vanilla pour le cycle de l'Oumma.

Chaque effet (paramètre de phase de lutte) est rangé par sens, et non plus en recopiant une phase vanilla :
- permanent : actif dans les 6 phases (ce qui définit l'Oumma, comme le soutien au calife) ;
- partagé : actif dans 2 à 5 phases qui lui conviennent ;
- propre : actif dans une seule phase.

Phases : cal = Califat, coe = Coexistence, fra = Fragmentation, sul = Sultans, cri = Crise, ren = Renouveau.
Un effet absent de cette table (nouvel effet après une mise à jour du jeu) garde l'ancienne correspondance
1 phase vanilla -> 1 phase de l'Oumma (repli), et le rapport le signale.
"""

ALL = ("cal", "coe", "fra", "sul", "cri", "ren")
PHASE_KEY = {"cal": "caliphate", "coe": "coexistence", "fra": "fragmentation", "sul": "sultans",
             "cri": "crisis", "ren": "renewal"}
PHASE_FR = {"cal": "Califat", "coe": "Coexistence", "fra": "Fragmentation", "sul": "Sultans", "cri": "Crise",
            "ren": "Renouveau"}

# param : (phases, libellé français)
SORT = {
    # --- Permanents : l'identité de l'Oumma, toutes phases
    "interfaith_marriages_available_between_involved_characters": (ALL, "Mariages entre fois des parties prenantes possibles"),
    "struggle_unlocks_befriend_schemes_for_everyone": (ALL, "Tout le monde peut se lier d'amitié (intrigue)"),
    "completing_building_in_temple_gives_piety": (ALL, "Achever un bâtiment de temple donne de la piété"),
    "less_dissolution_more_claimants": (ALL, "Soutien au calife : moins de dissolution, plus de prétendants"),
    "same_faith_friend_piety_gain": (ALL, "Les amis de même foi rapportent de la piété"),
    # --- Calife : protégé partout sauf en Crise (c'est la phase où le califat peut tomber)
    "caliph_cant_be_dissolutioned": (("cal", "coe", "fra", "sul", "ren"), "Le califat ne peut pas être dissous"),
    "unlocks_claim_throne_for_caliph_vassals": (("cal", "fra"), "Les vassaux du calife peuvent revendiquer son trône"),
    "fp3_caliph_gets_cheaper_subjugation_cb": (("cal", "ren"), "Guerre de soumission moins chère pour le calife"),
    "cheaper_incursions_vs_caliph": (("fra", "cri"), "Incursions contre le calife moins chères"),
    "empowered_vizierate": (("cal", "fra"), "Vizirat renforcé"),
    "piety_level_affects_vassalage_acceptance": (("cal", "fra", "ren"), "La piété pèse sur l'acceptation de la vassalité"),
    # --- Paix et diplomatie : Califat, Coexistence, Renouveau
    "apply_truce_when_sending_ward": (("cal", "coe", "ren"), "Envoyer un pupille crée une trêve"),
    "invasion_conquest_war_cannot_be_declared": (("cal", "coe", "ren"), "Guerres d'invasion interdites dans la région"),
    "holy_wars_in_region_cannot_be_declared": (("coe", "ren"), "Guerres saintes interdites dans la région"),
    "truces_by_involved_or_interlopers_within_region_longer": (("cal", "coe", "ren"), "Trêves plus longues"),
    "struggle_cheaper_buy_truce": (("coe", "ren"), "Acheter une trêve coûte moins cher"),
    "struggle_cb_cost_major": (("coe", "ren"), "Casus belli beaucoup plus chers"),
    "struggle_clash_restricted_to_single_county": (("coe", "ren"), "Les affrontements se limitent à un comté"),
    "white_peace_acceptance_between_involved_or_interloper_with_region_easier": (("coe", "ren"), "Paix blanche plus facile"),
    "involved_form_alliances_with_each_other_easier": (("coe", "ren"), "Alliances plus faciles entre parties prenantes"),
    "involved_or_interloper_diff_faith_wars_in_struggle_region_more_expensive_prestige_costs": (("cal", "ren"), "Guerres contre une autre foi plus chères en prestige"),
    "piety_from_new_alliance": (("cal", "coe", "ren"), "Une nouvelle alliance rapporte de la piété"),
    "release_prisoner_diff_culture_gives_prestige": (("cal", "coe", "ren"), "Libérer un prisonnier d'une autre culture donne du prestige"),
    "release_prisoner_diff_faith_gives_prestige": (("coe", "ren"), "Libérer un prisonnier d'une autre foi donne du prestige"),
    # --- Culture et savoir : Califat, Coexistence, Renouveau
    "gain_acceptance_when_developing_other_culture_county": (("cal", "coe", "ren"), "Développer un comté d'une autre culture donne de l'acceptation"),
    "easier_culture_hybridising_for_involved_and_interlopers": (("cal", "coe"), "Hybridation culturelle plus facile"),
    "county_culture_conversion_in_region_proceeds_faster": (("cal", "ren"), "Conversion culturelle des comtés plus rapide"),
    "cheaper_to_convert_to_struggle_culture": (("cal", "ren"), "Adopter la culture de la région coûte moins cher"),
    "learning_languages_gives_piety": (("cal", "coe"), "Apprendre une langue donne de la piété"),
    "learning_languages_gives_prestige": (("cal", "ren"), "Apprendre une langue donne du prestige"),
    "struggle_agents_less_likely_to_join_schemes": (("cal", "coe"), "Les agents rejoignent moins les intrigues"),
    "struggle_prestige_from_feast": (("cal", "coe"), "Les festins donnent du prestige"),
    "unlocks_golden_age_jewish_science_decision": (("cal", "coe"), "Décision : âge d'or de la science juive"),
    "unlocks_build_pilgrim_roads_decision": (("cal", "coe"), "Décision : routes de pèlerinage"),
    "unlocks_epic_commission_for_independent_rulers": (("cal", "ren"), "Commande d'épopée pour les souverains indépendants"),
    "granting_title_to_local_noble_gives_prestige": (("cal", "ren"), "Donner un titre à un noble local donne du prestige"),
    "completing_building_in_castle_gives_prosperity": (("cal", "ren"), "Achever un bâtiment de château donne de la prospérité"),
    # --- Coexistence seule
    "county_conversion_disabled_for_involved_faiths_within_region": (("coe",), "Pas de conversion des comtés entre fois de la région"),
    "interfaith_marriages_between_involved_characters_gives_piety": (("coe",), "Les mariages entre fois donnent de la piété"),
    "struggle_becoming_friend_gives_prestige": (("coe",), "Se faire un ami donne du prestige"),
    "struggle_cannot_execute_involved_prisoners": (("coe",), "Impossible d'exécuter les prisonniers des parties prenantes"),
    "struggle_gifts_involved_diff_faith_culture_leads_to_friendship": (("coe",), "Un cadeau à une autre foi ou culture mène à l'amitié"),
    "struggle_grant_titles_diff_faith_culture_to_leads_to_friendship": (("coe",), "Donner un titre à une autre foi ou culture mène à l'amitié"),
    # --- Renouveau seul
    "struggle_grant_titles_diff_faith_culture_gives_prestige": (("ren",), "Donner un titre à une autre foi ou culture donne du prestige"),
    "unlocks_enforce_truces_interaction": (("ren",), "Interaction : faire respecter les trêves"),
    # --- Morcellement politique : Fragmentation (+ Renouveau pour recoller)
    "fp3_sway_scheme_more_powerful": (("coe", "fra"), "Influencer (intrigue) plus efficace"),
    "fp3_sway_vassals_removes_disloyalty": (("fra", "ren"), "Influencer un vassal efface sa déloyauté"),
    "offer_vassalization_removes_disloyalty": (("fra", "ren"), "Offrir la vassalité efface la déloyauté"),
    "granting_independence_to_non_dejure_gives_renown": (("fra", "ren"), "Rendre l'indépendance donne du renom"),
    "county_faith_conversion_in_region_proceeds_slower": (("fra", "ren"), "Conversion religieuse des comtés plus lente"),
    "demand_submission_interaction_unlocked": (("fra", "sul"), "Interaction : exiger la soumission"),
    "install_loyalist_cb_unlocked": (("fra", "sul"), "Casus belli : installer un loyaliste"),
    "can_trade_piety_for_marriage_acceptance": (("fra", "sul"), "La piété peut acheter un mariage"),
    "county_culture_conversion_in_region_proceeds_slower": (("fra", "sul"), "Conversion culturelle des comtés plus lente"),
    "struggle_different_culture_more_likely_to_use_minority_stance": (("fra",), "Les autres cultures prennent plus souvent la posture minoritaire"),
    "struggle_prestige_from_befriending_same_culture": (("fra",), "Se lier à sa propre culture donne du prestige"),
    "struggle_prestige_install_same_culture_claimant": (("fra",), "Installer un prétendant de sa culture donne du prestige"),
    "unlocks_abandon_hook_for_all": (("fra",), "Tout le monde peut abandonner un moyen de pression"),
    "unlocks_challenge_house_head_for_clans": (("fra",), "Les clans peuvent défier le chef de maison"),
    # --- Guerre : Sultans (+ Fragmentation ou Crise)
    "involved_or_interloper_wars_in_struggle_region_cheaper_costs": (("fra", "sul"), "Guerres dans la région moins chères"),
    "struggle_cb_cost_minor": (("fra", "sul"), "Casus belli un peu moins chers"),
    "struggle_high_impact_on_terrain_danger": (("sul", "cri"), "Le terrain est plus dangereux"),
    "truces_by_involved_or_interlopers_within_region_shorter": (("sul", "cri"), "Trêves plus courtes"),
    "unlocks_border_raid_casus_belli": (("sul", "cri"), "Casus belli : raid frontalier"),
    "holy_order_can_be_created_by_dukes": (("sul", "cri"), "Les ducs peuvent créer un ordre saint"),
    "unlocks_secure_iberian_foothold_decision": (("sul", "cri"), "Décision : s'assurer une tête de pont ibérique"),
    "unlocks_truce_purchasing_interaction": (("sul", "cri"), "Interaction : acheter une trêve"),
    "unlocks_demand_payments_for_all": (("sul", "cri"), "Tout le monde peut exiger un paiement"),
    "claims_in_region_more_expensive_to_press_for_uninvolved": (("cal", "sul"), "Revendications plus chères pour les étrangers à la région"),
    "county_faith_conversion_in_region_proceeds_faster": (("sul", "cri"), "Conversion religieuse des comtés plus rapide"),
    "cheaper_to_convert_to_struggle_faith": (("sul", "cri"), "Adopter la foi de la région coûte moins cher"),
    "piety_from_converting_county": (("sul", "ren"), "Convertir un comté donne de la piété"),
    "piety_from_converting_involved_rulers": (("sul", "cri"), "Convertir un souverain de la région donne de la piété"),
    "interfaith_marriages_between_involved_characters_costs_piety": (("sul",), "Les mariages entre fois coûtent de la piété"),
    "involved_or_interloper_wars_in_struggle_region_cheaper_piety_costs": (("sul",), "Guerres dans la région moins chères en piété"),
    "powerful_vassal_can_claim_liege_titles": (("sul",), "Un vassal puissant peut revendiquer les titres de son suzerain"),
    "unlocks_claim_throne_for_powerful_vassals": (("sul",), "Les vassaux puissants peuvent revendiquer le trône"),
    "unlocks_expedite_scheme_decision": (("sul",), "Décision : précipiter une intrigue"),
    "unlocks_forced_vassalization_casus_belli": (("sul",), "Casus belli : vassalisation forcée"),
    # --- Opportunistes : Crise (+ Fragmentation)
    "claims_in_region_cost_prestige_not_gold_for_involved_parties": (("fra", "cri"), "Les revendications coûtent du prestige au lieu d'or"),
    "involved_or_interloper_wars_in_struggle_region_cheaper_prestige_costs": (("fra", "cri"), "Guerres dans la région moins chères en prestige"),
    "unlocks_bargain_fealty_interaction": (("fra", "cri"), "Interaction : marchander sa fidélité"),
    "unlocks_claim_throne_for_all": (("fra", "cri"), "Tout le monde peut revendiquer un trône"),
    "unlocks_incite_revolts_interaction": (("fra", "cri"), "Interaction : inciter à la révolte"),
    "unlocks_sell_minor_title_for_kings_and_higher": (("fra", "cri"), "Les rois peuvent vendre un titre mineur"),
    "unlocks_iberian_reclamation_casus_belli": (("fra", "cri"), "Casus belli : reconquête ibérique"),
    "unlocks_abduct_for_all": (("cri",), "Tout le monde peut enlever quelqu'un"),
    "unlocks_buy_claim_for_all": (("cri",), "Tout le monde peut acheter une revendication"),
    "unlocks_contract_assistance_interaction": (("cri",), "Interaction : demander une aide contractuelle"),
    "unlocks_fabricate_hooks_for_all": (("cri",), "Tout le monde peut fabriquer un moyen de pression"),
}

# Effets qu'aucun script du jeu ne lit
_ENG = "lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle"
ENGINE = {
    "less_dissolution_more_claimants": _ENG,
    "struggle_cb_cost_major": _ENG,
    "struggle_cb_cost_minor": _ENG,
    "install_loyalist_cb_unlocked": _ENG,
    "struggle_high_impact_on_terrain_danger": _ENG,
    "caliph_cant_be_dissolutioned": "repris par le mod : chaque année, le califat est protégé ou non selon la phase de son front",
}
MOD_HANDLED = {"caliph_cant_be_dissolutioned"}


def category(phases):
    n = len(set(phases))
    return "permanent" if n == len(ALL) else ("propre" if n == 1 else "partagé")
