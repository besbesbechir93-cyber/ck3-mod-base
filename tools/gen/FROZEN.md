# Générateurs hors service

`gen_movements.py` et `gen_loc.py` ne doivent plus être lancés : ils écraseraient des fichiers écrits depuis. La fenêtre de l'Oumma vient de `tools/gen/v10/gen_cycle_window.py`.

`gen_fronts.py`, `gen_situation.py` et `gen_tests.py` étaient gelés depuis la 0.5.4. Ils sont de nouveau actifs depuis la 0.10.0 et contrôlés par `tools/check/check_regen.py`, comme tous les autres générateurs de `tools/gen/`.
