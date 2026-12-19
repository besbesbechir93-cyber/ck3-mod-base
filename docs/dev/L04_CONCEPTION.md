# L04 — Couche civilisationnelle

## L04-1 : bilan des six domaines et état civilisationnel (implémenté, non testé en jeu)
Run du 19/12/2026, au-dessus de L03-2. Actif seulement sous la règle **Accords négociés** ; sans elle, le cycle 0.8.8 est inchangé.

### Principe
Chaque bilan annuel d'un front éveillé parcourt une fois ses comtés tenus par un souverain suprême musulman. Chaque comté compte **une seule fois** (pas de somme de royaumes vassal + suzerain) et apporte une capacité et un besoin à six domaines. Score d'un domaine = 100 × capacité / besoin, borné à 0–100. Recalcul complet chaque année : aucun stock incrémental, donc construction, démolition, nomination, décès, transfert, guerre, conversion et changement de capitale sont réconciliés au bilan suivant, sans crochet dédié.

| Domaine | Besoin par comté | Capacité par comté (sources) |
|---|---|---|
| Administration | 1 | contrôle ≥ `county_control_relative_75` : 1 ; ≥ `county_control_baseline` : 0,6 ; ≥ `county_control_relative_25` : 0,25 |
| Militaire | 1, +1 si le souverain suprême défend une guerre | rien si capitale occupée ou dévastée ; sinon 0,4, +0,3 armée mobilisable (force actuelle ≥ 60 % du maximum), +0,3 ribat/caserne/maydan/manar du mod ou `ribat_1`, `mustering_grounds_1`, `castle_garrison_1`, `regimental_fort_1` |
| Économie | 1 | rien sous choc ; prospérité ≥ 60 : 0,8 ; ≥ 40 : 0,6 ; ≥ 20 : 0,35 ; sinon 0,15 ; +0,2 souk du mod ou marché Vanilla (`pb_market_01`, `caravanserai_1`, `day_market_1`, `city_town_market_1`, `market_fairs_1`, `wholesale_market_1`) ; max 1 |
| Savoir | 0,2 (un établissement pour cinq comtés) | 1 si madrasa/salle/bibliothèque/observatoire du mod, `religious_school_1`, `temple_school_1`, `scriptorium_1`, `scholarly_guilds_1`, université ; +0,1 détenteur diplômé (traits d'examen 0.6) |
| Religion et justice | 1 | cadi ou mufti employé par le détenteur 0,5, son suzerain direct 0,4, ou le souverain suprême 0,25 ; +0,3 waqf/bimaristan/sabil du mod, `court_of_law_1`, `ecclesiastical_courts_1`, `spiritual_endowment_1` ; +0,2 fondateur de waqf ; max 1 |
| Cohésion sociale | 1 + diversité (part dhimmi du comté, ou 1 si le comté n'est pas musulman) | opinion populaire ≥ 25 : 1 ; ≥ 0 : 0,7 ; ≥ −25 : 0,4 ; sinon 0,1 ; + diversité × protection (charte 1, sans politique 0,6, stricte 0,3). Guerres entre musulmans du front : −10 % du besoin par guerre (30 % max) |

Sources Vanilla 1.21.2 : seuils de contrôle `common/script_values/00_county_control_values.txt`, prospérité `00_basic_values.txt:1544–1549`, bâtiments de district `common/buildings/regular_district_buildings` et `holding_district_buildings`, `generic_university` et `al_azhar_university` dans `special_buildings/00_special_buildings.txt`, `al_qarawiyyin_university_01` dans `ccp3_special_buildings.txt`. `popular_opinion` comme valeur de comté : `laws/04_republic_laws.txt:271`, `task_contracts/laamp_extra_contracts.txt:5396`. `max_military_strength` en diviseur : `council_tasks/00_court_chaplain_tasks.txt:1184`.

### État civilisationnel (`oumma_l04_state_n`, drapeau `oumma_l04_state`)
Indice = moyenne des six scores ; déficit = score < 40 ; tendance = moyenne glissante (½ ancienne, ½ variation annuelle) ; choc = part de comtés occupés ou dévastés.

| Candidat | Condition (dans cet ordre) |
|---|---|
| Crise (4) | indice < 35, ou ≥ 3 déficits, ou choc ≥ 25 % |
| Reconstruction (5) | état établi crise ou reconstruction, tant que l'indice < 60 ou qu'un déficit reste |
| Apogée (2) | indice ≥ 70, aucun déficit, tendance > −2 |
| Déclin (3) | tendance ≤ −2, ou ≥ 2 déficits |
| Expansion (1) | tendance ≥ +1 |
| Stable | l'état établi se maintient |

Hystérésis : un nouvel état s'établit après **3 bilans concordants** ; la crise s'établit tout de suite. Une région peut rester des décennies dans le même état ; aucune bascule par l'âge.

### Liaison aux phases natives (sous la règle)
L'ordre politique (L03) et l'état civilisationnel (L04) sont deux axes séparés. Les phases Califat, Sultans et Fragmentation suivent l'ordre politique ; Crise, Renouveau et Coexistence suivent l'état civilisationnel.

| État établi | Catalyseur | Points |
|---|---|---|
| Crise | `oumma_catalyst_l04_civ_crisis` | Crise 35 |
| Reconstruction | `oumma_catalyst_l04_civ_reconstruction` | Renouveau 35 |
| Expansion ou apogée, diversité ≥ 10 %, aucune guerre entre musulmans | `oumma_catalyst_l04_civ_flourish` | Coexistence 35 |

Les conditions statistiques `oumma_catalyst_cond_{crisis,renewal,coexistence}` sont désactivées sous la règle. Les catalyseurs de stabilité, guerres, invasions et dhimma restent actifs. Le déclin ne pousse aucune phase.

### Interface
Ligne « Civilisation : état » sous la durée de phase de la fenêtre de l'Oumma, avec une infobulle : indice, tendance, six scores et leur source, nombre de déficits, part de comtés sous choc.

### Écrivain et performance
Écrivain unique `oumma_l04_effects.txt` (variables de front `oumma_l04_*`). Une passe par front éveillé et par an ; par comté, quelques conditions sur ses provinces (`any_county_province`) et sur le souverain suprême. Aucun parcours mondial.

### Limites connues
- `popular_opinion` et `is_occupied` sont repris d'usages Vanilla ; leur valeur pour tous les gouvernements reste à vérifier en jeu.
- Aucune conséquence directe hors phases (coûts, risques, prérogatives) : prévue en L04-2.
- Seuils de prototype, à régler après les campagnes.

### Scénarios d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| C01 | Nouvelle partie avec la règle, 1 an | Chaque front éveillé affiche un état et six scores ; error.log sans entrée `oumma_l04` |
| C02 | Région stable 30 ans (observateur) | Aucun changement d'état sans variation réelle des scores ; aucun point de crise |
| C03 | Front envahi : un quart des comtés occupés | Crise immédiate, points vers Crise ; puis Reconstruction après libération, Renouveau |
| C04 | Construire une madrasa dans un front sans établissement savant | Score Savoir en hausse au bilan suivant ; démolition ou perte du comté : baisse |
| C05 | Nommer puis perdre (décès) un cadi | Religion et justice monte puis redescend au bilan suivant |
| C06 | Vassal et suzerain dans le même front | Chaque comté compté une fois (besoin administration = nombre de comtés musulmans) |
| C07 | Front pluriel (Égypte copte) en apogée, en paix | Points vers Coexistence ; une guerre entre musulmans les coupe |
| C08 | Indice qui oscille autour d'un seuil | Pas de changement avant trois bilans concordants |
| C09 | Règle désactivée | Conditions statistiques 0.8.8 de crise, renouveau et coexistence identiques ; aucune variable `oumma_l04_*` |
| C10 | Sauvegarde puis rechargement | État, série et tendance conservés |

## Reste de L04
- L04-2 : conséquences par ressources, prérogatives et risques (sans doubler les paramètres de phase), besoins non satisfaits et causes dans une vue dédiée, réglage des seuils après C01–C10.
