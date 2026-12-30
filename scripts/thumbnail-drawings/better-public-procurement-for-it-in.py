"""Better public procurement for IT in India.

Shows the real streets of central New Delhi, with a plain columned building for the government on the
central axis, between Rashtrapati Bhavan and India Gate. Three computers stand for the three systems
the article studies: Aadhaar, Passport Seva and MCA-21. The dotted line from each stops at a bar, short
of the government. Yellow: the three systems, and the bars where each handover stops.

Finding: "Our general findings are that the Indian government finds it difficult to take on the IT
project after the vendor has completed the contract." The three cases: "we delve into three cases of
large-scale IT projects in India --- Aadhaar, Passport Seva, and MCA-21."

Real picture: roads, railways, water and parks from OpenStreetMap (ODbL), fetched by thumblib.streets().
The square map is 5 km across and the wide one 7 km, both centred on 28.6143 N, 77.2078 E.
The wide one is cut from an 11 km map of the same streets.

Illustrative: the places of the computers are not the addresses of the projects, and the building is a
sign for government, not a portrait of a real one. Its place was checked against OpenStreetMap: it
covers the government quarter between Rashtrapati Bhavan (77.1996 E) and the Central Secretariat
(77.2123 E).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/10/better-public-procurement-for-it-in"
PAPER = "blush"
KIND = "real picture"
CREDIT = "The streets of central New Delhi. Map data: OpenStreetMap contributors."
ALT = ("Three yellow computers on a street map of central New Delhi, each joined to a government building "
       "by a dotted line that stops at a yellow bar.")
WORK = thumblib.CACHE / "better-public-procurement-for-it-in"
CENTRE = (77.2078, 28.6143)
ROAD = {"motorway": .5, "trunk": .5, "primary": .45, "secondary": .38, "tertiary": .3}


def city(b, v):
    for ring in v.parks + v.water:
        if len(ring) > 3:
            b.poly([v.to(*q) for q in ring], "q")
    for line in v.rail:
        b.line([v.to(*q) for q in line], 0.12, "s")
    for kind, line in v.roads:
        b.line([v.to(*q) for q in line], ROAD.get(kind, .2), "s")


def government(b, x, y):
    """14 wide and 15 high, with its margin; the building itself is 13 by 13."""
    b.box(x, y, 14, 15, "g")
    for i in range(4):
        b.box(x + 6 - i * 1.5, y + 1 + i, 2 + i * 3, 1)
    b.box(x + 1, y + 5, 12, 1)
    for i in range(4):
        b.box(x + 2 + i * 2.8, y + 7, 1.6, 4)
    b.box(x + 1, y + 12, 12, 1); b.box(x + .5, y + 13, 13, 1)


def computer(b, x, y):
    """14 wide and 13 high."""
    b.box(x - .6, y - .6, 15.2, 11.2, "g"); b.box(x + 2.4, y + 10, 9.2, 3.6, "g")
    b.box(x, y, 14, 10); b.box(x + 1, y + 1, 12, 8, "y")
    b.box(x + 6, y + 10, 2, 2); b.box(x + 3, y + 12, 8, 1)


def link(b, pts, bar):
    """The dotted line from a computer, and the bar it stops at."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        b.box(min(x0, x1) - .5, min(y0, y1) - .5, abs(x1 - x0) + 2, abs(y1 - y0) + 2, "g")
    b.path(pts, "m", 1, 2)
    b.box(bar[0] - .5, bar[1] - .5, bar[2] + 1, bar[3] + 1, "g"); b.box(*bar, "y")


def square(b):
    city(b, thumblib.streets(*CENTRE, 5, "square", WORK))
    government(b, 25, 26)
    link(b, [(11.5, 23.5), (11.5, 33.5), (17.5, 33.5)], (20, 31, 1.5, 6))
    link(b, [(51.5, 23.5), (51.5, 33.5), (45.5, 33.5)], (42.5, 31, 1.5, 6))
    link(b, [(31.5, 48), (31.5, 46)], (29, 43.5, 6, 1.5))
    computer(b, 5, 9); computer(b, 45, 9); computer(b, 25, 50)


def wide(b):
    """One system to the west of the government and two to the east, so that India Gate shows between them."""
    v = thumblib.streets(77.225, 28.62, 11, "square", WORK)   # a larger map, which holds the whole window
    v.box, v.shape = thumblib._window(*CENTRE, 7, "wide"), "wide"
    city(b, v)
    government(b, 25, 10.5)
    link(b, [(18.5, 17.5), (20.5, 17.5)], (23, 15, 1.5, 6))
    link(b, [(43.5, 3.5), (31.5, 3.5), (31.5, 5.5)], (29, 7.5, 6, 1.5))
    link(b, [(43.5, 31.5), (31.5, 31.5), (31.5, 29.5)], (29, 27, 6, 1.5))
    computer(b, 3, 11.5); computer(b, 46, 2.5); computer(b, 46, 20.5)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (square if shape == "square" else wide)(b)
    return b.image()
