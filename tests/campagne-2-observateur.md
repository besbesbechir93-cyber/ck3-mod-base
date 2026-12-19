# Campagne de test 2 : mécaniques en mode observateur

**Mod :** Le Destin de l'Oumma 0.9.0 corrigée · **Jeu :** CK3 Florin 1.21.2
**But :** laisser l'IA jouer 200 ans sans intervention et vérifier, à partir du journal, que le cycle tourne : chaque front change de phase, l'Oumma s'unit et se divise de temps en temps, le Dar al-Islam peut être fondé, et l'IA utilise les mécaniques.
**Votre temps :** environ 20 min de mise en place, puis la partie tourne seule (1 à 3 h selon la machine), puis 5 min d'analyse.

---

## Principe

Quand la règle **« Le Destin de l'Oumma : journal de test »** est sur **Activé**, le mod écrit dans `logs/debug.log` :

- au démarrage, une ligne par contrôle (`check=…|status=PASS` ou `FAIL`) : situation lancée, luttes vanilla arrêtées, fronts de base présents ;
- **chaque année**, une photo : phase et stabilité de chaque front, Unité, légitimité du calife, Oumma unie ou non, Dar al-Islam détenu ou non, nombre de waqfs, invasions, révoltes, et nombre de souverains IA qui utilisent cadi, mufti, waqf, mamelouks ;
- à chaque changement de phase et chaque invasion, une ligne d'événement.

Le script `tools/test/analyze_observer_log.py` lit ce journal et dit ce qui passe ou échoue.

## 1. Mise en place

| # | Action |
|---|---|
| 1.1 | Mod seul dans le lanceur, `-debug_mode` actif (comme la campagne 1). |
| 1.2 | Archiver les journaux précédents dans un dossier séparé avant chaque lancement. |
| 1.3 | Nouvelle partie, départ **867**. Règles > Saveur : activer Journal de test, laisser la préparation du Dar désactivée et choisir Accords négociés pour OBS-A ou Décisions historiques pour OBS-B. |
| 1.4 | Choisir n'importe quel personnage, lancer. Ouvrir la console (touche `²` sur clavier AZERTY, `` ` `` sur QWERTY) et taper `observe`. Fermer la console. |
| 1.5 | Mettre la vitesse 5 et ne plus toucher au jeu. Désactiver la pause automatique sur les événements si elle se déclenche. |
| 1.6 | **Point de contrôle à 5 minutes** : ouvrir `debug.log` et chercher `OUMMA|`. On doit voir `event=RUN_START` puis des `check=…|status=PASS`. Si rien : arrêter et m'envoyer les deux journaux. |

## 2. Pendant la partie (facultatif)

Toutes les ~50 années de jeu, ouvrir la fenêtre de la situation et faire une capture. Cela me permet de comparer ce qu'affiche l'interface avec ce que dit le journal.

## 3. Arrêt

Laisser tourner jusqu'en **1067** (200 ans). Si c'est trop long, s'arrêter au minimum en **967** (100 ans), en le précisant. Quitter le jeu **proprement** (menu > Quitter) pour que le journal soit complet.

## 4. Analyse

Depuis le dossier du dépôt :

```bash
python3 tools/test/analyze_observer_log.py "chemin/vers/logs/debug.log" --accords on --md rapport-campagne-2.md
```

Utiliser `--accords off` pour la campagne sans « Accords négociés ». Sans date `RUN_START`, `--start` indique l'année de départ des 100 ans à vérifier. Le script affiche et enregistre un rapport. Renvoyez-moi `rapport-campagne-2.md`, `debug.log`, `error.log` et vos captures.

## 5. Critères

| Critère | Cible | Source |
|---|---|---|
| Situation lancée, luttes arrêtées, 6 fronts | tous PASS | contrôles de départ |
| Phases distinctes par front | au moins 3 en 200 ans | photo annuelle |
| Durée d'une phase | au plus 80 ans | photo annuelle |
| Oumma unie | 0 à 2 fois en 200 ans | photo annuelle |
| Dar al-Islam fondé | dans 30 à 60 % des parties | à juger sur plusieurs parties |
| Valeurs hors plage (`FAIL_…`) | aucune | toutes lignes |
| L'IA utilise chaque mécanique | au moins 1 souverain pour cadi, mufti, waqf, mamelouks | dernière photo (avertissement sinon) |
| `error.log` | aucune ligne `oumma` | fichier |

## 6. Variantes (si le temps le permet)

| Partie | Réglage | Ce qu'on regarde |
|---|---|---|
| B | Départ **1066** | Phases historiques de départ cohérentes (Seldjoukides, Reconquista), invasions de 1045–1070 au Maghreb. |
| C | Vitesse du cycle **Rapide** | Plus de changements de phase, sans phase de moins de 5 ans en série. |
| D | Luttes **Conservées** | Les luttes vanilla tournent à côté de la situation sans erreur. |

## Limites connues

- Les valeurs sont journalisées par tranches (ex. `unity=40+`), car le moteur n'écrit que du texte fixe dans `debug.log`.
- Le Dar al-Islam se juge sur plusieurs parties : une seule partie ne suffit pas à valider la cible de 30 à 60 %.
- Le script ne lance pas le jeu ; il lit seulement le journal que vous produisez.
