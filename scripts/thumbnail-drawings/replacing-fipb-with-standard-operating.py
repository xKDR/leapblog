"""Thumbnail for "Replacing FIPB with Standard Operating Procedure not enough" (2017-07-13).

Shows: A real 18th century door from Rajasthan, shut and locked, with a new notice pinned on it.

Yellow: the notice with a clock on it: the new procedure and its time limits, which bind nobody. The
article: "It is merely a pdf document uploaded as a public notice on the DIPP website. That does not make it
a law binding on the different Ministries in the government."

The real picture: 18th century ivory door from Rajasthan in Raja Dinkar Kelkar Museum, Pune, Alexkom000,
2024. CC BY 4.0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:2024-03-22_18th_century_ivory_door_from_Rajastan_in_Raja_Dinkar_Kelkar_Museum,_Pune.jpg

Illustrative or chosen: The notice, padlock, beam and step are drawn. The door stands for a government
approval and is not in the article. The carved lintel over it and the museum's label are left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/replacing-fipb-with-standard-operating"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("An 18th century door from Rajasthan, Raja Dinkar Kelkar Museum, Pune. Photograph by Alexkom000, 2024, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old carved door, shut and padlocked, with a yellow notice showing a clock pinned on it."
WORK = tl.CACHE / "replacing-fipb-with-standard-operating"
S = tl.U * tl.SS


def door(b, x, y, h, bottom=1925):
    """The doorway from its inner beam down to `bottom` on the photograph (1280 wide), h cells tall, with a drawn beam over it."""
    im = tl.commons("File:2024-03-22 18th century ivory door from Rajastan in Raja Dinkar Kelkar Museum, Pune.jpg", WORK, 1280)
    left, top, right = 157, 412, 1136
    k = h / (bottom - top)
    w = (right - left) * k
    ImageDraw.Draw(im).rectangle((550, 1798, 770, 1852), fill=(40, 36, 36))      # the museum's label
    im = im.crop((left, top, right, bottom)).resize((round(w * S), round(h * S)), Image.LANCZOS)
    p = b.p
    art = tl.poster(tl.soft(tl.lum(im), 2.5), (.20, .34, .50), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"]))
    b.im.paste(Image.fromarray(tl.clean(art, 5)), (round((x - w / 2) * S), round(y * S)))
    b.box(x - w / 2 - 1.4, y - 1.6, w + 2.8, 1.8)
    return w


def notice(b, x, y, w, h):
    """The new procedure: a yellow sheet with a clock on it, held by two pins; its middle is at x, y."""
    b.box(x - w / 2 - .6, y - h / 2 - .6, w + 1.2, h + 1.2)
    b.box(x - w / 2, y - h / 2, w, h, "y")
    for s in (-1, 1):
        b.box(x + s * (w / 2 - w * .1) - .4, y - h / 2 + h * .05, .8, .8)
    r = h * .2
    cy = y - h * .17
    b.dot(x, cy, r); b.dot(x, cy, r - w * .055, "y")
    b.line([(x, cy - r * .55), (x, cy), (x + r * .42, cy)], w * .05)
    for i, n in enumerate((1, 1, .6)):
        b.box(x - w * .33, y + h * (.155 + .105 * i), w * .66 * n, h * .05)


def padlock(b, x, y, w):
    b.dot(x, y, w * .43, "g"); b.dot(x, y, w * .36); b.dot(x, y, w * .2, "g")
    b.box(x - w / 2 - .5, y - .5, w + 1, w * .82 + 1, "g"); b.box(x - w / 2, y, w, w * .82)
    b.dot(x, y + w * .34, w * .1, "g"); b.box(x - w * .05, y + w * .34, w * .1, w * .24, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        door(b, 32, 6.2, 52)
        notice(b, 32, 31, 13.6, 17)
        padlock(b, 32, 45.2, 6)
        b.box(8, 58, 48, 1.2)
    else:
        door(b, 32, 4.4, 27.6)
        notice(b, 32, 17.6, 8, 10)
        padlock(b, 32, 26, 3.2)
        b.box(20, 32, 24, 1)
    return b.image()
