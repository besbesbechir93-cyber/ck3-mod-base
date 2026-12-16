# Campagne de test 1 : interface et affichage

**Mod :** Le Destin de l'Oumma v0.2.2 · **Jeu :** CK3 1.21.x · **Durée estimée :** 1 h 30
**But :** vérifier que tout ce que le joueur voit s'affiche correctement (fenêtres, textes FR et EN, carte, décisions, postes, régiment, événements), sans encore juger l'équilibre.

Chaque test a un numéro. Notez pour chacun **OK**, **KO** (avec une capture) ou **Bloqué**. Renvoyez-moi le tableau de la fin et le fichier `error.log`.

---

## 0. Préparation (10 min)

| # | Action | Résultat attendu |
|---|---|---|
| 0.1 | Construire le mod (`bash build.sh`) puis l'installer (`bash install.sh`). Dans le lanceur, activer **Le Destin de l'Oumma** seul (aucun autre mod). | Le mod apparaît avec sa vignette et la version 0.2.2. |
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

| # | Action | Attendu |
|---|---|---|
| 2.1 | Ouvrir la liste des situations (bouton en haut à droite / menu Situations). | « Le destin de l'Oumma » est listé. Les luttes ibérique et perse **n'y sont pas** (fusionnées). |
| 2.2 | Ouvrir la situation. | Titre, icône de phase et description en français. Pas de texte rouge ni de clé brute. |
| 2.3 | Décisions > **Consulter l'état de l'Oumma**. | Une fenêtre affiche des **chiffres** pour Unité, années unies, légitimité du calife, votre Rayonnement et la stabilité des 6 fronts (pas de `[...]`). |
| 2.4 | Onglet des sous-régions. | 6 fronts : Ibérie, Maghreb, Égypte et Levant, Anatolie et Caucase, Irak et Arabie, Iran, chacun avec sa phase. En 867 attendu : Irak et Levant plutôt en Califat ou Fragmentation selon la stabilité. |
| 2.5 | Survoler chaque phase et ses paramètres. | Nom et description de la phase, et une ligne par paramètre (`situation_parameter_…` traduit). |
| 2.6 | Onglet des participants. | Groupes : Hégémon, Calife, Sultans, Émirs, Protecteurs, Communautés protégées, Byzance, Chrétiens, Envahisseurs. Votre personnage est dans le bon groupe. |
| 2.7 | Survoler un groupe. | Les modificateurs de la phase en cours s'affichent (politique, foi, guerre, terres). |
| 2.8 | Fenêtre de la situation ouverte : la carte doit colorer les 6 fronts (orange, jaune, vert, violet, rouge, bleu). Si rien ne change, essayer le bouton de mode carte de la situation. | Les 6 fronts colorés. **Vérifier les frontières** : Sicile et Calabre dans le Maghreb, Géorgie/Arménie/Shirvan en Anatolie, Yémen en Irak et Arabie. Capture d'écran de la carte entière. |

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

**Ce qui n'a pas encore été vérifié par moi :** rien n'a tourné en jeu. Les points les plus incertains sont 2.3 (affichage des valeurs dans la description), 2.8 (frontières), 3.6 (groupe Protecteurs) et 4.1 (postes de cour).
