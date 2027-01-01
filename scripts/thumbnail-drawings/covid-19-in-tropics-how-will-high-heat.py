"""Thumbnail for "Covid-19 in the tropics: How will high heat and humidity shape the outcomes?" (2020-05-04).

Shows   The globe drawn as the virus, with its spikes. The coasts are real and there are no borders. Two pale
        squares mark Lombardy and Wuhan, two of the three outbreaks in the article's table (New York is on the
        other side of the globe).
Yellow  The belt of the tropics, 23.44 degrees north and south.
Finding "we do not have data yet on spread of the virus under conditions similar to those for India in June."
        The table it comes from "compares the temperature and humidity recorded for Wuhan, Lombardy and New York
        city during the outbreak with those expected for cities in the tropics such as Singapore, Trivandrum and Delhi".
Source  Coasts from Terrain Tiles on AWS (NASA SRTM and other open data), asked to be credited.
Illustrative  The squares are not to scale. Lombardy's is moved a little north and east to sit clear of the
        coast; Wuhan's (drawn at 32 N, 112.8 E) is about two degrees north-west of the city (30.6 N, 114.3 E),
        as in the picked option. Delhi lies just north of the belt. The picture does not say that heat works.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/covid-19-in-tropics-how-will-high-heat"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Coasts: Mapzen terrain tiles, from NASA SRTM and other open data, changed."
ALT = "A globe drawn as a virus with spikes, with the belt of the tropics in yellow and two pale squares on Wuhan and Lombardy."

WORK = tl.CACHE / "covid-19-in-tropics-how-will-high-heat"

CUT = 23.44                                          # the tropics, in degrees
OUTBREAK = [(112.8, 32), (11, 47.5)]                 # Wuhan and Lombardy
# the globe's centre, and the size of the whole virus against the square one
LAYOUT = {"square": (32, 32, 1.0), "wide": (32, 18, 17.2 / 26.85)}


def world(lon, lat):
    """Heights at each lon, lat, from four windows of terrain tiles."""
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


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, cy, z = LAYOUT[shape]
    R, lon0, lat0 = 20.5 * z, 78, 12
    n = 14
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        p = lambda d: (cx + d * math.cos(a), cy + d * math.sin(a))
        b.line([p(R - z), p(R + 4.6 * z)], 1.7 * z, "m")
        u, v = p(R + 5.2 * z)
        b.line([(u - 1.7 * z * math.sin(a), v + 1.7 * z * math.cos(a)), (u + 1.7 * z * math.sin(a), v - 1.7 * z * math.cos(a))], 2.3 * z, "m")
    b.dot(cx, cy, R + .9 * z, "m")
    yy, xx = (np.mgrid[0:b.h * tl.SS, 0:b.w * tl.SS] + .5) / (tl.U * tl.SS)
    x, y = (xx - cx) / R, (cy - yy) / R
    r = np.hypot(x, y)
    on = r < 1
    c, f = np.arcsin(np.clip(r, 0, 1)), math.radians(lat0)
    lat = np.degrees(np.arcsin(np.clip(np.cos(c) * math.sin(f) + y * math.cos(f), -1, 1)))
    lon = (lon0 + np.degrees(np.arctan2(x, np.cos(c) * math.cos(f) - y * math.sin(f))) + 180) % 360 - 180
    land = tl.soft(((world(lon, lat) > 0) & on).astype(np.float32), 5) > .5
    belt = np.abs(lat) < CUT
    a = np.asarray(b.im).copy()
    a[on] = b.p["q"]
    a[on & belt] = b.p["y"]
    a[on & land] = b.p["m"]
    b.ground(a)
    for lo, la in OUTBREAK:
        la1, dl = math.radians(la), math.radians(lo - lon0)
        px = cx + R * math.cos(la1) * math.sin(dl)
        py = cy - R * (math.cos(f) * math.sin(la1) - math.sin(f) * math.cos(la1) * math.cos(dl))
        h = .9 * max(z, .8)
        b.box(px - h, py - h, 2 * h, 2 * h, "g")
    return b.image()
