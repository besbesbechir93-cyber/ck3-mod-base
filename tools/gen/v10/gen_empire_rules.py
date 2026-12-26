"""Protège le Dar politique de deux règles de partie du jeu (0.10.0, E-094).

Tous les cinq ans, « Empire Obscurity Requirement » détruit un empire dont le détenteur
a moins de 20 % des comtés de droit, et « De Jure Requirement » un titre sans aucun comté
de droit. Le jeu en exempte les gouvernements administratif, nomade et mandala. Le Dar, lui,
peut naître sous un calife de gouvernement clanique et tient par ses membres : il a déjà ses
propres causes de dissolution. On recopie le fichier vanilla sous le même nom.

    python3 tools/gen/v10/gen_empire_rules.py
Relancer après chaque mise à jour du jeu (base/game).
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
NAME = "game_rule_events.txt"
HEADS = [
    "scripted_trigger de_jure_liege_title_to_destroy = {\n",
    "scripted_trigger weak_empire = {\n",
]
LINE = ("\tNAND = { this = title:h_dar_al_islam has_global_variable = oumma_l02_political_dar }"
        " # Le Destin de l'Oumma\n")


def main():
    text = (ROOT / "base/game/events" / NAME).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for head in HEADS:
        assert text.count(head) == 1, head
        text = text.replace(head, head + LINE)
    dst = ROOT / "mod/events" / NAME
    dst.write_text(f"\ufeff# Copie de base/game/events/{NAME} générée par tools/gen/v10/gen_empire_rules.py\n" + text,
                   encoding="utf-8", newline="\n")
    print(dst.relative_to(ROOT))


if __name__ == "__main__":
    main()
