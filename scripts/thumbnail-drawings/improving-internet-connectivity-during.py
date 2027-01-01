"""Thumbnail for "Improving internet connectivity during the COVID-19 pandemic" (2020-09-22).

Shows: the world's telegraph cables as a map of 1901 shows them, with a wifi sign on each of the
article's four places: Panama, South Africa, Kenya and Kerala.

Yellow: the four places whose measures the article studies. The article: "By examining the regulatory
response in Panama, South Africa, Kenya, and India (specifically Kerala), the paper presents various
policy options that can be used by a government".

The real picture: the map "Eastern Telegraph Co.'s system and its general connections", 1901, unknown
author, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:1901_Eastern_Telegraph_cables.png
Coasts: Natural Earth, public domain.

Illustrative: the main cable routes are traced by hand from the old map, so they are close and not
exact, and its lettering and smaller lines are left out. The wide picture follows four
of the routes a little further. The cables are of 1901 and are not today's
internet. The places are set from their longitude and latitude on the map's own grid; each sign is
larger than its place, and the one for Kerala covers much of the south of India. Only coasts are
drawn: no border of any country is shown.
"""
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/09/improving-internet-connectivity-during"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Cable routes traced from the Eastern Telegraph Company's map of its system, unknown author, 1901, public domain, "
          "via Wikimedia Commons, changed. Coasts: Natural Earth.")
ALT = "A world map with the telegraph cables of 1901 and a yellow wifi sign on Panama, South Africa, Kenya and Kerala."

WORK = tl.CACHE / "improving-internet-connectivity-during"
PLACES = {"Panama": (-79.5, 9), "South Africa": (24, -31), "Kenya": (37.5, 0), "Kerala": (76.5, 10)}
# the part of the 1901 map that is used, in its own pixels; the size of the signs; their white margin
LAYOUT = {"square": ((415, 275, 1375, 1235), 1, .4), "wide": ((360, 482, 1432, 1085), .95, .4)}

# the cable routes of the 1901 map, traced by hand from its red lines, in the map's own pixels less (440, 420)
CABLES = [
    [(205, 155), (260, 118), (320, 106), (380, 116), (427, 149)], [(205, 156), (300, 128), (427, 149)],
    [(190, 167), (300, 150), (427, 149)], [(190, 167), (225, 207), (320, 176), (427, 149)],
    [(118, 215), (160, 192), (205, 156)], [(118, 215), (240, 232), (335, 228), (415, 228)], [(335, 228), (427, 149)],
    [(-40, 132), (0, 140), (60, 155), (118, 190), (118, 215)],
    [(427, 149), (412, 190), (422, 236), (447, 240), (497, 230)], [(427, 149), (424, 190), (432, 232), (447, 240)],
    [(447, 240), (497, 230), (545, 246), (600, 268), (622, 290), (668, 370)], [(545, 246), (604, 262), (628, 290), (668, 370)],
    [(668, 370), (740, 352), (803, 338)], [(668, 370), (740, 364), (803, 338)], [(803, 338), (838, 368), (900, 384), (960, 410)],
    [(427, 149), (500, 118), (620, 90), (760, 92), (960, 84)], [(427, 149), (500, 140), (600, 212), (690, 268), (735, 304), (785, 292), (803, 338)],
    [(422, 236), (385, 268), (352, 335), (343, 378), (300, 455)], [(427, 238), (395, 268), (363, 335), (350, 382), (300, 455)],
    [(300, 455), (285, 508), (255, 540), (236, 590), (210, 602)], [(300, 455), (320, 492), (292, 542), (238, 596)],
    [(210, 602), (168, 596), (128, 590)], [(128, 590), (121, 500), (97, 460), (90, 425), (89, 387), (52, 370), (12, 335), (12, 300), (40, 284)],
    [(89, 387), (100, 360), (110, 335), (165, 345), (190, 370), (215, 400), (250, 425), (300, 455)],
    [(118, 215), (112, 275), (110, 335)], [(118, 215), (85, 270), (88, 312), (110, 335)],
    [(350, 382), (385, 372), (402, 408), (440, 416), (495, 404), (508, 465), (516, 525), (556, 600)],
    [(385, 372), (378, 420), (385, 463), (452, 500), (492, 572), (556, 600)],
    [(668, 370), (704, 385), (690, 425), (655, 460), (654, 520), (622, 572), (580, 602), (556, 600)],
    [(655, 460), (724, 456), (735, 525), (690, 560), (622, 572)], [(735, 525), (820, 528), (960, 512)],
]
# where the routes go on past the square: to Vancouver, across Russia, past Singapore and to Perth; only the wide picture reaches them
BEYOND = [[(-115, 158), (-80, 142), (-40, 132)], [(960, 84), (1060, 82)], [(960, 410), (1030, 465)], [(960, 512), (1000, 590)]]


def fan(b, cx, cy, s):
    """A wifi sign: a dot and two arcs over it, s times its size."""
    w = .9 * s
    b.dot(cx, cy, w * .85, "m")
    for i in range(2):
        r = (2.15 + i * 1.6) * s
        b.poly([(cx + (r + e * w / 2) * math.sin(math.radians(d)), cy - (r + e * w / 2) * math.cos(math.radians(d)))
                for e in (1, -1) for d in np.linspace(-45 * e, 45 * e, 90)], "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    (left, top, right, bottom), s, edge = LAYOUT[shape]
    k = 64 / (right - left)

    def cell(x, y):                                  # the map's pixels to cells of the drawing
        return (x - left) * k, (y - top) * k

    def place(lon, lat):                             # by the map's grid: near the equator 10 degrees are about 47 pixels
        return cell(903 + lon * 4.70, 846 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * 269)

    tl.commons("File:1901 Eastern Telegraph cables.png", WORK, None)   # the map CABLES was traced from
    tl.outline("Kerala", WORK)                       # fetches the Natural Earth file if it is not there
    land = Image.new("L", (b.w * tl.SS, b.h * tl.SS), 0)
    d = ImageDraw.Draw(land)
    for f in json.loads((tl.SHARED / "natural-earth" / "admin-1.geojson").read_text())["features"]:
        g = f["geometry"] or {"type": "Polygon", "coordinates": []}
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            pts = [tuple(50 * v for v in place(p[0], max(-84, min(84, p[1])))) for p in (poly[0] if poly else [])]
            if len(pts) > 2:
                d.polygon(pts, fill=255, outline=255)    # all land in one tone: only the coasts show
    b.ground(tl.clean(np.where((np.asarray(land) > 127)[..., None], b.p["s"], b.p["g"]).astype(np.uint8), 9))
    for route in CABLES + (BEYOND if shape == "wide" else []):
        b.line([cell(x + 440, y + 420) for x, y in tl.drawing_tools().smooth(route)], .34, "m")
    for lon, lat in PLACES.values():
        x, y = place(lon, lat)
        h = 3.5 * s
        b.box(x - h - edge, y - h - edge, 2 * (h + edge), 2 * (h + edge), "g")
        b.box(x - h, y - h, 2 * h, 2 * h, "y")
        fan(b, x, y + 2 * s, s)
    return b.image()
