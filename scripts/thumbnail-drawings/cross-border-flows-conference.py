"""Call for papers: Cross-Border Flows and Frictions in India (Goa, 3 to 5 July 2026).

Shows   A plan of Goa harbour published in 1775; the conference meets in Goa. A ship follows the
        chart's own channel over the bar and into the river. Two other routes stop short, one at the
        fort of Aguada and one at the shoals.
Yellow  The one route that gets through.
Finding None with a number. The call is for work on "the nature, sources, and consequences of
        cross-border frictions" and on "the case for a more open and resilient capital account".
Picture "Plan of Goa Harbour on the Malabar Coast by Reeves Woodson", published by A. Dalrymple,
        5 January 1775 (both read off the sheet). Public domain, Wikimedia Commons:
        File:Admiralty Chart No 793 Goa Harbour, with a View, Published 1775.jpg
Checked The yellow route runs along the line P to R, which the chart's key calls "The Channel over
        the Bar of Goa", then up the line of soundings into the river.
Illustrative  The two stopped routes, their number and where they stop; the ship; the squared turns
        of the route.
Removed from the plan  The library's red stamp and, in the wide picture, the part of the printed key
        that falls inside the frame.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "announcements/2026/07/cross-border-flows-conference"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Plan of Goa harbour, Reeves Woodson, published by A. Dalrymple, 1775, public domain, via Wikimedia Commons."
ALT = "An eighteenth-century plan of Goa harbour on which a ship follows a yellow channel into the river while two dotted routes stop at barriers offshore."
WORK = thumblib.CACHE / "cross-border-flows-conference"
PLAN = "File:Admiralty Chart No 793 Goa Harbour, with a View, Published 1775.jpg"

# Places on the plan are in units of 1/990 of the sheet's width.
CHANNEL = [(90, 477), (467, 477), (467, 452), (482, 452), (482, 418), (494, 418), (494, 373), (760, 373)]
STAMP = (495, 597, 560, 631)
KEY = [(615, 505, 760, 519), (615, 524, 760, 700)]


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    im = thumblib.commons(PLAN, WORK, width=3840)
    k = im.width / 990
    X0, Y0, side = (98, 312, 520) if shape == "square" else (98, 311, 588)      # the window on the plan
    high = side * b.rows / b.cols
    im = b.cover(im.crop(tuple(round(v * k) for v in (X0, Y0, X0 + side, Y0 + high))))
    g = thumblib.lum(im)
    to = lambda x, y: ((x - X0) / side * 64, (y - Y0) / side * 64)
    for x0, y0, x1, y1 in [STAMP] + (KEY if shape == "wide" else []):
        (xa, ya), (xb, yb) = to(x0, y0), to(x1, y1)
        g[int(ya * 50):int(yb * 50), int(xa * 50):int(xb * 50)] = 1
    b.ground(thumblib.ramp(g, [(0.2, p["m"]), (0.55, p["s"]), (0.8, p["g"]), (1, p["g"])]))
    for y, x in ((563, 262), (398, 262)):                                # the two routes that stop
        (_, yy), (xe, _) = to(90, y), to(x, y)
        d = xe - 2.2
        while d > -1:
            b.box(d - 0.85, yy - 0.85, 1.7, 1.7, "g"); b.box(d - 0.6, yy - 0.6, 1.2, 1.2, "m")
            d -= 2.4
        b.box(xe - 0.9, yy - 2.8, 1.8, 5.6, "g"); b.box(xe - 0.6, yy - 2.5, 1.2, 5, "m")
    pts, t = [to(*q) for q in CHANNEL], 1.5                              # the channel
    for grow, kk in ((0.3, "g"), (0, "y")):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            xa, xb, ya, yb = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
            b.box(xa - t / 2 - grow, ya - t / 2 - grow, xb - xa + t + 2 * grow, yb - ya + t + 2 * grow, kk)
    x, y = to(215, 477)                                                  # the ship on it
    for q, kk in ((0.5, "g"), (0, "m")):
        b.box(x - 5 - q, y - 1 - q, 10 + 2 * q, 3 + 2 * q, kk)
        b.box(x - 3.5 - q, y - 2.8 - q, 7 + 2 * q, 2 + 2 * q, kk)
        b.box(x - 1.5 - q, y - 4.6 - q, 3 + 2 * q, 2 + 2 * q, kk)
    return b.image()
