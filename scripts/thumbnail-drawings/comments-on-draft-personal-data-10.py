"""Thumbnail for "Comments on the draft Personal Data Protection Bill, 2019: Part II" (2020-04-10).

Shows   A punched data card of 1895, seen through a large keyhole in a lock plate.
Yellow  Seven holes in the card, one for each section of the Bill the authors say is weak or goes too far
        (sections 13, 16, 22, 33, 38, 40 and 91).
Finding "there are a number of areas where the Bill needs further work before it can be said to be providing an
        appropriate standard of data protection."
Picture "Hollerith Punched Card", 1895, unknown author, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Hollerith_Punched_Card.jpg
Illustrative  The card is not Indian, and its row of holes may be a sample and not a person's record. The seven
        yellow holes are a count, not a reading of the card.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/comments-on-draft-personal-data-10"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Hollerith punched card, 1895. Unknown author, public domain, via Wikimedia Commons, changed."
ALT = "An old punched data card seen through a keyhole, with seven of its holes in yellow."

WORK = tl.CACHE / "comments-on-draft-personal-data-10"

CARD = "File:Hollerith Punched Card.jpg"
# the holes of the first diagonal, in pixels of the scan (1200 x 538): one for each section the authors comment on
HOLES = [(441, 209), (480, 249), (520, 290), (560, 330), (600, 370), (640, 410), (681, 451)]
# the keyhole's centre and size against the square one; the plate (x0, y0, x1, y1); the screws' x and y
LAYOUT = {"square": (32, 22.5, 1.0, (9, 2.5, 55, 61.5), (12, 50), (5.5, 56.5)),
          "wide": (32, 13.1, .566, (13, 1.25, 51, 34.75), (15.5, 46.5), (3.75, 30.25))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, s = b.p, tl.U * tl.SS
    cx, cy, z, plate, sx, sy = LAYOUT[shape]
    im = tl.commons(CARD, WORK, None).convert("L")
    k = z * s / 11.5                                      # drawing pixels to a pixel of the scan
    r = 16.5 * z
    g = tl.soft(tl.lum(im.convert("RGB").resize((round(1200 * k), round(538 * k)), Image.LANCZOS)), 5 * z)
    art = tl.clean(tl.poster(g, (.3, .47, .9), (p["m"], tl.mix(p["m"], p["s"], .55), p["q"], p["g"])), 9 if z == 1 else 5)
    card = Image.fromarray(art); d = ImageDraw.Draw(card)
    for x, y in HOLES:
        q = 16.5
        d.ellipse([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], fill=p["y"])
    card = card.transpose(Image.ROTATE_270)               # the card stands on its short side: (x, y) -> (538 - y, x)
    at = (round(cx * s - (538 - 330) * k), round(cy * s - 560 * k))
    under = Image.new("RGB", b.im.size, p["g"]); under.paste(card, at)
    s4 = lambda v: round(v * s)                           # the lock plate, and the keyhole cut in it
    b.d.rounded_rectangle([s4(plate[0]), s4(plate[1]), s4(plate[2]) - 1, s4(plate[3]) - 1], s4(3 * z), fill=p["m"])
    m = Image.new("L", b.im.size, 0); e = ImageDraw.Draw(m)
    e.ellipse([s4(cx - r), s4(cy - r), s4(cx + r), s4(cy + r)], fill=255)
    e.polygon([(s4(cx + x * z), s4(cy + y * z)) for x, y in ((-7.5, 0), (7.5, 0), (13.3, 33.7), (-13.3, 33.7))], fill=255)
    b.im.paste(under, (0, 0), m); b.d = ImageDraw.Draw(b.im)
    q = 2 if z == 1 else 1.4
    for x in sx:
        for y in sy:
            b.box(x, y, q, q, "s")
    return b.image()
