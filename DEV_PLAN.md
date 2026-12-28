# Le Destin de l'Oumma — Développement détaillé des scripts

- **Commandement de royaume.** Première tranche codée sur la base de consolidation. Vérifier le registre, les débits, le capitaine, la route et le transfert de charge après accord. [Contrat et critères](docs/dev/QUARTIER_GENERAL_ROYAUME.md).

- Appliquer dans le prochain lot les scénarios de régression des lois, du marché et des mandats. L’abandon des chartes routières et la propriété des régiments de titre sont les deux chantiers d’intégration suivants. [Audit](docs/dev/AUDIT_INTEGRATION_016.md).

- Lois des communautés : développement terminé après les routes et le marché. Passage en jeu des deux lois, de la migration et des audiences en attente d’accord. [Parcours](docs/dev/LOIS_DES_COMMUNAUTES.md).

- Grand Dar : tester l’intégration diplomatique et califale, puis les acquisitions CK3 par conquête et héritage dans une même partie. Vérifier vassalage, garantie, proclamation, succession, sécession et réunification. Les graphismes restent hors lot.


- Retest observateur 0.9.0 : renouvellement après succession, déficit au premier bilan puis au cinquième, trêve de dix ans et quatre empires de jure du Dar dès 867.
Version 0.1 — 2026-12-19. Baseline 0.8.7 (a67cf7bf8e7673493db014a4d48cd5cf94c23825). Le plan de conception DESIGN_PLAN.md est la référence fonctionnelle ; ce document pilote les lots et leurs dépendances. Les nouveaux noms préfixés sont des **noms de travail**, non des API ni des fichiers existants. Ne pas développer un lot avant preuve ciblée de ses primitives. Cible CK3 installée exacte à confirmer (descriptor 1.21.*).

## 0. Architecture existante et garde de génération
Sources inspectées pendant l'audit : mod/common/situation/situations/oumma_situation.txt ; mod/common/scripted_effects/oumma_effects.txt ; oumma_movement_effects.txt ; oumma_society_effects.txt ; oumma_front_effects.txt ; mod/common/script_values/oumma_indicator_values.txt ; oumma_movement_values.txt ; oumma_catalyst_values.txt ; oumma_values.txt ; mod/common/on_action/oumma_on_actions.txt ; oumma_v08_start_on_actions.txt ; mod/history/situations/oumma_situation_history.txt ; mod/gui/window_oumma.gui ; tools/gen/gen_situation.py ; tools/gen/movements.py ; tools/gen/gen_movements.py ; tools/gen/fronts.py ; tools/gen/gen_fronts.py ; tools/gen/v06/patch_054.py ; tools/gen/FROZEN.md ; tools/check/check_mod.py et check_refs.py. Retracer les générateurs et patchs effectifs avant toute édition de fichier généré ; ne pas régénérer les anciennes versions aveuglément. Consulter docs du dépôt et fichiers effectivement chargés. Épingler sources mod, Vanilla et moteur ; conserver les preuves ciblées, pas de copie entière.
Protéger fonctionnalités 0.8.7 : ouverture avant lobby/règles après lobby, garde capital_county, classement mouvement, bridge luttes ibérique/perse et activités existantes. Ne pas modifier la branche de référence avec du code non validé.

La 0.8.8 est la base de travail suivante. Ses catalyseurs annuels attendent le dixième bilan de la phase et le seuil passe à 200 points. Vérifier leur effet en observateur avant de tirer une conclusion sur le rythme général. Les états et règles en conception pour L01 sont suivis dans leur fiche. [PR #5](https://github.com/besbesbechir93-cyber/ck3-mod-base/pull/5)

## Lots (ordre et critères)
### L00 — Préparation et snapshot (run 1)
**Run 1 — traçage effectué 19/12/2026 :** sources mod/Vanilla 1.21.2 épinglées et inchangées depuis baseline 0.8.7 ; voir [rapport de traçage](docs/dev/L00_DAR_TRACE.md), [index de preuves](docs/dev/L00_DAR_INDEX.json) et [fiche L01](docs/dev/L01_CONTRACT.json). Contrôle de structure documentaire réussi, moteur non testé. Reste : arbitrages du contrat L01, client/DLC/playset exacts, export moteur 1.21.2, branche dédiée ; aucune écriture de scripts.
- Vérifier SHA, branche, dossier actif, version moteur/Vanilla, générateurs gelés, contrats sources, dépendances DLC et playset.
- Inventorier producteurs/consommateurs des états politiques, civ, Dar ; identifier code de fondation exact, titre et effets de guerre actuels, GUI et tests.
- Construire index ciblé des symboles et dépendances ; référencer toolkit JDeffner, PMT flogi1, CWTools, Elements Library, exports d'effets/triggers/scopes/bindings correspondant à version. Si un outil manque, noter précisément et ne pas simuler son résultat.
- Créer branche de travail dédiée après accord de périmètre ; définir migration saves (nouvelle partie au prototype sauf preuve).
- Valider L01 sur papier : conditions d'entrée, état, relations, accès utilisateur, IA, succès, rejet, invalidation, succession, réconciliation, tests.
Sortie : carte de dépendances, matrice preuves/version, baseline statique et runtime si disponible, inconnues explicites. Pas de patch du mod dans L00.

### L01 — Tranche politique prioritaire : reconnaissance, investiture, protection et projet Dar (runs 2–3)
**Statut : candidat implémenté, essais différés à la demande de Bechir.** Le mandat défensif séparé et son renouvellement bilatéral sont validés en conception. Dans une nouvelle partie, activer la règle **Accords négociés**. Le candidat fixe les titres et la guerre à l’envoi, abandonne une réponse caduque et expose les accords et le projet dans un registre accessible depuis les décisions. La conservation effective des scopes après un rechargement et la sélection du titre religieux restent à établir en jeu. [Contrat](docs/dev/L01_CONTRACT.json) · [Preuves](docs/dev/L01_PREUVES.md#l01-3--implémentation)
- Conserver un seul propriétaire par relation. Définir les identifiants, scopes titre/personnage/front, états et transitions.
- Étendre les interactions califales existantes (oumma_v07_interactions et effects à relire) : conditions, acceptation IA, coût unique, droits/obligations, refus ; rupture volontaire, invalidation par décès/foi/titre, reprise succession selon nature personnelle ou institutionnelle.
- Ajouter lecture unifiée du rapport politique régional et des soutiens au candidat Dar ; ne pas accorder h_dar_al_islam automatiquement.
- Préparer la déclaration et le retrait d’un projet par son titulaire, avec une identité propre à la déclaration. Les soutiens actifs visibles sont liés à cette identité. La déclaration prépare L02, où seront définies les conditions de fondation.
- GUI/localisation FR/EN : interlocuteur, motifs d'acceptation/refus, obligations et état réel. Réutiliser primitives Vanilla démontrées ; bridge pour luttes anciennes préservé.
- Harnais reproductible : acceptation/refus, réitération sans double paiement, perte capitale, décès, nouveau titulaire, sauvegarde ; tests A/B avant/après.

Les contrôles statiques, les essais graphiques et la campagne observateur sont suspendus à la demande de Bechir. Voir les scénarios de la fiche pour la reprise.

Sortie : un joueur peut demander, obtenir ou perdre une reconnaissance/protection et constater les effets politiques ; IA même chemin. Aucun état fantôme.

### L02 — Fondation et maintien de Dar al-Islam (runs 4–5)
**Statut : candidat implémenté (L02-1), essais différés.** Bechir a choisi une hégémonie politique seule. Voir [conception et scénarios](docs/dev/L02_CONCEPTION.md). Le correctif 0.9.0 traite la décision religieuse concurrente et la destruction sans héritier. Les décisions du banc manuel préparent D02, D06 et D07. Reste la campagne D01–D10 (dont l'héritier invalide de D07b), le réglage des seuils et la fenêtre GUI dédiée éventuelle.
Dépendance L01. Tracer l'actuelle décision de fondation et consommateurs h_dar_al_islam (wars/bridge/unité/GUI).
- Proposer et valider candidatures, conditions de légitimité et foi, soutien, couverture, capacités et coûts ; paramétrer dans script_values. Une candidature par candidat ; engagements distincts par partenaire ; expiration/annulation.
- Décision majeure de fondation utilisant des données observables ; création/transfert du titre et droits démontrés par source ; exclusion conditions impossibles.
- Obligations post-fondation, refus, arbitrage, soutien, contestation, succession et perte/refondation. CB seulement si besoin et primitives vérifiés ; coûts/paix/garde.
- Interface dédiée de progression, soutiens et obligations ; tests pays à plusieurs fronts, concurrence et voie non militaire.
Sortie : parcours complet depuis un émir/calife/sultan jusqu'à Dar, maintien et perte possibles ; pas de titre gratuit ni vassalisation implicite.

### Administration califale — déploiement dans le mod principal

- Mandat des localités : entrée, vote par maison, seuil de 60 %, état sur la couronne et traces observateur implémentés. Vérification CK3 à exécuter par Bechir. Voir [les cas du mandat](tests/campagne-grand-dar.md#mandat-des-localités).
- Localités du Dar. Type de propriété propre au mod, à cinq niveaux, qui remplace châteaux, cités et temples du Diyar Rabia puis des duchés inscrits. Vote de bilan après quatre ans. Vérifier la conversion, les bâtiments gardés et la succession dans les deux campagnes. [Cas du duché témoin](tests/campagne-grand-dar.md#duché-témoin-des-localités).
- Deuxième réforme. Après le bilan des Localités et trois ans de préparation, les maisons votent la séparation à 60 %. Les gouverneurs civils s’appuient sur leurs titres natifs jusqu’aux comtés. Les offices militaires sont pourvus jusqu’aux duchés. [Cas des deux campagnes](tests/campagne-grand-dar.md#deuxième-réforme--civil-et-commandement).
- Troisième réforme. Après trois ans de préparation et un vote à 60 %, les cadis des juridictions jusqu’au duché traitent les litiges, la médiation entre cultes et les appels. [Vérification en observation](tests/campagne-grand-dar.md#troisième-réforme--justice-et-cultes).
- Titres de commandement et de justice. Titres sans terres de l’hégémonie au duché, nomination par titre, deux commandements ducaux possibles au sein d’un royaume. Vérifier les transferts et le cumul dans les deux campagnes.
- Cartes du Dar intégrées. Trois filières par échelon sur les cartes de droit, gestion des charges par ressort et fiche du comté consultative. [Vérifications en jeu](tests/campagne-grand-dar.md#cartes-du-dar).
- Carrières. Mérite natif des officiers, ijâza et missions en place sur la branche de la PR 14, réunie avec la 0.10.0. Vérifier en jeu, puis régler les gains.
- Quatrième réforme. Après les trois réformes et deux ans de préparation, la ratification à 60 % fait passer la couronne à l’Administration califale. L’investiture, la suspension et le rétablissement sont intégrés. Vérifier la compatibilité du nouveau type, les droits existants et les deux profils observateur sur la même installation principale. [Cas de la ratification](tests/campagne-grand-dar.md#quatrième-réforme--administration-califale).

- Panneau Gouvernement intégré. L’onglet **Filières du Dar** réunit les trois branches, les sièges centraux et les raccourcis de carte par échelon après la ratification finale. Aux échelons Duché, Royaume et Empire, choisir le titre territorial depuis le panneau. Le Civil propose aussi le choix d’un comté. Le sélecteur permet de rechercher par nom et de limiter les comtés à un royaume ou à un duché de droit, et les duchés à un royaume de droit. Commandement et Justice et cultes affichent l’état de charge et le titulaire directement dans la liste et proposent un filtre par état. Le nom et le portrait du titulaire ouvrent sa fiche de personnage. Les lignes du Civil donnent le même accès à la fiche du gouverneur du ressort. Les cadres des portraits reprennent la couleur de leur filière sur la carte. Au survol, le portrait affiche la charge de la ligne, son échelon et les ressorts couverts par le titulaire dans la filière. Cliquer sur un ressort de l’infobulle ouvre la carte de la filière à l’échelon de ce ressort. L’atlas permet de consulter l’historique daté des changements de titulaire par ressort et par filière. Depuis l’atlas, **Retour aux ressorts** retrouve la recherche, les filtres et le défilement du sélecteur ouvert. [Vérifications en jeu](tests/campagne-grand-dar.md#panneau-de-ladministration-califale).

### L03 — Cycle politique et mouvements (runs 6–8)
**Statut : L03-1 (ordre politique) et L03-2 (mouvements sans double comptage, services, six décisions remplacées) implémentés, essais différés.** [Conception](docs/dev/L03_CONCEPTION.md). Reste : réglages après campagnes, puis L04.
Dépendances L01/L02. Modifier la définition de situation, producteurs de catalyseurs et les générateurs véritables, pas seulement les nombres.
- Matrice des transitions légales, états politique et civilisationnel séparés ; ordre politique calculé selon reconnaissance/relations, pas des statistiques isolées. Clarifier quelle dimension est phase native et laquelle est overlay, selon preuve du moteur/GUI.
- Supprimer fatigue automatique et bascule forcée uniquement après vérification des champs de durée ; réconciliation des progressions obsolètes ; priorité, répétition, persistance.
- Mouvements : éligibilité, choix, soutien, demande, résultat, refus, sortie, chef remplaçant, puissance sans double comptage ; factions/complots/CB liés à des revendications si prouvés ; IA selon ambitions, confiance, gains réels.
- Retirer ou remplacer les six décisions de phase dont l'effet ne matérialise pas le titre ; préserver les accès légitimes. Vérifier GUI et localisation.
Sortie : changement politique observé après modification du pouvoir, pas après fatigue ; aucune récompense automatique sans résultat.

### L04 — Couche civilisationnelle (runs 9–11)
**Garde mamelouke.** Lois, plafonds de formation et tâches du Maréchal et de l’Amir validés dans Florin 1.21.2. Restent la présentation en jeu et le rôle politique des capitaines. [Parcours et essais](docs/dev/GARDE_MAMELOUKE.md).

**Grand bimaristan.** Première chaîne jouable via Grands projets, avec financement natif, charte de mécène et succession. [Parcours et essais Florin 1.21.2](docs/dev/BIMARISTAN.md).

**Statut : L04-1 (six domaines, état civilisationnel, liaison Crise/Renouveau/Coexistence, interface) et L04-2 (coûts, risques, prérogatives, garde de fondation du Dar, vue des besoins, seuils révisés à la lecture) implémentés, essais différés.** [Conception](docs/dev/L04_CONCEPTION.md). Reste : réglage des seuils et montants après campagnes C01–C16.
Dépendance contrats L00/L03. Préparer petits calculs indépendants avant liaison au cycle.
- Définir pour six dimensions un numérateur/denominateur bornés et comparables ; sources par comté, titre, personnage, institution ; distinguer besoins et stocks, uniformiser unités, ne pas compter vassaux deux fois.
- Démarrer administration, militaire, économie comme tranche mesurable ; ajouter savoir, religion/justice, social avec producteurs Majlis/Dîn, furusiyya, mamelouks, waqfs, districts, cadis/muftis, dhimma.
- Événements marquent domaine/front affecté si hook prouvé ; réconciliation annuelle des stocks/validité (construction/démolition, nomination/décès, transfert, guerre, conversion, changement de capitale). Caches versionnés si nécessaires, aucun parcours global répété par personnage.
- Évaluer tendance et état expansion/apogée/déclin/crise/reconstruction avec persistance/hystérésis ; prévenir chevauchement des conditions ; fixer seuils après essais. Liaison politique par ressources/prérogatives/risques, pas bonus ajouté deux fois.
- Interface bilan, besoins non satisfaits et causes concrètes ; tests taille royaume, crise locale, reconstruction, région stable 30 ans.
Sortie : trajectoire de civilisation reliée à l'état réel, indépendante de l'ordre politique.

### L05 — Réseaux interrégionaux (runs 12–13)
**Grand Projet Route caravanière.** Première tranche écrite. Relais sur un tracé Vanilla et patrouille liée au point de départ. La validation en jeu et les menus mamelouks attendent l’accord de Bechir. [Parcours](docs/dev/ROUTES_CARAVANIERES.md).

Dépendance L04. Vérifier routes natifs et représentation carte avant promesse. Suivre commerce, Hajj, réseaux savants et accords réellement actifs ; stock/graphe minimal par lien avec dates et poids. Priorité aux flux aller-retour, propagation d'une rupture selon exposition. Revoir équilibre des 45 fronts et éveil/sommeil ; pas de scans quadratiques. UI carte/liaisons si bindings prouvés.
Sortie : crise ou ouverture de route affecte principalement les fronts liés ; pas de double comptage des échanges.
Statut : L05-1 IMPLEMENTE (branche `claude/project-thread-l1eno8`, [conception](docs/dev/L05_CONCEPTION.md)), statique fait, runtime NOT_RUN. Routes commerciales natives écartées (DLC Silk and Silver). Reste : carte/liste nommée des liaisons si bindings prouvés, réglage après R01–R13.

### L06 — Intégration complète et release (runs 14–15, ajustables)
**0.16.0, suite de la PR 27.** Le retest court des mamelouks, communautés et califat rival est terminé en 1066 (E-142 et E-143). Restent la validation graphique et la campagne observateur longue pour mesurer les effets en partie normale.

**Statut : statique fait, runtime NOT_RUN (essais différés à la demande de Bechir).** Candidat 0.9.0 et archive reproductible ; vérificateurs étendus, `check_regen.py`, journal observateur des couches L01–L05, contrôle de complétude des relevés et reprise d'un Dar préexistant testés en Python. [Rapport et campagne à jouer](docs/dev/L06_RELEASE.md). Reste : validation visuelle, campagne observateur avec et sans la règle, corrections et publication selon les critères du rapport.
- Statique sur mod entier : syntaxe, scopes, symboles, références, localisation FR/EN, collisions, GUI, scripts compilés/générés, dépendances, packaging ; replay des régressions. 
- Validation visuelle : démarrage/lobby, phases, carte, Dar, interactions acceptées/refusées, motifs désactivés, tooltip exact, droits/obligations, successions, save/reload.
- Campagne observer (démarrage 867, seconde date selon disponibilité) : distributions phases, durée, fréquence fondations/effondrements, adhésions, IA, guerres, perf, logs. Même durée/playset baseline et candidat ; distinguer anomalie, design et tuning. Ne pas déclarer zéro erreur sans logs.
- Corriger, retester, publier version seulement sur critères convenus et packaging. Documenter migration ou nouvelle partie.
Sortie : rapport statique + runtime, limites, notes de release et archive reproductible.

## Reste à livrer pour la 0.9.0 et la suite

**Statut au 23 décembre 2026 :** les points 2, 3 et 4 sont codés, avec les motifs de refus du point 5, et réunis avec le cycle unique de la 0.10.0. Statique fait, runtime NOT_RUN. Essai avec [campagne-lots-0.9.1.md](tests/campagne-lots-0.9.1.md) après la campagne d'équilibre. Les graphismes et le paquet final attendent ces essais.

1. **Vérifier la 0.9.0 en jeu.** Tester à la main les clics, les motifs de refus et les droits des titulaires. Dans les deux campagnes observateur, vérifier les quatre parcours du Grand Dar, le de jure, la succession, la refondation, les quatre réformes, les trois filières, le cumul, l’historique et les sauvegardes. Comparer les règles **Accords négociés** et **Décisions historiques**. [Scénarios Grand Dar](tests/campagne-grand-dar.md) · [Scénarios 0.9.0](tests/campagne-0.9.0-dar.md).
2. **Compléter les trois carrières.** Donner à chaque filière des missions distinctes qui changent l’état d’un ressort, des critères de progression, des pertes de mérite et des sanctions. Relier le mérite à l’accès aux grades, à la nomination et à la perte de charge. Les patrouilles, les audiences et les appels existants sont des points de départ.
3. **Approfondir la lutte entre les maisons.** Relier les soutiens, l’influence et les intrigues aux nominations, aux destitutions et aux réformes. Donner des conséquences aux rivalités religieuses et culturelles. Faire expliquer au joueur les motifs de blocage et les prérequis des actions importantes.
4. **Étendre les Localités et mesurer les effets des systèmes.** Éprouver les cinq paliers dans le Diyar Rabia avant le déploiement général. Vérifier bâtiments, détenteurs, droits et baux anciens. Relier les missions et les institutions aux tensions locales et aux réseaux existants. Mesurer ce qui fait gagner ou perdre une phase, le coût du maintien, les choix de l’IA et la possibilité pour les rivaux de reprendre l’avantage. Utiliser la campagne mécanique pour couvrir les cas, puis la campagne naturelle pour régler les fréquences et les délais.
5. **Préparer la sortie.** Corriger et rejouer les régressions, vérifier le playset et les dépendances CK3, documenter la compatibilité des sauvegardes et préparer le paquet final. Les graphismes et icônes constituent la passe prévue après la validation des mécaniques.

### Gouvernement 0.11.0

- Codé : examens et ijâza, mérite et commandants, grand émir, politique du royaume, faction des mécontents, iqta, chemins des familles, problèmes des provinces.
- Reste : essai en jeu (E-100 à E-102), puis équilibre des chiffres en observateur, avec et sans le Dar.

## 1. Schéma par unité de script (à remplir avant implémentation)
ID ; version et commit base ; décision validée ; source Vanilla fichier/lignes/SHA ; API et scope ; état maître (propriétaire/écrivain/consommateurs) ; déclencheur ; garde ; coûts/payeur ; effet/postcondition ; refus ; timing/cooldown ; réconciliation et invalidation ; succession ; save/reload ; IA ; GUI ; loc FR/EN ; dépendances/DLC ; performance (complexité, fréquence, cache) ; test manuel/observer ; état des preuves. Statuts : PROPOSE / A_PROUVER / VALIDÉ_CONCEPTION / IMPLEMENTE / STATIQUE_OK / RUNTIME_OK / BLOQUE. Aucune promotion sans preuve.
Nommage : privilégier identifiants oumma existants, nouveau préfixe version seulement si nécessaire. État dans fichiers dédiés par propriétaire ; les lecteurs ne mutent pas d'état ; code généré modifié depuis source. Prévoir garde anti-répétition et rollback ; pas de doublons.

## 2. Pipeline par run
1. Lire DEV_STATE.md, AGENTS.md, le lot actif ci-dessus, la section DESIGN_PLAN correspondante et KNOWN_ERRORS ; comparer SHA ; charger uniquement les skills et preuves nécessaires.
2. Vérifier primitives et symboles dans Vanilla cible et exports, Paradox Modding Toolkit, PMT, CWTools/Elements ; tests ciblés et outils internes CK3 Vanilla Dev Skills (ck3_symbol_check, ck3_preflight et profils lorsque disponibles).
3. Implémenter bloc vertical autorisé ; scripts, événements, GUI, loc, IA, générateur, tests ensemble ; diff ciblé ; vérifier null scopes et routes alternatives.
4. Exécuter static check_mod/check_refs et validateurs accessibles, Tiger si disponible ; inspecter résultats et corriger, puis tests moteur selon besoin. Les tests non exécutés restent NOT_RUN.
5. Commit cohérent ; mettre à jour DEV_STATE et KNOWN_ERRORS et, si décision change, DESIGN_PLAN puis DEV_PLAN. Suivre seulement la dépendance invalidée, pas recommencer l'inventaire.
6. Après 2–3 runs ou consommation/context élevé, arrêter sur checkpoint cohérent, transmettre commit et lot suivant dans prompt de reprise. Nouvelle conversation ne garantit pas renouvellement de quota ; elle réduit le contexte historique. Ne pas promettre reprise autonome ni nouveau chat automatique.
## 3. Définitions de livraison
Lot statique : sources prouvées, scripts et références contrôlés, tests manuels non exécutés explicitement. Lot runtime : résultat reproductible CK3 exact, save/logs/GUI. Version finale : validation croisée et release autorisée. Comptabiliser les métriques disponibles, jamais de valeurs inventées. Aucune leçon de skill publiable sans preuve et autorisation.

Activer le test observateur des interactions pour la campagne fonctionnelle et le laisser désactivé pour la campagne d’équilibre.
