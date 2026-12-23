"""Ouvre les nominations administratives aux officiers du Dar et les localités à tous (0.10.0).

Un gouvernement n'accepte comme candidats que les personnages du même type, ou d'un type
listé dans compatible_government_type_succession. Entre la séparation des pouvoirs et la
quatrième réforme, l'hégémon garde administrative_government : sans cette ligne, les
personnes passées au Service du Dar ne pourraient plus être nommées à ses titres.

Un détenteur ne tire rien d'une propriété absente de valid_holdings : toute liste qui accepte
un château, une cité ou un temple accepte donc aussi la Localité, même après une conquête.

On recopie les fichiers vanilla sous le même nom (ils remplacent les originaux).

    python3 tools/gen/v07/gen_governments.py
Relancer après chaque mise à jour du jeu (base/game).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "base/game/common/governments"
DST = ROOT / "mod/common/governments"
FILES = ["00_government_types.txt", "01_japan_government_types.txt", "02_theocratic_government_types.txt"]
KEY = "administrative_government = {"
LINE = "\tcompatible_government_type_succession = { oumma_caliphal_government oumma_caliphal_service_government } # Le Destin de l'Oumma"
VALID = re.compile(r"^(\s*valid_holdings = \{.*\b(?:castle|city|church|temple_citadel)_holding\b.*?) \}")


def main():
    found = 0
    for name in FILES:
        out, widened = [], 0
        for line in (SRC / name).read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n"):
            line, n = VALID.subn(r"\1 oumma_locality_holding }", line)
            widened += n
            out.append(line)
            if line.startswith(KEY):
                out.append(LINE)
                found += 1
        assert widened, name
        (DST / name).write_text(f"\ufeff# Copie de base/game/common/governments/{name} générée par tools/gen/v07/gen_governments.py\n"
                                + "\n".join(out), encoding="utf-8", newline="\n")
        print((DST / name).relative_to(ROOT))
    assert found == 1, found


if __name__ == "__main__":
    main()
