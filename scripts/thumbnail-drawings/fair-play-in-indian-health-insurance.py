"""Thumbnail for "Fair play in Indian health insurance" (2018-04-30).

Shows: one of the first X-ray pictures, a hand with a ring, from 1896. Beside or under it are five coins of
premium. Three came back as claims and two did not.

Yellow: the three coins that came back. The article: "Between 2013 and 2016, the claims ratio of these
insurers fell from 67% to 58%." (the private stand-alone health insurers).

The real picture: Wilhelm Roentgen's X-ray of Albert von Koelliker's hand, 23 January 1896. Public domain,
Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:X-ray_by_Wilhelm_R%C3%B6ntgen_of_Albert_von_K%C3%B6lliker%27s_hand_-_18960123-02.jpg

Rounded: three coins in five is 60 per cent and the article's figure is 58. It is for one group of insurers
and one year, 2016, not for health insurance as a whole. The X-ray was taken in Germany and stands for health
in general. It is flipped and cleaned up on Commons and put here in four flat tones.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/04/fair-play-in-indian-health-insurance"
PAPER = "beige"
KIND = "real picture"
CREDIT = "X-ray of Albert von Kölliker's hand, by Wilhelm Röntgen, 1896, public domain, via Wikimedia Commons, changed."
ALT = 'An early X-ray of a hand with a ring, beside five coins of which three are yellow and two are only dotted outlines.'

WORK = tl.CACHE / "fair-play-in-indian-health-insurance"
S = tl.U * tl.SS


CUTS = (.07, .17, .275)
# the film: height of the X-ray in cells, its middle and top; the coins: radius, first middle, step, height
LAYOUT = {"square": (36, 32, 7.6, 4, 12, 10, 53.9), "wide": (31.2, 15.2, 2.8, 2.9, 33, 6.5, 18)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    h, cx, top, r, first, step, cy = LAYOUT[shape]
    im = tl.commons("File:X-ray by Wilhelm R\u00f6ntgen of Albert von K\u00f6lliker's hand - 18960123-02.jpg", WORK, None)
    im = im.crop((3, 3, 468, 640))
    w = h * im.width / im.height
    x, k = cx - w / 2, h / 36
    b.box(x - 1.6 * k, top - 1.4, w + 3.2 * k, h + 1.4, "m")
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 9 * k)
    far = tl.soft(tl.lum(im), 190 * k)                            # the plate is unevenly dark: compare with what is around
    out = tl.clean(tl.poster(g - far * .55, CUTS, (p["g"], p["s"], tl.mix(p["m"], p["s"], .42), p["m"])), 13 if shape == "square" else 11)
    b.im.paste(Image.fromarray(out), (round(x * S), round(top * S)))
    b.d = ImageDraw.Draw(b.im)
    for i in range(5):
        c = first + i * step
        if i < 3:
            b.dot(c, cy, r, "y"); b.dot(c, cy, r * .64, "m"); b.dot(c, cy, r * .64 - .55 * r / 4, "y")
        else:
            b.ring(c, cy, r - .35 * r / 4, 16, .35 * r / 4, "m")
    return b.image()
