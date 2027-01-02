"""NPA Ordinance: The impact of secrecy in ordinance making (30 June 2017).

Shows   An envelope shut with a real wax seal, and above it the price of bank shares. The price climbs
        while the letter is sealed and drops from the moment it is opened.
Yellow  The fall, which began when the text of the ordinance was made public.
Finding While the text was secret the market hoped for more than it got: "However the upward price movement
        came to a halt when the full text of the NPA ordinance was made public at 12:38pm on May 5 following
        which the prices fell sharply."
The real picture: "Cachet blason Christian von Bellawary 1790", a wax seal on a paper of 1790 in the
National Archives of Estonia, CC0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Cachet_blason_Christian_von_Bellawary_1790.jpg
Illustrative: the envelope is drawn, and the seal has nothing to do with India. The line is not the
article's data. It follows only the order of events in the text: level, a climb, a sharp fall, a small
recovery.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/06/npa-ordinance-impact-of-secrecy-in-30"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A wax seal of the von Bellawary family, 1790, National Archives of Estonia, CC0, via Wikimedia Commons, changed.")
ALT = "An envelope closed with an old wax seal. Above it a black line of prices climbs to a peak, then falls steeply in yellow."

WORK = tl.CACHE / "npa-ordinance-impact-of-secrecy-in-30"
S = tl.U * tl.SS

# the price, in square steps from the left: how far along and how high. The peak is over the seal
CLIMB = [(0, 1), (2, 1), (2, 0), (4, 0), (4, 2), (6, 2), (6, 4), (9, 4), (9, 3), (11, 3), (11, 6), (13, 6), (13, 8), (15, 8), (15, 7),
         (16, 7), (16, 10), (17, 10), (17, 12)]
FALL = [(17, 12), (19, 12), (19, 9), (21, 9), (21, 5), (22, 5), (22, 6), (24, 6), (24, 2), (26, 2), (26, 0), (29, 0), (29, 2), (31, 2),
        (31, 1), (33, 1)]

# letter: x, y, width, height. seal: width. price: left, top, width of a step, height of a step, thickness
LAYOUT = {"square": dict(letter=(7, 30.5, 50, 28.5), seal=17.5, price=(7, 6, 1.47, 1.47, 1.47)),
          "wide": dict(letter=(4, 8.6, 29, 18.8), seal=11.5, price=(36.6, 8.6, .68, 1.475, 1.1))}


def seal(b, cx, cy, wide):
    """The wax, cut from its paper by its colour. Its relief is what is lighter or darker than its surroundings."""
    im = tl.commons("File:Cachet blason Christian von Bellawary 1790.jpg", WORK, 1280)
    f = im.size[0] / 1000
    im = im.crop([round(v * f) for v in (88, 40, 956, 800)])
    size = (round(wide * S), round(wide * S * im.size[1] / im.size[0]))
    im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    red = tl.soft(np.clip((a[..., 0] - a[..., 2]) * 2.2 - .2, 0, 1), 5)
    solid = Image.fromarray(((red > .4) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(13))
    hole = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    hole.paste(solid, (1, 1))
    ImageDraw.floodfill(hole, (0, 0), 90)
    keep = Image.fromarray(((np.asarray(hole)[1:-1, 1:-1] != 90) * 255).astype(np.uint8))
    keep = keep.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 127 else 0)      # drops the thread
    ImageDraw.floodfill(keep, (size[0] // 2, size[1] // 2), 90)                                 # and any loose speck
    keep = keep.point(lambda v: 255 if v == 90 else 0)
    g = tl.soft(a[..., 0] * .5 + a[..., 1] * .5, 2.5)
    g = .5 + (g - tl.soft(g, 40)) * 3.2 + (tl.soft(g, 40) - .42) * .9
    p = b.p
    tone = tl.clean(tl.poster(g, (.56, .74), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"])), 7)
    at = (round((cx - wide / 2) * S), round(cy * S - size[1] / 2))
    wider = Image.new("L", (size[0] + 80, size[1] + 80), 0)
    wider.paste(keep, (40, 40))
    wider = wider.filter(ImageFilter.GaussianBlur(10)).point(lambda v: 255 if v > 8 else 0)
    b.im.paste(p["g"], (at[0] - 40, at[1] - 40), wider)
    b.im.paste(Image.fromarray(tone), at, keep)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = at["letter"]
    cx, cy = x + w / 2, y + h * .54
    b.box(x, y, w, h, "m"); b.box(x + .8, y + .8, w - 1.6, h - 1.6, "g")
    b.poly([(x + .8, y + h - .8), (cx, cy - 1), (x + w - .8, y + h - .8)], "q")
    for u in (x + .6, x + w - .6):
        b.line([(u, y + h - .6), (cx, cy - 1)], .6)
    b.poly([(x + .4, y + .4), (cx, cy + 1), (x + w - .4, y + .4)], "s")
    b.line([(x + .4, y + .4), (cx, cy + 1), (x + w - .4, y + .4)], .8)
    seal(b, cx, cy, at["seal"])
    left, top, across, up, t = at["price"]
    for run, k in ((CLIMB, "m"), (FALL, "y")):
        pts = [(left + u * across, top + (12 - v) * up) for u, v in run]
        for (a, c), (d, e) in zip(pts, pts[1:]):
            b.box(min(a, d), min(c, e), abs(a - d) + t, abs(c - e) + t, k)
    return b.image()
