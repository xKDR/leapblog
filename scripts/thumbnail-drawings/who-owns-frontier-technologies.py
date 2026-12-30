"""Who owns frontier technologies? (2026-11-21)

Shows: the chip plant of TSMC, a Taiwanese firm, in Phoenix, Arizona, from a satellite. A dotted line
leads from the plant to a drawn chip, from the chip to its patent, and from there off the map.
Yellow: the frame around the plant, the core of the chip, the patent, and the line to its owner.
Finding: a country can host the plant and not own the technology. "In each case the host country
becomes a production site in a value chain run by a foreign firm." The article names this plant:
"One of the largest American awards, of up to US$6.6 billion, went to the Arizona subsidiary of
TSMC, a Taiwanese firm." The picture carries this argument, not the article's 12 per cent.

Picture from: Sentinel-2, scene S2C_12SUC_20261227_0_L2A of 27 December 2026 (Copernicus, free to
use and change), about 33.77 N, 112.16 W.

Checked: OpenStreetMap puts TSMC Arizona Fab 21 at 33.7779 N, 112.1622 W, and its gatehouses on West
Dove Valley Road at 33.785 N; all of these fall inside the yellow frame. Not verified: the frame's
exact edges, which are drawn by eye around the built-up site and are not the legal plot. Illustrative:
the chip (it is no particular product) and the direction in which the line leaves the map.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/11/who-owns-frontier-technologies"
PAPER = "sage"
KIND = "real picture"
CREDIT = "TSMC plant, Phoenix, Arizona. Contains modified Copernicus Sentinel data 2026."
ALT = ("A satellite view of a chip plant in Arizona framed in yellow, with a dotted yellow line leading from it to a "
       "drawn chip, on to a patent, and off the edge of the map.")
WORK = thumblib.CACHE / "who-owns-frontier-technologies"


def fields(b, im):
    """Land in pale tones, bright grey roofs and roads in the main colour."""
    p = b.p
    a = np.asarray(b.cover(im), np.float32) / 255
    a = np.stack([thumblib.soft(a[..., i], 2) for i in range(3)], -1)
    sat = (a.max(-1) - a.min(-1)) / (a.max(-1) + 1e-3)
    g = thumblib.lum(a * 255)
    base = thumblib.poster(thumblib.soft(g, 10), (0.36, 0.5), (p["s"], p["q"], p["g"]))
    base[(g > 0.62) & (sat < 0.24)] = p["m"]
    b.ground(thumblib.clean(base, 7))


def sheet(b, x, y, u):
    """A patent: a page with a folded corner, a drawing and lines. 6 x 7 units of u cells."""
    part = lambda i, j, w, h, k: b.box(x + i * u, y + j * u, w * u, h * u, k)
    b.box(x - 0.8, y - 0.8, 6 * u + 1.6, 7 * u + 1.6, "g")
    part(0, 0, 6, 7, "y"); part(5, 0, 1, 1, "g")
    part(1, 1, 3, 2.5, "m"); part(1, 4.3, 4, 0.6, "m"); part(1, 5.5, 4, 0.6, "m")


def chip(b, x, y, u=1.0):
    """A chip, 19 x 19 units of u cells: a square body, five pins on each side, a yellow core."""
    part = lambda i, j, w, h, k: b.box(x + i * u, y + j * u, w * u, h * u, k)
    part(3.2, -0.8, 12.6, 20.6, "g"); part(-0.8, 3.2, 20.6, 12.6, "g"); part(1.2, 1.2, 16.6, 16.6, "g")
    for i in range(5):
        at = 4 + i * 2.5
        part(at, 0, 1, 19, "m"); part(0, at, 19, 1, "m")
    part(2, 2, 15, 15, "m"); part(4, 4, 11, 11, "g"); part(4.6, 4.6, 9.8, 9.8, "m")
    part(6.5, 6.5, 6, 6, "y")


def dots(b, pts):
    """Yellow squares two cells apart, each with a thin margin of the ground."""
    for x, y in pts:
        b.box(x - 0.3, y - 0.3, 1.6, 1.6, "g")
    for x, y in pts:
        b.box(x, y, 1, 1, "y")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        fields(b, thumblib.satellite(-112.1615, 33.7735, 3, WORK, "2025-12-30", "2026-12-30"))
        frame, core, page = (12, 16.6, 30.4, 17.4), (23, 41.2, 1), (4.6, 45.1, 1.6)
        route = [(32, 35.1), (32, 37.1), (32, 39.1)] + [(x, 50.2) for x in (20.8, 18.6, 16.4, 2.2, 0.2)]
    else:
        fields(b, thumblib.satellite(-112.1888, 33.7792, 3.9, WORK, "2025-12-30", "2026-12-30"))
        frame, core, page = (37.3, 11.3, 23.4, 13.4), (17, 10.4, 0.8), (4.3, 13.6, 1.25)
        route = [(x, 17.5) for x in (35.2, 33.2, 15, 13, 2.2, 0.2)]
    x, y, w, h = frame
    b.frame(x - 0.4, y - 0.4, w + 0.8, h + 0.8, "g", 1.8)
    b.frame(x, y, w, h, "y", 1)
    dots(b, route)
    chip(b, *core)
    sheet(b, *page)
    return b.image()
