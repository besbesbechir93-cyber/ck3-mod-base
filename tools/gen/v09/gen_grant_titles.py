#!/usr/bin/env python3
"""Charges du Dar dans les interactions vanilla « Accorder des titres » et « Accorder un gouvernorat ».

Copie base/game/common/character_interactions/00_grant_titles_interaction.txt dans mod/ avec un ajout :
les charges n'y sont pas proposées. Le moteur y refuse un titre sans terre à qui n'a pas de comté, elles
passent donc par « Accorder une charge » (oumma_caliphal_office_interactions.txt). À relancer à chaque
mise à jour du jeu.
"""

import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PATH = "common/character_interactions/00_grant_titles_interaction.txt"
MARK = "# Le Destin de l'Oumma"


def put(text, anchor, new, count):
    if text.count(anchor) != count:
        raise SystemExit(f"Point d'accroche trouvé {text.count(anchor)} fois au lieu de {count} :\n{anchor}")
    return text.replace(anchor, new)


def main():
    with open(os.path.join(ROOT, "base", "game", PATH), encoding="utf-8-sig", newline="") as f:
        t = f.read().replace("\r\n", "\n")
    picked = "\tcan_be_picked_title = {\n\t\tscope:target = {\n\t\t\tis_leased_out = no\n"
    t = put(
        t,
        picked,
        picked
        + f"\n\t\t\t{MARK}\n"
        "\t\t\ttrigger_if = {\n"
        "\t\t\t\tlimit = { has_variable = oumma_caliphal_territory }\n"
        "\t\t\t\tcustom_tooltip = {\n"
        "\t\t\t\t\ttext = oumma_office_grant_elsewhere\n"
        "\t\t\t\t\talways = no\n"
        "\t\t\t\t}\n"
        "\t\t\t}\n",
        2,
    )
    out = os.path.join(ROOT, "mod", PATH)
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(t)


if __name__ == "__main__":
    main()
