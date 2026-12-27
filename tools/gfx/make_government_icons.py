"""Dessine les icônes que le jeu cherche par le nom de l'objet (defines NGraphics), sans copier aucune texture du jeu.

- government_types/<gouvernement>.dds, 70x70 : gouvernement califal et service califal
- regimenttypes/oumma_mamluks.dds, 120x120 : sans ce fichier le régiment prend l'image par défaut
- faction_type/oumma_siyasa_faction.dds, 120x120 : faction des mécontents
- powerful_family_bonus/<voie>.dds, 300x300, et <voie>_small.dds, 64x64 : voies des maisons (E-109)

Tailles déduites du poids des fichiers vanilla équivalents (métadonnées de base/game).
La petite image d'une voie passe dans « icon_flat_standard » : silhouette claire, sans couleur.

    python3 tools/gfx/make_government_icons.py
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
ICONS = ROOT / "mod" / "gfx" / "interface" / "icons"
S = 8  # dessin sur 100 unités, suréchantillonné
B = 100 * S

GOLD = (222, 184, 92, 255)
GOLD_LIGHT = (246, 220, 146, 255)
GOLD_DARK = (138, 98, 40, 255)
STEEL = (198, 204, 208, 255)
STEEL_LIGHT = (236, 240, 242, 255)
STEEL_DARK = (96, 104, 112, 255)
PAPER = (236, 222, 186, 255)
PAPER_DARK = (180, 160, 120, 255)
GREEN = (34, 104, 76, 255)
GREEN_DARK = (16, 58, 42, 255)
RED = (150, 40, 34, 255)
RED_DARK = (92, 22, 20, 255)
INK = (40, 30, 24, 255)
CLEAR = (0, 0, 0, 0)
FLAT = (240, 236, 226)


def layer():
    im = Image.new("RGBA", (B, B), CLEAR)
    return im, ImageDraw.Draw(im)


def p(*pts):
    return [(x * S, y * S) for x, y in pts]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def crescent(cx, cy, r):
    im, d = layer()
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=GOLD, outline=GOLD_DARK, width=S)
    d.ellipse(box(cx - r * 0.5, cy - r * 1.15, cx + r * 1.3, cy + r * 0.65), fill=CLEAR)
    return im


def dome():
    """Palais du calife : coupole au croissant, portail et deux tours."""
    im, d = layer()
    for x in (8, 80):
        d.rectangle(box(x, 46, x + 12, 88), fill=PAPER, outline=PAPER_DARK, width=S)
        d.polygon(p((x - 2, 46), (x + 6, 30), (x + 14, 46)), fill=GREEN, outline=GREEN_DARK)
    d.rectangle(box(20, 56, 80, 88), fill=PAPER, outline=PAPER_DARK, width=S)
    d.pieslice(box(25, 27, 75, 85), 180, 360, fill=GREEN, outline=GREEN_DARK, width=S)
    d.arc(box(33, 31, 67, 81), 195, 265, fill=(86, 164, 128, 255), width=2 * S)
    d.rectangle(box(20, 54, 80, 60), fill=GOLD, outline=GOLD_DARK, width=S)
    d.pieslice(box(39, 63, 61, 85), 180, 360, fill=INK)
    d.rectangle(box(39, 73, 61, 88), fill=INK)
    d.rectangle(box(4, 87, 96, 93), fill=GOLD, outline=GOLD_DARK, width=S)
    d.line(p((50, 28), (50, 20)), fill=GOLD_DARK, width=2 * S)
    im.alpha_composite(crescent(50, 13, 9))
    return im


def scroll():
    """Diplôme de charge scellé."""
    im, d = layer()
    d.rectangle(box(22, 14, 78, 84), fill=PAPER, outline=PAPER_DARK, width=S)
    for y in (10, 80):
        d.rounded_rectangle(box(15, y, 85, y + 10), 5 * S, fill=GOLD, outline=GOLD_DARK, width=S)
    for i, w in enumerate((40, 34, 40, 26)):
        d.line(p((70 - w, 30 + i * 9), (70, 30 + i * 9)), fill=INK, width=2 * S)
    d.polygon(p((36, 68), (30, 95), (38, 90), (44, 96), (46, 70)), fill=RED_DARK)
    d.ellipse(box(26, 54, 52, 80), fill=RED, outline=RED_DARK, width=S)
    im.alpha_composite(crescent(39, 67, 8))
    return im


def sabre():
    """Sabre courbe, pointe en haut."""
    im, d = layer()
    out, back = [], []
    for i in range(41):
        t = i / 40
        y = 72 - 66 * t
        bend = 20 * t ** 2.1
        w = 5.5 * (1 - t ** 5)
        out.append((44 + bend - w, y))
        back.append((44 + bend + w, y))
    d.polygon(p(*(out + back[::-1])), fill=STEEL, outline=STEEL_DARK)
    d.line(p(*[(x + 2.5, y) for x, y in out[2:34]]), fill=STEEL_LIGHT, width=2 * S)
    d.rounded_rectangle(box(29, 70, 59, 76), 3 * S, fill=GOLD, outline=GOLD_DARK, width=S)
    d.polygon(p((40, 76), (49, 76), (47, 90), (38, 90)), fill=INK)
    d.ellipse(box(35, 87, 47, 97), fill=GOLD, outline=GOLD_DARK, width=S)
    return im


def pen():
    """Calame taillé, pointe en bas."""
    im, d = layer()
    d.polygon(p((44, 8), (56, 8), (56, 72), (44, 72)), fill=GOLD, outline=GOLD_DARK)
    d.line(p((48, 10), (48, 71)), fill=GOLD_LIGHT, width=2 * S)
    for y in (24, 50):
        d.rectangle(box(43, y, 57, y + 3), fill=GOLD_DARK)
    d.polygon(p((44, 72), (56, 72), (51, 94), (49, 94)), fill=INK)
    d.line(p((50, 76), (50, 92)), fill=GOLD, width=S // 2)
    return im


def pen_and_well():
    im, d = layer()
    im.alpha_composite(pen().rotate(-28, Image.BICUBIC, translate=(8 * S, -9 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box(20, 60, 60, 90), 6 * S, fill=GREEN, outline=GREEN_DARK, width=S)
    d.ellipse(box(24, 54, 56, 66), fill=GOLD, outline=GOLD_DARK, width=S)
    d.ellipse(box(30, 56, 50, 64), fill=INK)
    d.line(p((22, 82), (58, 82)), fill=GOLD, width=2 * S)
    return im


def book():
    im, d = layer()
    d.polygon(p((8, 50), (50, 61), (92, 50), (92, 81), (50, 92), (8, 81)), fill=GREEN, outline=GREEN_DARK)
    for sx in (-1, 1):
        d.polygon(p((50 + sx * 38, 40), (50, 51), (50, 86), (50 + sx * 38, 75)), fill=PAPER, outline=PAPER_DARK)
        for i in range(4):
            d.line(p((50 + sx * 32, 49 + i * 7), (50 + sx * 7, 56 + i * 7)), fill=INK, width=S)
    im.alpha_composite(crescent(50, 23, 14))
    return im


def helmet():
    """Casque conique à camail devant un sabre."""
    im, d = layer()
    im.alpha_composite(sabre().rotate(-38, Image.BICUBIC, translate=(4 * S, 0)))
    d = ImageDraw.Draw(im)
    d.polygon(p((25, 60), (75, 60), (82, 91), (62, 95), (50, 90), (38, 95), (18, 91)), fill=STEEL_DARK, outline=INK)
    for y in range(64, 93, 5):
        for x in range(24 - (y % 2) * 2, 80, 5):
            if abs(x - 50) < 23 + (y - 60) * 0.22:
                d.arc(box(x - 2.5, y - 2.5, x + 2.5, y + 2.5), 0, 180, fill=STEEL, width=S)
    d.pieslice(box(36, 57, 64, 91), 0, 360, fill=INK)
    side = [(25 + 25 * t ** 1.7, 58 - 42 * math.sin(t * math.pi / 2)) for t in [i / 20 for i in range(21)]]
    d.polygon(p(*(side + [(100 - x, y) for x, y in side[::-1]])), fill=STEEL, outline=STEEL_DARK)
    d.line(p(*[(x + 7, y + 3) for x, y in side[3:15]]), fill=STEEL_LIGHT, width=3 * S)
    d.line(p((50, 20), (50, 55)), fill=STEEL_DARK, width=S)
    d.rounded_rectangle(box(23, 54, 77, 62), 2 * S, fill=GOLD, outline=GOLD_DARK, width=S)
    d.polygon(p((47, 58), (53, 58), (52, 76), (48, 76)), fill=GOLD, outline=GOLD_DARK)
    d.line(p((50, 17), (50, 7)), fill=GOLD_DARK, width=3 * S)
    d.ellipse(box(47, 3, 53, 10), fill=GOLD, outline=GOLD_DARK, width=S)
    return im


def malcontents():
    """Décret déchiré sous le sabre et le calame croisés."""
    im, _ = layer()
    for sx in (-1, 1):
        half, d = layer()
        edge = [(50, 22), (47, 32), (52, 42), (46, 52), (52, 62), (47, 74)]
        d.polygon(p((20, 22), *edge, (20, 74)) if sx < 0 else p((80, 22), *edge, (80, 74)), fill=PAPER, outline=PAPER_DARK)
        for y in (34, 44, 54, 64):
            d.line(p((50 + sx * 25, y), (50 + sx * 8, y)), fill=PAPER_DARK, width=2 * S)
        im.alpha_composite(half.rotate(-sx * 9, Image.BICUBIC, translate=(sx * 5 * S, 0)))
    im.alpha_composite(pen().rotate(40, Image.BICUBIC))
    im.alpha_composite(sabre().rotate(-52, Image.BICUBIC, translate=(0, 3 * S)))
    return im


def shadowed(im, size):
    base = Image.new("RGBA", im.size, CLEAR)
    shade = Image.new("RGBA", im.size, CLEAR)
    shade.putalpha(im.getchannel("A").point(lambda a: int(a * 0.6)))
    base.alpha_composite(shade.filter(ImageFilter.GaussianBlur(2 * S)), (S, 2 * S))
    base.alpha_composite(im)
    return base.resize((size, size), Image.LANCZOS)


def medallion(glyph):
    """Étoile à huit branches sur fond sombre, le motif au centre."""
    im, d = layer()

    def star(r, fill, outline):
        for rot in (0, 45):
            pts = [(50 + r * math.cos(math.radians(a + rot)), 50 + r * math.sin(math.radians(a + rot))) for a in (45, 135, 225, 315)]
            d.polygon(p(*pts), fill=fill, outline=outline)

    star(47, GOLD_DARK, INK)
    star(45, GOLD, GOLD)
    star(42, GREEN_DARK, GOLD_DARK)
    d.ellipse(box(20, 20, 80, 80), outline=GOLD_DARK, width=S // 2)
    small = shadowed(glyph, int(B * 0.56))
    off = (B - small.width) // 2
    im.alpha_composite(small, (off, off))
    return im


def flat(glyph):
    """Silhouette claire ; les traits sombres du dessin deviennent des jours."""
    im = Image.new("RGBA", glyph.size, FLAT + (0,))
    lum = glyph.convert("L").point(lambda v: min(255, 70 + int(v * 1.1)))
    alpha = Image.composite(lum, Image.new("L", glyph.size, 0), glyph.getchannel("A"))
    im.putalpha(alpha)
    return im.resize((64, 64), Image.LANCZOS)


def save(im, rel):
    out = ICONS / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, format="DDS")
    print(out.relative_to(ROOT), im.size)


def main():
    save(shadowed(dome(), 70), "government_types/oumma_caliphal_government.dds")
    save(shadowed(scroll(), 70), "government_types/oumma_caliphal_service_government.dds")
    save(shadowed(helmet(), 120), "regimenttypes/oumma_mamluks.dds")
    save(shadowed(malcontents(), 120), "faction_type/oumma_siyasa_faction.dds")
    for key, fn in (("the_sword", sabre), ("the_pen", pen_and_well), ("knowledge", book)):
        save(shadowed(medallion(fn()), 300), f"powerful_family_bonus/oumma_house_of_{key}.dds")
        save(flat(fn()), f"powerful_family_bonus/oumma_house_of_{key}_small.dds")


if __name__ == "__main__":
    main()
