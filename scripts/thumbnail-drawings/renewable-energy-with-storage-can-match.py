"""Renewable energy with storage can match coal's reliability: a real solar and storage site, with the hours round it.

Shows     Pinnapuram, Andhra Pradesh, from a satellite: the panels of the Kurnool solar park and its neighbours
          in black, and the two reservoirs of the pumped storage plant. Round them are 24 squares, one an hour,
          clockwise with noon at the top centre: 8 solar hours (10 am to 6 pm) black, the other 16 yellow.
Yellow    The storage: the two reservoirs, and the 16 hours outside the solar day that it has to cover.
Finding   "The answer was striking: 'thermal-mimic' firm renewable power cleared at Rs 5.25-5.26/kWh, fixed in
          nominal terms for 25 years." The hours are from the auction's terms: "six hours nominated by the buyer
          within the 6 p.m.-10 a.m. window ... and 50-60% during solar hours".
Picture   Sentinel-2, Copernicus, 13 December 2026; free to use and change. The wide picture uses a larger window
          of the same place.
Checked   OpenStreetMap places the Kurnool Ultra Mega Solar Park at 15.672 N, 78.292 E and Greenko Road,
          Pinnapuram, at 15.609 N, 78.263 E: the black parks and the reservoirs.
Not in the article: this plant is a true example of solar with storage, but the article does not name it and is
          mostly about batteries. That the two reservoirs are the pumped storage plant's is read from the picture
          (two joined, walled pools) and general knowledge, not from a source that names them. The panels are
          picked out by colour, so their edges are approximate, and those outside the ring are left out, as are
          dark fields in the wide picture that the colour test mistook for panels. In the
          wide picture the large lake in the east is a different reservoir, so it is not yellow.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/09/renewable-energy-with-storage-can-match"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Pinnapuram pumped storage plant and Kurnool solar park, Andhra Pradesh, India. "
          "Contains modified Copernicus Sentinel data 2026.")
ALT = ("Satellite view of solar parks and two yellow storage reservoirs, ringed by 24 squares for the hours of the day: "
       "8 black for the solar hours and 16 yellow for the rest.")
WORK = tl.CACHE / "renewable-energy-with-storage-can-match"
DATES = ("2025-10-01", "2026-12-30")


def loop(cx, cy, rx, ry, n, power):
    """n points evenly spaced along a rounded loop, clockwise, the first half a step after the top."""
    t = np.linspace(-math.pi / 2, 1.5 * math.pi, 20001)
    c, s = np.cos(t), np.sin(t)
    x = cx + rx * np.sign(c) * np.abs(c) ** (2 / power)
    y = cy + ry * np.sign(s) * np.abs(s) ** (2 / power)
    far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    at = (np.arange(n) + .5) / n * far[-1]
    return list(zip(np.interp(at, far, x), np.interp(at, far, y)))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, cell = b.p, tl.U * tl.SS
    H, W = b.h * tl.SS, b.w * tl.SS
    yy, xx = np.mgrid[0:H, 0:W]
    if shape == "square":                                           # 18 km across
        im = tl.satellite(78.26, 15.62, 11, WORK, *DATES).crop((190, 0, 1990, 1800))
        k, ring = 1, loop(32, 32, 28, 28, 24, 2)
        near = np.hypot(xx / cell - 32, yy / cell - 32) < 25.4
        zone = (xx > 22 * cell) & (xx < 46 * cell) & (yy > 28 * cell) & (yy < 54 * cell)
    else:                                                           # 32 km across, the same centre
        im = tl.satellite(78.26, 15.62, 18, WORK, *DATES).crop((200, 630, 3400, 2430))
        k, ring = .56, loop(32, 18, 28.6, 14.6, 24, 3.2)
        near = np.abs((xx / cell - 32) / 26) ** 3.2 + np.abs((yy / cell - 18) / 12.4) ** 3.2 < 1
        near &= ~((xx > 42 * cell) & (yy < 16 * cell)) & ~((xx < 20 * cell) & (yy > 20 * cell))      # dark fields, not panels
        px = lambda raw: (raw / 1400 * 3600 - np.array([200, 630])) / 50        # raw: read off a 1400 px copy
        (zx0, zy0), (zx1, zy1) = px(np.array([640, 600])), px(np.array([840, 845]))
        zone = (xx > zx0 * cell) & (xx < zx1 * cell) & (yy > zy0 * cell) & (yy < zy1 * cell)
    a = np.asarray(b.cover(im), np.float32) / 255
    r, g, bl = (tl.soft(a[..., i], 5 * k) for i in range(3))
    l = (r + g + bl) / 3
    base = tl.poster(tl.soft(l, 14 * k), (0.24, 0.36), (p["s"], p["q"], p["g"]))
    base = tl.clean(base, 9).copy()
    panels = (bl - r > -0.055) & (l > 0.16) & (l < 0.5)
    water = l < 0.105
    base[panels & near & (tl.soft(panels.astype(np.float32), 26 * k) > 0.33)] = p["m"]
    base = tl.clean(base, 9).copy()
    base[tl.soft((water & zone).astype(np.float32), 14 * k) > 0.12] = p["g"]
    base[water & zone] = p["y"]
    b.ground(tl.clean(base, 9))
    for i, (x, y) in enumerate(ring):                               # hour i after noon
        b.box(x - 1.9, y - 1.9, 3.8, 3.8, "g")
        b.box(x - 1.4, y - 1.4, 2.8, 2.8, "m" if i < 6 or i >= 22 else "y")
    return b.image()
