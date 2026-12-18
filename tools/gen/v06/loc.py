"""Textes FR/EN des générateurs 0.6 : un fichier par chantier, oumma_v06_<chantier>_l_<langue>.yml."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"


class Loc:
    def __init__(self):
        self.rows = []

    def add(self, key, fr, en):
        self.rows.append((key, fr, en))


def _esc(s):
    return s.replace('"', '\\"').replace("\n", "\\n")


def write_loc(loc, name):
    for lang, idx in (("french", 1), ("english", 2)):
        out = [f"\ufeffl_{lang}:\n"]
        for row in loc.rows:
            out.append(f' {row[0]}:0 "{_esc(row[idx])}"\n')
        path = MOD / "localization" / lang / f"{name}_l_{lang}.yml"
        path.write_text("".join(out), encoding="utf-8")
