# Essais des six lots (candidat 0.9.1)

Base : branche `claude/project-thread-j9x95o`. À jouer après la validation de la 0.9.0, sur une **nouvelle partie** et avec le jeu fermé pendant l'installation. Rien de ce qui suit n'a encore été joué.

Règles : Accords négociés et Journal de test activés. Garder une sauvegarde avant chaque scénario. Mettre `debug.log` et `error.log` de côté après chaque partie. Les traces sont de la forme `OUMMA|v=0.9.1|event=…`.

## 0. Chargement

`error.log` ne doit citer aucun fichier `oumma_`, surtout les modificateurs, les intrigues et le casus belli de la couronne.

## 1. Dar fragile

| Action | Attendu | Trace |
|---|---|---|
| Perdre le socle, attendre le bilan | Tension en hausse, fondation relue | `grand_dar_foundation_lost` |
| Rester cinq ans avec un socle incomplet après la proclamation | Proclamation perdue, unification à refaire | `grand_dar_proclamation_lost` |
| Refuser trois demandes d'aide en cinq ans | Les membres peuvent partir | `grand_dar_help_refused` |
| Hégémon non musulman pendant deux ans | Dissolution, sauf retour à l'islam | `grand_dar_faith_left` |
| Différer la confirmation des chartes | Conséquence annoncée dans l'infobulle | |

## 2. Réformes par étapes

Avec une région du socle, puis deux, puis trois, chaque réforme s'ouvre au seuil annoncé. L'Administration califale exige toujours la proclamation. Lire les motifs de blocage avant chaque seuil.

## 3. Carrières

À jouer en premier, sur la configuration de DLC habituelle : tout le mérite en dépend.

| Action | Attendu | Trace |
|---|---|---|
| Nommer un premier commandant après la séparation | Son gouvernement devient « Service du Dar », il a au moins 1000 de mérite, et l'infobulle de l'atlas l'affiche | `caliphal_service_merit_active` |
| Nommer un courtisan qui a déjà une ijâza | Le mérite du diplôme s'ajoute à la nomination : 500, 1500 ou 3500 en science, 750 ou 2750 en furusiyya | |
| Inviter un officier à un majlis ou à une furusiyya | Il passe l'épreuve comme candidat. Réussite : le mérite monte et le rang maximal aussi | |
| Révéler une fausse ijâza d'officier | Le trait et le mérite du diplôme disparaissent | |
| Gagner une bataille avec un commandant du Dar | Il gagne du mérite selon la règle des gouverneurs militaires vanilla | |
| Laisser passer un bilan sans rien faire | Le mérite de l'ijâza n'est pas versé une seconde fois | |
| Jouer un gouverneur au moment de la séparation | Au bilan suivant, il passe au « Service du Dar », garde ses titres, ses lois, son domaine et son influence, et reçoit 1000, 2000, 5500 ou 12000 de mérite selon son rang, dans la limite de son plafond | `caliphal_service_merit_active` à partir du royaume |
| Avec ce gouverneur, briguer un poste et soutenir un candidat | Les candidatures par influence restent ouvertes, le mérite apparaît dans le score. L'emprunt de troupes n'est plus proposé | |
| Avant puis après la quatrième réforme, nommer une personne sans terre à un gouvernorat tenu par un gouverneur, puis par l'hégémon | Elle devient gouverneur administratif ou au Service du Dar, jamais féodale | |
| Même période, ouvrir la liste des candidats d'un titre de l'hégémon | Les gouverneurs et officiers du Service du Dar y figurent | |
| Ce gouverneur hérite de la couronne du Dar | Il quitte le service puis retrouve le gouvernement de l'hégémon | |
| Révoquer le dernier office d'un personnage | S'il reste souverain sans terre du Dar, il reprend le gouvernement administratif | |
| Confier une mission à un commandant, à un cadi et à un gouverneur | La liste ne montre que les comtés en difficulté du ressort, envoi impossible sans choix. Le comté choisi et l'objectif sont visibles dans l'atlas | `caliphal_mission_given` |
| Attendre trois ans | +750 de mérite, ou −300 et un blâme. Un gouverneur gagne aussi de l'influence | `caliphal_mission_succeeded`, `caliphal_mission_failed` |
| Promouvoir au niveau de mérite 5 (royaume) ou 7 (empire) après cinq ans | Nouvelle charge reçue, ancienne vacante, jamais les deux perdues | `caliphal_officer_promoted` |
| Nommer à un siège de royaume alors qu'un officier est promouvable | L'atlas ne propose que les officiers promouvables. Le nommé quitte son ancien siège | `caliphal_officer_promoted` |
| Même nomination sans aucun officier promouvable | Les courtisans éligibles sont proposés, le poste n'est jamais bloqué | `caliphal_military_commander_appointed` |
| Mort du titulaire d'un siège de royaume, avec un officier promouvable | Le siège devient vacant puis revient à l'officier, pas à l'héritier natif | |
| Révoquer sans faute | −30 d'opinion de l'officier, −15 du chef de maison, retour interdit cinq ans | `caliphal_officer_dismissed` |
| Étendre une compétence dès le niveau de mérite 3 | Comtés voisins servis pendant cinq ans | `caliphal_jurisdiction_extended` |
| Laisser passer deux bilans | Le même commandant garde sa charge (E-037) | |

## 4. Maisons, couronne et phases

| Action | Attendu | Trace |
|---|---|---|
| Ouvrir un vote | 250 de prestige, gratuit pour l'investiture | |
| Perdre un vote | Trois ans avant un nouveau vote | `caliphal_vote_rejected` |
| Courtiser une maison | Envoi impossible sans contrepartie choisie ; charge promise due sous deux ans | `caliphal_house_courted` |
| Lancer les deux intrigues | Issue réussie, échouée et découverte | `caliphal_house_scheme_resolved`, `caliphal_officer_scheme_resolved` |
| Revendiquer la couronne à 40 % de soutien | L'hégémon cède, dédommage ou refuse | `grand_dar_crown_transferred`, `grand_dar_crown_war` |
| Gagner la guerre, puis la perdre, puis paix blanche | Un seul titulaire, vassaux conservés, aucune guerre orpheline | |
| Deux déficits sur trois bilans | Phase non entretenue, poussée vers la Fragmentation ou la Crise | |

Jouer la revendication avec un prétendant vassal direct et avec un prétendant indépendant.

## 5. Localités

Avec un gouvernement administratif, une consultation des maisons coûte 150 d'influence, et la ville impériale comme l'extension puisent dans le trésor. L'investiture reste gratuite.

Vérifier dans l'infobulle du comté les effets de chacun des cinq rangs. Après la réforme pilote, étendre le registre à un second duché choisi dans la liste de la décision (seuls les duchés entièrement tenus par le Dar et non inscrits y figurent, y compris ceux dont le titre n'est pas créé ; 150 or, deux ans d'attente, trace `caliphal_localities_extended`), y faire monter une ville, puis dissoudre le Dar : le registre se ferme et les effets disparaissent.

## 6. Interface

La ligne « Priorité » de la fenêtre nomme un domaine en français et en anglais, sans clé brute. Son infobulle « En bref » donne l'âge de la phase, les déficits et la conduite à tenir. Un refus d'invitation ou d'entrée affiche chaque condition sur sa propre ligne.

## 7. Cent ans d'observation

1. Partie « mécaniques » de 867 à 967, avec le scénario observateur, puis `python3 tools/test/analyze_observer_log.py debug.log --campagne mecaniques`. Les absences de la section 0.9.1 sont à jouer à la main.
2. Partie « équilibre » sans scénario ni initiative renforcée.
3. Noter tous les dix ans la durée d'une année à vitesse 5, la taille de la sauvegarde et la mémoire. Comparer avec la même partie en 0.9.0. Un écart de plus de 10 % est à examiner.

« Accords négociés » ne passe activé par défaut que si les sections 0 à 6 sont bonnes et que ces deux parties se terminent sans erreur répétée.
