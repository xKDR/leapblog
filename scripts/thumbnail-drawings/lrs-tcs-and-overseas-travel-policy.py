"""LRS TCS and overseas travel: A policy design critique.

Shows   Mumbai airport on the real streets around it, with a drawn plane. The main runway is cut into
        five equal parts.
Yellow  One part in five: the 20 per cent collected before the trip begins.
Finding "In 2020, the Finance Act introduced a friction of a 5 percent TCS, which it increased to 20
        percent in 2023 for purposes other than education and medical expenses" and "TCS is collected
        at the time of transaction, regardless of eventual tax liability."
Picture Roads, water and parks: OpenStreetMap contributors, ODbL. The two runways were traced by eye
        from a Sentinel-2 picture of 12 December 2026 (Copernicus: free to use and change).
Illustrative  The plane, its size and place; the width of the runways; the gaps between the five parts.
        20 per cent is the rate for purposes other than education and medical treatment, not for all.
        The article does not mention Mumbai airport: it stands for travel out of India.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2026/02/lrs-tcs-and-overseas-travel-policy"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Mumbai airport. Map data: OpenStreetMap contributors. Contains modified Copernicus Sentinel data 2026."
ALT = "A street map of Mumbai airport with a plane above it and the main runway cut into five equal parts, one of them yellow."
WORK = thumblib.CACHE / "lrs-tcs-and-overseas-travel-policy"

WIDTHS = {"motorway": .7, "trunk": .7, "primary": .6, "secondary": .5, "tertiary": .4, "minor": .28}
PLANE = ["..m......", "..mm.....", "m..mm....", "mmmmmmmmm", "m..mm....", "..mm.....", "..m......"]


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    v = thumblib.streets(72.8638, 19.0901, 5.2, "square", WORK, minor=True)
    # The runways' ends were read off the 5.2 km satellite picture, laid on a board of 64 cells;
    # at() moves them to this window. Middle of the window, its width in km, and the plane's centre:
    if shape == "square":
        lon, lat, km, (sx, sy), (X, Y) = 72.8650, 19.0885, 4.5, (33.55, 34.18), (40.5, 18.5)
    else:
        lon, lat, km, (sx, sy), (X, Y) = 72.8641, 19.0901, 5.0, (32.4, 32.0), (43.5, 9.6)
    v.box, v.shape = thumblib._window(lon, lat, km, shape), shape
    for r in v.parks + [r for _, r in v.buildings]:                     # a park also marked as a building is filed there
        b.poly([v.to(*q) for q in r], "q")
    for r in v.water:
        b.poly([v.to(*q) for q in r], "s")
    for k, line in v.roads:
        b.line([v.to(*q) for q in line], WIDTHS[k], "q")
    z = 1.156 if shape == "square" else 5.2 / km
    at = lambda x, y: (b.cols / 2 + (x - sx) * z, b.rows / 2 + (y - sy) * z)
    b.line([at(22, 18.9), at(50.4, 45.3)], 1.9, "s")                    # the second runway
    (x0, y0), (x1, y1) = at(11.3, 34.6), at(53.5, 33.4)                 # the main runway, in five
    n = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    b.poly([(x0 - .6, y0 - 2.6), (x1 + .6, y1 - 2.6), (x1 + .6, y1 + 2.6), (x0 - .6, y0 + 2.6)], "g")
    for i in range(5):
        (a, c), (d, e) = n(i / 5 + .008), n((i + 1) / 5 - .008)
        b.poly([(a, c - 2), (d, e - 2), (d, e + 2), (a, c + 2)], "m" if i else "y")
    for j, r in enumerate(PLANE):
        for i, ch in enumerate(r):
            if ch == "m":
                b.box(X - 6.75 + i * 1.5, Y - 5.25 + j * 1.5, 1.5, 1.5, "m")
    return b.image()
