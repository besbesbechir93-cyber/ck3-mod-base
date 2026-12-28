# Plan de consolidation 0.16.0

Base 3d8d8197. Source CK3 Florin 1.21.2 et exports moteur. Utiliser CK3 Vanilla Dev Skills pour les dépendances et Paradox AI Modding Skills pour le workflow de script et la preuve. Aucun lancement de CK3 ni installation avant accord.

| Ordre | Lot à réaliser | Critère de réception |
|---|---|---|
| 1 | Routes et marché | Fermer une ancienne charte bloquée, garder route et relais, rouvrir un projet, éviter qu’une ancienne audience encaisse des frais. |
| 2 | Armées du Dar | Distinguer le contingent de maison et les hommes d’armes attachés au titre par le moteur. Faire contribuer les recrues formées à la réserve de leur maison. |
| 3 | Charges et carrières | Réintroduire le cadi territorial dans les audiences de son ressort. Vérifier que la fonction et le ressort sont valides au moment de décider. |
| 4 | Intégration | Relire la chaîne de migration, la compatibilité du build, les textes des deux langues et les scénarios adverses. Préparer une même révision pour les essais et la campagne IA. |

Les lois des cultures ont encore besoin de droits provinciaux concrets. Le plan les garde séparées de la dhimma. Les critères régionaux de nomination constituent une décision de conception distincte des correctifs de garde et de commerce.

## Implémentation du plan

- Commerce : le détenteur révoque la charte de son titre principal. Les recettes et le marqueur juridique de la route sont retirés. Le niveau de chaussée, les bâtiments et les relais sont conservés. Un dossier caduc ne peut libérer une autre charte. Le marché revalide son trajet au paiement.
- Mamelouks : la loi de garde permanente permet au gouvernement administratif d’acheter des mamelouks depuis la réserve native d’hommes d’armes du titre principal. Le recrutement personnel existant des gouvernements sans réserve de titre reste disponible. Les régiments personnels précédemment recrutés gardent leur propriétaire. La garde de maison compte les recrues qui lui ont été affectées au début de leur formation, et passe d’un à deux puis trois groupes à trois et six diplômés.
- Justice : une plainte peut être attribuée au cadi territorial valide du duché, du royaume ou de l’empire, dans cet ordre. L’option coûte 35 pièces d’or et applique le même jugement que le cadi de cour. Un siège hors ressort ou vacant ne suffit pas.
- Cultures : la reconnaissance des coutumes favorise les candidats de la culture du chef-lieu du ressort. La primauté de la cour favorise les candidats de la culture du calife. Le bonus de huit points joue dans le classement natif des candidats admissibles. Les critères de mérite, de diplôme et de nomination manuelle restent en vigueur.

## Réception en jeu après accord

1. Perdre un tronçon, révoquer la charte, contrôler les recettes et la conservation de la chaussée, puis terminer un nouveau chantier.
2. Recruter dans le panneau de l’armée du titre d’un souverain administratif. Vérifier que le régiment est bien possédé par le titre et le suit lors d’un changement de dynastie. Vérifier séparément garde familiale, trois et six diplômés, puis garde privée existante.
3. Provoquer une plainte. Faire comparaître un juge territorial, puis le relever ou céder le comté avant de choisir l’option. Contrôler le coût, le contrôle, les troubles et le refus hors ressort.
4. Comparer le classement de deux candidats admissibles de cultures différentes selon les trois lois. Vérifier l’éligibilité en parallèle.
5. Rejouer les anciennes sauvegardes et la campagne IA avec le build exact. Les résultats des anciens builds ne valident pas la branche cumulée.
