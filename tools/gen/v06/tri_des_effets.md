# Tri des effets des luttes (0.6.4)

Chaque effet des luttes ibérique et perse est rangé par son sens : **permanent** (les 6 phases), **partagé** (2 à 5 phases) ou **propre** à une phase. Le soutien au calife (traits partisan et opposant, chaque année) est permanent lui aussi, hors tableau.

Colonne « Branché » : nombre de tests du jeu reliés au cycle. 0 veut dire que l'effet n'agit pas encore dans le cycle, la raison est écrite après son nom.

| Groupe | Nombre |
|---|---|
| Permanent | 5 |
| Partagé | 62 |
| Propre | 23 |

## Effets par phase

| Phase | Effets actifs |
|---|---|
| Califat | 30 |
| Coexistence | 32 |
| Fragmentation | 33 |
| Sultans | 30 |
| Crise | 27 |
| Renouveau | 35 |

## Permanents (5)

| Effet | Phases de l'Oumma | Avant (vanilla) | Branché |
|---|---|---|---|
| Achever un bâtiment de temple donne de la piété (`completing_building_in_temple_gives_piety`) | toutes | iberia_compromise, persia_stabilisation, persia_unrest | 1 |
| Mariages entre fois des parties prenantes possibles (`interfaith_marriages_available_between_involved_characters`) | toutes | iberia_compromise, iberia_conciliation, iberia_hostility, iberia_opportunity | 3 |
| Soutien au calife : moins de dissolution, plus de prétendants — lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle (`less_dissolution_more_claimants`) | toutes | persia_stabilisation, persia_unrest | 0 |
| Les amis de même foi rapportent de la piété (`same_faith_friend_piety_gain`) | toutes | iberia_compromise, persia_stabilisation | 1 |
| Tout le monde peut se lier d'amitié (intrigue) (`struggle_unlocks_befriend_schemes_for_everyone`) | toutes | iberia_conciliation, iberia_opportunity, persia_stabilisation | 3 |

## Partagés (62)

| Effet | Phases de l'Oumma | Avant (vanilla) | Branché |
|---|---|---|---|
| Le califat ne peut pas être dissous — repris par le mod : chaque année, le califat est protégé ou non selon la phase de son front (`caliph_cant_be_dissolutioned`) | Califat, Coexistence, Fragmentation, Sultans, Renouveau | persia_stabilisation, persia_unrest | mod |
| Envoyer un pupille crée une trêve (`apply_truce_when_sending_ward`) | Califat, Coexistence, Renouveau | iberia_compromise, persia_stabilisation | 4 |
| Développer un comté d'une autre culture donne de l'acceptation (`gain_acceptance_when_developing_other_culture_county`) | Califat, Coexistence, Renouveau | iberia_opportunity, persia_stabilisation | 1 |
| Guerres d'invasion interdites dans la région (`invasion_conquest_war_cannot_be_declared`) | Califat, Coexistence, Renouveau | iberia_compromise, iberia_conciliation, persia_stabilisation | 3 |
| Une nouvelle alliance rapporte de la piété (`piety_from_new_alliance`) | Califat, Coexistence, Renouveau | iberia_compromise, persia_stabilisation | 2 |
| Libérer un prisonnier d'une autre culture donne du prestige (`release_prisoner_diff_culture_gives_prestige`) | Califat, Coexistence, Renouveau | iberia_compromise, iberia_conciliation, persia_stabilisation | 1 |
| Trêves plus longues (`truces_by_involved_or_interlopers_within_region_longer`) | Califat, Coexistence, Renouveau | iberia_compromise, iberia_conciliation | 1 |
| La piété pèse sur l'acceptation de la vassalité (`piety_level_affects_vassalage_acceptance`) | Califat, Fragmentation, Renouveau | persia_unrest | 2 |
| Hybridation culturelle plus facile (`easier_culture_hybridising_for_involved_and_interlopers`) | Califat, Coexistence | iberia_conciliation | 2 |
| Apprendre une langue donne de la piété — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`learning_languages_gives_piety`) | Califat, Coexistence | iberia_conciliation | 0 |
| Les agents rejoignent moins les intrigues (`struggle_agents_less_likely_to_join_schemes`) | Califat, Coexistence | iberia_conciliation | 3 |
| Les festins donnent du prestige (`struggle_prestige_from_feast`) | Califat, Coexistence | iberia_conciliation | 3 |
| Décision : routes de pèlerinage (`unlocks_build_pilgrim_roads_decision`) | Califat, Coexistence | iberia_conciliation | 1 |
| Décision : âge d'or de la science juive (`unlocks_golden_age_jewish_science_decision`) | Califat, Coexistence | iberia_conciliation | 1 |
| Vizirat renforcé — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`empowered_vizierate`) | Califat, Fragmentation | persia_unrest | 0 |
| Les vassaux du calife peuvent revendiquer son trône (`unlocks_claim_throne_for_caliph_vassals`) | Califat, Fragmentation | persia_stabilisation | 1 |
| Revendications plus chères pour les étrangers à la région (`claims_in_region_more_expensive_to_press_for_uninvolved`) | Califat, Sultans | iberia_hostility | 1 |
| Adopter la culture de la région coûte moins cher (`cheaper_to_convert_to_struggle_culture`) | Califat, Renouveau | iberia_opportunity | 1 |
| Achever un bâtiment de château donne de la prospérité (`completing_building_in_castle_gives_prosperity`) | Califat, Renouveau | iberia_compromise | 1 |
| Conversion culturelle des comtés plus rapide (`county_culture_conversion_in_region_proceeds_faster`) | Califat, Renouveau | iberia_compromise | 1 |
| Guerre de soumission moins chère pour le calife (`fp3_caliph_gets_cheaper_subjugation_cb`) | Califat, Renouveau | persia_unrest | 1 |
| Donner un titre à un noble local donne du prestige (`granting_title_to_local_noble_gives_prestige`) | Califat, Renouveau | iberia_opportunity, persia_stabilisation | 2 |
| Guerres contre une autre foi plus chères en prestige (`involved_or_interloper_diff_faith_wars_in_struggle_region_more_expensive_prestige_costs`) | Califat, Renouveau | iberia_compromise | 2 |
| Apprendre une langue donne du prestige — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`learning_languages_gives_prestige`) | Califat, Renouveau | iberia_opportunity, persia_stabilisation | 0 |
| Commande d'épopée pour les souverains indépendants (`unlocks_epic_commission_for_independent_rulers`) | Califat, Renouveau | iberia_opportunity, persia_stabilisation | 1 |
| Influencer (intrigue) plus efficace — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`fp3_sway_scheme_more_powerful`) | Coexistence, Fragmentation | persia_unrest | 0 |
| Guerres saintes interdites dans la région (`holy_wars_in_region_cannot_be_declared`) | Coexistence, Renouveau | iberia_compromise, iberia_conciliation, iberia_hostility, iberia_opportunity | 3 |
| Alliances plus faciles entre parties prenantes (`involved_form_alliances_with_each_other_easier`) | Coexistence, Renouveau | iberia_conciliation | 1 |
| Libérer un prisonnier d'une autre foi donne du prestige (`release_prisoner_diff_faith_gives_prestige`) | Coexistence, Renouveau | iberia_compromise, iberia_conciliation | 1 |
| Casus belli beaucoup plus chers — lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle (`struggle_cb_cost_major`) | Coexistence, Renouveau | iberia_compromise, iberia_conciliation | 0 |
| Acheter une trêve coûte moins cher (`struggle_cheaper_buy_truce`) | Coexistence, Renouveau | iberia_compromise, iberia_conciliation | 3 |
| Les affrontements se limitent à un comté (`struggle_clash_restricted_to_single_county`) | Coexistence, Renouveau | iberia_compromise, iberia_conciliation | 1 |
| Paix blanche plus facile (`white_peace_acceptance_between_involved_or_interloper_with_region_easier`) | Coexistence, Renouveau | iberia_compromise | 2 |
| La piété peut acheter un mariage (`can_trade_piety_for_marriage_acceptance`) | Fragmentation, Sultans | persia_unrest | 1 |
| Conversion culturelle des comtés plus lente (`county_culture_conversion_in_region_proceeds_slower`) | Fragmentation, Sultans | iberia_hostility | 1 |
| Interaction : exiger la soumission (`demand_submission_interaction_unlocked`) | Fragmentation, Sultans | persia_unrest | 1 |
| Casus belli : installer un loyaliste — lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle (`install_loyalist_cb_unlocked`) | Fragmentation, Sultans | persia_unrest | 0 |
| Guerres dans la région moins chères (`involved_or_interloper_wars_in_struggle_region_cheaper_costs`) | Fragmentation, Sultans | iberia_hostility | 2 |
| Casus belli un peu moins chers — lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle (`struggle_cb_cost_minor`) | Fragmentation, Sultans | iberia_hostility | 0 |
| Incursions contre le calife moins chères (`cheaper_incursions_vs_caliph`) | Fragmentation, Crise | persia_unrest | 2 |
| Les revendications coûtent du prestige au lieu d'or — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`claims_in_region_cost_prestige_not_gold_for_involved_parties`) | Fragmentation, Crise | iberia_opportunity | 0 |
| Guerres dans la région moins chères en prestige (`involved_or_interloper_wars_in_struggle_region_cheaper_prestige_costs`) | Fragmentation, Crise | iberia_opportunity | 2 |
| Interaction : marchander sa fidélité (`unlocks_bargain_fealty_interaction`) | Fragmentation, Crise | iberia_opportunity | 1 |
| Tout le monde peut revendiquer un trône (`unlocks_claim_throne_for_all`) | Fragmentation, Crise | iberia_opportunity, persia_unrest | 1 |
| Casus belli : reconquête ibérique (`unlocks_iberian_reclamation_casus_belli`) | Fragmentation, Crise | iberia_compromise, iberia_conciliation | 1 |
| Interaction : inciter à la révolte (`unlocks_incite_revolts_interaction`) | Fragmentation, Crise | iberia_opportunity | 2 |
| Les rois peuvent vendre un titre mineur (`unlocks_sell_minor_title_for_kings_and_higher`) | Fragmentation, Crise | iberia_opportunity | 2 |
| Conversion religieuse des comtés plus lente (`county_faith_conversion_in_region_proceeds_slower`) | Fragmentation, Renouveau | iberia_compromise, iberia_hostility | 1 |
| Influencer un vassal efface sa déloyauté — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`fp3_sway_vassals_removes_disloyalty`) | Fragmentation, Renouveau | persia_unrest | 0 |
| Rendre l'indépendance donne du renom (`granting_independence_to_non_dejure_gives_renown`) | Fragmentation, Renouveau | iberia_compromise, persia_stabilisation | 1 |
| Offrir la vassalité efface la déloyauté (`offer_vassalization_removes_disloyalty`) | Fragmentation, Renouveau | persia_unrest | 2 |
| Adopter la foi de la région coûte moins cher (`cheaper_to_convert_to_struggle_faith`) | Sultans, Crise | iberia_opportunity | 1 |
| Conversion religieuse des comtés plus rapide (`county_faith_conversion_in_region_proceeds_faster`) | Sultans, Crise | iberia_opportunity | 1 |
| Les ducs peuvent créer un ordre saint (`holy_order_can_be_created_by_dukes`) | Sultans, Crise | iberia_hostility | 2 |
| Convertir un souverain de la région donne de la piété (`piety_from_converting_involved_rulers`) | Sultans, Crise | persia_unrest | 6 |
| Le terrain est plus dangereux — lu par le moteur du jeu seulement : actif dans une lutte vanilla, pas dans le cycle (`struggle_high_impact_on_terrain_danger`) | Sultans, Crise | iberia_hostility | 0 |
| Trêves plus courtes (`truces_by_involved_or_interlopers_within_region_shorter`) | Sultans, Crise | iberia_hostility | 1 |
| Casus belli : raid frontalier (`unlocks_border_raid_casus_belli`) | Sultans, Crise | iberia_hostility, iberia_opportunity | 2 |
| Tout le monde peut exiger un paiement (`unlocks_demand_payments_for_all`) | Sultans, Crise | iberia_opportunity | 1 |
| Décision : s'assurer une tête de pont ibérique (`unlocks_secure_iberian_foothold_decision`) | Sultans, Crise | iberia_hostility, iberia_opportunity | 1 |
| Interaction : acheter une trêve (`unlocks_truce_purchasing_interaction`) | Sultans, Crise | iberia_hostility, iberia_opportunity | 1 |
| Convertir un comté donne de la piété (`piety_from_converting_county`) | Sultans, Renouveau | persia_unrest | 1 |

## Propres (23)

| Effet | Phases de l'Oumma | Avant (vanilla) | Branché |
|---|---|---|---|
| Pas de conversion des comtés entre fois de la région (`county_conversion_disabled_for_involved_faiths_within_region`) | Coexistence | iberia_conciliation | 1 |
| Les mariages entre fois donnent de la piété (`interfaith_marriages_between_involved_characters_gives_piety`) | Coexistence | iberia_conciliation | 1 |
| Se faire un ami donne du prestige (`struggle_becoming_friend_gives_prestige`) | Coexistence | iberia_conciliation | 1 |
| Impossible d'exécuter les prisonniers des parties prenantes (`struggle_cannot_execute_involved_prisoners`) | Coexistence | iberia_conciliation | 2 |
| Un cadeau à une autre foi ou culture mène à l'amitié (`struggle_gifts_involved_diff_faith_culture_leads_to_friendship`) | Coexistence | iberia_conciliation | 1 |
| Donner un titre à une autre foi ou culture mène à l'amitié (`struggle_grant_titles_diff_faith_culture_to_leads_to_friendship`) | Coexistence | iberia_conciliation | 1 |
| Les autres cultures prennent plus souvent la posture minoritaire — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris) (`struggle_different_culture_more_likely_to_use_minority_stance`) | Fragmentation | persia_unrest | 0 |
| Se lier à sa propre culture donne du prestige (`struggle_prestige_from_befriending_same_culture`) | Fragmentation | persia_unrest | 1 |
| Installer un prétendant de sa culture donne du prestige (`struggle_prestige_install_same_culture_claimant`) | Fragmentation | persia_unrest | 2 |
| Tout le monde peut abandonner un moyen de pression (`unlocks_abandon_hook_for_all`) | Fragmentation | persia_unrest | 1 |
| Les clans peuvent défier le chef de maison (`unlocks_challenge_house_head_for_clans`) | Fragmentation | persia_unrest | 1 |
| Les mariages entre fois coûtent de la piété (`interfaith_marriages_between_involved_characters_costs_piety`) | Sultans | iberia_hostility | 2 |
| Guerres dans la région moins chères en piété (`involved_or_interloper_wars_in_struggle_region_cheaper_piety_costs`) | Sultans | iberia_hostility | 2 |
| Un vassal puissant peut revendiquer les titres de son suzerain (`powerful_vassal_can_claim_liege_titles`) | Sultans | iberia_hostility | 1 |
| Les vassaux puissants peuvent revendiquer le trône (`unlocks_claim_throne_for_powerful_vassals`) | Sultans | iberia_hostility | 1 |
| Décision : précipiter une intrigue (`unlocks_expedite_scheme_decision`) | Sultans | iberia_hostility | 1 |
| Casus belli : vassalisation forcée (`unlocks_forced_vassalization_casus_belli`) | Sultans | iberia_hostility | 1 |
| Tout le monde peut enlever quelqu'un (`unlocks_abduct_for_all`) | Crise | iberia_opportunity | 2 |
| Tout le monde peut acheter une revendication (`unlocks_buy_claim_for_all`) | Crise | iberia_opportunity | 1 |
| Interaction : demander une aide contractuelle (`unlocks_contract_assistance_interaction`) | Crise | iberia_opportunity | 6 |
| Tout le monde peut fabriquer un moyen de pression (`unlocks_fabricate_hooks_for_all`) | Crise | iberia_opportunity | 3 |
| Donner un titre à une autre foi ou culture donne du prestige (`struggle_grant_titles_diff_faith_culture_gives_prestige`) | Renouveau | iberia_compromise | 3 |
| Interaction : faire respecter les trêves (`unlocks_enforce_truces_interaction`) | Renouveau | iberia_compromise | 4 |
