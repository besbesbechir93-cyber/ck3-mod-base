# Le dīwān de l’Oumma

Étude des fichiers d’interface de CK3 Florin 1.21.2. Les cinq premières fenêtres ci-dessous correspondent aux fichiers du dépôt Vanilla. La sixième a été examinée sur l’installation locale. Les numéros indiquent les lignes des fichiers de cette version dans game/gui.

| Fenêtre étudiée | Ce qui distingue son interface | Choix pour l’Oumma |
| --- | --- | --- |
| Luttes ibérique et perse • window_struggle.gui, 45–49 et 302 | Un décor piloté par la phase et une présentation commune. Les scripts ibérique et perse de common/struggle/struggles sélectionnent respectivement fp2_compromise et fp3_temper comme illustrations de lutte. | Conserver les six scènes existantes et encadrer leur symbole dans un sceau commun. L’aperçu possède sa propre scène. |
| Situation • window_situation.gui, 107, 351 et 583 | Le territoire, la phase sélectionnée ou en tête et les catalyseurs sont des objets distincts. | Le blason situe le front. Le sceau identifie la phase. Le soulignement doré marque la sélection. |
| Grande Steppe • window_the_great_steppe.gui, 167–171 | L’illustration de la région est intégrée au bandeau par un masque. | Laisser la moitié droite de la scène lisible et placer le sceau sur le dégradé gauche. |
| Cycle dynastique • window_tgp_dynastic_cycle.gui, 190, 643 et 721 | La roue rend le cycle reconnaissable. Les mouvements disposent de leur propre scène. | Quatre arcades expriment des forces simultanées. Les cinq bannières conservent une fiche de mouvement unique et ses portraits. |
| Église • window_pam_christian_church.gui, 145–155 | L’emblème du schisme est lié à son contrôle de progression. | Chaque sceau ferme sa propre jauge. Le symbole est réutilisé sur le seuil et l’influence correspondants. |
| Guelfes et gibelins • window_gdp_guelph_ghibelline.gui, 131 et 199 | Les motifs textiles distinguent les camps. | Une frise bleu-vert et or vieilli relie les onglets de l’Oumma. Les couleurs des quatre forces restent distinctes. |

## Du panneau de la 0.5.3 à la 0.5.4

La version précédente mettait le symbole à côté du chiffre. Le mode réduit masquait le bandeau d’unité, principal repère commun, et les quatre fonds rectangulaires séparaient les forces. Le nouveau dessin évoque une salle du conseil. Le joueur lit chaque travée de haut en bas, du nom à la valeur, puis à la jauge, au sceau et à la variation. Les graduations à 25, 50 et 75 ne déclenchent aucun effet. Les cinq compétences conservent leurs cinq niveaux et les deux marques de confirmation gardent leur rôle distinct.

Une rosace à huit pointes encadre le symbole de la phase présente ou examinée. Les frises signalent les changements de rubrique, sans ajouter de motif derrière les paragraphes. Les anneaux des issues gardent leur fonction de progression. Les catalyseurs disposent désormais d’une piste de 486 unités au lieu de 100. La chronique conserve le blason, les dates et la ligne du temps.

Les trois textures générées par gen_diwan.py sont originales. Les portraits, illustrations, icônes et blasons de CK3 sont chargés par le jeu. Les contrôles automatisés et leurs limites figurent dans [l’état du développement](../DEV_STATE.md).
