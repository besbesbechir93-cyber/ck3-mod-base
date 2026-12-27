# Seigneurs : dessein, vie de province, chute d'une maison

Contenu pour le comte et le duc musulmans, dans le Dar et hors du Dar. 141 évènements, textes FR et EN. Rien n'a été vu en jeu (E-130).

## Le dessein (`oumma_goal`)

Le joueur choisit un but par décision (liste d'options du jeu), l'IA en reçoit un au pouls annuel (un vassal au plus par an). Un seul à la fois ; il passe à l'héritier.

| But | Fins |
| --- | --- |
| Une terre pour mes enfants | Terre héréditaire, pilier du suzerain, ou émir libre (hors Dar et hors administratif) |
| La ville | Une ville née du chantier |
| Le banc des plaignants | Le surnom de juste |
| La maison d'en face | Mariage, jugement, ou guerre |
| La route | La route tenue, la signature qui vaut de l'or |

Deux jauges : avancement et méfiance. Trois étapes à 35, 70 et 100, franchies par la décision « Franchir le pas », qui exige un état réel du jeu. À 70 de méfiance, le suzerain ou les voisins réagissent.

## La vie de province (`oumma_life`)

27 évènements de joueur au pouls annuel ; la plupart ont une suite un à dix ans plus tard. Une chaîne propre au Dar, une aux califes rivaux (après 909).

## La chute d'une maison (`oumma_fall`)

D'après le cycle d'Ibn Khaldoun : les fondateurs, le confort, les provinces muettes, l'homme de la frontière. Deux jauges, esprit de corps et prise sur les provinces ; leur total règle l'armée du challenger et le verdict (100 ou plus : maison refondée). Exil et retour possibles. Commence en 867 par les Tahirides face à Yaqub ; ensuite, maisons musulmanes indépendantes de trois règnes ou plus, hors califes, une tous les 25 ans au plus.

## Histoire

- Vérifié en ligne : Nichapour prise en 873, Muhammad ibn Tahir capturé et libéré en 876 après Dayr al-Aqul, le chaudronnier et les oignons de Yaqub, le chèque d'Awdaghust (951-952 ; 42 000 dinars, 40 000 selon une autre édition).
- Écrit de mémoire, non revérifié : l'épée montrée en guise de diplôme, le livre de l'eau, l'hôpital d'Égypte, la viande de Razi, l'émir de Boukhara sous la neige, le poème de la rivière. Racontés comme des « on dit » et, pour les faits datés, bornés par une date.
- Le reste est inventé, dans l'esprit du temps.

## Technique

Générateurs : `tools/gen/v12/gen_lords_goals.py` (avec `lords_goal_events.py`, `lords_common.py`), `gen_lords_life.py`, `gen_fall_story.py`. Ne pas éditer les fichiers produits. Aucun test quotidien par souverain (E-121) : décision de choix réservée au joueur, départs par pouls annuel.
