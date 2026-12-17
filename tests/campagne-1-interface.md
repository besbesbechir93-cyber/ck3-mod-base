# Campagne de test 1 : interface et affichage

**Mod :** Le Destin de l'Oumma v0.4.4 · **Jeu :** CK3 1.21.x · **Durée estimée :** 1 h 30
**But :** vérifier que tout ce que le joueur voit s'affiche correctement (fenêtres, textes FR et EN, carte, décisions, postes, régiment, événements), sans encore juger l'équilibre.

Chaque test a un numéro. Notez pour chacun **OK**, **KO** (avec une capture) ou **Bloqué**. Renvoyez-moi le tableau de la fin et le fichier `error.log`.

---

## 0. Préparation (10 min)

| # | Action | Résultat attendu |
|---|---|---|
| 0.1 | Construire le mod (`bash build.sh`) puis l'installer (`bash install.sh`). Dans le lanceur, activer **Le Destin de l'Oumma** seul (aucun autre mod). | Le mod apparaît avec sa vignette et la version 0.4.4. |
| 0.2 | Ajouter `-debug_mode` aux options de lancement Steam (clic droit sur CK3 > Propriétés > Options de lancement). | Le jeu affiche « Debug mode » en haut à gauche. |
| 0.3 | Avant de lancer, supprimer `Documents/Paradox Interactive/Crusader Kings III/logs/error.log`. | Le fichier sera recréé propre. |
| 0.4 | Lancer le jeu jusqu'au menu principal. Ouvrir `logs/error.log` et chercher `oumma`. | **Aucune ligne** contenant `oumma`. Sinon : KO, m'envoyer le fichier. |

## 1. Règles de partie (5 min)

Nouvelle partie > départ **867** > Règles de partie > onglet **Saveur**.

| # | Vérifier | Attendu |
|---|---|---|
| 1.1 | Six règles « Le Destin de l'Oumma : … » sont présentes. | situation, luttes ibérique et perse, vitesse du cycle, invasions des steppes, Dar al-Islam par l'unité, journal de test. |
| 1.2 | Survoler chaque règle et chaque option. | Une description lisible, en français, sans clé brute (ex. `setting_oumma_…`). |
| 1.3 | Valeurs par défaut. | Activée, Fusionnées, Normale, Activées, Activée, journal **Désactivé**. |

Laisser les valeurs par défaut. Jouer **le calife abbasside à Bagdad** (rang royaume ou plus) : « Devenir Protecteur » exige le rang royaume, et un émir ne peut pas tester 3.6 et 3.7.

## 2. Fenêtre de situation (15 min)

La fenêtre a été refaite en 0.4.4 sur le modèle du cycle dynastique : en haut l'Unité de l'Oumma (barre dorée), puis la liste des fronts, puis le front choisi avec **4 onglets** : Front, Phases, Mouvements, Détails.

| # | Action | Attendu |
|---|---|---|
| 2.1 | Ouvrir la liste des situations (bouton en haut à droite / menu Situations). | « Le destin de l'Oumma » est listé, avec son icône (croissant doré sur fond vert). Les luttes ibérique et perse **n'y sont pas** (fusionnées). |
| 2.2 | Ouvrir la situation. | **La carte passe d'elle-même en couleurs des fronts.** En haut : un bandeau illustré (teinte verte, bas fondu en noir) avec l'icône du croissant, « Unité de l'Oumma » en grande police et une **barre dorée**, puis une ligne avec années unies, calife et votre Rayonnement (des chiffres, pas de `[...]`). Rien ne se chevauche. |
| 2.3 | Fermer la fenêtre de la situation. | La carte revient au mode royaumes. |
| 2.4 | Liste des fronts (zone qui défile sous l'Unité). | **7 fronts** au départ (Al-Andalus, Maghreb et Sicile, Égypte et Levant, Anatolie, Irak et Arabie, Iran, Transoxiane), parfois 1 ou 2 de plus réveillés au départ (ex. Azania). Les fronts en sommeil sont cachés. Cliquer un front : au-dessus des onglets, l'illustration de sa phase, l'icône de phase dans un cadre doré, le nom du front en grande police et « Phase : … ». Changer de front change l'illustration. |
| 2.5 | Les 4 onglets sous le front choisi. | Chaque onglet a une icône et un nom. Cliquer un onglet change le contenu, l'onglet actif est surligné. À l'ouverture, l'onglet **Front** est actif. |
| 2.6 | Onglet des participants (bas de la fenêtre). | Groupes avec icônes : Hégémon, Calife, Sultans, Émirs, Protecteurs, Communautés protégées, Byzance, Chrétiens, Envahisseurs. Votre personnage est dans le bon groupe. |
| 2.7 | Survoler un groupe. | Les modificateurs de la phase en cours s'affichent. |
| 2.8 | Carte entière, fenêtre ouverte. | Les fronts éveillés en couleurs vives, le reste du monde en **gris**. Vérifier : Sicile dans le Maghreb, Crète et Chypre en Anatolie, Irak avec l'Arabie, Transoxiane séparée de l'Iran. Capture de la carte entière. |
| 2.9 | Décision **Test : réveiller ou endormir un front** avec une capitale hors des 7 fronts (Inde, Balkans), option « Réveiller mon front ». Rouvrir la situation. | Le front apparaît dans la liste, en phase Sultans, et vous y êtes participant. « Endormir mon front » : il disparaît. |

## 2 bis. Les 4 onglets (nouveau en 0.4.4, 20 min)

Faire 2 ou 3 fois la décision **Test : bilan annuel** avant de commencer, pour que les chiffres bougent.

| # | Action | Attendu |
|---|---|---|
| 2b.1 | Onglet **Front**. | Une ligne « Stabilité … / 100 · sous la bannière … % » (**plus 0 %** au départ). Puis le titre décoré « Indicateurs du front » et 4 cartes sombres encadrées : un **bouton rond avec une icône** (Cohésion, Autorité, Prospérité, Pression), le nom et la valeur, une **barre colorée** (bleu, orange, vert, rouge) sur fond noir, et la valeur en **grand chiffre** à droite. Survoler le bouton ou la barre : ce qui fait monter ou baisser l'indicateur. |
| 2b.2 | Onglet **Front**, partie « Actions ». | Les actions de l'Oumma disponibles sur ce front, comme des boutons de décision : « Rejoindre un mouvement » et **une** action de phase (Califat « Proclamer l'obéissance », Coexistence « Ouvrir une grande foire », Fragmentation « Appeler à l'union », Sultans « Appeler au jihad », Crise « Appeler les autres fronts », Renouveau « Fonder une madrasa »). Cliquer ouvre la décision. La prendre : l'indicateur visé monte au bilan suivant. |
| 2b.3 | Onglet **Phases**. | En haut, une carte de la **phase actuelle** sur son illustration, avec un cadre doré (grande icône, nom, description avec « Avance quand : … »). Dessous, la liste des **phases suivantes** : chacune a son bouton-icône, son nom, ses points / 100 et une barre. Survoler un bouton : la règle et les catalyseurs « Conditions réunies : … ». |
| 2b.4 | Test : forcer une phase, puis revenir à l'onglet Phases. | La carte de phase actuelle change, l'action proposée dans l'onglet Front change aussi. |
| 2b.5 | Onglet **Mouvements**. | 5 lignes (Légitimistes, Émirs indépendants, Ghazis, Oulémas réformateurs, Communautés protégées), chacune avec un portrait du chef (ou une icône s'il n'y en a pas), « Chef : … » ou « Pas encore de chef », la part en % et une barre. Toutes les 5 sont visibles (faire défiler si besoin). Bouton **Rejoindre un mouvement** en bas. |
| 2b.6 | Cliquer **Rejoindre un mouvement**. | Un événement propose les mouvements ouverts. Choisir : au bilan suivant, la part du mouvement inclut votre royaume. |
| 2b.7 | Forcer la phase visée par votre mouvement (ex. Califat pour les Légitimistes). | Notification « Victoire des … » et modificateur « Victoire des … » sur votre personnage. |
| 2b.8 | Onglet **Détails**. | Le détail habituel des situations : phase en cours et ses paramètres, phases futures, catalyseurs. Survoler chaque paramètre : texte traduit, pas de `situation_parameter_…` brut. |

## 3. Décisions (20 min)

Ouvrir le menu Décisions.

| # | Action | Attendu |
|---|---|---|
| 3.1 | Groupe « Décisions de l'Oumma ». | Le groupe apparaît en gros boutons. |
| 3.2 | Pour chaque décision visible : survoler, lire coût, conditions, effets. | Textes FR complets, image présente, coûts chiffrés. Liste : Aider un autre front, Devenir Protecteur d'un front, Renoncer à la protection, Arbitrer entre musulmans, Fonder Dar al-Islam par l'unité, Reconnaître le calife, Fonder un waqf, Ouvrir le marché des mamelouks, Récompenser les mamelouks, Financer la caravane du hajj, Inviter un savant, Accorder la charte de la dhimma, Appliquer strictement la dhimma, Choisir une école juridique, Protéger les caravanes, Demander une fatwa. |
| 3.3 | Groupe « Oumma : tests » (visible car `-debug_mode`). Prendre **Test : ressources**. | Or, prestige et piété ajoutés. |
| 3.4 | **Test : +50 Rayonnement** deux fois, puis **Consulter l'état de l'Oumma**. | Votre Rayonnement affiché passe à 100 (plafond). Il apparaît aussi dans les conditions de « Aider un autre front » (« Votre Rayonnement : 100 / 25 requis »). |
| 3.5 | Prendre **Aider un autre front**. | Un événement s'ouvre avec 6 choix de front + « aucun ». Choisir l'Ibérie. Rayonnement baisse de 25. |
| 3.6 | Prendre **Devenir Protecteur d'un front**, choisir le Maghreb. | Événement de choix, puis vous apparaissez dans le groupe **Protecteurs** de la situation (onglet participants). *Point de faisabilité F6 : si vous n'y êtes pas, KO à me signaler.* |
| 3.7 | Après 3.6 seulement (la décision n'apparaît que si vous êtes Protecteur) : prendre **Renoncer à la protection**. | Vous quittez le groupe Protecteurs, et « Devenir Protecteur » réapparaît. |
| 3.8 | **Fonder un waqf**, **Inviter un savant**, **Choisir une école juridique**, **Demander une fatwa**, **Financer la caravane du hajj**, **Protéger les caravanes**. | Chaque fois : coût payé, modificateur visible sur le personnage ou le comté (survol = texte FR), savant arrivé à la cour avec ses traits. |
| 3.9 | **Ouvrir le marché des mamelouks**. | Puis voir 4.3. |

## 4. Cour, armée, modificateurs (10 min)

| # | Action | Attendu |
|---|---|---|
| 4.1 | Fenêtre de cour > Postes de cour > ajouter. | Postes **Cadi** et **Grand mufti** disponibles (rang duc ou plus, musulman). Nom, description, effets et salaire lisibles. |
| 4.2 | Nommer un cadi et un mufti. | Portrait et animation du titulaire corrects, modificateurs appliqués. |
| 4.3 | Armée > recruter des hommes d'armes. | Régiment **Mamelouks** (cavalerie lourde) disponible seulement après 3.9, prix affiché, icône présente. |
| 4.4 | Survoler chaque modificateur gagné (personnage et comté). | Nom et description FR, icône (pas de carré vide). |

## 5. Événements (15 min)

Utiliser les décisions de test pour déclencher chaque événement :

| # | Décision de test | Attendu |
|---|---|---|
| 5.1 | **Test : forcer une phase** : choisir une phase (elle s'applique au front de votre capitale ; une option met tous les fronts en Califat, une autre remet les phases historiques) | Événement « changement de phase » qui nomme votre front et la bonne phase, et la situation montre la nouvelle phase. |
| 5.2 | **Test : régler l'Unité** > « Unité 95 », puis **Test : bilan annuel** | Événement « L'Oumma unie ». Puis « Unité 50 » + bilan : « L'Oumma divisée ». Enfin « Simuler 30 ans d'Oumma unie » : la décision **Fonder Dar al-Islam par l'unité** montre ses conditions remplies sur ce point. |
| 5.3 | **Test : invasion des steppes** | Événement d'invasion avec choix. Un modificateur de dévastation apparaît sur un comté du front. |
| 5.4 | **Test : calife contesté** | Événement du calife contesté, options lisibles. |
| 5.5 | **Test : mutinerie mamelouke** (après 4.3) | Événement de mutinerie. |
| 5.6 | **Test : agitation des dhimmis** | Événement d'agitation, modificateur sur le comté. |
| 5.7 | **Test : tableau de bord** | Fenêtre avec toutes les valeurs chiffrées : Unité, calife, Rayonnement, loyauté mamelouke, stabilité des 6 fronts. |
| 5.8 | Pour chaque événement : portraits, animation, fond, texte. | Rien de vide, pas de clé brute, texte qui ne déborde pas. |

## 6. Anglais (10 min)

| # | Action | Attendu |
|---|---|---|
| 6.1 | Passer le jeu en anglais, recharger la sauvegarde. Refaire rapidement 2.2, 2.3, 3.2, 4.1 et 5.7. | Tout est en anglais, rien en français ni en clé brute. |

## 7. Fin

| # | Action | Attendu |
|---|---|---|
| 7.1 | Quitter. Ouvrir `logs/error.log`, chercher `oumma`. | Aucune ligne. Sinon : m'envoyer le fichier entier. |
| 7.2 | Sauvegarder, recharger. | La situation, les phases et votre Rayonnement sont conservés. |

---

## Tableau à me renvoyer

| Test | OK / KO / Bloqué | Remarque |
|---|---|---|
| 0.1 … 7.2 | | |

**Ce qui n'a pas encore été vérifié par moi :** rien n'a tourné en jeu. Points incertains de la 0.3.0 : 2.2 et 2.8 (la carte s'active-t-elle avec notre fenêtre ?), 2.4 (les fronts en sommeil sont-ils bien cachés ?), 2.9 (le jeu ajoute-t-il les participants d'un front réveillé, et en combien de temps ?), et la vitesse du jeu avec 45 fronts (signalez tout ralentissement à la fin de chaque année). En 0.4.4 : la nouvelle fenêtre à onglets (2.5, 2b.1 à 2b.8). Je l'ai vérifiée avec le Paradox Modding Toolkit (0 erreur, aperçu de mise en page sans chevauchement), mais l'aperçu est statique : le changement d'onglet, les barres et les portraits restent à voir en jeu.
