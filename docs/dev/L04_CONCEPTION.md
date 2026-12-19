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
- Conséquences directes : livrées en L04-2 (ci-dessous).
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

## L04-2 : conséquences, besoins non satisfaits et réglage (implémenté, non testé en jeu)
Run du 19/12/2026, au-dessus de L04-1. Toujours sous **Accords négociés** ; sans la règle, rien n'est posé.

### Principe
Chaque bilan annuel classe les six domaines du front en paliers : **déficit** (score < 40), **déficit chronique** (5 bilans de suite en déficit), **normal**, **fort** (score ≥ 75). Une seconde passe sur les mêmes comtés comptés pose les conséquences, retirées puis reposées à chaque bilan, d'une durée de 400 jours : un comté perdu ou un souverain parti les perd au plus tard l'année suivante. Les « souverains du front » sont les souverains suprêmes musulmans dont la **capitale** est dans le front : chacun n'appartient qu'à un front, pas de cumul.

Aucune clé de modificateur ci-dessous n'apparaît dans les jeux de modificateurs de phase de `oumma_situation.txt` (relevé : `all_tax_mult`, `build_speed`, `commerce_tax_mult`, `different_faith_opinion`, `levy_*`, `monthly_control_change`, `prosperity_growth_factor`, `vassal_opinion`, etc.) : la phase et la civilisation ne se doublent pas. Aucune conséquence ne dégrade l'entrée même de son domaine (pas de spirale), sauf le risque administratif, borné (voir plus bas).

| Domaine | Déficit (coût) | Chronique (risque, aggravation) | Fort (prérogative) |
|---|---|---|---|
| Administration | souverains : `vassal_tax_mult` −10 % | −20 % ; **corruption Vanilla** d'un comté déjà susceptible (`is_valid_for_county_corruption_trigger`, `add_random_county_corruption_low_control_effect`, chemin de `realm_maintenance.0003` depuis L06), au plus une fois tous les 5 ans par front | souverains : `domain_limit` +1 |
| Militaire | souverains : `army_maintenance_mult` +10 % ; appel au jihad +25 % de piété | +20 % ; jihad +50 % | comtés : `garrison_size` +20 %, `defender_holding_advantage` +2 ; jihad −25 % |
| Économie | souverains : `build_gold_cost` +10 % ; grande foire +25 % d'or | +20 % ; foire +50 % | souverains : `build_gold_cost` −10 % ; foire −25 % |
| Savoir | souverains : `cultural_head_fascination_mult` −10 %, `monthly_learning_lifestyle_xp_gain_mult` −10 % | −20 % / −20 % | `cultural_head_fascination_mult` +10 % |
| Religion et justice | souverains : `clergy_opinion` −10 | −20 et `tyranny_gain_mult` +20 % | `tyranny_gain_mult` −20 % |
| Cohésion sociale | comtés : `hostile_raid_time` −25 % | −50 %, `supply_limit_mult` −20 % ; trêve d'union +50 % de prestige (déficit : +25 %) | comtés : `hostile_raid_time` +25 % ; trêve −25 % |

Prérogative politique : **fondation du Dar al-Islam** (L02) refusée si le front de la capitale du fondateur est en crise ou si son administration est en déficit (`oumma_l04_dar_capacity_trigger`, infobulle de la décision). Sans bilan (front endormi), rien n'est exigé.

Coûts des actions L03-2 lus depuis le comté capitale (variables `oumma_l04_t_*`, `oumma_l04_c_state_n`) : `oumma_l04_jihad_piety_cost`, `oumma_l04_fair_gold_cost`, `oumma_l04_union_prestige_cost` (×1,5 chronique, ×1,25 déficit, ×0,75 fort). L'appel à l'aide en crise garde son coût : on n'aggrave pas un front qui appelle au secours.

Sources Vanilla 1.21.2 : clés de modificateurs relevées dans `common/modifiers` (`00_basic_modifiers.txt`, `00_county_modifiers.txt`, `00_county_corruption_modifiers.txt` pour `garrison_size`, `supply_limit_mult`, `hostile_raid_time` en portée comté) ; corruption `scripted_effects/00_county_corruption_effects.txt:837` (L06 ; l’effet :644 n’a aucun appelant Vanilla), `scripted_triggers/00_county_corruption_triggers.txt:84` ; grand cadi `court_positions/types/00_court_positions.txt` (`chief_qadi_court_position`, rang royaume) ; `SelectLocalization` (145 fichiers de localisation Vanilla).

### Vue des besoins non satisfaits
Dans la fenêtre de l'Oumma, à droite de la ligne « Civilisation », « Besoins : N domaine(s) en déficit ». Son infobulle donne pour chaque domaine le score, la cause comptée comté par comté (comtés sous le contrôle de référence, sans fortification, pauvres ou sous choc, établissements savants manquants, comtés sans juriste, opinion populaire négative) et la conséquence en vigueur, puis le nombre de souverains concernés et la règle de fondation du Dar.

### Réglage des seuils (statique, à confirmer en campagne)
Constat à la lecture : au démarrage, la plupart des fronts ont peu de madrasas et presque aucun cadi nommé ; Savoir et Religion seraient en déficit partout, et avec un troisième domaine faible la crise s'établirait d'emblée, sans aucun choc. Corrections :
- Crise : ≥ 3 déficits **et tendance négative** (l'indice < 35 et le choc ≥ 25 % restent immédiats).
- Déclin : tendance ≤ −2, ou ≥ 2 déficits **et tendance négative**. Un front pauvre mais stable reste stable.
- Sortie de reconstruction : indice ≥ 55 (au lieu de 60), au plus 1 déficit résiduel, choc sous 25 %.
- Religion et justice : le grand cadi Vanilla compte comme juriste.

### Écrivain et performance
Toujours `oumma_l04_effects.txt` seul. Deux passes sur les comtés du front par an au lieu d'une, une liste temporaire de souverains, aucun parcours mondial. Les variables de comté et les marques expirent seules.

### Limites connues
- Effets des modificateurs et lisibilité de l'infobulle (`SelectLocalization` avec `EqualTo_string`) à vérifier en jeu.
- `domain_limit` et `cultural_head_fascination_mult` n'agissent que sur le souverain concerné (chef de culture pour la fascination).
- Le risque administratif s'ajoute à la corruption Vanilla des comtés à faible contrôle ; il peut réduire encore le contrôle (borne : une fois par 5 ans et par front).
- Seuils toujours provisoires : à régler sur les relevés de C01–C16.

### Scénarios d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| C11 | Nouvelle partie, 2 ans | Ligne « Besoins » et infobulle sur chaque front éveillé ; aucun front en crise sans choc ni chute de l'indice |
| C12 | Front avec Savoir < 40 pendant 5 bilans | Modificateur « Savoir négligé » puis « Savoir éteint » sur les souverains du front ; retrait l'année où une madrasa remonte le score |
| C13 | Front militaire fort | Comtés « Ribats et garnisons » ; appel au jihad à 75 de piété ; perte du score : marque retirée au bilan suivant |
| C14 | Administration en déficit chronique | Au plus une corruption Vanilla tous les 5 ans dans un comté susceptible ; fondation du Dar refusée avec l'infobulle |
| C15 | Souverain qui déplace sa capitale vers un autre front | Conséquences du nouveau front au bilan suivant, aucune double marque après 400 jours |
| C16 | Règle désactivée | Aucune variable `oumma_l04_*`, aucun modificateur `oumma_l04_*`, coûts L03 inchangés (décisions masquées) |

## Reste de L04
- Réglage des seuils et des montants sur les relevés C01–C16 ; vue dédiée en onglet si l'infobulle ne suffit pas.
