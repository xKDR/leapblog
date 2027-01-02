"""Thumbnail for "The Indian bankruptcy reform: The state of the art, 2017" (2017-07-13).

Shows: The wheels of a real engraved clock. One large wheel has been lifted out, and a dotted ring marks its
place.

Yellow: the wheel that is not in place. The clearest case in the article is the information utilities, one
of the nine things the reform needs. The article: "Nine inputs are required for the bankrutpcy process to
work [...] So far, no IU has come into operation."

The real picture: Clocks; a clock face (top), and mechanism (below), engraving by Andrew Bell, undated,
Wellcome Collection. CC BY 4.0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Clocks;_a_clock_face_(top),_and_mechanism_(below)._Engraving_Wellcome_V0023843.jpg

Illustrative or chosen: The plate shows a striking clock. Its wheels do not stand one by one for the nine
inputs. The bell, weights and pendulum are left out. The letters are the engraver's.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/the-indian-bankruptcy-reform-state-of"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The wheels of a clock. Engraving by Andrew Bell, undated, Wellcome Collection, CC BY 4.0, via Wikimedia Commons, "
          "changed.")
ALT = "The engraved wheels of an old clock with one large yellow wheel lifted out and a dotted ring where it belongs."
WORK = tl.CACHE / "the-indian-bankruptcy-reform-state-of"
S = tl.U * tl.SS
# Centre and radius of the wheels on a copy of the plate 1920 wide. Two of them carry a second, smaller wheel.
TRAIN = ((318, 1144, 99), (327, 1272, 115), (330, 1420, 144), (351, 1632, 191), (570, 1365, 146), (580, 1565, 172))
LOOSE = (797, 1622, 196)


X0, Y0 = 160, 926                                                    # left and top of the drawing on that copy


def wheels(b, discs, x, y, k, light, gap=None):
    """The wheels named in discs, cut from the plate and laid so that the point X0, Y0 of the plate is at x, y; k cells a pixel.
    gap is a disc to leave out. A single wheel is laid without the fine lines of shading on its rim."""
    im = tl.commons("File:Clocks; a clock face (top), and mechanism (below). Engraving Wellcome V0023843.jpg", WORK, 1920)
    x0, y0 = min(c[0] - c[2] for c in discs), min(c[1] - c[2] for c in discs)
    x1, y1 = max(c[0] + c[2] for c in discs), max(c[1] + c[2] for c in discs)
    im = im.crop((x0, y0, x1, y1))
    size = (round((x1 - x0) * k * S), round((y1 - y0) * k * S))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 1.5)
    mask = Image.new("L", size, 0)
    ring = lambda d, v, cx, cy, r: d.ellipse([q * k * S for q in (cx - r - x0, cy - r - y0, cx + r - x0, cy + r - y0)], fill=v)
    for disc in discs:
        ring(ImageDraw.Draw(mask), 255, *disc)
    if gap:
        ring(ImageDraw.Draw(mask), 0, *gap)
    art = Image.fromarray(tl.poster(g, (.47,), (b.p["m"], light)))
    if len(discs) == 1:
        rim = Image.new("L", size, 0)
        cx, cy, r = discs[0]
        ring(ImageDraw.Draw(rim), 255, cx, cy, r - 17); ring(ImageDraw.Draw(rim), 0, cx, cy + 5, 128)
        art.paste(light, (0, 0), rim)
    b.im.paste(art, (round((x + (x0 - X0) * k) * S), round((y + (y0 - Y0) * k) * S)), mask)


def draw(shape):
    b = tl.Board(shape, PAPER)
    k, x, y, (dx, dy) = {"square": (.0622, 4.7, 4.1, (48, -500)), "wide": (.0385, 7.5, -1.6, (440, -60))}[shape]
    cx, cy, r = LOOSE
    wheels(b, TRAIN, x, y, k, b.p["q"], (cx, cy, r + 4))
    n = 40 if shape == "square" else 28
    b.ring(x + (cx - X0) * k, y + (cy - Y0) * k, (r - 8) * k, n, .36 if shape == "square" else .28)
    wheels(b, (LOOSE,), x + dx * k, y + dy * k, k, b.p["y"])
    return b.image()
