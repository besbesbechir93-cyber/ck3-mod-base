# 0.10 — Cycle unique de l'Oumma

Décision de Malek (23 décembre 2026) : un seul cycle pour toute l'Oumma, des régions qui suivent les titres d'empire, et un tri des mécaniques. Le plan approuvé remplace les 45 fronts qui avaient chacun leur phase. Il faut commencer une nouvelle partie.

## Qui porte quoi

| Objet | Contenu |
|---|---|
| Sous-région sans terre `oumma_cycle` (variable `oumma_is_cycle`) | phase, points de phase, cinq mouvements, ordre politique, état, histoire |
| Régions `oumma_front_<empire>` | stabilité, six domaines, gardien, liens de commerce et de pèlerinage |

Le mot « front » reste dans les noms internes. Il veut dire « région ». La phase d'une région est une copie de celle du cycle, corrigée au bilan annuel (`oumma_cycle_resync_effect`).

Régions de départ : Perse, Arabie, Turan, Maghreb, Hispanie. Tout autre empire, Byzance comprise, devient une région quand un quart de ses comtés passe sous bannière musulmane.

## Règles

- **Points de phase.** 600 points pour changer de phase. Chaque cause compte une fois par an, avec deux causes d'événement au plus par an. Les bilans annuels donnent des points à partir de la cinquième année. La fondation du Dar (600) et la perte de l'hégémon (360) sont hors plafond.
- **Premier réglage** (observation 867-928, commit 38709ebd). Six changements en 61 ans, tous vers la dixième année, et seulement entre Fragmentation, Crise et Sultans. De 899 à 904, l'ordre était califal et la civilisation en reconstruction, mais les guerres avaient déjà rempli la Crise. Les événements pèsent donc moins et les bilans plus tôt. L'état de crise ne vient plus d'une baisse d'un seul point.
- **Second réglage** (observation 867-928, commit 65bfc4f39). Quatre changements de 9 à 17 ans, toujours entre Fragmentation et Crise : l'ordre restait émiral et la croissance ne rapportait aucun point. Une civilisation qui se relève pendant la Crise mène maintenant au Renouveau. Un royaume d'au moins 30 comtés sans calife reconnu compte comme sultanal. Un ordre s'établit à 30 % (60 % sans allégeance), l'unité forte à 55, et la Coexistence demande 5 % de communautés non musulmanes.
- **Troisième réglage** (observation 867-967 avec les lots de la PR 14). Neuf changements entre quatre phases (Fragmentation, Coexistence, Califat, Sultans), chacune de 9 à 12 ans : encore trop court et trop régulier. Le seuil passe à 600 points, soit 15 à 20 ans attendus. Un déclin installé rapporte 30 points par an à la Crise et une invasion des steppes 60. La khutba ne compte qu'une fois par an pour la légitimité du calife, qui restait à 90.
- **Mesures.** Les six domaines font la stabilité de la région, moins 40 points multipliés par la part de terres perdues. L'unité suit la stabilité des régions, pondérée par leur taille.
- **Mouvements.** Ils pèsent toutes les terres de l'Oumma.
- **Gardien de région.** Il est désigné au bilan de la région et reçoit du prestige quand elle est stable. Il remplace le protecteur de front. Le protecteur du calife (mandat L01) est conservé.
- **Agir.** Une terre à soi ou chez un vassal suffit. Les effets d'une phase s'appliquent une fois par souverain.
- **Fondation du Dar.** La couverture demandée passe de la moitié des régions à deux sur cinq, parce qu'une région est plus grande qu'un ancien front.

## Âge d'or et usure (E-093)

Dans la partie 867-1079, le cycle n'alternait plus que Califat et Coexistence dès que le Dar était solide. Le choix, sur la délégation de Malek, est qu'un Dar fort vieillisse, comme la Chine du jeu.

| Jeu de base (cycle dynastique) | Mod |
|---|---|
| `stability_phase_start_date` | `oumma_golden_years` : années d'affilée en Califat ou Coexistence |
| `dynastic_cycle_legitimacy_expectation` monte après 50 puis 100 ans | `oumma_golden_legitimacy_expectation` : un niveau de plus tous les 20 ans, de 1 à 5 |
| `catalyst_hegemon_below_legitimacy_yearly`, plus lourd avec le temps | `oumma_catalyst_golden_below_legitimacy` : 20 à 70 points vers Sultans, 15 de moins vers Crise |
| `catalyst_hegemon_above_legitimacy_yearly` retire des points | `oumma_catalyst_golden_above_legitimacy` : -10 |
| trésor endetté, régence, guerre défensive, mouvements | mêmes causes annuelles, plus les émirs à 25 % |

Propre au mod : après 40 ans, si le souverain est sous l'attente, les causes qui renouvellent l'âge d'or (ordre califal, civilisation florissante, unité) s'arrêtent. Le souverain reçoit une fois `oumma_sit.0012`. Un souverain de niveau 5 peut tenir sans limite, comme dans le jeu.

Trace : `golden_age_worn`. Jamais vu en jeu.

## Retiré

Protecteur d'un front, Rayonnement, fins de lutte, partie sans Accords négociés, mesure « société » (moyenne des compétences), changement d'allégeance. La relation avec le calife suit la reconnaissance L01.

## Fichiers

- `common/scripted_effects/oumma_cycle_effects.txt` et `common/script_values/oumma_cycle_values.txt` : moteur et réglages.
- `tools/gen/fronts.py`, `gen_fronts.py`, `gen_situation.py` : régions, phases et points.
- `tools/gen/v10/gen_cycle_window.py` et `cycle_texts.py` : fenêtre et textes.

## Pièges

- Une phase se lit et se change dans la sous-région `oumma_cycle`. `trigger_situation_catalyst` et `situation_top_*` visent la sous-région principale. Le moteur n'a pas de phase de situation.
- `oumma_cycle` n'a pas de comté et n'a jamais `oumma_awake`. Toute boucle sur les régions filtre sur `oumma_awake`.
