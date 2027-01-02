"""Thumbnail for "Implementing loan waivers: Lessons from the 2008 All India Debt Waiver Scheme experience" (2017-07-21).

Shows: A real engraved plough from Mysore over a field sown with 25 coins, eight of which are missing.

Yellow: the coins that are there, 17 of 25. The eight dotted rings are the 32 per cent of cases with no
proof that the farmer was told. The article: "In almost 32% of cases, nodal agencies were unable to obtain
an acknowledgment from the beneficiaries on the issuance of loan waiver certificates."

The real picture: Kolar Mission Plough, from the Mysore Agricultural Calendar, 1915, possibly by
Ranganayaklu Naidu. public domain, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Kolar_Mission_Plough.jpg

Illustrative or chosen: Eight of 25 is 32 per cent. A missing acknowledgment is not proof that money was
lost. Two spare shares shown beside the plough in the engraving are left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/implementing-loan-waivers-lessons-from"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Kolar Mission Plough, from the Mysore Agricultural Calendar. Artist not known, 1915, public domain, via "
          "Wikimedia Commons, changed.")
ALT = ("An old plough on a field with two rows of yellow coins in the soil, eight of them missing and shown as dotted "
       "rings.")
WORK = tl.CACHE / "implementing-loan-waivers-lessons-from"
S = tl.U * tl.SS
MISSING = {1, 6, 9, 12, 14, 18, 21, 23}                              # 8 of the 25


def plough(b, x, y, w):
    """The engraved plough, w cells wide, its top left corner at x, y."""
    im = tl.commons("File:Kolar Mission Plough.jpg", WORK, 900)
    k, box = 4, (8, 40, 896, 476)
    d = ImageDraw.Draw(im)
    d.polygon([(600, 284), (740, 278), (921, 271), (921, 500), (600, 500)], fill="white")     # the two spare shares are left out
    im = im.crop(box)
    big = im.resize((im.size[0] * k, im.size[1] * k), Image.LANCZOS)
    g = tl.lum(big)
    inside = Image.fromarray(((tl.soft(g, 3) < .93) * 255).astype(np.uint8))
    hole = Image.new("L", (big.size[0] + 2, big.size[1] + 2), 0)
    hole.paste(inside, (1, 1))
    ImageDraw.floodfill(hole, (0, 0), 90)
    for spot in ((215, 150), (419, 312), (290, 262)):                # the gaps between the handles and below the beam
        q = ((spot[0] - box[0]) * k, (spot[1] - box[1]) * k)
        if hole.getpixel(q) == 0:
            ImageDraw.floodfill(hole, q, 90)
    mask = Image.fromarray(((np.asarray(hole)[1:-1, 1:-1] != 90) * 255).astype(np.uint8))
    art = tl.poster(tl.soft(g, 9), (.72, .86), (tl.mix(b.p["m"], b.p["s"], .3), tl.mix(b.p["m"], b.p["s"], .65), b.p["s"]))
    art[tl.soft(g, 2) < .6] = b.p["m"]
    size = (round(w * S), round(w * S * big.size[1] / big.size[0]))
    b.im.paste(Image.fromarray(art).resize(size, Image.LANCZOS), (round(x * S), round(y * S)), mask.resize(size, Image.LANCZOS))


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        soil, r, pitch, px, py, pw, rows = 37.5, 1.75, 4.5, 5, 12.3, 54, ((13, 46), (12, 53))
    else:
        soil, r, pitch, px, py, pw, rows = 22, 1.35, 3.9, 14, 3.8, 39, ((13, 26.6), (12, 31))
    b.box(0, soil, 64, b.rows - soil, "s")
    plough(b, px, py, pw)
    b.box(0, soil, 64, 1)
    n = 0
    for count, y in rows:
        for i in range(count):
            x = 32 + (i - (count - 1) / 2) * pitch
            if n in MISSING:
                b.ring(x, y, r - .2, 10, .25)
            else:
                b.dot(x, y, r, "y"); b.box(x - .45, y - .45, .9, .9)
            n += 1
    return b.image()
