"""Dessine les icônes des activités 0.8.0 (aucune texture du jeu n'est copiée).

Le jeu cherche ces fichiers par le nom de l'objet (defines NGraphics) :
- gfx/interface/icons/activities/activity_<clé>.dds et activity_<clé>_header.dds (ACTIVITY_TYPE_ICON_PATH)
- gfx/interface/icons/activity_phases/<phase>.dds (ACTIVITY_PHASE_ICON_PATH)
- gfx/interface/icons/activity_option_categories/<catégorie>.dds (ACTIVITY_OPTION_CATEGORY_TEXTURE_PATH)
Sans eux, le planificateur affiche un damier rose. Les grands fonds sont des illustrations vanilla appelées par chemin.

    python3 tools/gfx/make_activity_icons.py
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
ICONS = ROOT / "mod" / "gfx" / "interface" / "icons"
S = 4
B = 100 * S  # dessin sur 100 unités, suréchantillonné

GOLD = (222, 184, 92, 255)
GOLD_DARK = (138, 98, 40, 255)
WOOD = (120, 70, 38, 255)
WOOD_DARK = (70, 40, 22, 255)
PAPER = (236, 222, 186, 255)
PAPER_DARK = (180, 160, 120, 255)
GREEN = (34, 104, 76, 255)
GREEN_DARK = (16, 58, 42, 255)
INK = (40, 30, 24, 255)
BLACK = (24, 22, 22, 255)
WHITE = (240, 236, 226, 255)


def u(v):
    return int(v * S)


def crescent(d, cx, cy, r, color, outline):
    d.ellipse([u(cx - r), u(cy - r), u(cx + r), u(cy + r)], fill=color, outline=outline, width=S)
    d.ellipse([u(cx - r * 0.45), u(cy - r * 1.15), u(cx + r * 1.25), u(cy + r * 0.75)], fill=(0, 0, 0, 0))


def book(d):
    d.polygon([(u(10), u(56)), (u(50), u(66)), (u(90), u(56)), (u(90), u(80)), (u(50), u(90)), (u(10), u(80))], fill=GREEN, outline=GREEN_DARK)
    d.polygon([(u(14), u(42)), (u(50), u(52)), (u(50), u(84)), (u(14), u(74))], fill=PAPER, outline=PAPER_DARK)
    d.polygon([(u(86), u(42)), (u(50), u(52)), (u(50), u(84)), (u(86), u(74))], fill=PAPER, outline=PAPER_DARK)
    for i in range(5):
        y = 52 + i * 5
        d.line([(u(20), u(y)), (u(44), u(y + 6))], fill=INK, width=S)
        d.line([(u(56), u(y + 6)), (u(80), u(y))], fill=INK, width=S)
    crescent(d, 50, 22, 14, GOLD, GOLD_DARK)


def bow(d):
    # arc tendu et flèche en diagonale
    d.arc([u(16), u(10), u(84), u(90)], 300, 60, fill=WOOD_DARK, width=u(7))
    d.arc([u(16), u(10), u(84), u(90)], 300, 60, fill=WOOD, width=u(4))
    top = (50 + 34 * math.cos(math.radians(300)), 50 + 40 * math.sin(math.radians(300)))
    bot = (50 + 34 * math.cos(math.radians(60)), 50 + 40 * math.sin(math.radians(60)))
    d.line([(u(top[0]), u(top[1])), (u(36), u(50)), (u(bot[0]), u(bot[1]))], fill=PAPER, width=S)
    d.line([(u(12), u(50)), (u(92), u(50))], fill=GOLD_DARK, width=u(3))
    d.polygon([(u(92), u(50)), (u(82), u(44)), (u(82), u(56))], fill=GOLD, outline=GOLD_DARK)
    for dx in (0, 6):
        d.polygon([(u(14 + dx), u(50)), (u(8 + dx), u(43)), (u(12 + dx), u(50)), (u(8 + dx), u(57))], fill=(170, 40, 40, 255))


def scales(d):
    c = 50
    d.polygon([(u(c - 24), u(90)), (u(c + 24), u(90)), (u(c + 17), u(82)), (u(c - 17), u(82))], fill=WOOD, outline=WOOD_DARK)
    d.rectangle([u(c - 4), u(24), u(c + 4), u(84)], fill=GOLD_DARK)
    d.rectangle([u(c - 2), u(24), u(c + 2), u(84)], fill=GOLD)
    d.rectangle([u(c - 38), u(23), u(c + 38), u(28)], fill=GOLD, outline=GOLD_DARK)
    d.ellipse([u(c - 7), u(14), u(c + 7), u(28)], fill=GOLD, outline=GOLD_DARK, width=S)
    for sx in (-1, 1):
        x = c + sx * 34
        d.line([(u(x), u(28)), (u(x - 12), u(52))], fill=GOLD_DARK, width=S)
        d.line([(u(x), u(28)), (u(x + 12), u(52))], fill=GOLD_DARK, width=S)
        d.chord([u(x - 15), u(42), u(x + 15), u(62)], 0, 180, fill=GOLD, outline=GOLD_DARK, width=S)


def minbar(d):
    # escalier du minbar sous un dais, croissant au sommet
    steps = [(18, 84), (30, 74), (42, 64), (54, 54)]
    for x, y in steps:
        d.rectangle([u(x), u(y), u(82), u(90)], fill=WOOD, outline=WOOD_DARK)
    d.rectangle([u(66), u(30), u(82), u(54)], fill=WOOD_DARK)
    d.polygon([(u(60), u(30)), (u(74), u(12)), (u(88), u(30))], fill=GREEN, outline=GREEN_DARK)
    d.line([(u(74), u(12)), (u(74), u(6))], fill=GOLD_DARK, width=S)
    crescent(d, 74, 6, 4, GOLD, GOLD_DARK)
    d.line([(u(14), u(90)), (u(90), u(90))], fill=WOOD_DARK, width=u(2))


def kaaba(d):
    # cube noir vu en perspective, bande dorée (kiswa)
    front = [(u(18), u(34)), (u(56), u(44)), (u(56), u(88)), (u(18), u(78))]
    side = [(u(56), u(44)), (u(86), u(34)), (u(86), u(78)), (u(56), u(88))]
    top = [(u(18), u(34)), (u(48), u(24)), (u(86), u(34)), (u(56), u(44))]
    d.polygon(top, fill=(60, 56, 54, 255), outline=BLACK)
    d.polygon(front, fill=BLACK, outline=(70, 66, 62, 255))
    d.polygon(side, fill=(40, 38, 38, 255), outline=(70, 66, 62, 255))
    d.polygon([(u(18), u(44)), (u(56), u(54)), (u(56), u(60)), (u(18), u(50))], fill=GOLD)
    d.polygon([(u(56), u(54)), (u(86), u(44)), (u(86), u(50)), (u(56), u(60))], fill=GOLD_DARK)
    d.rectangle([u(32), u(62), u(42), u(80)], fill=GOLD_DARK)


def gate(d):
    # porte en arc brisé, ouverte
    d.rectangle([u(14), u(20), u(86), u(90)], fill=PAPER_DARK, outline=WOOD_DARK, width=S)
    d.rectangle([u(20), u(26), u(80), u(90)], fill=PAPER, outline=GOLD_DARK, width=S)
    d.polygon([(u(30), u(90)), (u(30), u(54)), (u(38), u(42)), (u(50), u(33)), (u(62), u(42)), (u(70), u(54)), (u(70), u(90))], fill=INK, outline=GOLD_DARK)
    d.polygon([(u(30), u(54)), (u(40), u(60)), (u(40), u(90)), (u(30), u(90))], fill=GREEN, outline=GREEN_DARK)
    d.polygon([(u(70), u(54)), (u(60), u(60)), (u(60), u(90)), (u(70), u(90))], fill=GREEN, outline=GREEN_DARK)
    for x in range(14, 86, 12):
        d.polygon([(u(x), u(20)), (u(x + 6), u(10)), (u(x + 12), u(20))], fill=PAPER_DARK, outline=WOOD_DARK)


def lamp(d):
    # lampe à huile allumée
    d.polygon([(u(50), u(8)), (u(60), u(28)), (u(50), u(42)), (u(40), u(28))], fill=(240, 140, 40, 255), outline=(170, 70, 20, 255))
    d.polygon([(u(50), u(20)), (u(55), u(31)), (u(50), u(39)), (u(45), u(31))], fill=(255, 232, 150, 255))
    d.polygon([(u(36), u(44)), (u(64), u(44)), (u(80), u(60)), (u(68), u(78)), (u(32), u(78)), (u(20), u(60))], fill=GOLD, outline=GOLD_DARK)
    d.arc([u(68), u(46), u(94), u(74)], 250, 110, fill=GOLD_DARK, width=u(4))
    d.polygon([(u(38), u(78)), (u(62), u(78)), (u(70), u(90)), (u(30), u(90))], fill=GOLD_DARK)
    d.line([(u(28), u(60)), (u(72), u(60))], fill=GREEN, width=u(4))


def laurel(d):
    # médaille à étoile sur ruban vert
    d.polygon([(u(32), u(54)), (u(50), u(62)), (u(40), u(94)), (u(32), u(84)), (u(20), u(88))], fill=GREEN, outline=GREEN_DARK)
    d.polygon([(u(68), u(54)), (u(50), u(62)), (u(60), u(94)), (u(68), u(84)), (u(80), u(88))], fill=GREEN, outline=GREEN_DARK)
    d.ellipse([u(20), u(6), u(80), u(66)], fill=GOLD, outline=GOLD_DARK, width=u(3))
    pts = []
    for i in range(16):
        r = 23 if i % 2 == 0 else 15
        a = math.radians(i * 22.5)
        pts.append((u(50 + r * math.sin(a)), u(36 - r * math.cos(a))))
    d.polygon(pts, fill=PAPER, outline=GOLD_DARK)


def disc(im):
    """Fond rond vert sombre à liseré d'or, comme une médaille."""
    base = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    for i in range(46, 0, -1):
        t = i / 46
        col = (int(20 + 30 * (1 - t)), int(60 + 50 * (1 - t)), int(48 + 30 * (1 - t)), 255)
        d.ellipse([u(50 - i), u(50 - i), u(50 + i), u(50 + i)], fill=col)
    d.ellipse([u(3), u(3), u(97), u(97)], outline=GOLD_DARK, width=u(3))
    d.ellipse([u(5), u(5), u(95), u(95)], outline=GOLD, width=u(1.5))
    small = im.resize((int(B * 0.7), int(B * 0.7)), Image.LANCZOS)
    base.alpha_composite(small, (int(B * 0.15), int(B * 0.15)))
    return base


def glyph(fn):
    im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    alpha = im.split()[3]
    shadow = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    shadow.putalpha(alpha.point(lambda a: int(a * 0.55)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
    out = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    out.alpha_composite(shadow, (2 * S, 3 * S))
    out.alpha_composite(im)
    return out


def save(im, rel, size):
    p = ICONS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    im.resize((size, size), Image.LANCZOS).save(p, format="DDS")
    print(p.relative_to(ROOT), size)


ACTIVITIES = [
    # clé, dessin, phase, catégorie d'options
    ("oumma_majlis", book, "oumma_majlis_phase", "oumma_majlis_scale"),
    ("oumma_furusiyya", bow, "oumma_furusiyya_phase", "oumma_furusiyya_scale"),
    ("oumma_sulh", scales, "oumma_sulh_phase", "oumma_sulh_tone"),
    ("oumma_khutba", minbar, "oumma_khutba_phase", "oumma_khutba_name"),
    ("oumma_hajj_caravan", kaaba, "oumma_caravan_phase", "oumma_caravan_style"),
]


# Examens refaits (0.11.0) : réunion, préparation et finale en plus des épreuves
EXAMS = ("oumma_majlis", "oumma_furusiyya")
EXAM_PHASES = (("assembly", gate), ("preparation", lamp), ("final", laurel))


def main():
    sheet = Image.new("RGBA", (5 * 128, 128), (40, 40, 40, 255))
    for i, (key, fn, phase, cat) in enumerate(ACTIVITIES):
        g = glyph(fn)
        medal = disc(g)
        save(medal, "activities/activity_%s.dds" % key, 128)
        save(medal, "activities/activity_%s_header.dds" % key, 128)
        save(g, "activity_phases/%s.dds" % phase, 100)
        save(g, "activity_option_categories/%s.dds" % cat, 64)
        if key in EXAMS:
            for name, extra in EXAM_PHASES:
                save(glyph(extra), "activity_phases/%s_phase_%s.dds" % (key, name), 100)
        sheet.alpha_composite(medal.resize((128, 128), Image.LANCZOS), (i * 128, 0))
    save(glyph(scales), "activity_option_categories/oumma_exam_severity.dds", 64)
    sheet.save("/tmp/oumma_activity_icons.png")


if __name__ == "__main__":
    main()
