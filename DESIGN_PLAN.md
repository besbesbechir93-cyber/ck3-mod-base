# Le Destin de l'Oumma — Plan de conception
Version du document : 0.1 — 2026-12-19. Base auditée : mod 0.8.7, CK3 1.21.*, commit a67cf7bf8e7673493db014a4d48cd5cf94c23825. Ce document décrit une refonte proposée ; aucun paramètre ou API non vérifié n'est validé par ce document.

## 1. Vision et arbitrages
Orientation exprimée par Bechir : Dar al-Islam, sa fondation et son maintien constituent le grand objectif ; le cycle politique doit transformer le gameplay (guerres, complots, interactions) ; la civilisation est un moteur complémentaire et non un remplacement de la politique. Priorité à CK3 Vanilla, aux mécaniques jouables et à la continuité des systèmes existants. 
Proposition à valider par tranche : deux axes indépendants, Dar al-Islam comme projet politique transversal. Une organisation politique ne détermine pas automatiquement le gouvernement moteur. Les six anciennes phases mélangent organisation, état et relations ; ne pas conserver cette confusion. Les 45 fronts sont la base à préserver, sauf correction géographique justifiée. Ne pas transformer l'Oumma en empire obligatoire.
Non validés : liste finale des régimes, définition des seuils, conditions exactes de fondation, transfert des prérogatives, scope succession, choix des composants natifs, compatibilité saves, dépendances DLC. Aucune conversion de gouvernement ni titre confisqué automatiquement.

## 2. Référentiel des états (proposition)
| ID | Propriétaire | État canonique | Lecture/consommateur |
|---|---|---|---|
| POL-01 | Front | Ordre politique régional dominant ; transitions et historique | UI du cycle, conditions des actions régionales |
| POL-02 | Titre/royaume et titulaires | Reconnaissance, autonomie, responsabilités politiques et militaires ; relations réciproques | Investiture, succession, guerre, Dar |
| POL-03 | Front et personnages éligibles | Mouvements, membres, chef, revendication et puissance | IA, interactions, événements, éventuellement factions natives |
| CIV-01 | Comté, royaume, institution | Données objectives et capacités calculées | Agrégation régionale |
| CIV-02 | Front | Bilan capacités/besoins, tendance et état civilisationnel | UI, coûts, risques et demandes politiques |
| NET-01 | Liaison entre deux fronts | Accords et flux observés, état des routes | Commerce, Hajj, diffusion, aide |
| DAR-01 | Titre hégémonique et candidat | Projet, reconnaissance, engagements, prérogatives, maintien | Fondation, interactions, CB, administration |
Chaque état a un unique écrivain ; les autres systèmes lisent un résultat canonique. Distinguer appartenance civilisationnelle, reconnaissance religieuse (foi compatible/califats concurrents), coordination politique, intégration hégémonique, vassalité et rôle administratif. Les groupes natifs sont exclusifs dans une sous-région : conserver les autres dimensions dans les états scriptés ou agrégations, vérifier le moteur.

## 3. Cycle politique POL
Configurations initiales proposées : ordre califal (reconnaissance et coordination califale), ordre sultanal (autorité militaire distincte, délégation/protection), ordre émiral/fragmenté (autonomie effective), ordre confédéral (engagements de coordination). Une région peut être mixte : afficher les parts et l'ordre dominant, pas convertir automatiquement tous les royaumes. La coexistence interconfessionnelle n'est pas un régime.
POL-02 : une relation durable, localisée à ses acteurs, est créée par une action acceptée ; préciser l'objet, droits, obligations, coût, fin, renouvellement, succession et rupture. L'investiture n'est pas la vassalisation. Le protecteur ne devient pas calife automatiquement.

Arbitrage L01 validé par Bechir : le mandat défensif est distinct des alliances. Le calife peut solliciter l’intervention du protecteur dans une guerre défensive et le protecteur décide. À la succession, le mandat est suspendu et le renouvellement demande le consentement des deux titulaires.

Arbitrage L02 validé par Bechir (19/12/2026) : la fondation du Dar al-Islam est une hégémonie politique seule. Le fondateur reçoit h_dar_al_islam et dirige des membres engagés ; califats, doctrines, chefs de foi et de jure restent inchangés.

POL-03 : mouvements = revendications et soutiens politiques ; corps sociaux = institutions permanentes. Possibilité de coexistence de plusieurs groupes sociaux ; un mouvement politique principal par front/personnage au prototype. La puissance évite le double comptage des territoires hiérarchiques et attribue aux régions les ressources qui s'y trouvent. IA choisit selon intérêts, relations, ambitions, droits et résultats. Chef initial / succession / contestation explicites, nettoyage si groupe vide.
Gameplay : utiliser interactions (reconnaissance, investiture, protection, arbitrage, coordination et rupture), factions ou coalitions pour demandes, complots pour contestation/destitution lorsque prouvés, CB pour conflits réels, événements pour conséquences et décisions uniquement pour transformations fondatrices. Tout coût et gain doit correspondre à un résultat. Exiger acceptation quand l'autre partie doit agir. Pas de points gratuits pour une demande refusée. Le système politique doit fonctionner même si l'état civilisationnel est stable.

## 4. Cycle civilisationnel CIV
Dimensions internes : administration, militaire, économie, savoir, religion/justice, cohésion sociale. Pour chacune définir capacité, besoin, déficit, tendance, source, unité, propriétaire et mise à jour. Pas de six nouvelles monnaies. Les indicateurs UI peuvent être simplifiés ; le système doit réutiliser les chiffres/objectifs Vanilla et les institutions du mod, sans simulation individuelle de population.
| Dimension | Sources à vérifier | Besoin à normaliser | Conséquence proposée |
|---|---|---|---|
| Administration | Comtés, contrôle, offices occupés/qualifiés, gouverneurs | Taille, dispersion, obligations | Contrôle, efficacité, autonomie |
| Militaire | Armées, commandants, alliances/protection, furusiyya | Menaces, obligations, frontières | Dépendance, capacité de mobilisation |
| Économie | Développement, fiscalité, bâtiments, commerce, dévastation | Entretien et financement des engagements | Ressources et protection des routes |
| Savoir | Madrasas, Majlis, diplômés réellement disponibles | Postes à pourvoir, taille institutionnelle | Personnel et réformes |
| Religion/justice | Cadis, muftis, waqfs, reconnaissance, approbation | Juridiction et services attendus | Justice et légitimité |
| Cohésion sociale | Accords honorés, Asabiyya si disponible, protections, conflits | Hétérogénéité et obligations | Coopération, revendications et ruptures |
Entrées mesurables : distinguer stock structurel (bâtiment, poste, relation) et choc temporaire (guerre, crise), normaliser par exposition réelle ; pas de répétition d'un même choc par plusieurs systèmes. Le score de front ne doit pas compter deux fois une ressource de vassal et suzerain. Événement met à jour l'état local ou marque affecté ; pulse annuel réconcilie, calcule, conserve une tendance glissante, décide et publie. Pas de scan mondial par interaction.
États proposés : expansion, apogée, déclin, crise, reconstruction. Expansion = capacités croissantes et besoins maîtrisés ; apogée = satisfaction durable ; déclin = détérioration structurelle persistante ; crise = déficit grave ou choc réel ; reconstruction = réduction durable des déficits après crise. Pas de phase forcée par âge, ni fatigue annuelle systématique. Seuils indicatifs à éprouver : trois bilans concordants, garde contre oscillation, exception de crise ; scores obsolètes dépréciés ou réinitialisés par mécanisme prouvé. Une région peut rester stable des décennies. Le régime politique est indépendant ; la civilisation informe les coûts, risques et possibilités, sans choisir le souverain.

## 4 bis. Arbitrage du Grand Dar

Bechir a validé un seul Grand Dar accessible par des parcours qui se combinent, religieux, diplomatique, militaire et dynastique, et transmissible à la succession. Sous Accords négociés, Arabie, Perse, Maghreb et Hispanie restent le socle de jure. La proclamation exige le contrôle de fait du socle. Les adhésions des souverains indépendants et les vassaux ne sont pas comptés ensemble. Les chefs de foi restent distincts de la couronne politique. La confirmation des garanties s’appuie sur des décisions et événements. Les travaux graphiques sont reportés.

## 4 ter. Administration califale

Le Grand Dar proclamé, gouverné en Administratif normal, ouvre les réformes. Les Localités du Dar viennent en premier. Suivent la séparation entre le civil et le commandement, la filière Justice et cultes et la ratification califale. Délais de départ proposés de quatre, trois, trois et deux ans. Une voix par maison concernée et 60 % de soutien pour valider. Les trois filières utilisent la même carte. Le civil descend au comté. Les postes permanents militaires et judiciaires s’arrêtent au duché. Les missions dans les comtés et les baronnies donnent du mérite dans une seule filière.

Le titre du Dar porte les mandats et les réformes adoptés. Une consultation encore ouverte se ferme au changement de souverain. La première consultation représente les maisons des chefs de maison territoriaux de gouvernement administratif dans le Dar. Le vote porte sur un mandat préparatoire. La conversion des possessions et la négociation des concessions viennent dans le lot de la réforme des localités.

Une Localité du Dar est inscrite administrativement sur la province. Le bâtiment principal détermine les quatre premiers paliers. La Cité impériale reçoit une charte permanente lorsque la capitale d’un Empire administratif du Dar ou de l’hégémon atteint le quatrième palier et possède un Quartier administratif. Le type natif de la possession porte ses fonctions de château, de ville ou de temple. Au Diyar Rabia, un vote distinct valide le bilan local après quatre ans et quand au moins la moitié des chefs-lieux sont inscrits et classés. Les dépendances du déploiement général restent dans le plan de développement.

La deuxième réforme partage les juridictions entre deux autorités. Les titulaires territoriaux administratifs continuent leur carrière civile. Les offices militaires du duché, du royaume, de l’empire et de l’hégémonie enregistrent un courtisan sans terres choisi selon le martial. Les offices de commandement ne transfèrent ni terres ni régiments. Le duché mène les patrouilles jusque dans les comtés qui relèvent du Dar. Les offices supérieurs peuvent coordonner leur soutien le long des mêmes frontières de droit. Le vote s’ouvre trois ans après le bilan des Localités.

La troisième réforme confie la justice et les cultes à une seule filière. Les cadis des duchés interviennent dans les comtés de leur ressort. Les juridictions du royaume, de l’empire et de l’hégémonie entendent les appels le long de la chaîne de droit. Les charges sont réservées à des courtisans musulmans sans terres, choisis pour leur érudition et leur diplomatie. La même règle d’exclusivité s’applique au commandement et au domaine civil. L’intervention agit sur l’opinion populaire, tandis que les autorités religieuses, les titres et les baux suivent leurs règles natives.

## 5. Dar al-Islam DAR (priorité principale)
Boucle : bâtir une base → solliciter reconnaissance auprès de souverains compatibles → négocier engagements → consolider coalition → satisfaire capacités et engagements → décision de fondation → exercice des responsabilités → renouveler les relations lors des successions → contestations/ruptures/reconstitution possibles.
Voies proposées : califale (légitimité/reconnaissance), sultanale (protection/puissance), confédérale (coalition), diplomatique (accords/arbitrage). Ne pas créer quatre titres ni imposer une voie déterministe sans arbitrage. Respecter les califats concurrents. La fondation exige une coalition réelle, couverture interrégionale, capacités effectives et projet crédible ; ne pas reprendre le seul seuil d'unité 80. Définir précisément seuil de couverture, compatibilités de foi, candidature, reconnaissance, coûts, pouvoir et création du titre avant code.
Après fondation : droits et obligations explicites (protection, arbitrage, contributions, gouvernance) ; relations territoriales distinctes de la reconnaissance. Une menace peut conduire à demande de secours ; refus entraîne conséquence réelle et non changement automatique de phase. Tester défaillance du dirigeant, succession, perte du titre et refondation. Aucun pouvoir de titre supposé sans preuve Vanilla.

## 6. Connexions NET et mécaniques existantes
Hajj et routes : réutiliser itinéraires natifs si les primitives rendent possible une preuve ; le pèlerinage relie des individus et territoires, le commerce circule dans les deux sens et ne converge pas seulement vers La Mecque. Suivre liens effectivement actifs, pas les seules distances. Majlis/Dîn → qualifications → postes ; furusiyya/mamelouks → commandants/forces → protection et ambitions ; waqfs/madrasas → institutions/formation ; souks → revenus/échanges ; cadis/muftis/khutba → justice/reconnaissance ; dhimma → protection/fiscalité/tensions. Chaque intégration identifie producteur, état réel et consommateur. Pas de bonus de cycle sans résultat métier ni double économie.
Les fronts dormants gardent le mécanisme de réveil/sommeil pour la première tranche, revoir plus tard l'activation fixe Sultans, poids et réconciliation. Une crise se propage selon liens actifs et exposition, pas uniformément.

## 7. Interface et IA
Vue principale : organisation politique, phase civilisationnelle, institutions/engagements réels, tendances, répercussions et actions accessibles ; carte des fronts et réseaux après preuve des bindings. Dar al-Islam : candidat, soutiens, engagements, exigences non remplies, conditions de fondation et obligations après création. Réutiliser interactions/décisions/activités natives, IA emprunte les mêmes chemins. Ne pas multiplier les décisions ni copier le contrôleur chinois à l'identique.
## 8. Acceptation et décisions ouvertes
Scénarios : région stable 30 ans sans bascule forcée ; calife reconnu sans conquête ; protection acceptée/refusée/rompue ; domination militaire sans crise ; perte militaire sans conversion arbitraire ; état civilisationnel déclin puis reconstruction ; voie Dar diplomatique et contestation après succession ; acteur sans capitale, conversion, titre perdu, save/reload ; interaction répétée et aucun double comptage. Mesurer performance par comparaison même version/scénario. Contrôler GUI et logs en jeu ; aucune validation runtime à ce stade.
Avant chaque lot : figer ses formules, états, garde, coût, conséquence, échec, nettoyage, source Vanilla, tests. Voir DEV_PLAN.md et DEV_STATE.md.
