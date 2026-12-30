"""Gains from messy regulatory footprints: the planned city and the unplanned one, on one map.

Shows: the real streets of Delhi. Below, New Delhi, planned as a clean diagram. Above, the lanes
of the old walled city, Shahjahanabad, which grew without one.

Yellow: the old walled city, the untidy place that works.

Finding: overlapping regulators, and a choice between them, can serve society better than one
clean diagram of who controls what. The article gives no single number. The picture is its own
comparison: "Jane Jacobs (1961) and James C. Scott (1998) have emphasised that a highly legible,
master-planned city is rarely a thriving one."

Picture from: OpenStreetMap, through the Overpass API. Open (ODbL).

Illustrative: Delhi is our example; the article names no city there. The edge of the yellow area is
traced by eye along today's roads, not along the old wall. Four of the old gates, as OpenStreetMap
places them (Lahori, Ajmeri, Turkman and Delhi Gate), fall on or close to it. It leaves out the Red
Fort, to the east, and the northern tip at Kashmiri Gate is beyond the top of the picture. The area
of New Delhi drawn in black is likewise chosen by eye.

The wide picture shows small streets only inside the two cities; around them, only main roads.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/03/gains-from-messy-regulatory-footprints"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Old and New Delhi. Map data: OpenStreetMap contributors."
ALT = ("A street map of Delhi, with the tangled lanes of the old walled city on yellow above the straight avenues and "
       "circles of planned New Delhi in black.")

WORK = tl.CACHE / "gains-from-messy-regulatory-footprints"
# the two cities, in cells of the square picture
K = 64 / 700
OLD = [(x * K, y * K) for x, y in ((306, -5), (312, 60), (320, 100), (327, 155), (366, 208), (425, 237), (480, 256), (528, 268), (526, 185),
                                   (510, 160), (493, 130), (489, 104), (483, 60), (480, -5))]
NEW = [(x * K, y * K) for x, y in ((100, 520), (60, 590), (90, 720), (530, 720), (530, 420), (440, 320), (370, 275),
                                   (270, 285), (190, 360), (120, 440))]
NEAR = [(x + (x > 38) * .6 - (x < 31) * .6, y + .6) for x, y in OLD]     # takes in the roads along its edge
WIDTH = {"trunk": .5, "motorway": .5, "primary": .45, "secondary": .36, "tertiary": .28, "minor": .13}


def draw(shape):
    inside = tl.drawing_tools().inside
    b = tl.Board(shape, PAPER)
    v = tl.streets(77.222, 28.633, 7.2, "square", WORK, minor=True)
    roads, water, to, z = v.roads, v.water, v.to, 1

    def loud(pts):
        mid = np.mean([v.to(*p) for p in pts], 0)
        return inside(NEAR, *mid) or inside(NEW, *mid)

    if shape == "wide":
        far = tl.streets(77.225, 28.620, 11, "square", WORK)             # main roads of a wider area
        roads = far.roads + [r for r in v.roads if r[0] == "minor" and loud(r[1])]
        water = far.water
        k = 64 / 10.9 / (64 / 7.2)                                       # 10.9 km across, the same north edge
        to, z = lambda lon, lat: tuple(c * k + d for c, d in zip(v.to(lon, lat), WIDE)), .8
    for w in water:
        if len(w) > 2:
            b.poly([to(*p) for p in w], "q")
    lines = [(WIDTH[kind] * z, pts, loud(pts)) for kind, pts in sorted(roads, key=lambda r: WIDTH[r[0]])]
    for w, pts, mark in lines:
        if not mark:
            b.line([to(*p) for p in pts], w, "s" if w > .2 * z else tl.mix(b.p["q"], b.p["s"], .5))
    west, south, east, north = v.box
    b.poly([to(west + (east - west) * x / 64, north - (north - south) * y / 64) for x, y in OLD], "y")
    for w, pts, mark in lines:
        if mark:
            b.line([to(*p) for p in pts], w, "m")
    return b.image()


WIDE = (12.5, 0)                          # where the square's north-west corner falls in the wide picture, in cells
