# Régressions de la fenêtre régionale

## État de référence 0.5.0

- Le moteur a rejeté six positions dans des conteneurs automatiques. Quatre icônes de jauge et deux ornements avaient leur propre position sous hbox ou vbox. Le gabarit 0.5.1 affecte l’espace à un widget et ancre le dessin à l’intérieur. Le test check_panels.py vérifie cette contrainte. Hors grille, une icône native nécessite des dimensions explicites.
- Les 74 diagnostics du choix de mouvement incluaient une référence à scholar et 73 évaluations de trait nul. Le trait défini dans common/traits/00_traits.txt est lifestyle_scholar. Le générateur le référence désormais.
- La portée oumma_view arrive par GuiScope.AddScope. Elle est désormais déclarée dans saved_scopes, selon le modèle de common/scripted_guis/ep2_activities.txt. Vérifier le refus d’adhésion depuis un autre front.
- CK3 indique que les lectures par localisation ne comptent pas pour le diagnostic de variable inutilisée. Les variations de soutien et la huitième entrée des annales ont des lecteurs dans les textes. Conserver ces données. Deux diagnostics de lecture de clé sans chemin exploitable restent sans attribution.

## Vérifications à poursuivre

Confirmer la disparition des erreurs ciblées sur des journaux neufs. Les contrôles statiques ne prouvent ni les dimensions finales des textes ni la résolution de chaque donnée dans le moteur. Les journaux de la partie de référence ne sont pas inclus.

## Diagnostic de la 0.5.1

Le journal de référence ne reproduit plus les six erreurs de position ni le trait scholar. Il contient 4 627 erreurs de localisation dans les six clés OUMMA_RULE et 8 218 échecs de résolution de SituationSubRegion. La construction de clé par Localize et Concatenate perdait le contexte du widget lors de la lecture des nombres. La 0.5.2 emploie une clé directe par phase et sélectionne la ligne avec EqualTo_string sur SituationPhaseType.GetKey. Les clés dynamiques sans lecture régionale peuvent rester dynamiques. La disparition effective des diagnostics doit être confirmée en jeu.
