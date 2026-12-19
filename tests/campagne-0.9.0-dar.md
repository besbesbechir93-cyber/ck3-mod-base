# Campagnes de la 0.9.0 corrigée

Utiliser CK3 Florin 1.21.2, build Titus 37d06096, avec le mod seul dans un playset de test. Vérifier le commit indiqué dans BUILD_INFO.txt. Activer `-debug_mode` pour voir les décisions du banc et accéder à la console d'observation. Conserver une sauvegarde distincte pour chaque scénario.

## Dar en partie manuelle

Nouvelle partie 867. Activer « Accords négociés », « Journal de test » et « Préparation des tests du Dar ». Choisir un empereur musulman indépendant, adulte et en paix. Le titulaire abbasside d'Arabie est le point de départ proposé. Dans **Décisions > Oumma : tests**, les quatre décisions suivantes s'adressent au joueur humain.

| Décision | Préparation | Vérification |
|---|---|---|
| Préparer la fondation du Dar | Ouvre le projet et enregistre des soutiens indépendants disponibles. Si trois soutiens sont acquis, accorde les ressources et dispense le joueur de l'appui, de la couverture et de la capacité du front pendant un an. | Cliquer la vraie décision « Fonder le Dar al-Islam ». Vérifier le titre, le prix, les membres et la conservation de la foi et des titres religieux. Vérifier séparément les conditions naturelles sans le banc. |
| Déclencher la succession du Dar | Après une sauvegarde, fait mourir le personnage joué si l'héritier principal est l'héritier du joueur et musulman. | Vérifier la transmission du titre et les engagements suspendus. Réinviter un membre par l'interaction normale et tester une sauvegarde/reprise. |
| Préparer la dissolution du Dar | Avec moins de deux membres actifs, avance la tension à deux ans. | Laisser le jeu exécuter le 1er janvier suivant, vérifier la destruction, les engagements nettoyés et la refondation. |
| Détruire le titre du Dar | Demande au moteur de détruire le titre sans tuer le joueur. Un autre titre impérial est requis. | Vérifier immédiatement le nettoyage avec des membres actifs. Tester séparément un vrai héritier invalide pour D07b. |

Les aides tracent `OUMMA_QA|` dans debug.log. Elles restent désactivées dans les campagnes observateur. Conserver séparément la sauvegarde avant succession, les cas de dissolution et de destruction, et les journaux de chaque partie.

## Observateur

Créer deux parties 867 jusqu'au premier relevé annuel de 967 au minimum. Garder les mêmes DLC, jeu, mod, départ et règles, à l'exception des Accords. Journal de test activé et préparation du Dar désactivée dans les deux parties. La première utilise Accords négociés. La seconde utilise Décisions historiques.

Dans chaque partie, entrer `observe` dans la console, laisser tourner, quitter proprement puis copier debug.log et error.log avant la relance. Avec Accords, le rapport doit contenir un relevé L06 pour chaque année. En mode historique, ces relevés restent absents. Voir [le guide observateur](campagne-2-observateur.md) et le classeur du kit QA pour les résultats à renseigner.
