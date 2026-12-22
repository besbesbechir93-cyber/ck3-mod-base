# Validation de la 0.9.0 : ordre de passage

Base vérifiée : `master@94ecf4c5c`, Florin 1.21.2. Rien de ce qui suit n'a encore été joué sur ce commit.

## Installation

1. Fermer CK3 et le lanceur.
2. Lancer `tools/install/windows/Sync_Oumma.cmd`. Le rapport doit indiquer `COMMIT=` avec le commit de `master` à valider.
3. Playset avec ce mod seul, option de lancement `-debug_mode`.
4. Mettre de côté `debug.log` et `error.log` après chaque partie : CK3 les efface au lancement suivant.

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

867 à 967. Accords négociés, Journal de test et initiative d'observation renforcée activés, préparation du Dar désactivée. Console `observe`, vitesse 5.

```
python3 tools/test/analyze_observer_log.py debug.log --accords on --campagne mecaniques --md rapport-mecaniques.md
```

Le rapport donne une ligne de couverture par mécanique : parcours négocié, califal, dynastique et militaire, succession, chartes, proclamation, perte et rétablissement du socle, refondation. Ce que l'IA n'a pas atteint sort en « non couvert ». Les cibles d'équilibre deviennent de simples avertissements, car l'initiative de l'IA est faussée.

Limite connue : la proclamation demande les 421 comtés du socle pendant deux bilans. Une IA a peu de chances d'y arriver en cent ans, et le banc de test ne sait pas encore préparer cette situation.

## C. Campagne observateur 2 : équilibre

Deux parties 867 à 967 avec les mêmes DLC et réglages, initiative renforcée et préparation du Dar désactivées, Journal de test activé. Seule la règle des accords change.

```
python3 tools/test/analyze_observer_log.py debug-accords.log --accords on --campagne equilibre --md rapport-accords.md
python3 tools/test/analyze_observer_log.py debug-historique.log --accords off --campagne equilibre --md rapport-historique.md
```

L'analyse échoue si l'initiative renforcée était active ou si une année manque. Pendant un essai de la 0.8.6, le journal s'était arrêté après 32 ans : contrôler que `debug.log` grossit encore vers 900.
