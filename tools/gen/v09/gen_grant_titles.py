#!/usr/bin/env python3
"""Charges du Dar dans les interactions vanilla « Accorder des titres » et « Accorder un gouvernorat ».

Copie base/game/common/character_interactions/00_grant_titles_interaction.txt dans mod/ avec deux
ajouts : une charge ne va qu'à une personne admissible, et une charge vacante suffit à ouvrir
l'interaction administrative. À relancer à chaque mise à jour du jeu.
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
        "\t\t\t\t\ttext = oumma_office_grant_not_eligible\n"
        "\t\t\t\t\tscope:recipient = { oumma_caliphal_can_hold_office_title_trigger = { TITLE = scope:target } }\n"
        "\t\t\t\t}\n"
        "\t\t\t}\n",
        2,
    )
    held = "\t\t\t\t\tis_noble_family_title = no\n\t\t\t\t\tis_landless_type_title = no\n"
    t = put(
        t,
        held,
        "\t\t\t\t\tis_noble_family_title = no\n"
        f"\t\t\t\t\t{MARK}\n"
        "\t\t\t\t\tOR = {\n"
        "\t\t\t\t\t\tis_landless_type_title = no\n"
        "\t\t\t\t\t\thas_variable = oumma_caliphal_territory\n"
        "\t\t\t\t\t}\n",
        1,
    )
    out = os.path.join(ROOT, "mod", PATH)
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(t)


if __name__ == "__main__":
    main()
