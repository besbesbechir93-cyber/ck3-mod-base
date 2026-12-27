"""Contrôle de reproductibilité des générateurs (L06).

    python3 tools/check/check_regen.py

Copie mod/ et tools/ dans un dossier temporaire (base/game y est relié, non copié), relance chaque
générateur non gelé (voir tools/gen/FROZEN.md) et compare sa sortie au contenu de mod/.
Aucun fichier du dépôt n'est modifié. Sortie non nulle si un générateur ne reproduit pas mod/ :
c'est le signe d'une retouche à la main qui n'a pas été reportée dans le générateur (E-009, E-029).
"""
import filecmp
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Générateurs gelés depuis la 0.5.4 (gen_movements, gen_loc) : exclus.
GENERATORS = [
    "tools/gen/gen_fronts.py",
    "tools/gen/gen_situation.py",
    "tools/gen/gen_tests.py",
    "tools/gen/v06/gen_struggle_bridge.py",
    "tools/gen/v06/gen_v06_a.py",
    "tools/gen/v06/gen_v06_c.py",
    "tools/gen/v06/gen_v06_d.py",
    "tools/gen/v07/gen_v07.py",
    "tools/gen/v07/gen_holdings.py",
    "tools/gen/v07/gen_governments.py",
    "tools/gen/v08/gen_rules.py",
    "tools/gen/v08/gen_selftest.py",
    "tools/gen/v08/gen_v08.py",
    "tools/gen/v09/gen_dar_map_mode.py",
    "tools/gen/v09/gen_grant_titles.py",
    "tools/gen/v09/gen_ministries.py",
    "tools/gen/v09/gen_politics_view.py",
    "tools/gen/v10/gen_cycle_window.py",
    "tools/gen/v10/gen_empire_rules.py",
    "tools/gen/v10/gen_locality_holding.py",
    "tools/gen/v11/gen_exams.py",
    "tools/gen/v11/gen_great_emir.py",
    "tools/gen/v11/gen_siyasa.py",
    "tools/gen/v11/gen_service.py",
    "tools/gen/v12/gen_guard_story.py",
    "tools/gen/v12/gen_mahdi_story.py",
    "tools/gen/v12/gen_claimant_story.py",
    "tools/gen/v12/gen_cordoba_story.py",
    "tools/gen/v12/gen_almohad_story.py",
    "tools/gen/v13/gen_sufi_story.py",
    "tools/gen/v13/gen_veil_story.py",
    "tools/gen/v13/gen_court_story.py",
    "tools/gen/v13/gen_robes.py",
    "tools/gen/v13/gen_ways.py",
    "tools/gen/v12/gen_lords_goals.py",
    "tools/gen/v12/gen_lords_life.py",
    "tools/gen/v12/gen_fall_story.py",
    "tools/gen/v13_frontiers/gen_steppe_story.py",
    "tools/gen/v13_frontiers/gen_thughur_story.py",
    "tools/gen/v13_frontiers/gen_franks_story.py",
    "tools/gen/l05/gen_l05.py",
    "tools/gen/l06/gen_l06_observer.py",
]


def tree_diff(a, b):
    """Fichiers différents, ajoutés ou retirés entre deux arbres."""
    out = []
    cmp = filecmp.dircmp(a, b)

    def walk(c, rel):
        for n in c.diff_files:
            out.append("modifié : " + os.path.join(rel, n))
        for n in c.left_only:
            out.append("retiré : " + os.path.join(rel, n))
        for n in c.right_only:
            out.append("ajouté : " + os.path.join(rel, n))
        for n, sub in c.subdirs.items():
            walk(sub, os.path.join(rel, n))

    walk(cmp, "mod")
    return out


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        ref = os.path.join(tmp, "ref")
        shutil.copytree(os.path.join(ROOT, "mod"), ref)
        for gen in GENERATORS:
            work = os.path.join(tmp, "work")
            if os.path.exists(work):
                shutil.rmtree(work)
            os.makedirs(os.path.join(work, "base"))
            shutil.copytree(os.path.join(ROOT, "mod"), os.path.join(work, "mod"))
            shutil.copytree(os.path.join(ROOT, "tools"), os.path.join(work, "tools"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            os.symlink(os.path.join(ROOT, "base", "game"), os.path.join(work, "base", "game"))
            r = subprocess.run([sys.executable, os.path.join(work, gen)], cwd=work, capture_output=True, text=True)
            diffs = tree_diff(ref, os.path.join(work, "mod"))
            if r.returncode != 0:
                bad += 1
                print(f"ÉCHEC {gen} (code {r.returncode})\n{r.stderr[-800:]}")
            elif diffs:
                bad += 1
                print(f"ÉCART {gen}")
                for d in diffs:
                    print("    " + d)
            else:
                print(f"OK    {gen}")
    print(f"\n{bad} générateur(s) en écart sur {len(GENERATORS)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
