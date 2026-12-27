# Validation de la 0.9.0 : ordre de passage

> **0.10.0 :** la règle « Accords négociés » n'existe plus, ce mode est le jeu normal. Une seule campagne d'équilibre reste à jouer. Les étapes sur les fronts et leur protecteur sont remplacées par le cycle unique (`docs/dev/CYCLE_CONCEPTION.md`).

Base vérifiée : `7d8b7219c` (réformes et Administration califale), Florin 1.21.2. Rien de ce qui suit n'a encore été joué sur ce commit. Les vérifications détaillées des réformes, des cartes et du panneau sont dans [campagne-grand-dar.md](campagne-grand-dar.md).

## Installation

1. Fermer CK3 et le lanceur.
2. Installer la révision à valider. `BUILD_INFO.txt`, dans le dossier du mod, doit indiquer son commit. `Sync_Oumma.cmd` installe `master` : il ne convient que si cette révision y est fusionnée.
3. Playset avec ce mod seul, option de lancement `-debug_mode`.
4. Mettre de côté `debug.log` et `error.log` après chaque partie (les traces `OUMMA` sont dans les deux : elles passent par `error_log` depuis E-049) : CK3 les efface au lancement suivant.

## A. Clics à la main

Nouvelle partie 867, calife abbasside. Règles : Accords négociés, Journal de test et Préparation des tests du Dar activés, initiative d'observation renforcée désactivée. Garder une sauvegarde avant chaque étape marquée ◆.

| # | Clic | Attendu |
|---|---|---|
| 1 | Ouvrir la fenêtre de l'Oumma, survoler Civilisation, Besoins et Réseaux | Textes complets, aucune clé brute |
| 2 | Décisions, « Préparer la fondation du Dar » | Trois soutiens ou un message disant qu'il en manque |
| 3 ◆ | Décisions, « Fonder le Dar al-Islam » | Titre reçu, prix payé une fois, foi et titres religieux inchangés |
| 4 ◆ | « Déclencher la succession du Dar » | Titre transmis, confirmation des garanties proposée le lendemain |
| 5 | Confirmer pour 150 prestige, puis reprendre la sauvegarde et différer | Un seul paiement. La décision de confirmation reste disponible si on diffère |
| 6 ◆ | « Préparer la dissolution du Dar », puis passer le 1er janvier | Titre détruit, engagements nettoyés |
| 7 | Refonder le Dar | Titre recréé, anciennes chartes non réutilisées |
| 8 ◆ | « Détruire le titre du Dar » (autre titre impérial requis) | Nettoyage immédiat |
| 9 ◆ | Sur un voisin indépendant du socle, proposer l'entrée négociée | S'il accepte, 150 or payés une fois, il devient vassal et garde ses titres. S'il refuse, rien n'est dépensé |
| 10 | Même offre, option califale | 150 piété payés une fois, vassalité réelle |
| 11 | Sauvegarder avec une offre en attente, recharger, répondre | Offre conservée, ou annulée sans coût si elle n'est plus valide |

Jouer l'étape 6 avant l'étape 9 : une entrée acceptée constitue un royaume, et la dissolution par manque de membres ne s'applique alors plus. Elle demande aussi moins de deux membres actifs et la fin du délai de grâce de deux ans après une succession : repartir pour cela de la sauvegarde prise à l'étape 4.

## B. Campagne observateur 1 : mécaniques

867 à 967. Activer Accords négociés, Journal de test, Test observateur des interactions et **Scénario observateur du Grand Dar**. Laisser la préparation des tests du Dar désactivée. Console `observe`, vitesse 5.

Sans scénario, l'IA n'atteindrait presque jamais les réformes : la proclamation demande 435 comtés, et les quatre votes en dépendent. Le scénario force donc ces situations :

| Vers l'année | Étape forcée |
|---|---|
| 868 à 872 | Fondation par le plus puissant empereur musulman |
| 873, 874, 875 | Entrée négociée, entrée califale, conquête d'un comté |
| 876 à 910 | Socle complet, paix et gouvernement administratif |
| 914 | Mort de l'hégémon |
| 921, puis 923 à 927 | Un vassal quitte le socle, puis le socle est rétabli |
| 936, puis 939 à 943 | Destruction du titre, puis refondation |

La proclamation, les votes, les nominations et les réformes restent des choix de l'IA. Le parcours dynastique vient des héritages réels.

```
python3 tools/test/analyze_observer_log.py debug.log --accords on --campagne mecaniques --md rapport-mecaniques.md
```

Le rapport donne une ligne par étape du scénario et par mécanique. Ce qui n'est pas arrivé sort en « non couvert ». Les cibles d'équilibre deviennent des avertissements, car la partie est forcée.

Le premier essai (867 à 902, 2026-12-22) a passé les étapes jusqu'au gouvernement administratif et la proclamation. Le mandat des Localités a demandé neuf ans de votes, la séparation est venue en 898. Refaire un essai court après toute correction et vérifier `OUMMA_QA|timeline=` dans `debug.log`, ainsi que `error.log`, avant de laisser courir les cent ans.

L'essai jusqu'en 880 ne juge ni les charges ni les réformes : leur fenêtre va de 876 à 910 environ. Dans la partie longue, regarder aussi :

- `caliphal_military_commander_appointed` : des nominations répétées chaque année pour le même ressort signalent un commandant renvoyé puis renommé (E-037) ;
- `OUMMA_QA|vassal_limit=exceeded` : une ligne par an où l'hégémon dépasse sa limite de vassaux, car les officiers deviennent ses vassaux directs ;
- l'absence de dissolution ne prouve pas la stabilité du Dar : une fois un royaume constitué, la tension ne le dissout plus (E-035).

## C. Campagne observateur 2 : équilibre

Deux parties 867 à 967 avec les mêmes DLC et réglages, test observateur, scénario et préparation du Dar désactivés, Journal de test activé. Seule la règle des accords change.

```
python3 tools/test/analyze_observer_log.py debug-accords.log --accords on --campagne equilibre --md rapport-accords.md
python3 tools/test/analyze_observer_log.py debug-historique.log --accords off --campagne equilibre --md rapport-historique.md
```

L'analyse échoue si l'initiative renforcée ou le scénario était actif ou si une année manque. Pendant un essai de la 0.8.6, le journal s'était arrêté après 32 ans : contrôler que `debug.log` grossit encore vers 900.
