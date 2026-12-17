"""Dessine l'icône du type de situation (croissant doré sur disque vert) en DDS non compressé.

    python3 tools/gfx/make_situation_icon.py
"""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
S = 4  # suréchantillonnage
N = 128
im = Image.new("RGBA", (N * S, N * S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((4 * S, 4 * S, (N - 4) * S, (N - 4) * S), fill=(24, 92, 60, 255), outline=(201, 162, 39, 255), width=5 * S)
d.ellipse((26 * S, 22 * S, 102 * S, 98 * S), fill=(232, 196, 80, 255))
d.ellipse((42 * S, 16 * S, 112 * S, 86 * S), fill=(24, 92, 60, 255))
d.regular_polygon((84 * S, 50 * S, 10 * S), 5, rotation=18, fill=(232, 196, 80, 255))
im = im.resize((N, N), Image.LANCZOS)
out = ROOT / "mod/gfx/interface/icons/situation_types/oumma_situation.dds"
im.save(out, format="DDS")
print(out, out.stat().st_size)
