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

## Reste de L03 (L03-2 et suivants, non commencé)
- Mouvements : éligibilité, adhésion, chef, puissance sans double comptage, IA, factions/complots si prouvés.
- Remplacer les six décisions de phase sans effet concret (E-006).
- Réglage des seuils et des points après les campagnes.
