"""Dessine les icônes des postes de cour Cadi et Grand mufti (0.7.3).

Le jeu cherche l'icône d'un poste de cour par son nom :
gfx/interface/icons/court_position_types/<clé>.dds, 70x70 (taille relevée sur le jeu 1.21.1).
Sans ce fichier, la fenêtre de la cour affiche un damier rose. Tout est dessiné ici, aucune texture du jeu.

    python3 tools/gfx/make_court_icons.py
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "mod" / "gfx" / "interface" / "icons" / "court_position_types"
S = 4  # suréchantillonnage
W = 70 * S

GOLD = (222, 184, 92, 255)
GOLD_DARK = (138, 98, 40, 255)
WOOD = (110, 62, 34, 255)
WOOD_DARK = (66, 36, 20, 255)
PAPER = (236, 222, 186, 255)
PAPER_DARK = (180, 160, 120, 255)
GREEN = (34, 104, 76, 255)
INK = (40, 30, 24, 255)


def shadowed(draw_fn):
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im))
    alpha = im.split()[3]
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    shadow.putalpha(alpha.point(lambda a: int(a * 0.55)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    base.alpha_composite(shadow, (2 * S, 3 * S))
    base.alpha_composite(im)
    return base.resize((70, 70), Image.LANCZOS)


def qadi(d):
    """Balance de la justice posée sur un socle de bois."""
    c = W // 2
    # socle
    d.polygon([(c - 22 * S, 62 * S), (c + 22 * S, 62 * S), (c + 16 * S, 55 * S), (c - 16 * S, 55 * S)], fill=WOOD, outline=WOOD_DARK)
    d.rectangle([c - 4 * S, 18 * S, c + 4 * S, 56 * S], fill=GOLD_DARK)
    d.rectangle([c - 2 * S, 18 * S, c + 2 * S, 56 * S], fill=GOLD)
    # fléau
    d.rectangle([c - 26 * S, 17 * S, c + 26 * S, 21 * S], fill=GOLD, outline=GOLD_DARK)
    d.ellipse([c - 6 * S, 9 * S, c + 6 * S, 21 * S], fill=GOLD, outline=GOLD_DARK, width=S)
    # cordes et plateaux
    for sx in (-1, 1):
        x = c + sx * 24 * S
        d.line([(x, 21 * S), (x - 9 * S, 38 * S)], fill=GOLD_DARK, width=S)
        d.line([(x, 21 * S), (x + 9 * S, 38 * S)], fill=GOLD_DARK, width=S)
        d.chord([x - 12 * S, 30 * S, x + 12 * S, 46 * S], 0, 180, fill=GOLD, outline=GOLD_DARK, width=S)


def mufti(d):
    """Livre de la Loi ouvert, sous un croissant."""
    c = W // 2
    # couverture
    d.polygon([(6 * S, 40 * S), (c, 48 * S), (64 * S, 40 * S), (64 * S, 58 * S), (c, 66 * S), (6 * S, 58 * S)], fill=GREEN, outline=(18, 60, 44, 255))
    # pages
    d.polygon([(9 * S, 30 * S), (c, 38 * S), (c, 60 * S), (9 * S, 52 * S)], fill=PAPER, outline=PAPER_DARK)
    d.polygon([(61 * S, 30 * S), (c, 38 * S), (c, 60 * S), (61 * S, 52 * S)], fill=PAPER, outline=PAPER_DARK)
    for i in range(4):
        y = 38 * S + i * 4 * S
        d.line([(14 * S, y), (30 * S, y + 4 * S)], fill=INK, width=S)
        d.line([(40 * S, y + 4 * S), (56 * S, y)], fill=INK, width=S)
    # croissant
    d.ellipse([c - 11 * S, 4 * S, c + 11 * S, 26 * S], fill=GOLD, outline=GOLD_DARK, width=S)
    d.ellipse([c - 6 * S, 2 * S, c + 14 * S, 22 * S], fill=(0, 0, 0, 0))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, fn in (("oumma_cadi_court_position", qadi), ("oumma_mufti_court_position", mufti)):
        im = shadowed(fn)
        p = OUT / f"{key}.dds"
        im.save(p, format="DDS")
        im.resize((280, 280), Image.NEAREST).save(f"/tmp/{key}.png")
        print(p.relative_to(ROOT), im.size)


if __name__ == "__main__":
    main()
