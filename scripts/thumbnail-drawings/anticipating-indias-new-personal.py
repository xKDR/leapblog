"""Thumbnail for "Anticipating India's new personal insolvency and bankruptcy regime" (2018-01-11).

Shows: an old leather purse used in India in the Second World War, with its two coins drawn towards a
magnet.

Yellow: the two coins, the money that creditors could collect from a debtor. The article: "It is
possible, therefore, that a significant portion of debtors in financial distress will not voluntarily
use the new insolvency and bankruptcy regime and that it will primarily be employed as a debt
collection tool for creditors."

The real picture: "Purse, coin (AM 2015.20.17-1)", a leather purse with two 2-anna coins, used by an
officer of the Royal Indian Army Service Corps in India and Burma in the Second World War. Auckland
Museum, 2015, CC BY 4.0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Purse,_coin_(AM_2015.20.17-1).jpg

Illustrative: the magnet is drawn, stands for debt collection and is not in the article. The coins are
enlarged and moved: by the museum's measurements the purse is 90 by 75 mm and a coin is 23 mm across.
Two coins are what the museum has, not a count from the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/01/anticipating-indias-new-personal"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A leather purse with two 2-anna coins, used in India and Burma in the Second World War. Photograph by Auckland Museum, "
          "2015, CC BY 4.0, via Wikimedia Commons, changed.")
ALT = "An old leather purse with two yellow coins outside it, being pulled towards a magnet."

WORK = tl.CACHE / "anticipating-indias-new-personal"
S = tl.U * tl.SS
PURSE, COINS = (172, 72, 780, 756), (796, 476, 1046, 726)               # left, top, right, bottom on a copy 1280 wide


def arc(cx, cy, r, a, z, n=60):
    return [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in np.radians(np.linspace(a, z, n))]


def found(b, part, x, y, w, stops, coin=False):
    """A piece of the photograph, w cells wide with its corner at x, y, cut out from its white ground."""
    im = tl.commons("File:Purse, coin (AM 2015.20.17-1).jpg", WORK, 1920)
    k = im.size[0] / 1280
    im = im.crop([round(v * k) for v in part])
    size = (round(w * S), round(w * S * im.size[1] / im.size[0]))
    im = im.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3)
    a = np.asarray(im, np.float32) / 255
    warm = tl.soft(np.clip((a[..., 0] - a[..., 2]) * 3, 0, 1), 4)        # brass is warm, its shadow on the paper is grey
    solid = Image.fromarray(((warm > .3 if coin else (g < .55) | (warm > .25)) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(15))
    hole = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    hole.paste(solid, (1, 1))
    ImageDraw.floodfill(hole, (0, 0), 90)
    keep = np.asarray(hole)[1:-1, 1:-1] != 90
    mask = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 140 else 0)
    if coin:                                                             # what is darker than its surroundings is its relief
        g = np.clip(.5 + (g - tl.soft(g, 45)) * 1.6, 0, 1)
    b.im.paste(Image.fromarray(tl.ramp(g, stops)), (round(x * S), round(y * S)), mask)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    leather = [(.12, p["m"]), (.30, tl.mix(p["m"], p["s"], .18)), (.48, tl.mix(p["m"], p["s"], .6)), (.75, p["s"])]
    brass = [(.28, p["m"]), (.40, tl.mix(p["m"], p["y"], .45)), (.475, p["y"]), (1, p["y"])]
    R, t, leg, tip = 9.2, 5.5, 4.6, 3.4                                  # the magnet: radius, thickness, leg, pale tip
    if shape == "square":                                                # above the coins, open downward
        found(b, PURSE, 3.6, 11.6, 36.2, leather)
        cx, cy = 51.4, 20.8
        b.poly(arc(cx, cy, R, 180, 360) + arc(cx, cy, R - t, 360, 180), "m")
        for x in (cx - R, cx + R - t):
            b.box(x, cy - .1, t, leg + .2); b.box(x, cy + leg, t, tip, "s")
        for x in (cx - R + t / 2, cx + R - t / 2):                       # the pull
            for i in range(2):
                b.box(x - .45, 30.1 + i * 2, .9, .9)
        found(b, COINS, 42.1, 34.6, 18.4, brass, coin=True)
    else:                                                                # on its side, past the coins, open toward them
        found(b, PURSE, 2.2, 5, 23, leather)
        cx, cy = 52.6, 18
        b.poly(arc(cx, cy, R, -90, 90) + arc(cx, cy, R - t, 90, -90), "m")
        leg = 3
        for y in (cy - R, cy + R - t):
            b.box(cx - leg - .1, y, leg + .2, t); b.box(cx - leg - tip, y, tip, t, "s")
        found(b, COINS, 26.8, 10.5, 15, brass, coin=True)
        for y in (cy - R + t / 2, cy + R - t / 2):
            for i in range(2):
                b.box(42.6 + i * 1.7, y - .4, .8, .8)
    return b.image()
