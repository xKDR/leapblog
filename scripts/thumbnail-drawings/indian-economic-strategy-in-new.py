"""Indian economic strategy in the new globalisation.

Shows: the world as seen from Bombay. Every straight line from Bombay is a true
direction and every length along it a true distance (an azimuthal equidistant map), so
North America is upside down at the top. Solid routes reach the six partners the
article names. Dotted routes to the United States and China stop at a bar.
Yellow: the six partners: the United Kingdom, the European Union, Japan, Canada,
Australia and South Korea.
Finding: "pivot aggressively and strategically towards a new core: the set of countries
we can term the 'OECD ex-US.' This group includes the United Kingdom, the European
Union, Japan, Canada, Australia, South Korea and many others" (index.qmd, "The New
Core"), and "we should wait for the US to find its feet one day" ("Engaging the Giants").
Picture from: Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM; open data;
https://registry.opendata.aws/terrain-tiles/. Land is ground above sea level and the
darker patches are above 1,500 metres. No border is drawn.
Illustrative: one point stands for each partner (London, Piraeus for the European
Union, Tokyo, Busan, Sydney, Toronto), for the United States (San Francisco) and for
China (the Pearl River). The routes are straight lines, not trade routes, and the
places where the two dotted ones stop have no meaning on the ground. The article names
no cities. It asks for barriers and careful engagement with China, not for no trade.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/08/indian-economic-strategy-in-new"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Land: Mapzen terrain tiles, from NASA SRTM and other open data. "
          "The map is centred on Bombay; no borders are drawn.")
ALT = ("A map of the world centred on Bombay, with solid yellow routes to six partners "
       "and dotted black routes towards the United States and China that stop short.")

WORK = tl.CACHE / "indian-economic-strategy-in-new"
LON0, LAT0 = 72.85, 18.95                                       # Bombay
R = 6371                                                        # the Earth's radius, km
# Bombay's cell on the board, kilometres per cell, and the size of the drawn marks
VIEW = {"square": (28, 44, 345, 1.0), "wide": (36, 24.2, 590, 0.75)}
# the dots of the two stopped routes, in cells: distance of the first from Bombay, spacing, side
DOTS = {"square": (3.6, 1.8, 0.9), "wide": (3.15, 1.05, 0.5)}
YES = [(-0.1, 51.5), (23.6, 37.9), (139.7, 35.6), (129.0, 35.1), (151.2, -33.9), (-79.4, 43.7)]   # UK, EU, Japan, Korea, Australia, Canada
NO = [(-122.4, 37.7), (113.6, 22.7)]                            # United States, China


def land_heights(shape, cx, cy, km):
    """Heights for every pixel of the picture, on a map true in distance and direction from Bombay."""
    w, h = tl.SIZES[shape]
    yy, xx = np.mgrid[0:h, 0:w] / 25
    dx, dy = (xx - cx) * km, (cy - yy) * km
    d = np.hypot(dx, dy) + 1e-6
    c, f0 = d / R, math.radians(LAT0)
    lat = np.arcsin(np.clip(np.cos(c) * math.sin(f0) + dy * np.sin(c) * math.cos(f0) / d, -1, 1))
    lon = math.radians(LON0) + np.arctan2(dx * np.sin(c), d * math.cos(f0) * np.cos(c) - dy * math.sin(f0) * np.sin(c))
    lon = (np.degrees(lon) + 180) % 360 - 180
    lat = np.degrees(lat)
    el = np.full((h, w), -100, np.float32)
    for lo in (-90, 90):
        for la in (66.4, -66.4):
            t = tl.terrain(lo, la, 179.8, "square", WORK)
            k = 2 ** t.z * 256
            px = ((lon + 180) / 360 * k - t.x0).round().astype(int)
            py = ((1 - np.arcsinh(np.tan(np.radians(np.clip(lat, -85, 85)))) / math.pi) / 2 * k - t.y0).round().astype(int)
            ok = ((px >= -4) & (px < t.el.shape[1] + 4) & (py >= -4) & (py < t.el.shape[0] + 4)
                  & (np.abs(lat) < 84.9) & (c < math.pi))       # past the far side of the Earth there is nothing
            el[ok] = t.el[py.clip(0, t.el.shape[0] - 1), px.clip(0, t.el.shape[1] - 1)][ok]
    return el


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    cx, cy, km, z = VIEW[shape]

    def to(lon, lat):
        a, f, d = math.radians(lat), math.radians(LAT0), math.radians(lon - LON0)
        c = math.acos(math.sin(a) * math.sin(f) + math.cos(a) * math.cos(f) * math.cos(d))
        x, y = math.cos(a) * math.sin(d), math.cos(f) * math.sin(a) - math.sin(f) * math.cos(a) * math.cos(d)
        k = R * c / math.hypot(x, y) / km
        return cx + x * k, cy - y * k

    def square(x, y, side, k):
        b.box(x - side * z / 2, y - side * z / 2, side * z, side * z, k)

    el = land_heights(shape, cx, cy, km)
    land = b.fit(tl.soft((el > 0).astype(np.float32), 2.5)) > 0.5
    high = b.fit(tl.soft((el > 1500).astype(np.float32), 5)) > 0.5
    base = np.zeros(land.shape + (3,), np.uint8)
    base[:] = p["g"]
    base[land] = p["s"]
    base[land & high] = tl.mix(p["s"], p["m"], 0.3)
    b.ground(base)

    for q in NO:                                                # dots that stop at a bar, and the place beyond it
        x, y = to(*q)
        L = math.hypot(x - cx, y - cy)
        ux, uy = (x - cx) / L, (y - cy) / L
        stop = L * (0.62 if q is NO[0] else 0.7)
        r, step, side = DOTS[shape]
        while r < stop - (1 if shape == "square" else 0.75):
            b.box(cx + ux * r - side / 2, cy + uy * r - side / 2, side, side)
            r += step
        ex, ey = cx + ux * stop, cy + uy * stop
        b.poly([(ex + (i * uy * 2 + j * ux * 0.5) * z, ey + (-i * ux * 2 + j * uy * 0.5) * z)
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        square(x, y, 3, "g")
        square(x, y, 2.2, "m")
    for w, k in ((1.7, "g"), (0.95, "y")):
        for q in YES:
            b.line([(cx, cy), to(*q)], w * z, k)
    for q in YES:
        square(*to(*q), 3.2, "g")
        square(*to(*q), 2.4, "y")
    square(cx, cy, 5, "g")
    square(cx, cy, 4, "m")
    square(cx, cy, 1.4, "y")
    return b.image()
