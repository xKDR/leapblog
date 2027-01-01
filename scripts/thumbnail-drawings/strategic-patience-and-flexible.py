"""Thumbnail for "Strategic patience and flexible policies: How India can rise to the China challenge" (2021-03-23).

Shows: the Great Wall of China climbing to a watchtower. Beside it, twenty steps climb to the same height.

Yellow: the twenty steps, one for each year of the growth that could bring India level. The article: "There
is, however, the possibility that India can roughly match Chinese strength in about 20 years."

The real picture: a postcard, "Great Wall near the Nankow Pass", maker not named, in the New York Public
Library, 1915 or about then, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Great_Wall_near_the_Nankow_Pass_(NYPL_Hades-2359197-4043553).tiff

Illustrative: the steps are drawn and all equal, and height is only a sign for strength. Real growth would
not be this even. The sky of the card, with its printed title, is laid flat. The wide picture shows more of
the same card: the older stretch of the wall and a second tower on the hills to the left.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/03/strategic-patience-and-flexible"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The Great Wall near the Nankow Pass, China. Postcard of about 1915, maker not named, from the New York Public Library, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "The Great Wall of China climbing a hill to a watchtower, and beside it twenty yellow steps climbing to the same height."

WORK = tl.CACHE / "strategic-patience-and-flexible"
S = tl.U * tl.SS
CARD = "File:Great Wall near the Nankow Pass (NYPL Hades-2359197-4043553).tiff"
# the window on the copy 1920 pixels wide: left, top, width; it starts above the card
WINDOW = {"square": (763, 190, 767), "wide": (448, 236, 1088)}
# the stonework, in cells of the square picture: the wall and its walkway, the bend above it, and the tower
WALL = [(30.8, 26.6), (31.7, 26), (38.7, 27.1), (40.9, 29.7), (45, 32.7), (49.6, 36), (54.1, 39.9), (57.5, 47), (59.5, 54.4), (59.4, 64), (37.8, 64),
        (38.7, 63.6), (42.3, 60), (43.2, 57.3), (37.8, 49.5), (33.3, 43.8), (30.4, 39.3)]
BEND = [(51, 16.7), (53.5, 17.2), (55.6, 19), (56.6, 21.7), (56.3, 26.1), (53.5, 28.8), (48.6, 30.2), (41.4, 29.7), (38.2, 27.3), (45, 27.3), (49.5, 24.4),
        (51, 22.1)]
TOWER = [(31.3, 21.8), (32.9, 16.3), (36.3, 13.9), (36.5, 8.8), (40.9, 8.1), (46.9, 9), (47.1, 12.1), (48, 12.1), (48.2, 14.8), (51, 15), (51, 21.9),
         (42.9, 21), (42.9, 18.5), (36.4, 18.8)]
# the sky, traced by hand: where it may reach (down to the ridge), and where it certainly is
SKY = {"square": ([(0, 0), (64, 0), (64, 19), (60, 17), (51, 16.5), (31, 23), (20, 28.5), (14, 32), (0, 34)],
                  [(0, 0), (64, 0), (64, 22.3), (62.5, 20.8), (60.5, 20.1), (59.2, 19.6), (55.8, 17.8), (54, 16.9), (51, 16.5), (51, 12), (31, 12), (31, 21),
                   (0, 21)]),
       # in pixels of the copy
       "wide": ([(440, 200), (1540, 200), (1540, 440), (1480, 420), (1375, 388), (1135, 462), (1050, 508), (960, 548), (890, 566), (868, 594), (440, 594)],
                [(440, 200), (1540, 200), (1540, 457), (1513, 439), (1489, 431), (1472, 425), (1432, 403), (1410, 393), (1375, 388), (1375, 334), (1134, 334),
                 (1134, 448), (1096, 478), (1050, 503), (1000, 523), (960, 537), (930, 543), (905, 549), (888, 561), (868, 585), (800, 580), (757, 574),
                 (747, 562), (692, 562), (684, 571), (600, 559), (540, 550), (511, 545), (490, 548), (470, 555), (440, 555)])}
# the steps: left of the first, width of one, top of the first, top of the last
STEPS = {"square": (1.6, 1.4, 59.2, 8.2), "wide": (1.4, 1.88, 33.4, 3.2)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, size, rows = b.p, (b.w * tl.SS, b.h * tl.SS), b.rows
    left, top, side = WINDOW[shape]
    q = 767 / side                                       # the size of the card here, against the square picture
    im = tl.commons(CARD, WORK, 1920).crop((left, top, left + side, top + side * b.h // b.w)).resize(size, Image.LANCZOS)
    g = tl.lum(im)

    def area(polys, pixels=False):
        """A mask of hand-traced outlines, given in cells of the square picture or in pixels of the copy."""
        m = Image.new("L", size, 0)
        for poly in polys:
            if shape == "wide":
                poly = [((x - left) * 64 / side, (y - top) * 64 / side) for x, y in
                        (poly if pixels else [(763 + x * 767 / 64, 190 + y * 767 / 64) for x, y in poly])]
            ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in poly], fill=255)
        return m
    dark = tl.mix(p["m"], p["s"], .45)
    fine = tl.soft(g, 6 * q)
    hill = tl.ramp(fine, [(.2, tl.mix(p["s"], p["m"], .12)), (.36, p["s"]), (.46, p["q"]), (.58, tl.mix(p["q"], p["g"], .6))]).astype(np.float32)
    stone = tl.ramp(fine, [(.25, p["m"]), (.35, dark), (.46, p["s"]), (.56, p["g"])]).astype(np.float32)
    m = np.asarray(area((WALL, BEND, TOWER)).filter(ImageFilter.GaussianBlur(9 * q)), np.float32)[..., None] / 255
    out = hill * (1 - m) + stone * m
    # the sky, the card's printed title with it, is laid flat down to the ridge
    reach, clear = (np.asarray(area([poly], True)) > 127 for poly in SKY[shape])
    sky = ((tl.soft(g, 7 * q) > .535) & reach | clear) & ~(m[..., 0] > .5)
    if shape == "square":
        sky[:round(7.6 * S)] = True
        sky[:round(26 * S), :round(20 * S)] = True
    sky = Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(25 if shape == "square" else 15))
    sky = np.asarray(sky.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    out = out * (1 - sky) + np.array(p["g"], np.float32) * sky
    b.ground(Image.fromarray(out.astype(np.uint8)))
    n, (x0, run, low, high) = 20, STEPS[shape]           # twenty steps, one for each year
    for i in range(n):
        y = low - (low - high) * i / (n - 1)
        b.box(x0 + i * run, y, run, rows - y, "y")
    return b.image()
