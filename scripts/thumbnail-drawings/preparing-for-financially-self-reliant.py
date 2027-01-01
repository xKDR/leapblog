"""Thumbnail for "Preparing for financially self-reliant and accountable regulators" (2022-09-22).

Shows: a bank vault with its door standing open. It is full of coins, and a line of payments runs in.

Yellow: the regulator's own money, the fees coming in and the coins they have become. The article calls
SEBI "an entirely self-reliant regulator", living on "investments and fees", and says of regulators that
"their parent Acts do not provide any limitation to their right to raise funds through levies nor does it
prescribe any requirements for transparency".

The real picture: the door of the safe deposit vault of the Cleveland Trust Company, Cleveland, Ohio, from
a book the company published in 1908, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Safe_deposit_vault_1908.jpg

Illustrative: the vault is in the United States and only stands for a fund. The numbers of coins and of
payments measure nothing. Changed: the vault's opening and the coins in it are drawn by us, and the wall
around it is left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/09/preparing-for-financially-self-reliant"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A bank vault of the Cleveland Trust Company, Cleveland, Ohio, from a book the company published in 1908, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "An open bank vault with a round door, full of yellow coins, and a line of yellow payments running into it."

WORK = tl.CACHE / "preparing-for-financially-self-reliant"
S = tl.U * tl.SS
# the vault's left, top and width, in cells; how far under the floor line the payments run;
# the side of a payment
LAYOUT = {"square": (3, 14.2, 58, 11, 1.5), "wide": (12.25, 1.5, 45, 9.6, 1.3)}


def coin(b, x, y, u):
    """One coin seen from the side: a flat band with stepped ends and a milled edge."""
    B = lambda p, q, w, h, k: b.box(x + p * u, y + q * u, w * u, h * u, k)
    B(0, .4, 3.8, .7, "y"); B(.4, 0, 3, 1.5, "y")
    for i in (.25, .5, .75):
        B(3.8 * i - .2, .55, .4, .4, "m")


def vault(p, width):
    """The opening, the hinge and the open door, cut out of the wall: the picture, `width` cells wide, and its mask."""
    im = tl.commons("File:Safe deposit vault 1908.jpg", WORK, 2400).resize((2576, 1273), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([182, 168, 1262, 1215], fill=255)
    d.polygon([(1262, 92), (1530, 92), (1640, 130), (1700, 185), (1500, 300), (1480, 260), (1440, 250), (1330, 250), (1330, 1064), (1560, 1064),
               (1640, 1192), (1262, 1192)], fill=255)
    d.ellipse([1336, 165, 2462, 1250], fill=255)
    box = (170, 80, 2470, 1260)
    size = (round(width * S), round(round(width * S) * 1180 / 2300))
    im, m = im.crop(box).resize(size, Image.LANCZOS), m.crop(box).resize(size, Image.LANCZOS)
    g = np.clip((tl.soft(tl.lum(im), 3 * width / 58) - .2) / .62, 0, 1)
    return Image.fromarray(tl.ramp(g, ((0, p["m"]), (.3, tl.mix(p["m"], p["s"], .45)), (.58, p["s"]), (.8, p["q"]),
                                       (1, tl.mix(p["q"], p["g"], .5))))), m


def draw(shape):
    x0, y0, width, under, t = LAYOUT[shape]
    b = tl.Board(shape, PAPER)
    k, u = width / 2300, width / 58                                    # cells to a pixel of the picture; size beside the square's
    floor = y0 + (1192 - 80) * k
    b.box(0, floor, 64, 64, "q")
    art, m = vault(b.p, width)
    b.im.paste(art, (round(x0 * S), round(y0 * S)), m)
    cx, cy = x0 + (722 - 170) * k, y0 + (690 - 80) * k                 # the opening, redrawn as rings
    for r, c in ((13.7, "m"), (13.1, "s"), (12.5, "m"), (12.2, "s"), (11.6, "m")):
        b.dot(cx, cy, r * u, c)
    for i, n in enumerate((5, 8, 9, 6)):
        for j in range(n):
            coin(b, cx + (i * 4.4 - 8.5) * u, cy + (7.4 - (j + 1) * 1.8 + .3) * u, u)
    for i in range(17 if shape == "square" else 16):                   # the fees coming in
        b.box(cx - t / 2 + i * 2 * t, floor + under, t, t, "y")
    for i in range(1, 4):
        b.box(cx - t / 2, floor + under - i * 2 * t, t, t, "y")
    return b.image()
