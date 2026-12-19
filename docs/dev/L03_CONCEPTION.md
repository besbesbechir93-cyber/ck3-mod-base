# L03 — Cycle politique et mouvements

## L03-1 : ordre politique lu depuis les accords (implémenté, non testé en jeu)
Run du 19/12/2026, au-dessus de L02-1. Actif seulement sous la règle **Accords négociés**. Sans la règle, le cycle 0.8.8 est inchangé.

### Ce qui change
| Avant (0.8.8) | Sous la règle (L03-1) |
|---|---|
| Califat : autorité ≥ 65 et cohésion ≥ 50 (statistiques) | **Ordre califal** : ≥ 40 % des comtés musulmans du front sous un calife, un souverain qui reconnaît un calife, un membre ou l'hégémon du Dar |
| Sultans : pression ≥ 55 et grande puissance (contradiction E-003) | **Ordre sultanal** : ≥ 40 % sous un protecteur de califat (mandat L01 actif) |
| Fragmentation : cohésion < 35 | **Sans allégeance** : ≥ 50 % sous des souverains musulmans sans aucun accord |
| Usure de phase annuelle (`oumma_catalyst_phase_fatigue`) | Supprimée ; `max_duration` reste la borne |
| Coexistence, crise, renouveau, bilans de stabilité, guerres, invasions | Inchangés (couche civilisationnelle, L04) |

### Calcul (`oumma_l03_front_order_effect`, une passe annuelle par front éveillé)
- Chaque comté est attribué au suzerain suprême (pas de double comptage vassal/suzerain). Priorité sultanal > califal > sans allégeance.
- Variables du front (écrivain unique) : `oumma_l03_{muslim,caliphal,sultanal,emiral}_count`, `oumma_l03_candidate`, `oumma_l03_previous_candidate`, `oumma_l03_order` (flag caliphal/sultanal/emiral/mixed).
- **Hystérésis** : l'ordre établi ne change qu'après deux bilans concordants.
- L'ordre établi donne chaque année (après l'âge minimal de phase) 35 points vers la phase correspondante. Un ordre « mixed » ne pousse rien.

### Catalyseurs d'accords (front de la capitale de l'acteur)
| Catalyseur | Déclencheur | Points |
|---|---|---|
| `oumma_catalyst_l03_pact_sealed` | Reconnaissance, investiture, adhésion au Dar acceptées | Califat 15, coexistence 5 |
| `oumma_catalyst_l03_pact_defended` | Mandat défensif conclu, appel au secours honoré (L01 ou L02) | Sultans 15 |
| `oumma_catalyst_l03_pact_broken` | Appel refusé, sortie du Dar, dissolution | Fragmentation 20, crise 10 |

### Interface
Infobulle sur « Sous la bannière » de la fenêtre de l'Oumma : parts califale, sultanale et sans allégeance du front sélectionné.

### Scénarios d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| P01 | Nouvelle partie avec la règle, 10 ans d'observation | Aucun point d'usure ; parts affichées ; ordres établis après 2 bilans |
| P02 | Un roi reconnaît le calife dans un front | Catalyseur « Accord conclu » ; part califale en hausse au bilan suivant |
| P03 | Mandat défensif conclu puis appel refusé | « Engagement honoré », puis « Engagement rompu » ; front poussé vers fragmentation |
| P04 | Front sans aucun accord | Ordre « sans allégeance », points vers fragmentation |
| P05 | Règle désactivée | Cycle 0.8.8 identique (usure, conditions statistiques) |

## L03-2 : mouvements et actions concrètes (implémenté, non testé en jeu)
Run du 19/12/2026, au-dessus de L03-1. Tout est sous la règle **Accords négociés** ; sans elle, mouvements et décisions 0.8.8 sont inchangés.

### Mouvements
| Avant (0.8.8) | Sous la règle (L03-2) |
|---|---|
| Puissance = taille du royaume de chaque membre : un vassal et son suzerain comptent deux fois les mêmes comtés | Chaque comté du front compte pour **un seul** mouvement : celui du membre le plus proche en remontant la chaîne vassal → suzerain (5 niveaux). Parts = comtés attribués / comtés tenus du front |
| Chef = plus grand royaume | Chef = membre le plus puissant, la puissance lisant les comtés attribués (`oumma_v08_mv_power`) ; remplacé au bilan suivant s'il meurt ou part |
| Adhésion libre, changement à volonté | Changer ou quitter impose **5 ans** d'attente (`oumma_l03_mv_cooldown`) et efface le service rendu |
| IA : tirage selon les traits | IA guidée par ses accords réels : reconnaissance/Dar → Légitimistes (+40), protecteur → Ghazis (+30), aucun accord → Émirs (+30), jamais Émir si lié au calife. Révision annuelle : un émir qui reconnaît le calife quitte ; un légitimiste indépendant sans accord part (20 %) ; un ghazi en paix sans service part (10 %) |
| Récompense automatique quand la phase visée arrive | Récompense seulement pour les membres qui ont **rendu un service** depuis moins de 15 ans (`oumma_l03_mv_service`) |

Services : Légitimistes = accord conclu (reconnaissance, investiture, adhésion au Dar, trêve d'union acceptée) ; Ghazis = engagement honoré (mandat, appel au secours, ralliement à un jihad ou à un appel) ; Émirs = engagement rompu ; Oulémas = madrasa bâtie ; Communautés protégées = grande foire tenue dans leur front.

Écrivain unique : `oumma_l03_mv_effects.txt` (variables front `oumma_l03_mv_total`, `oumma_l03_mv_n_*`, personnage `oumma_l03_mv_counties`, `oumma_l03_mv_service`, `oumma_l03_mv_cooldown`). Sous la règle, il réécrit `oumma_mv_share_*` et `oumma_leader_*` après le calcul 0.8.8, donc l'interface et le bilan de société lisent les nouvelles valeurs sans changement de GUI.

### Les six décisions de phase (E-006)
Les six anciennes décisions sont masquées sous la règle. Chacune est remplacée par une voie qui produit un fait observable, ou ne coûte rien si rien ne se passe.

| Phase | Ancienne décision (bonus d'indicateur) | Remplacement sous la règle |
|---|---|---|
| Califat | Proclamer l'obéissance | Voie réelle existante : interactions L01 de reconnaissance et d'investiture, adhésion au Dar (L02) |
| Coexistence | Ouvrir une grande foire | `oumma_l03_hold_fair_decision` : exige une communauté protégée dans la capitale ; 150 or ; communauté +5 points (60 au plus), modificateur de comté « Grande foire » 5 ans (impôts +10 %, croissance de prospérité +15 %), catalyseur Commerce florissant |
| Fragmentation | Appeler à l'union | `oumma_l03_union_truce_decision` : souverain indépendant ; chaque souverain indépendant musulman du front peut jurer une **trêve de 10 ans** ; les Émirs refusent ; 150 prestige seulement si au moins un accepte ; catalyseur Accord conclu |
| Sultans | Appeler au jihad | `oumma_l03_call_jihad_decision` : guerre contre un non-musulman ; jusqu'à 3 souverains indépendants en paix du même front **entrent dans la guerre** ; 100 piété seulement si au moins un répond ; Engagement honoré sur leur front |
| Crise | Appeler les autres fronts | `oumma_l03_call_for_help_decision` : défenseur principal ; jusqu'à 3 souverains d'**autres fronts** entrent comme défenseurs ; 100 prestige seulement si au moins un répond |
| Renouveau | Fonder une madrasa | Voie réelle existante : bâtir le quartier ou la salle de madrasa ; à l'achèvement (`on_building_completed`, une fois par province), catalyseur Patronage savant et service des Oulémas pour le commanditaire |

### Limites connues
- `check_mod.py` signale `oumma_l03_mv_service_` comme non défini : le nom est composé par paramètre (`oumma_l03_mv_service_$CATALYST$_effect`) ; les quatre effets cibles existent. À confirmer en jeu (erreur.log).
- Les réponses des IA aux ralliements et à la trêve sont tirées immédiatement (pas de lettre ni de délai). Les joueurs humains ne sont pas sollicités.
- Les Communautés protégées ne rendent service que si un souverain musulman tient une foire dans leur front.

### Scénarios d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| M01 | Front avec un sultan et deux vassaux dans des mouvements différents | Somme des parts ≤ 100 % ; les comtés du vassal vont à son mouvement, le reste au sultan |
| M02 | Le chef d'un mouvement meurt | Nouveau chef au bilan suivant (puissance = comtés attribués) |
| M03 | Joueur quitte un mouvement puis rouvre la décision | Décision invalide 5 ans, infobulle de délai |
| M04 | Phase Califat arrive ; un légitimiste a reconnu le calife, un autre non | Seul le premier reçoit la récompense |
| M05 | IA émir qui reconnaît ensuite le calife | Quitte les Émirs au bilan suivant, ne peut plus les choisir |
| M06 | Phase Sultans, guerre contre un royaume chrétien, appel au jihad | 0 à 3 alliés entrent dans la guerre ; piété prélevée seulement si ≥ 1 ; toasts |
| M07 | Phase Crise, défenseur principal, appel aux autres fronts | Alliés d'autres fronts défenseurs ; Engagement honoré sur leurs fronts |
| M08 | Phase Fragmentation, trêve d'union | Trêves de 10 ans visibles dans la diplomatie ; aucun Émir ; prestige seulement si ≥ 1 |
| M09 | Phase Coexistence sans communauté protégée, puis avec | Décision grisée, puis communauté +5, modificateur, catalyseur |
| M10 | Madrasa achevée dans un front en Crise | Catalyseur Patronage savant une seule fois par province ; service Oulémas du commanditaire |
| M11 | Règle désactivée | Six anciennes décisions visibles, mouvements 0.8.8 identiques |
| M12 | Sauvegarde et rechargement après M03/M04 | Délai et service conservés (variables à durée) |

## Reste de L03 (après L03-2)
- Réglage des seuils, chances de réponse et points après les campagnes.
- Lettres et délai de réponse pour les ralliements si les essais montrent un besoin ; sollicitation des joueurs humains.
