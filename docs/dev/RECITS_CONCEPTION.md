# Grands récits (0.13.0)

Deux récits longs sur le modèle des story cycles du jeu (l'eunuque de l'empereur, le Cid). Le joueur les voit dans la fenêtre du personnage : figures, jauges, explication. L'ordinateur les vit aussi, avec ses propres choix. Code produit par `tools/gen/v12/`. État : contrôles statiques seulement.

## Le calife et sa garde turque

Commence en 867 à Bagdad, puis chez tout calife dont la garde ou la légitimité s'y prête (au plus une fois tous les 40 ans).

- Jauges : **colère de la garde** et **force du palais**.
- Étapes : les soldes, deux commandants rivaux, l'armée du calife, le jour de la revue.
- La nuit où la colère déborde, la garde dépose le calife au profit de son héritier. Le récit suit le siège.
- Trois fins : garde brisée (guerre), garde apprivoisée (serment et terres), calife en cage.
- Les terres ne changent pas de maison : la fondation du Dar par l'IA n'est pas gênée.

## Le Mahdi

**Avant** (893-908). Abu Abdallah prêche chez les Kutama. Le souverain de Kairouan porte le récit ; le calife de Bagdad poursuit l'imam caché. Une jauge commune, la **prédication**, règle l'armée du soulèvement (E-089) : 0,6 à 1,4 fois. Sous 10, le soulèvement attend un an. Le prêcheur du récit est le commandant du Mahdi.

**Pendant.** La guerre existante, inchangée hors taille d'armée.

**Après** la victoire. Jauges : **foi des Kutama** (s'use) et **paix de l'Ifriqiya**. Ce qui plaît à l'une fâche souvent l'autre.

1. La promesse : l'appel à la prière, le partage, les doutes d'Abu Abdallah, sa mort ou son pardon, l'enfant Mahdi.
2. La ville : fondation de Mahdia, greniers, porte de fer ; Bagdad, les Qarmates, l'Égypte, la flotte.
3. La succession : cacher ou annoncer la mort du Mahdi.
4. L'Homme à l'âne : une rumeur, puis une vraie guerre pour le royaume. Son armée dépend des deux jauges. Les greniers, les murs, la fidélité d'Abu Abdallah et l'état des villes comptent. S'il perd, la maison du Mahdi gagne un bonus durable ; s'il gagne, elle part en exil avec ses droits.

Foi à 15 : les Kutama rentrent chez eux et leur bonus disparaît.

**Ailleurs.** Tout souverain musulman, comte compris, peut recevoir un missionnaire. À la victoire du Mahdi, un joueur musulman peut continuer la partie à sa place.

## Règles

- Un évènement de récit donne toujours au moins un choix gratuit.
- Un récit finit toujours : siège perdu, guerre finie, ou date limite.
- Les textes se corrigent dans les générateurs, puis `check_regen`.
