"""Thumbnail for "Analysing the Odisha Land Rights to Slum Dwellers Act, 2017" (2018-03-13).

Shows: the real lanes of Salia Sahi in Bhubaneswar, in black, with the planned city quiet around it, and
eight homes drawn in.

Yellow: the homes that get a place on the map. The article: "The Act creates a working title through the
instrument of a Certificate of Land Right, which grants the right to occupy a particular piece of land."

The real picture: roads and buildings 1.5 km (square) and 2.3 km (wide) across around 20.30 N, 85.81 E.
Map data: OpenStreetMap contributors (ODbL), https://www.openstreetmap.org/copyright. The map is of today,
not of 2018. The place agrees with the coordinates Wikipedia gives for Salia Sahi, which news reports call
the largest slum in Bhubaneswar and in Odisha.

Illustrative: the number of homes (eight), where they stand and the edge of the settlement are ours. The
picture shows that homes get land, not that the land cannot be sold. Press reports of 2017 say that the Act
was for municipalities and notified area councils and that slums in the municipal corporations, Bhubaneswar
being one, came under an amendment of the Municipal Corporation Act with similar terms. The text of that
amendment was not checked. So the place stands for Odisha's slums in general.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/03/analysing-odisha-land-rights-to-slum"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Salia Sahi, Bhubaneswar. Map data: OpenStreetMap contributors, ODbL, changed."
ALT = 'A map of the crowded lanes of a settlement in Bhubaneswar with eight yellow homes drawn among them.'

WORK = tl.CACHE / "analysing-odisha-land-rights-to-slum"
S = tl.U * tl.SS


mt = tl.drawing_tools()
LON, LAT, KM = 85.8132, 20.3025, 1.5                     # Salia Sahi, Bhubaneswar
# where the homes stand and about where the settlement lies, in cells of the square
HOUSES = ((16.4, 18), (31, 20), (45.6, 17), (23, 30), (39, 30.6), (13.4, 37.6), (31, 40), (48.4, 39))
AREA = ((14, 4), (58, 7.6), (60, 14), (54.6, 30), (57, 38), (50, 39.6), (46.5, 42), (31, 43), (31, 49), (26, 49), (26, 46), (0, 40.6), (6, 26), (13, 24))


def house(b, x, y, w, k="m", door="g"):
    """A small house with a roof of sheets, standing on y, its left wall at x."""
    b.poly([(x - w * .1, y - w * .55), (x + w * .5, y - w * 1.02), (x + w * 1.1, y - w * .55)], k)
    b.box(x, y - w * .56, w, w * .56, k)
    b.box(x + w * .38, y - w * .36, w * .24, w * .36, door)


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    west, south, east, north = tl._window(LON, LAT, KM, "square")
    geo = lambda x, y: (west + x / 64 * (east - west), north - y / 64 * (north - south))
    # the wide map takes in more of the town on both sides, and is moved north to hold the whole settlement
    v = tl.streets(LON, LAT + .00085 if wide else LAT, 2.3 if wide else KM, shape, work=WORK, minor=True, buildings=True)
    f = KM / 2.3 if wide else 1                              # cells of the wide map for one of the square
    width = {"motorway": 1.5, "trunk": 1.5, "primary": 1.5, "secondary": 1.2, "tertiary": 1}
    for name, ring in v.buildings:
        b.poly([v.to(*p) for p in ring], "s")
    for kind, line in v.roads:
        if kind != "minor":
            b.line([v.to(*p) for p in line], width.get(kind, .42) * f, "s")
    lanes = [[v.to(*p) for p in line] for kind, line in v.roads if kind == "minor"]
    area = [v.to(*geo(*p)) for p in AREA] if wide else AREA
    for black in (False, True):
        for line in lanes:
            x, y = np.mean(line, 0)
            if mt.inside(area, x, y) == black:
                b.line(line, (.5 if black else .42) * (.85 if wide else 1), "m" if black else "s")
    w = 4.1 if wide else 5.4
    g = w / 5.4
    for hx, hy in HOUSES:
        x, y = hx, hy
        if wide:                                             # the middle of the foot stays on its spot
            x, y = v.to(*geo(hx + 2.7, hy))
            x -= w / 2
        b.poly([(x - 1.3 * g, y - 2.9 * g), (x + w / 2, y - w * 1.02 - g), (x + w + 1.3 * g, y - 2.9 * g),
                (x + w + .7 * g, y + .7 * g), (x - .7 * g, y + .7 * g)], "g")
        house(b, x, y, w, "y", "m")
    return b.image()
