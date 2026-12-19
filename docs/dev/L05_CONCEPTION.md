# L05 — Réseaux interrégionaux

## L05-1 : graphe des liens, flux réels et propagation (implémenté, non testé en jeu)
Run du 19/12/2026, au-dessus de L04-2. Actif seulement sous la règle **Accords négociés** ; sans elle, aucune variable `oumma_l05_*` n'est posée et le cycle est inchangé.

### Vérification des primitives natives (avant promesse)
- **Routes commerciales Florin** (`any_trade_route`, `trade_market`, `on_trade_route_created` dans `common/on_action/trade_on_actions.txt`) : réservées au DLC *Silk and Silver* (`has_gdp_dlc_trigger` → `has_dlc_feature = silk_and_silver`, `scripted_triggers/00_has_dlc_scripted_triggers.txt:122`). Règle du projet : pas de DLC exigé. Elles ne sont donc **pas** utilisées ; le commerce est mesuré sans DLC (voir plus bas).
- **Routes Florin** (`common/roads/road_types/00_base_roads.txt`, `02_sea_roads.txt`) : jeu de base, sans garde DLC, mais elles décrivent la qualité des trajets d'une province, pas des échanges entre régions ; elles ne sont pas lues en L05 et aucune représentation carte n'est promise.
- Voisinage réel : `every_neighboring_and_across_water_top_liege_realm_owner` (28 usages Vanilla, portée personnage), qui inclut les voisins par la mer.
- Accès direct à une sous-région par sa clé : `situation:…situation_sub_region:<clé>` (`10_dlc_tgp_silk_road_scripted_effects.txt:397`). Listes de flags : `add_to_variable_list = { … target = flag:… }` (`10_dlc_tgp_dynastic_cycle_scripted_effects.txt:867`). Année courante en valeur : `value = current_year` (`gdp_merchant_scripted_effects.txt:1232`).

### Principe
Un **lien** relie deux fronts quand des échanges réels ont eu lieu entre eux, jamais par la seule distance. Chaque front garde la vue complète de ses liens (variables `oumma_l05_*_<clé du partenaire>`) ; chaque échange est écrit par un seul appel, en sortie chez l'émetteur et en entrée chez le receveur. Les noms de variables CK3 étant littéraux, les aiguillages par clé sont générés depuis la table des fronts (`tools/gen/l05/gen_l05.py` → `oumma_l05_generated_effects.txt`).

| Flux | Source réelle | Sens et montant |
|---|---|---|
| Commerce | Souverains suprêmes musulmans (duc ou plus) dont la capitale est dans un front éveillé, et leurs voisins (terre et mer) dont la capitale est dans un autre front | Chaque souverain envoie 0,5 par an (+0,5 si sa capitale a un souk, un caravansérail ou un marché). Le voisin envoie les siens dans sa propre passe s'il est lui-même traité, sinon la même passe écrit son envoi : chaque couple compte une fois dans chaque sens. En guerre l'un contre l'autre : aucun échange, **route coupée** |
| Hajj | Retour d'un pèlerin (`oumma_hajj.0010`, hajj Vanilla et caravane 0.8) | Front du pèlerin → front de La Mecque : 1 (caravane : 2). Routes de Damas et du Caire : +0,5 vers l'Égypte et le Levant traversés |
| Savants | Savant ramené du hajj (`oumma_v07_hajj_scholar_effect`) ; auditeur d'un majlis venu d'un autre front | Front de La Mecque → front du pèlerin : 1 ; front de l'auditeur → front de l'hôte : 0,5 |
| Accords | Registre L01 (`oumma_l01_titles`) : reconnaissance, protection, soutien au projet Dar, membre du Dar, vivants | Recalculés chaque année : 1 par accord entre souverains de deux fronts différents, des deux côtés |

Les flux décroissent de 30 % par an (stock, pas d'historique) ; un lien garde sa première et sa dernière année d'activité. Il s'efface après 10 ans sans activité et sous le poids minimal.

### Poids, aller-retour, exposition
- Poids d'un lien = (envois + réceptions) × 1 si les deux sens dépassent 0,1, sinon × 0,5 ; + 2 par accord vivant.
- Lien compté : poids ≥ 0,5. Exposition du front = somme des poids.

### Propagation (rupture et ouverture)
Chaque lien porte l'état civilisationnel L04 du partenaire : expansion ou apogée +1, sans bilan +0,5, reconstruction 0, déclin −0,5, crise −1 ; route coupée par la guerre : −1 pour le commerce. Les effets nets du front, en part du besoin du domaine L04 :

| Domaine L04 | Flux | Par unité | Borne |
|---|---|---|---|
| Économie | commerce (× aller-retour) | 1 % | ±15 % |
| Savoir | savants | 5 % | ±15 % |
| Religion et justice | hajj | 3 % | ±10 % |

Ils s'appliquent à la capacité du domaine au **bilan L04 suivant** (`oumma_l04_dim_network_effect`) : la crise d'un partenaire ou une route coupée touche d'abord les fronts liés, en proportion de leur exposition. Un retard d'un an est voulu : chaque front lit l'état des autres une fois établi, sans dépendre de l'ordre de parcours.

### Éveil et sommeil des 45 fronts
- Un front en sommeil dont l'exposition atteint 6 est examiné chaque année (au lieu d'une chance sur cinq) ; le seuil de bannière pour s'éveiller ne change pas.
- Un front éveillé (hors fronts de base) dont l'exposition atteint 6 ne s'endort qu'à la moitié du seuil de sommeil.

### Ordre annuel
Bilan de chaque front (L03, L04) → passe réseau (`oumma_l05_network_yearly_effect`) : 1. accords du registre, 2. commerce des fronts éveillés, 3. poids, exposition, effets nets et décroissance de chaque lien → unité et hégémon.

### Interface
Ligne « Réseaux : N lien(s), dont M aller-retour » sous la ligne Civilisation de la fenêtre de l'Oumma, avec une infobulle : liens nouveaux, exposition, part de chaque flux, accords, partenaires en crise, routes coupées, effets nets au prochain bilan. La liste nommée des partenaires et la carte des liaisons attendent la preuve des bindings GUI (pas de liste de flags itérable prouvée en GUI).

### Écrivain et performance
Écrivain unique `oumma_l05_effects.txt` (+ aiguillages générés). Une passe unique d'étiquetage (chaque comté des fronts reçoit `oumma_l05_front`, géographie fixe). Par an : le registre L01 (une entrée par accord), les capitales des souverains suprêmes des fronts éveillés et leurs voisins, puis 45 tests de variable par front. Aucun parcours de personnages ni de paires de fronts. Coût dominant : aiguillage de 45 branches par échange écrit.

### Limites connues
- Le commerce mesure le voisinage pacifique de royaumes qui ont des marchés, pas des caravanes simulées. Les routes natives (DLC) pourront s'y ajouter plus tard derrière une garde DLC.
- Les accords comptent le lien politique mais ne propagent ni crise ni prospérité (L03 les traite déjà).
- Hajj : seuls les retours passant par `oumma_hajj.0010` (route choisie au départ) sont comptés.
- Seuils et montants de prototype.

### Scénarios d'essai (non exécutés)
| ID | Scénario | Attendu |
|---|---|---|
| R01 | Nouvelle partie avec la règle, 2 ans | Ligne « Réseaux » sur les fronts liés ; error.log sans entrée `oumma_l05` ; comtés étiquetés une fois |
| R02 | Deux souverains musulmans voisins dans deux fronts éveillés | Commerce dans les deux sens, lien aller-retour, montants non doublés (0,5 ou 1 par sens et par an) |
| R03 | Souverain musulman voisin d'un royaume chrétien d'un front en sommeil | Les deux sens écrits par la seule passe du front éveillé |
| R04 | Guerre entre ces deux voisins | Route coupée l'année de la guerre ; Économie du front lié en baisse au bilan suivant |
| R05 | Partenaire commercial en crise L04 | Effet économie négatif chez les fronts liés seulement, proportionnel au lien |
| R06 | Hajj par Damas puis retour | Lien pèlerinage vers le front de La Mecque et transit vers l'Égypte et le Levant ; savant éventuel dans l'autre sens |
| R07 | Caravane du hajj (activité 0.8) | Flux 2 vers le front de La Mecque |
| R08 | Auditeur d'un autre front à un majlis | Flux savant 0,5 vers le front de l'hôte |
| R09 | Mandat de protection entre souverains de deux fronts | Accord compté des deux côtés ; disparaît l'année où l'accord n'est plus vivant |
| R10 | Front en sommeil très lié | Examiné chaque année ; front éveillé très lié qui ne s'endort qu'à la moitié du seuil |
| R11 | Lien sans activité 10 ans | Variables du lien effacées |
| R12 | Règle désactivée | Aucune variable `oumma_l05_*` ; éveil/sommeil et bilans 0.8.8 inchangés |
| R13 | Sauvegarde puis rechargement | Liens, années et stocks conservés |
