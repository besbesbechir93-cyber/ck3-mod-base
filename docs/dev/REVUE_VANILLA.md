# Revue du mod face aux mécaniques vanilla

Principe : reprendre un objet vanilla quand il existe, ne garder un système maison que si le jeu de base n'offre rien d'équivalent sans DLC imposé. Lecture du code, sans essai en jeu.

## Déjà fondé sur le vanilla

| Partie | Objet vanilla utilisé |
|---|---|
| Fronts et phases | Struggles, catalyseurs, phases |
| Examens, majlis, khutba, sulh, caravane du hajj | Activités |
| Offices | Titres sans terres, succession par nomination |
| Gouverneurs et hégémon | Gouvernement administratif, influence, trésor |
| Quartiers, waqf, madrasas | Districts et bâtiments |
| Intrigues, revendications, guerres | Schemes, casus belli, secrets |
| Titres du Dar et de l'hégémon | Titres et vassalité natifs |

## Rapproché du vanilla dans cette révision

| Avant | Maintenant |
|---|---|
| Mérite maison de 0 à 100 | Mérite natif, ses niveaux et ses seuils de rang (5 pour un royaume, 7 pour un empire) |
| Ijâza : compétences et aptitudes seulement | Mérite et rang maximal en plus, sur le principe des examens impériaux |
| Officiers exclus des examens | Officiers invités et candidats |
| Batailles sans effet sur la carrière | Valeur vanilla des commandants méritants |
| Légitimité du calife isolée | Reliée dans les deux sens à la légitimité native |
| Votes payés en prestige | Influence dans un royaume administratif, prestige sinon |
| Localités payées en or | Trésor, ou or sans trésor |

### Mérite des diplômes

| Diplôme | Mérite total | Rang maximal | Siège accessible |
|---|---|---|---|
| Aucun | 0 | 3 | Duché |
| Talib | 500 | 4 | Duché |
| Faqih | 1500 | 5 | Royaume |
| Mujtahid | 3500 | 7 | Empire |
| Faris | 750 | 5 | Royaume |
| Muallim | 2750 | 7 | Empire |

Le versement est unique : seule la différence avec le diplôme précédent est payée. Il n'a lieu que si le gouvernement du personnage utilise le mérite.

## Gardé en système propre

| Partie | Raison |
|---|---|
| Accords, Dar fondateur, socle de 421 comtés | Les confédérations vanilla ne couvrent pas une union de souverains de rangs différents |
| Approbation des oulémas | Aucun corps savant équivalent hors du clergé |
| Mouvements | Ceux du cycle dynastique dépendent d'un DLC et d'une hégémonie |
| Communautés dhimmies | Une province vanilla n'a qu'une foi |
| Coup des mamelouks | Aucun équivalent sans faction |
| Missions, blâmes | Les contrats vanilla visent les aventuriers sans terres |
| Rangs de Localités | Effets portés par des modificateurs natifs, seul le registre est maison |

## Choix à connaître

- L'hégémon et les gouverneurs civils gardent l'influence. Leur donner aussi le mérite changerait la fenêtre d'administration et masquerait des interactions vanilla.
- Le drapeau `government_has_merit` n'est pas posé : il retire des lois de succession et change le conseil.
- Un siège de royaume ou d'empire reste libre d'accès si aucun officier n'est promouvable.
