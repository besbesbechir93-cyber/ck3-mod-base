# Le Destin de l’Oumma 0.4.11

La fenêtre de situation dérive de la version 0.4.10 du commit 762d095bf7e828c3cca9cf5e730e7ca5e2f001d6. Les 36 fichiers de départ du mod correspondent à cet arbre. La cible de contrôle est CK3 Florin 1.21.2. Le chargement en jeu reste à vérifier.

## Modifications

Le bandeau d’unité reprend le motif régional du jeu. Le front choisi conserve sa scène et son blason. La rangée des phases montre les points de chaque issue. Cliquer sur une issue ouvre l’onglet Phase pour comparer ses effets avec ceux de la phase en cours. Un second clic désélectionne l’issue.

Les quatre indicateurs occupent deux lignes. Chaque mouvement présente son soutien, son chef et son objectif. Les décisions, le changement de mouvement et la mise en évidence de la carte utilisent les scripts existants. Aucun fichier de règles, de personnage, de sauvegarde ou de texture ne change.

## Reproduction

Modifier les gabarits de `tools/gen/oumma_gui/`, les tables de `tools/gen/movements.py` et les traductions de `tools/gen/gen_loc.py`. Depuis la racine du dépôt, exécuter les trois commandes suivantes. Le dernier argument est le dossier game de CK3 et peut être omis pour un contrôle sans les ressources locales.

```sh
python tools/gen/gen_movements.py
python tools/gen/gen_loc.py
python tools/check/check_oumma_gui.py "/chemin/vers/Crusader Kings III/game"
```

## Contrôles statiques

- La régénération reproduit les textes et la fenêtre. Les sept fichiers de mécanique produits par le générateur restent identiques après normalisation des fins de ligne.
- 832 clés par langue. Les 45 noms de front tiennent sur deux lignes dans chaque langue avec Gitan Regular à 13 px selon les métriques locales.
- Le parseur et le moteur de mise en page de Paradox Modding Toolkit 81e6b069 ont été exécutés sous Node avec les dépendances GUI nécessaires et les définitions Vanilla locales. Les essais utilisent trois puis cinq éléments simulés. Les chemins d’import ont été adaptés et le libellé de diagnostic du jeu a été fixé à CK3. Le parseur ne relève aucune erreur structurelle.
- Paradox Modding Tool 8eab5204 a fourni DdsHeader.cs. Les 42 chemins DDS explicites de la fenêtre et de la situation possèdent un en-tête lisible et des dimensions positives. Les ressources restent dans le jeu et dans le mod.
- CWTools 27db56f9 a servi à contrôler les valeurs d’ancrage et les politiques de mise en page. Le graphe CK3 Elements 2ee968f8 ne signale aucune référence non résolue dans la fenêtre. Les traductions homologues sont comptées comme doublons par cet indexeur. Les références globales non indexées ne constituent pas une validation moteur.

| Hauteur logique | Zone des onglets en 0.4.10 | Zone en 0.4.11 |
| --- | ---: | ---: |
| 720 | 100 | 137 |
| 768 | 100 | 185 |
| 900 | 224 | 317 |
| 1080 | 404 | 497 |
| 1440 | 764 | 857 |

Les mesures sont des estimations du Toolkit à échelle unitaire. Les contrôles complémentaires du dépôt avec les exports moteur 1.21.0 et les scripts du jeu 1.21.2 donnent zéro erreur et un avertissement sur `monthly_learning_lifestyle_xp_gain_mult`. Ce modificateur préexistant figure aussi dans `common/court_positions/types/00_court_positions.txt` du jeu à la ligne 2250. L’audit de géométrie signale les mêmes 31 alertes conditionnelles ou approximatives sur six scénarios avant et après la refonte. Elles concernent la fenêtre secondaire des participants et le cadre Vanilla. Les contextes multiples et les deux actions au clic restent à contrôler dans le moteur. Tiger et CK3 n’ont pas été exécutés.

## Prochain contrôle en jeu

1. À 1280 × 720 puis 1920 × 1080, vérifier le défilement, les noms, la sélection des blasons et la fenêtre des participants.
2. Comparer deux phases possibles, désélectionner la seconde et changer de front. Vérifier le titre, les points, les effets et la fermeture.
3. Tester les mouvements avec et sans chef, les infobulles, la décision du front et le retour au mode de carte précédent prévu par le mod.
4. Contrôler les journaux GUI et les traductions françaises et anglaises sur une session neuve.
