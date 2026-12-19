# L06 — Intégration complète et release 0.9.0

Run du 19/12/2026, au-dessus de L05-1 (branche `claude/project-thread-7d2rtz`, PR empilée sur la PR #11). Aucun essai en jeu à la demande de Bechir : la partie **statique** est faite, la partie **runtime** (validation visuelle et campagne observateur) est préparée et reste NOT_RUN. La 0.9.0 est donc un **candidat de release**, pas une version validée.

## 1. Statique sur le mod entier

| Contrôle | Avant L06 (L05-1) | Après L06 | Remarque |
|---|---|---|---|
| `check_mod.py` | 38 erreurs, 42 avertissements | **0 erreur**, 35 avertissements | Les 38 erreurs étaient des limites du vérificateur, toutes levées en lui apprenant les familles réelles (voir §2). Contrôles négatifs faits : un nom composé ou un modificateur faussé est bien signalé. |
| `check_refs.py` | 4 erreurs | **0 erreur** | `faith:catholic` : Florin déclare les fois dans `common/religion/faith_types` ; `oumma_l04_$D$_*_modifier` : noms composés résolus par motif. |
| Avertissements restants (35) | | | Clés Vanilla absentes des exports 1.21.0 du vérificateur ; chacune relevée dans au moins un fichier de `base/game` (champs d'interaction, de holding, de CB, de secret). |
| Textes FR/EN | | 0 manquant | Clés attendues par les scripts (règles, interactions, toasts passés par `TITLE =`), 212 clés de la fenêtre GUI présentes dans les deux langues, aucune clé dans une seule langue, aucune clé en double. |
| Collisions | | aucune nouvelle | Trois fichiers Vanilla remplacés, tous voulus (`00_holdings.txt`, deux historiques de luttes). Les on_actions Vanilla ne reçoivent que des `on_actions`/`events` : aucun bloc `effect` ou `trigger` en concurrence avec Vanilla ou entre fichiers du mod. |
| Garde de la règle | | conforme | Les 6 + 3 interactions passent par `is_available` (règle comprise), les décisions L01–L03 et les on_actions L01–L03 testent la règle, les crochets L03–L05 posés dans les fichiers 0.6–0.8 sont gardés à l'appel ou dans l'effet, les lignes GUI L04/L05 n'apparaissent que si leurs variables existent. |
| Générateurs | gen_v07 en écart (E-029) | **12/12 reproduisent `mod/`** | Retouche L03-2 reportée dans `gen_v07.py`. Nouvel outil `tools/check/check_regen.py` (dossier temporaire, aucun fichier du dépôt touché). |
| Tiger 1.19.0 | 1 507 rapports sur 0.8.8 | 1 549 sur 0.9.0 | Voir §3. |

## 2. Vérificateurs étendus (sans masquer de famille)
- `check_mod.py` : définitions des `character_interactions` et `scripted_relations` ; noms engendrés par le moteur (`has/set/remove_relation_<relation>`, `add_<mode de vie>_perk_points`) ; options de toutes les règles du mod ; namespaces ; listes de variables (`variable =`, `has_variable_list =`) ; portées sauvegardées par paramètre `SAVE =` ou `saved_scopes` ; clés passées par `TITLE =` exigées en FR et EN ; noms composés `oumma_…$X$…_effect|trigger|modifier|value` exigeant au moins une définition correspondante.
- `check_refs.py` : fois de `faith_types` ; noms composés par paramètre résolus par motif au lieu d'être ignorés.

## 3. Tiger 1.19.0 (conçu pour CK3 1.19, lancé sur Vanilla 1.21.2)
Rapports nouveaux par rapport à la 0.8.8, tous classés :
| Rapport | Nombre | Classement |
|---|---|---|
| `target_source` inconnu (interactions L01) | 5 | Champ 1.21 utilisé par Vanilla (`11_gdp_merchant_interactions.txt:5178`) : retard de Tiger |
| `popular_opinion`, `prosperity_level`, `county_control_baseline` | 10 | Présents dans l'export moteur 1.21.0 (`triggers.json`) et dans 78 à 648 fichiers Vanilla : retard de Tiger |
| `prosperity_growth_factor`, « terrain all » (`all_tax_mult`) | 2 | Présents dans `modifiers.json` 1.21.0 : retard de Tiger |
| « dynamic script values are not allowed here » (points de catalyseurs L03/L04) | 11 | Même forme `{ value = N multiply = oumma_speed_mult }` que les catalyseurs depuis 0.6, dont les bascules sont observées en jeu (observateur 0.8.6) |
| `scope:oumma_l01_changed_title` non posée (on_actions L01) | 7 | Lecture dans une branche `trigger_if = { limit = { always = no } }` (paramètre littéral `TITLE_CHANGED = no`) : jamais évaluée |
| `scope:market` non posée (bilan annuel → corruption) | 2 | Chemin Vanilla `add_smuggling_ring_modifier_effect` (marché du DLC) ; même comportement que `realm_maintenance.0003` |
| `scope:target` titre/personnage dans les intrigues Vanilla et la copie `zz_oumma_v06_bridge` | ~16 à ~290 selon l'exécution | Inférence globale de Tiger sur du code Vanilla inchangé ; le nombre varie d'une exécution à l'autre sur le même mod : bruit |

Aucun rapport sur les fichiers ajoutés par L06.

## 4. Corrections L06
- **Corruption administrative (L04-2)** : `add_random_county_corruption_modifier_effect` n'a aucun appelant dans Vanilla 1.21.2 ; remplacé par `add_random_county_corruption_low_control_effect` avec la marque `corruption_event_happening`, le chemin réellement suivi par `realm_maintenance.0003` (`events/realm_maintenance_events.txt:30–52`).
- **E-029** : `gen_v07.py` reporte la puissance des mouvements L03-2 ; régénérer ne l'efface plus.
- **Version 0.9.0** : descripteur, lignes du journal d'observation (`v=0.9.0`), README (contenu, règle, versions, outils).

## 5. Préparation de la campagne observateur (NOT_RUN)
Nouveau journal annuel `oumma_l06.0001` (généré par `tools/gen/l06/gen_l06_observer.py`), actif seulement avec « Journal de test » **et** « Accords négociés » : Dar fondé et nombre de membres, titres signataires et accords vivants par nature, puis par front l'ordre politique (L03), l'état civilisationnel (L04) et le nombre de liens (L05), par paliers. Événements `dar_founded` et `dar_dissolved` écrits par L02. `analyze_observer_log.py` les lit : fondations/dissolutions (incohérence = FAIL), séquences et durées d'ordre et de civilisation par front (sous l'hystérésis = WARN, la crise peut entrer tout de suite), répartition des accords, part des années en crise (> 50 % = WARN, réglage). Les tests synthétiques couvrent les journaux incomplets et la reprise avec un Dar déjà actif. En 0.9.0, l'absence de relevés L06 ne peut passer que pour une campagne déclarée sans la règle.

## 6. Validation runtime à jouer (NOT_RUN)
Même client (Florin 1.21.2), même playset, nouvelle partie 867 avec « Accords négociés ».
1. **Chargement** : menu, lobby, règles visibles, partie lancée, `error.log` sans entrée `oumma_`.
2. **Scénarios des lots**, dans l'ordre : T01–T12 (L01), D01–D10 (L02), P01–P05 (L03-1), M01–M12 (L03-2), C01–C16 (L04), R01–R13 (L05). Corriger après chaque bloc.
3. **Visuel** : fenêtre de l'Oumma (phases, lignes Civilisation / Besoins / Réseaux et leurs infobulles), carte, interactions acceptées et refusées avec leurs motifs, décisions masquées sans la règle, succession d'un signataire, sauvegarde puis rechargement.
4. **Observateur** : 867 → 967 au moins, une fois avec la règle et une fois sans (référence 0.8.8 sur la même durée). Analyser chaque journal avec `analyze_observer_log.py debug.log --accords on --md rapport.md` ou `--accords off` selon la règle. Un relevé daté est attendu chaque année jusqu'à 967 au minimum, avec une série L06 correspondante si la règle est active. Distinguer anomalie (FAIL), conception et réglage (WARN) ; ne pas conclure sans les journaux.
5. **Critères de publication** : 0 FAIL au rapport observateur, `error.log` sans nouvelle entrée `oumma_`, scénarios bloquants T/D passés. Sinon, corriger et refaire une 0.9.x.

## 7. Migration
- « Accords négociés » est une règle de **nouvelle partie** : une sauvegarde 0.8.x se recharge avec la règle désactivée et garde le comportement 0.8.8 (toutes les nouveautés sont derrière la règle).
- Sans la règle, la 0.9.0 ne pose aucune variable `oumma_l0*`, et le cycle, les phases et les décisions 0.8.8 sont inchangés.
- Fermer le jeu avant d'installer (installer pendant que le jeu tourne le fait planter).

## 8. Archive
`ck3-oumma-release/le_destin_de_l_oumma_v0.9.0.zip` (dossier `le_destin_de_l_oumma/` = `mod/` du commit de release, plus `le_destin_de_l_oumma.mod`). Empreinte et commit dans DEV_STATE.md.
