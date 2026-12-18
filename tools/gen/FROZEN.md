# Générateurs gelés depuis la 0.5.4

La 0.5.4 a été produite hors de ce dépôt (script `gen_oumma_society.py` absent) puis importée telle quelle dans `mod/`.
Ne relancez PAS gen_fronts.py, gen_situation.py, gen_movements.py, gen_loc.py ni gen_tests.py :
ils écraseraient les fichiers de la 0.5.4.

Le contenu 0.6 vit dans des fichiers à part, produits par les nouveaux générateurs `tools/gen/v06/` :
fichiers `oumma_v06_*` et textes `oumma_v06_l_*.yml`.

Le contenu 0.7 et 0.8 suit la même règle : `tools/gen/v07/gen_v07.py` (fichiers `oumma_v07_*`), `tools/gen/v07/gen_holdings.py`
(copie de `common/holdings/00_holdings.txt`) et `tools/gen/v08/gen_v08.py` (activités, fichiers `oumma_v08_*`).
