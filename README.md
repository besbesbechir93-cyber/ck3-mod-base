# Le Destin de l'Oumma

**Version actuelle du mod : 0.16.0.**

Mod pour **Crusader Kings III** (version 1.21.*) qui donne au monde musulman des mécaniques propres et un cycle historique évolutif.

## Contenu

Aucun DLC n'est requis. Le jeu se joue en anglais ou en français (textes FR + EN).

- **Une situation cyclique** de l'Ibérie au Khorasan : des fronts régionaux, six phases (conquête et califat, coexistence, fragmentation, sultans et guerre sainte, crise, renouveau). Elle peut remplacer les luttes ibérique et perse du jeu de base : leurs effets, partisans du calife et fins passent alors sur les fronts.
- **Indicateurs et mouvements** : chaque front a 4 indicateurs (Cohésion, Autorité, Prospérité, Pression) qui pilotent les phases, et 5 mouvements (Légitimistes, Émirs, Ghazis, Oulémas, Protégés) dont on voit les membres.
- **Oulémas** : jauge d'approbation de chaque souverain musulman, paliers « Soutenu » et « Contesté », fatwa hostile sous 10.
- **Califat vivant** : légitimité du calife, investiture, protecteur du calife, calife rival, guerre de légitimité.
- **Mamelouks** : achat de jeunes garçons, formation, coup d'État à la mort du maître.
- **Hajj** : choix de la route, événements de voyage, retour ; communautés protégées par comté ; waqfs ; écoles juridiques.
- **Quartiers islamiques** (districts) : madrasa, souk, mosquée-waqf, ribat, plus une décision pour ouvrir un emplacement dans une ville pleine.
- **Mode de vie Dîn** (7ᵉ mode de vie, 3 arbres) et traits de savant et de cavalier (Hafiz, Talib, Faqih, Mujtahid, Faris, Muʿallim), avec un vrai secret de diplôme acheté.
- **Activités** (menu Activities), sans DLC :
  - *Majlis al-ʿIlm* : les invités qui choisissent « Passer l'examen » passent les épreuves comme aux examens impériaux du jeu de base : place, copie, tricherie, puis remise de l'ijâza ; option « Grand majlis du calife ».
  - *Épreuve de furusiyya* : équitation, arc, tactique.
  - *Khutba du vendredi* : le nom cité (calife, protecteur, soi-même, personne) change la légitimité du calife et l'approbation des oulémas.
  - *Caravane du hajj* : le groupe voyage jusqu'à La Mecque et devient hajji.
  - *Conseil de réconciliation* : paix blanche possible entre musulmans en guerre.
- **Grand émir** : un vassal puissant peut dominer le calife par la fenêtre de partage du pouvoir du jeu, prendre la charge par la guerre et changer de calife.
- **Politique du royaume** : cinq politiques dans la fenêtre du royaume, chacune contente un groupe et en fâche un autre (hommes de guerre, savants, gouverneurs). Les mécontents forment une faction et peuvent se révolter.
- **Iqta** : l'impôt d'un comté paie les cavaliers d'un soldat, qui voudra un jour garder la terre.
- **Rayonnement, Dar al-Islam par l'unité, invasions des steppes, commerce et caravanes, chronique régionale.**

### Accords négociés (0.9, règle de nouvelle partie)

Avec la règle « Accords négociés », le cycle repose sur des accords réels plutôt que sur des statistiques :

- **Accords politiques** : reconnaissance et investiture par le calife, mandat de protection défensif (le protecteur est appelé dans les guerres défensives du calife), soutiens à un projet de Dar al-Islam ; chaque accord est signé par titre, coûte au succès, se renouvelle à la succession et se rompt proprement.
- **Dar al-Islam politique** : fondé par décision quand le projet a ses soutiens, l'appui califal et la moitié des fronts musulmans éveillés ; hégémonie politique avec Arabie, Perse, Maghreb et Hispanie de jure dès le départ, sans changement de foi, membres engagés 20 ans, appels mutuels, tension puis dissolution, refondation possible.
- **Grand Dar al-Islam** : entrées négociées ou califales par vassalisation, guerres et héritages natifs. La proclamation exige l’Arabie, la Perse, le Maghreb et l’Hispanie sous une même autorité effective pendant deux bilans. Après une succession, l’héritier peut confirmer les garanties du royaume. Les pactes avec les indépendants restent séparés de la vassalité.

- **Ordre politique par front** : califal, sultanal ou sans allégeance selon les accords des souverains du front ; mouvements comptés comté par comté sans doublon ; six actions de phase concrètes (jihad, appel aux autres fronts, trêve d'union, grande foire…).
- **Civilisation** : six domaines mesurés par front (administration, militaire, économie, savoir, religion et justice, cohésion sociale), état expansion / apogée / déclin / crise / reconstruction, besoins non satisfaits avec coûts, risques et prérogatives.
- **Réseaux entre fronts** : commerce entre voisins, hajj, savants et accords créent des liens ; la crise d'un partenaire ou une route coupée par la guerre touche d'abord les fronts liés.

Sans cette règle, la partie se joue comme en 0.8.8. Elle se choisit au lancement : une partie sauvegardée ne peut pas l'activer.

### Règles de partie (onglet Saveur)

| Règle | Options (défaut en gras) |
|---|---|
| Situation | **Activée** / Désactivée |
| Luttes ibérique et perse | **Fusionnées** / Conservées |
| Vitesse du cycle | Lente / **Normale** / Rapide |
| Invasions des steppes | **Activées** / Désactivées |
| Dar al-Islam par l'unité | **Activée** / Désactivée |
| Journal de test | **Désactivé** / Activé |
| Accords politiques (0.9) | **Décisions historiques** / Accords négociés |

### Fichiers du jeu de base remplacés

- `common/holdings/00_holdings.txt` : copie du fichier vanilla où les 4 quartiers islamiques sont ajoutés aux châteaux, villes et temples (sans cela, ils n'apparaissent pas dans le menu de construction). À régénérer à chaque mise à jour du jeu avec `tools/gen/v07/gen_holdings.py`.
- Des objets vanilla liés aux luttes sont redéfinis sous le même nom (fichiers `zz_oumma_v06_bridge*`), pour qu'ils lisent aussi les phases des fronts. À régénérer à chaque mise à jour avec `tools/gen/v06/gen_struggle_bridge.py`.

## Versions

| Version | Contenu |
|---|---|
| 0.16.0 | Récits des comtes et ducs, des frontières, des confréries et de la vie de cour ; corrections des récits de Cordoue, du prétendant au califat et de la marche fatimide sur l’Égypte |
| 0.9.0 | Refonte par lots L01–L05 sous la règle « Accords négociés » : accords politiques, Dar al-Islam politique, ordre politique et mouvements, couche civilisationnelle, réseaux entre fronts ; journal d'observation des couches et contrôles d'intégration (L06) |
| 0.8.1 – 0.8.8 | Corrections en jeu, campagne observateur, phases d'au moins 10 ans |
| 0.8.0 | Examens, khutba, caravane du hajj et réconciliation deviennent de vraies activités ; les anciennes décisions sont cachées |
| 0.7.4 | Les quartiers islamiques apparaissent dans le menu de construction |
| 0.7.3 | Corrections trouvées en jeu ; icônes des postes Cadi et Grand mufti ; décision pour ouvrir un emplacement de quartier |
| 0.7.0 – 0.7.2 | Oulémas, califat (investiture, protecteur, calife rival), mamelouks, route du hajj, communautés protégées par comté ; membres des mouvements visibles |
| 0.6.0 – 0.6.5 | Luttes vanilla branchées sur les fronts, quartiers, examens, mode de vie Dîn, tri des effets des luttes, revue complète |
| 0.5.4 | Audit des sociétés de chaque front, indicateurs lissés, journal des phases (importée de l'extérieur du dépôt) |
| 0.4.x | Indicateurs, mouvements, fenêtre de la situation |
| 0.2 – 0.3 | Première version complète, fronts générés depuis une table |

La version 0.16.0 exige une nouvelle partie. Voir [l’état de la validation](HANDOFF.md) et le [guide de campagne](tests/campagne-lots-0.9.1.md).

## Outils

- `tools/gen/v06/`, `tools/gen/v07/`, `tools/gen/v08/` : générateurs du contenu 0.6, 0.7 et 0.8 (fichiers `oumma_v0X_*` et textes FR + EN `oumma_v0X_l_*.yml`). Les retouches des fichiers 0.5.4 passent par `tools/gen/v06/patch_054.py`.
- Les générateurs plus anciens sont gelés : voir [tools/gen/FROZEN.md](tools/gen/FROZEN.md).
- `tools/gfx/` : dessin des icônes (situation, mode de vie, postes de cour, activités). Aucune texture du jeu n'est copiée.
- `tools/check/check_mod.py` et `tools/check/check_refs.py` : contrôles statiques (encodage, accolades, clés inconnues, événements et textes manquants, références). Lancer avec `CHECK_GAME=<dossier game de la version jouée>`.
- `tools/check/check_regen.py` : relance chaque générateur non gelé dans un dossier temporaire et vérifie qu'il reproduit `mod/` à l'identique.
- `tools/gen/l05/gen_l05.py` (aiguillages des réseaux) et `tools/gen/l06/gen_l06_observer.py` (journal annuel des couches L01–L05) : à relancer après tout ajout de front.
- `tools/test/analyze_observer_log.py` : lit `debug.log` d'une campagne observateur (règle « Journal de test ») et produit le rapport, couches L01–L05 comprises.

## Développement

Ce dépôt est basé sur [jesec/ck3-mod-base](https://github.com/jesec/ck3-mod-base) :

- `base/game/` contient les fichiers du jeu de base. Les fichiers modifiés ici sont inclus dans le mod, et git fusionne les mises à jour de Paradox.
- `mod/` contient le contenu nouveau du mod, toujours inclus.
- `bash build.sh` construit le mod dans `out/`, puis `bash install.sh` l'installe dans le dossier des mods de CK3.

Voir [base/docs/repo.md](base/docs/repo.md) pour le détail du flux de travail.

## Licence

Le contenu du mod appartient à son auteur. Les fichiers du jeu dans `base/game/` sont la propriété de Paradox Interactive (voir [base/LICENSE-GAME-CONTENT](base/LICENSE-GAME-CONTENT)).
