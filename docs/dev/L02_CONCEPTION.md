# L02 — Fondation et maintien du Dar al-Islam politique

La 0.9.0 étendue ajoute l’intégration réelle et la proclamation du Grand Dar. Le seuil de dissolution ci-dessous décrit désormais le pacte encore dépourvu de royaume constitué. Voir [la campagne Grand Dar](../../tests/campagne-grand-dar.md) pour les quatre voies, la succession et la refondation.

Run L02-1, 19/12/2026, depuis `9a6b3d4e` (L01-3). **Implémenté, non testé en jeu** (essais différés à la demande de Bechir). Actif uniquement sous la règle de nouvelle partie **Accords négociés** (`oumma_l01_on`).

## Arbitrage validé
Bechir (carte de décision du 19/12/2026) : **hégémonie politique seule**. La fondation donne `h_dar_al_islam` et une coalition de membres. Elle ne change ni chef de foi, ni doctrines, ni titres religieux. Sous Accords négociés, Arabie, Perse, Maghreb et Hispanie relèvent de jure du Dar dès le départ. La fondation et la refondation réappliquent ce socle. L'effet Vanilla `create_dar_al_islam_effect` n'est pas appelé. Sous « Accords négociés », la décision religieuse Vanilla est masquée et invalide. Hors règle, elle conserve les conditions, les coûts et les effets de Florin 1.21.2.

## Parcours
| Étape | Mécanisme | Fichier |
|---|---|---|
| Candidature | Projet L01 (`oumma_l01_open_project_decision`), soutiens par `oumma_l01_request_support_interaction` | L01 |
| Fondation | Décision majeure `oumma_l02_found_dar_decision` | `decisions/oumma_l02_decisions.txt` |
| Membres fondateurs | Chaque soutien actif du projet devient membre pour 20 ans, avant la fermeture du projet | `oumma_l02_found_dar_effect` |
| Adhésion / renouvellement | `oumma_l02_invite_member_interaction` (hégémon → souverain), réponse libre, IA | `character_interactions/oumma_l02_interactions.txt` |
| Obligations | `oumma_l02_call_member_interaction` (hégémon appelle un membre) et `oumma_l02_call_hegemon_interaction` (membre appelle l'hégémon), guerre défensive la plus ancienne admissible | idem |
| Maintien | Pulse annuel : au moins 2 membres actifs, sinon tension ; 3 ans de tension = dissolution | `oumma_l02_yearly_effect` |
| Succession | Engagements suspendus (hooks L01) ; le nouvel hégémon doit réinviter, le membre accepte ou non | lifecycle L01 étendu |
| Perte et refondation | Destruction par manque de membres ou héritier invalide : nettoyage commun des engagements, de la tension et du marqueur L02, puis crise des fronts et refondation possible | `oumma_l02_dissolve_effect` |
| Lecture | Fenêtre de l'Oumma, vue « Dar al-Islam » (progression, membres, tension, sortie volontaire) ; vue « Mes accords » pour les accords L01 | `gui/oumma_politics_view.gui` (généré), `common/scripted_guis/oumma_politics_sgui.txt` |

## Conditions de fondation (paramètres de prototype, `script_values/oumma_l02_values.txt`)
- **Calife** (choix de Malek, 2026-12-25) : chef de sa foi (d_sunni, d_shiite) ou calife rival. Vaut pour les trois voies. Voir `CALIFATS_CONCEPTION.md`.
- Souverain musulman indépendant, rang empire, prestige niveau 3, en paix, capable, libre.
- Projet Dar actif sur le titre principal.
- **3 soutiens** au moins (`oumma_l02_supporters_needed`) : soutiens du projet et souverains qui reconnaissent le calife, sans double comptage.
- **Couverture** : au moins la moitié des fronts éveillés à majorité musulmane où le fondateur, un soutien actif ou un membre tient au moins un tiers des comtés (par suzerain suprême, sans double comptage vassal/suzerain).
- Coût : 2000 prestige et 500 piété ; gain : 1000 prestige et 1000 prestige dynastique.

## État canonique (un seul écrivain)
Les engagements réutilisent le registre L01 avec `KIND = dar_member` : variables `oumma_l01_dar_member_{holder,signer,partner,term,revision,suspended}` sur le **titre principal du membre**, partenaire `title:h_dar_al_islam`, signataire = hégémon, listes `oumma_l01_dar_member_titles` sur les deux personnages. Relation cachée `oumma_l02_dar_member` pour le ciblage IA. Le marqueur `oumma_l02_political_dar` indique un Dar politique actif. Le marqueur Vanilla `created_dar_al_islam` n'est plus posé par L02 et les restes des anciennes 0.9.0 sont nettoyés à la perte du titre. Variables du titre Dar : `oumma_l02_strain`, `oumma_l02_foundations`.

## Conséquences
- Membre : modificateur `oumma_l02_member_modifier` (+0,5 prestige/mois, +5 opinion des vassaux). Refuser un appel : exclusion et −300 prestige. Sortie volontaire : −200 prestige, l'hégémon est averti.
- Hégémon : +25 prestige par membre actif et par an. Refuser un appel : le membre est libéré, −300 prestige, une année de tension.
- Le calife principal (`oumma_caliph_yearly_effect`) n'est plus l'hégémon d'un Dar politique : il reste le détenteur de d_sunni puis d_shiite.
- L'ancienne décision d'unité (SIT-05) est masquée sous la règle.

## Scénarios pour la campagne d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| D01 | Empereur sans projet, puis projet, 2 puis 3 soutiens | Infobulles de la décision passent une à une ; registre `oumma_l02.0100` affiche soutiens et fronts |
| D02 | Fondation avec 3 soutiens | Titre obtenu, 3 membres fondateurs (événement .0002), projet fermé, califats et doctrines intacts, catalyseur et chronique |
| D03 | Invitation acceptée / refusée par l'IA | Membre ajouté une seule fois ; refus sans effet |
| D04 | Hégémon attaqué appelle un membre | Acceptation : entre en défense ; refus : exclusion, −300 prestige |
| D05 | Membre attaqué appelle l'hégémon | Acceptation : défense ; refus : membre libéré, −300 prestige hégémon, tension |
| D06 | Décès de l'hégémon | Engagements suspendus, membres à 0 actif, événement de tension ; réinvitation = renouvellement |
| D07 | Trois ans sous 2 membres | Dissolution (.0004 à tous), titre détruit, crise des fronts, décision de fondation de nouveau visible |
| D07b | Destruction du Dar par héritier invalide, puis sauvegarde et rechargement | Marqueurs, tension et engagements actifs ou suspendus retirés ; une dissolution journalisée ; refondation politique possible, sans création ordinaire via le marqueur Vanilla |
| D08 | Membre vassalisé, converti ou en guerre contre l'hégémon | Engagement fermé au hook ou à la réconciliation annuelle |
| D09 | Sauvegarde/rechargement avec appel en attente | Réponse caduque si la révision a changé |
| D10 | Comparer les deux règles avec un chef de foi temporel qui satisfait les conditions Vanilla | Avec Accords négociés, seule la voie politique est disponible ; avec Décisions historiques, la décision Vanilla et l'ancienne décision d'unité gardent leurs conditions |

## Limites connues
- Aucun contrôle moteur, graphique ou observateur. Contrôles statiques `check_mod.py`/`check_refs.py` seulement (voir DEV_STATE).
- La tension due à un refus de secours ne compte que si le Dar est sous le minimum de membres : le pulse annuel la remet à zéro sinon.
- Pas d'interface `.gui` dédiée : lecture par événement et infobulles de décision. Une fenêtre sur le modèle Vanilla reste à faire (L06 ou demande).
