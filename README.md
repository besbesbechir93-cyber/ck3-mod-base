# Le Destin de l'Oumma

Mod pour **Crusader Kings III** (version 1.21.*) qui donne au monde musulman des mécaniques propres et un cycle historique évolutif.

## Contenu

- **Une situation cyclique** de l'Ibérie au Khorasan, en six fronts et six phases : conquête et califat, coexistence, fragmentation, sultans et guerre sainte, crise, renouveau. Elle remplace les luttes ibérique et perse du jeu de base et intègre Byzance et les chrétiens.
- **L'unité de l'Oumma** : quand elle est assez haute, tous les fronts agissent ensemble.
- **Des mécaniques indépendantes** : cadis et oulémas, waqfs, califat vivant, mamelouks, hajj et savants, communautés protégées, écoles juridiques.

Aucun DLC n'est requis.

- **Le Rayonnement** : stabiliser son front donne de l'influence à dépenser sur les autres (aide, protection, arbitrage).
- **Dar al-Islam** : l'hégémonie se fonde par la voie vanilla ou par l'unité (Oumma unie 25 ans).
- **Invasions des steppes, commerce et caravanes, fatwas, chronique régionale.**

### Règles de partie (onglet Saveur)

| Règle | Options (défaut en gras) |
|---|---|
| Situation | **Activée** / Désactivée |
| Luttes ibérique et perse | **Fusionnées** / Conservées |
| Vitesse du cycle | Lente / **Normale** / Rapide |
| Invasions des steppes | **Activées** / Désactivées |
| Dar al-Islam par l'unité | **Activée** / Désactivée |
| Journal de test | **Désactivé** / Activé |

### Fichiers du jeu de base modifiés

Aucun. Tout le contenu est dans `mod/` ; les luttes vanilla sont arrêtées au démarrage par script quand la règle « Fusionnées » est choisie.

## État

Version 0.4.0 : 4 indicateurs par front (Cohésion, Autorité, Prospérité, Pression) qui pilotent les phases, 5 mouvements avec chef, une action par phase (tables : `tools/gen/movements.py`, générateur `tools/gen/gen_movements.py`). Version 0.3.0 : fronts générés depuis une table unique (`tools/gen/fronts.py`, lancer `tools/gen/gen_fronts.py`) : 7 fronts de base et un front en sommeil par autre empire, réveillé quand un quart de ses comtés passe sous la bannière de l'islam. Fenêtre propre `gui/window_oumma.gui` qui active la carte des fronts. Deux campagnes de test :

- [Campagne 1 : interface et affichage](tests/campagne-1-interface.md)
- [Campagne 2 : mécaniques en mode observateur](tests/campagne-2-observateur.md), analysée par `tools/test/analyze_observer_log.py`

## Outils

- `tools/gen/` : générateurs de la situation, des tests et de la localisation (FR + EN). Relancer après une modification des tables.
- `tools/check/check_mod.py` : contrôle statique (encodage, accolades, clés inconnues, événements et textes manquants).

## Développement

Ce dépôt est basé sur [jesec/ck3-mod-base](https://github.com/jesec/ck3-mod-base) :

- `base/game/` contient les fichiers du jeu de base. Les fichiers modifiés ici sont inclus dans le mod, et git fusionne les mises à jour de Paradox.
- `mod/` contient le contenu nouveau du mod, toujours inclus.
- `bash build.sh` construit le mod dans `out/`, puis `bash install.sh` l'installe dans le dossier des mods de CK3.

Voir [base/docs/repo.md](base/docs/repo.md) pour le détail du flux de travail.

## Licence

Le contenu du mod appartient à son auteur. Les fichiers du jeu dans `base/game/` sont la propriété de Paradox Interactive (voir [base/LICENSE-GAME-CONTENT](base/LICENSE-GAME-CONTENT)).
