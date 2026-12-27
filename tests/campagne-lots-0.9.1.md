# Essais des six lots (sur la 0.10.0)

Base : branche `claude/project-thread-j9x95o`. Elle contient la 0.10.0 (`38709ebd`). À jouer après la campagne d'équilibre, sur une **nouvelle partie** et avec le jeu fermé pendant l'installation. Rien de ce qui suit n'a encore été joué.

Règle : Journal de test activé. Garder une sauvegarde avant chaque scénario. Mettre `debug.log` et `error.log` de côté après chaque partie. Les traces sont dans `error.log`, de la forme `OUMMA|v=0.10.0|event=…`, suivies de leur date.

Pour installer, retirer à la main du mod installé les fichiers supprimés depuis la version en place (`git diff --diff-filter=D --name-only`).

## 0. Chargement

`error.log` ne doit citer aucun fichier `oumma_`, surtout les modificateurs, les intrigues et le casus belli de la couronne.

## 1. Dar fragile

| Action | Attendu | Trace |
|---|---|---|
| Perdre le socle, attendre le bilan | Tension en hausse, fondation relue | `grand_dar_foundation_lost` |
| Rester cinq ans avec un socle incomplet après la proclamation | Proclamation perdue, unification à refaire | `grand_dar_proclamation_lost` |
| Refuser trois demandes d'aide en cinq ans | Les membres peuvent partir | `grand_dar_help_refused` |
| Hégémon non musulman pendant deux ans | Dissolution, sauf retour à l'islam | `grand_dar_faith_left` |
| Différer la confirmation des chartes | Conséquence annoncée dans l'infobulle | |
| Pendant chacun de ces cas, ouvrir la fenêtre de l'Oumma, vue « Dar al-Islam » | Une phrase nomme la menace en cours et ce qui l'arrête | |

## 2. Réformes par étapes

Avec une région du socle, puis deux, puis trois, chaque réforme s'ouvre au seuil annoncé. L'Administration califale exige toujours la proclamation. Lire les motifs de blocage avant chaque seuil.

## 3. Carrières

À jouer en premier, sur la configuration de DLC habituelle : tout le mérite en dépend.

| Action | Attendu | Trace |
|---|---|---|
| Nommer un premier commandant après la séparation | Son gouvernement devient « Service du Dar », il a au moins 1000 de mérite, et la fenêtre de sa charge l'affiche sous le titulaire | `caliphal_service_merit_active` |
| Regarder les neuf ministres au bilan qui suit | Ils passent au « Service du Dar » et gardent leur siège au conseil | |
| Nommer un courtisan qui a déjà une ijâza | Le mérite du diplôme s'ajoute à la nomination : 500, 1500 ou 3500 en science, 750 ou 2750 en furusiyya | |
| Inviter un officier à un majlis ou à une furusiyya | Il passe l'épreuve comme candidat. Réussite : le mérite monte et le rang maximal aussi | |
| Révéler une fausse ijâza d'officier | Le trait et le mérite du diplôme disparaissent | |
| Gagner une bataille avec un commandant du Dar | Il gagne du mérite selon la règle des gouverneurs militaires vanilla | |
| Laisser passer un bilan sans rien faire | Le mérite de l'ijâza n'est pas versé une seconde fois | |
| Jouer un gouverneur au moment de la séparation | Au bilan suivant, il passe au « Service du Dar », garde ses titres, ses lois, son domaine et son influence, et reçoit 1000, 2000, 5500 ou 12000 de mérite selon son rang, dans la limite de son plafond | `caliphal_service_merit_active` à partir du royaume |
| Avec ce gouverneur, briguer un poste et soutenir un candidat | Les candidatures par influence restent ouvertes, le mérite apparaît dans le score. L'emprunt de troupes n'est plus proposé | |
| Avant puis après la quatrième réforme, nommer une personne sans terre à un gouvernorat tenu par un gouverneur, puis par l'hégémon | Elle devient gouverneur administratif ou au Service du Dar, jamais féodale | |
| Même période, ouvrir la liste des candidats d'un titre de l'hégémon | Les gouverneurs et officiers du Service du Dar y figurent | |
| Ce gouverneur hérite de la couronne du Dar | Il quitte le service puis retrouve le gouvernement de l'hégémon | |
| Révoquer le dernier office d'un personnage | S'il reste souverain sans terre du Dar, il reprend le gouvernement administratif | |
| Confier une mission à un commandant, à un cadi et à un gouverneur | La liste ne montre que les comtés en difficulté du ressort, envoi impossible sans choix. Le comté choisi et l'objectif sont visibles dans la fenêtre de la charge | `caliphal_mission_given` |
| Attendre trois ans | +750 de mérite, ou −300 et un blâme. Un gouverneur gagne aussi de l'influence | `caliphal_mission_succeeded`, `caliphal_mission_failed` |
| Promouvoir au niveau de mérite 5 (royaume) ou 7 (empire) après cinq ans | Nouvelle charge reçue, ancienne rendue à l'hégémon, jamais les deux perdues | `caliphal_officer_promoted` |
| « Accorder une charge » pour un siège de royaume vacant alors qu'un officier est promouvable | Un courtisan est refusé avec le motif, l'officier est accepté et rend son ancien siège | `caliphal_officer_promoted` |
| Même nomination sans aucun officier promouvable | Un courtisan éligible est accepté, le poste n'est jamais bloqué | `caliphal_office_granted` |
| Promouvoir un officier du rang royaume ou empire au ministère de sa filière | Il reçoit le titre, puis le siège au conseil le lendemain | `caliphal_officer_promoted` |
| Mort du titulaire d'un siège de royaume, avec un officier promouvable | L'officier est l'héritier du siège. S'il ne l'est pas, le siège revient à l'hégémon : une IA promeut l'officier au bilan, un joueur choisit | |
| Révoquer sans faute | −30 d'opinion de l'officier, −15 du chef de maison, retour interdit cinq ans. L'héritier de la charge prend la suite, sinon elle revient à l'hégémon | `caliphal_officer_dismissed` |
| Étendre une compétence dès le niveau de mérite 3 | Comtés voisins servis pendant cinq ans | `caliphal_jurisdiction_extended` |
| Laisser passer deux bilans | Le même commandant garde sa charge (E-037) | |

## 4. Maisons, couronne et phases

| Action | Attendu | Trace |
|---|---|---|
| Ouvrir un vote | 250 de prestige, gratuit pour l'investiture | |
| Perdre un vote | Trois ans avant un nouveau vote, puis davantage de soutien sur la même réforme | `caliphal_vote_rejected` |
| Courtiser une maison | Envoi impossible sans contrepartie choisie ; charge promise due sous deux ans | `caliphal_house_courted` |
| Lancer les deux intrigues | Issue réussie, échouée et découverte | `caliphal_house_scheme_resolved`, `caliphal_officer_scheme_resolved` |
| Revendiquer la couronne à 40 % de soutien | L'hégémon cède, dédommage ou refuse | `grand_dar_crown_transferred`, `grand_dar_crown_war` |
| Gagner la guerre, puis la perdre, puis paix blanche | Un seul titulaire, vassaux conservés, aucune guerre orpheline | |
| Deux domaines en déficit pour toute l'Oumma pendant trois bilans, en Califat, Coexistence ou Renouveau après cinq ans de phase | Cause « Besoins négligés » dans l'onglet Causes, poussée vers la Fragmentation ou la Crise | |

Jouer la revendication avec un prétendant vassal direct et avec un prétendant indépendant.

## 5. Localités

La Localité est un type de propriété du mod (`oumma_locality_holding`), à la fois château, cité et temple. Avec un gouvernement administratif, une consultation des maisons coûte 150 d'influence, et l'extension puise dans le trésor. L'investiture reste gratuite.

| Action | Attendu | Trace |
|---|---|---|
| Inscrire le Diyar Rabia après le mandat. Noter avant les bâtiments, quartiers et détenteurs de Mossoul (4840, château), Aïn al-Qayyara (4836, cité) et Al-Hadr (4837, temple) | Les trois deviennent des Localités du même niveau. Mêmes bâtiments et niveaux, mêmes quartiers, mêmes détenteurs et vassaux. Le bail du temple prend fin | `locality_converted` par possession |
| Regarder si un niveau a été perdu puis reconstruit | Aucune trace. Sinon, un bâtiment n'a pas été reconnu : relever la province et le bâtiment | `locality_building_levels_rebuilt` |
| Ouvrir la vue de la propriété | Onglet et icône de la Localité, liste réunie des bâtiments sans doublon, quartiers des trois types | |
| Comparer impôts, levées et garnison du détenteur, avant et après, avec un féodal, un clan et un administratif | Aucun malus de type de propriété. Le baron ou maire garde un gouvernement valide | |
| Améliorer le bâtiment principal | Village, Bourg, Médina, Grande médina | |
| Capitale de l'hégémon ou d'un empereur administratif du Dar, niveau IV, Quartier administratif | Cité impériale constructible pour 500 or | |
| Construire un château, une cité ou un temple dans un duché inscrit | Il ouvre comme Localité à la fin des travaux | `locality_converted` |
| Construire directement une Localité sur un emplacement vide, joueur et IA | Proposée dans les comtés qui en ont déjà une, les duchés inscrits et les domaines califaux | |
| Étendre à un second duché, comme hégémon puis comme duc vassal pour ses propres duchés | 150 or, deux ans d'attente, conversion immédiate | `caliphal_localities_extended` |
| Dissoudre le Dar | Le registre se ferme, les Localités restent et fonctionnent | |

## 5 bis. Califats rivaux

Nouvelle partie. Conception : `docs/dev/CALIFATS_CONCEPTION.md`.

| Action | Attendu | Trace |
|---|---|---|
| Observer 905-935 en Ifriqiya | Le Mahdi se soulève une fois, possède une armée et attaque le souverain de Kairouan. Vainqueur : il a des terres, `k_africa`, un gouvernement clanique et le siège chiite. Vaincu : prisonnier, siège vacant | `mahdi_rises`, `mahdi_target`, `mahdi_war_won` ou `mahdi_war_lost` |
| Observer 929-960 en al-Andalus | L'Omeyyade se proclame calife. Son titre royal ou impérial reste principal, il s'appelle « Calife » et figure dans la fenêtre de la foi sunnite | `rival_caliph` |
| Laisser mourir un calife rival | Son héritier est calife | |
| Reconnaître un calife rival, puis demander la reconnaissance comme calife | 100 prestige versés au calife ; 100 or versés au souverain. Une seule reconnaissance par souverain | `caliph_recognized`, `caliph_recognized_by` |
| Ouvrir la décision de fondation sans être calife | Refus « Vous êtes calife » ; le projet n'est pas proposé | |
| Gagner et perdre une guerre de légitimité, même foi puis fois différentes | Rival vaincu : califat perdu. Siège de la foi pris par un rival de même foi. Foi différente : reconnaissances perdues | |
| Hégémon : demander la reconnaissance à un calife rival de sa foi | S'il accepte, il abandonne son califat | |

## 6. Interface

La vue « Dar al-Islam » et la fenêtre d'une charge n'affichent aucune clé brute, en français et en anglais. Un refus d'invitation ou d'entrée affiche chaque condition sur sa propre ligne.

## 7. Cent ans d'observation

1. Partie « mécaniques » de 867 à 967, avec le scénario observateur, puis `python3 tools/test/analyze_observer_log.py error.log --campagne mecaniques`. Les absences de « couverture des lots » sont à jouer à la main.
2. Partie « équilibre » sans scénario ni initiative renforcée.
3. Noter tous les dix ans la durée d'une année à vitesse 5, la taille de la sauvegarde et la mémoire. Comparer avec la même partie en 0.10.0 sans les lots. Un écart de plus de 10 % est à examiner.

La PR 14 peut être fusionnée si les sections 0 à 6 sont bonnes et si ces deux parties se terminent sans erreur répétée.

## 8. Essai unique de la 0.12.0

Une nouvelle partie normale, sans scénario, de 867 à 960 environ, avec la règle « Test observateur » pour les traces. Puis trente minutes à la main sur une de ses sauvegardes.

| À lire dans le journal | Attendu |
|---|---|
| `dar_size` : `reform_weight` | 1 puis 2 dans les décennies qui suivent la fondation, sans socle complet |
| `caliphal_court_administrative`, `caliphal_separation_ratified` | Présents avant 947 ; aucune erreur de gouvernement ou de loi le même jour |
| `service_event`, missions | Présents dans les années qui suivent la séparation |
| `locality_converted`, `locality_level` | Diyar Rabia puis d'autres duchés ; niveaux qui montent |
| `exam_scale`, `exam_third_degree` | Des grands examens et quelques troisièmes degrés, pas des dizaines |
| `mahdi_war_won` ou `mahdi_war_lost`, `mahdi_state_lost` | S'il gagne, il tient l'Ifriqiya jusqu'en 934 au moins |
| `dar_size` : `outside` ; revenu et armée de l'hégémon dans la sauvegarde | Sous 100 comtés hors du socle ; à comparer à 75 par mois et 18 562 en 947 |

À la main : se présenter à un majlis et à une furusiyya, ouvrir la vue « Dar al-Islam » (assise sur 3), construire une Localité sur un emplacement vide.

## 9. Récits de la 0.13.0

Même partie que la section 8, à refaire depuis 867. Rien n'a encore été joué.

| À lire dans le journal | Attendu |
|---|---|
| `guard_story_start` | En 867, chez le calife de Bagdad |
| `guard_end` | Une fin dans les vingt à trente ans ; Bagdad garde ses terres et le Dar est fondé vers 883-890 comme avant |
| `dawa_start` | En 893, chez le souverain de Kairouan |
| `mahdi_rises` | Vers 908, armée entre 0,6 et 1,4 fois celle de la 0.12.0 |
| `mahdi_story_start` | Seulement si le Mahdi gagne |
| `donkey_revolt`, puis `donkey_war` | Dix à vingt ans après la victoire ; les deux issues doivent se voir sur plusieurs parties |

À la main :

- Calife en 867 : le récit apparaît dans la fenêtre du personnage avec ses jauges, le premier évènement arrive en quelques jours, les portraits et fonds s'affichent.
- Émir de Kairouan en 893 : même contrôle, la jauge de prédication bouge selon les choix.
- À la victoire du Mahdi, un joueur musulman reçoit « La vie du Mahdi » et peut le devenir.
- À la mort du Mahdi, l'héritier reçoit « La fin des temps est remise » et garde le récit.

## 10. La famille des califes (0.14.0)

Nouvelle partie. Rien n'a été vu en jeu.

| À faire | Attendu |
| --- | --- |
| 867, aventurier musulman : décision « Rêver du califat » | Choix entre les voies, fenêtre du récit avec Renommée et Droit, évènements dans l'année |
| Même aventurier : lever l'étendard | Guerre contre le souverain du lieu, armée levée ; la victoire donne une terre |
| Vassal, puis souverain indépendant : lever l'étendard | Guerre d'indépendance, puis guerre pour un duché voisin |
| Recevoir le serment | Le personnage devient calife, le récit passe à « Le jeune califat », l'héritier peut le reprendre |
| Souverain non musulman en terre d'islam | La décision annonce la conversion avant le choix |
| 867, émir de Cordoue | Récit « Le calife de Cordoue », évènements d'émirat, trois décisions |
| Se proclamer calife à Cordoue (décision ou évènement de 929) | Passage aux évènements du califat, sans seconde proclamation |
| Après 970, ou calife enfant | Le secrétaire entre au palais ; fin « siècle d'or » ou « fitna » avec départ réel de trois vassaux |
| 1100-1145, souverain de Marrakech | Passage de l'homme au bâton, une seule fois |
| Révolte des Almohades | Le récit commence en quelques jours, passe à Abd al-Mumin à la mort du Mahdi ; offre de le jouer quand il prend Marrakech |
| 1178, calife almohade | Le récit commence avec les héritiers ; al-Andalus, Averroès, Alarcos |
| Renoncer au Mahdi | Conversion au sunnisme, siège détruit, vassaux partis, récit clos |
| Après une fin | Le récit de Cordoue ou des Almohades ne recommence pas |

## 11. Le Mahdi et la garde allongés (0.15.0)

Nouvelle partie. Rien n'a été vu en jeu.

| À faire | Attendu |
| --- | --- |
| 893, émir de Kairouan : « Répondre au prêcheur », « Préparer Kairouan » | Deux décisions, chaque mesure offerte une seule fois, jauge « Fermeté de Kairouan » |
| Vers 908, le Mahdi se soulève | Le récit de Kairouan continue pendant la guerre, un évènement tous les deux ou trois mois |
| Fermeté sous 25 | Les marchands viennent à l'aube ; la fuite met fin à la guerre |
| Guerre gagnée, puis perdue (deux parties) | « Le Mahdi dans une cage », ou la route de l'Égypte |
| Mahdi vainqueur | Le frère du prêcheur est le prisonnier de Kairouan s'il vit encore |
| Homme à l'âne vaincu | Le récit continue, avec la route de l'Égypte |
| Route de l'Égypte à 60, puis marcher | Guerre pour le royaume d'Égypte, armée à Barqa menée par Jawhar ; défaite : nouvel essai huit ans plus tard |
| Égypte prise | Prêche, ville nouvelle, choix de la capitale, al-Azhar, Qarmates, une des deux fins |
| Laisser l'Ifriqiya à Buluggin, roi puis empereur | Indépendant avec trêve, ou vassal ; aucun comté isolé |
| Calife en 867 : comploter, atteindre 40, frapper | Trois ou quatre évènements la même nuit, puis fin, accord, révolte ou déposition |
| Colère à 80, « À moi ! » | Le même combat, en défense |
| Takin | Il a onze ans, revient chaque année, choisit son maître à seize ans |
| Calife en cage : faire sortir une lettre | L'armée du vassal arrive ; il devient grand émir |
| Vue d'ensemble sur 100 ans, sans joueur | Le Mahdi gagne encore dans une partie sur deux environ ; Bagdad fonde encore le Dar vers 883-890 |

## 12. Comtes et ducs, chute d'une maison (E-130)

Nouvelle partie en 867.

| Essai | Attendu |
| --- | --- |
| Chargement | Aucune ligne `oumma_goal`, `oumma_life` ou `oumma_fall` dans error.log |
| Comte musulman vassal, décision de choix d'un dessein | Cinq buts en liste, comme les décisions du jeu ; un but impossible dit pourquoi |
| Chaque but, étapes à 35, 70 et 100 | La décision demande un état réel, puis fait avancer ; une fin différente selon les choix |
| Méfiance à 70 | Le suzerain ou les voisins réagissent |
| Mourir en cours de dessein | L'héritier le reprend, jauges gardées |
| Maison d'en face, choisir la guerre | Guerre dans le même royaume, paix propre |
| Émir libre | Indépendant hors du Dar ; option absente dans le Dar |
| Dix ans de comte sans dessein | Des évènements de province, puis leurs suites |
| Tahirides en 867 | Texte propre, Yaqub nommé, dîner la veille, verdict ou exil |
| Exil, puis 50 d'esprit de corps | Le retour est possible, « La clef ouvre toujours » |
| Vassal d'une maison qui tombe | Quatre visiteurs ; prévenir, attendre ou prendre la tête |
| Yaqub joué, Nichapour prise | Scène de l'épée |
| Vue d'ensemble 100 ans | Quelques chutes, pas une avalanche ; vitesse du jeu inchangée |

## 13. Confréries, sens caché et vie de cour (0.16.0)

Nouvelle partie. Chargement : aucune ligne `oumma_sufi`, `oumma_veil`, `oumma_court`, `oumma_robe`, `oumma_ways` au journal d'erreurs.

| À faire | Attendu |
| --- | --- |
| Accueillir un maître soufi, suivre les trois temps | Fenêtre à deux jauges, visages, icône ; décisions entre les évènements |
| `event oumma_veil.0001`, écouter, prêter serment | Secret de foi visible par le joueur ; à Secret 25, banquet des officiers |
| Même récit, chasser ; laisser la toile monter à 75 | Un comté de montagne hors capitale passe au missionnaire, indépendant ; revendication gardée |
| Toile à 5 après quatre évènements | « La dernière porte », fin du récit |
| Ouvrir une maison des livres, trois voies | Poète, copiste, traducteur chrétien d'Orient à la cour ; objets dans l'inventaire |
| Offrir chaque robe ; la noire comme calife seulement | Une option à la fois, coût suivant la robe, cinq ans d'attente par personne |
| Recevoir une robe d'un voisin peu aimé | « La robe du poète-roi » |
| Fenêtre de la cour | Trois postes nouveaux, icônes et personnages animés |
| Hôpital (`event oumma_ways.0022`) | « Un poulet entier », puis la grenade |
| Vue d'ensemble sur 50 ans, sans joueur | Pas de ralentissement ; quelques récits IA, qui finissent |

## 14. Les frontières (0.16.0)

| Situation | Attendu |
| --- | --- |
| Souverain de l'est pillé par la steppe | Récit « steppe », jauges faim et mur, décisions ribats, présents et frappe ; plus de tirage au sort |
| Le khan attaque | Vraie guerre, une armée sur la carte menée par le khan, fin propre dans tous les cas, titre temporaire disparu |
| Khan vainqueur | Gouvernement de clan, islam, choix de continuer avec lui |
| 867, émir de Tarse ou de Malatya | Récit du Taurus, raids, échanges de captifs, guerre de l'empereur |
| Des Francs tiennent Jérusalem | Récit du plus fort souverain musulman voisin, sans doublon |
| Union et appel à 110 | Marche sur Jérusalem ouverte ; contingents et volontaires sur la carte |
| Jérusalem prise | Choix de la porte, puis chaire si elle a été commandée, puis le roi venu de la mer |
| Guerre du roi : évènement « Trois ans et huit mois » | La main tendue arrête la guerre par une paix blanche |
| Croisade du jeu contre un musulman | Trois évènements chez lui, un chez chaque voisin, renforts réels |
| Vue d'ensemble sur 100 ans, sans joueur | Pas de ralentissement ; l'est n'est pas toujours conquis par la steppe |

## 15. Version commune 0.16.0

| Essai | Attendu |
| --- | --- |
| Vue d'ensemble sur 50 ans | Un souverain IA ne porte qu'un récit choisi au hasard à la fois ; ceux d'un lieu ou d'une date s'y ajoutent |
| Joueur avec deux récits en cours | Ni maître soufi, ni missionnaire, ni chute de maison, ni affaires du pays ou de province ; les décisions restent offertes |
| Émir de Kairouan | Le prêcheur du récit du Mahdi, jamais le missionnaire du « Sens caché » |
| Calife qui a prêté serment en secret | « Dire le nom de l'imam » refuse, avec la raison |
| Mort d'un joueur avec deux récits | L'héritier reçoit chacun une seule fois |

## 16. Suites de la partie 867-950 (E-138)

| Situation | Attendu |
| --- | --- |
| Omeyyade devenu empereur d'Espagne, al-Andalus confié à un vassal | Le récit de Cordoue continue avec lui et passe à son héritier |
| Étendard levé puis perdu | « Ceux qui reviennent », dix ans d'attente ; au troisième échec, « Le troisième étendard » et fin du récit |
| Étendard gagné | « Une terre où poser le livre » |
| Gouverneur d'un État administratif | « Lever l'étendard » refuse, avec la raison |
| Fatimides sans joueur, 931 à 975 | Au moins une marche sur l'Égypte dans la plupart des parties |

## 17. Dons, waqfs et nominations après l’audit de la 0.16.0

| Essai | Résultat à vérifier |
| --- | --- |
| Accorder un titre civil et un gouvernorat pendant une phase donnant un effet de lutte. | Les dons ordinaires sont disponibles et l’effet de phase s’applique. Une charge du Dar est bloquée dans les deux sélecteurs avec le motif prévu et reste accessible par « Accorder une charge ». |
| Fonder un waqf, puis transférer le comté par héritage ou conquête. | Le modificateur reste dans le comté. La piété annuelle va au détenteur admissible. Le fondateur conserve son mérite personnel. Au rechargement, le registre donne le même résultat. |
| Confisquer le dernier waqf du comté et rejouer le bilan annuel. | Le bonus de piété lié au comté et les 0,2 points locaux disparaissent. L’avantage dû à un bâtiment distinct reste appliqué. |
| Doter une bibliothèque, une maison soufie ou un hôpital. | Le comté possédé reçoit au plus un waqf actif. Le récit et ses effets propres s’appliquent quand le comté était déjà doté. |
| Nommer un ministre à un siège libre, puis à un siège occupé. | Le titre, la loi et le siège correspondent au même titulaire. Un candidat que le siège refuse ne reçoit pas la trace de nomination réussie. La charge revient au calife comme vacance et la tentative ne boucle pas. |
| Donner une charge militaire à un clerc, puis essayer un clerc éligible aux Cultes. | Le premier est exclu avant transfert. Le second peut occuper les Cultes en théocratie sans tentative de loi administrative. |
| Retrouver Fars, Yazd et Koufa, puis recharger après une nomination et une succession. | La décision du moteur sur le gouvernement est conservée. Sans passage au service, aucune prime initiale ni trace « mérite actif ». Une conversion refusée n’est pas relancée à chaque appel. |
