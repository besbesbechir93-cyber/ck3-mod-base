# Grand bimaristan et charte du waqf

## Parcours

Dans **Grands projets**, un souverain musulman peut choisir un chef-lieu de son domaine avec une taille de province de 4, un quartier des waqfs de niveau II et un bimaristan II. La planification coûte 100 pièces d’or. La contribution obligatoire coûte 150 pièces et lance un chantier de 540 jours avant les ajustements du moteur.

Deux vassaux adultes favorables et capables de payer peuvent présenter des offres distinctes. L’administrateur est choisi selon son intendance, le garant de la salle publique selon son érudition. Le souverain peut signer une offre ou garder le financement à sa charge dans l’interface native. L’offre retenue utilise le paiement natif par le mécène. Une contribution non financée ne crée aucun droit.

L’achèvement passe le bimaristan au niveau III et enregistre le waqf du comté. Une dotation déjà active conserve son crédit et son compteur. Le mécène et les clauses sont copiés du projet au comté au moment de l’ouverture. L’administration donne un service au mécène, tandis que la salle publique donne un avantage local d’opinion populaire.

L’héritier du comté reçoit la contestation. Le mécène ou son chef de maison réclame l’application de la charte. Selon la clause, l’héritier peut confirmer l’administration ou payer le maintien de la salle. Il peut aussi racheter les droits pour 100 pièces, ou confisquer la dotation avec un coût en piété et en soutien des oulémas. Le rachat garde le waqf actif. La confiscation retire la dotation et ses droits, en conservant le bâtiment. La décision de confiscation préexistante emprunte la même voie de retrait.

## États et sources

- Chantier et contribution appartiennent au Grand Projet. Le moteur gère l’annulation et l’invalidation. Une perte du projet avant l’ouverture ne crédite aucune fondation.
- Le droit de la maison et la salle publique appartiennent au comté. Le crédit personnel utilise le registre des waqfs existant.
- L’entrée de succession utilise `on_title_gain_inheritance`, avec vérification du détenteur au moment de présenter la contestation.
- Sources Vanilla Florin installées pour l’implémentation. `_great_project_types.info`, `00_republic_projects.txt` pour le modèle de l’hôpital et de ses contributions, `events/test_events/debug.txt` pour le financement scripté et `title_on_actions.txt` pour le transfert par héritage.
- La limite à un chantier planifié, le budget et les conditions de richesse de l’IA visent une première tranche. L’équilibrage sur campagne longue reste à mesurer.

## Repères pour les essais

- La province de niveau insuffisant doit être écartée par les conditions du chantier. Le menu d’un bâtiment doit rediriger l’agrandissement de niveau III vers **Grands projets**.
- Le mécène doit payer la contribution et le chantier doit passer en construction. Tester les deux clauses.
- Vérifier l’achèvement après le délai normal, le bâtiment de niveau III, le waqf du comté et l’effet de la salle publique.
- Après une succession réelle, relever la contestation et ses conséquences sur la charte, le comté et la relation avec le mécène.
- Après annulation, laisser passer une mise à jour du moteur, puis vérifier l’absence de projet, de nouveau niveau et de droits enregistrés. Rejouer la fondation et la confiscation ordinaires.