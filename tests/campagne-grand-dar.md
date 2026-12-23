# Campagne Grand Dar al-Islam

Révision de départ 0.9.0 Florin 1.21.2. Le lot ajoute le Grand Dar sous **Accords négociés**. La décision religieuse de **Décisions historiques** conserve son parcours CK3. Les tests ci-dessous restent à exécuter dans le jeu. Laisser **Préparation des tests du Dar** désactivée pour les essais naturels et activer **Journal de test**.

## Partie combinée

1. Déclare un projet et réunis les soutiens, ou utilise la fondation califale ou territoriale. La voie califale demande deux reconnaissances, le niveau de piété 4 et un noyau complet. La voie territoriale exige deux noyaux complets. Vérifie que la décision religieuse Vanilla ne s’affiche pas avec Accords négociés.
2. Propose **l’entrée dans le Dar** à un signataire indépendant et en paix. Essaie la voie négociée. Après acceptation, le paiement de 150 or doit se produire une fois, le souverain doit garder ses titres et devenir vassal du Dar. Son ancienne adhésion indépendante disparaît. Vérifie le contrat et, pour les gouvernements compatibles, les protections annoncées.
3. Propose l’entrée à une cour qui reconnaît le même calife. Prends l’option califale et vérifie la vassalité réelle et la dépense unique de 150 piété. Teste aussi une cour d’une autre foi à au moins 60 d’opinion sur la voie négociée. Fais refuser une offre, puis vérifie que ni l’argent ni la piété ne sont dépensés.
4. Remporte une guerre native qui transfère un comté du socle au royaume. Obtiens une couronne ou une terre du socle par héritage. Un comté occupé, un tribut et un héritier resté indépendant ne doivent pas gonfler le nombre de régions pleinement tenues. Le registre peut indiquer les acquisitions relevées dans la campagne.
5. Contrôle réellement l’Arabie, la Perse, le Maghreb et l’Hispanie. La décision **Proclamer le Grand Dar al-Islam** exige deux bilans annuels complets et la paix. Perdre un comté juste avant de prendre la décision doit empêcher sa validation. Le socle gèle 421 comtés issus des quatre empires de Florin 1.21.2.

## Après le décès ou la perte d’un territoire

1. Vérifie le titre transmis et la carte des vassaux. Des signataires indépendants peuvent demander un renouvellement. Un Dar ayant constitué un royaume ne doit pas être détruit par le décompte de ces signataires.
2. Confirme les garanties pour 150 prestige, ou diffère avec l’événement puis la décision. Le bénéfice d’opinion s’applique aux vassaux concernés, sans doubler le paiement. Un régent ou un héritier incapable peut différer. La succession légale et les factions restent natives.
3. Si une partition ou une indépendance sort des comtés du royaume, la consultation doit indiquer que le socle est incomplet. Le titre peut subsister. Refaire l’union pendant deux bilans doit produire le rétablissement. Vérifie aussi la destruction effective du titre et la refondation sans réutilisation de chartes d’un règne politique antérieur.
4. Envoie une offre, puis fais mourir un signataire, change son titre principal ou déclenche une guerre avant sa réponse. L’acceptation devenue invalide ne doit ni vassaliser ni déclencher de coût. Recharger une sauvegarde avec une offre en attente ou une confirmation à faire doit conserver cet état.

Une campagne fonctionnelle peut utiliser l’initiative observateur renforcée. Une campagne d’équilibre garde l’initiative normale. Comparer les traces `grand_dar_diplomatic`, `grand_dar_religious`, `grand_dar_dynastic`, `grand_dar_military`, `grand_dar_proclaimed`, `grand_dar_succession`, `grand_dar_charters_confirmed`, `grand_dar_fractured` et `grand_dar_reunited` avec les résultats sur la carte. Une trace d’envoi ou d’acceptation seule ne prouve pas un changement de suzerain.

## Mandat des localités

Commencer une partie neuve dans le mod principal sous **Accords négociés**, avec **Journal de test** activé et **Préparation des tests du Dar** désactivée. Activer **Test observateur des interactions** pour la campagne fonctionnelle. Garder ce réglage désactivé pour la campagne d’équilibre. L’initiative renforcée favorise l’ouverture du bulletin par une maison éligible. Le choix de son vote passe par les mêmes pondérations.

- Avant proclamation ou avec un détenteur hors gouvernement Administratif, aucune consultation n’est ouverte.
- Après une ouverture, compter une voix par maison du corps électoral. Un changement de chef de maison ne doit pas permettre un deuxième vote. Une maison sortie du Dar ne doit plus apporter de soutien.
- Une consultation ouverte expire après un an. Sous 60 % de soutien, le mandat ne peut être ratifié. À partir de 60 %, repérer `caliphal_localities_mandate_ratified` après les votes.
- Une succession avant la ratification clôt le vote de l’ancien souverain. Un mandat déjà ratifié reste acquis au titre. La destruction du titre efface le mandat pour la prochaine fondation.
- Les traces `caliphal_localities_consultation_opened`, `caliphal_localities_ballot_support`, `caliphal_localities_ballot_opposition` et `caliphal_localities_consultation_closed` documentent les essais. Une condition jamais rencontrée reste à tester. Sous **Décisions historiques**, la consultation reste fermée.

## Duché témoin des localités

Le Diyar Rabia comprend Mossoul. L’histoire vanilla du comté fournit les trois cas visés avec le château de Mossoul (4840), la ville d’Aïn al-Qayyara (4836) et la possession religieuse d’Al-Hadr (4837).

Avec le **Journal de test**, un mandat des localités ratifié et tous les comtés de droit du duché dans le Dar, l’IA peut prendre **Inventorier le duché témoin des localités**. Le relevé est prévu dans les deux campagnes observateur. Il est encadré par les événements `caliphal_localities_pilot_inventory_started` et `caliphal_localities_pilot_inventory_completed`. Il indique les types de possessions, les bâtiments construits et les quartiers ordinaires que le moteur expose, les détenteurs et leurs gouvernements, les baux et deux protections contractuelles du Dar. Le seul état durable écrit par la décision marque l’inventaire comme effectué sur le titre du Dar.

### Inscription des Localités du Dar

Une fois le mandat ratifié, si tous les comtés de droit du Diyar Rabia relèvent du Dar, **Inscrire le duché témoin comme Localités du Dar** ajoute le statut aux possessions bâties et encore non inscrites. L’IA peut prendre la même décision. Le statut est une inscription permanente sur la province, sous la forme d’un modificateur visible dont la définition ne change aucune valeur. La ville et le temple gardent leurs types natifs pour les règles d’exploitation et de bail.

- Remarquer le statut sur un château, une ville et un temple. Les emplacements vides restent disponibles. Une demande répétée ne doit inscrire que les nouvelles possessions éligibles.
- Avec **Journal de test**, comparer les inventaires encadrés par `caliphal_localities_pilot_registration_before` et `caliphal_localities_pilot_registration_after`. Pour chaque baronnie, retrouver le type natif, les bâtiments et leurs niveaux, les quartiers, le détenteur et son gouvernement, le locataire et le bail, ainsi que les protections relevées. Examiner aussi les chantiers dans la vue de la possession.
- Compter une trace `caliphal_localities_pilot_locality_registered` par nouvelle inscription et une trace `caliphal_localities_pilot_registration_completed` quand toutes les possessions sont inscrites. `caliphal_localities_pilot_registration_incomplete` signale qu’il reste une possession à inscrire.
- Vérifier une ville républicaine et un temple avec un bail effectif. Si une partie ne présente aucun bail effectif, la conservation d’un bail reste à observer. Suivre ensuite une succession et le maintien du statut sur la baronnie.

### Cinq paliers et bilan de la première réforme

Les deux campagnes suivent les mêmes seuils. À l’inscription, une possession bâtie du Diyar Rabia reçoit le rang de son bâtiment principal. Un bâtiment terminé met le rang à jour, et le bilan annuel rattrape les décalages, y compris sur les possessions inscrites avant cette mise à jour.

1. **Village** au niveau I.
2. **Bourg** au niveau II.
3. **Médina** au niveau III.
4. **Grande médina** au niveau IV.
5. **Cité impériale** après la décision de 500 or, réservée à la capitale administrative de l’hégémon ou d’un empereur vassal dans le duché. Il faut une grande médina avec un Quartier administratif. Vérifier la trace `caliphal_localities_imperial_city_established`, le débit d’or et le maintien de la charte après un déménagement de la cour. L’IA peut prendre cette décision en temps de paix.

Contrôler sur un château, une ville et un temple que chacun porte une inscription et un seul palier. Suivre au moins un changement de palier et vérifier le maintien du type natif, des bâtiments, du détenteur et du bail. Comparer aussi l’évolution d’une localité de niveau IV hors du duché pour vérifier le périmètre.

Quatre ans après la première inscription, si tous les comtés du Diyar Rabia relèvent encore du Dar et qu’au moins la moitié de leurs chefs-lieux sont inscrits et classés, l’hégémon peut consulter à nouveau les maisons. La Cité impériale est facultative pour ce vote. Relever `caliphal_localities_pilot_review_opened`, puis `caliphal_localities_pilot_reform_ratified` si le résultat atteint 60 %. Une succession pendant le vote impose une nouvelle consultation. Après ratification, vérifier que le nouveau titulaire retrouve le bilan validé et que le vote ne revient pas. Le duché témoin conserve les règles de l’Administratif normal.

## Deuxième réforme — civil et commandement

Après le bilan validé des Localités, laisser passer trois ans. Un règne issu d’une version antérieure commence ce délai au premier bilan annuel éligible. Dans les deux campagnes, relever `caliphal_separation_consultation_opened`, puis `caliphal_separation_ratified` si au moins 60 % des maisons consultées soutiennent la proposition. Une succession interrompt le vote en cours. Si le vote a déjà abouti, vérifier que le nouveau titulaire administratif conserve la réforme. Sous **Décisions historiques**, la réforme reste fermée.

- **Civil.** Suivre un comté administrativement gouverné, en paix, dont le titulaire a 8 en intendance ou plus. Au bilan annuel, le comté gagne 2 points de progression de prospérité et reçoit le marqueur **Administration civile du Dar**. Vérifier dans le Diyar Rabia la trace `caliphal_civil_county_reviewed`. Le titre territorial et sa succession relèvent toujours de CK3.
- **Militaire.** Relever une trace `caliphal_military_commander_appointed` pour l’hégémonie, un empire, un royaume et un duché lorsque les titres sont occupés et admissibles. Contrôler qu’aucun comté n’a de poste militaire, que les officiers ont 10 en martial ou plus et que chacun tient un seul office. La décision **Pourvoir mes commandements vacants** permet le même recrutement du côté joueur. L’IA pourvoit les vacances à la ratification puis aux bilans annuels.
- **Patrouilles.** Dans un comté administratif sous 80 de contrôle, observer le gain de 2 points si le duché a un commandant. Si les commandants du royaume, de l’empire et du Dar complètent la chaîne de droit, le gain passe à 3. La trace du duché témoin est `caliphal_military_patrols`. Une vacance du commandement ducal suspend la patrouille.
- **Incompatibilité et succession.** Suivre un officier qui meurt, reçoit une terre ou quitte sa cour. Le décès et l’acquisition de terres libèrent la charge. Le départ de la cour est contrôlé avant le bilan suivant. Vérifier que les patrouilles reprennent après le remplacement, et qu’un officier encore admissible garde sa charge lors d’une succession administrative. Si un comté quitte le Dar, il cesse de recevoir les bilans.
- **Équilibre.** Sur plusieurs bilans, comparer les comtés couverts et les vacances. Relever combien de chaînes complètes existent et si le gain rend le contrôle trop facile à rétablir après une guerre. Les deux campagnes utilisent les mêmes seuils de compétence et les mêmes effets annuels.

## Troisième réforme — Justice et cultes

Attendre trois ans après la ratification de la séparation civile et militaire. Avec une partie issue de la version précédente, le délai commence au premier bilan annuel éligible. Repérer `caliphal_justice_consultation_opened`, puis `caliphal_justice_ratified` si le vote atteint 60 %. Vérifier que la succession administrative conserve la réforme et clôt toute consultation encore ouverte.

- **Nomination.** La trace `caliphal_justice_qadi_appointed` donne le titre et le nouveau titulaire. Relever des charges à l’hégémonie, à l’empire, au royaume et au duché. Vérifier qu’aucun comté n’a de cadi propre. Les candidats sont des courtisans musulmans sans terres, avec au moins 10 en érudition et 6 en diplomatie. Vérifier qu’un officier militaire reste exclu et qu’un cadi qui reçoit une terre ou meurt libère sa charge. La décision joueur **Nommer des cadis dans mes juridictions** pourvoit les mêmes vacances que l’IA.
- **Audience.** Dans un comté sous zéro d’opinion populaire dont la foi correspond à celle du gouverneur, un cadi ducal actif peut entendre les doléances et donner +3 d’opinion populaire.
- **Médiation.** Dans un comté de foi différente de celle du gouverneur, le cadi ducal peut donner +5 d’opinion populaire. Relever la foi, le titulaire, les baux et leurs droits avant et après l’intervention.
- **Appel.** À −20 d’opinion populaire ou en dessous, une juridiction supérieure active sur la chaîne de droit peut traiter le dossier en priorité et donner +8 d’opinion populaire, y compris pendant une vacance au duché.
- **Vérifier les effets.** Le comté reçoit un seul de ces effets, pendant neuf mois. Dans le Diyar Rabia, rechercher `caliphal_justice_local_hearing`, `caliphal_justice_faith_mediation` et `caliphal_justice_appeal_heard`. Dans la campagne d’équilibre, comparer les vacances du commandement et de la justice, les communautés de foi différente et la fréquence des appels sur plusieurs bilans.

## Quatrième réforme — Administration califale

Après le vote sur **Justice et cultes**, attendre deux ans. Une partie qui a validé les trois réformes avant cette version lance ce délai au premier bilan annuel éligible. Relever `caliphal_constitution_consultation_opened`, puis `caliphal_constitution_ratified` lorsque les maisons atteignent 60 %. L’ouverture du vote final exige la paix. L’adoption du nouveau type produit ensuite `caliphal_government_adopted`.

- **Avant le vote.** Vérifier l’absence d’adoption si une réforme manque, si le délai court encore ou tant que le vote reste sous 60 %. Sous **Décisions historiques**, la ratification reste fermée.
- **Après le vote.** Vérifier que la fiche de l’hégémon indique **Administration califale**. Comparer avant et après ses titres, lois, domaine de famille, trésorerie, régiments titrés et titulaires. Contrôler le gouvernement et les contrats des vassaux. Relever quelques possessions du Diyar Rabia avec leurs bâtiments et baux, puis des nominations civiles, militaires et judiciaires.
- **Succession avec soutien.** Si le successeur est administratif, vérifier l’Administration califale pendant la grâce et un électorat renouvelé. Quand les maisons atteignent 60 %, relever `caliphal_investiture_confirmed` et vérifier que le régime continue. Une succession pendant un ancien vote clôt celui-ci.
- **Succession sans soutien.** Suivre la grâce de deux ans puis le bilan suivant. Si aucun vote n’aboutit, constater le retour à l’Administratif normal et `caliphal_government_suspended`. Les trois réformes doivent continuer à produire leurs effets dans les territoires administratifs. Une nouvelle consultation réussie rétablit l’Administration califale. Une deuxième succession pendant la même investiture ne remet pas le délai à zéro.
- **Changement de régime ou perte du titre.** Un titulaire hors de la famille administrative retrouve d’abord l’Administratif normal par les moyens natifs. Après perte ou destruction du Grand Dar, l’ancien hégémon ne doit plus être titulaire de l’Administration califale. Une nouvelle fondation repart du cycle des réformes. Tester aussi le rechargement avant et après une investiture.

## Titres de commandement et de justice

À partir de la deuxième réforme pour le commandement et de la troisième pour les cadis, suivre un siège ducal au Diyar Rabia, un siège royal en Jazira, un siège impérial en Perse et le siège central. Inspecter le vrai titre, son blason, son détenteur et sa loi **Nomination aux charges du Dar**. Le siège central a un rang technique impérial sous l’hégémon. Les titres civils restent la carte de référence.

- Sous un hégémon IA, suivre les ouvertures de sièges et les traces `caliphal_military_commander_appointed` et `caliphal_justice_qadi_appointed`. Les Cartes du Dar permettent de vérifier les titulaires de chaque ressort, y compris les titres secondaires d’un même gouverneur.
- Vérifier les états fermé, vacant et pourvu. Au décès d’un officier, contrôler le résultat de l’élection par nomination. Si le successeur est incompatible, vérifier la vacance et la nouvelle nomination au bilan. Recharger avant et après le transfert.
- Donner, si le vivier le permet, deux titres de commandement ducaux au même personnage dans un royaume. Retirer l’un des deux et vérifier le titulaire du second. Tester le refus d’un troisième, d’un autre royaume ou d’un siège de cadi simultané.
- Après chaque transfert, comparer titres territoriaux, lois, terres, domaine, baux, liens de vassalité et portrait des gouverneurs. L’officier doit relever du Grand Dar et son titre d’office ne doit emporter aucune terre. Vérifier aussi les patrouilles et les dossiers de justice des ressorts encore couverts.
- Vérifier la migration d’une charge déjà occupée avant cette tranche. Fermer ensuite un siège, puis vérifier que les bilans ne le rouvrent pas. Après une dissolution du Dar, constater la fin des titres détenus.

## Cartes du Dar

**Dans les deux campagnes observateur**, ouvrir la carte des charges par son grand bouton, à gauche de celui des pays, en bas à droite. Survoler un ressort nomme le titulaire de chaque charge ; cliquer ouvre le titre de la charge choisie, ou la fenêtre civile si elle est fermée (il n'existe que sous l'Administration califale). Les filières et les échelons sont les deux rangées d'icônes au-dessus du bandeau, comme sur la carte des fois. Cliquer sur un territoire ou un blason ouvre la fenêtre du titre, qui porte la charge et ses commandes. Passer par Civil, Commandement et Justice et cultes après leurs réformes respectives. Examiner chaque échelon jusqu’au Dar et zoomer pour voir les comtés. Vérifier que les noms, les blasons et les portraits suivent les vrais titres après une nomination de l’IA et une succession.

- Si un officier obtient deux commandements ducaux dans un même royaume, il doit avoir un portrait sur un seul des repères. Les deux blasons doivent ouvrir chacun leur ressort. À la perte d’un commandement, le portrait doit rester sur le repère de l’autre.
- Dans la fiche d’un comté du Diyar Rabia, contrôler le gouverneur et les charges relevant de son duché de droit. Vérifier les états occupé, vacant et fermé au fil de la campagne.
- En mode observation, les cartes permettent de consulter les décisions de l’IA. Pour vérifier les clics de gestion, prendre brièvement le rôle de l’hégémon ou du titulaire du ressort lors d’un contrôle en partie. Ouvrir un siège fermé, vérifier qu’il reste vacant, choisir un candidat, puis fermer le siège en confirmant. Répéter avec un titre secondaire. Vérifier qu’un vassal sans autorité sur ce ressort peut le consulter et que la fermeture conserve les autres charges.
- Fermer par la croix du bandeau : retour à la carte des royaumes. Choisir un mode Vanilla (duchés, fois) doit aussi quitter la carte du Dar, et le bouton doit disparaître hors Administration califale ainsi que dans l'écran de choix du personnage. Contrôler aussi les repères à deux niveaux de zoom distincts et les deux cadres dans la fiche du comté.

## Historique des charges

**Dans les deux campagnes observateur**, ouvrir la fenêtre d’un titre du Dar : le commandement et la justice y suivent le titulaire actuel, portraits compris. Ouvrir ensuite **Historique des charges** et choisir la filière. Comparer le jour, l’autorité, le motif et les titulaires avec les changements vus sur la carte.

- En Commandement et en Justice et cultes, relever une nomination automatique près de la ratification. Distinguer reconduction, sélection à la cour du ressort et choix parmi les vassaux directs du Dar. Comparer avec les traces de nomination si le Journal de test est activé.
- Pour un titulaire de deux commandements, suivre chaque ressort séparément. En cas de contrôle manuel, remplacer le titulaire d’une charge pourvue et vérifier qu’une seule entrée affiche les deux titulaires et le signataire.
- Après la perte d’éligibilité ou la fermeture d’une charge pourvue, contrôler le motif de destitution. Fermer un siège vacant ne doit pas créer de destitution. Un décès sans successeur admissible doit apparaître comme une vacance. Une succession effective doit fournir les deux titulaires.
- Dans le Civil, comparer le motif d’un transfert à l’historique natif du titre. Vérifier la mention du décideur non consigné lorsque CK3 ne le fournit pas.
- Changer de filière et de ressort pour vérifier que les entrées ne se mélangent pas. Contrôler la reprise d’une partie et l’ordre du plus récent au plus ancien. Au-delà de dix entrées dans une même filière et un même ressort, seule la plus ancienne doit céder sa place à chaque changement.

## Panneau de l’administration califale

Une fois la quatrième réforme ratifiée, ouvrir **Administration califale** depuis le bouton Gouvernement à droite. L’onglet **Filières du Dar** s’ouvre sur la couronne, son titulaire et les sièges centraux de commandement et de cadi. Comparer les titulaires et les états vacant ou fermé à ceux des Cartes du Dar.

- Dans chaque filière, cliquer sur **Royaume** et **Empire**, puis sélectionner un ressort par son nom. Vérifier que la liste contient les titres secondaires admissibles. Choisir successivement deux titres différents. La fenêtre Gouvernement doit se fermer et la carte doit conserver la filière, sélectionner le titre choisi et centrer la vue sur sa capitale de droit.
- Dans les trois filières, choisir **Duché** puis un ressort. Vérifier la présélection du duché et le cadrage sur sa capitale de droit. Dans **Civil → Comté**, vérifier que le nom et le portrait correspondent au titulaire comtal et ouvrent la même fiche. Répéter depuis les résultats de recherche et sur un échelon supérieur. Cliquer sur le ressort comtal pour vérifier le cadrage sur son chef-lieu. Les deux autres filières doivent afficher les duchés comme premier échelon de choix.
- Dans une liste de duchés, ouvrir **Rechercher par nom**, puis saisir un nom complet et un fragment. Choisir un **Royaume** et vérifier que seuls les duchés qui en relèvent de droit apparaissent. Dans la liste civile des comtés, répéter avec les filtres **Royaume** et **Duché**. Essayer une recherche sans résultat, effacer le texte et rétablir **Tous**. Changer de filière et d’échelon pour vérifier que le filtre est réinitialisé.
- Depuis **Commandement** et **Justice et cultes**, choisir successivement **Fermée**, **Vacante** et **Pourvue**. Comparer avec l'état affiché directement sur la ligne et sur la carte. Une charge ouverte sans titulaire doit apparaître sous **Vacante**. Une charge pourvue affiche le titulaire de la charge de la filière, y compris dans les résultats de recherche. Cliquer sur le portrait puis sur le nom du titulaire pour vérifier que les deux ouvrent la même fiche. Cliquer sur le nom du ressort pour ouvrir la carte. Sur un même duché, vérifier que le filtre reflète la filière choisie si les deux états diffèrent. Croiser l'état avec une recherche par nom et un royaume de droit. **Tous les états** doit retirer le filtre d'état et conserver les autres critères. En changeant de filière, vérifier la remise à zéro du filtre. Le Civil n'affiche aucun filtre de charge.
- Comparer le cadre d’un gouverneur, d’un commandant puis d’un titulaire de Justice et cultes, dans la liste et dans les résultats de recherche. Attendre respectivement un cadre doré, rouge brique et bleu-vert, comme sur les Cartes du Dar. Cliquer sur le portrait encadré dans chaque filière pour contrôler l’ouverture de la fiche.
- Survoler les portraits dans les trois filières, dans la liste puis dans les résultats de recherche. Vérifier la charge de la ligne et l’échelon du ressort. Pour un gouverneur qui tient plusieurs titres civils, comparer les ressorts directs affichés avec ses titres et faire défiler l’infobulle si nécessaire. Pour un commandant avec deux duchés, les deux ressorts doivent figurer sous chaque portrait, même si la recherche masque une ligne. Après la perte d’un commandement, le ressort perdu doit disparaître de l’infobulle restante. Un siège vacant ou fermé ne doit afficher aucun portrait.
- Depuis une infobulle du Civil, cliquer sur un titre d’un autre échelon que la liste. La fenêtre de sélection se ferme et la carte du Civil s’ouvre au bon échelon, centrée sur le chef-lieu ou la capitale de droit. Si l’hégémon détient le Dar et un titre civil inférieur, vérifier le raccourci vers le siège du Dar. Pour un commandant de deux duchés, ouvrir le deuxième depuis l’infobulle du premier, même si la recherche le masque. En Justice et cultes, vérifier que le lien mène au ressort de droit du cadi. Répéter depuis les résultats de recherche et cliquer directement sur le portrait pour vérifier l’accès à sa fiche.
- Vérifier le bouton **Retour** dans la liste, puis un échelon sans titre admissible. **Dar** doit toujours présélectionner le siège central. La fermeture de la carte rend la carte habituelle des royaumes.
- Vérifier que les onglets natifs Famille, Familles et Provinces restent utilisables. Rouvrir l’onglet **Filières du Dar** après chaque passage. Vérifier également un gouvernement administratif ordinaire.
- Dans les campagnes observateur, relever la ratification, l’investiture, un retour éventuel à l’Administratif normal et le rétablissement. Lors d’un contrôle de l’interface en prenant le rôle de l’hégémon, l’onglet doit suivre le gouvernement en vigueur. Les Cartes du Dar demeurent accessibles depuis la carte tant que leurs réformes restent actives.

### Retour de la carte aux ressorts

- Dans le Civil, chercher un nom, filtrer sur un royaume ou un duché et descendre au milieu d’une liste longue. Ouvrir la carte depuis une ligne puis choisir **Retour aux ressorts**. Contrôler le texte, le filtre et la même ligne à l’écran, puis refaire le trajet avec la croix de l’atlas.
- Refaire dans Commandement et Justice et cultes avec un filtre d’état. Depuis une infobulle, ouvrir un ressort d’un autre échelon ou le deuxième duché d’un commandant. Le retour doit retrouver la filière, l’échelon et les résultats d’origine.
- Si possible, laisser passer plus de 90 jours sur la carte lors d’un essai de navigation, puis revenir. Vérifier qu’une nouvelle sélection depuis Gouvernement repart avec ses propres critères et que le chercheur de titres ordinaire reste accessible. Ouvrir l’atlas directement depuis le HUD et vérifier que le bouton de retour reste absent.

## Références de moteur

- Florin `common/scripted_effects/00_interaction_effects.txt` et `common/character_interactions/00_character_interactions.txt` : préparation, changement et résolution d’une vassalisation.
- Florin `common/on_action/title_on_actions.txt` : `on_title_gain`, transfert par héritage ou conquête et ancien titulaire.
- Florin `common/subject_contracts/contracts/special_contracts.txt` et groupes : conditions des droits de révocation et de religion.
- Florin `common/buildings/holding_buildings`, `common/districts/regular_districts.txt` et `common/on_action/province_on_actions.txt` fournissent les chaînes de bâtiments, le Quartier administratif et la notification de bâtiment terminé sur la province.
- Florin `common/on_action/title_on_actions.txt` et `common/on_action/death.txt` documentent les racines des deux notifications utilisées pour libérer les offices. Le recrutement reprend l’itérateur `ordered_courtier` et les effets de comté de CK3 appliquent la prospérité et le contrôle.
- Florin `common/modifiers/00_county_modifiers.txt` fournit l’effet d’opinion populaire de comté. La tâche native dans `common/council_tasks/00_court_chaplain_tasks.txt` illustre la comparaison entre foi du comté et foi de son gouverneur.
- Florin `common/governments/00_government_types.txt` définit le socle administratif. `common/defines/00_defines.txt` fournit le registre des types, recopié dans son ordre avec le seul type califal en plus. Les champs natifs de famille de gouvernement et de compatibilité successorale sont dans `common/governments/_governments.info`.
- Florin `common/landed_titles/02_china.txt` et `common/laws/01_title_succession_laws.txt` décrivent les titres terrestres sans terres et leur succession par nomination. `common/scripted_effects/10_dlc_tgp_scripted_effects.txt` montre la transaction de nomination. `common/scripted_effects/11_dlc_pam_scripted_effects.txt` montre la création dynamique et le réemploi du blason d’un ressort.
- Cartographie vérifiable par `python tools/gen/grand_dar_regions.py <dossier game Florin> --check`.
