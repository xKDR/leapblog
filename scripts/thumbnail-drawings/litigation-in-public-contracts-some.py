"""Thumbnail for "Litigation in public contracts: Some estimates from court data" (26 May 2021).

Shows: two arches of a real public bridge, a signed contract and a gavel above it, and below it a row of
fourteen squares.

Yellow: the contract, and the one case in fourteen that comes from a public contract. The article: "such
litigation is a small proportion (about 7%) of the overall litigation involving the government." One in
fourteen is 7.1 per cent.

The real picture: Bruce's Bridge, Lucknow, built in 1865 and 1866, from The Lucknow Album by Darogha Ubbas
Alli, 1874, British Library. Public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Lucknow_Album_(29)_-_Bruce%27s_Bridge.jpg
The years of building and that the city's engineer built it come from the notes made with the option and
were not checked again.

Changed: two arches cut out along an outline traced by hand and put in flat tones. The river is drawn.

Illustrative: the bridge is an example of a public work. The article studies cases in the Delhi High Court
and names no bridge, and nothing says this bridge went to court. The contract and the gavel are drawn.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/05/litigation-in-public-contracts-some"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Bruce's Bridge, Lucknow, from The Lucknow Album by Darogha Ubbas Alli, 1874, British Library, public domain, via "
          "Wikimedia Commons, changed.")
ALT = "A signed yellow contract and a gavel above an old bridge, over fourteen squares of which one is yellow."

WORK = tl.CACHE / "litigation-in-public-contracts-some"
S = tl.U * tl.SS

# the bridge's top, the squares' top, the contract's corner and size, the gavel's middle and size
LAYOUT = {"square": (35.5, 54.4, (9, 6), 1, (41, 14.2), 1.3), "wide": (16.5, 31.6, (17, 1.5), .6, (39.1, 6.5), .78)}

# the bridge's outline and its two arches, in the photograph's pixels (1280 wide), times 2 from (20, 310)
STONE = [(10, 38), (1262, 62), (1262, 304), (1172, 304), (1172, 296), (712, 294), (626, 294), (626, 290), (140, 290), (10, 290)]
ARCHES = [[(133, 300), (131, 205), (165, 166), (220, 132), (300, 114), (370, 110), (440, 114), (520, 136), (580, 170), (612, 205), (628, 230), (628, 300)],
          [(711, 300), (705, 206), (740, 176), (800, 146), (880, 126), (940, 121), (1020, 126), (1100, 150), (1160, 185), (1180, 212), (1174, 306)]]


def bridge(p):
    """Two arches of Bruce's Bridge in flat tones, the full width of the picture, and the mask that cuts it out."""
    im = tl.commons("File:Lucknow Album (29) - Bruce's Bridge.jpg", WORK, 1280).convert("L")
    w = 64 * S
    k = w / 1248
    h = round(272 * k)
    im = im.crop((27, 325, 651, 461)).resize((w, h), Image.LANCZOS)
    g = np.asarray(im, np.float32) / 255
    lo, hi = np.percentile(g, 3), np.percentile(g, 90)
    g = tl.soft((g - lo) / (hi - lo), 4)
    out = tl.clean(tl.poster(g, (.30, .56), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"])), 7)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    q = lambda pts: [((x - 14) * k, (y - 30) * k) for x, y in pts]
    d.polygon(q([(0, 38)] + STONE[1:-1] + [(0, 290)]), fill=255)
    for arch in ARCHES:
        for _ in range(3):                                         # round the corners between the traced points
            arch = [arch[0]] + [((1 - u) * x0 + u * x1, (1 - u) * y0 + u * y1)
                                for (x0, y0), (x1, y1) in zip(arch, arch[1:]) for u in (.25, .75)] + [arch[-1]]
        d.polygon(q(arch), fill=0)
    return Image.fromarray(out), m


def gavel(b, x, y, k, tilt=-38):
    """A gavel striking: its head centred on (x, y), its handle down to the right, k times its size."""
    a = math.radians(tilt)
    def q(u, v):
        return x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a))
    def bar(u0, v0, u1, v1, c="m"):
        b.poly([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)], c)
    bar(-4, -2.6, 4, 2.6)
    bar(-6, -3.3, -4.6, 3.3)
    bar(4.6, -3.3, 6, 3.3)
    bar(-1, 2.5, 1, 15)


def scribble(b, x, y, w, k, z):
    """A signature."""
    pts = [(x + w * u, y - 1.9 * z * math.sin(u * 19) * (1 - .75 * u) * (1.25 if u < .3 else .8)) for u in np.linspace(0, 1, 90)]
    b.line(pts, .55 * z, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    top, row, (x, y), z, (gx, gy), gk = LAYOUT[shape]
    art, m = bridge(b.p)
    b.box(0, top + 12.6, 64, b.rows - top - 12.6, "q")             # the river
    b.im.paste(art, (0, round(top * S)), m)
    for i in range(14):
        b.box(4.6 + i * 4, row, 2.8, 2.8, "y" if i == 9 else "m")

    def box(dx, dy, w, h, c="m"):                                  # a part of the contract
        b.box(x + dx * z, y + dy * z, w * z, h * z, c)

    box(0, 0, 18, 23.5, "y")
    box(2.6, 3, 7, 1.7)
    for i in range(4):
        box(2.6, 6.8 + i * 2.5, 18 - 5.2, .9)
    scribble(b, x + 7.4 * z, y + 19 * z, 7.6 * z, "m", z)
    box(6.8, 20.6, 8.6, .5)
    gavel(b, gx, gy, gk)
    return b.image()
