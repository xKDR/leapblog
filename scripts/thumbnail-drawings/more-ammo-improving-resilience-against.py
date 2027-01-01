"""More ammo: Improving resilience against extreme surges in demand (2022-07-13)

Shows: real rifle cartridges lying in two machine gun belts, six in each, under a chart of daily
demand: ordinary days, then one day of twenty times as much. In the wide picture the twelve
cartridges lie in one long belt beside the chart.
Yellow: the surge. It is exactly twenty times as tall as an ordinary day.
Finding: "there may be a peacetime requirement of 5 tubes a day, i.e. a peak-to-base ratio of 20x."

Picture from: Wikimedia Commons, "0.303 disintegrating belt Keski-Suomen ilmailumuseo.JPG", a belt of
eight .303 (7.7 mm) cartridges shown in the Aviation Museum of Central Finland, photograph by MKFI,
6 December 2015, public domain,
https://commons.wikimedia.org/wiki/File:0.303_disintegrating_belt_Keski-Suomen_ilmailumuseo.JPG
The belt is cut out of its brown backing. The stamps on the metal links are smoothed away. One belt
shows cartridges 1 to 6 of the photograph and the other 3 to 8, so four of them are seen twice.

The editor picked option A, with shells in a store of 1917, and asked for a picture that is
unmistakably ammunition. The paper and the chart are as they were in option A.
Illustrative: the twenty is the article's planning example, not a measured figure. The article speaks
of artillery rounds and missiles; the cartridges stand for ammunition in general. The number of
cartridges and of ordinary days means nothing.
"""
import functools
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2022/07/more-ammo-improving-resilience-against"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Rifle cartridges in a machine gun belt, Aviation Museum of Central Finland. "
          "Photograph by MKFI, 2015, public domain, via Wikimedia Commons, changed.")
ALT = ("Rifle cartridges lying side by side in machine gun belts, with a bar chart in which one yellow bar "
       "is twenty times as tall as the others.")
WORK = thumblib.CACHE / "more-ammo-improving-resilience-against"
S = thumblib.U * thumblib.SS

SURGE = 20                                # the surge, in ordinary days
X0, Y0, WIDE, HIGH = 150, 290, 1120, 1800  # the part of the photograph that is used, in its pixels
# for each cartridge: the tip of the bullet, and the middle of the rim
CART = [((195, 475), (1187, 437)), ((230, 650), (1191, 637)), ((211, 822), (1199, 829)), ((233, 1010), (1191, 1005)),
        ((205, 1203), (1190, 1195)), ((201, 1387), (1195, 1385)), ((187, 1572), (1191, 1574)), ((198, 1761), (1191, 1753))]
RING = (327, 415, 552, 653)               # the edges of the three rings of each link, from X0
HOOKS = ((350, 427), (579, 667))          # where a link hooks into the next one
LONG = 1046                               # a cartridge from tip to rim, with a little room


@functools.lru_cache(None)
def photo():
    im = thumblib.commons("File:0.303 disintegrating belt Keski-Suomen ilmailumuseo.JPG", WORK, None)
    if im.size[0] > im.size[1]:           # the camera lay on its side
        im = im.transpose(Image.ROTATE_90)
    return thumblib.lum(im)


def belt(first, last, hooked):
    """Cartridges first to last with the links between them: brightness, outline, and the row where the cut begins.
    `hooked` keeps the link that leads on to a next length of belt."""
    g = photo()[Y0:Y0 + HIGH, X0:X0 + WIDE].copy()
    m = Image.new("L", (WIDE * 2, HIGH * 2), 0)
    d = ImageDraw.Draw(m)
    for i, ((tx, ty), (rx, ry)) in enumerate(CART):
        tx, ty, rx, ry = tx - X0, ty - Y0, rx - X0, ry - Y0
        long, slope = rx - tx, (ry - ty) / (rx - tx)
        for a, b in zip(RING, RING[1:]):  # smooth each ring along its length: the maker's stamp goes, the shine stays
            a, b = a + 3, b - 3
            y = round(ty + slope * ((a + b) / 2 - tx))
            row = np.pad(np.median(g[y - 82:y + 83, a:b], axis=1), 12, "edge")
            g[y - 82:y + 83, a:b] = np.convolve(row, np.ones(25) / 25, "valid")[:, None]
        if not first <= i <= last:
            continue
        neck = RING[0] - tx               # (distance from the tip, half the thickness)
        side = [q for q in ((0, 7), (5, 12), (12, 16), (25, 21), (55, 29), (100, 38), (155, 46), (235, 51)) if q[0] < neck]
        side += [(neck - 1, 52), (neck, 62), (neck + 88, 64), (neck + 89, 80), (neck + 225, 80), (neck + 226, 74),
                 (long - 34, 73), (long - 33, 82), (long - 29, 85), (long - 4, 85), (long, 80)]
        up = [(tx + s, ty + slope * s - h) for s, h in side]
        down = [(tx + s, ty + slope * s + h) for s, h in side]
        d.polygon([(x * 2, y * 2) for x, y in up + down[::-1]], fill=255)
        if i < last or hooked:
            for a, b in HOOKS:
                d.rectangle((a * 2, (ty + 50) * 2, b * 2, (ty + 140) * 2), fill=255)
    g[:, RING[0]:RING[3] + 7] *= .68      # the links a shade darker than the brass, so that they read as a belt
    top = max(0, round(CART[first][1][1] - Y0 - 92))
    foot = round(max(CART[last][0][1], CART[last][1][1]) - Y0 + (145 if hooked else 96))
    return g[top:foot], m.resize((WIDE, HIGH), Image.LANCZOS).crop((0, top, WIDE, foot)), top


def put(b, x, y, cells, first, last, blur, mode, hooked=False, middle=True):
    """Draw a belt `cells` long from tip to rim, its left end at x, its middle (or the first cartridge) at y."""
    g, m, top = belt(first, last, hooked)
    k = cells * S / LONG
    size = (round(WIDE * k), round(g.shape[0] * k))
    g = Image.fromarray((np.clip((g - .12) / .74, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    p = b.p
    dark = [thumblib.mix(p["m"], p["s"], t) for t in (.3, .65)]
    tones = thumblib.clean(thumblib.poster(thumblib.soft(np.asarray(g, np.float32) / 255, blur), (.3, .44, .58, .76),
                                           (*dark, p["s"], p["q"], p["g"])), mode)
    up = size[1] / 2 if middle else (CART[first][0][1] - Y0 - top) * k
    b.im.paste(Image.fromarray(tones), (round(x * S - 46 * k), round(y * S - up)), m.resize(size, Image.LANCZOS))


def chart(b, x, foot, step, wide, unit):
    """Nine days of demand: eight ordinary ones, and one of twenty times as much."""
    for i in range(9):
        n = SURGE if i == 7 else 1
        b.box(x + i * step, foot - unit * n, wide, unit * n, "y" if n > 1 else "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        b.box(0, 30.2, 64, 33.8, "m")
        chart(b, 5.6, 29.5, 6.05, 4.4, 1.2)
        put(b, 3.1, 47.5, 28.4, 0, 5, 3, 13)
        put(b, 33.5, 47.5, 28.4, 2, 7, 3, 13)
    else:
        b.box(43, 0, 21, 36, "m")
        b.box(0, 32.2, 43, .8, "m")
        chart(b, 3, 31.5, 4.25, 3, 1.4)
        pitch = (CART[7][0][1] - CART[0][0][1]) / 7 * 15.6 / LONG
        y = 18 - 5.5 * pitch
        put(b, 46.05, y, 15.6, 0, 5, 2, 7, hooked=True, middle=False)      # two lengths, joined into one belt
        put(b, 46.05, y + 6 * pitch, 15.6, 2, 7, 2, 7, middle=False)
    return b.image()
