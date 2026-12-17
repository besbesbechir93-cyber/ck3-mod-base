"""Dessine les images du style de vie « Dîn » (chantier D, 0.6.3) : tout est dessiné ici, aucune texture du jeu.

    python3 tools/gfx/make_din_art.py

Tailles reprises des fichiers vanilla équivalents (relevées sur le jeu 1.21.1) :
fond de style de vie 608x1552, icône de style 480x160 (3 états), fond d'arbre 348x812,
nœud d'avantage 180x60 (3 états), avantage à trait 120x120, focus 140x140 (glyphe noir), trait 120x120.
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
GFX = ROOT / "mod" / "gfx" / "interface"
GOLD = (214, 176, 84, 255)
GOLD_DIM = (150, 118, 52, 255)
GREEN = (22, 74, 58, 255)
NIGHT = (14, 22, 30, 255)


def save(im, rel):
    p = GFX / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p, format="DDS")
    print(p.relative_to(ROOT), im.size)


def star_points(cx, cy, r_out, r_in, n=8, rot=0.0):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = rot + math.pi * i / n
        pts.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return pts


def gradient(w, h, top, bottom):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return im


def girih(im, step, color, width=2):
    """Trame d'étoiles à 8 branches, à la manière des zelliges."""
    d = ImageDraw.Draw(im)
    w, h = im.size
    for yy in range(-step, h + step, step):
        for xx in range(-step, w + step, step):
            off = step // 2 if (yy // step) % 2 else 0
            d.polygon(star_points(xx + off, yy, step * 0.42, step * 0.24), outline=color, width=width)


def arch(d, cx, top, w, bottom, color, width):
    """Arc outrepassé de mihrab."""
    r = w / 2
    d.arc((cx - r, top, cx + r, top + w), 180 + 0, 360, fill=color, width=width)
    d.arc((cx - r, top, cx + r, top + w), 180 - 25, 180, fill=color, width=width)
    d.arc((cx - r, top, cx + r, top + w), 0, 25, fill=color, width=width)
    d.line([(cx - r * math.cos(math.radians(25)), top + r + r * math.sin(math.radians(25))), (cx - r * 0.9, bottom)], fill=color, width=width)
    d.line([(cx + r * math.cos(math.radians(25)), top + r + r * math.sin(math.radians(25))), (cx + r * 0.9, bottom)], fill=color, width=width)


def glow(im, cx, cy, r, color):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.6))
    return Image.alpha_composite(im, layer)


def lifestyle_background():
    w, h = 608, 1552
    im = gradient(w, h, (10, 16, 24), (30, 46, 40))
    pat = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    girih(pat, 76, (214, 176, 84, 38), 2)
    im = Image.alpha_composite(im, pat)
    im = glow(im, w // 2, 520, 220, (255, 190, 90, 120))
    d = ImageDraw.Draw(im)
    arch(d, w // 2, 260, 420, 1350, GOLD, 10)
    arch(d, w // 2, 300, 340, 1350, GOLD_DIM, 4)
    # lampe suspendue
    d.line([(w // 2, 0), (w // 2, 470)], fill=GOLD_DIM, width=3)
    d.polygon([(w // 2 - 40, 470), (w // 2 + 40, 470), (w // 2 + 22, 540), (w // 2 - 22, 540)], fill=(240, 200, 110, 255))
    im = glow(im, w // 2, 505, 70, (255, 220, 140, 160))
    # sol de zelliges
    floor = Image.new("RGBA", (w, 260), (0, 0, 0, 0))
    girih(floor, 52, (214, 176, 84, 120), 3)
    im.alpha_composite(floor, (0, h - 260))
    save(im.filter(ImageFilter.GaussianBlur(1.2)), "illustrations/lifestyles_background/oumma_din_lifestyle.dds")


def medallion(size, glyph, frame=(0, 0, 0, 0), bright=1.0):
    s = 4
    n = size * s
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = tuple(min(255, int(c * bright)) for c in GREEN[:3]) + (255,)
    d.ellipse((4 * s, 4 * s, n - 4 * s, n - 4 * s), fill=g, outline=GOLD, width=max(2, size // 20) * s)
    glyph(d, n / 2, n / 2, n * 0.3, GOLD)
    return im.resize((size, size), Image.LANCZOS)


def g_star(d, cx, cy, r, c):
    d.polygon(star_points(cx, cy, r, r * 0.62), fill=c)
    d.ellipse((cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), fill=GREEN)


def g_book(d, cx, cy, r, c):
    d.polygon([(cx, cy - r * 0.35), (cx - r, cy - r * 0.6), (cx - r, cy + r * 0.6), (cx, cy + r * 0.85)], fill=c)
    d.polygon([(cx, cy - r * 0.35), (cx + r, cy - r * 0.6), (cx + r, cy + r * 0.6), (cx, cy + r * 0.85)], fill=c)
    d.line([(cx, cy - r * 0.35), (cx, cy + r * 0.85)], fill=GREEN, width=max(2, int(r * 0.08)))


def g_tower(d, cx, cy, r, c):
    d.rectangle((cx - r * 0.45, cy - r * 0.5, cx + r * 0.45, cy + r), fill=c)
    for i in (-1, 0, 1):
        d.rectangle((cx + i * r * 0.32 - r * 0.12, cy - r * 0.8, cx + i * r * 0.32 + r * 0.12, cy - r * 0.5), fill=c)
    d.pieslice((cx - r * 0.18, cy + r * 0.45, cx + r * 0.18, cy + r * 0.85), 180, 360, fill=GREEN)
    d.rectangle((cx - r * 0.18, cy + r * 0.65, cx + r * 0.18, cy + r), fill=GREEN)


def g_sword(d, cx, cy, r, c):
    d.polygon([(cx - r * 0.08, cy + r * 0.5), (cx - r * 0.08, cy - r * 0.7), (cx, cy - r), (cx + r * 0.08, cy - r * 0.7), (cx + r * 0.08, cy + r * 0.5)], fill=c)
    d.rectangle((cx - r * 0.45, cy + r * 0.45, cx + r * 0.45, cy + r * 0.58), fill=c)
    d.rectangle((cx - r * 0.07, cy + r * 0.58, cx + r * 0.07, cy + r * 0.95), fill=c)


def g_dome(d, cx, cy, r, c):
    d.pieslice((cx - r * 0.7, cy - r * 0.6, cx + r * 0.7, cy + r * 0.8), 180, 360, fill=c)
    d.rectangle((cx - r * 0.8, cy + r * 0.1, cx + r * 0.8, cy + r * 0.9), fill=c)
    d.line([(cx, cy - r * 0.6), (cx, cy - r)], fill=c, width=max(2, int(r * 0.08)))
    d.pieslice((cx - r * 0.25, cy + r * 0.35, cx + r * 0.25, cy + r * 0.85), 180, 360, fill=GREEN)
    d.rectangle((cx - r * 0.25, cy + r * 0.6, cx + r * 0.25, cy + r * 0.9), fill=GREEN)


def strip(size, glyph, frames):
    im = Image.new("RGBA", (size * frames, size), (0, 0, 0, 0))
    for i, b in enumerate([1.0, 1.35, 0.7][:frames]):
        im.alpha_composite(medallion(size, glyph, bright=b), (i * size, 0))
    return im


def tree_background(tint, rel):
    w, h = 348, 812
    im = gradient(w, h, (12, 14, 18), tint)
    pat = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    girih(pat, 90, (214, 176, 84, 60), 3)
    im = Image.alpha_composite(im, pat)
    im = glow(im, w // 2, int(h * 0.55), 160, tint + (110,))
    save(im.filter(ImageFilter.GaussianBlur(18)), rel)


def node():
    im = Image.new("RGBA", (180, 60), (0, 0, 0, 0))
    for i, b in enumerate([1.0, 1.5, 0.6]):
        s = 4
        m = Image.new("RGBA", (60 * s, 60 * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(m)
        g = tuple(min(255, int(c * b)) for c in (18, 40, 34)) + (255,)
        d.ellipse((3 * s, 3 * s, 57 * s, 57 * s), fill=g, outline=(176, 132, 64, 255), width=3 * s)
        d.polygon(star_points(30 * s, 30 * s, 13 * s, 8 * s), fill=(214, 176, 84, 70))
        im.alpha_composite(m.resize((60, 60), Image.LANCZOS), (i * 60, 0))
    save(im, "icons/lifestyles_perks/node_oumma_din.dds")


def focus(glyph, rel):
    s = 4
    n = 140 * s
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8 * s, 8 * s, n - 8 * s, n - 8 * s), outline=(0, 0, 0, 255), width=9 * s)
    glyph(d, n / 2, n / 2, n * 0.27, (0, 0, 0, 255))
    # les glyphes creusent en vert : on les remet en transparent
    px = im.load()
    for y in range(n):
        for x in range(n):
            if px[x, y][:3] == GREEN[:3]:
                px[x, y] = (0, 0, 0, 0)
    save(im.resize((140, 140), Image.LANCZOS), rel)


if __name__ == "__main__":
    lifestyle_background()
    save(strip(160, g_star, 3), "icons/lifestyles/oumma_din_lifestyle.dds")
    tree_background((70, 92, 60), "icons/lifestyle_tree_backgrounds/oumma_fiqh.dds")
    tree_background((52, 70, 104), "icons/lifestyle_tree_backgrounds/oumma_tasawwuf.dds")
    tree_background((112, 58, 40), "icons/lifestyle_tree_backgrounds/oumma_ribat.dds")
    node()
    for key, gl in (("faqih", g_book), ("sufi", g_star), ("murabit", g_tower)):
        save(medallion(120, gl), f"icons/lifestyles_perks/trait_oumma_{key}.dds")
    for key, gl in (("fiqh", g_book), ("tasawwuf", g_star), ("ribat", g_tower)):
        focus(gl, f"icons/focuses/oumma_din_{key}_focus.dds")
    for key, gl in (("murabit", g_tower), ("sufi", g_star), ("mamluk_origin", g_sword), ("waqf_patron", g_dome)):
        save(medallion(120, gl), f"icons/traits/oumma_{key}.dds")
