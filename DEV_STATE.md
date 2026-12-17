# Le Destin de l’Oumma 0.5.0

Version de test pour Florin 1.21.2, issue de la 0.4.11 au commit `afa540c73bb3fed3d02767b66fb0b35ca1f2f623`. Les vérifications statiques sont terminées. Aucune campagne CK3 ni validation Tiger dans ce lot.

## Fonctionnalités

- Cinq onglets. « Réduire » masque le bandeau et les blasons. « Les fronts » les rétablit. Cliquer sur un médaillon ouvre l’issue correspondante, « Revenir au présent » ferme l’aperçu. Les derniers gains sont dans Catalyseurs.
- Les quatre indicateurs sont lissés selon les vitesses précédentes. Les cinq compétences influencent leurs cibles à hauteur de dix points au maximum. Diplomatie et érudition agissent sur la cohésion, diplomatie, intrigue et martialité sur l’autorité, intendance et érudition sur la prospérité. La martialité et la diplomatie réduisent la pression.
- Le front est celui de la capitale pour les seigneurs et de l’employeur pour ses agents sans terre. Les groupes pèsent 30, 35, 20 et 15. Les charges absentes sont exclues et les petites populations sont ramenées vers 12. Les officiers sont agrégés par cour. Le premier bilan crée les données. Deux bilans concordants confirment une orientation.
- Variantes régionales de guerre sainte gagnée et de guerre civile. Une seule variante par déclenchement. Les autres attributions et le seuil de 100 points restent inchangés. La fréquence des causes indépendantes de la v0.4.11 est conservée.
- Cinq fiches de mouvements. Les portraits supplémentaires montrent jusqu’à trois membres locaux autres que le chef, sans classement de prestige. Chaque contribution de mouvement est présentée à plein soutien, à pondérer par sa part du pouvoir. Le bouton d’adhésion vérifie le front de la capitale.
- Les huit derniers changements de phase sont enregistrés par sous-région avec année, départ et arrivée. Aucun passé reconstitué. Les entrées initiales et les réveils sont exclus de la chronique. Les effets indirects de justice et de tyrannie ne reçoivent pas de coefficient supplémentaire.
- 921 clés par langue. Révision ciblée des scènes, mouvements, transitions et textes affichés. Les textes de la 0.4.11 hors de ces parcours n’ont pas tous été réécrits.

## Régénération

Depuis la racine, avec Python 3, remplacer le chemin du dossier game dans ces commandes.

```sh
python tools/gen/gen_movements.py
python tools/gen/gen_situation.py --game-art "/chemin/vers/Crusader Kings III/game"
python tools/gen/gen_loc.py
python tools/gen/gen_tests.py
python tools/check/check_oumma_gui.py "/chemin/vers/Crusader Kings III/game"
python tools/check/check_oumma_society.py
```

Sans `--game-art`, le générateur emploie les scènes communes. Avec ce paramètre il retient les trois variantes illustrées présentes sur la machine cible. Les DDS de CK3 ne sont pas distribués. Le générateur de mouvements appelle celui des institutions. Les fichiers de gabarit restent dans `tools/gen/oumma_gui`.

## Résultats

- Régénération identique des 37 fichiers internes et contrôle de l’archive, avec son descripteur externe.
- Contrôle du dépôt avec les sources locales 1.21.2 et les exports 1.21.0. Zéro erreur, un avertissement déjà présent sur `monthly_learning_lifestyle_xp_gain_mult`, utilisé par les postes de cour Vanilla. Les contrôles structurels des cinq profils ne signalent aucune erreur. Le validateur interne conserve des diagnostics sur les arguments, les portées dynamiques et les références hors du mod. Les deux événements externes `middle_east_decisions.1100` et `.1101` sont présents dans les fichiers du jeu.
- Moteur de mise en page du Paradox Modding Toolkit, 110 cas sur les cinq vues, les deux états de sélection et les modes normal et compact. Hauteurs logiques de 720, 768, 900, 1080 et 1440, plus 576 uniquement en compact. Les éléments de liste et conditions sont simulés. Le lecteur DDS de Paradox Modding Tool vérifie les en-têtes des 39 références explicites examinées. Les 31 alertes de géométrie du cadre et de la fenêtre secondaire existaient déjà.
- Modèle synthétique, 45 régions × 50 bilans × 3 vitesses. Les 6 750 bilans contrôlent les bornes et les cas limites. Il ne mesure ni les performances ni les durées de règne des phases dans le jeu.

Voir [le protocole des essais en jeu](tests/validation-0.5.md).
