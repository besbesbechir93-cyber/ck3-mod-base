# Le Destin de l'Oumma

Mod pour **Crusader Kings III** (version 1.21.*) qui donne au monde musulman des mécaniques propres et un cycle historique évolutif.

## Contenu prévu

- **Une situation cyclique** de l'Ibérie au Khorasan, en six fronts et six phases : conquête et califat, coexistence, fragmentation, sultans et guerre sainte, crise, renouveau. Elle remplace les luttes ibérique et perse du jeu de base et intègre Byzance et les chrétiens.
- **L'unité de l'Oumma** : quand elle est assez haute, tous les fronts agissent ensemble.
- **Des mécaniques indépendantes** : cadis et oulémas, waqfs, califat vivant, mamelouks, hajj et savants, communautés protégées, écoles juridiques.

Aucun DLC n'est requis.

## État

En développement. Version 0.1.0 : structure du mod seulement.

## Développement

Ce dépôt est basé sur [jesec/ck3-mod-base](https://github.com/jesec/ck3-mod-base) :

- `base/game/` contient les fichiers du jeu de base. Les fichiers modifiés ici sont inclus dans le mod, et git fusionne les mises à jour de Paradox.
- `mod/` contient le contenu nouveau du mod, toujours inclus.
- `bash build.sh` construit le mod dans `out/`, puis `bash install.sh` l'installe dans le dossier des mods de CK3.

Voir [base/docs/repo.md](base/docs/repo.md) pour le détail du flux de travail.

## Licence

Le contenu du mod appartient à son auteur. Les fichiers du jeu dans `base/game/` sont la propriété de Paradox Interactive (voir [base/LICENSE-GAME-CONTENT](base/LICENSE-GAME-CONTENT)).
