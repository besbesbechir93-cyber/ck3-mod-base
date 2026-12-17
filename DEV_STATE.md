# Le Destin de l’Oumma 0.5.4

Version de test pour Florin 1.21.2, issue du commit 8a864699a3f27f9f78b2ab85d9dace270b720bbf. Essais CK3 et Tiger en attente.

## Le dīwān de l’Oumma

La version 0.5.4 conserve les calculs, la sélection de phase et le fonctionnement des mouvements. Les quatre arcades du front et le sceau de phase utilisent des motifs originaux. Les symboles d’indicateur sont centrés au pied des jauges. Le bandeau de phase reste visible en mode réduit. Voir [les références et les choix graphiques](tests/identite-visuelle-0.5.4.md).

CK3 Elements dénombre 1 573 entrées et 3 743 liens. Les 31 références non résolues par l’index du mod sont identiques à celles de la 0.5.3. CWTools sert de référence de syntaxe. Le serveur CWTools et Tiger n’ont pas été exécutés.

## Interface 0.5.3

- Le même symbole identifie chaque indicateur dans le front, les seuils de phase et les effets pondérés des mouvements. Colonnes verticales élargies et niveaux de compétence espacés.
- Les six phases distinguent la valeur observée, le seuil, son résultat et les conditions particulières. Deux exemples chiffrés par phase accompagnent les trois ensembles d’effets natifs. Une coche concerne uniquement son seuil.
- Les cinq mouvements conservent leurs bannières. Les devises sont des créations narratives. Les explications et les coefficients restent dans les infobulles.
- Les 36 catalyseurs ont des noms courts illustrés. Les points et les occurrences sont séparés. Une marque dorée signale une cause déjà enregistrée.
- La chronique présente le blason du front, le début de la période, les faits datés et leurs phases de destination avant les huit transitions. Les mesures de la partie et les règles de progression restent inchangées.

## Socle de la 0.5.2

- Cinq bannières de mouvement. La sélection est locale à la fenêtre. Les légitimistes sont sélectionnés à l’ouverture et au changement de front. L’allégeance est une action distincte. Les contrôles du Cycle dynastique servent de modèle, avec les données propres aux mouvements de l’Oumma.
- Quatre colonnes verticales graduées de 0 à 100. Les niveaux des cinq compétences correspondent aux seuils 0, 4, 8, 12 et 16 de SKILL_LEVELS_VALUES pour la plage utile du mod. Une discipline sans contributeur reste sans classement. L’infobulle de chaque indicateur distingue sa variation, sa cible, ses facteurs et les seuils de phase.
- Deux sceaux indiquent la confirmation du bilan, de 0 à 2. Le premier bilan exploitable présente l’orientation candidate. Le second concordant la confirme. L’infobulle montre séparément l’état en vigueur en cas de changement. Aucun ajustement des poids, des seuils ou des sauvegardes.
- Les valeurs régionales des conditions de phase sont lues dans des textes directement liés aux widgets. Le contrôle check_review.py couvre ce cas.

- Les quatre indicateurs sont lissés selon les vitesses précédentes. Les cinq compétences influencent leurs cibles à hauteur de dix points au maximum. Diplomatie et érudition agissent sur la cohésion, diplomatie, intrigue et martialité sur l’autorité, intendance et érudition sur la prospérité. La martialité et la diplomatie réduisent la pression.
- Le front est celui de la capitale pour les seigneurs et de l’employeur pour ses agents sans terre. Les groupes pèsent 30, 35, 20 et 15. Les charges absentes sont exclues et les petites populations sont ramenées vers 12. Les officiers sont agrégés par cour. Le premier bilan crée les données. Deux bilans concordants confirment une orientation.
- Variantes régionales de guerre sainte gagnée et de guerre civile. Une seule variante par déclenchement. Les autres attributions et le seuil de 100 points restent inchangés. La fréquence des causes indépendantes de la v0.4.11 est conservée.
- Cinq fiches de mouvements. Les portraits supplémentaires montrent jusqu’à trois membres locaux autres que le chef, sans classement de prestige. Les coefficients à plein soutien restent en infobulle. Le bouton d’adhésion vérifie le front de la capitale.
- Les huit derniers changements de phase sont enregistrés par sous-région avec année, départ et arrivée. Aucun passé reconstitué. Les entrées initiales et les réveils sont exclus de la chronique. Les effets indirects de justice et de tyrannie ne reçoivent pas de coefficient supplémentaire.
- 1 139 clés par langue. Révision ciblée des scènes, mouvements, transitions et textes affichés. Les textes de la 0.4.11 hors de ces parcours n’ont pas tous été réécrits.

## Régénération

Depuis la racine, avec Python 3, remplacer le chemin du dossier game dans ces commandes. Les trois DDS originaux sont fournis. Pour les redessiner uniquement, exécuter `python tools/gen/gen_diwan.py` avec Pillow 13.0.0.

```sh
python tools/gen/gen_movements.py
python tools/gen/gen_situation.py --game-art "/chemin/vers/Crusader Kings III/game"
python tools/gen/gen_loc.py
python tools/gen/gen_tests.py
python tools/check/check_oumma_gui.py "/chemin/vers/Crusader Kings III/game"
python tools/check/check_oumma_society.py
python tools/check/check_panels.py "/chemin/vers/Crusader Kings III/game"
python tools/check/check_diwan.py
python tools/check/check_review.py
python tools/check/check_visuals.py "/chemin/vers/Crusader Kings III/game"
```

Sans `--game-art`, le générateur emploie les scènes communes. Avec ce paramètre il retient les trois variantes illustrées présentes sur la machine cible. Les DDS de CK3 ne sont pas distribués. Le générateur de mouvements appelle celui des institutions. Les fichiers de gabarit restent dans `tools/gen/oumma_gui`.

## Résultats

- Régénération identique des 40 fichiers internes et contrôle de l’archive, avec son descripteur externe.
- Contrôle du dépôt avec les sources locales 1.21.2 et les exports 1.21.0. Zéro erreur, deux avertissements sur saved_scopes et `monthly_learning_lifestyle_xp_gain_mult`, confirmés dans le script Vanilla. Les contrôles structurels des six profils ne signalent aucune erreur. Le validateur interne conserve des diagnostics sur les arguments, les portées dynamiques et les références hors du mod. Les deux événements externes `middle_east_decisions.1100` et `.1101` sont présents dans les fichiers du jeu.
- Moteur de mise en page du Paradox Modding Toolkit, 308 cas dont les cinq sélections de mouvement et les six phases sur les cinq vues, les deux états de sélection et les modes normal et compact. Hauteurs logiques de 720, 768, 900, 1080 et 1440, plus 576 uniquement en compact. Les éléments de liste et conditions sont simulés. Le lecteur DDS de Paradox Modding Tool vérifie les en-têtes des 57 références explicites examinées. La simulation des listes emploie cinq éléments fictifs. Les ensembles d’effets réels sont au nombre de trois.
- Modèle synthétique, 45 régions × 50 bilans × 3 vitesses. Les 6 750 bilans contrôlent les bornes et les cas limites. Il ne mesure ni les performances ni les durées de règne des phases dans le jeu.

Voir [le protocole des essais en jeu](tests/validation-0.5.md).


## Références

La fenêtre Vanilla locale correspond au blob GitHub aa5cc64e. Le moteur de mise en page d24b391f et le lecteur DDS dcc2a03f sont exécutés localement avec adaptation des imports. La configuration CWTools interface.cwt dfcc4f40 sert de référence, sans exécution de son serveur. L’indexeur Elements efa03a49 produit 1 570 nœuds et 3 696 liens. Les 31 références non résolues par cet index sont retrouvées dans les événements et les gouvernements. Ses 1 139 doublons correspondent aux paires de langues et les 65 ressources signalées sont présentes. Les cinq profils de validation sont partiels. Voir les limites et les cas à reproduire dans [KNOWN_ERRORS.md](KNOWN_ERRORS.md).

Le modèle du Cycle dynastique dans window_tgp_dynastic_cycle.gui correspond au blob f7e8fd40 du dépôt Vanilla. Les proportions verticales reprennent vertical_progressbars.gui avec FixedPointToInt et Subtract_int32. Les cadres des cinq compétences suivent interaction_transfer_vassal.gui. Le moteur de mise en page simule les conditions de visibilité et ne calcule pas les expressions dynamiques de CK3. Les colonnes et les infobulles restent à examiner en jeu.

Le module oumma_visuals.py centralise les références aux textures, les symboles intégrés au texte et les seuils. Le contrôle check_visuals.py compare les 20 symboles intégrés aux définitions du jeu et vérifie leur présence dans les deux langues, les 36 causes, les conditions, les contributions et les emplacements de la chronique. Les simulations utilisent des listes fictives et ne prouvent ni les infobulles ni le rendu en jeu.
