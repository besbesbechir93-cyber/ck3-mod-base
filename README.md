# Le Destin de l'Oumma

Mod pour **Crusader Kings III** (version 1.21.*) qui donne au monde musulman des mécaniques propres et un cycle historique évolutif.

## Contenu

Aucun DLC n'est requis. Le jeu se joue en anglais ou en français (textes FR + EN).

- **Une situation cyclique** de l'Ibérie au Khorasan : des fronts régionaux, six phases (conquête et califat, coexistence, fragmentation, sultans et guerre sainte, crise, renouveau). Elle peut remplacer les luttes ibérique et perse du jeu de base : leurs effets, partisans du calife et fins passent alors sur les fronts.
- **Indicateurs et mouvements** : chaque front a 4 indicateurs (Cohésion, Autorité, Prospérité, Pression) qui pilotent les phases, et 5 mouvements (Légitimistes, Émirs, Ghazis, Oulémas, Protégés) dont on voit les membres.
- **Oulémas** : jauge d'approbation de chaque souverain musulman, paliers « Soutenu » et « Contesté », fatwa hostile sous 10.
- **Califat vivant** : légitimité du calife, investiture, protecteur du calife, anti-calife, guerre de légitimité.
- **Mamelouks** : achat de jeunes garçons, formation, coup d'État à la mort du maître.
- **Hajj** : choix de la route, événements de voyage, retour ; communautés protégées par comté ; waqfs ; écoles juridiques.
- **Quartiers islamiques** (districts) : madrasa, souk, mosquée-waqf, ribat, plus une décision pour ouvrir un emplacement dans une ville pleine.
- **Mode de vie Dîn** (7ᵉ mode de vie, 3 arbres) et traits de savant et de cavalier (Hafiz, Talib, Faqih, Mujtahid, Faris, Muʿallim), avec un vrai secret de diplôme acheté.
- **Activités** (menu Activities), sans DLC :
  - *Majlis al-ʿIlm* : les invités qui choisissent « Passer l'examen » affrontent récitation, droit et débat ; option « Grand majlis du calife ».
  - *Épreuve de furusiyya* : équitation, arc, tactique.
  - *Khutba du vendredi* : le nom cité (calife, protecteur, soi-même, personne) change la légitimité du calife et l'approbation des oulémas.
  - *Caravane du hajj* : le groupe voyage jusqu'à La Mecque et devient hajji.
  - *Conseil de réconciliation* : paix blanche possible entre musulmans en guerre.
- **Rayonnement, Dar al-Islam par l'unité, invasions des steppes, commerce et caravanes, chronique régionale.**

### Règles de partie (onglet Saveur)

| Règle | Options (défaut en gras) |
|---|---|
| Situation | **Activée** / Désactivée |
| Luttes ibérique et perse | **Fusionnées** / Conservées |
| Vitesse du cycle | Lente / **Normale** / Rapide |
| Invasions des steppes | **Activées** / Désactivées |
| Dar al-Islam par l'unité | **Activée** / Désactivée |
| Journal de test | **Désactivé** / Activé |

### Fichiers du jeu de base remplacés

- `common/holdings/00_holdings.txt` : copie du fichier vanilla où les 4 quartiers islamiques sont ajoutés aux châteaux, villes et temples (sans cela, ils n'apparaissent pas dans le menu de construction). À régénérer à chaque mise à jour du jeu avec `tools/gen/v07/gen_holdings.py`.
- Des objets vanilla liés aux luttes sont redéfinis sous le même nom (fichiers `zz_oumma_v06_bridge*`), pour qu'ils lisent aussi les phases des fronts. À régénérer à chaque mise à jour avec `tools/gen/v06/gen_struggle_bridge.py`.

## Versions

| Version | Contenu |
|---|---|
| 0.8.0 | Examens, khutba, caravane du hajj et réconciliation deviennent de vraies activités ; les anciennes décisions sont cachées |
| 0.7.4 | Les quartiers islamiques apparaissent dans le menu de construction |
| 0.7.3 | Corrections trouvées en jeu ; icônes des postes Cadi et Grand mufti ; décision pour ouvrir un emplacement de quartier |
| 0.7.0 – 0.7.2 | Oulémas, califat (investiture, protecteur, anti-calife), mamelouks, route du hajj, communautés protégées par comté ; membres des mouvements visibles |
| 0.6.0 – 0.6.5 | Luttes vanilla branchées sur les fronts, quartiers, examens, mode de vie Dîn, tri des effets des luttes, revue complète |
| 0.5.4 | Audit des sociétés de chaque front, indicateurs lissés, journal des phases (importée de l'extérieur du dépôt) |
| 0.4.x | Indicateurs, mouvements, fenêtre de la situation |
| 0.2 – 0.3 | Première version complète, fronts générés depuis une table |

L'état des tests en jeu est suivi dans les guides de campagne (dossier de tests du projet) ; la 0.8.0 n'a pas encore été testée en jeu.

## Outils

- `tools/gen/v06/`, `tools/gen/v07/`, `tools/gen/v08/` : générateurs du contenu 0.6, 0.7 et 0.8 (fichiers `oumma_v0X_*` et textes FR + EN `oumma_v0X_l_*.yml`). Les retouches des fichiers 0.5.4 passent par `tools/gen/v06/patch_054.py`.
- Les générateurs plus anciens sont gelés : voir [tools/gen/FROZEN.md](tools/gen/FROZEN.md).
- `tools/gfx/` : dessin des icônes (situation, mode de vie, postes de cour, activités). Aucune texture du jeu n'est copiée.
- `tools/check/check_mod.py` et `tools/check/check_refs.py` : contrôles statiques (encodage, accolades, clés inconnues, événements et textes manquants, références). Lancer avec `CHECK_GAME=<dossier game de la version jouée>`.

## Développement

Ce dépôt est basé sur [jesec/ck3-mod-base](https://github.com/jesec/ck3-mod-base) :

- `base/game/` contient les fichiers du jeu de base. Les fichiers modifiés ici sont inclus dans le mod, et git fusionne les mises à jour de Paradox.
- `mod/` contient le contenu nouveau du mod, toujours inclus.
- `bash build.sh` construit le mod dans `out/`, puis `bash install.sh` l'installe dans le dossier des mods de CK3.

Voir [base/docs/repo.md](base/docs/repo.md) pour le détail du flux de travail.

## Licence

Le contenu du mod appartient à son auteur. Les fichiers du jeu dans `base/game/` sont la propriété de Paradox Interactive (voir [base/LICENSE-GAME-CONTENT](base/LICENSE-GAME-CONTENT)).
