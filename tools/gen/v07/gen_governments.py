"""Ouvre les nominations administratives aux officiers et gouverneurs du Dar (0.9.1).

Un gouvernement n'accepte comme candidats que les personnages du même type, ou d'un type
listé dans compatible_government_type_succession. Entre la séparation des pouvoirs et la
quatrième réforme, l'hégémon garde administrative_government : sans cette ligne, les
personnes passées au Service du Dar ne pourraient plus être nommées à ses titres. On recopie
le fichier vanilla sous le même nom (il remplace l'original) avec cette seule ligne en plus.

    python3 tools/gen/v07/gen_governments.py
Relancer après chaque mise à jour du jeu (base/game).
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "base/game/common/governments/00_government_types.txt"
DST = ROOT / "mod/common/governments/00_government_types.txt"
KEY = "administrative_government = {"
LINE = "\tcompatible_government_type_succession = { oumma_caliphal_government oumma_caliphal_service_government } # Le Destin de l'Oumma"


def main():
    out, found = [], 0
    for line in SRC.read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n"):
        out.append(line)
        if line.startswith(KEY):
            out.append(LINE)
            found += 1
    assert found == 1, found
    DST.write_text("\ufeff# Copie de base/game/common/governments/00_government_types.txt générée par tools/gen/v07/gen_governments.py\n"
                   + "\n".join(out), encoding="utf-8", newline="\n")
    print(DST.relative_to(ROOT))


if __name__ == "__main__":
    main()
