"""Mode de carte du Dar, greffé sur les modes de carte vanilla.

    python3 tools/gen/v09/gen_dar_map_mode.py

Copie base/game/gui/shared/mapmodes.gui et base/game/gui/window_title.gui dans mod/ et y ajoute les
accroches des types de mod/gui/oumma_dar_atlas.gui. À relancer à chaque mise à jour du jeu : le script
s'arrête si un point d'accroche a bougé.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MARK = "# Le Destin de l'Oumma"
# Choisir un mode de carte vanilla quitte celui du Dar, qui utilise les mêmes cartes de droit.
LEAVE = "onclick = \"[GetVariableSystem.Clear('oumma_dar_atlas')]\""


def read(path):
    with open(os.path.join(ROOT, "base", "game", path), encoding="utf-8-sig", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(path, text):
    out = os.path.join(ROOT, "mod", path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


def put(text, anchor, new, count=1):
    if text.count(anchor) != count:
        raise SystemExit(f"Point d'accroche trouvé {text.count(anchor)} fois au lieu de {count} :\n{anchor}")
    return text.replace(anchor, new)


def mapmodes():
    t = read("gui/shared/mapmodes.gui")
    for tier in ("counties", "duchies", "kingdoms", "empires", "hegemonies"):
        for line in t.split("\n"):
            if line.strip() == f'shortcut = "map_mode_dejure_{tier}"' and "\t\t\t" in line:
                indent = line[: len(line) - len(line.lstrip())]
                t = t.replace("\n" + line + "\n", f"\n{indent}{LEAVE}\n{line} \n", 1)
        header = "HEGEMONY_HEADER" if tier == "hegemonies" else f"DE_JURE_{tier.upper()}_HEADER"
        t = put(
            t,
            f"visible = \"[IsMapMode('dejure_{tier}')]\"\n\t\t\t\ttext = \"{header}\"",
            f"visible = \"[And(IsMapMode('dejure_{tier}'), Not(OummaMapAtlasOpen))]\"\n\t\t\t\ttext = \"{header}\"",
        )
    t = t.replace('" \n', '"\n')
    # Bouton du Dar, à la suite de Duchés / Royaumes / Empires.
    empires = "\t\t\t\ticon_button_mapmode_dejure_empires = {\n\t\t\t\t\tsize = { 38 38 }\n"
    # Quatre icônes de 32 au lieu de trois de 38, sinon la rangée recouvre l'écu des royaumes.
    row = t.index("\t\t\t## De Jure\n")
    start = t.index(empires)
    end = t.index("\n\t\t\t\t}\n", start) + len("\n\t\t\t\t}\n")
    t = t[:end] + f"\n\t\t\t\t{MARK}\n\t\t\t\toumma_dar_map_mode_button = {{}}\n" + t[end:]
    t = t[:row] + put(t[row:end], "size = { 38 38 }", "size = { 32 32 }", 3) + t[end:]
    # Nom de la filière et de l'échelon dans le bandeau.
    t = put(
        t,
        '\t\t\tblock "faith_mapmodes_text" {\n',
        f"\t\t\t{MARK}\n\t\t\toumma_dar_map_mode_header = {{}}\n\n\t\t\tblock \"faith_mapmodes_text\" {{\n",
    )
    # La croix du bandeau quitte aussi le mode du Dar.
    t = put(
        t,
        "\t\t\tname = \"back_to_realms\"\n\t\t\tparentanchor = vcenter\n\n",
        f"\t\t\tname = \"back_to_realms\"\n\t\t\tparentanchor = vcenter\n\n\t\t\t{MARK}\n\t\t\tusing = OummaCloseDarAtlas\n",
    )
    # Rangées d'icônes, aux positions des rangées de la carte des fois.
    t = put(
        t,
        "\t\tflowcontainer_map_mode_header = {\n\t\t\tvisible = \"[Not( IsMapModeOverlayOverride )]\"\n",
        f"\t\t{MARK}\n"
        "\t\toumma_dar_map_mode_tiers = {\n\t\t\tparentanchor = top|hcenter\n\t\t\tposition = { 0 -72 }\n\t\t}\n"
        "\t\toumma_dar_map_mode_tracks = {\n\t\t\tparentanchor = top|hcenter\n\t\t\tposition = { 0 -27 }\n\t\t}\n\n"
        "\t\tflowcontainer_map_mode_header = {\n\t\t\tvisible = \"[Not( IsMapModeOverlayOverride )]\"\n",
    )
    write("gui/shared/mapmodes.gui", t)


def window_title():
    t = read("gui/window_title.gui")
    t = put(
        t,
        "\t\t\thbox_window_title_header = {}\n",
        f"\t\t\thbox_window_title_header = {{}}\n\n\t\t\t{MARK}\n\t\t\toumma_dar_title_office = {{}}\n",
    )
    write("gui/window_title.gui", t)


if __name__ == "__main__":
    mapmodes()
    window_title()
