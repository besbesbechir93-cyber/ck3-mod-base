# Lois des communautés, mufti et cadi

Lot à la suite du Marché saisonnier (`de4eca6f`). Les groupes suivent le parcours des lois du royaume, sur le modèle du statut de la garde mamelouke. Les lois sont accessibles aux personnages musulmans possédant au moins un comté. Les lois spécialisées demandent une communauté concernée. Les changements coûtent du prestige ou de la piété et chaque groupe a son propre délai de cinq ans.

- La dhimma distingue les accords locaux, la charte de protection et les ordonnances restrictives. Une communauté protégée peut être la majorité religieuse du comté ou une minorité modélisée à partir de 20 %. Pour les effets territoriaux, la loi du détenteur musulman éligible prévaut. La loi du suzerain suprême est lue en l’absence de détenteur éligible.
- Les cultures du royaume distinguent le maintien des usages locaux, leur reconnaissance et la primauté des usages de la cour. Leurs effets portent sur l’opinion entre cultures et une variation de 3 points d’acceptation avec une culture présente dans le royaume à l’adoption.
- Le mufti conseille un accord sur une plainte concrète. Pour 40 points de piété, il dissipe les troubles et protège le comté d’une nouvelle plainte pendant trois ans, avec +10 d’opinion populaire et −5 % d’impôts. Les ordonnances restrictives excluent cette voie.
- Le cadi du mod, ou le grand cadi de CK3 lorsqu’il est en poste, juge la plainte pour 35 pièces d’or. Le comté perd les troubles et gagne 5 points de contrôle. Le souverain peut toujours indemniser la communauté pour 50 pièces d’or lors de l’événement ou rejeter sa plainte. La décision permet de réentendre une plainte encore ouverte, parmi les comtés du domaine. Les anciens pouvoirs sur la guerre, la légitimité et l’orthodoxie ne font plus partie de cette décision.
- Les anciennes politiques sont lues en attendant le premier bilan annuel. Celui-ci installe la loi correspondante et retire la variable et le modificateur de personnage anciens, afin d’éviter un double effet. Un changement manuel de loi efface également l’ancien état.

## Scénarios de vérification

1. Ouvrir les deux groupes de lois. Mélanger charte et primauté de la cour, puis changer uniquement la loi culturelle. Comparer affichage, délais et effets. Sauvegarder, recharger, vérifier la succession et une conversion religieuse.
2. Reprendre une sauvegarde avec chacune des anciennes politiques. Comparer effets avant et après un bilan annuel et vérifier la disparition de l’ancien modificateur.
3. Provoquer un trouble dans un comté majoritairement non musulman et dans un comté musulman à forte minorité. Tester le mufti, le cadi, le grand cadi, l’absence de titulaire, le manque de ressources et la cession du comté avant de choisir la réponse.
4. Observer la fréquence des plaintes et l’adoption des six lois sur une campagne. Comparer la politique du détenteur avec celle de son suzerain et les coûts des solutions.

Références consultées localement : `common/laws/_laws.info`, `common/law_groups/_law_groups.info`, `common/court_positions/types/00_court_positions.txt`, les traditions culturelles vanilla et les charges de cour du mod.

## Résultats dans CK3 1.21.2

La révision installée 90433100 a passé huit assertions sur une copie de la partie de 950. La charte de protection et la reconnaissance des usages locaux ont coexisté sur deux souverains. La promulgation de la loi culturelle dans le menu Royaume a débité 150 prestige.

Les deux anciennes politiques ont été observées après chargement. Au bilan annuel, des détenteurs de chacune des deux anciennes politiques ont reçu la loi correspondante et perdu la variable et le modificateur hérités.

La décision native a déclenché les deux audiences dans l’essai instrumenté. Le mufti a retiré 40 points de piété, dissipé les troubles et appliqué son accord. Le cadi a retiré 35 pièces d’or, dissipé les troubles et ajouté 5 points de contrôle. La pondération d’IA a été fixée par le test pour exercer chaque réponse.

Le bonus d’acceptation culturelle invalide a été remplacé par un effet à la promulgation. Les icônes et l’infobulle ont été corrigées après la visite du menu et leur rendu final n’a pas été revérifié graphiquement. Le moteur signale encore l’ancienne variable comme lue sans être créée par le nouveau code. Contrôle statique : 0 erreur et 512 avertissements.

## Sélecteur des lois

Les deux groupes utilisent les cartes et le sélecteur des lois successorales. Dans CK3 1.21.2, les cartes apparaissent sous Royaume → Lois, à côté de la loi de succession. L’onglet Succession lui-même présente les héritiers et les titres transmis. La dhimma et les cultures gardent des groupes séparés. Les six emblèmes prennent pour référence l’échelle et les motifs des piliers culturels. Les niveaux actuels sont provisoires et les règles n’ont pas été changées par cette passe d’interface.

Dans la copie de 950, les sélecteurs de la dhimma et des cultures se sont ouverts depuis leurs cartes sous Royaume → Lois. Chaque sélecteur a présenté ses trois choix et les effets du choix sélectionné. L’onglet Succession n’affiche pas ces deux cartes. Le calife était en guerre, donc cet essai ne constitue pas une promulgation. Les libellés courts des cartes ont été ajoutés après l’inspection.
