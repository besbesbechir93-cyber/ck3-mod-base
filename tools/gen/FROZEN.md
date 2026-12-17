# Générateurs gelés depuis la 0.5.4

La 0.5.4 a été produite hors de ce dépôt (script `gen_oumma_society.py` absent) puis importée telle quelle dans `mod/`.
Ne relancez PAS gen_fronts.py, gen_situation.py, gen_movements.py, gen_loc.py ni gen_tests.py :
ils écraseraient les fichiers de la 0.5.4.

Le contenu 0.6 vit dans des fichiers à part, produits par les nouveaux générateurs `tools/gen/v06/` :
fichiers `oumma_v06_*` et textes `oumma_v06_l_*.yml`.
