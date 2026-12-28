# Grand Projet des routes caravanières

## Parcours

Un suzerain musulman de rang ducal ou supérieur choisit dans **Grands projets** le chef-lieu d’un comté marchand de son royaume. Un tracé terrestre Vanilla doit relier ce point à un autre chef-lieu marchand. Si deux itinéraires admissibles existent, un événement permet de choisir entre les deux destinations avant le financement.

La planification coûte 150 pièces et les travaux en demandent 250, prélevées sur le trésor ou en or selon le système natif. Le suzerain et les vassaux directs qui tiennent une extrémité peuvent prendre en charge la contribution. Le chantier prend 720 jours de base. L’Intendant ou le Sahib des Travaux réduit ce délai de 15 % à partir de 12 en intendance. Lorsque le Sahib est en poste, il dirige le chantier.

À l’achèvement, le segment Vanilla passe au moins au niveau II et chaque marché reçoit un relais. Une case libre dans un quartier du souk peut recevoir le caravansérail existant du mod. Le suzerain reçoit ensuite l’événement d’ouverture. Le Maréchal ou, lorsqu’il est en poste, l’Amir al-Juyush peut affecter une patrouille au chef-lieu de départ. La patrouille donne accès à un revenu annuel de base de 40, ajusté par le multiplicateur commercial existant.

## État et limites du premier lot

- Le Grand Projet conserve le choix provisoire de l’itinéraire. L’annulation et l’invalidation utilisent le cycle natif. Le projet perd sa validité si son suzerain ou son marché d’origine change de maîtrise, ou si une partie du tracé sort du royaume.
- La charte achevée appartient au titre du suzerain qui l’a financée. Le comté de départ conserve le tracé et le marché de destination. La promotion du suzerain ne déplace pas la charte tant qu’il détient le titre d’origine.
- La chaussée et les relais restent sur la carte. La recette de patrouille exige le titre de la charte, les deux marchés et la totalité de la route dans le royaume courant. Une route dont un tronçon est perdu cesse de rapporter à son ancien suzerain. Une succession qui conserve le titre et le trajet permet de réaffecter la patrouille.
- Une route patrouillée utilise le canal du revenu commercial du mod et ne le cumule pas avec le bonus de l’ancienne décision. Les anciens modificateurs peuvent arriver à échéance normalement. Dans la phase commerciale, l’essor ponctuel est attribué au chef-lieu patrouillé.
- Le projet utilise un tracé terrestre existant. La situation Route de la Soie et les échanges marchands natifs gardent leurs propres règles. Cette tranche possède sa propre recette de patrouille et emploie les effets Vanilla de niveau de route.

## Vérification à faire après accord

1. Dans un profil isolé Florin 1.21.2, préparer deux marchés sur un tracé terrestre Vanilla. Les routes Bagdad–Koufa et Le Caire–Damiette donnent des points de départ. Vérifier la présence du chantier et l’absence de ciblage maritime.
2. Proposer deux destinations si l’origine les dessert. Sélectionner la seconde, financer les travaux et vérifier que le tracé retenu, son niveau et les deux relais correspondent au choix affiché.
3. Annuler un autre chantier et vérifier l’absence de charte et de relais. Répéter avec la perte d’un tronçon en cours de construction.
4. Après l’ouverture, affecter le Maréchal, puis l’Amir, au premier marché. Vérifier le revenu annuel, le changement de chef-lieu d’essor et l’absence de double recette avec l’ancien modificateur.
5. Sauvegarder et recharger avant l’ouverture, puis avec une charte achevée. Rejouer l’héritage du titre, la perte d’un tronçon et la récupération du même tracé.
6. Dans le même profil, vérifier à la souris la loi mamelouke dans les lois du royaume et la tâche **Former les mamelouks** dans les deux sièges. Reporter l’installation du build jusqu’à l’accord du joueur.

Sources locales. Schéma des Grands Projets et parcours républicain, projets du ministère, types et modificateurs routiers Florin, application d’un modificateur de route dans `10_dlc_tgp_silk_road_scripted_effects.txt` et tâches de comté Vanilla. `set_road_tier` est présent dans l’export moteur. Son exécution, la persistance du scope route et le parcours des menus restent à vérifier en partie.
## Marché saisonnier

La décision existante ouvre un choix entre les deux villes de la route patrouillée. Le choix coûte 60 pièces et dure trois ans. Le comté hôte gagne de l’opinion populaire et son gouverneur apprécie l’attribution. La route rapporte 15 pièces supplémentaires par an sous patrouille. Si elle perd sa patrouille ou devient inopérante, ce supplément s’arrête. Le financement se fait à la confirmation de la ville. La décision conserve son délai de cinq ans.

À vérifier après accord avec les deux villes, une annulation, un trajet perdu avant confirmation et une patrouille retirée après le marché. Aucun essai CK3 pour ce lot.
