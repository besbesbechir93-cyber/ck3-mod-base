# Quartier général du commandement de royaume

Le titulaire ouvre **Décisions → Ouvrir le registre du commandement**. Le siège affiché est le comté-capitale du titre militaire.

| Action | Conditions | Effet |
| --- | --- | --- |
| Doter la caisse | 120 or personnel | 120 or versés sur le titre militaire |
| Aménager le dépôt | 75 or dans la caisse, dépôt absent | Débloque la nomination et les patrouilles |
| Nommer un capitaine de route | Dépôt aménagé, courtisan adulte disponible et sans terre, Martial 8 ou plus | Nomination par clic droit pour le QG ouvert |
| Engager une patrouille | 30 or dans la caisse, capitaine apte et départ de route sous charte dans le royaume | Trois ans de protection. Après ces dépenses, il reste 15 or sur les 120 versés |

Le jeu choisit une route admissible parmi les chartes du suzerain et affiche le comté de départ. La patrouille contribue aux revenus caravaniers du suzerain et ouvre le marché saisonnier existant. Une patrouille valable du Conseil reste prioritaire pour le bilan. L'expiration ou le retrait de la charte termine la protection. L'inaptitude du capitaine suspend ses effets pendant la période payée.

Le solde, le dépôt et la charge sont inscrits sur le titre militaire. Le droit d'ouvrir le registre suit son titulaire. Le capitaine reçoit une charge sans terres ni régiments. Cette première version propose un dépôt, une route à la fois par siège et un registre événementiel. Le registre ouvre un seul siège de royaume par personnage. Aucun financement ni lancement de patrouille par l'IA dans cette tranche.

## Vérification à exécuter après accord

1. Vérifier l'accès au registre, les soldes 0 → 120 → 45 → 15, la disponibilité des options et la nomination par clic droit.
2. Vérifier l'ouverture du marché, le revenu et l'absence de double versement avec une patrouille du Conseil. Vérifier qu'une route hors du royaume est exclue.
3. Recharger la sauvegarde, remplacer le capitaine, changer le titulaire et contrôler la conservation du dépôt et du solde. Vérifier que l'ancien titulaire perd l'accès.
4. Vérifier la fin de la protection après trois ans, le retrait de la charte et l'inaptitude du capitaine. Contrôler les libellés et les erreurs moteur.

Références de script : titres de fonctions, tâches du Conseil et chartes du mod, événements martiaux et interactions de la version Vanilla installée.
