# Califats rivaux (E-089)

Décision de Malek (2026-12-25) : au Xe siècle, trois califats coexistent (Bagdad, Ifriqiya, Cordoue). Le mod les met en concurrence et **seul un calife peut fonder le Dar al-Islam**.

## Base native

Un calife rival tient l'office natif de prétendant au siège de sa foi (`pam_establish_antipope_effect`, drapeau `antipope_flag`, titre marqué `pam_antipope_office`). Le jeu fournit le titre, son héritage, l'affichage dans la fenêtre de la foi, la guerre `pam_challenge_hof_cb` et la décision `renounce_antipope_decision`. La décision native « Challenge the Caliph » reste ouverte et crée le même calife rival.

- Test : `oumma_l01_rival_caliph_trigger`, compris dans `oumma_l01_caliph_trigger` et `oumma_is_caliph_trigger`.
- L'ancienne variable `oumma_v07_anticaliph` et sa décision de renonciation sont retirées.
- L'effet natif met l'office en titre principal ; `oumma_rival_proclaim_effect` rend au souverain son titre d'origine.

## Naissance

| Califat | Date | Conditions |
|---|---|---|
| Omeyyade | À partir de 929, jusqu'en 960 | Dynastie 597, roi ou plus, indépendant, capitale en Hispanie. Un joueur choisit |
| Fatimide | À partir de 908, jusqu'en 930 | Siège chiite vacant, ou tenu par une IA de rang inférieur au roi qui n'est pas un imam ismaélien avec des terres. Réessayé chaque année. Jusqu'en 930, une IA non ismaélienne ne prend pas ce siège vacant. Le Mahdi (descendant ismaélien vivant, sinon personnage créé) prend `d_shiite` et attaque le souverain de Kairouan pour `k_africa` |
| Autres | Toujours | Décision « Se proclamer calife » : roi ou plus, 750 piété, et un motif parmi Fragmentation ou Crise, rang impérial, trait Sayyid, légitimité du calife principal sous 50, siège vacant |

## Concurrence

- Un souverain ne reconnaît qu'un calife de sa foi, pour dix ans, et peut en changer la dernière année. Ses 100 de prestige vont au calife.
- Un calife peut demander la reconnaissance (`oumma_l01_seek_recognition_interaction`, 100 or offerts). Les califes IA démarchent leurs voisins et, chaque année, trois souverains à portée.
- Les reconnaissances comptent comme soutiens du projet, pas dans la couverture des régions.
- `oumma_v07_legitimacy_war` oppose deux califes voisins, même de fois différentes.
- L'hégémon peut demander à un calife rival de sa foi de se soumettre : il abandonne son office et le reconnaît.
- Seul un chef de la foi peut avoir un protecteur.

## Traces

`rival_caliph`, `mahdi_rises`, `mahdi_target`, `mahdi_refused` et `umayyad_refused` (raison et personnage), `mahdi_wave` (nouvelle levée des Kutama, trois au plus), `mahdi_war_won`, `mahdi_war_lost`, `caliph_recognized`, `caliph_recognized_by`.
