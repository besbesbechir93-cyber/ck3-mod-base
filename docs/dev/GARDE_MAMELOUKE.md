# Statut et formation de la garde mamelouke

Première tranche sur Florin 1.21.2. Le groupe de lois utilise le panneau natif **Lois du royaume** grâce au flag `realm_law`. Les souverains musulmans qui tiennent au moins un duché y ont accès.

| Loi | Effet sur le recrutement |
|---|---|
| Garde sans recrutement | Ferme le marché, l’achat de nouvelles recrues et la création de nouveaux régiments. Les régiments déjà présents et la formation ordinaire continuent. |
| Garde de la maison | Autorise le recrutement par cohortes de trois, dans la limite de six recrues simultanées. |
| Garde permanente | Réservée aux rois et rangs supérieurs, avec douze places et un surcoût de 5 % d’entretien des hommes d’armes. |

L’adoption coûte 150 points de prestige pour la garde de la maison et 300 pour la garde permanente. Un changement ferme la réforme suivante pendant cinq ans. La loi existante reste l’autorité pour le recrutement. Un marché ou un régiment hérité d’une ancienne version peut servir à initialiser la garde de la maison lorsque le royaume n’a pas encore de statut.

La tâche **Former les mamelouks** est proposée au **Maréchal** lorsqu’une loi autorise la garde. Dans le Dar, un **Amir al-Juyush** en poste prend la priorité. L’ancien bilan annuel donne un point aux recrues. La tâche ajoute un deuxième point et, à la fin de la formation, enregistre l’instructeur sur le personnage avec une opinion de gratitude. Le lien peut servir aux futurs événements de commandement et de succession.

## Vérification

Le contrat de la tâche repose sur `common/council_tasks/_council_tasks.info` et sur `set_council_task` dans les événements Vanilla. La loi repose sur `common/law_groups/_law_groups.info`, `common/laws/_laws.info` et le modèle `GetRealmLaws` utilisé par `window_my_realm.gui`. Les décisions et la formation V07 et l’autotest V08 demeurent générés.

Contrôles ciblés dans le moteur. Vérifier le blocage du marché, l’achat d’une cohorte, les capacités distinctes, l’attribution de chaque tâche et le gain de deux points, puis l’absence de nouveau recrutement après suspension sans perte du régiment. Le rendu graphique et les carrières des capitaines relèvent des étapes suivantes.

Le profil isolé 1066 a validé ces douze assertions. La suspension a interrompu la tâche chez le Maréchal et rétabli la tâche par défaut chez l’Amir. Les recrues des deux instructeurs ont reçu le gain prévu et conservé l’identité de l’instructeur. L’autotest V08 a confirmé l’achat de la cohorte, le nombre de points attendu et la régression des waqfs ordinaires.
