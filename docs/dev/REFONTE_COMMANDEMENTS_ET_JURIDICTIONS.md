# Refonte des charges califales

## Diagnostic sur la branche de consolidation

Le mod sépare déjà les titres civil, militaire et judiciaire. Il dispose de la carte du Dar, de la gestion des charges et d’un sélecteur de ressort. Une charge peut être ouverte, pourvue, étendue, rendue vacante ou fermée. Les nominations, le mérite et les tâches annuelles du titulaire existent. Ce socle conserve une valeur pour la succession et l’historique des charges.

La charge actuelle enregistre principalement un territoire de jure. Les vérifications de mission consultent ce territoire et ses sous-titres. Le supérieur est déduit de la Couronne ou de la relation avec le seigneur territorial. L’extension de juridiction ne rend pas libre le découpage initial. Le palais et le Conseil gèrent encore les patrouilles caravanières. Les missions de carrière restent des actions de comté à échéance. Le joueur peut nommer un commandant sans disposer d’un endroit où ouvrir ses ordres, affecter ses moyens ou superviser ses subordonnés.

Le manque principal est donc la chaîne complète entre nomination et action : nommer → donner un ressort et des moyens → ordonner → constater la conséquence → remplacer le titulaire. Modifier uniquement les grades, le rendement d’une mission ou le dessin d’un écran ne ferme pas cette chaîne.

## Choix à retenir pour la refonte

| Élément | Propriétaire et règle |
|---|---|
| Souveraineté civile | Le titre territorial conserve les terres, les vassaux et ses recettes. |
| Institution | Le titre de charge conserve son siège, son ressort, ses postes, les ordres et les crédits engagés entre deux nominations. |
| Personnage titulaire | La compétence, les relations et le mérite suivent la personne. Un départ coupe l’accès et laisse un dossier au successeur. |
| Région militaire | Des comtés explicitement rattachés dans le Dar peuvent traverser une frontière de duché de jure. Un comté a un responsable militaire direct. L’échelon supérieur supervise par la chaîne de commandement. |
| Ressort judiciaire | Couche distincte. La cour compétente ici peut couvrir plusieurs commandements militaires, ou l’inverse. |
| Avoirs | Les hommes d’armes d’État gardent leur titre propriétaire. Un ordre militaire donne une responsabilité et, lorsque le routage natif est prouvé, le contrôle de troupes désignées. La garde familiale relève de sa maison. |

Au changement de titulaire, siège, périmètre et crédits institutionnels restent rattachés à la charge. Les pouvoirs d’exécution passent au successeur nommé. Si le Dar perd un comté, ses tâches sont invalidées et les paiements futurs sont arrêtés. La tâche peut être réattribuée pour le reste du ressort si la cible est toujours valide. Une vacance gèle la création d’ordres. Tout partage de comté entre deux commandements implique un changement explicite et vérifié.

## Commandement militaire

### Interface du commandement

Ouvrir une fenêtre propre à la charge depuis le Dar ou depuis le titre d’office. Réutiliser le sélecteur de comtés du mod, avec une vue liste si la surbrillance carte n’est pas encore fiable. La page doit permettre quatre actions réelles : délimiter un ressort, choisir un siège, nommer un subordonné, assigner et révoquer un ordre. Elle montre à chaque fois le supérieur, le responsable d’exécution, le coût, le territoire et les motifs du refus.

### Siège et camp

Le premier quartier général est un siège institutionnel, lié à un comté ayant accès au ressort. Il porte un dépôt et une garnison lorsque leur support est prouvé, et garde les dossiers lors d’un remplacement. Déplacer un siège doit couper temporairement la capacité de lancer de nouveaux ordres et fournir un coût affiché. Un camp itinérant devient ensuite un outil d’expédition ou de frontière. Le moteur local utilise déjà le domaine administratif pour les titulaires du Dar. Posséder en plus un camp natif, lui donner des troupes et assurer sa persistance est une hypothèse à vérifier séparément avant de promettre cette fonctionnalité. On peut livrer la boucle militaire complète avec un quartier général relié à la carte sans dépendre de cette hypothèse.

### Hiérarchie et ordres

Exemple de chaîne : Amir al-Juyush → commandant régional → caïd de secteur. Un adjoint de secteur apparaît lorsque le ressort contient assez de comtés ou une frontière suffisamment étendue. Son autorité porte sur un ensemble de comtés approuvé par son supérieur. Un subordonné ne reçoit pas d’ordre hors du territoire délégué. Le chef régional peut contrôler plusieurs secteurs, avec un coût et une capacité visibles. Le premier ordre est la protection d’un secteur : cibler une route ou un passage, relever le responsable, engager les moyens pendant une durée bornée et alimenter le même contrôle de sécurité que le marché caravanier.

Ensuite, proposer des ordres qui se disputent réellement les moyens : protéger le commerce, tenir un passage, rétablir le contrôle d’une zone après la guerre. Éviter que trois détenteurs collectent trois fois la même recette. Un comté peut bénéficier à la fois d’une protection militaire et d’une audience judiciaire parce que leurs effets ont des responsables différents.

## Justice

Prévoir une fenêtre judiciaire qui ouvre les dossiers du ressort avec les parties, la question posée, le cadi compétent et le blocage éventuel. La hiérarchie traduit une compétence d’appel : cadi local → juridiction régionale → grand cadi. Elle ne reprend pas automatiquement toute la chaîne militaire. Première affaire à migrer : contestation de waqf après une succession. Le dossier choisit le bon tribunal, permet d’entendre la succession et le mécène, puis applique une décision parmi les conséquences déjà développées. Une seule juridiction rend le jugement. Le mufti peut fournir un avis sur la même affaire. La cour supérieure reçoit un appel uniquement si les conditions et le délai existent.

La deuxième affaire est la requête d’une communauté protégée. Son ressort et sa procédure utilisent la loi de dhimma, le détenteur du comté et la disponibilité du juge. Les juridictions ne reçoivent pas une compétence martiale. Le cadi peut effectuer plusieurs catégories de travail au cours de sa carrière, avec une limite de dossiers traités, une compétence d’appel et des effets locaux qui dépendent du litige.

## Administration

Le wali conserve la gestion civile. Son espace de travail montre les recettes, les travaux et les titulaires locaux. Le premier dossier administratif utile est la réaffectation des ressources entre une réparation et une dépense de sécurité, avec des compensations lisibles sur le comté. Les travaux et le budget restent suivis même si le gouverneur change. Réutiliser la prospérité, les marchés et les capacités du mod plutôt que créer un second système d’impôts sans intégration.

## Ordre de réalisation et preuves

1. **Ressort militaire et écran de charge.** Ajouter le périmètre militaire explicite à côté du ressort existant. Migrer un commandement test à partir de son périmètre actuel, puis permettre une réaffectation de comté et la désignation d’un siège. Vérifier les droits avant et après le transfert. Conserver le repli de jure sur les charges qui n’ont pas migré.
2. **Même commandement, un secteur subordonné et une patrouille utile.** Nommer un caïd, lui déléguer un secteur et remplir un ordre. Vérifier que le marché et la voie caravanière lisent le résultat une seule fois. Enregistrer titulaire, donneur d’ordre, coût, début, changement sur le comté, échéance et annulation.
3. **Tribunal et waqf.** Relier le premier dossier de succession à la hiérarchie judiciaire et intégrer une voie d’appel définie. Vérifier les cas sans juge, après révocation, hors ressort, après chargement et après transfert du comté.
4. **Administration et contrôle des ressources.** Relier le wali aux chantiers et aux crédits locaux. Observer l’adoption des ordres par l’IA, sans forcer l’IA à acheter une action pour simuler un comportement.
5. **Camp natif et contrôle effectif d’armées.** Prototyper séparément la compatibilité du domicile et des troupes avec la succession administrative. Introduire ces extensions après une preuve moteur dans le gouvernement ciblé.

Critère du premier lot : le joueur ouvre un commandement, change sa zone, choisit un siège, délègue une partie à un caïd et voit une patrouille changer la sécurité d’une route. Après une sauvegarde et après remplacement du titulaire, la région et le siège persistent et seul le titulaire en poste peut donner l’ordre. L’IA doit pouvoir obtenir le même résultat avec les mêmes règles.

Sources techniques examinées : oumma_caliphal_offices_effects.txt, oumma_caliphal_careers_triggers.txt, oumma_dar_charges.gui, oumma_caliphal_map_sgui.txt, oumma_caliphal_service_government.txt et les types de domiciles de CK3. Méthode : CK3 Vanilla Dev Skills pour les ressorts, les institutions et les interfaces ; Paradox AI Modding Skills pour les liaisons GUI et la validation. Ce document est une proposition de structure. Aucun changement de gameplay ni essai local n’a été effectué pour la refonte.

## Révision de la hiérarchie militaire

Les commandements titulaires se créent aux échelons royaume et empire du Dar. Le rang du titre sert à la nomination et à la responsabilité institutionnelle. Le périmètre d’un ordre reste configurable et peut franchir les frontières ducales à l’intérieur du ressort accordé. Un empire peut d’abord relever d’un simple commandement, puis déléguer à un commandement de royaume lorsque la charge opérationnelle le justifie. Les anciens sièges ducaux demandent un chemin de conversion explicite. Une sauvegarde ne doit pas perdre un titre ou une nomination au chargement du prototype.

Les échelons inférieurs sont des postes du commandement. Un officier de garnison, un capitaine de secteur ou un intendant des approvisionnements n’obtient pas de titre territorial du seul fait de sa fonction. Chaque poste possède une capacité, une catégorie d’ordres et un accès borné aux ressources. Son secteur est une affectation révisable, sans obligation de recouvrir un duché. Les conditions peuvent combiner l’effectif durable placé sous le commandement, l’état de l’infrastructure et la capacité du budget à entretenir le poste. Les effectifs comprennent les troupes d’État réellement affectées. Une levée temporaire, une force alliée ou une garde de maison ne débloque pas de poste permanent. Une perte au combat suspend d’abord la capacité de nommer ou d’ouvrir un nouvel ordre. La fermeture d’un poste demande une baisse durable des moyens, pour éviter une succession de révocations à chaque bataille.

La trésorerie relève de l’institution, dont le quartier général constitue l’interface. Le calife peut voter ou allouer un crédit. Le commandement l’engage dans la solde, les approvisionnements, la construction ou les ordres. Le premier scénario ne suppose pas de revenu propre. Une infrastructure logistique peut accroître la capacité, réduire des coûts ou soutenir davantage de soldats. Une recette éventuelle doit venir d’un flux identifié du jeu, avec un bénéficiaire et une règle de transfert explicites. À la nomination suivante, les engagements et le solde restent à la charge.

Prototype de progression : un quartier général reçoit un dépôt, un effectif durable et un crédit d’entretien. Après amélioration des quartiers et démonstration de la capacité financière, l’interface ouvre un poste subordonné et permet sa première patrouille. Puis simuler un remplacement, une campagne coûteuse et une baisse durable des effectifs. Les seuils sont des paramètres d’équilibre à déterminer par les scénarios, et les raccords au domicile natif restent à prouver. Cette révision remplace le démarrage par un siège ducal dans le prototype militaire. Les ressorts judiciaires conservent la possibilité d’inclure des juridictions locales.
