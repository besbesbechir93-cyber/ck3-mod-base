# Le Destin de l’Oumma 0.5.1

Version de test pour Florin 1.21.2, issue du commit 21185865c3194d28c9acc4635f3c8826be948250. Les essais en jeu et Tiger restent à effectuer.

## Interface 0.5.1

- Les cinq onglets gardent leur position sous la scène. Les cinq issues avec noms et scores restent dans Phases et Catalyseurs. Le clic sur une issue conserve l’onglet. Le retour à la phase actuelle rétablit la scène et ses données.
- Le Front dispose de 567 unités logiques de hauteur défilante à 1080, soit 70 de plus que la 0.5.0. Les quatre jauges ont une colonne d’icônes distincte. Dans Phases, texte, seuils et valeurs régionales, soutiens et effets concrets ont chacun leur place. Les ensembles natifs restent accessibles au survol.
- Une fiche de mouvement ouverte à la fois. Les contributions affichées sont les coefficients multipliés par la part régionale, avant plafonnement et lissage. Le changement de front referme la fiche. L’IA reconnaît le trait lifestyle_scholar.
- Les catalyseurs possibles précèdent les contributions datées. La chronique affiche le début de la phase et les faits de la période en plus des huit transitions persistantes. Les événements ne sont pas inventés. Les autres règles et les paramètres de progression sont conservés.

- Les quatre indicateurs sont lissés selon les vitesses précédentes. Les cinq compétences influencent leurs cibles à hauteur de dix points au maximum. Diplomatie et érudition agissent sur la cohésion, diplomatie, intrigue et martialité sur l’autorité, intendance et érudition sur la prospérité. La martialité et la diplomatie réduisent la pression.
- Le front est celui de la capitale pour les seigneurs et de l’employeur pour ses agents sans terre. Les groupes pèsent 30, 35, 20 et 15. Les charges absentes sont exclues et les petites populations sont ramenées vers 12. Les officiers sont agrégés par cour. Le premier bilan crée les données. Deux bilans concordants confirment une orientation.
- Variantes régionales de guerre sainte gagnée et de guerre civile. Une seule variante par déclenchement. Les autres attributions et le seuil de 100 points restent inchangés. La fréquence des causes indépendantes de la v0.4.11 est conservée.
- Cinq fiches de mouvements. Les portraits supplémentaires montrent jusqu’à trois membres locaux autres que le chef, sans classement de prestige. Les coefficients à plein soutien restent en infobulle. Le bouton d’adhésion vérifie le front de la capitale.
- Les huit derniers changements de phase sont enregistrés par sous-région avec année, départ et arrivée. Aucun passé reconstitué. Les entrées initiales et les réveils sont exclus de la chronique. Les effets indirects de justice et de tyrannie ne reçoivent pas de coefficient supplémentaire.
- 973 clés par langue. Révision ciblée des scènes, mouvements, transitions et textes affichés. Les textes de la 0.4.11 hors de ces parcours n’ont pas tous été réécrits.

## Régénération

Depuis la racine, avec Python 3, remplacer le chemin du dossier game dans ces commandes.

```sh
python tools/gen/gen_movements.py
python tools/gen/gen_situation.py --game-art "/chemin/vers/Crusader Kings III/game"
python tools/gen/gen_loc.py
python tools/gen/gen_tests.py
python tools/check/check_oumma_gui.py "/chemin/vers/Crusader Kings III/game"
python tools/check/check_oumma_society.py
python tools/check/check_panels.py "/chemin/vers/Crusader Kings III/game"
```

Sans `--game-art`, le générateur emploie les scènes communes. Avec ce paramètre il retient les trois variantes illustrées présentes sur la machine cible. Les DDS de CK3 ne sont pas distribués. Le générateur de mouvements appelle celui des institutions. Les fichiers de gabarit restent dans `tools/gen/oumma_gui`.

## Résultats

- Régénération identique des 37 fichiers internes et contrôle de l’archive, avec son descripteur externe.
- Contrôle du dépôt avec les sources locales 1.21.2 et les exports 1.21.0. Zéro erreur, deux avertissements sur saved_scopes et `monthly_learning_lifestyle_xp_gain_mult`, confirmés dans le script Vanilla. Les contrôles structurels des cinq profils ne signalent aucune erreur. Le validateur interne conserve des diagnostics sur les arguments, les portées dynamiques et les références hors du mod. Les deux événements externes `middle_east_decisions.1100` et `.1101` sont présents dans les fichiers du jeu.
- Moteur de mise en page du Paradox Modding Toolkit, 110 cas sur les cinq vues, les deux états de sélection et les modes normal et compact. Hauteurs logiques de 720, 768, 900, 1080 et 1440, plus 576 uniquement en compact. Les éléments de liste et conditions sont simulés. Le lecteur DDS de Paradox Modding Tool vérifie les en-têtes des 40 références explicites examinées. La simulation des listes emploie cinq éléments fictifs. Les ensembles d’effets réels sont au nombre de trois.
- Modèle synthétique, 45 régions × 50 bilans × 3 vitesses. Les 6 750 bilans contrôlent les bornes et les cas limites. Il ne mesure ni les performances ni les durées de règne des phases dans le jeu.

Voir [le protocole des essais en jeu](tests/validation-0.5.md).


## Références

La fenêtre Vanilla locale correspond au blob GitHub aa5cc64e. Le moteur de mise en page d24b391f et le lecteur DDS dcc2a03f sont exécutés localement avec adaptation des imports. La configuration CWTools interface.cwt dfcc4f40 sert de référence, sans exécution de son serveur. L’indexeur Elements efa03a49 produit 1 390 nœuds et 2 910 liens. Les 31 références non résolues par cet index sont retrouvées dans les événements et les gouvernements. Ses 973 doublons correspondent aux paires de langues et les 51 ressources signalées sont présentes. Les cinq profils de validation sont partiels. Voir les limites et les cas à reproduire dans [KNOWN_ERRORS.md](KNOWN_ERRORS.md).
