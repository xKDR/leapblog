"""Households that live within their means in India (11 July 2025).

Shows   Real houses on a street in Chidambaram, Tamil Nadu, with a household's year drawn beside or above them:
        twelve stacks of coins, one for what is spent in each month, and a dotted line for income.
Yellow  The one month in which the household spends more than it earns.
Finding "About half of these have at least one month a year where they live beyond their means." Over the whole
        year 94.23 per cent spend less than they earn, but only 54 per cent do so in every month of 2024.
Picture "Chidambaram houses", photograph by Flickr user Melanie Molitor, 2008, CC BY 2.0, Wikimedia Commons:
        https://commons.wikimedia.org/wiki/File:Chidambaram_houses.jpg
Changed It is recoloured in flat tones, its sky is cleared and the painted sign of a shop is blanked out. The wide
        picture leaves out what stands at the left and right edges, and carries the road on, mirrored, under the coins.
Illustrative  The heights of the stacks, which month goes over, and an income that stays the same all year. The
        street stands for Indian homes; it is not in the article, and nothing is claimed about who lives there.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/07/households-that-live-within-their-means"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Houses in Chidambaram, Tamil Nadu. Photograph by Flickr user Melanie Molitor, 2008, CC BY 2.0, via Wikimedia Commons, changed."
ALT = ("A street of old houses in Chidambaram, Tamil Nadu, and twelve stacks of coins, one for each month: eleven stay "
       "under a dotted line and one, in yellow, rises over it.")
WORK = tl.CACHE / "households-that-live-within-their-means"
S = tl.U * tl.SS                                    # one cell, in drawing pixels
MONTHS = (6, 7, 5, 6, 7, 6, 7, 12, 6, 5, 7, 6)      # coins spent in each month; income is just over 8


def street(p):
    """The photograph in flat tones on a clear sky, 1920 x 1110."""
    im = tl.commons("File:Chidambaram houses.jpg", WORK, 1920).crop((0, 180, 1920, 1290))
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    out = tl.poster(tl.soft(g, 1.6), (.2, .36, .52, .7),
                    (tl.mix(p["m"], p["s"], .3), tl.mix(p["m"], p["s"], .72), p["s"], p["q"], p["g"]))
    sky = ((a[..., 2] - a[..., 0] > .03) & (g > .5)) | (g > .85)
    sky[330:] = False
    out[sky] = p["g"]
    out = Image.fromarray(tl.clean(out, 7))
    # the lettering over the shop
    ImageDraw.Draw(out).rectangle([738, 639, 1409, 674], fill=p["q"])
    return out


# the left edge of the houses in the wide picture, following a wall, a tiled roof, a terrace and a palm (in the pixels of street())
EDGE = ((1920, 0), (430, 0), (430, 250), (490, 262), (490, 400), (370, 404), (370, 440), (300, 665), (370, 690), (370, 950),
        (1920, 950))
SCALE, RIGHT = 40, 1770                             # pixels of the photograph to a cell, and where the wide picture ends


def year(b, x0, base, step, w, h, gap, line, t):
    """Twelve stacks of coins on a line, and dots of side t for income."""
    for i, n in enumerate(MONTHS):
        x, over = x0 + i * step, n > 8
        for j in range(n):
            y = base - (j + 1) * h - j * gap
            b.box(x + w * .105, y, w * .79, h, "y" if over else "m")
            b.box(x, y + h * .25, w, h * .5, "y" if over else "m")
        if not over:
            for j in range(2):
                b.box(x + w * .105 + j * w * .553, line, t, t)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    art = street(p)
    if shape == "square":
        h = round(64 * S * 1110 / 1920)
        b.im.paste(art.resize((64 * S, h), Image.LANCZOS), (0, 64 * S - h))
        x0 = 32 - (11 * 4.75 + 3.8) / 2
        year(b, x0, 25.6, 4.75, 3.8, 1.25, .35, 25.6 - 8 * 1.6 - .9, .9)
        b.box(x0 - .6, 26.1, 11 * 4.75 + 5, .9)
        return b.image()
    m = Image.new("L", art.size, 0)
    ImageDraw.Draw(m).polygon(EDGE, fill=255)
    ImageDraw.Draw(m).rectangle([0, 950, 1920, 1110], fill=255)              # the road
    n = 64 * SCALE - RIGHT                                                   # it is carried on, mirrored, under the coins
    whole, mask = Image.new("RGB", (64 * SCALE, 1110), p["g"]), Image.new("L", (64 * SCALE, 1110), 0)
    whole.paste(art, (n, 0)); mask.paste(m, (n, 0))
    whole.paste(ImageOps.mirror(art.crop((0, 950, n, 1110))), (0, 950)); mask.paste(255, (0, 950, n, 1110))
    size = (64 * S, round(1110 / SCALE * S))
    b.im.paste(whole.resize(size, Image.LANCZOS), (0, 36 * S - size[1]), mask.resize(size, Image.LANCZOS))
    year(b, 2.1, 29.4, 2, 1.65, 1.35, .4, 29.4 - 8 * 1.75 - .8, .6)
    b.box(1.5, 29.8, 11 * 2 + 2.85, .8)
    return b.image()
