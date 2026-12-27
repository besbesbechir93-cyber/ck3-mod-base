"""Dessine les icônes de la vie de cour (0.16.0) : trois récits (128x128) et trois postes de cour (70x70).

    python3 tools/gfx/make_court_life_icons.py
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
ICONS = ROOT / "mod" / "gfx" / "interface" / "icons"
K = 8  # suréchantillonnage ; les dessins sont faits sur une grille de 100 unités

GOLD, GOLD_DARK, GOLD_LIGHT = (222, 184, 92, 255), (132, 92, 36, 255), (250, 224, 150, 255)
WOOD, WOOD_DARK = (118, 68, 38, 255), (62, 34, 20, 255)
PAPER, PAPER_DARK = (238, 224, 190, 255), (176, 154, 114, 255)
GREEN, GREEN_DARK = (38, 108, 80, 255), (18, 58, 44, 255)
RED, RED_DARK = (152, 44, 40, 255), (84, 22, 22, 255)
BLUE, BLUE_DARK = (40, 78, 128, 255), (20, 40, 72, 255)
WOOL, WOOL_DARK, INK = (206, 194, 170, 255), (140, 126, 102, 255), (38, 30, 26, 255)


class Pen:
    """Dessine en coordonnées de 0 à 100."""

    def __init__(self, size):
        self.f = size * K / 100
        self.im = Image.new("RGBA", (size * K, size * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def p(self, pts):
        return [(x * self.f, y * self.f) for x, y in pts]

    def poly(self, pts, fill, line=None, w=1.6):
        q = self.p(pts)
        self.d.polygon(q, fill=fill)
        if line:
            self.d.line(q + [q[0], q[1]], fill=line, width=int(w * self.f), joint="curve")

    def oval(self, x0, y0, x1, y1, fill, line=None, w=1.6):
        self.d.ellipse([v * self.f for v in (x0, y0, x1, y1)], fill=fill, outline=line, width=int(w * self.f))

    def line(self, pts, fill, w=1.6):
        self.d.line(self.p(pts), fill=fill, width=int(w * self.f), joint="curve")

    def arc(self, x0, y0, x1, y1, a, b, fill, w=1.6):
        self.d.arc([v * self.f for v in (x0, y0, x1, y1)], a, b, fill=fill, width=int(w * self.f))


def sufi(p):
    """Bol de mendiant suspendu à sa chaîne, sous un bonnet de feutre."""
    p.poly([(36, 40), (40, 12), (50, 7), (60, 12), (64, 40)], WOOL, WOOL_DARK)
    p.poly([(33, 34), (67, 34), (69, 44), (31, 44)], GREEN, GREEN_DARK)
    p.arc(18, 30, 82, 96, 200, 340, GOLD_DARK, 2.4)
    p.d.pieslice([v * p.f for v in (14, 36, 86, 92)], 0, 180, fill=WOOD, outline=WOOD_DARK, width=int(1.8 * p.f))
    p.oval(14, 58, 86, 72, WOOD_DARK, GOLD, 2)
    p.line([(28, 78), (40, 84), (50, 85.5), (60, 84), (72, 78)], GOLD, 2)


def veil(p):
    """Une lampe derrière un rideau entrouvert."""
    p.poly([(12, 10), (88, 10), (88, 92), (12, 92)], (26, 22, 34, 255), GOLD_DARK, 2)
    glow = Image.new("RGBA", p.im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([v * p.f for v in (26, 26, 74, 78)], fill=(250, 190, 90, 190))
    p.im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7 * p.f)))
    p.poly([(50, 38), (55, 48), (50, 56), (45, 48)], GOLD_LIGHT)
    p.poly([(38, 58), (62, 58), (67, 63), (58, 72), (42, 72), (32, 63)], GOLD, GOLD_DARK)
    p.poly([(44, 72), (56, 72), (60, 80), (40, 80)], GOLD, GOLD_DARK)
    for s in (-1, 1):
        x = lambda v: 50 + s * v  # noqa: E731
        p.poly([(x(38), 12), (x(8), 12), (x(16), 40), (x(24), 60), (x(18), 90), (x(38), 90)], RED, RED_DARK)
        for k in (15, 24, 32):
            p.line([(x(k), 14), (x(k + 6), 50), (x(k + 3), 88)], RED_DARK, 1.6)
    p.line([(8, 11), (92, 11)], GOLD, 5)


def books(p):
    """Trois volumes, un calame et une étoile."""
    for y, x0, x1, c, dk in ((70, 12, 86, GREEN, GREEN_DARK), (52, 18, 90, RED, RED_DARK), (34, 14, 80, BLUE, BLUE_DARK)):
        p.poly([(x0 + 6, y + 3), (x1, y + 3), (x1, y + 15), (x0 + 6, y + 15)], PAPER, PAPER_DARK)
        for k in (6, 9, 12):
            p.line([(x0 + 10, y + k), (x1 - 1, y + k)], PAPER_DARK, 0.7)
        p.line([(x0 + 4, y + 2), (x1 + 2, y + 2)], c, 4)
        p.line([(x0 + 4, y + 16), (x1 + 2, y + 16)], c, 4)
        p.poly([(x0, y), (x0 + 9, y), (x0 + 9, y + 18), (x0, y + 18)], c, dk)
        p.line([(x0 + 1, y + 5), (x0 + 8, y + 5)], GOLD, 1.6)
        p.line([(x0 + 1, y + 13), (x0 + 8, y + 13)], GOLD, 1.6)
    star = [(48 + r * math.sin(i * math.pi / 8), 17 + r * -math.cos(i * math.pi / 8)) for i in range(16) for r in ((12 if i % 2 == 0 else 8),)]
    p.poly(star, GOLD, GOLD_DARK)
    p.oval(44, 13, 52, 21, BLUE, GOLD_DARK, 1)


def tiraz(p):
    """Une robe dont les manches portent une bande brodée."""
    p.poly([(38, 14), (62, 14), (94, 40), (86, 58), (70, 48), (76, 90), (24, 90), (30, 48), (14, 58), (6, 40)], BLUE, BLUE_DARK, 2)
    p.poly([(38, 14), (62, 14), (50, 36)], PAPER, PAPER_DARK)
    p.line([(50, 36), (50, 89)], GOLD, 3)
    for s in (-1, 1):
        a, b, c, d = (50 + s * 30, 25), (50 + s * 36, 30), (50 + s * 26, 51), (50 + s * 20, 46)
        p.poly([a, b, c, d], GOLD, GOLD_DARK, 1)
        for t in (0.25, 0.5, 0.75):
            q = (a[0] + (d[0] - a[0]) * t, a[1] + (d[1] - a[1]) * t)
            r = (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)
            p.line([q, r], INK, 1.4)
    p.line([(26, 82), (74, 82)], GOLD, 4)


def khazin(p):
    """Un livre fermé, et sa clé."""
    p.poly([(18, 14), (72, 14), (72, 84), (18, 84)], PAPER, PAPER_DARK)
    p.poly([(14, 10), (68, 10), (68, 80), (14, 80)], GREEN, GREEN_DARK, 2.4)
    p.poly([(20, 16), (62, 16), (62, 74), (20, 74)], None, GOLD, 1.8)
    p.poly([(41, 30), (52, 45), (41, 60), (30, 45)], GOLD, GOLD_DARK)
    p.oval(56, 46, 82, 72, None, GOLD_DARK, 7)
    p.oval(57.5, 47.5, 80.5, 70.5, None, GOLD, 4)
    p.line([(69, 70), (69, 96)], GOLD_DARK, 7)
    p.line([(69, 70), (69, 95)], GOLD, 4)
    for y in (84, 92):
        p.line([(69, y), (81, y)], GOLD_DARK, 5.5)
        p.line([(69, y), (80, y)], GOLD, 3)


def nadim(p):
    """Une aiguière, une coupe et un croissant."""
    p.oval(56, 8, 86, 38, GOLD_LIGHT)
    moon = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(moon).ellipse([v * p.f for v in (64, 4, 92, 32)], fill=255)
    p.im.paste((0, 0, 0, 0), (0, 0), moon)
    p.arc(8, 34, 34, 74, 90, 270, GOLD_DARK, 5)
    p.poly([(30, 20), (44, 20), (42, 38), (56, 56), (54, 78), (44, 86), (30, 86), (20, 78), (18, 56), (32, 38)], RED, RED_DARK, 2)
    p.line([(27, 20), (47, 20)], GOLD, 5)
    p.line([(19, 60), (55, 60)], GOLD, 3)
    p.line([(26, 88), (48, 88)], GOLD, 5)
    p.d.pieslice([v * p.f for v in (60, 38, 92, 78)], 0, 180, fill=GOLD, outline=GOLD_DARK, width=int(1.8 * p.f))
    p.oval(60, 54, 92, 62, RED_DARK, GOLD_DARK, 1.6)
    p.line([(76, 78), (76, 88)], GOLD_DARK, 4)
    p.line([(66, 89), (86, 89)], GOLD, 4)


def finish(size, fn):
    p = Pen(size)
    fn(p)
    im = p.im.resize((size, size), Image.LANCZOS)
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shade.putalpha(im.split()[3].point(lambda a: int(a * 0.55)))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.alpha_composite(shade.filter(ImageFilter.GaussianBlur(size / 45)), (size // 50 + 1, size // 40 + 1))
    base.alpha_composite(im)
    return base


def main():
    sheet = Image.new("RGBA", (6 * 140, 140), (70, 62, 54, 255))
    for i, (folder, key, size, fn) in enumerate((
            ("story_cycles", "oumma_story_sufi", 128, sufi), ("story_cycles", "oumma_story_veil", 128, veil), ("story_cycles", "oumma_story_court", 128, books),
            ("court_position_types", "oumma_tiraz_court_position", 70, tiraz), ("court_position_types", "oumma_khazin_court_position", 70, khazin),
            ("court_position_types", "oumma_nadim_court_position", 70, nadim))):
        im = finish(size, fn)
        out = ICONS / folder / f"{key}.dds"
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, format="DDS")
        sheet.alpha_composite(im, (i * 140 + 6, 6))
        print(out.relative_to(ROOT), im.size)
    sheet.convert("RGB").save("/tmp/court_life_icons.png")


if __name__ == "__main__":
    main()
