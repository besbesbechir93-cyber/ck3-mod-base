# Régressions de la fenêtre régionale

## Interface 0.5.4

Le calcul de mise en page prévoyait un chevauchement de deux unités entre la boîte du chiffre et la jauge dans le premier essai. Le chiffre commence à 33 et la jauge à 62. La jauge se termine à 164, le sceau commence à 164 et la variation dispose de 26 unités sous le sceau. Ces coordonnées sont internes au widget. Les graduations sont des repères de lecture. Les seuils réels restent dans les phases. Contrôler avec check_diwan.py après régénération.

## État de référence 0.5.0

- Le moteur a rejeté six positions dans des conteneurs automatiques. Quatre icônes de jauge et deux ornements avaient leur propre position sous hbox ou vbox. Le gabarit 0.5.1 affecte l’espace à un widget et ancre le dessin à l’intérieur. Le test check_panels.py vérifie cette contrainte. Hors grille, une icône native nécessite des dimensions explicites.
- Les 74 diagnostics du choix de mouvement incluaient une référence à scholar et 73 évaluations de trait nul. Le trait défini dans common/traits/00_traits.txt est lifestyle_scholar. Le générateur le référence désormais.
- La portée oumma_view arrive par GuiScope.AddScope. Elle est désormais déclarée dans saved_scopes, selon le modèle de common/scripted_guis/ep2_activities.txt. Vérifier le refus d’adhésion depuis un autre front.
- CK3 indique que les lectures par localisation ne comptent pas pour le diagnostic de variable inutilisée. Les variations de soutien et la huitième entrée des annales ont des lecteurs dans les textes. Conserver ces données. Deux diagnostics de lecture de clé sans chemin exploitable restent sans attribution.

## Vérifications à poursuivre

Confirmer la disparition des erreurs ciblées sur des journaux neufs. Les contrôles statiques ne prouvent ni les dimensions finales des textes ni la résolution de chaque donnée dans le moteur. Les journaux de la partie de référence ne sont pas inclus.

## Diagnostic de la 0.5.1

Le journal de référence ne reproduit plus les six erreurs de position ni le trait scholar. Il contient 4 627 erreurs de localisation dans les six clés OUMMA_RULE et 8 218 échecs de résolution de SituationSubRegion. La construction de clé par Localize et Concatenate perdait le contexte du widget lors de la lecture des nombres. La 0.5.2 emploie une clé directe par phase et sélectionne la ligne avec EqualTo_string sur SituationPhaseType.GetKey. Les clés dynamiques sans lecture régionale peuvent rester dynamiques. La disparition effective des diagnostics doit être confirmée en jeu.

## Observation locale de la 0.5.2 et prévention en 0.5.3

La fenêtre installée du lot 0.5.2 correspond octet par octet à la référence. Le journal local ne contient plus les diagnostics OUMMA_RULE ni de défaut de contexte SituationSubRegion. Le journal des avertissements GUI est vide. La copie compressée reçue n’a pas été ouverte. Les avertissements de lecture de variables par localisation demeurent.

Le moteur de mise en page peut réduire à zéro la largeur d’un widget directement dans un élément de liste simulé. Les lignes des catalyseurs et des faits ont une largeur explicite de 498 unités dans le panneau de 507 unités. Garder le cadre sous le dessin dans les médaillons. Placer le dessin du niveau de compétence à distance du texte. Vérifier les dates, les emblèmes, les infobulles et les cibles dans CK3 avant validation visuelle.
