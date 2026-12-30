"""An analysis of electricity outages in Delhi: who counts the consumers.

Shows     The street map of Delhi, divided among the companies that supply it. Each square stands for
          about ten lakh consumers: solid where the company counts the consumers an outage affects,
          a dotted outline where it does not. Tata Power has two solid squares (20 lakh), BSES Rajdhani
          three dotted ones (31 lakh) and BSES Yamuna two dotted ones (19 lakh).
Yellow    The area of Tata Power, the one company that counts the consumers affected.
Finding   Of the three private companies that supply Delhi, only one counts the consumers an outage
          affects. From the article: "Tata Power Delhi Distribution Ltd. reports outage data by zones and
          the number of consumers affected"; Rajdhani provides its data "without noting how many
          consumers were affected", and Yamuna's comes "without specifying feeder details or the
          number of consumers affected". Consumers: "BRPL supplies to 31 lakh consumers", "TPDDL supplies
          to 20 lakh", "BYPL supplies to 19 lakh".
Picture   Streets: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright
          The roads of the wide picture were fetched from the mirror overpass.kumi.systems, with the same
          query thumblib.streets() makes, because overpass-api.de was refusing connections that day.
          Outline of Delhi: Natural Earth, public domain, https://www.naturalearthdata.com/
Company areas  Checked on 2026-12-30 against BSES Rajdhani's own map, "Geographical Boundaries"
          (https://www.bsesdelhi.com/documents/55701/91943/Geo_boundaries.jpg, on its About page), which
          shows all three companies. The edges below were read off that map by eye and placed by the
          extent of Delhi, so which company serves which part is sure, and each edge is right to about
          1 or 2 km. That map corrected the first drawing: Patel Nagar and Shankar Road belong to BSES
          Yamuna, and Tata Power reaches down to Sadar Bazar. The names of the divisions on the
          companies' own pages agree with it. BSES's map is evidence only; none of it is reproduced.
          The pale centre is what that map leaves to the New Delhi Municipal Council. It takes in the
          cantonment, which the map does not name. The article leaves the council out.
Rounded   The squares are rounded to ten lakh. Where they stand inside each area means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2025/12/an-analysis-of-electricity-outages-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Delhi, India. Map data: OpenStreetMap contributors. Outline: Natural Earth. "
          "Company areas are approximate.")
ALT = ("A street map of Delhi divided among its power companies: the northern area is yellow with two solid "
       "squares, and the other areas hold five squares drawn only as dotted outlines.")

WORK = tl.CACHE / "an-analysis-of-electricity-outages-in"

# The edges of the areas (lon, lat), cut to the outline of Delhi. BSES Rajdhani has everything else.
RIVER = [(77.243, 28.95), (77.243, 28.75), (77.242, 28.72), (77.234, 28.706), (77.231, 28.684), (77.233, 28.662),
         (77.248, 28.652), (77.26, 28.638), (77.253, 28.618), (77.252, 28.595), (77.265, 28.584), (77.287, 28.573), (77.293, 28.567)]
TATA = [(76.7, 28.95), (76.7, 28.70), (76.963, 28.695), (77.065, 28.683), (77.133, 28.675), (77.16, 28.662), (77.199, 28.646),
        (77.206, 28.662), (77.215, 28.659), (77.233, 28.662)] + RIVER[4::-1]
YAMUNA_EAST = RIVER + [(77.6, 28.567), (77.6, 28.95)]
YAMUNA_WEST = [(77.16, 28.662), (77.199, 28.646), (77.206, 28.662), (77.215, 28.659), (77.233, 28.662), (77.248, 28.652),
               (77.26, 28.638), (77.253, 28.618), (77.246, 28.609), (77.235, 28.618), (77.217, 28.627), (77.215, 28.633),
               (77.206, 28.63), (77.193, 28.638), (77.184, 28.624), (77.171, 28.612), (77.164, 28.6), (77.156, 28.611),
               (77.158, 28.62), (77.171, 28.633), (77.148, 28.649)]
CENTRE = [(77.16, 28.662), (77.141, 28.654), (77.134, 28.661), (77.123, 28.652), (77.12, 28.645), (77.126, 28.626),
          (77.107, 28.601), (77.075, 28.567), (77.103, 28.55), (77.115, 28.561), (77.138, 28.57), (77.138, 28.579),
          (77.158, 28.588), (77.173, 28.565), (77.193, 28.56), (77.201, 28.552), (77.21, 28.56), (77.203, 28.566),
          (77.206, 28.571), (77.217, 28.571), (77.217, 28.582), (77.235, 28.584), (77.235, 28.618)] + YAMUNA_WEST[10:]

COUNTED = ((77.035, 28.775), (77.13, 28.735))
UNCOUNTED = ((76.955, 28.605), (77.045, 28.605), (77.17, 28.50),           # BSES Rajdhani
             (77.285, 28.69), (77.29, 28.622))                             # BSES Yamuna
# centre and width in km of the map, the side of a square in cells, and how much thinner the roads are
VIEW = {"square": ((77.10, 28.65, 56), 4, 1), "wide": ((77.09, 28.655, 92), 3, .75)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    W, H = b.w * tl.SS, b.h * tl.SS
    window, z, thin = VIEW[shape]
    v = tl.streets(*window, shape, WORK)
    cell = tl.U * tl.SS
    px = lambda pts: [(x * cell, y * cell) for x, y in (v.to(*q) for q in pts)]

    def mask(*rings):
        m = Image.new("L", (W, H), 0)
        for r in rings:
            ImageDraw.Draw(m).polygon(px(r), fill=255)
        return np.asarray(m) > 127

    delhi = mask(*tl.outline("Delhi", WORK))
    yam = mask(YAMUNA_EAST, YAMUNA_WEST) & delhi
    tata = mask(TATA) & delhi & ~yam
    mid = mask(CENTRE) & delhi & ~yam & ~tata
    base = np.zeros((H, W, 3), np.uint8)
    base[:] = p["g"]
    base[delhi] = p["q"]
    base[yam] = p["s"]
    base[mid] = p["g"]
    base[tata] = p["y"]
    # a line of the ground between the areas
    lab = np.zeros((H, W), np.uint8)
    for area, n in ((delhi, 60), (yam, 120), (mid, 180), (tata, 240)):
        lab[area] = n
    lab = Image.fromarray(lab)
    n = 25 if shape == "square" else 19
    line = np.asarray(lab.filter(ImageFilter.MaxFilter(n))) != np.asarray(lab.filter(ImageFilter.MinFilter(n)))
    roads = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(roads)
    for kind, pts in v.roads:
        w = {"motorway": .34, "trunk": .34, "primary": .26, "secondary": .16}.get(kind)
        if w:
            d.line(px(pts), fill=255, width=round(w * thin * cell), joint="curve")
    r = np.asarray(roads) > 127
    base[r & ~delhi] = p["q"]
    base[r & delhi] = p["s"]
    base[r & yam] = tl.mix(p["s"], p["m"], .25)
    base[r & mid] = p["q"]
    base[r & tata] = p["m"]
    base[line] = p["g"]
    b.ground(base)
    m = .6 * z / 4                                           # margin around a square
    for spots, ground in ((COUNTED, "y"), (UNCOUNTED, "g")):
        for q in spots:
            x, y = (c - z / 2 for c in v.to(*q))
            b.box(x - m, y - m, z + 2 * m, z + 2 * m, ground)
            if ground == "y":
                b.box(x, y, z, z, "m")
                continue
            s = z / 7
            for i in range(0, 7, 2):
                for cx, cy in ((i, 0), (i, 6), (0, i), (6, i)):
                    b.box(x + cx * s, y + cy * s, s, s, "m")
    return b.image()
