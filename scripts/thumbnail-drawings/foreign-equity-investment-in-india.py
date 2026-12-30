"""Foreign equity investment in India: A stall, not a reversal (2026-08-20): a real picture.

Shows   The globe turned to India, with its real coasts and no borders. A broad black arrow, the
        world's money in India, is built of exactly seventy-five equal squares, one for each trillion
        rupees of Indian shares that foreign investors hold.
Yellow  The money going back out: a small arrowhead with the area of one of the seventy-five squares.
Finding "the market value of their stock of listed equities now stands at about Rs.75 trillion. On this
        base, a one-quarter exit of Rs.1 trillion is not large." (One in seventy-five is 1.3 per cent;
        the article says "less than 2 per cent".)

Picture Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM, open data,
        https://registry.opendata.aws/terrain-tiles/ . Land is every height above sea level, so a few
        low places below it, such as the Caspian shore, are drawn as water.

Illustrative: the black arrow is what foreigners now hold, which includes rising share prices, not only
money sent in. The dotted trail adds yellow beyond the true share. The directions mean nothing: the
money does not come from Africa or Arabia, or go back there. The shaft is five squares deep in the
square picture and three deep, and longer, in the wide one; the count is seventy-five in both.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/08/foreign-equity-investment-in-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The globe, centred near India. Terrain: Mapzen terrain tiles, from NASA SRTM and other open data."
ALT = ("A globe turned to India, with a broad black arrow pointing into the country and a thin dotted yellow trail "
       "leaving it, ending in a very small arrowhead.")
WORK = tl.CACHE / "foreign-equity-investment-in-india"
LON0, LAT0 = 79, 8


def world(lon, lat):
    """Heights at any array of places, from the four quarters of the world map."""
    el = np.full(lon.shape, -100, np.float32)
    for lo in (-90, 90):
        for la in (66.4, -66.4):
            t = tl.terrain(lo, la, 179.8, "square", WORK)
            k = 2 ** t.z * 256
            px = ((lon + 180) / 360 * k - t.x0).round().astype(int)
            py = ((1 - np.arcsinh(np.tan(np.radians(np.clip(lat, -85, 85)))) / math.pi) / 2 * k - t.y0).round().astype(int)
            h, w = t.el.shape
            ok = (px >= -4) & (px < w + 4) & (py >= -4) & (py < h + 4) & (np.abs(lat) < 84.9)
            el[ok] = t.el[py.clip(0, h - 1), px.clip(0, w - 1)][ok]
    return el


def globe(b, cx, cy, radius):
    """The half of the world around LON0, LAT0, seen from far away: sea in the middle shade, land darker."""
    yy, xx = (np.mgrid[0:b.h * tl.SS, 0:b.w * tl.SS] + .5) / (tl.U * tl.SS)
    x, y = (xx - cx) / radius, (cy - yy) / radius
    r = np.hypot(x, y)
    on = r < 1
    c, f = np.arcsin(np.clip(r, 0, 1)), math.radians(LAT0)
    lat = np.degrees(np.arcsin(np.clip(np.cos(c) * math.sin(f) + y * math.cos(f), -1, 1)))
    lon = LON0 + np.degrees(np.arctan2(x, np.cos(c) * math.cos(f) - y * math.sin(f)))
    lon = (lon + 180) % 360 - 180
    land = tl.soft(((world(lon, lat) > 0) & on).astype(np.float32), 5 * radius / 26) > .5
    base = np.zeros(r.shape + (3,), np.uint8)
    base[:] = b.p["g"]
    base[on] = b.p["s"]
    base[land & on] = tl.mix(b.p["s"], b.p["m"], .38)
    b.ground(base)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":                    # u: side of one square; cols: squares in each column of the arrow
        globe(b, 36.5, 36, 26)
        u, mid, tip, cols = 2.3, 30.5, 36, [5] * 10 + [9, 7, 5, 3, 1]
        trail, t, gap = ((37.4, 37.6), (35, 53), (12.8, 55.4)), 1.25, 2.3
        ox, oy = 9, 55.4
    else:
        globe(b, 45, 18, 16.5)
        u, mid, tip, cols = 1.65, 14.5, 44.7, [3] * 22 + [5, 3, 1]
        trail, t, gap = ((45.6, 19), (44, 32), (13.5, 30.5)), .95, 1.75
        ox, oy = 10, 30.5
    assert sum(cols) == 75
    for grow, col in ((.5, "g"), (0, "m")):
        for i, h in enumerate(cols):
            b.box(tip - (len(cols) - i) * u - grow, mid - h * u / 2 - grow, u + 2 * grow, h * u + 2 * grow, col)
    # the way out, back to the world: an arrowhead of four small squares, together the area of one
    b.curve(*trail, "y", t, gap)
    v = u / 2
    for grow, col in ((.5, "g"), (0, "y")):
        b.box(ox - grow, oy - 1.5 * v - grow, v + 2 * grow, 3 * v + 2 * grow, col)
        b.box(ox - v - grow, oy - v / 2 - grow, v + 2 * grow, v + 2 * grow, col)
    return b.image()
